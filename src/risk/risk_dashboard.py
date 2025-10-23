"""
Risk Management Dashboard Module

A comprehensive risk management system designed for hedge fund operations.
This module provides real-time risk metrics including Value-at-Risk (VaR),
maximum drawdown, volatility, and exposure analysis for portfolio and
trading activities using high-precision decimal arithmetic.

Key Features:
- Historical Value-at-Risk (VaR) calculation using percentile method
- Maximum drawdown analysis for worst-case loss scenarios
- Real-time exposure monitoring across portfolio and trading positions
- Volatility calculation using annualized standard deviation
- Risk metrics aggregation for comprehensive risk assessment
- Integration with Bank, PortfolioManager, and StatArbTrader modules

Risk Management Concepts:

Value-at-Risk (VaR):
VaR measures the maximum expected loss at a given confidence level over
a specific time horizon. For example, a 95% VaR of $100,000 means that
we expect losses to exceed $100,000 only 5% of the time. We use the
historical simulation method, which sorts historical returns and takes
the appropriate percentile.

Maximum Drawdown:
Maximum drawdown measures the largest peak-to-trough decline in portfolio
value over a given period. It represents the worst historical loss from
any peak and is crucial for understanding downside risk and setting
appropriate position sizes.

Exposure Analysis:
Exposure represents the net market value at risk for each asset. Long
positions create positive exposure (risk to price declines), while short
positions create negative exposure (risk to price increases). Net exposure
is the signed sum of all positions in an asset.

Volatility:
Volatility measures the dispersion of returns around the mean, providing
insight into the stability and predictability of returns. Higher volatility
indicates higher risk but also higher potential returns.
"""

import decimal
from typing import Dict, List, Tuple
from src.banking.core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader


# Set high precision for financial calculations to avoid rounding errors
decimal.getcontext().prec = 28

# Risk management constants
HISTORICAL_WINDOW = 252  # Trading days in a year
DEFAULT_CONFIDENCE_LEVEL = decimal.Decimal('0.95')  # 95% VaR


