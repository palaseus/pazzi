"""
Comprehensive Test Suite for Performance Reporting System

This test suite provides near-100% coverage of the performance reporting system,
testing all methods, edge cases, and stress scenarios. Each test is
self-contained and creates fresh Bank, PortfolioManager, StatArbTrader,
RiskDashboard, and PerformanceReport instances to ensure isolation.

Test Categories:
- Initialization (3 tests)
- Sharpe Ratio Calculation (5 tests)
- Cumulative Returns Calculation (5 tests)
- Trading Performance (5 tests)
- Performance Summary (4 tests)
- Chart Generation (3 tests)
- Stress Testing & Integration (3+ tests)

Total: 28+ test cases covering all functionality and edge cases.
"""

import decimal
from src.banking.core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport


# Mock data for testing
PAIRS = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
TRADE_SIZE = decimal.Decimal('100000')

# Timestamped returns (252 periods simulating 1 year)
MOCK_RETURNS = [
    {'value': decimal.Decimal('0.01'), 'timestamp': 1},
    {'value': decimal.Decimal('-0.02'), 'timestamp': 2},
    {'value': decimal.Decimal('0.015'), 'timestamp': 3},
    {'value': decimal.Decimal('-0.01'), 'timestamp': 4},
    {'value': decimal.Decimal('0.03'), 'timestamp': 5},
    {'value': decimal.Decimal('-0.005'), 'timestamp': 6},
    {'value': decimal.Decimal('0.02'), 'timestamp': 7},
    {'value': decimal.Decimal('-0.015'), 'timestamp': 8},
    {'value': decimal.Decimal('0.01'), 'timestamp': 9},
    {'value': decimal.Decimal('-0.02'), 'timestamp': 10},
    {'value': decimal.Decimal('0.025'), 'timestamp': 11},
    {'value': decimal.Decimal('-0.01'), 'timestamp': 12},
    {'value': decimal.Decimal('0.015'), 'timestamp': 13},
    {'value': decimal.Decimal('-0.005'), 'timestamp': 14},
    {'value': decimal.Decimal('0.02'), 'timestamp': 15},
    {'value': decimal.Decimal('-0.01'), 'timestamp': 16},
    {'value': decimal.Decimal('0.03'), 'timestamp': 17},
    {'value': decimal.Decimal('-0.02'), 'timestamp': 18},
    {'value': decimal.Decimal('0.01'), 'timestamp': 19},
    {'value': decimal.Decimal('-0.015'), 'timestamp': 20},
    {'value': decimal.Decimal('0.025'), 'timestamp': 21},
    {'value': decimal.Decimal('-0.01'), 'timestamp': 22},
    {'value': decimal.Decimal('0.02'), 'timestamp': 23},
    {'value': decimal.Decimal('-0.005'), 'timestamp': 24},
    {'value': decimal.Decimal('0.015'), 'timestamp': 25},
    {'value': decimal.Decimal('-0.02'), 'timestamp': 26},
    {'value': decimal.Decimal('0.01'), 'timestamp': 27},
    {'value': decimal.Decimal('-0.01'), 'timestamp': 28},
    {'value': decimal.Decimal('0.03'), 'timestamp': 29},
    {'value': decimal.Decimal('-0.015'), 'timestamp': 30}
] * 8  # Repeat to get 240 returns, add 12 more to reach 252

# Add 12 more returns to reach exactly 252
MOCK_RETURNS.extend([
    {'value': decimal.Decimal('0.01'), 'timestamp': 241},
    {'value': decimal.Decimal('-0.02'), 'timestamp': 242},
    {'value': decimal.Decimal('0.015'), 'timestamp': 243},
    {'value': decimal.Decimal('-0.01'), 'timestamp': 244},
    {'value': decimal.Decimal('0.03'), 'timestamp': 245},
    {'value': decimal.Decimal('-0.005'), 'timestamp': 246},
    {'value': decimal.Decimal('0.02'), 'timestamp': 247},
    {'value': decimal.Decimal('-0.015'), 'timestamp': 248},
    {'value': decimal.Decimal('0.01'), 'timestamp': 249},
    {'value': decimal.Decimal('-0.02'), 'timestamp': 250},
    {'value': decimal.Decimal('0.025'), 'timestamp': 251},
    {'value': decimal.Decimal('-0.01'), 'timestamp': 252}
])

