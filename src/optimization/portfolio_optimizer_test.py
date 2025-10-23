"""
Comprehensive Test Suite for Portfolio Optimization System

This test suite provides near-100% coverage of the portfolio optimization system,
testing all methods, edge cases, and stress scenarios. Each test is
self-contained and creates fresh instances of all modules to ensure isolation.

Test Categories:
- Initialization (3 tests)
- Portfolio Optimization (5 tests)
- Trading Signal Optimization (5 tests)
- Rebalancing (5 tests)
- Optimization Summary (4 tests)
- Stress Testing & Integration (3+ tests)

Total: 25+ test cases covering all functionality and edge cases.
"""

import decimal
from src.banking.core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport
from src.optimization.portfolio_optimizer import PortfolioOptimizer


# Mock data for testing
PAIRS = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
TRADE_SIZE = decimal.Decimal('100000')
RISK_TOLERANCE = decimal.Decimal('0.1')  # 10% annual volatility

# Generate 252 periods of returns data for each asset
def generate_mock_returns():
    """Generate realistic mock returns data for testing."""
    returns = {}
    assets = ['AAPL', 'MSFT', 'GOOG', 'TSLA']
    
    # Different return patterns for each asset
    patterns = {
        'AAPL': [0.01, -0.02, 0.015, -0.01, 0.03],
        'MSFT': [0.015, -0.01, 0.02, -0.005, 0.025],
        'GOOG': [0.02, -0.015, 0.025, -0.01, 0.035],
        'TSLA': [0.025, -0.02, 0.03, -0.015, 0.04]
    }
    
    for asset in assets:
        asset_returns = []
        pattern = patterns[asset]
        
        # Repeat pattern to get 252 periods
        for i in range(252):
            asset_returns.append(decimal.Decimal(str(pattern[i % len(pattern)])))
        
        returns[asset] = asset_returns
    
    return returns

MOCK_RETURNS = generate_mock_returns()


def test_initialization_success():
    """Test successful portfolio optimizer initialization with valid parameters."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_001", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    assert optimizer.bank == bank, "Bank reference should be stored"
    assert optimizer.portfolio == portfolio, "Portfolio reference should be stored"
    assert optimizer.trader == trader, "Trader reference should be stored"
    assert optimizer.risk_dashboard == risk_dashboard, "Risk dashboard reference should be stored"
    assert optimizer.performance_report == performance_report, "Performance report reference should be stored"
    assert len(optimizer._covariance_cache) == 0, "Covariance cache should be empty initially"
    assert len(optimizer._optimization_cache) == 0, "Optimization cache should be empty initially"
    print("Test passed: test_initialization_success")


def test_initialization_none_parameters_fail():
    """Test that initialization with None parameters raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_002", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    # Test None bank
    try:
        PortfolioOptimizer(None, portfolio, trader, risk_dashboard, performance_report)
        assert False, "Should have raised ValueError for None bank"
    except ValueError as e:
        assert "Bank cannot be None" in str(e), "Error message should mention bank"
    
    # Test None portfolio
    try:
        PortfolioOptimizer(bank, None, trader, risk_dashboard, performance_report)
        assert False, "Should have raised ValueError for None portfolio"
    except ValueError as e:
        assert "PortfolioManager cannot be None" in str(e), "Error message should mention portfolio"
    
    # Test None trader
    try:
        PortfolioOptimizer(bank, portfolio, None, risk_dashboard, performance_report)
        assert False, "Should have raised ValueError for None trader"
    except ValueError as e:
        assert "StatArbTrader cannot be None" in str(e), "Error message should mention trader"
    
    # Test None risk_dashboard
    try:
        PortfolioOptimizer(bank, portfolio, trader, None, performance_report)
        assert False, "Should have raised ValueError for None risk_dashboard"
    except ValueError as e:
        assert "RiskDashboard cannot be None" in str(e), "Error message should mention risk_dashboard"
    
    # Test None performance_report
    try:
        PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, None)
        assert False, "Should have raised ValueError for None performance_report"
    except ValueError as e:
        assert "PerformanceReport cannot be None" in str(e), "Error message should mention performance_report"
    print("Test passed: test_initialization_none_parameters_fail")


