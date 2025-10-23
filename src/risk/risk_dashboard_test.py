"""
Comprehensive Test Suite for Risk Management Dashboard

This test suite provides near-100% coverage of the risk management dashboard,
testing all methods, edge cases, and stress scenarios. Each test is
self-contained and creates fresh Bank, PortfolioManager, StatArbTrader,
and RiskDashboard instances to ensure isolation.

Test Categories:
- Initialization (3 tests)
- VaR Calculation (5 tests)
- Max Drawdown Calculation (4 tests)
- Exposure Calculation (4 tests)
- Portfolio Risk Metrics (3 tests)
- Trading Risk Metrics (3 tests)
- Returns Updates (3 tests)
- Stress Testing & Integration (3+ tests)

Total: 25+ test cases covering all functionality and edge cases.
"""

import decimal
from src.banking.core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.risk.risk_dashboard import RiskDashboard


# Mock data for testing
PAIRS = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
TRADE_SIZE = decimal.Decimal('100000')

# Portfolio returns (252 periods simulating 1 year)
PORTFOLIO_RETURNS = [
    decimal.Decimal('0.01'), decimal.Decimal('-0.02'), decimal.Decimal('0.015'),
    decimal.Decimal('-0.01'), decimal.Decimal('0.03'), decimal.Decimal('-0.005'),
    decimal.Decimal('0.02'), decimal.Decimal('-0.015'), decimal.Decimal('0.01'),
    decimal.Decimal('-0.02'), decimal.Decimal('0.025'), decimal.Decimal('-0.01'),
    decimal.Decimal('0.015'), decimal.Decimal('-0.005'), decimal.Decimal('0.02'),
    decimal.Decimal('-0.01'), decimal.Decimal('0.03'), decimal.Decimal('-0.02'),
    decimal.Decimal('0.01'), decimal.Decimal('-0.015'), decimal.Decimal('0.025'),
    decimal.Decimal('-0.01'), decimal.Decimal('0.02'), decimal.Decimal('-0.005'),
    decimal.Decimal('0.015'), decimal.Decimal('-0.02'), decimal.Decimal('0.01'),
    decimal.Decimal('-0.01'), decimal.Decimal('0.03'), decimal.Decimal('-0.015')
] * 8  # Repeat to get 240 returns, add 12 more to reach 252

# Add 12 more returns to reach exactly 252
PORTFOLIO_RETURNS.extend([
    decimal.Decimal('0.01'), decimal.Decimal('-0.02'), decimal.Decimal('0.015'),
    decimal.Decimal('-0.01'), decimal.Decimal('0.03'), decimal.Decimal('-0.005'),
    decimal.Decimal('0.02'), decimal.Decimal('-0.015'), decimal.Decimal('0.01'),
    decimal.Decimal('-0.02'), decimal.Decimal('0.025'), decimal.Decimal('-0.01')
])

# Pair spread returns
PAIR_RETURNS = {
    ('AAPL', 'MSFT'): [
        decimal.Decimal('0.005'), decimal.Decimal('-0.01'), decimal.Decimal('0.008'),
        decimal.Decimal('-0.005'), decimal.Decimal('0.012'), decimal.Decimal('-0.003'),
        decimal.Decimal('0.007'), decimal.Decimal('-0.008'), decimal.Decimal('0.005'),
        decimal.Decimal('-0.01'), decimal.Decimal('0.015'), decimal.Decimal('-0.005')
    ] * 20,  # 240 returns
    ('GOOG', 'TSLA'): [
        decimal.Decimal('0.01'), decimal.Decimal('-0.015'), decimal.Decimal('0.012'),
        decimal.Decimal('-0.008'), decimal.Decimal('0.018'), decimal.Decimal('-0.006'),
        decimal.Decimal('0.009'), decimal.Decimal('-0.012'), decimal.Decimal('0.008'),
        decimal.Decimal('-0.015'), decimal.Decimal('0.02'), decimal.Decimal('-0.008')
    ] * 20  # 240 returns
}