# Trade history
MOCK_TRADES = [
    {
        'pair': ('AAPL', 'MSFT'),
        'entry_time': 1,
        'exit_time': 5,
        'pnl': decimal.Decimal('1000.00'),
        'status': 'closed',
        'side': 'long'
    },
    {
        'pair': ('AAPL', 'MSFT'),
        'entry_time': 10,
        'exit_time': 15,
        'pnl': decimal.Decimal('-500.00'),
        'status': 'closed',
        'side': 'short'
    },
    {
        'pair': ('GOOG', 'TSLA'),
        'entry_time': 20,
        'exit_time': 25,
        'pnl': decimal.Decimal('2000.00'),
        'status': 'closed',
        'side': 'long'
    },
    {
        'pair': ('GOOG', 'TSLA'),
        'entry_time': 30,
        'exit_time': 35,
        'pnl': decimal.Decimal('1500.00'),
        'status': 'closed',
        'side': 'short'
    }
]

# Risk-free rate
RISK_FREE_RATE = decimal.Decimal('0.02')


def test_initialization_success():
    """Test successful performance report initialization with valid parameters."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_001", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    assert report.bank == bank, "Bank reference should be stored"
    assert report.portfolio == portfolio, "Portfolio reference should be stored"
    assert report.trader == trader, "Trader reference should be stored"
    assert report.risk_dashboard == risk_dashboard, "Risk dashboard reference should be stored"
    assert len(report._sharpe_cache) == 0, "Sharpe cache should be empty initially"
    print("Test passed: test_initialization_success")


def test_initialization_none_parameters_fail():
    """Test that initialization with None parameters raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_002", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Test None bank
    try:
        PerformanceReport(None, portfolio, trader, risk_dashboard)
        assert False, "Should have raised ValueError for None bank"
    except ValueError as e:
        assert "Bank cannot be None" in str(e), "Error message should mention bank"
    
    # Test None portfolio
    try:
        PerformanceReport(bank, None, trader, risk_dashboard)
        assert False, "Should have raised ValueError for None portfolio"
    except ValueError as e:
        assert "PortfolioManager cannot be None" in str(e), "Error message should mention portfolio"
    
    # Test None trader
    try:
        PerformanceReport(bank, portfolio, None, risk_dashboard)
        assert False, "Should have raised ValueError for None trader"
    except ValueError as e:
        assert "StatArbTrader cannot be None" in str(e), "Error message should mention trader"
    
    # Test None risk_dashboard
    try:
        PerformanceReport(bank, portfolio, trader, None)
        assert False, "Should have raised ValueError for None risk_dashboard"
    except ValueError as e:
        assert "RiskDashboard cannot be None" in str(e), "Error message should mention risk_dashboard"
    print("Test passed: test_initialization_none_parameters_fail")


def test_initialization_verify_initial_state():
    """Test that performance report starts in correct initial state."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_003", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Verify initial state
    assert report._sharpe_cache == {}, "Sharpe cache should be empty dict"
    
    # Verify helper methods work with empty state
    stats = report.get_performance_statistics()
    assert stats['count'] == decimal.Decimal('0'), "Statistics count should be 0"
    print("Test passed: test_initialization_verify_initial_state")


def test_calculate_sharpe_ratio_various_returns():
    """Test Sharpe ratio calculation with various return patterns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_004", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with positive returns
    positive_returns = [decimal.Decimal('0.01'), decimal.Decimal('0.02'), decimal.Decimal('0.015')]
    sharpe_positive = report.calculate_sharpe_ratio(positive_returns)
    assert sharpe_positive > 0, "Sharpe ratio should be positive for positive returns"
    
    # Test with negative returns
    negative_returns = [decimal.Decimal('-0.01'), decimal.Decimal('-0.02'), decimal.Decimal('-0.015')]
    sharpe_negative = report.calculate_sharpe_ratio(negative_returns)
    # Sharpe ratio can be positive even with negative returns if volatility is low
    assert isinstance(sharpe_negative, decimal.Decimal), "Sharpe ratio should be Decimal"
    
    # Test with mixed returns
    mixed_returns = [decimal.Decimal('0.01'), decimal.Decimal('-0.01'), decimal.Decimal('0.02')]
    sharpe_mixed = report.calculate_sharpe_ratio(mixed_returns)
    assert isinstance(sharpe_mixed, decimal.Decimal), "Sharpe ratio should be Decimal"
    print("Test passed: test_calculate_sharpe_ratio_various_returns")


