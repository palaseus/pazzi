"""
Performance Reporting Module

A comprehensive performance reporting system designed for hedge fund stakeholders
(investors, regulators, management). This module aggregates data from all existing
modules to produce institutional-grade performance metrics including Sharpe ratio,
cumulative returns, trading performance summaries, and Chart.js-compatible
visualizations for portfolio performance trends.

Key Features:
- Sharpe ratio calculation with risk-adjusted return analysis
- Cumulative returns computation using compound growth
- Trading performance metrics with win rate analysis
- Comprehensive performance summaries for stakeholders
- Chart.js configuration generation for frontend visualization
- Flexible time period filtering (inception, YTD, MTD)

Performance Metrics Explained:

Sharpe Ratio:
The Sharpe ratio measures risk-adjusted return by comparing the excess return
of an investment to its volatility. It's calculated as:
(mean_return - risk_free_rate) / volatility * sqrt(252)

A higher Sharpe ratio indicates better risk-adjusted performance. Values above
1.0 are considered good, above 2.0 are excellent, and above 3.0 are exceptional.

Cumulative Returns:
Cumulative returns represent the total return over an entire period, calculated
using compound growth: prod(1 + r_i) - 1 for each return r_i. This provides
a more accurate measure than simple return summation, especially for longer periods.

Win Rate:
Win rate measures the percentage of profitable trades and is calculated as:
profitable_trades / total_trades. This metric is crucial for evaluating trading
strategy effectiveness and is widely used in hedge fund performance reporting.

Chart.js Integration:
The module generates Chart.js configuration dictionaries that can be serialized
to JSON and used in frontend applications. This provides a modular approach
for visualization without coupling the backend to specific frontend technologies.
"""

import decimal
import math
from typing import Dict, List, Tuple
from src.banking.core_bank import Bank, MAX_TRANSACTION_AMOUNT
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.risk.risk_dashboard import RiskDashboard


# Set high precision for financial calculations
decimal.getcontext().prec = 28

# Performance reporting constants
DEFAULT_RISK_FREE_RATE = decimal.Decimal('0.02')  # 2% annual risk-free rate
TRADING_DAYS_PER_YEAR = 252  # Trading days in a year
TRADING_DAYS_PER_MONTH = 21  # Trading days in a month