# Extreme scenarios for testing
CRASH_RETURNS = [decimal.Decimal('0.01')] * 10 + [decimal.Decimal('-0.50')]  # 50% crash
VOLATILE_RETURNS = [decimal.Decimal('0.05'), decimal.Decimal('-0.05')] * 20
CONSTANT_RETURNS = [decimal.Decimal('0.01')] * 30


def test_initialization_success():
    """Test successful dashboard initialization with valid parameters."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_001", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    assert dashboard.bank == bank, "Bank reference should be stored"
    assert dashboard.portfolio == portfolio, "Portfolio reference should be stored"
    assert dashboard.trader == trader, "Trader reference should be stored"
    assert len(dashboard._returns_history['portfolio_returns']) == 0, "Portfolio returns should be empty initially"
    assert len(dashboard._returns_history['pair_returns']) == 0, "Pair returns should be empty initially"
    assert len(dashboard._var_cache) == 0, "VaR cache should be empty initially"
    assert dashboard._update_counter == 0, "Update counter should start at 0"
    print("Test passed: test_initialization_success")


def test_initialization_none_parameters_fail():
    """Test that initialization with None parameters raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_002", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    
    # Test None bank
    try:
        RiskDashboard(None, portfolio, trader)
        assert False, "Should have raised ValueError for None bank"
    except ValueError as e:
        assert "Bank cannot be None" in str(e), "Error message should mention bank"
    
    # Test None portfolio
    try:
        RiskDashboard(bank, None, trader)
        assert False, "Should have raised ValueError for None portfolio"
    except ValueError as e:
        assert "PortfolioManager cannot be None" in str(e), "Error message should mention portfolio"
    
    # Test None trader
    try:
        RiskDashboard(bank, portfolio, None)
        assert False, "Should have raised ValueError for None trader"
    except ValueError as e:
        assert "StatArbTrader cannot be None" in str(e), "Error message should mention trader"
    print("Test passed: test_initialization_none_parameters_fail")


def test_initialization_verify_initial_state():
    """Test that dashboard starts in correct initial state."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_003", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Verify initial state
    assert dashboard._returns_history['portfolio_returns'] == [], "Portfolio returns should be empty list"
    assert dashboard._returns_history['pair_returns'] == {}, "Pair returns should be empty dict"
    assert dashboard._var_cache == {}, "VaR cache should be empty dict"
    assert dashboard._update_counter == 0, "Update counter should be 0"
    
    # Verify helper methods work with empty state
    returns = dashboard.get_portfolio_returns()
    assert returns == [], "get_portfolio_returns should return empty list"
    
    stats = dashboard.get_returns_statistics()
    assert stats['count'] == decimal.Decimal('0'), "Statistics count should be 0"
    print("Test passed: test_initialization_verify_initial_state")


def test_calculate_var_95_confidence():
    """Test VaR calculation at 95% confidence level."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_004", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add some returns data
    test_returns = [
        decimal.Decimal('-0.10'),  # -10%
        decimal.Decimal('-0.05'),  # -5%
        decimal.Decimal('-0.02'),  # -2%
        decimal.Decimal('0.01'),   # +1%
        decimal.Decimal('0.03'),   # +3%
        decimal.Decimal('0.05'),   # +5%
        decimal.Decimal('0.08'),   # +8%
        decimal.Decimal('0.10'),   # +10%
        decimal.Decimal('0.12'),   # +12%
        decimal.Decimal('0.15')    # +15%
    ]
    
    for ret in test_returns:
        dashboard.update_returns(ret)
    
    var_95 = dashboard.calculate_var(decimal.Decimal('0.95'))
    
    # VaR should be around 2% (5th percentile of 10 returns)
    assert var_95 > 0, "VaR should be positive"
    assert var_95 < decimal.Decimal('0.20'), "VaR should be reasonable"
    print("Test passed: test_calculate_var_95_confidence")