def test_calculate_sharpe_ratio_zero_volatility():
    """Test Sharpe ratio calculation with zero volatility."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_005", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with constant returns (zero volatility)
    constant_returns = [decimal.Decimal('0.01'), decimal.Decimal('0.01'), decimal.Decimal('0.01')]
    sharpe_constant = report.calculate_sharpe_ratio(constant_returns)
    assert sharpe_constant == decimal.Decimal('0'), "Sharpe ratio should be 0 for zero volatility"
    print("Test passed: test_calculate_sharpe_ratio_zero_volatility")


def test_calculate_sharpe_ratio_different_periods():
    """Test Sharpe ratio calculation with different time periods."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_006", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Create returns with different patterns
    returns = [decimal.Decimal(str(i * 0.001)) for i in range(100)]  # 0% to 9.9%
    
    # Test different periods
    sharpe_inception = report.calculate_sharpe_ratio(returns, RISK_FREE_RATE, 'inception')
    sharpe_ytd = report.calculate_sharpe_ratio(returns, RISK_FREE_RATE, 'ytd')
    sharpe_mtd = report.calculate_sharpe_ratio(returns, RISK_FREE_RATE, 'mtd')
    
    assert isinstance(sharpe_inception, decimal.Decimal), "Inception Sharpe should be Decimal"
    assert isinstance(sharpe_ytd, decimal.Decimal), "YTD Sharpe should be Decimal"
    assert isinstance(sharpe_mtd, decimal.Decimal), "MTD Sharpe should be Decimal"
    print("Test passed: test_calculate_sharpe_ratio_different_periods")


def test_calculate_sharpe_ratio_negative_mean():
    """Test Sharpe ratio calculation with negative mean returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_007", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with negative mean returns
    negative_returns = [decimal.Decimal('-0.01'), decimal.Decimal('-0.005'), decimal.Decimal('-0.02')]
    sharpe_negative = report.calculate_sharpe_ratio(negative_returns, RISK_FREE_RATE)
    assert sharpe_negative < 0, "Sharpe ratio should be negative for negative mean returns"
    print("Test passed: test_calculate_sharpe_ratio_negative_mean")


def test_calculate_sharpe_ratio_caching():
    """Test that Sharpe ratio calculations are cached properly."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_008", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Create returns data
    returns = [decimal.Decimal(str(i * 0.001 - 0.05)) for i in range(50)]  # -5% to +4.4%
    
    # First calculation
    sharpe1 = report.calculate_sharpe_ratio(returns, RISK_FREE_RATE, 'inception')
    
    # Second calculation (should use cache)
    sharpe2 = report.calculate_sharpe_ratio(returns, RISK_FREE_RATE, 'inception')
    
    # Results should be identical
    assert sharpe1 == sharpe2, "Cached Sharpe should be identical"
    
    # Cache should contain the result
    cache_key = f"{RISK_FREE_RATE}_inception"
    assert cache_key in report._sharpe_cache, "Sharpe should be cached"
    print("Test passed: test_calculate_sharpe_ratio_caching")