class RiskDashboard:
    """
    Risk management dashboard for comprehensive hedge fund risk monitoring.
    
    This class provides real-time risk metrics and analysis for portfolio
    and trading activities. It integrates with the Bank, PortfolioManager,
    and StatArbTrader modules to aggregate risk data and calculate key
    risk indicators using high-precision decimal arithmetic.
    
    The dashboard maintains rolling historical data for risk calculations
    and provides caching for frequently accessed metrics to optimize
    performance in real-time trading environments.
    
    Attributes:
        bank (Bank): Core banking system for cash flow analysis
        portfolio (PortfolioManager): Portfolio manager for asset holdings
        trader (StatArbTrader): Statistical arbitrage trader for position data
        _returns_history (Dict): Rolling 252-period returns history
        _var_cache (Dict): Cached VaR calculations for performance
        _update_counter (int): Counter for cache invalidation
    
    Integration Design:
        - Read-only access to existing modules (no state changes)
        - Aggregates data from portfolio and trader for comprehensive view
        - Maintains independent risk history for calculations
        - Uses existing volatility calculation from PortfolioManager
    """
    
    def __init__(self, bank: Bank, portfolio: PortfolioManager, trader: StatArbTrader):
        """
        Initialize the risk management dashboard.
        
        Creates a new risk dashboard instance with references to the
        core banking, portfolio management, and trading systems. Validates
        all parameters and initializes internal data structures for risk
        calculations and caching.
        
        Args:
            bank (Bank): Core banking system instance for cash analysis
            portfolio (PortfolioManager): Portfolio manager for asset data
            trader (StatArbTrader): Statistical arbitrage trader for positions
        
        Raises:
            ValueError: If any parameter is None or invalid.
        
        Note:
            The dashboard maintains read-only access to the provided modules
            and does not modify their state. All risk calculations are
            performed on copies of the data.
        """
        # Validate parameters
        if bank is None:
            raise ValueError("Bank cannot be None")
        
        if portfolio is None:
            raise ValueError("PortfolioManager cannot be None")
        
        if trader is None:
            raise ValueError("StatArbTrader cannot be None")
        
        # Store references
        self.bank = bank
        self.portfolio = portfolio
        self.trader = trader
        
        # Initialize internal data structures
        self._returns_history = {
            'portfolio_returns': [],
            'pair_returns': {}
        }
        
        self._var_cache = {}
        self._update_counter = 0
    
    def calculate_var(self, confidence_level: decimal.Decimal = DEFAULT_CONFIDENCE_LEVEL) -> decimal.Decimal:
        """
        Calculate Value-at-Risk using historical simulation method.
        
        This method computes VaR by sorting historical portfolio returns
        and taking the appropriate percentile based on the confidence level.
        The historical simulation method is non-parametric and makes no
        assumptions about the distribution of returns.
        
        VaR Calculation Process:
        1. Validate confidence level (must be between 0 and 1)
        2. Check cache for existing calculation
        3. Get portfolio returns from history
        4. Sort returns in ascending order
        5. Calculate percentile index: (1 - confidence_level) * len(returns)
        6. Return VaR as negative of percentile value
        7. Cache result for future use
        
        Args:
            confidence_level (decimal.Decimal): Confidence level for VaR
                (e.g., 0.95 for 95% VaR). Must be between 0 and 1.
        
        Returns:
            decimal.Decimal: VaR value (positive number representing loss)
        
        Raises:
            ValueError: If confidence_level is invalid or insufficient data.
        
        Note:
            VaR is returned as a positive number representing the maximum
            expected loss. For example, a VaR of 0.05 means 5% maximum loss.
        """
        # Validate confidence level
        if confidence_level <= 0 or confidence_level >= 1:
            raise ValueError(f"Confidence level must be between 0 and 1, got {confidence_level}")
        
        # Check cache first
        cache_key = str(confidence_level)
        if cache_key in self._var_cache:
            cached_result = self._var_cache[cache_key]
            return cached_result['var']
        
        # Get portfolio returns
        returns_data = self._returns_history['portfolio_returns']
        
        if len(returns_data) < 2:
            raise ValueError(f"Insufficient data for VaR calculation: need at least 2 returns, got {len(returns_data)}")
        
        # Extract return values from timestamped data
        returns = [item['value'] for item in returns_data]
        
        # Sort returns in ascending order
        sorted_returns = sorted(returns)
        
        # Calculate percentile index
        n = len(sorted_returns)
        percentile_index = (decimal.Decimal('1') - confidence_level) * decimal.Decimal(str(n))
        
        # Handle edge cases
        if percentile_index <= 0:
            # Use first (worst) return
            var_value = abs(sorted_returns[0])
        elif percentile_index >= n - 1:
            # Use last (best) return
            var_value = abs(sorted_returns[-1])
        else:
            # Interpolate between adjacent returns
            lower_index = int(percentile_index)
            upper_index = lower_index + 1
            
            if upper_index >= n:
                upper_index = n - 1
            
            # Linear interpolation
            weight = percentile_index - decimal.Decimal(str(lower_index))
            interpolated_return = (sorted_returns[lower_index] * (decimal.Decimal('1') - weight) +
                                  sorted_returns[upper_index] * weight)
            var_value = abs(interpolated_return)
        
        # Special case: if all returns are positive, VaR should be 0
        if all(ret >= 0 for ret in sorted_returns):
            var_value = decimal.Decimal('0')
        
        # Cache the result
        self._var_cache[cache_key] = {
            'var': var_value,
            'timestamp': self._update_counter
        }
        
        return var_value
    
    def calculate_max_drawdown(self, returns: List[decimal.Decimal]) -> decimal.Decimal:
        """
        Calculate maximum drawdown from a series of returns.
        
        Maximum drawdown measures the largest peak-to-trough decline in
        portfolio value over a given period. It represents the worst
        historical loss from any peak and is crucial for understanding
        downside risk and setting appropriate position sizes.
        
        Drawdown Calculation Process:
        1. Validate returns list is not empty
        2. Calculate cumulative returns starting from 1.0
        3. Track running maximum (peak) at each point
        4. Calculate drawdown: (peak - current) / peak
        5. Return maximum drawdown observed
        
        Args:
            returns (List[decimal.Decimal]): List of period returns
        
        Returns:
            decimal.Decimal: Maximum drawdown as a decimal (e.g., 0.20 for 20%)
        
        Raises:
            ValueError: If returns list is empty.
        
        Note:
            Drawdown is returned as a positive decimal representing the
            percentage decline. For example, 0.20 means 20% maximum drawdown.
        """
        if not returns:
            raise ValueError("Returns list cannot be empty")
        
        # Calculate cumulative returns
        cumulative_value = decimal.Decimal('1.0')
        peak_value = decimal.Decimal('1.0')
        max_drawdown = decimal.Decimal('0')
        
        for return_value in returns:
            # Update cumulative value
            cumulative_value *= (decimal.Decimal('1') + return_value)
            
            # Update peak if we've reached a new high
            if cumulative_value > peak_value:
                peak_value = cumulative_value
            
            # Calculate current drawdown
            if peak_value > 0:
                current_drawdown = (peak_value - cumulative_value) / peak_value
                if current_drawdown > max_drawdown:
                    max_drawdown = current_drawdown
        
        return max_drawdown
    
    def get_exposure(self) -> Dict[str, decimal.Decimal]:
        """
        Calculate net exposure per asset across portfolio and trading positions.
        
        This method aggregates exposure from both portfolio holdings and
        active trading positions to provide a comprehensive view of
        market exposure. Exposure represents the net market value at risk
        for each asset.
        
        Exposure Calculation:
        - Long positions: positive exposure (risk to price declines)
        - Short positions: negative exposure (risk to price increases)
        - Net exposure: sum of all positions in an asset
        
        Args:
            None
        
        Returns:
            Dict[str, decimal.Decimal]: Dictionary mapping asset IDs to
                their net exposure values.
        
        Note:
            Positive exposure indicates net long position (risk to declines),
            negative exposure indicates net short position (risk to increases).
        """
        exposure = {}
        
        # Get portfolio holdings
        portfolio_holdings = self.portfolio.get_asset_holdings()
        
        # Calculate portfolio exposure (all long positions)
        for asset_id, asset_data in portfolio_holdings.items():
            quantity = asset_data['quantity']
            current_price = self.portfolio._mock_prices.get(asset_id, asset_data['last_price'])
            exposure[asset_id] = quantity * current_price
        
        # Get trader positions
        trader_positions = self.trader.get_active_positions()
        
        # Calculate trader exposure (can be long or short)
        for pair, position in trader_positions.items():
            asset1, asset2 = pair
            
            # Get current prices
            price1 = self.trader._price_history.get(asset1, [decimal.Decimal('0')])[-1]
            price2 = self.trader._price_history.get(asset2, [decimal.Decimal('0')])[-1]
            
            # Calculate exposure based on position side
            if position['side'] == 'long':
                # Long asset1, short asset2
                exposure[asset1] = exposure.get(asset1, decimal.Decimal('0')) + position['asset1']['quantity'] * price1
                exposure[asset2] = exposure.get(asset2, decimal.Decimal('0')) - position['asset2']['quantity'] * price2
            else:
                # Short asset1, long asset2
                exposure[asset1] = exposure.get(asset1, decimal.Decimal('0')) - position['asset1']['quantity'] * price1
                exposure[asset2] = exposure.get(asset2, decimal.Decimal('0')) + position['asset2']['quantity'] * price2
        
        return exposure
    
    def get_portfolio_risk_metrics(self) -> Dict[str, decimal.Decimal]:
        """
        Calculate comprehensive portfolio risk metrics.
        
        This method aggregates key risk indicators for the portfolio
        including VaR, maximum drawdown, and volatility. These metrics
        provide a complete picture of portfolio risk for decision-making
        and regulatory reporting.
        
        Risk Metrics Included:
        - VaR: Value-at-Risk at default confidence level
        - MaxDrawdown: Maximum historical drawdown
        - Volatility: Annualized volatility of returns
        
        Returns:
            Dict[str, decimal.Decimal]: Dictionary containing risk metrics
                with keys 'VaR', 'MaxDrawdown', 'Volatility'.
        
        Raises:
            ValueError: If insufficient data for calculations.
        """
        metrics = {}
        
        # Calculate VaR
        try:
            metrics['VaR'] = self.calculate_var()
        except ValueError:
            metrics['VaR'] = decimal.Decimal('0')
        
        # Calculate maximum drawdown
        portfolio_returns_data = self._returns_history['portfolio_returns']
        if len(portfolio_returns_data) >= 2:
            portfolio_returns = [item['value'] for item in portfolio_returns_data]
            metrics['MaxDrawdown'] = self.calculate_max_drawdown(portfolio_returns)
        else:
            metrics['MaxDrawdown'] = decimal.Decimal('0')
        
        # Calculate volatility
        if len(portfolio_returns_data) >= 2:
            portfolio_returns = [item['value'] for item in portfolio_returns_data]
            metrics['Volatility'] = PortfolioManager.calculate_volatility(portfolio_returns)
        else:
            metrics['Volatility'] = decimal.Decimal('0')
        
        return metrics
    
    def get_trading_risk_metrics(self) -> Dict[Tuple[str, str], decimal.Decimal]:
        """
        Calculate VaR for each trading pair.
        
        This method computes VaR for individual trading pairs based on
        their spread returns. This provides insight into the risk
        contribution of each pair to overall trading risk.
        
        Returns:
            Dict[Tuple[str, str], decimal.Decimal]: Dictionary mapping
                trading pairs to their VaR values.
        
        Note:
            Returns empty dictionary if no pair returns are available.
        """
        pair_var = {}
        
        for pair in self.trader.pairs:
            if pair in self._returns_history['pair_returns']:
                pair_returns_data = self._returns_history['pair_returns'][pair]
                
                if len(pair_returns_data) >= 2:
                    try:
                        # Extract return values from timestamped data
                        pair_returns = [item['value'] for item in pair_returns_data]
                        
                        # Calculate VaR for this pair
                        sorted_returns = sorted(pair_returns)
                        n = len(sorted_returns)
                        percentile_index = decimal.Decimal('0.05') * decimal.Decimal(str(n))  # 95% VaR
                        
                        if percentile_index <= 0:
                            var_value = abs(sorted_returns[0])
                        elif percentile_index >= n - 1:
                            var_value = abs(sorted_returns[-1])
                        else:
                            lower_index = int(percentile_index)
                            upper_index = lower_index + 1
                            if upper_index >= n:
                                upper_index = n - 1
                            
                            weight = percentile_index - decimal.Decimal(str(lower_index))
                            interpolated_return = (sorted_returns[lower_index] * (decimal.Decimal('1') - weight) +
                                                 sorted_returns[upper_index] * weight)
                            var_value = abs(interpolated_return)
                        
                        pair_var[pair] = var_value
                    except Exception:
                        pair_var[pair] = decimal.Decimal('0')
        
        return pair_var
    
    def update_returns(self, portfolio_return: decimal.Decimal, pair_returns: Dict[Tuple[str, str], decimal.Decimal] = None, timestamp: int = None) -> None:
        """
        Update returns history with new data.
        
        This method adds new returns data to the rolling history and
        maintains the 252-period window for risk calculations. It also
        invalidates the VaR cache to ensure fresh calculations.
        
        Rolling Window Management:
        - Maintains exactly 252 periods of portfolio returns
        - Maintains 252 periods per trading pair
        - Uses FIFO (First In, First Out) for memory efficiency
        - Clears VaR cache on updates to ensure accuracy
        
        Args:
            portfolio_return (decimal.Decimal): Portfolio return for the period
            pair_returns (Dict[Tuple[str, str], decimal.Decimal], optional):
                Dictionary mapping trading pairs to their returns
            timestamp (int, optional): Timestamp for the return. If None, uses update_counter
        
        Raises:
            ValueError: If portfolio_return is None or invalid.
        """
        if portfolio_return is None:
            raise ValueError("Portfolio return cannot be None")
        
        if timestamp is None:
            timestamp = self._update_counter
        
        # Update portfolio returns with timestamp
        self._returns_history['portfolio_returns'].append({
            'value': portfolio_return,
            'timestamp': timestamp
        })
        
        # Maintain rolling window
        if len(self._returns_history['portfolio_returns']) > HISTORICAL_WINDOW:
            self._returns_history['portfolio_returns'] = self._returns_history['portfolio_returns'][-HISTORICAL_WINDOW:]
        
        # Update pair returns if provided
        if pair_returns:
            for pair, pair_return in pair_returns.items():
                if pair not in self._returns_history['pair_returns']:
                    self._returns_history['pair_returns'][pair] = []
                
                self._returns_history['pair_returns'][pair].append({
                    'value': pair_return,
                    'timestamp': timestamp
                })
                
                # Maintain rolling window for pair
                if len(self._returns_history['pair_returns'][pair]) > HISTORICAL_WINDOW:
                    self._returns_history['pair_returns'][pair] = self._returns_history['pair_returns'][pair][-HISTORICAL_WINDOW:]
        
        # Increment update counter and clear cache
        self._update_counter += 1
        self._var_cache.clear()
    
    def get_portfolio_returns(self) -> List[decimal.Decimal]:
        """
        Get a copy of portfolio returns history.
        
        This helper method provides access to the portfolio returns
        history for external analysis and debugging.
        
        Returns:
            List[decimal.Decimal]: Copy of portfolio returns history
        """
        return [item['value'] for item in self._returns_history['portfolio_returns']]
    
    def get_risk_summary(self) -> Dict:
        """
        Get comprehensive risk summary for the dashboard.
        
        This method aggregates all risk metrics into a single summary
        providing a complete overview of portfolio and trading risk.
        This is useful for executive reporting and real-time monitoring.
        
        Returns:
            Dict: Comprehensive risk summary containing:
                - Portfolio risk metrics (VaR, MaxDrawdown, Volatility)
                - Trading risk metrics (VaR per pair)
                - Exposure analysis
                - Portfolio value and cash balance
                - Active trading positions count
        
        Note:
            This method provides a snapshot of current risk state and
            should be called regularly for monitoring purposes.
        """
        summary = {}
        
        # Portfolio risk metrics
        summary['portfolio_risk'] = self.get_portfolio_risk_metrics()
        
        # Trading risk metrics
        summary['trading_risk'] = self.get_trading_risk_metrics()
        
        # Exposure analysis
        summary['exposure'] = self.get_exposure()
        
        # Portfolio information
        summary['portfolio_value'] = self.portfolio.get_portfolio_value()
        summary['cash_balance'] = self.portfolio.get_cash_balance()
        
        # Trading information
        active_positions = self.trader.get_active_positions()
        summary['active_positions_count'] = len(active_positions)
        summary['trading_pairs'] = len(self.trader.pairs)
        
        # Data quality
        summary['returns_history_length'] = len(self._returns_history['portfolio_returns'])
        summary['last_update'] = self._update_counter
        
        return summary
    
    def clear_cache(self) -> None:
        """
        Clear the VaR cache.
        
        This method clears all cached VaR calculations, forcing
        recalculation on the next VaR request. Useful for testing
        or when risk parameters change significantly.
        """
        self._var_cache.clear()
    
    def get_returns_statistics(self) -> Dict[str, decimal.Decimal]:
        """
        Get basic statistics for portfolio returns.
        
        This helper method provides summary statistics for the
        portfolio returns including mean, standard deviation,
        minimum, and maximum values.
        
        Returns:
            Dict[str, decimal.Decimal]: Statistics dictionary with
                keys 'mean', 'std', 'min', 'max', 'count'.
        """
        returns_data = self._returns_history['portfolio_returns']
        
        if not returns_data:
            return {
                'mean': decimal.Decimal('0'),
                'std': decimal.Decimal('0'),
                'min': decimal.Decimal('0'),
                'max': decimal.Decimal('0'),
                'count': decimal.Decimal('0')
            }
        
        # Extract return values from timestamped data
        returns = [item['value'] for item in returns_data]
        
        # Calculate statistics
        mean_return = sum(returns) / decimal.Decimal(str(len(returns)))
        
        # Calculate standard deviation
        variance = decimal.Decimal('0')
        for return_value in returns:
            deviation = return_value - mean_return
            variance += deviation * deviation
        
        if len(returns) > 1:
            variance = variance / decimal.Decimal(str(len(returns) - 1))
            std_return = variance.sqrt()
        else:
            std_return = decimal.Decimal('0')
        
        return {
            'mean': mean_return,
            'std': std_return,
            'min': min(returns),
            'max': max(returns),
            'count': decimal.Decimal(str(len(returns)))
        }
    
    def _filter_returns_by_period(self, returns_data: List[Dict], period: str) -> List[decimal.Decimal]:
        """
        Filter timestamped returns by period for performance reporting.
        
        This helper method filters returns based on the specified time period.
        It supports 'inception' (all returns), 'ytd' (year-to-date), and 'mtd' (month-to-date).
        
        Args:
            returns_data (List[Dict]): List of timestamped returns
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            List[decimal.Decimal]: Filtered return values
        """
        if period == 'inception':
            return [item['value'] for item in returns_data]
        elif period == 'ytd':
            # For simplicity, return last 252 periods (1 year)
            filtered_data = returns_data[-252:] if len(returns_data) > 252 else returns_data
            return [item['value'] for item in filtered_data]
        elif period == 'mtd':
            # For simplicity, return last 21 periods (1 month)
            filtered_data = returns_data[-21:] if len(returns_data) > 21 else returns_data
            return [item['value'] for item in filtered_data]
        else:
            raise ValueError(f"Invalid period: {period}. Must be 'inception', 'ytd', or 'mtd'")
    
    def get_timestamped_returns(self) -> List[Dict]:
        """
        Get timestamped portfolio returns for performance reporting.
        
        This method provides access to the full timestamped returns data
        for performance reporting and period-based analysis.
        
        Returns:
            List[Dict]: List of timestamped returns with 'value' and 'timestamp' keys
        """
        return self._returns_history['portfolio_returns'].copy()