def test_calculate_var_99_confidence():
    """Test VaR calculation at 99% confidence level."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_005", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add returns data
    test_returns = [
        decimal.Decimal('-0.20'),  # -20%
        decimal.Decimal('-0.10'),  # -10%
        decimal.Decimal('-0.05'),  # -5%
        decimal.Decimal('-0.02'),  # -2%
        decimal.Decimal('0.01'),   # +1%
        decimal.Decimal('0.03'),   # +3%
        decimal.Decimal('0.05'),   # +5%
        decimal.Decimal('0.08'),   # +8%
        decimal.Decimal('0.10'),   # +10%
        decimal.Decimal('0.12')    # +12%
    ]
    
    for ret in test_returns:
        dashboard.update_returns(ret)
    
    var_99 = dashboard.calculate_var(decimal.Decimal('0.99'))
    
    # VaR should be around 20% (1st percentile of 10 returns)
    assert var_99 > 0, "VaR should be positive"
    assert var_99 > decimal.Decimal('0.10'), "99% VaR should be higher than 95% VaR"
    print("Test passed: test_calculate_var_99_confidence")


def test_calculate_var_various_distributions():
    """Test VaR calculation with various return distributions."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_006", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Test with volatile returns
    for ret in VOLATILE_RETURNS:
        dashboard.update_returns(ret)
    
    var_volatile = dashboard.calculate_var()
    assert var_volatile > 0, "VaR should be positive for volatile returns"
    
    # Test with constant returns
    dashboard.clear_cache()
    dashboard._returns_history['portfolio_returns'] = []
    dashboard._update_counter = 0
    
    for ret in CONSTANT_RETURNS:
        dashboard.update_returns(ret)
    
    var_constant = dashboard.calculate_var()
    assert var_constant == 0, "VaR should be 0 for constant positive returns"
    print("Test passed: test_calculate_var_various_distributions")


def test_calculate_var_invalid_confidence_fail():
    """Test that VaR calculation fails with invalid confidence level."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_007", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add some returns
    dashboard.update_returns(decimal.Decimal('0.01'))
    dashboard.update_returns(decimal.Decimal('-0.02'))
    
    # Test invalid confidence levels
    try:
        dashboard.calculate_var(decimal.Decimal('0'))
        assert False, "Should have raised ValueError for confidence level 0"
    except ValueError as e:
        assert "between 0 and 1" in str(e), "Error message should mention valid range"
    
    try:
        dashboard.calculate_var(decimal.Decimal('1'))
        assert False, "Should have raised ValueError for confidence level 1"
    except ValueError as e:
        assert "between 0 and 1" in str(e), "Error message should mention valid range"
    
    try:
        dashboard.calculate_var(decimal.Decimal('1.5'))
        assert False, "Should have raised ValueError for confidence level > 1"
    except ValueError as e:
        assert "between 0 and 1" in str(e), "Error message should mention valid range"
    print("Test passed: test_calculate_var_invalid_confidence_fail")


def test_calculate_var_cache_verification():
    """Test that VaR calculations are cached properly."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_008", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add returns data
    test_returns = [decimal.Decimal(str(i * 0.01 - 0.05)) for i in range(20)]  # -5% to +14%
    for ret in test_returns:
        dashboard.update_returns(ret)
    
    # First calculation
    var1 = dashboard.calculate_var(decimal.Decimal('0.95'))
    
    # Second calculation (should use cache)
    var2 = dashboard.calculate_var(decimal.Decimal('0.95'))
    
    # Results should be identical
    assert var1 == var2, "Cached VaR should be identical"
    
    # Cache should contain the result
    assert '0.95' in dashboard._var_cache, "VaR should be cached"
    print("Test passed: test_calculate_var_cache_verification")