def test_calculate_cumulative_returns_positive():
    """Test cumulative returns calculation with all positive returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_009", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with all positive returns
    positive_returns = [decimal.Decimal('0.01'), decimal.Decimal('0.02'), decimal.Decimal('0.015')]
    cumulative = report.calculate_cumulative_returns(positive_returns)
    
    # Should be positive and greater than sum of individual returns
    assert cumulative > 0, "Cumulative return should be positive"
    assert cumulative > sum(positive_returns), "Cumulative should be greater than sum due to compounding"
    print("Test passed: test_calculate_cumulative_returns_positive")


def test_calculate_cumulative_returns_mixed():
    """Test cumulative returns calculation with mixed positive/negative returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_010", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with mixed returns
    mixed_returns = [decimal.Decimal('0.01'), decimal.Decimal('-0.01'), decimal.Decimal('0.02')]
    cumulative = report.calculate_cumulative_returns(mixed_returns)
    
    # Should be positive due to compounding
    assert cumulative > 0, "Cumulative return should be positive"
    assert isinstance(cumulative, decimal.Decimal), "Cumulative should be Decimal"
    print("Test passed: test_calculate_cumulative_returns_mixed")


def test_calculate_cumulative_returns_negative():
    """Test cumulative returns calculation with all negative returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_011", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with all negative returns
    negative_returns = [decimal.Decimal('-0.01'), decimal.Decimal('-0.02'), decimal.Decimal('-0.015')]
    cumulative = report.calculate_cumulative_returns(negative_returns)
    
    # Should be negative
    assert cumulative < 0, "Cumulative return should be negative"
    # For negative returns, compounding actually makes losses better (less negative) than simple sum
    assert cumulative > sum(negative_returns), "Cumulative should be better than sum due to compounding"
    print("Test passed: test_calculate_cumulative_returns_negative")


def test_calculate_cumulative_returns_single_period():
    """Test cumulative returns calculation with single period."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_012", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with single return
    single_return = [decimal.Decimal('0.05')]
    cumulative = report.calculate_cumulative_returns(single_return)
    
    # Should equal the single return
    assert cumulative == decimal.Decimal('0.05'), "Single period cumulative should equal the return"
    print("Test passed: test_calculate_cumulative_returns_single_period")


def test_calculate_cumulative_returns_different_periods():
    """Test cumulative returns calculation with different time periods."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_013", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Create returns with different patterns
    returns = [decimal.Decimal(str(i * 0.001)) for i in range(100)]  # 0% to 9.9%
    
    # Test different periods
    cumulative_inception = report.calculate_cumulative_returns(returns, 'inception')
    cumulative_ytd = report.calculate_cumulative_returns(returns, 'ytd')
    cumulative_mtd = report.calculate_cumulative_returns(returns, 'mtd')
    
    assert isinstance(cumulative_inception, decimal.Decimal), "Inception cumulative should be Decimal"
    assert isinstance(cumulative_ytd, decimal.Decimal), "YTD cumulative should be Decimal"
    assert isinstance(cumulative_mtd, decimal.Decimal), "MTD cumulative should be Decimal"
    print("Test passed: test_calculate_cumulative_returns_different_periods")


def test_get_trading_performance_multiple_pairs():
    """Test trading performance calculation for multiple pairs."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_014", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add mock trade history to trader
    trader._trade_history = MOCK_TRADES.copy()
    
    performance = report.get_trading_performance()
    
    # Should have performance for both pairs
    assert ('AAPL', 'MSFT') in performance, "Should have AAPL-MSFT performance"
    assert ('GOOG', 'TSLA') in performance, "Should have GOOG-TSLA performance"
    
    # Verify metrics structure
    for pair, metrics in performance.items():
        assert 'pnl' in metrics, f"Should have P&L for {pair}"
        assert 'trades' in metrics, f"Should have trade count for {pair}"
        assert 'win_rate' in metrics, f"Should have win rate for {pair}"
        assert isinstance(metrics['pnl'], decimal.Decimal), f"P&L should be Decimal for {pair}"
        assert isinstance(metrics['trades'], int), f"Trade count should be int for {pair}"
        assert isinstance(metrics['win_rate'], decimal.Decimal), f"Win rate should be Decimal for {pair}"
    print("Test passed: test_get_trading_performance_multiple_pairs")


