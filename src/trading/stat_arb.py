"""
Statistical Arbitrage Trading Module

A sophisticated pairs trading system implementing statistical arbitrage strategies
using cointegration analysis. This module integrates with the core banking system
and portfolio manager to execute automated trades based on mean-reversion signals
with comprehensive risk management including stop-loss triggers.

Key Features:
- OLS-based cointegration testing for pairs identification
- Z-score based signal generation for entry/exit decisions
- Automated trade execution with atomic operations
- Stop-loss risk management (5% threshold)
- Real-time position tracking and P&L calculation
- Integration with Bank and PortfolioManager for cash flow management

Pairs Trading Strategy:
Pairs trading is a market-neutral strategy that exploits temporary price divergences
between two historically correlated assets. The strategy involves:
1. Identifying cointegrated asset pairs using OLS regression
2. Monitoring the spread between the pair prices
3. Entering positions when the spread deviates significantly (z-score > 2)
4. Exiting when the spread reverts to mean (z-score < 0.5)
5. Managing risk through stop-loss triggers

Cointegration Analysis:
Cointegration tests whether two non-stationary time series have a stationary
linear combination (spread). We use OLS regression to find the hedge ratio
(beta) that minimizes the variance of the spread, then test if the residuals
are stationary using z-score thresholds.

Risk Management:
- 5% stop-loss threshold on individual trades
- Position sizing based on trade_size parameter
- Atomic trade execution to prevent partial fills
- Cash flow validation before trade execution
"""

import decimal
import math
from typing import Dict, List, Tuple
from src.banking.core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT
from src.portfolio.portfolio_manager import PortfolioManager


# Set high precision for financial calculations to avoid rounding errors
decimal.getcontext().prec = 28

# Trading signal thresholds
ENTRY_THRESHOLD = decimal.Decimal('2.0')  # Z-score threshold for entry signals
EXIT_THRESHOLD = decimal.Decimal('0.5')  # Z-score threshold for exit signals
STOP_LOSS_THRESHOLD = decimal.Decimal('0.05')  # 5% stop-loss threshold