def test_calculate_max_drawdown_declining_returns():
    """Test max drawdown calculation with declining returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_009", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Create declining returns scenario
    declining_returns = [
        decimal.Decimal('0.10'),   # +10% (peak)
        decimal.Decimal('-0.05'),  # -5%
        decimal.Decimal('-0.10'),  # -10%
        decimal.Decimal('-0.15'),  # -15% (trough)
        decimal.Decimal('-0.05'),  # -5%
        decimal.Decimal('0.05')    # +5%
    ]
    
    max_dd = dashboard.calculate_max_drawdown(declining_returns)
    
    # Should detect significant drawdown
    assert max_dd > decimal.Decimal('0.20'), f"Max drawdown should be significant, got {max_dd}"
    assert max_dd < decimal.Decimal('1.0'), "Max drawdown should be less than 100%"
    print("Test passed: test_calculate_max_drawdown_declining_returns")


def test_calculate_max_drawdown_recovering_returns():
    """Test max drawdown calculation with recovering returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_010", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Create recovering returns scenario
    recovering_returns = [
        decimal.Decimal('-0.20'),  # -20% (initial loss)
        decimal.Decimal('-0.10'),  # -10%
        decimal.Decimal('0.05'),   # +5%
        decimal.Decimal('0.10'),   # +10%
        decimal.Decimal('0.15'),   # +15%
        decimal.Decimal('0.20')    # +20% (recovery)
    ]
    
    max_dd = dashboard.calculate_max_drawdown(recovering_returns)
    
    # Should detect initial drawdown
    assert max_dd > decimal.Decimal('0.15'), f"Max drawdown should detect initial loss, got {max_dd}"
    print("Test passed: test_calculate_max_drawdown_recovering_returns")


def test_calculate_max_drawdown_zero_drawdown():
    """Test max drawdown calculation with all positive returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_011", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # All positive returns
    positive_returns = [
        decimal.Decimal('0.01'),
        decimal.Decimal('0.02'),
        decimal.Decimal('0.03'),
        decimal.Decimal('0.01'),
        decimal.Decimal('0.02')
    ]
    
    max_dd = dashboard.calculate_max_drawdown(positive_returns)
    
    # Should be zero drawdown
    assert max_dd == decimal.Decimal('0'), f"Max drawdown should be 0 for all positive returns, got {max_dd}"
    print("Test passed: test_calculate_max_drawdown_zero_drawdown")


def test_calculate_max_drawdown_empty_returns_fail():
    """Test that max drawdown calculation fails with empty returns list."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_012", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    try:
        dashboard.calculate_max_drawdown([])
        assert False, "Should have raised ValueError for empty returns list"
    except ValueError as e:
        assert "empty" in str(e).lower(), "Error message should mention empty returns list"
    print("Test passed: test_calculate_max_drawdown_empty_returns_fail")


def test_get_exposure_long_positions_only():
    """Test exposure calculation with long positions only."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_013", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add some assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300'))
    
    exposure = dashboard.get_exposure()
    
    # Should have positive exposure for both assets
    assert 'AAPL' in exposure, "AAPL should be in exposure"
    assert 'MSFT' in exposure, "MSFT should be in exposure"
    assert exposure['AAPL'] > 0, "AAPL exposure should be positive"
    assert exposure['MSFT'] > 0, "MSFT exposure should be positive"
    
    # Verify exposure values
    expected_aapl = decimal.Decimal('100') * decimal.Decimal('150')
    expected_msft = decimal.Decimal('50') * decimal.Decimal('300')
    assert exposure['AAPL'] == expected_aapl, f"AAPL exposure should be {expected_aapl}"
    assert exposure['MSFT'] == expected_msft, f"MSFT exposure should be {expected_msft}"
    print("Test passed: test_get_exposure_long_positions_only")


def test_get_exposure_long_and_short_positions():
    """Test exposure calculation with long and short positions."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_014", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add assets to portfolio (long positions)
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300'))
    
    # Create mock trader positions (short positions)
    trader._active_positions[('AAPL', 'MSFT')] = {
        'asset1': {'quantity': decimal.Decimal('20'), 'entry_price': decimal.Decimal('150')},
        'asset2': {'quantity': decimal.Decimal('10'), 'entry_price': decimal.Decimal('300')},
        'entry_spread': decimal.Decimal('0'),
        'side': 'short',  # Short AAPL, long MSFT
        'size': TRADE_SIZE
    }
    
    # Add price history for trader
    trader._price_history['AAPL'] = [decimal.Decimal('150')]
    trader._price_history['MSFT'] = [decimal.Decimal('300')]
    
    exposure = dashboard.get_exposure()
    
    # AAPL should have net positive exposure (100 long - 20 short = 80)
    # MSFT should have net positive exposure (50 long + 10 long = 60)
    assert exposure['AAPL'] > 0, "AAPL net exposure should be positive"
    assert exposure['MSFT'] > 0, "MSFT net exposure should be positive"
    print("Test passed: test_get_exposure_long_and_short_positions")