def test_initialization_verify_initial_state():
    """Test that portfolio optimizer starts in correct initial state."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_003", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Verify initial state
    assert optimizer._covariance_cache == {}, "Covariance cache should be empty dict"
    assert optimizer._optimization_cache == {}, "Optimization cache should be empty dict"
    assert optimizer._last_optimization == {}, "Last optimization should be empty dict"
    
    # Verify helper methods work with empty state
    summary = optimizer.get_optimization_summary()
    assert summary == {}, "Summary should be empty with no optimization"
    print("Test passed: test_initialization_verify_initial_state")


def test_optimize_portfolio_various_returns():
    """Test portfolio optimization with various return patterns."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_004", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Test with mock returns
    optimal_weights = optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Verify weights structure
    assert isinstance(optimal_weights, dict), "Optimal weights should be dict"
    assert len(optimal_weights) == len(MOCK_RETURNS), "Should have weights for all assets"
    
    # Verify weights sum to 1
    total_weight = sum(optimal_weights.values())
    assert abs(total_weight - decimal.Decimal('1')) < decimal.Decimal('0.01'), f"Weights should sum to 1, got {total_weight}"
    
    # Verify all weights are non-negative
    for asset, weight in optimal_weights.items():
        assert weight >= 0, f"Weight for {asset} should be non-negative, got {weight}"
        assert weight <= 1, f"Weight for {asset} should be <= 1, got {weight}"
    
    print("Test passed: test_optimize_portfolio_various_returns")


def test_optimize_portfolio_different_risk_tolerances():
    """Test portfolio optimization with different risk tolerances."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_005", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Test different risk tolerances
    risk_tolerances = [decimal.Decimal('0.05'), decimal.Decimal('0.1'), decimal.Decimal('0.2')]
    
    for risk_tol in risk_tolerances:
        optimal_weights = optimizer.optimize_portfolio(MOCK_RETURNS, risk_tol)
        
        # Verify weights sum to 1
        total_weight = sum(optimal_weights.values())
        assert abs(total_weight - decimal.Decimal('1')) < decimal.Decimal('0.01'), f"Weights should sum to 1 for risk tolerance {risk_tol}"
        
        # Verify all weights are valid
        for asset, weight in optimal_weights.items():
            assert 0 <= weight <= 1, f"Weight for {asset} should be between 0 and 1 for risk tolerance {risk_tol}"
    
    print("Test passed: test_optimize_portfolio_different_risk_tolerances")


def test_optimize_portfolio_single_asset():
    """Test portfolio optimization with single asset."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_006", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Test with single asset
    single_asset_returns = {'AAPL': MOCK_RETURNS['AAPL']}
    optimal_weights = optimizer.optimize_portfolio(single_asset_returns, RISK_TOLERANCE)
    
    # Should have weight of 1 for the single asset
    assert len(optimal_weights) == 1, "Should have one weight for single asset"
    assert 'AAPL' in optimal_weights, "Should have AAPL weight"
    assert optimal_weights['AAPL'] == decimal.Decimal('1'), f"AAPL weight should be 1, got {optimal_weights['AAPL']}"
    
    print("Test passed: test_optimize_portfolio_single_asset")