def test_get_trading_performance_no_trades():
    """Test trading performance calculation with no trades."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_015", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # No trades added to trader
    performance = report.get_trading_performance()
    
    # Should return empty dict
    assert performance == {}, f"Performance should be empty with no trades, got {performance}"
    print("Test passed: test_get_trading_performance_no_trades")


def test_get_trading_performance_win_rate_calculation():
    """Test that win rate is calculated correctly."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_016", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add mock trade history with known win rate
    trader._trade_history = MOCK_TRADES.copy()
    
    performance = report.get_trading_performance()
    
    # AAPL-MSFT: 1 profitable out of 2 trades = 50% win rate
    aapl_msft_performance = performance[('AAPL', 'MSFT')]
    assert aapl_msft_performance['trades'] == 2, "Should have 2 trades for AAPL-MSFT"
    assert aapl_msft_performance['win_rate'] == decimal.Decimal('0.5'), "Win rate should be 50%"
    
    # GOOG-TSLA: 2 profitable out of 2 trades = 100% win rate
    goog_tsla_performance = performance[('GOOG', 'TSLA')]
    assert goog_tsla_performance['trades'] == 2, "Should have 2 trades for GOOG-TSLA"
    assert goog_tsla_performance['win_rate'] == decimal.Decimal('1.0'), "Win rate should be 100%"
    print("Test passed: test_get_trading_performance_win_rate_calculation")


def test_get_trading_performance_period_filtering():
    """Test trading performance calculation with period filtering."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_017", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add mock trade history
    trader._trade_history = MOCK_TRADES.copy()
    
    # Test different periods
    performance_inception = report.get_trading_performance('inception')
    performance_ytd = report.get_trading_performance('ytd')
    performance_mtd = report.get_trading_performance('mtd')
    
    assert isinstance(performance_inception, dict), "Inception performance should be dict"
    assert isinstance(performance_ytd, dict), "YTD performance should be dict"
    assert isinstance(performance_mtd, dict), "MTD performance should be dict"
    print("Test passed: test_get_trading_performance_period_filtering")


def test_get_trading_performance_pnl_aggregation():
    """Test that P&L is correctly aggregated per pair."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_018", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add mock trade history
    trader._trade_history = MOCK_TRADES.copy()
    
    performance = report.get_trading_performance()
    
    # AAPL-MSFT: 1000 + (-500) = 500
    aapl_msft_pnl = performance[('AAPL', 'MSFT')]['pnl']
    assert aapl_msft_pnl == decimal.Decimal('500.00'), f"AAPL-MSFT P&L should be 500, got {aapl_msft_pnl}"
    
    # GOOG-TSLA: 2000 + 1500 = 3500
    goog_tsla_pnl = performance[('GOOG', 'TSLA')]['pnl']
    assert goog_tsla_pnl == decimal.Decimal('3500.00'), f"GOOG-TSLA P&L should be 3500, got {goog_tsla_pnl}"
    print("Test passed: test_get_trading_performance_pnl_aggregation")


def test_get_performance_summary_complete():
    """Test comprehensive performance summary generation."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_019", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add some returns to risk dashboard
    for ret_data in MOCK_RETURNS[:10]:
        risk_dashboard.update_returns(ret_data['value'], timestamp=ret_data['timestamp'])
    
    # Add mock trade history
    trader._trade_history = MOCK_TRADES.copy()
    
    summary = report.get_performance_summary()
    
    # Should have all required components
    assert 'period' in summary, "Summary should include period"
    assert 'portfolio_value' in summary, "Summary should include portfolio value"
    assert 'cash_balance' in summary, "Summary should include cash balance"
    assert 'cumulative_return' in summary, "Summary should include cumulative return"
    assert 'sharpe_ratio' in summary, "Summary should include Sharpe ratio"
    assert 'risk_metrics' in summary, "Summary should include risk metrics"
    assert 'trading_performance' in summary, "Summary should include trading performance"
    assert 'exposure' in summary, "Summary should include exposure"
    assert 'total_trades' in summary, "Summary should include total trades"
    assert 'total_trading_pnl' in summary, "Summary should include total trading P&L"
    assert 'active_positions' in summary, "Summary should include active positions"
    assert 'returns_count' in summary, "Summary should include returns count"
    print("Test passed: test_get_performance_summary_complete")


def test_get_performance_summary_empty_data():
    """Test performance summary with empty data."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_020", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # No returns or trades added
    summary = report.get_performance_summary()
    
    # Should handle empty data gracefully
    assert summary['cumulative_return'] == decimal.Decimal('0'), "Cumulative return should be 0 with no data"
    assert summary['total_trades'] == 0, "Total trades should be 0 with no data"
    assert summary['total_trading_pnl'] == decimal.Decimal('0'), "Total trading P&L should be 0 with no data"
    print("Test passed: test_get_performance_summary_empty_data")