def test_get_exposure_empty_portfolio():
    """Test exposure calculation with empty portfolio."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_015", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    exposure = dashboard.get_exposure()
    
    # Should return empty dict
    assert exposure == {}, f"Exposure should be empty for empty portfolio, got {exposure}"
    print("Test passed: test_get_exposure_empty_portfolio")


def test_get_exposure_net_aggregation():
    """Test that exposure correctly aggregates net positions."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_016", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add asset to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    
    # Create trader position that reduces exposure
    trader._active_positions[('AAPL', 'MSFT')] = {
        'asset1': {'quantity': decimal.Decimal('50'), 'entry_price': decimal.Decimal('150')},
        'asset2': {'quantity': decimal.Decimal('25'), 'entry_price': decimal.Decimal('300')},
        'entry_spread': decimal.Decimal('0'),
        'side': 'short',  # Short AAPL
        'size': TRADE_SIZE
    }
    
    trader._price_history['AAPL'] = [decimal.Decimal('150')]
    trader._price_history['MSFT'] = [decimal.Decimal('300')]
    
    exposure = dashboard.get_exposure()
    
    # AAPL net exposure should be 100 - 50 = 50
    expected_aapl_exposure = decimal.Decimal('50') * decimal.Decimal('150')
    assert exposure['AAPL'] == expected_aapl_exposure, f"AAPL net exposure should be {expected_aapl_exposure}"
    print("Test passed: test_get_exposure_net_aggregation")


def test_get_portfolio_risk_metrics():
    """Test comprehensive portfolio risk metrics calculation."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_017", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add returns data
    test_returns = [
        decimal.Decimal('0.01'), decimal.Decimal('-0.02'), decimal.Decimal('0.015'),
        decimal.Decimal('-0.01'), decimal.Decimal('0.03'), decimal.Decimal('-0.005'),
        decimal.Decimal('0.02'), decimal.Decimal('-0.015'), decimal.Decimal('0.01'),
        decimal.Decimal('-0.02'), decimal.Decimal('0.025'), decimal.Decimal('-0.01')
    ]
    
    for ret in test_returns:
        dashboard.update_returns(ret)
    
    metrics = dashboard.get_portfolio_risk_metrics()
    
    # Should have all required metrics
    assert 'VaR' in metrics, "Metrics should include VaR"
    assert 'MaxDrawdown' in metrics, "Metrics should include MaxDrawdown"
    assert 'Volatility' in metrics, "Metrics should include Volatility"
    
    # All metrics should be non-negative
    assert metrics['VaR'] >= 0, "VaR should be non-negative"
    assert metrics['MaxDrawdown'] >= 0, "MaxDrawdown should be non-negative"
    assert metrics['Volatility'] >= 0, "Volatility should be non-negative"
    print("Test passed: test_get_portfolio_risk_metrics")


def test_get_portfolio_risk_metrics_various_patterns():
    """Test portfolio risk metrics with various return patterns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_018", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Test with crash scenario
    for ret in CRASH_RETURNS:
        dashboard.update_returns(ret)
    
    metrics_crash = dashboard.get_portfolio_risk_metrics()
    assert metrics_crash['MaxDrawdown'] > decimal.Decimal('0.40'), "Crash scenario should show high drawdown"
    
    # Test with volatile scenario
    dashboard.clear_cache()
    dashboard._returns_history['portfolio_returns'] = []
    dashboard._update_counter = 0
    
    for ret in VOLATILE_RETURNS:
        dashboard.update_returns(ret)
    
    metrics_volatile = dashboard.get_portfolio_risk_metrics()
    assert metrics_volatile['Volatility'] > decimal.Decimal('0.10'), "Volatile scenario should show high volatility"
    print("Test passed: test_get_portfolio_risk_metrics_various_patterns")