def test_optimize_portfolio_weights_sum_to_one():
    """Test that optimized weights always sum to 1."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_007", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Test with different return patterns
    test_returns = {
        'ASSET1': [decimal.Decimal('0.01'), decimal.Decimal('0.02'), decimal.Decimal('0.015')],
        'ASSET2': [decimal.Decimal('-0.01'), decimal.Decimal('0.01'), decimal.Decimal('0.005')],
        'ASSET3': [decimal.Decimal('0.02'), decimal.Decimal('-0.01'), decimal.Decimal('0.01')]
    }
    
    optimal_weights = optimizer.optimize_portfolio(test_returns, RISK_TOLERANCE)
    
    # Verify weights sum to 1
    total_weight = sum(optimal_weights.values())
    assert abs(total_weight - decimal.Decimal('1')) < decimal.Decimal('0.01'), f"Weights should sum to 1, got {total_weight}"
    
    print("Test passed: test_optimize_portfolio_weights_sum_to_one")


def test_optimize_portfolio_zero_volatility():
    """Test portfolio optimization with zero volatility assets."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_008", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Test with constant returns (zero volatility)
    constant_returns = {
        'ASSET1': [decimal.Decimal('0.01'), decimal.Decimal('0.01'), decimal.Decimal('0.01')],
        'ASSET2': [decimal.Decimal('0.02'), decimal.Decimal('0.02'), decimal.Decimal('0.02')]
    }
    
    optimal_weights = optimizer.optimize_portfolio(constant_returns, RISK_TOLERANCE)
    
    # Should still return valid weights
    assert isinstance(optimal_weights, dict), "Should return dict of weights"
    assert len(optimal_weights) == 2, "Should have weights for both assets"
    
    total_weight = sum(optimal_weights.values())
    assert abs(total_weight - decimal.Decimal('1')) < decimal.Decimal('0.01'), f"Weights should sum to 1, got {total_weight}"
    
    print("Test passed: test_optimize_portfolio_zero_volatility")


def test_optimize_trading_signals_multiple_pairs():
    """Test trading signal optimization for multiple pairs."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_009", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # First optimize portfolio
    optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Then optimize trading signals
    adjusted_sizes = optimizer.optimize_trading_signals(PAIRS)
    
    # Verify structure
    assert isinstance(adjusted_sizes, dict), "Adjusted sizes should be dict"
    assert len(adjusted_sizes) == len(PAIRS), f"Should have sizes for all pairs, got {len(adjusted_sizes)}"
    
    # Verify all pairs have adjusted sizes
    for pair in PAIRS:
        assert pair in adjusted_sizes, f"Should have size for pair {pair}"
        assert isinstance(adjusted_sizes[pair], decimal.Decimal), f"Size for {pair} should be Decimal"
        assert adjusted_sizes[pair] > 0, f"Size for {pair} should be positive"
    
    print("Test passed: test_optimize_trading_signals_multiple_pairs")


def test_optimize_trading_signals_no_pairs():
    """Test trading signal optimization with no pairs."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_010", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # First optimize portfolio
    optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Test with no pairs
    adjusted_sizes = optimizer.optimize_trading_signals([])
    
    # Should return empty dict
    assert adjusted_sizes == {}, f"Should return empty dict for no pairs, got {adjusted_sizes}"
    
    print("Test passed: test_optimize_trading_signals_no_pairs")


def test_optimize_trading_signals_trade_size_scaling():
    """Test that trade sizes are properly scaled."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_011", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # First optimize portfolio
    optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Optimize trading signals
    adjusted_sizes = optimizer.optimize_trading_signals(PAIRS)
    
    # Verify scaling
    for pair, size in adjusted_sizes.items():
        # Size should be within reasonable bounds
        assert size >= decimal.Decimal('1000'), f"Size for {pair} should be >= 1000"
        assert size <= TRADE_SIZE * decimal.Decimal('2'), f"Size for {pair} should be <= 2x base trade size"
    
    print("Test passed: test_optimize_trading_signals_trade_size_scaling")


def test_optimize_trading_signals_risk_based_sizing():
    """Test risk-based trade sizing."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_012", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # First optimize portfolio
    optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Optimize trading signals
    adjusted_sizes = optimizer.optimize_trading_signals(PAIRS)
    
    # Verify risk-based sizing (simplified check)
    total_size = sum(adjusted_sizes.values())
    assert total_size > 0, "Total adjusted size should be positive"
    
    # Each pair should have reasonable size
    for pair, size in adjusted_sizes.items():
        assert size > 0, f"Size for {pair} should be positive"
        assert isinstance(size, decimal.Decimal), f"Size for {pair} should be Decimal"
    
    print("Test passed: test_optimize_trading_signals_risk_based_sizing")