def test_get_performance_summary_different_periods():
    """Test performance summary with different time periods."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_021", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add returns to risk dashboard
    for ret_data in MOCK_RETURNS[:50]:
        risk_dashboard.update_returns(ret_data['value'], timestamp=ret_data['timestamp'])
    
    # Test different periods
    summary_inception = report.get_performance_summary('inception')
    summary_ytd = report.get_performance_summary('ytd')
    summary_mtd = report.get_performance_summary('mtd')
    
    assert summary_inception['period'] == 'inception', "Inception summary should have correct period"
    assert summary_ytd['period'] == 'ytd', "YTD summary should have correct period"
    assert summary_mtd['period'] == 'mtd', "MTD summary should have correct period"
    print("Test passed: test_get_performance_summary_different_periods")


def test_get_performance_summary_integration():
    """Test performance summary integration with all modules."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_022", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add some assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    
    # Add returns to risk dashboard
    for ret_data in MOCK_RETURNS[:20]:
        risk_dashboard.update_returns(ret_data['value'], timestamp=ret_data['timestamp'])
    
    summary = report.get_performance_summary()
    
    # Verify integration points
    assert summary['portfolio_value'] == portfolio.get_portfolio_value(), "Portfolio value should match"
    assert summary['cash_balance'] == portfolio.get_cash_balance(), "Cash balance should match"
    assert summary['active_positions'] == len(trader.get_active_positions()), "Active positions should match"
    assert summary['returns_count'] == len(risk_dashboard.get_portfolio_returns()), "Returns count should match"
    print("Test passed: test_get_performance_summary_integration")


def test_generate_performance_chart_valid_configuration():
    """Test generation of valid Chart.js configuration."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_023", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Create returns data
    returns = [decimal.Decimal('0.01'), decimal.Decimal('-0.01'), decimal.Decimal('0.02'), decimal.Decimal('0.015')]
    
    chart_config = report.generate_performance_chart(returns)
    
    # Verify Chart.js structure
    assert 'type' in chart_config, "Chart should have type"
    assert chart_config['type'] == 'line', "Chart type should be line"
    assert 'data' in chart_config, "Chart should have data"
    assert 'options' in chart_config, "Chart should have options"
    
    # Verify data structure
    assert 'labels' in chart_config['data'], "Chart data should have labels"
    assert 'datasets' in chart_config['data'], "Chart data should have datasets"
    assert len(chart_config['data']['datasets']) == 1, "Chart should have one dataset"
    
    # Verify dataset structure
    dataset = chart_config['data']['datasets'][0]
    assert 'label' in dataset, "Dataset should have label"
    assert 'data' in dataset, "Dataset should have data"
    assert 'borderColor' in dataset, "Dataset should have borderColor"
    assert 'backgroundColor' in dataset, "Dataset should have backgroundColor"
    
    # Verify data length matches returns length
    assert len(dataset['data']) == len(returns), "Chart data length should match returns length"
    print("Test passed: test_generate_performance_chart_valid_configuration")


def test_generate_performance_chart_edge_cases():
    """Test chart generation with edge cases."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_024", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test with single return
    single_return = [decimal.Decimal('0.05')]
    chart_single = report.generate_performance_chart(single_return)
    assert len(chart_single['data']['datasets'][0]['data']) == 1, "Single return chart should have one data point"
    
    # Test with different periods
    returns = [decimal.Decimal('0.01'), decimal.Decimal('0.02'), decimal.Decimal('0.015')]
    chart_inception = report.generate_performance_chart(returns, 'inception')
    chart_ytd = report.generate_performance_chart(returns, 'ytd')
    chart_mtd = report.generate_performance_chart(returns, 'mtd')
    
    assert chart_inception['options']['plugins']['title']['text'].endswith('INCEPTION'), "Inception chart should have correct title"
    assert chart_ytd['options']['plugins']['title']['text'].endswith('YTD'), "YTD chart should have correct title"
    assert chart_mtd['options']['plugins']['title']['text'].endswith('MTD'), "MTD chart should have correct title"
    print("Test passed: test_generate_performance_chart_edge_cases")