def test_get_portfolio_risk_metrics_minimal_history():
    """Test portfolio risk metrics with minimal history."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_019", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add only one return
    dashboard.update_returns(decimal.Decimal('0.01'))
    
    metrics = dashboard.get_portfolio_risk_metrics()
    
    # Should return zero metrics for insufficient data
    assert metrics['VaR'] == decimal.Decimal('0'), "VaR should be 0 for insufficient data"
    assert metrics['MaxDrawdown'] == decimal.Decimal('0'), "MaxDrawdown should be 0 for insufficient data"
    assert metrics['Volatility'] == decimal.Decimal('0'), "Volatility should be 0 for insufficient data"
    print("Test passed: test_get_portfolio_risk_metrics_minimal_history")


def test_get_trading_risk_metrics():
    """Test trading risk metrics calculation."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_020", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add pair returns
    pair_returns = {
        ('AAPL', 'MSFT'): [decimal.Decimal('0.01'), decimal.Decimal('-0.02'), decimal.Decimal('0.015')],
        ('GOOG', 'TSLA'): [decimal.Decimal('0.02'), decimal.Decimal('-0.01'), decimal.Decimal('0.01')]
    }
    
    for portfolio_ret in [decimal.Decimal('0.01'), decimal.Decimal('-0.01'), decimal.Decimal('0.02')]:
        dashboard.update_returns(portfolio_ret, pair_returns)
    
    trading_metrics = dashboard.get_trading_risk_metrics()
    
    # Should have VaR for each pair
    assert ('AAPL', 'MSFT') in trading_metrics, "Should have VaR for AAPL-MSFT pair"
    assert ('GOOG', 'TSLA') in trading_metrics, "Should have VaR for GOOG-TSLA pair"
    
    # VaR should be non-negative
    for pair, var in trading_metrics.items():
        assert var >= 0, f"VaR for {pair} should be non-negative"
    print("Test passed: test_get_trading_risk_metrics")


def test_get_trading_risk_metrics_no_history():
    """Test trading risk metrics with no pair history."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_021", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add only portfolio returns, no pair returns
    dashboard.update_returns(decimal.Decimal('0.01'))
    
    trading_metrics = dashboard.get_trading_risk_metrics()
    
    # Should return empty dict
    assert trading_metrics == {}, f"Trading metrics should be empty with no pair history, got {trading_metrics}"
    print("Test passed: test_get_trading_risk_metrics_no_history")


def test_get_trading_risk_metrics_pair_specific():
    """Test that trading risk metrics are calculated per pair."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_022", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add different returns for different pairs
    dashboard.update_returns(
        decimal.Decimal('0.01'),
        {
            ('AAPL', 'MSFT'): decimal.Decimal('0.01'),
            ('GOOG', 'TSLA'): decimal.Decimal('-0.01')
        }
    )
    
    dashboard.update_returns(
        decimal.Decimal('0.02'),
        {
            ('AAPL', 'MSFT'): decimal.Decimal('0.02'),
            ('GOOG', 'TSLA'): decimal.Decimal('-0.02')
        }
    )
    
    trading_metrics = dashboard.get_trading_risk_metrics()
    
    # Should have different VaR for different pairs
    assert len(trading_metrics) == 2, "Should have VaR for both pairs"
    print("Test passed: test_get_trading_risk_metrics_pair_specific")