class PerformanceReport:
    """
    Performance reporting system for comprehensive hedge fund analysis.
    
    This class provides institutional-grade performance reporting capabilities
    by aggregating data from the Bank, PortfolioManager, StatArbTrader, and
    RiskDashboard modules. It calculates key performance metrics including
    Sharpe ratio, cumulative returns, trading performance, and generates
    Chart.js-compatible visualizations.
    
    The reporting system supports flexible time periods (inception, YTD, MTD)
    and provides comprehensive summaries suitable for investor presentations,
    regulatory reporting, and internal management analysis.
    
    Attributes:
        bank (Bank): Core banking system for cash flow analysis
        portfolio (PortfolioManager): Portfolio manager for asset data
        trader (StatArbTrader): Statistical arbitrage trader for trade history
        risk_dashboard (RiskDashboard): Risk dashboard for returns and metrics
        _sharpe_cache (Dict): Cached Sharpe ratio calculations
    
    Integration Design:
        - Read-only access to all existing modules
        - Aggregates data from multiple sources for comprehensive reporting
        - Maintains independent caching for performance optimization
        - Generates Chart.js configurations for frontend integration
    """
    
    def __init__(self, bank: Bank, portfolio: PortfolioManager, trader: StatArbTrader, risk_dashboard: RiskDashboard):
        """
        Initialize the performance reporting system.
        
        Creates a new performance report instance with references to all
        core modules. Validates all parameters and initializes internal
        data structures for performance calculations and caching.
        
        Args:
            bank (Bank): Core banking system instance
            portfolio (PortfolioManager): Portfolio manager instance
            trader (StatArbTrader): Statistical arbitrage trader instance
            risk_dashboard (RiskDashboard): Risk dashboard instance
        
        Raises:
            ValueError: If any parameter is None or invalid.
        
        Note:
            The reporting system maintains read-only access to all modules
            and does not modify their state. All calculations are performed
            on copies of the data.
        """
        # Validate parameters
        if bank is None:
            raise ValueError("Bank cannot be None")
        
        if portfolio is None:
            raise ValueError("PortfolioManager cannot be None")
        
        if trader is None:
            raise ValueError("StatArbTrader cannot be None")
        
        if risk_dashboard is None:
            raise ValueError("RiskDashboard cannot be None")
        
        # Store references
        self.bank = bank
        self.portfolio = portfolio
        self.trader = trader
        self.risk_dashboard = risk_dashboard
        
        # Initialize caching
        self._sharpe_cache = {}
    
    def calculate_sharpe_ratio(self, returns: List[decimal.Decimal], risk_free_rate: decimal.Decimal = DEFAULT_RISK_FREE_RATE, period: str = 'inception') -> decimal.Decimal:
        """
        Calculate annualized Sharpe ratio for risk-adjusted performance analysis.
        
        The Sharpe ratio measures the excess return per unit of risk taken.
        It's calculated as (mean_return - risk_free_rate) / volatility * sqrt(252).
        This provides a standardized way to compare performance across different
        strategies and time periods.
        
        Sharpe Ratio Calculation Process:
        1. Filter returns by specified period (inception, YTD, MTD)
        2. Calculate mean return from filtered data
        3. Calculate volatility using PortfolioManager.calculate_volatility()
        4. Apply annualization factor sqrt(252) for trading days
        5. Return Sharpe ratio (0 if volatility is zero)
        6. Cache result for performance optimization
        
        Args:
            returns (List[decimal.Decimal]): List of period returns
            risk_free_rate (decimal.Decimal): Annual risk-free rate (default 2%)
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            decimal.Decimal: Annualized Sharpe ratio
        
        Raises:
            ValueError: If returns list is empty, risk_free_rate is invalid,
                       or period is not supported.
        
        Note:
            Returns 0 if volatility is zero to avoid division by zero.
            Higher Sharpe ratios indicate better risk-adjusted performance.
        """
        # Validate inputs
        if not returns:
            raise ValueError("Returns list cannot be empty")
        
        if risk_free_rate < 0 or risk_free_rate >= 1:
            raise ValueError(f"Risk-free rate must be between 0 and 1, got {risk_free_rate}")
        
        if period not in ['inception', 'ytd', 'mtd']:
            raise ValueError(f"Period must be 'inception', 'ytd', or 'mtd', got {period}")
        
        # Check cache first
        cache_key = f"{risk_free_rate}_{period}"
        if cache_key in self._sharpe_cache:
            return self._sharpe_cache[cache_key]
        
        # Filter returns by period
        filtered_returns = self._filter_returns_by_period(returns, period)
        
        if len(filtered_returns) < 2:
            return decimal.Decimal('0')
        
        # Calculate mean return
        mean_return = sum(filtered_returns) / decimal.Decimal(str(len(filtered_returns)))
        
        # Calculate volatility using PortfolioManager method
        volatility = PortfolioManager.calculate_volatility(filtered_returns)
        
        # Handle zero volatility
        if volatility == 0:
            sharpe_ratio = decimal.Decimal('0')
        else:
            # Calculate Sharpe ratio with annualization
            excess_return = mean_return - (risk_free_rate / decimal.Decimal(str(TRADING_DAYS_PER_YEAR)))
            sharpe_ratio = (excess_return / volatility) * decimal.Decimal(str(math.sqrt(TRADING_DAYS_PER_YEAR)))
        
        # Cache the result
        self._sharpe_cache[cache_key] = sharpe_ratio
        
        return sharpe_ratio
    
    def calculate_cumulative_returns(self, returns: List[decimal.Decimal], period: str = 'inception') -> decimal.Decimal:
        """
        Calculate cumulative returns using compound growth methodology.
        
        Cumulative returns represent the total return over an entire period,
        calculated using compound growth: prod(1 + r_i) - 1 for each return r_i.
        This provides a more accurate measure than simple return summation,
        especially for longer periods with varying returns.
        
        Compound Growth Calculation:
        1. Filter returns by specified period
        2. Calculate cumulative value starting from 1.0
        3. Multiply by (1 + return) for each period
        4. Subtract 1.0 to get cumulative return percentage
        5. Handle edge cases (empty returns, single period)
        
        Args:
            returns (List[decimal.Decimal]): List of period returns
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            decimal.Decimal: Cumulative return as decimal (e.g., 0.15 for 15%)
        
        Raises:
            ValueError: If period is not supported.
        
        Note:
            Returns 0 if no returns are available for the period.
            Positive values indicate gains, negative values indicate losses.
        """
        # Validate period
        if period not in ['inception', 'ytd', 'mtd']:
            raise ValueError(f"Period must be 'inception', 'ytd', or 'mtd', got {period}")
        
        # Filter returns by period
        filtered_returns = self._filter_returns_by_period(returns, period)
        
        if not filtered_returns:
            return decimal.Decimal('0')
        
        # Calculate cumulative return using compound growth
        cumulative_value = decimal.Decimal('1.0')
        
        for return_value in filtered_returns:
            cumulative_value *= (decimal.Decimal('1') + return_value)
        
        # Return cumulative return (subtract 1 to get percentage)
        return cumulative_value - decimal.Decimal('1')
    
    def get_trading_performance(self, period: str = 'inception') -> Dict[Tuple[str, str], Dict[str, decimal.Decimal]]:
        """
        Calculate trading performance metrics for each pair.
        
        This method analyzes trading performance by aggregating trade history
        from the StatArbTrader and calculating key metrics including total P&L,
        trade count, and win rate for each trading pair.
        
        Trading Performance Metrics:
        - Total P&L: Sum of all realized profits/losses
        - Trade Count: Number of completed trades
        - Win Rate: Percentage of profitable trades
        
        Win Rate Calculation:
        Win rate = (number of trades with P&L > 0) / total trades
        
        Args:
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            Dict[Tuple[str, str], Dict[str, decimal.Decimal]]: Dictionary mapping
                trading pairs to their performance metrics.
        
        Raises:
            ValueError: If period is not supported.
        
        Note:
            Returns empty dictionary if no trades are available for the period.
            Win rate is 0 if no trades exist for a pair.
        """
        # Validate period
        if period not in ['inception', 'ytd', 'mtd']:
            raise ValueError(f"Period must be 'inception', 'ytd', or 'mtd', got {period}")
        
        # Get trade history from trader
        trade_history = self.trader.get_trade_history()
        
        if not trade_history:
            return {}
        
        # Filter trades by period
        filtered_trades = self._filter_trades_by_period(trade_history, period)
        
        # Aggregate performance by pair
        pair_performance = {}
        
        for trade in filtered_trades:
            pair = trade['pair']
            
            if pair not in pair_performance:
                pair_performance[pair] = {
                    'pnl': decimal.Decimal('0'),
                    'trades': 0,
                    'win_rate': decimal.Decimal('0')
                }
            
            # Update metrics
            pair_performance[pair]['pnl'] += trade['pnl']
            pair_performance[pair]['trades'] += 1
        
        # Calculate win rates
        for pair, metrics in pair_performance.items():
            total_trades = metrics['trades']
            if total_trades > 0:
                # Count profitable trades for this pair
                profitable_trades = sum(1 for trade in filtered_trades 
                                     if trade['pair'] == pair and trade['pnl'] > 0)
                metrics['win_rate'] = decimal.Decimal(str(profitable_trades)) / decimal.Decimal(str(total_trades))
            else:
                metrics['win_rate'] = decimal.Decimal('0')
        
        return pair_performance
    
    def get_performance_summary(self, period: str = 'inception') -> Dict:
        """
        Generate comprehensive performance summary for stakeholders.
        
        This method aggregates all performance metrics into a single comprehensive
        report suitable for investor presentations, regulatory reporting, and
        internal management analysis. It combines portfolio metrics, trading
        performance, risk metrics, and exposure analysis.
        
        Summary Components:
        - Portfolio Value: Current total portfolio value
        - Cumulative Return: Total return over the period
        - Sharpe Ratio: Risk-adjusted performance measure
        - Risk Metrics: VaR, max drawdown, volatility
        - Trading Performance: P&L and win rates by pair
        - Exposure Analysis: Asset allocation and risk exposure
        
        Args:
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            Dict: Comprehensive performance summary with all metrics
        
        Raises:
            ValueError: If period is not supported.
        
        Note:
            This method provides a complete snapshot of fund performance
            suitable for executive reporting and stakeholder communication.
        """
        # Validate period
        if period not in ['inception', 'ytd', 'mtd']:
            raise ValueError(f"Period must be 'inception', 'ytd', or 'mtd', got {period}")
        
        # Get timestamped returns from risk dashboard
        timestamped_returns = self.risk_dashboard.get_timestamped_returns()
        returns = [item['value'] for item in timestamped_returns]
        
        # Calculate performance metrics
        portfolio_value = self.portfolio.get_portfolio_value()
        cumulative_return = self.calculate_cumulative_returns(returns, period)
        
        # Handle empty returns for Sharpe ratio
        try:
            sharpe_ratio = self.calculate_sharpe_ratio(returns, DEFAULT_RISK_FREE_RATE, period)
        except ValueError:
            sharpe_ratio = decimal.Decimal('0')
        
        # Get risk metrics
        risk_metrics = self.risk_dashboard.get_portfolio_risk_metrics()
        
        # Get trading performance
        trading_performance = self.get_trading_performance(period)
        
        # Get exposure analysis
        exposure = self.risk_dashboard.get_exposure()
        
        # Compile comprehensive summary
        summary = {
            'period': period,
            'portfolio_value': portfolio_value,
            'cash_balance': self.portfolio.get_cash_balance(),
            'cumulative_return': cumulative_return,
            'sharpe_ratio': sharpe_ratio,
            'risk_metrics': risk_metrics,
            'trading_performance': trading_performance,
            'exposure': exposure,
            'total_trades': sum(metrics['trades'] for metrics in trading_performance.values()),
            'total_trading_pnl': sum(metrics['pnl'] for metrics in trading_performance.values()),
            'active_positions': len(self.trader.get_active_positions()),
            'returns_count': len(returns)
        }
        
        return summary
    
    def generate_performance_chart(self, returns: List[decimal.Decimal], period: str = 'inception') -> Dict:
        """
        Generate Chart.js configuration for portfolio performance visualization.
        
        This method creates a Chart.js line chart configuration that displays
        cumulative portfolio returns over time. The configuration is returned
        as a Python dictionary that can be serialized to JSON for frontend use.
        
        Chart Configuration Features:
        - Line chart with smooth curves (tension: 0.1)
        - Blue color scheme suitable for light/dark themes
        - Responsive design with proper scaling
        - Professional styling for institutional reporting
        - Cumulative returns displayed as percentage
        
        Args:
            returns (List[decimal.Decimal]): List of period returns
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            Dict: Chart.js configuration dictionary
        
        Raises:
            ValueError: If period is not supported or returns are empty.
        
        Note:
            The returned configuration is compatible with Chart.js v3+ and
            can be directly used in frontend applications after JSON serialization.
        """
        # Validate inputs
        if not returns:
            raise ValueError("Returns list cannot be empty")
        
        if period not in ['inception', 'ytd', 'mtd']:
            raise ValueError(f"Period must be 'inception', 'ytd', or 'mtd', got {period}")
        
        # Filter returns by period
        filtered_returns = self._filter_returns_by_period(returns, period)
        
        if not filtered_returns:
            raise ValueError(f"No returns available for period: {period}")
        
        # Calculate cumulative returns at each point
        cumulative_values = []
        cumulative_value = decimal.Decimal('1.0')
        
        for return_value in filtered_returns:
            cumulative_value *= (decimal.Decimal('1') + return_value)
            cumulative_values.append(float(cumulative_value - decimal.Decimal('1')) * 100)  # Convert to percentage
        
        # Generate period labels
        labels = self._calculate_period_labels(len(filtered_returns), period)
        
        # Create Chart.js configuration
        chart_config = {
            'type': 'line',
            'data': {
                'labels': labels,
                'datasets': [{
                    'label': 'Cumulative Returns',
                    'data': cumulative_values,
                    'borderColor': 'rgb(75, 192, 192)',
                    'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                    'tension': 0.1,
                    'fill': True,
                    'pointRadius': 2,
                    'pointHoverRadius': 4
                }]
            },
            'options': {
                'responsive': True,
                'maintainAspectRatio': False,
                'plugins': {
                    'title': {
                        'display': True,
                        'text': f'Portfolio Performance - {period.upper()}',
                        'font': {'size': 16, 'weight': 'bold'}
                    },
                    'legend': {
                        'display': True,
                        'position': 'top'
                    },
                    'tooltip': {
                        'mode': 'index',
                        'intersect': False,
                        'callbacks': {
                            'label': 'function(context) { return context.dataset.label + ": " + context.parsed.y.toFixed(2) + "%"; }'
                        }
                    }
                },
                'scales': {
                    'x': {
                        'title': {
                            'display': True,
                            'text': 'Time Period'
                        },
                        'grid': {'display': True}
                    },
                    'y': {
                        'beginAtZero': False,
                        'title': {
                            'display': True,
                            'text': 'Return (%)'
                        },
                        'grid': {'display': True},
                        'ticks': {
                            'callback': 'function(value) { return value.toFixed(1) + "%"; }'
                        }
                    }
                },
                'interaction': {
                    'intersect': False,
                    'mode': 'index'
                }
            }
        }
        
        return chart_config
    
    def _filter_returns_by_period(self, returns: List[decimal.Decimal], period: str) -> List[decimal.Decimal]:
        """
        Filter returns by time period for performance analysis.
        
        This helper method filters returns based on the specified time period.
        It supports 'inception' (all returns), 'ytd' (year-to-date), and 'mtd'
        (month-to-date) filtering for flexible performance reporting.
        
        Args:
            returns (List[decimal.Decimal]): List of returns to filter
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            List[decimal.Decimal]: Filtered returns for the specified period
        
        Raises:
            ValueError: If period is not supported.
        """
        if period == 'inception':
            return returns
        elif period == 'ytd':
            # Return last 252 periods (1 year)
            return returns[-TRADING_DAYS_PER_YEAR:] if len(returns) > TRADING_DAYS_PER_YEAR else returns
        elif period == 'mtd':
            # Return last 21 periods (1 month)
            return returns[-TRADING_DAYS_PER_MONTH:] if len(returns) > TRADING_DAYS_PER_MONTH else returns
        else:
            raise ValueError(f"Invalid period: {period}. Must be 'inception', 'ytd', or 'mtd'")
    
    def _filter_trades_by_period(self, trades: List[Dict], period: str) -> List[Dict]:
        """
        Filter trades by time period for performance analysis.
        
        This helper method filters trade history based on the specified time period
        using entry and exit timestamps. It supports flexible period filtering
        for trading performance analysis.
        
        Args:
            trades (List[Dict]): List of trade records
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            List[Dict]: Filtered trades for the specified period
        
        Raises:
            ValueError: If period is not supported.
        """
        if period == 'inception':
            return trades
        elif period == 'ytd':
            # Filter trades from last 252 periods
            cutoff_time = max(0, self.risk_dashboard._update_counter - TRADING_DAYS_PER_YEAR)
            return [trade for trade in trades if trade.get('exit_time', 0) >= cutoff_time]
        elif period == 'mtd':
            # Filter trades from last 21 periods
            cutoff_time = max(0, self.risk_dashboard._update_counter - TRADING_DAYS_PER_MONTH)
            return [trade for trade in trades if trade.get('exit_time', 0) >= cutoff_time]
        else:
            raise ValueError(f"Invalid period: {period}. Must be 'inception', 'ytd', or 'mtd'")
    
    def _calculate_period_labels(self, num_periods: int, period: str) -> List[str]:
        """
        Generate period labels for chart visualization.
        
        This helper method generates appropriate labels for chart axes based
        on the number of periods and the time period type. It provides
        meaningful labels for different reporting periods.
        
        Args:
            num_periods (int): Number of periods to label
            period (str): Time period type ('inception', 'ytd', 'mtd')
        
        Returns:
            List[str]: List of period labels for chart display
        """
        if period == 'inception':
            return [f'Day {i+1}' for i in range(num_periods)]
        elif period == 'ytd':
            return [f'Day {i+1}' for i in range(num_periods)]
        elif period == 'mtd':
            return [f'Day {i+1}' for i in range(num_periods)]
        else:
            return [f'Period {i+1}' for i in range(num_periods)]
    
    def clear_cache(self) -> None:
        """
        Clear the Sharpe ratio cache.
        
        This method clears all cached Sharpe ratio calculations, forcing
        recalculation on the next Sharpe ratio request. Useful for testing
        or when risk parameters change significantly.
        """
        self._sharpe_cache.clear()
    
    def get_performance_statistics(self, period: str = 'inception') -> Dict[str, decimal.Decimal]:
        """
        Get comprehensive performance statistics for the specified period.
        
        This method provides detailed performance statistics including mean return,
        volatility, Sharpe ratio, and cumulative returns for comprehensive
        performance analysis and reporting.
        
        Args:
            period (str): Time period filter ('inception', 'ytd', 'mtd')
        
        Returns:
            Dict[str, decimal.Decimal]: Statistics dictionary with performance metrics
        
        Raises:
            ValueError: If period is not supported.
        """
        # Get timestamped returns from risk dashboard
        timestamped_returns = self.risk_dashboard.get_timestamped_returns()
        returns = [item['value'] for item in timestamped_returns]
        
        # Filter returns by period
        filtered_returns = self._filter_returns_by_period(returns, period)
        
        if not filtered_returns:
            return {
                'mean_return': decimal.Decimal('0'),
                'volatility': decimal.Decimal('0'),
                'sharpe_ratio': decimal.Decimal('0'),
                'cumulative_return': decimal.Decimal('0'),
                'count': decimal.Decimal('0')
            }
        
        # Calculate statistics
        mean_return = sum(filtered_returns) / decimal.Decimal(str(len(filtered_returns)))
        volatility = PortfolioManager.calculate_volatility(filtered_returns)
        sharpe_ratio = self.calculate_sharpe_ratio(filtered_returns, DEFAULT_RISK_FREE_RATE, period)
        cumulative_return = self.calculate_cumulative_returns(filtered_returns, period)
        
        return {
            'mean_return': mean_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'cumulative_return': cumulative_return,
            'count': decimal.Decimal(str(len(filtered_returns)))
        }