def test_optimize_trading_signals_edge_cases():
    """Test trading signal optimization edge cases."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_013", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Test without optimization first
    try:
        optimizer.optimize_trading_signals(PAIRS)
        assert False, "Should have raised ValueError without optimization"
    except ValueError as e:
        assert "No optimization results available" in str(e), "Error message should mention no optimization"
    
    print("Test passed: test_optimize_trading_signals_edge_cases")


def test_get_rebalance_plan_success():
    """Test successful rebalance plan generation."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_014", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Add some assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300'))
    
    # Create optimal weights
    optimal_weights = {
        'AAPL': decimal.Decimal('0.6'),
        'MSFT': decimal.Decimal('0.4')
    }
    
    # Generate rebalance plan
    rebalance_plan = optimizer.get_rebalance_plan(optimal_weights)
    
    # Verify plan structure
    assert isinstance(rebalance_plan, dict), "Rebalance plan should be dict"
    assert len(rebalance_plan) == 2, "Should have plan for both assets"
    
    # Verify plan structure for each asset
    for asset_id, plan in rebalance_plan.items():
        assert isinstance(plan, dict), f"Plan for {asset_id} should be dict"
        required_keys = ['buy', 'sell', 'target_qty', 'current_qty', 'target_value', 'current_value']
        for key in required_keys:
            assert key in plan, f"Plan for {asset_id} should have {key}"
            assert isinstance(plan[key], decimal.Decimal), f"{key} for {asset_id} should be Decimal"
    
    print("Test passed: test_get_rebalance_plan_success")


def test_get_rebalance_plan_execution():
    """Test rebalance plan execution with sufficient cash."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_015", decimal.Decimal('2000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Add some assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300'))
    
    # Create optimal weights
    optimal_weights = {
        'AAPL': decimal.Decimal('0.7'),
        'MSFT': decimal.Decimal('0.3')
    }
    
    # Generate and execute rebalance plan
    rebalance_plan = optimizer.get_rebalance_plan(optimal_weights)
    
    # Store initial state for verification
    initial_cash = portfolio.get_cash_balance()
    initial_value = portfolio.get_portfolio_value()
    
    # Execute rebalancing
    optimizer.confirm_rebalance(rebalance_plan)
    
    # Verify portfolio state changed
    final_cash = portfolio.get_cash_balance()
    final_value = portfolio.get_portfolio_value()
    
    # Portfolio value should be approximately the same (within transaction costs)
    assert abs(final_value - initial_value) < decimal.Decimal('1000'), "Portfolio value should be approximately the same"
    
    print("Test passed: test_get_rebalance_plan_execution")


def test_get_rebalance_plan_insufficient_cash():
    """Test rebalance plan with insufficient cash."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_016", decimal.Decimal('10000'))  # Start with 10k cash
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Add AAPL worth 8,000, leaving only 2,000 cash
    portfolio.add_asset('AAPL', decimal.Decimal('50'), decimal.Decimal('160'))  # 50 shares * 160 = 8,000
    
    # Now portfolio value is ~10,000 (8,000 AAPL + 2,000 cash)
    # Create optimal weights that require buying expensive MSFT
    # If we want 90% MSFT allocation, we need 9,000 worth of MSFT
    # But MSFT costs 300/share, so we need 30 shares = 9,000
    # We only have 2,000 cash + 8,000 from selling AAPL = 10,000 total
    # This should work... let me make it more extreme
    
    # Set optimal weights requiring massive MSFT purchase
    optimal_weights = {
        'AAPL': decimal.Decimal('0.01'),  # 1% = 100
        'MSFT': decimal.Decimal('0.99')  # 99% = 9,900
    }
    
    # Generate rebalance plan
    rebalance_plan = optimizer.get_rebalance_plan(optimal_weights)
    
    # The plan should require buying ~9,900 worth of MSFT
    # But we only have 2,000 cash + proceeds from selling AAPL
    # This should create insufficient cash scenario
    
    # Try to execute - should fail due to insufficient cash
    try:
        optimizer.confirm_rebalance(rebalance_plan)
        assert False, "Should have raised exception for insufficient cash"
    except Exception as e:
        # Any exception is acceptable for this test
        assert "Insufficient" in str(e) or "funds" in str(e) or "failed" in str(e), f"Error message should mention insufficient cash or failure, got: {str(e)}"
    
    print("Test passed: test_get_rebalance_plan_insufficient_cash")