def test_update_returns_success():
    """Test successful returns updates."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_023", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Update portfolio returns
    dashboard.update_returns(decimal.Decimal('0.01'))
    dashboard.update_returns(decimal.Decimal('-0.02'))
    
    assert len(dashboard._returns_history['portfolio_returns']) == 2, "Should have 2 portfolio returns"
    assert dashboard._returns_history['portfolio_returns'][0]['value'] == decimal.Decimal('0.01'), "First return should be correct"
    assert dashboard._returns_history['portfolio_returns'][1]['value'] == decimal.Decimal('-0.02'), "Second return should be correct"
    print("Test passed: test_update_returns_success")


def test_update_returns_with_pair_returns():
    """Test returns updates with pair returns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_024", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Update with pair returns
    pair_returns = {
        ('AAPL', 'MSFT'): decimal.Decimal('0.01'),
        ('GOOG', 'TSLA'): decimal.Decimal('-0.01')
    }
    
    dashboard.update_returns(decimal.Decimal('0.02'), pair_returns)
    
    assert len(dashboard._returns_history['portfolio_returns']) == 1, "Should have 1 portfolio return"
    assert len(dashboard._returns_history['pair_returns']) == 2, "Should have 2 pair returns"
    assert ('AAPL', 'MSFT') in dashboard._returns_history['pair_returns'], "Should have AAPL-MSFT pair"
    assert ('GOOG', 'TSLA') in dashboard._returns_history['pair_returns'], "Should have GOOG-TSLA pair"
    print("Test passed: test_update_returns_with_pair_returns")