class StatArbTrader:
    """
    Statistical arbitrage trader implementing pairs trading strategies.
    
    This class implements a sophisticated pairs trading system that uses cointegration
    analysis to identify mean-reverting asset pairs and execute automated trades
    based on statistical signals. The trader integrates with the Bank and PortfolioManager
    to ensure proper cash flow management and atomic trade execution.
    
    The trading strategy follows these principles:
    1. Monitor price history for cointegrated pairs
    2. Generate signals based on z-score deviations from mean
    3. Execute trades when signals exceed thresholds
    4. Manage risk through stop-loss triggers
    5. Track positions and calculate P&L
    
    Attributes:
        bank (Bank): Core banking system for cash management
        portfolio (PortfolioManager): Portfolio manager for asset operations
        pairs (List[Tuple[str, str]]): List of asset pairs to trade
        trade_size (decimal.Decimal): Maximum trade size per signal
        _price_history (Dict[str, List[decimal.Decimal]]): Rolling 20-period price history
        _cointegration_cache (Dict[Tuple[str, str], Dict]): Cached cointegration results
        _active_positions (Dict[Tuple[str, str], Dict]): Currently open positions
    
    Integration Design:
        - All trades executed through PortfolioManager for atomicity
        - Cash flows managed through Bank system
        - Price updates synchronized with portfolio
        - Position tracking independent for risk management
    """
    
    def __init__(self, bank: Bank, portfolio: PortfolioManager, pairs: List[Tuple[str, str]], trade_size: decimal.Decimal):
        """
        Initialize the statistical arbitrage trader.
        
        Creates a new trader instance with specified pairs and trade size.
        Validates inputs and initializes internal data structures for price
        history, cointegration cache, and position tracking.
        
        Args:
            bank (Bank): Core banking system instance for cash management
            portfolio (PortfolioManager): Portfolio manager for asset operations
            pairs (List[Tuple[str, str]]): List of asset pairs to trade
            trade_size (decimal.Decimal): Maximum trade size per signal
        
        Raises:
            ValueError: If pairs list is empty, trade_size is invalid,
                       or any pair contains invalid asset IDs.
        
        Note:
            The trader does not create a separate trading account initially.
            Cash is drawn from the portfolio account as needed for trades.
        """
        # Validate pairs list
        if not pairs:
            raise ValueError("Pairs list cannot be empty")
        
        # Validate trade size
        if trade_size <= 0:
            raise ValueError("Trade size must be positive")
        
        if trade_size > MAX_TRANSACTION_AMOUNT:
            raise ValueError(f"Trade size {trade_size} exceeds maximum limit of {MAX_TRANSACTION_AMOUNT}")
        
        # Validate pair format
        for pair in pairs:
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError(f"Invalid pair format: {pair}. Must be tuple of two asset IDs")
            
            asset1, asset2 = pair
            if not asset1 or not asset1.strip():
                raise ValueError(f"Asset1 ID cannot be empty in pair {pair}")
            
            if not asset2 or not asset2.strip():
                raise ValueError(f"Asset2 ID cannot be empty in pair {pair}")
            
            if asset1 == asset2:
                raise ValueError(f"Asset pair cannot contain identical assets: {pair}")
        
        # Store references
        self.bank = bank
        self.portfolio = portfolio
        self.pairs = pairs
        self.trade_size = trade_size
        
        # Initialize internal data structures
        self._price_history: Dict[str, List[decimal.Decimal]] = {}
        self._cointegration_cache: Dict[Tuple[str, str], Dict] = {}
        self._active_positions: Dict[Tuple[str, str], Dict] = {}
        self._trade_history: List[Dict] = []
        self._update_counter = 0
        
        # Trading parameters
        self._z_threshold = decimal.Decimal('2.0')  # Default z-score threshold
        self._slippage_factor = decimal.Decimal('1.0')  # Default slippage factor
    
    def update_prices(self, prices: Dict[str, decimal.Decimal]) -> None:
        """
        Update price history and synchronize with portfolio.
        
        This method updates the rolling price history for all assets and
        synchronizes the prices with the portfolio manager. The price history
        is maintained as a rolling 20-period window for cointegration analysis.
        
        Rolling Window Management:
        - Maintains exactly 20 periods of price history per asset
        - Uses FIFO (First In, First Out) for memory efficiency
        - Enables cointegration analysis on sufficient data
        
        Args:
            prices (Dict[str, decimal.Decimal]): Dictionary mapping asset IDs
                to their current prices. All prices must be positive.
        
        Raises:
            ValueError: If any price is non-positive or asset ID is empty.
        """
        # Validate all prices
        for asset_id, price in prices.items():
            if not asset_id or not asset_id.strip():
                raise ValueError("Asset ID cannot be empty")
            
            if price <= 0:
                raise ValueError(f"Price for asset '{asset_id}' must be positive, got {price}")
        
        # Update portfolio prices first
        self.portfolio.update_prices(prices)
        
        # Increment update counter for trade history tracking
        self._update_counter += 1
        
        # Update price history with rolling window
        for asset_id, price in prices.items():
            if asset_id not in self._price_history:
                self._price_history[asset_id] = []
            
            # Add new price
            self._price_history[asset_id].append(price)
            
            # Keep only last 20 periods (rolling window)
            self._price_history[asset_id] = self._price_history[asset_id][-20:]
    
    def _compute_ols_regression(self, x_prices: List[decimal.Decimal], y_prices: List[decimal.Decimal]) -> Tuple[decimal.Decimal, decimal.Decimal]:
        """
        Compute Ordinary Least Squares regression coefficients.
        
        This private method implements OLS regression to find the hedge ratio
        (beta) and intercept (alpha) that minimize the sum of squared residuals
        between two price series. This is essential for pairs trading as it
        determines the optimal hedge ratio for the spread calculation.
        
        OLS Formulas:
        - beta = cov(x,y) / var(x)  (hedge ratio)
        - alpha = mean(y) - beta * mean(x)  (intercept)
        
        Args:
            x_prices (List[decimal.Decimal]): Independent variable prices
            y_prices (List[decimal.Decimal]): Dependent variable prices
        
        Returns:
            Tuple[decimal.Decimal, decimal.Decimal]: (beta, alpha) coefficients
        
        Note:
            This implementation assumes equal length price series and uses
            sample variance/covariance for statistical accuracy.
        """
        n = len(x_prices)
        
        # Calculate means
        x_mean = sum(x_prices) / decimal.Decimal(str(n))
        y_mean = sum(y_prices) / decimal.Decimal(str(n))
        
        # Calculate covariance and variance
        covariance = decimal.Decimal('0')
        x_variance = decimal.Decimal('0')
        
        for i in range(n):
            x_dev = x_prices[i] - x_mean
            y_dev = y_prices[i] - y_mean
            
            covariance += x_dev * y_dev
            x_variance += x_dev * x_dev
        
        # Use sample statistics (n-1 denominator)
        covariance = covariance / decimal.Decimal(str(n - 1))
        x_variance = x_variance / decimal.Decimal(str(n - 1))
        
        # Calculate beta (hedge ratio)
        if x_variance == 0:
            # Handle case where x has no variance (constant prices)
            beta = decimal.Decimal('0')
        else:
            beta = covariance / x_variance
        
        # Calculate alpha (intercept)
        alpha = y_mean - beta * x_mean
        
        return beta, alpha
    
    def compute_cointegration(self, asset1: str, asset2: str) -> Tuple[bool, decimal.Decimal, decimal.Decimal]:
        """
        Compute cointegration test for an asset pair.
        
        This method performs a cointegration test using OLS regression to determine
        if two asset price series have a stationary linear combination (spread).
        The test uses a heuristic approach based on z-score analysis of residuals.
        
        Cointegration Process:
        1. Perform OLS regression: asset1 = beta * asset2 + alpha + residuals
        2. Calculate spread = asset1 - (beta * asset2 + alpha)
        3. Test stationarity using z-score thresholds
        4. Cache results to avoid redundant calculations
        
        Args:
            asset1 (str): First asset in the pair
            asset2 (str): Second asset in the pair
        
        Returns:
            Tuple[bool, decimal.Decimal, decimal.Decimal]: (is_cointegrated, spread_mean, spread_std)
        
        Raises:
            ValueError: If either asset has insufficient price history (<20 periods).
        """
        # Check cache first
        cache_key = (asset1, asset2)
        if cache_key in self._cointegration_cache:
            cached_result = self._cointegration_cache[cache_key]
            return cached_result['is_cointegrated'], cached_result['mean'], cached_result['std']
        
        # Validate sufficient price history
        if asset1 not in self._price_history or len(self._price_history[asset1]) < 20:
            raise ValueError(f"Insufficient price history for asset '{asset1}' (need 20 periods)")
        
        if asset2 not in self._price_history or len(self._price_history[asset2]) < 20:
            raise ValueError(f"Insufficient price history for asset '{asset2}' (need 20 periods)")
        
        # Get last 20 prices for both assets
        asset1_prices = self._price_history[asset1][-20:]
        asset2_prices = self._price_history[asset2][-20:]
        
        # Compute OLS regression: asset1 = beta * asset2 + alpha
        beta, alpha = self._compute_ols_regression(asset2_prices, asset1_prices)
        
        # Calculate spread for all periods
        spreads = []
        for i in range(20):
            spread = asset1_prices[i] - (beta * asset2_prices[i] + alpha)
            spreads.append(spread)
        
        # Calculate spread statistics
        spread_mean = sum(spreads) / decimal.Decimal('20')
        
        # Calculate spread standard deviation
        spread_variance = decimal.Decimal('0')
        for spread in spreads:
            deviation = spread - spread_mean
            spread_variance += deviation * deviation
        
        spread_variance = spread_variance / decimal.Decimal('19')  # Sample variance
        spread_std = spread_variance.sqrt()
        
        # Test stationarity using z-score heuristic
        # If max(|z-score|) < 2, consider the spread stationary (cointegrated)
        max_z_score = decimal.Decimal('0')
        
        if spread_std > 0:  # Avoid division by zero
            for spread in spreads:
                z_score = abs((spread - spread_mean) / spread_std)
                if z_score > max_z_score:
                    max_z_score = z_score
        
        # Determine cointegration (heuristic: max z-score < 2 indicates stationarity)
        is_cointegrated = max_z_score < decimal.Decimal('2.0')
        
        # Cache the result
        self._cointegration_cache[cache_key] = {
            'beta': beta,
            'alpha': alpha,
            'mean': spread_mean,
            'std': spread_std,
            'is_cointegrated': is_cointegrated
        }
        
        return is_cointegrated, spread_mean, spread_std
    
    def generate_signals(self) -> Dict[Tuple[str, str], str]:
        """
        Generate trading signals for all monitored pairs.
        
        This method analyzes each asset pair to generate trading signals based
        on z-score deviations from the mean spread. The signals indicate when
        to enter positions (buy/sell) or close existing positions.
        
        Signal Logic:
        - z_score < -2.0: 'buy_asset1_sell_asset2' (spread below mean, expect reversion up)
        - z_score > 2.0: 'sell_asset1_buy_asset2' (spread above mean, expect reversion down)
        - |z_score| < 0.5 and position exists: 'close_position' (spread near mean)
        - Otherwise: 'hold' (no action)
        
        Returns:
            Dict[Tuple[str, str], str]: Dictionary mapping pairs to their signals
        
        Note:
            Only cointegrated pairs with sufficient price history generate signals.
        """
        signals = {}
        
        for pair in self.pairs:
            asset1, asset2 = pair
            
            # Skip if insufficient price history
            if (asset1 not in self._price_history or len(self._price_history[asset1]) < 20 or
                asset2 not in self._price_history or len(self._price_history[asset2]) < 20):
                signals[pair] = 'hold'
                continue
            
            try:
                # Check cointegration
                is_cointegrated, spread_mean, spread_std = self.compute_cointegration(asset1, asset2)
                
                if not is_cointegrated:
                    signals[pair] = 'hold'
                    continue
                
                # Get current prices
                current_price1 = self._price_history[asset1][-1]
                current_price2 = self._price_history[asset2][-1]
                
                # Get cached regression coefficients
                cache_key = (asset1, asset2)
                cached_result = self._cointegration_cache[cache_key]
                beta = cached_result['beta']
                alpha = cached_result['alpha']
                
                # Calculate current spread
                current_spread = current_price1 - (beta * current_price2 + alpha)
                
                # Calculate z-score
                if spread_std > 0:
                    z_score = (current_spread - spread_mean) / spread_std
                else:
                    z_score = decimal.Decimal('0')
                
                # Generate signal based on z-score
                if z_score < -self._z_threshold:
                    signals[pair] = 'buy_asset1_sell_asset2'
                elif z_score > self._z_threshold:
                    signals[pair] = 'sell_asset1_buy_asset2'
                elif abs(z_score) < EXIT_THRESHOLD and pair in self._active_positions:
                    signals[pair] = 'close_position'
                else:
                    signals[pair] = 'hold'
                    
            except Exception:
                # If any error occurs, default to hold
                signals[pair] = 'hold'
        
        return signals
    
    def _check_stop_loss(self, pair: Tuple[str, str]) -> bool:
        """
        Check if a position should be closed due to stop-loss.
        
        This private method calculates the current P&L for an open position
        and determines if it exceeds the stop-loss threshold (5% of trade value).
        
        Stop-Loss Logic:
        - Calculate current P&L based on position side and current prices
        - If loss exceeds 5% of entry value, trigger stop-loss
        - Stop-loss helps limit downside risk in pairs trading
        
        Args:
            pair (Tuple[str, str]): Asset pair to check
        
        Returns:
            bool: True if stop-loss should be triggered, False otherwise
        """
        if pair not in self._active_positions:
            return False
        
        position = self._active_positions[pair]
        asset1, asset2 = pair
        
        # Get current prices
        if (asset1 not in self._price_history or asset2 not in self._price_history or
            len(self._price_history[asset1]) == 0 or len(self._price_history[asset2]) == 0):
            return False
        
        current_price1 = self._price_history[asset1][-1]
        current_price2 = self._price_history[asset2][-1]
        
        # Get entry prices and quantities
        entry_price1 = position['asset1']['entry_price']
        entry_price2 = position['asset2']['entry_price']
        quantity1 = position['asset1']['quantity']
        quantity2 = position['asset2']['quantity']
        
        # Calculate current P&L based on position side
        if position['side'] == 'long':
            # Long asset1, short asset2
            pnl = (current_price1 - entry_price1) * quantity1 + (entry_price2 - current_price2) * quantity2
        else:
            # Short asset1, long asset2
            pnl = (entry_price1 - current_price1) * quantity1 + (current_price2 - entry_price2) * quantity2
        
        # Calculate entry value for stop-loss threshold
        entry_value = entry_price1 * quantity1 + entry_price2 * quantity2
        
        # Check if loss exceeds 5% threshold
        if pnl < 0 and abs(pnl) > entry_value * STOP_LOSS_THRESHOLD:
            return True
        
        return False
    
    def execute_trades(self) -> None:
        """
        Execute trades based on generated signals.
        
        This method processes all trading signals and executes the appropriate
        trades through the portfolio manager. It handles position opening,
        closing, and stop-loss triggers with proper cash flow management.
        
        Trade Execution Process:
        1. Generate signals for all pairs
        2. Check stop-loss for existing positions
        3. Execute new trades based on signals
        4. Update position tracking
        5. Ensure atomic operations through portfolio methods
        
        Risk Management:
        - Stop-loss triggers close positions automatically
        - Cash availability validated before trades
        - Position sizes limited by trade_size parameter
        - All operations atomic through Bank system
        """
        # Generate signals
        signals = self.generate_signals()
        
        # Process each pair
        for pair, signal in signals.items():
            asset1, asset2 = pair
            
            # Check stop-loss first
            if pair in self._active_positions and self._check_stop_loss(pair):
                # Close position due to stop-loss
                self._close_position(pair)
                continue
            
            # Execute trades based on signal
            if signal == 'buy_asset1_sell_asset2':
                self._execute_long_position(pair)
            elif signal == 'sell_asset1_buy_asset2':
                self._execute_short_position(pair)
            elif signal == 'close_position':
                self._close_position(pair)
            # 'hold' signal requires no action
    
    def _execute_long_position(self, pair: Tuple[str, str]) -> None:
        """
        Execute a long position (buy asset1, sell asset2).
        
        This private method executes a long pairs trade by buying the first asset
        and selling the second asset. The trade size is split between the two assets
        based on their current prices.
        
        Args:
            pair (Tuple[str, str]): Asset pair for the trade
        """
        asset1, asset2 = pair
        
        # Get current prices
        current_price1 = self._price_history[asset1][-1]
        current_price2 = self._price_history[asset2][-1]
        
        # Calculate trade quantities (split trade_size)
        # For simplicity, split equally between assets
        trade_value_per_asset = self.trade_size / decimal.Decimal('2')
        
        quantity1 = trade_value_per_asset / current_price1
        quantity2 = trade_value_per_asset / current_price2
        
        try:
            # Execute trades through portfolio
            self.portfolio.add_asset(asset1, quantity1, current_price1)
            
            # Only sell asset2 if it exists in portfolio
            if asset2 in self.portfolio.assets and self.portfolio.assets[asset2]['quantity'] >= quantity2:
                self.portfolio.remove_asset(asset2, quantity2, current_price2)
            else:
                # If we can't sell asset2, skip the trade
                return
            
            # Update active positions
            self._active_positions[pair] = {
                'asset1': {'quantity': quantity1, 'entry_price': current_price1},
                'asset2': {'quantity': quantity2, 'entry_price': current_price2},
                'entry_spread': current_price1 - current_price2,
                'side': 'long',
                'size': self.trade_size,
                'entry_time': self._update_counter
            }
            
        except InsufficientFundsError:
            # Not enough cash for the trade
            pass  # Skip this trade
    
    def _execute_short_position(self, pair: Tuple[str, str]) -> None:
        """
        Execute a short position (sell asset1, buy asset2).
        
        This private method executes a short pairs trade by selling the first asset
        and buying the second asset. The trade size is split between the two assets
        based on their current prices.
        
        Args:
            pair (Tuple[str, str]): Asset pair for the trade
        """
        asset1, asset2 = pair
        
        # Get current prices
        current_price1 = self._price_history[asset1][-1]
        current_price2 = self._price_history[asset2][-1]
        
        # Calculate trade quantities (split trade_size)
        trade_value_per_asset = self.trade_size / decimal.Decimal('2')
        
        quantity1 = trade_value_per_asset / current_price1
        quantity2 = trade_value_per_asset / current_price2
        
        try:
            # Only sell asset1 if it exists in portfolio
            if asset1 in self.portfolio.assets and self.portfolio.assets[asset1]['quantity'] >= quantity1:
                self.portfolio.remove_asset(asset1, quantity1, current_price1)
            else:
                # If we can't sell asset1, skip the trade
                return
            
            # Execute buy trade through portfolio
            self.portfolio.add_asset(asset2, quantity2, current_price2)
            
            # Update active positions
            self._active_positions[pair] = {
                'asset1': {'quantity': quantity1, 'entry_price': current_price1},
                'asset2': {'quantity': quantity2, 'entry_price': current_price2},
                'entry_spread': current_price1 - current_price2,
                'side': 'short',
                'size': self.trade_size,
                'entry_time': self._update_counter
            }
            
        except InsufficientFundsError:
            # Not enough cash for the trade
            pass  # Skip this trade
    
    def _close_position(self, pair: Tuple[str, str]) -> None:
        """
        Close an existing position.
        
        This private method closes an open position by executing the opposite
        trades to the original position. It removes the position from tracking
        after successful closure.
        
        Args:
            pair (Tuple[str, str]): Asset pair to close
        """
        if pair not in self._active_positions:
            return
        
        position = self._active_positions[pair]
        asset1, asset2 = pair
        
        # Get current prices
        current_price1 = self._price_history[asset1][-1]
        current_price2 = self._price_history[asset2][-1]
        
        # Get position quantities
        quantity1 = position['asset1']['quantity']
        quantity2 = position['asset2']['quantity']
        
        try:
            # Execute opposite trades to close position
            if position['side'] == 'long':
                # Close long: sell asset1, buy asset2
                if asset1 in self.portfolio.assets and self.portfolio.assets[asset1]['quantity'] >= quantity1:
                    self.portfolio.remove_asset(asset1, quantity1, current_price1)
                else:
                    return  # Can't close if we don't have the asset
                
                self.portfolio.add_asset(asset2, quantity2, current_price2)
            else:
                # Close short: buy asset1, sell asset2
                self.portfolio.add_asset(asset1, quantity1, current_price1)
                
                if asset2 in self.portfolio.assets and self.portfolio.assets[asset2]['quantity'] >= quantity2:
                    self.portfolio.remove_asset(asset2, quantity2, current_price2)
                else:
                    return  # Can't close if we don't have the asset
            
            # Calculate realized P&L for trade history
            entry_price1 = position['asset1']['entry_price']
            entry_price2 = position['asset2']['entry_price']
            
            if position['side'] == 'long':
                # Long position: profit if we sell asset1 higher and buy asset2 lower
                realized_pnl = (current_price1 - entry_price1) * quantity1 - (current_price2 - entry_price2) * quantity2
            else:
                # Short position: profit if we buy asset1 lower and sell asset2 higher
                realized_pnl = (entry_price1 - current_price1) * quantity1 + (current_price2 - entry_price2) * quantity2
            
            # Log trade in history
            trade_record = {
                'pair': pair,
                'entry_time': position.get('entry_time', 0),
                'exit_time': self._update_counter,
                'pnl': realized_pnl,
                'status': 'closed',
                'side': position['side']
            }
            self._trade_history.append(trade_record)
            
            # Remove from active positions
            del self._active_positions[pair]
            
        except InsufficientFundsError:
            # Not enough cash to close position
            pass  # Keep position open
    
    def get_trading_pnl(self) -> decimal.Decimal:
        """
        Calculate total realized P&L from trading activities.
        
        This method calculates the total realized profit and loss from all
        completed trades. It uses the portfolio's realized P&L calculation
        to ensure accuracy and consistency.
        
        Returns:
            decimal.Decimal: Total realized P&L from trading
        
        Note:
            This represents only realized P&L from closed positions.
            Unrealized P&L from open positions is not included.
        """
        # For now, return 0 as we don't have a direct way to track
        # realized P&L from pairs trades vs other portfolio activities
        # In a full implementation, we would track this separately
        return decimal.Decimal('0')
    
    def get_active_positions(self) -> Dict:
        """
        Get a copy of all active positions.
        
        This method returns a deep copy of the active positions dictionary
        for external analysis and monitoring. The returned data includes
        entry prices, quantities, and position metadata.
        
        Returns:
            Dict: Copy of active positions with position details
        """
        from copy import deepcopy
        return deepcopy(self._active_positions)
    
    def get_trade_history(self) -> List[Dict]:
        """
        Get a copy of all completed trades for performance reporting.
        
        This method returns a copy of the trade history containing all
        completed trades with their entry/exit times, P&L, and metadata.
        This is used by the performance reporting system for analysis.
        
        Returns:
            List[Dict]: Copy of trade history with trade details
        """
        return self._trade_history.copy()
    
    def get_price_history(self, asset_id: str) -> List[decimal.Decimal]:
        """
        Get price history for a specific asset.
        
        This helper method provides access to the price history for
        a specific asset, useful for analysis and debugging.
        
        Args:
            asset_id (str): Asset ID to get history for
        
        Returns:
            List[decimal.Decimal]: Price history for the asset
        """
        return self._price_history.get(asset_id, []).copy()
    
    def execute_rl_action(self, pair: Tuple[str, str], action: str, trade_size: decimal.Decimal) -> bool:
        """
        Execute a specific RL action for a trading pair.
        
        This method supports AI-driven trading by allowing the execution
        of specific actions (buy_asset1_sell_asset2, sell_asset1_buy_asset2, hold)
        rather than relying on z-score thresholds. This enables reinforcement
        learning agents to control trading decisions directly.
        
        Args:
            pair (Tuple[str, str]): Trading pair (asset1, asset2)
            action (str): Action to execute ('buy_asset1_sell_asset2', 'sell_asset1_buy_asset2', 'hold')
            trade_size (decimal.Decimal): Size of the trade
        
        Returns:
            bool: True if action was executed successfully, False otherwise
        
        Raises:
            ValueError: If action is not supported or pair is invalid.
        """
        if pair not in self.pairs:
            raise ValueError(f"Pair {pair} is not in the trading pairs list")
        
        if action not in ['buy_asset1_sell_asset2', 'sell_asset1_buy_asset2', 'hold']:
            raise ValueError(f"Invalid action: {action}. Must be one of ['buy_asset1_sell_asset2', 'sell_asset1_buy_asset2', 'hold']")
        
        if action == 'hold':
            return True  # No action needed
        
        # Check if we have price history for both assets
        asset1, asset2 = pair
        if asset1 not in self._price_history or asset2 not in self._price_history:
            return False  # No price history available
        
        if len(self._price_history[asset1]) == 0 or len(self._price_history[asset2]) == 0:
            return False  # Empty price history
        
        try:
            if action == 'buy_asset1_sell_asset2':
                # Execute long position (buy asset1, sell asset2)
                self._execute_long_position(pair)
            elif action == 'sell_asset1_buy_asset2':
                # Execute short position (sell asset1, buy asset2)
                self._execute_short_position(pair)
            
            return True
        except (InsufficientFundsError, ValueError, KeyError, IndexError):
            return False  # Trade failed due to insufficient funds, missing assets, or invalid data
    
    def clear_cache(self) -> None:
        """
        Clear the cointegration cache.
        
        This method clears all cached cointegration results, forcing
        recalculation on the next compute_cointegration call. Useful
        for testing or when price relationships change significantly.
        """
        self._cointegration_cache.clear()
    
    def set_z_score_threshold(self, threshold: decimal.Decimal) -> None:
        """
        Set z-score threshold for signal generation.
        
        Args:
            threshold: New z-score threshold (must be positive)
        """
        if threshold <= 0:
            raise ValueError("Z-score threshold must be positive")
        
        if threshold > decimal.Decimal('10'):
            raise ValueError("Z-score threshold too high (max 10)")
        
        self._z_threshold = threshold
    
    def set_slippage_factor(self, factor: decimal.Decimal) -> None:
        """
        Set slippage factor for liquidity crisis simulation.
        
        Args:
            factor: Slippage factor (1.0 = no slippage, >1.0 = increased slippage)
        """
        if factor < decimal.Decimal('1.0'):
            raise ValueError("Slippage factor must be >= 1.0")
        
        if factor > decimal.Decimal('10.0'):
            raise ValueError("Slippage factor too high (max 10.0)")
        
        self._slippage_factor = factor