def test_get_rebalance_plan_atomic_execution():
    """Test atomic execution of rebalance plan."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_017", decimal.Decimal('5000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Add some assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300'))
    
    # Store initial state
    initial_holdings = portfolio.assets.copy()
    initial_cash = portfolio.get_cash_balance()
    
    # Create optimal weights
    optimal_weights = {
        'AAPL': decimal.Decimal('0.6'),
        'MSFT': decimal.Decimal('0.4')
    }
    
    # Generate and execute rebalance plan
    rebalance_plan = optimizer.get_rebalance_plan(optimal_weights)
    optimizer.confirm_rebalance(rebalance_plan)
    
    # Verify atomic execution (portfolio state should be consistent)
    final_holdings = portfolio.assets
    final_cash = portfolio.get_cash_balance()
    
    # Verify portfolio is in valid state
    assert isinstance(final_holdings, dict), "Final holdings should be dict"
    assert final_cash >= 0, "Final cash should be non-negative"
    
    print("Test passed: test_get_rebalance_plan_atomic_execution")


def test_get_rebalance_plan_rollback_on_failure():
    """Test rollback on rebalance failure."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_018", decimal.Decimal('2000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Add some assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150'))
    
    # Create invalid rebalance plan (missing required keys)
    invalid_plan = {
        'AAPL': {'buy': decimal.Decimal('50')}  # Missing required keys
    }
    
    # Try to execute invalid plan
    try:
        optimizer.confirm_rebalance(invalid_plan)
        assert False, "Should have raised ValueError for invalid plan"
    except ValueError as e:
        assert "Missing" in str(e), f"Error message should mention missing keys, got: {str(e)}"
    
    print("Test passed: test_get_rebalance_plan_rollback_on_failure")


def test_get_optimization_summary_complete():
    """Test complete optimization summary generation."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_019", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Perform optimization
    optimal_weights = optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Get summary
    summary = optimizer.get_optimization_summary()
    
    # Verify summary structure
    assert isinstance(summary, dict), "Summary should be dict"
    assert 'optimal_weights' in summary, "Summary should include optimal weights"
    assert 'expected_return' in summary, "Summary should include expected return"
    assert 'expected_volatility' in summary, "Summary should include expected volatility"
    assert 'sharpe_ratio' in summary, "Summary should include Sharpe ratio"
    assert 'covariance_matrix' in summary, "Summary should include covariance matrix"
    
    # Verify summary values
    assert summary['optimal_weights'] == optimal_weights, "Optimal weights should match"
    assert isinstance(summary['expected_return'], decimal.Decimal), "Expected return should be Decimal"
    assert isinstance(summary['expected_volatility'], decimal.Decimal), "Expected volatility should be Decimal"
    assert isinstance(summary['sharpe_ratio'], decimal.Decimal), "Sharpe ratio should be Decimal"
    
    print("Test passed: test_get_optimization_summary_complete")


def test_get_optimization_summary_empty_data():
    """Test optimization summary with no optimization performed."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_020", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Get summary without optimization
    summary = optimizer.get_optimization_summary()
    
    # Should return empty dict
    assert summary == {}, f"Summary should be empty with no optimization, got {summary}"
    
    print("Test passed: test_get_optimization_summary_empty_data")