def test_update_returns_rolling_window():
    """Test that returns updates maintain 252-period rolling window."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_025", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add more than 252 returns
    for i in range(300):
        dashboard.update_returns(decimal.Decimal(str(i * 0.001)))
    
    # Should maintain exactly 252 periods
    assert len(dashboard._returns_history['portfolio_returns']) == 252, f"Should maintain 252-period window, got {len(dashboard._returns_history['portfolio_returns'])}"
    
    # First return should be from index 48 (300 - 252)
    assert dashboard._returns_history['portfolio_returns'][0]['value'] == decimal.Decimal('0.048'), "First return should be correct"
    print("Test passed: test_update_returns_rolling_window")


def test_stress_rapid_updates():
    """Test system integrity with 1000 rapid return updates."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_026", decimal.Decimal('10000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Perform 1000 rapid updates
    for i in range(1000):
        portfolio_return = decimal.Decimal(str((i % 100 - 50) * 0.001))  # -5% to +4.9%
        pair_returns = {
            ('AAPL', 'MSFT'): decimal.Decimal(str((i % 20 - 10) * 0.001)),
            ('GOOG', 'TSLA'): decimal.Decimal(str((i % 15 - 7) * 0.001))
        }
        dashboard.update_returns(portfolio_return, pair_returns)
    
    # Verify system remains in valid state
    assert len(dashboard._returns_history['portfolio_returns']) == 252, "Should maintain 252-period window"
    assert len(dashboard._returns_history['pair_returns']) == 2, "Should have 2 pairs"
    
    # Verify risk calculations work
    metrics = dashboard.get_portfolio_risk_metrics()
    assert metrics['VaR'] >= 0, "VaR should be non-negative"
    assert metrics['MaxDrawdown'] >= 0, "MaxDrawdown should be non-negative"
    assert metrics['Volatility'] >= 0, "Volatility should be non-negative"
    print("Test passed: test_stress_rapid_updates")


def test_complex_multi_asset_scenario():
    """Test complex multi-asset portfolio scenario."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_027", decimal.Decimal('2000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Build complex portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('200'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('100'), decimal.Decimal('300'))
    portfolio.add_asset('GOOG', decimal.Decimal('50'), decimal.Decimal('2800'))
    portfolio.add_asset('TSLA', decimal.Decimal('100'), decimal.Decimal('250'))
    
    # Add complex returns history
    for i in range(100):
        portfolio_return = decimal.Decimal(str((i % 50 - 25) * 0.002))  # -5% to +4.8%
        pair_returns = {
            ('AAPL', 'MSFT'): decimal.Decimal(str((i % 30 - 15) * 0.001)),
            ('GOOG', 'TSLA'): decimal.Decimal(str((i % 25 - 12) * 0.001))
        }
        dashboard.update_returns(portfolio_return, pair_returns)
    
    # Get comprehensive risk summary
    summary = dashboard.get_risk_summary()
    
    # Verify all components are present
    assert 'portfolio_risk' in summary, "Summary should include portfolio risk"
    assert 'trading_risk' in summary, "Summary should include trading risk"
    assert 'exposure' in summary, "Summary should include exposure"
    assert 'portfolio_value' in summary, "Summary should include portfolio value"
    assert 'active_positions_count' in summary, "Summary should include positions count"
    
    # Verify exposure calculation
    exposure = summary['exposure']
    assert len(exposure) == 4, "Should have exposure for all 4 assets"
    assert all(val >= 0 for val in exposure.values()), "All exposures should be non-negative"
    print("Test passed: test_complex_multi_asset_scenario")


def test_integration_with_all_modules():
    """Test integration with Bank, PortfolioManager, and StatArbTrader."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_028", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300'))
    
    # Add returns data
    dashboard.update_returns(decimal.Decimal('0.01'))
    dashboard.update_returns(decimal.Decimal('-0.02'))
    
    # Test integration points
    portfolio_value = dashboard.portfolio.get_portfolio_value()
    assert portfolio_value > 0, "Portfolio value should be positive"
    
    cash_balance = dashboard.portfolio.get_cash_balance()
    assert cash_balance >= 0, "Cash balance should be non-negative"
    
    trader_pairs = dashboard.trader.pairs
    assert len(trader_pairs) == 2, "Should have 2 trading pairs"
    
    # Test risk summary integration
    summary = dashboard.get_risk_summary()
    assert summary['portfolio_value'] == portfolio_value, "Portfolio value should match"
    assert summary['cash_balance'] == cash_balance, "Cash balance should match"
    assert summary['trading_pairs'] == len(trader_pairs), "Trading pairs count should match"
    print("Test passed: test_integration_with_all_modules")


def test_helper_methods():
    """Test helper methods for transparency and debugging."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_029", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    dashboard = RiskDashboard(bank, portfolio, trader)
    
    # Test get_portfolio_returns
    dashboard.update_returns(decimal.Decimal('0.01'))
    dashboard.update_returns(decimal.Decimal('-0.02'))
    
    returns = dashboard.get_portfolio_returns()
    assert len(returns) == 2, "Should return 2 returns"
    assert returns[0] == decimal.Decimal('0.01'), "First return should be correct"
    
    # Test get_returns_statistics
    stats = dashboard.get_returns_statistics()
    assert stats['count'] == decimal.Decimal('2'), "Statistics count should be 2"
    assert stats['mean'] == decimal.Decimal('-0.005'), "Mean should be correct"
    
    # Test clear_cache
    dashboard.calculate_var()  # Populate cache
    assert len(dashboard._var_cache) > 0, "Cache should be populated"
    dashboard.clear_cache()
    assert len(dashboard._var_cache) == 0, "Cache should be cleared"
    print("Test passed: test_helper_methods")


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
        test_calculate_var_95_confidence,
        test_calculate_var_99_confidence,
        test_calculate_var_various_distributions,
        test_calculate_var_invalid_confidence_fail,
        test_calculate_var_cache_verification,
        test_calculate_max_drawdown_declining_returns,
        test_calculate_max_drawdown_recovering_returns,
        test_calculate_max_drawdown_zero_drawdown,
        test_calculate_max_drawdown_empty_returns_fail,
        test_get_exposure_long_positions_only,
        test_get_exposure_long_and_short_positions,
        test_get_exposure_empty_portfolio,
        test_get_exposure_net_aggregation,
        test_get_portfolio_risk_metrics,
        test_get_portfolio_risk_metrics_various_patterns,
        test_get_portfolio_risk_metrics_minimal_history,
        test_get_trading_risk_metrics,
        test_get_trading_risk_metrics_no_history,
        test_get_trading_risk_metrics_pair_specific,
        test_update_returns_success,
        test_update_returns_with_pair_returns,
        test_update_returns_rolling_window,
        test_stress_rapid_updates,
        test_complex_multi_asset_scenario,
        test_integration_with_all_modules,
        test_helper_methods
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
        print("All tests passed! Risk management dashboard is working correctly.")
    else:
        print(f"{total_tests - passed_count} tests failed. Please review the implementation.")
    
    return passed_count


if __name__ == "__main__":
    run_all_tests()