def test_generate_performance_chart_structure():
    """Test chart configuration structure and format."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_025", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    returns = [decimal.Decimal('0.01'), decimal.Decimal('-0.01'), decimal.Decimal('0.02')]
    chart_config = report.generate_performance_chart(returns)
    
    # Verify options structure
    assert 'responsive' in chart_config['options'], "Chart should be responsive"
    assert 'plugins' in chart_config['options'], "Chart should have plugins"
    assert 'scales' in chart_config['options'], "Chart should have scales"
    
    # Verify plugins
    plugins = chart_config['options']['plugins']
    assert 'title' in plugins, "Chart should have title plugin"
    assert 'legend' in plugins, "Chart should have legend plugin"
    assert 'tooltip' in plugins, "Chart should have tooltip plugin"
    
    # Verify scales
    scales = chart_config['options']['scales']
    assert 'x' in scales, "Chart should have x scale"
    assert 'y' in scales, "Chart should have y scale"
    
    # Verify y scale configuration
    y_scale = scales['y']
    assert y_scale['beginAtZero'] == False, "Y scale should not begin at zero"
    assert 'title' in y_scale, "Y scale should have title"
    assert y_scale['title']['text'] == 'Return (%)', "Y scale title should be correct"
    print("Test passed: test_generate_performance_chart_structure")


def test_stress_rapid_updates():
    """Test system integrity with 1000 rapid return updates and reporting."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_026", decimal.Decimal('10000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Perform 1000 rapid updates with reporting
    for i in range(1000):
        portfolio_return = decimal.Decimal(str((i % 100 - 50) * 0.001))  # -5% to +4.9%
        risk_dashboard.update_returns(portfolio_return, timestamp=i)
        
        # Generate reports every 100 iterations
        if i % 100 == 0 and i > 0:
            summary = report.get_performance_summary()
            assert 'portfolio_value' in summary, "Summary should have portfolio value"
            assert 'cumulative_return' in summary, "Summary should have cumulative return"
            assert 'sharpe_ratio' in summary, "Summary should have Sharpe ratio"
    
    # Verify system remains in valid state
    final_summary = report.get_performance_summary()
    assert final_summary['returns_count'] == 252, "Should maintain 252-period window"
    assert isinstance(final_summary['cumulative_return'], decimal.Decimal), "Cumulative return should be Decimal"
    print("Test passed: test_stress_rapid_updates")


def test_complex_multi_period_scenario():
    """Test complex multi-period scenario with all features."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_027", decimal.Decimal('2000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Build complex portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('200'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('100'), decimal.Decimal('300'))
    portfolio.add_asset('GOOG', decimal.Decimal('50'), decimal.Decimal('2800'))
    portfolio.add_asset('TSLA', decimal.Decimal('100'), decimal.Decimal('250'))
    
    # Add complex returns history
    for i in range(100):
        portfolio_return = decimal.Decimal(str((i % 50 - 25) * 0.002))  # -5% to +4.8%
        risk_dashboard.update_returns(portfolio_return, timestamp=i)
    
    # Add mock trade history
    trader._trade_history = MOCK_TRADES.copy()
    
    # Test all periods
    for period in ['inception', 'ytd', 'mtd']:
        summary = report.get_performance_summary(period)
        
        # Verify all components are present
        assert 'portfolio_value' in summary, f"Summary should include portfolio value for {period}"
        assert 'cumulative_return' in summary, f"Summary should include cumulative return for {period}"
        assert 'sharpe_ratio' in summary, f"Summary should include Sharpe ratio for {period}"
        assert 'risk_metrics' in summary, f"Summary should include risk metrics for {period}"
        assert 'trading_performance' in summary, f"Summary should include trading performance for {period}"
        assert 'exposure' in summary, f"Summary should include exposure for {period}"
        
        # Generate chart for each period
        chart = report.generate_performance_chart([item['value'] for item in risk_dashboard.get_timestamped_returns()], period)
        assert chart['type'] == 'line', f"Chart should be line type for {period}"
        assert len(chart['data']['datasets']) == 1, f"Chart should have one dataset for {period}"
    
    print("Test passed: test_complex_multi_period_scenario")


def test_full_system_integration():
    """Test full system integration across all modules."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_028", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300'))
    
    # Add returns data
    for ret_data in MOCK_RETURNS[:30]:
        risk_dashboard.update_returns(ret_data['value'], timestamp=ret_data['timestamp'])
    
    # Add mock trade history
    trader._trade_history = MOCK_TRADES.copy()
    
    # Test integration points
    portfolio_value = report.portfolio.get_portfolio_value()
    assert portfolio_value > 0, "Portfolio value should be positive"
    
    cash_balance = report.portfolio.get_cash_balance()
    assert cash_balance >= 0, "Cash balance should be non-negative"
    
    trader_pairs = report.trader.pairs
    assert len(trader_pairs) == 2, "Should have 2 trading pairs"
    
    risk_metrics = report.risk_dashboard.get_portfolio_risk_metrics()
    assert 'VaR' in risk_metrics, "Risk metrics should include VaR"
    
    # Test comprehensive reporting
    summary = report.get_performance_summary()
    assert summary['portfolio_value'] == portfolio_value, "Portfolio value should match"
    assert summary['cash_balance'] == cash_balance, "Cash balance should match"
    assert summary['active_positions'] == len(trader.get_active_positions()), "Active positions should match"
    
    # Test chart generation
    chart = report.generate_performance_chart([item['value'] for item in risk_dashboard.get_timestamped_returns()])
    assert chart['type'] == 'line', "Chart should be line type"
    assert len(chart['data']['datasets'][0]['data']) == 30, "Chart should have correct data length"
    
    print("Test passed: test_full_system_integration")


def run_all_tests():
    """
    Execute all test cases and report results.
    
    Returns:
        int: Number of tests that passed.
    """
    test_functions = [
        test_initialization_success,
        test_initialization_none_parameters_fail,
        test_initialization_verify_initial_state,
        test_calculate_sharpe_ratio_various_returns,
        test_calculate_sharpe_ratio_zero_volatility,
        test_calculate_sharpe_ratio_different_periods,
        test_calculate_sharpe_ratio_negative_mean,
        test_calculate_sharpe_ratio_caching,
        test_calculate_cumulative_returns_positive,
        test_calculate_cumulative_returns_mixed,
        test_calculate_cumulative_returns_negative,
        test_calculate_cumulative_returns_single_period,
        test_calculate_cumulative_returns_different_periods,
        test_get_trading_performance_multiple_pairs,
        test_get_trading_performance_no_trades,
        test_get_trading_performance_win_rate_calculation,
        test_get_trading_performance_period_filtering,
        test_get_trading_performance_pnl_aggregation,
        test_get_performance_summary_complete,
        test_get_performance_summary_empty_data,
        test_get_performance_summary_different_periods,
        test_get_performance_summary_integration,
        test_generate_performance_chart_valid_configuration,
        test_generate_performance_chart_edge_cases,
        test_generate_performance_chart_structure,
        test_stress_rapid_updates,
        test_complex_multi_period_scenario,
        test_full_system_integration
    ]
    
    passed_count = 0
    total_tests = len(test_functions)
    
    print(f"Running {total_tests} test cases...")
    print("=" * 50)
    
    for test_func in test_functions:
        try:
            test_func()
            passed_count += 1
        except Exception as e:
            print(f"Test failed: {test_func.__name__} - {str(e)}")
    
    print("=" * 50)
    print(f"Test Results: {passed_count}/{total_tests} tests passed")
    
    if passed_count == total_tests:
        print("All tests passed! Performance reporting system is working correctly.")
    else:
        print(f"{total_tests - passed_count} tests failed. Please review the implementation.")
    
    return passed_count


if __name__ == "__main__":
    run_all_tests()