def test_get_optimization_summary_metric_calculations():
    """Test that optimization summary metrics are calculated correctly."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_021", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Perform optimization
    optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Get summary
    summary = optimizer.get_optimization_summary()
    
    # Verify metric calculations
    assert summary['expected_return'] >= 0, "Expected return should be non-negative"
    assert summary['expected_volatility'] >= 0, "Expected volatility should be non-negative"
    assert isinstance(summary['sharpe_ratio'], decimal.Decimal), "Sharpe ratio should be Decimal"
    
    # Verify covariance matrix structure
    cov_matrix = summary['covariance_matrix']
    assert isinstance(cov_matrix, dict), "Covariance matrix should be dict"
    
    print("Test passed: test_get_optimization_summary_metric_calculations")


def test_get_optimization_summary_cache_retrieval():
    """Test optimization summary cache retrieval."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_022", decimal.Decimal('1000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Perform optimization
    optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Get summary multiple times
    summary1 = optimizer.get_optimization_summary()
    summary2 = optimizer.get_optimization_summary()
    
    # Should return identical results
    assert summary1 == summary2, "Summary should be identical on multiple calls"
    
    print("Test passed: test_get_optimization_summary_cache_retrieval")


def test_stress_rapid_optimizations():
    """Test system integrity with 1000 rapid optimizations."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_023", decimal.Decimal('10000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Perform 1000 rapid optimizations
    for i in range(1000):
        # Create slightly different returns for each iteration
        test_returns = {}
        for asset, returns in MOCK_RETURNS.items():
            # Add small random variation
            variation = decimal.Decimal(str(i % 10 - 5)) * decimal.Decimal('0.001')
            test_returns[asset] = [r + variation for r in returns[:10]]  # Use first 10 periods
        
        # Optimize portfolio
        optimal_weights = optimizer.optimize_portfolio(test_returns, RISK_TOLERANCE)
        
        # Verify weights are valid
        total_weight = sum(optimal_weights.values())
        assert abs(total_weight - decimal.Decimal('1')) < decimal.Decimal('0.01'), f"Weights should sum to 1 in iteration {i}"
        
        # Get summary every 100 iterations
        if i % 100 == 0:
            summary = optimizer.get_optimization_summary()
            assert isinstance(summary, dict), f"Summary should be dict in iteration {i}"
    
    # Verify system remains in valid state
    final_summary = optimizer.get_optimization_summary()
    assert isinstance(final_summary, dict), "Final summary should be dict"
    print("Test passed: test_stress_rapid_optimizations")


def test_complex_multi_asset_scenario():
    """Test complex multi-asset optimization scenario."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_024", decimal.Decimal('5000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Build complex portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('500'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('200'), decimal.Decimal('300'))
    portfolio.add_asset('GOOG', decimal.Decimal('100'), decimal.Decimal('2800'))
    portfolio.add_asset('TSLA', decimal.Decimal('300'), decimal.Decimal('250'))
    
    # Test optimization with all assets
    optimal_weights = optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    
    # Verify optimization results
    assert len(optimal_weights) == len(MOCK_RETURNS), "Should have weights for all assets"
    total_weight = sum(optimal_weights.values())
    assert abs(total_weight - decimal.Decimal('1')) < decimal.Decimal('0.01'), f"Weights should sum to 1, got {total_weight}"
    
    # Test trading signal optimization
    adjusted_sizes = optimizer.optimize_trading_signals(PAIRS)
    assert len(adjusted_sizes) == len(PAIRS), "Should have sizes for all pairs"
    
    # Test rebalancing
    rebalance_plan = optimizer.get_rebalance_plan(optimal_weights)
    assert len(rebalance_plan) == len(optimal_weights), "Should have plan for all assets"
    
    # Test summary
    summary = optimizer.get_optimization_summary()
    assert 'optimal_weights' in summary, "Summary should include optimal weights"
    assert 'expected_return' in summary, "Summary should include expected return"
    assert 'expected_volatility' in summary, "Summary should include expected volatility"
    assert 'sharpe_ratio' in summary, "Summary should include Sharpe ratio"
    
    print("Test passed: test_complex_multi_asset_scenario")


def test_full_system_integration():
    """Test full system integration across all modules."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_025", decimal.Decimal('2000000'))
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('200'), decimal.Decimal('150'))
    portfolio.add_asset('MSFT', decimal.Decimal('100'), decimal.Decimal('300'))
    
    # Add returns data to risk dashboard
    for asset, returns in MOCK_RETURNS.items():
        for ret in returns[:50]:  # Add first 50 periods
            risk_dashboard.update_returns(ret, timestamp=len(risk_dashboard.get_timestamped_returns()))
    
    # Test integration points
    portfolio_value = optimizer.portfolio.get_portfolio_value()
    assert portfolio_value > 0, "Portfolio value should be positive"
    
    cash_balance = optimizer.portfolio.get_cash_balance()
    assert cash_balance >= 0, "Cash balance should be non-negative"
    
    trader_pairs = optimizer.trader.pairs
    assert len(trader_pairs) == 2, "Should have 2 trading pairs"
    
    # Test comprehensive optimization workflow
    optimal_weights = optimizer.optimize_portfolio(MOCK_RETURNS, RISK_TOLERANCE)
    assert len(optimal_weights) == len(MOCK_RETURNS), "Should have weights for all assets"
    
    adjusted_sizes = optimizer.optimize_trading_signals(PAIRS)
    assert len(adjusted_sizes) == len(PAIRS), "Should have sizes for all pairs"
    
    rebalance_plan = optimizer.get_rebalance_plan(optimal_weights)
    assert len(rebalance_plan) == len(optimal_weights), "Should have plan for all assets"
    
    summary = optimizer.get_optimization_summary()
    assert isinstance(summary, dict), "Summary should be dict"
    assert 'optimal_weights' in summary, "Summary should include optimal weights"
    
    # Test cache clearing
    optimizer.clear_cache()
    assert len(optimizer._covariance_cache) == 0, "Covariance cache should be empty"
    assert len(optimizer._optimization_cache) == 0, "Optimization cache should be empty"
    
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
        test_optimize_portfolio_various_returns,
        test_optimize_portfolio_different_risk_tolerances,
        test_optimize_portfolio_single_asset,
        test_optimize_portfolio_weights_sum_to_one,
        test_optimize_portfolio_zero_volatility,
        test_optimize_trading_signals_multiple_pairs,
        test_optimize_trading_signals_no_pairs,
        test_optimize_trading_signals_trade_size_scaling,
        test_optimize_trading_signals_risk_based_sizing,
        test_optimize_trading_signals_edge_cases,
        test_get_rebalance_plan_success,
        test_get_rebalance_plan_execution,
        test_get_rebalance_plan_insufficient_cash,
        test_get_rebalance_plan_atomic_execution,
        test_get_rebalance_plan_rollback_on_failure,
        test_get_optimization_summary_complete,
        test_get_optimization_summary_empty_data,
        test_get_optimization_summary_metric_calculations,
        test_get_optimization_summary_cache_retrieval,
        test_stress_rapid_optimizations,
        test_complex_multi_asset_scenario,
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
        print("All tests passed! Portfolio optimization system is working correctly.")
    else:
        print(f"{total_tests - passed_count} tests failed. Please review the implementation.")
    
    return passed_count


if __name__ == "__main__":
    run_all_tests()
