"""
AI-Driven Trading System Test Suite

Comprehensive test suite for the AITrader class implementing tabular Q-learning
for statistical arbitrage trading. Tests cover initialization, state updates,
action selection, trade execution, Q-table updates, and training scenarios.

Test Coverage:
- Initialization with valid/invalid parameters
- State updates and discretization
- Epsilon-greedy action selection
- Trade execution and P&L tracking
- Q-learning updates and convergence
- Training loops and performance metrics
- Integration with all hedge fund modules
- Edge cases and error handling
- Stress testing with large datasets
"""

import decimal
import math
import random
from typing import Dict, List, Tuple
from src.banking.core_bank import Bank, InsufficientFundsError
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport
from src.optimization.portfolio_optimizer import PortfolioOptimizer
from src.trading.ai_trader import AITrader, DEFAULT_LEARNING_RATE, DEFAULT_GAMMA, INITIAL_EPSILON, FINAL_EPSILON

# Mock data for testing
MOCK_PRICES = {
    'AAPL': [decimal.Decimal('150.00'), decimal.Decimal('151.00'), decimal.Decimal('149.50'), decimal.Decimal('152.00'), decimal.Decimal('148.75')] * 50,
    'MSFT': [decimal.Decimal('300.00'), decimal.Decimal('301.50'), decimal.Decimal('299.25'), decimal.Decimal('302.75'), decimal.Decimal('297.50')] * 50,
    'GOOG': [decimal.Decimal('2800.00'), decimal.Decimal('2810.00'), decimal.Decimal('2795.00'), decimal.Decimal('2825.00'), decimal.Decimal('2780.00')] * 50,
    'TSLA': [decimal.Decimal('250.00'), decimal.Decimal('252.00'), decimal.Decimal('248.50'), decimal.Decimal('255.00'), decimal.Decimal('245.75')] * 50
}

PAIRS = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
TRADE_SIZE = decimal.Decimal('500000')
INITIAL_CASH = decimal.Decimal('10000000')


def test_initialization_success():
    """Test successful initialization with valid parameters."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_001", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    assert ai_trader.bank == bank, "Bank reference should be stored"
    assert ai_trader.portfolio == portfolio, "Portfolio reference should be stored"
    assert ai_trader.stat_arb == trader, "StatArb reference should be stored"
    assert ai_trader.risk_dashboard == risk_dashboard, "Risk dashboard reference should be stored"
    assert ai_trader.performance_report == performance_report, "Performance report reference should be stored"
    assert ai_trader.optimizer == optimizer, "Optimizer reference should be stored"
    assert ai_trader.learning_rate == DEFAULT_LEARNING_RATE, "Learning rate should be default"
    assert ai_trader.gamma == DEFAULT_GAMMA, "Gamma should be default"
    assert ai_trader.epsilon == INITIAL_EPSILON, "Epsilon should be initial value"
    assert ai_trader.iteration_count == 0, "Iteration count should start at 0"
    assert len(ai_trader.q_table) == 0, "Q-table should be empty initially"
    print("Test passed: test_initialization_success")


def test_initialization_custom_parameters():
    """Test initialization with custom learning parameters."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_002", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    custom_learning_rate = decimal.Decimal('0.05')
    custom_gamma = decimal.Decimal('0.95')
    
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer,
                        learning_rate=custom_learning_rate, gamma=custom_gamma)
    
    assert ai_trader.learning_rate == custom_learning_rate, "Custom learning rate should be set"
    assert ai_trader.gamma == custom_gamma, "Custom gamma should be set"
    print("Test passed: test_initialization_custom_parameters")


def test_initialization_invalid_parameters():
    """Test initialization with invalid parameters."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_003", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    
    # Test None parameters
    try:
        AITrader(None, portfolio, trader, risk_dashboard, performance_report, optimizer)
        assert False, "Should raise ValueError for None bank"
    except ValueError:
        pass
    
    try:
        AITrader(bank, None, trader, risk_dashboard, performance_report, optimizer)
        assert False, "Should raise ValueError for None portfolio"
    except ValueError:
        pass
    
    # Test invalid learning rate
    try:
        AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer,
                learning_rate=decimal.Decimal('0'))
        assert False, "Should raise ValueError for zero learning rate"
    except ValueError:
        pass
    
    try:
        AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer,
                learning_rate=decimal.Decimal('1.5'))
        assert False, "Should raise ValueError for learning rate > 1"
    except ValueError:
        pass
    
    # Test invalid gamma
    try:
        AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer,
                gamma=decimal.Decimal('0'))
        assert False, "Should raise ValueError for zero gamma"
    except ValueError:
        pass
    
    print("Test passed: test_initialization_invalid_parameters")


def test_update_state_basic():
    """Test basic state update functionality."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_004", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add some assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Update state with prices
    prices = {'AAPL': decimal.Decimal('155.00'), 'MSFT': decimal.Decimal('305.00'), 
             'GOOG': decimal.Decimal('2850.00'), 'TSLA': decimal.Decimal('255.00')}
    
    state = ai_trader.update_state(prices)
    
    assert isinstance(state, dict), "State should be a dictionary"
    assert len(state) == len(PAIRS), "State should contain all pairs"
    
    for pair in PAIRS:
        assert pair in state, f"Pair {pair} should be in state"
        pair_state = state[pair]
        assert 'z_score_bin' in pair_state, "Z-score bin should be present"
        assert 'volatility_bin' in pair_state, "Volatility bin should be present"
        assert 'portfolio_value_bin' in pair_state, "Portfolio value bin should be present"
        
        # Check bin ranges
        assert 0 <= pair_state['z_score_bin'] <= 10, "Z-score bin should be in range [0, 10]"
        assert 0 <= pair_state['volatility_bin'] <= 5, "Volatility bin should be in range [0, 5]"
        assert 0 <= pair_state['portfolio_value_bin'] <= 4, "Portfolio value bin should be in range [0, 4]"
    
    print("Test passed: test_update_state_basic")


def test_update_state_discretization():
    """Test state discretization with various values."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_005", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Test with extreme prices to verify discretization
    extreme_prices = {'AAPL': decimal.Decimal('1000.00'), 'MSFT': decimal.Decimal('10.00'), 
                      'GOOG': decimal.Decimal('5000.00'), 'TSLA': decimal.Decimal('1.00')}
    
    state = ai_trader.update_state(extreme_prices)
    
    # Verify discretization works with extreme values
    for pair in PAIRS:
        pair_state = state[pair]
        assert isinstance(pair_state['z_score_bin'], int), "Z-score bin should be integer"
        assert isinstance(pair_state['volatility_bin'], int), "Volatility bin should be integer"
        assert isinstance(pair_state['portfolio_value_bin'], int), "Portfolio value bin should be integer"
    
    print("Test passed: test_update_state_discretization")


def test_update_state_empty_prices():
    """Test state update with empty prices dictionary."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_006", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    try:
        ai_trader.update_state({})
        assert False, "Should raise ValueError for empty prices"
    except ValueError:
        pass
    
    print("Test passed: test_update_state_empty_prices")


def test_update_state_portfolio_history():
    """Test portfolio value history tracking."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_007", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    
    # Update state multiple times
    prices1 = {'AAPL': decimal.Decimal('155.00'), 'MSFT': decimal.Decimal('305.00'), 
               'GOOG': decimal.Decimal('2850.00'), 'TSLA': decimal.Decimal('255.00')}
    ai_trader.update_state(prices1)
    
    prices2 = {'AAPL': decimal.Decimal('160.00'), 'MSFT': decimal.Decimal('310.00'), 
               'GOOG': decimal.Decimal('2900.00'), 'TSLA': decimal.Decimal('260.00')}
    ai_trader.update_state(prices2)
    
    # Verify history is tracked
    assert len(ai_trader._portfolio_value_history) == 2, "Portfolio history should track updates"
    assert ai_trader._portfolio_value_history[0] != ai_trader._portfolio_value_history[1], "Portfolio values should differ"
    
    print("Test passed: test_update_state_portfolio_history")


def test_update_state_history_limit():
    """Test portfolio value history limit (252 periods)."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_008", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    
    # Update state 300 times (more than 252 limit)
    for i in range(300):
        prices = {'AAPL': decimal.Decimal('150.00') + decimal.Decimal(str(i)), 
                 'MSFT': decimal.Decimal('300.00'), 'GOOG': decimal.Decimal('2800.00'), 
                 'TSLA': decimal.Decimal('250.00')}
        ai_trader.update_state(prices)
    
    # Verify history is limited to 252
    assert len(ai_trader._portfolio_value_history) == 252, "Portfolio history should be limited to 252 periods"
    
    print("Test passed: test_update_state_history_limit")


def test_select_action_epsilon_greedy():
    """Test epsilon-greedy action selection."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_009", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create a test state
    state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2},
        ('GOOG', 'TSLA'): {'z_score_bin': 3, 'volatility_bin': 1, 'portfolio_value_bin': 3}
    }
    
    # Test action selection
    actions = ai_trader.select_action(state)
    
    assert isinstance(actions, dict), "Actions should be a dictionary"
    assert len(actions) == len(PAIRS), "Actions should contain all pairs"
    
    for pair in PAIRS:
        assert pair in actions, f"Pair {pair} should be in actions"
        action = actions[pair]
        assert action in ['buy_asset1_sell_asset2', 'sell_asset1_buy_asset2', 'hold'], f"Invalid action: {action}"
    
    print("Test passed: test_select_action_epsilon_greedy")


def test_select_action_epsilon_decay():
    """Test epsilon decay over iterations."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_010", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create a test state
    state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2},
        ('GOOG', 'TSLA'): {'z_score_bin': 3, 'volatility_bin': 1, 'portfolio_value_bin': 3}
    }
    
    # Test initial epsilon
    initial_epsilon = ai_trader.epsilon
    assert initial_epsilon == INITIAL_EPSILON, "Initial epsilon should be INITIAL_EPSILON"
    
    # Simulate many iterations
    for i in range(1000):
        ai_trader.select_action(state)
    
    # Verify epsilon decayed
    final_epsilon = ai_trader.epsilon
    assert final_epsilon < initial_epsilon, "Epsilon should decay over iterations"
    assert final_epsilon >= FINAL_EPSILON, "Epsilon should not go below FINAL_EPSILON"
    
    print("Test passed: test_select_action_epsilon_decay")


def test_select_action_q_table_based():
    """Test action selection based on Q-table values."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_011", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create a test state
    state_tuple = (5, 2, 2)  # z_score_bin, volatility_bin, portfolio_value_bin
    state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2},
        ('GOOG', 'TSLA'): {'z_score_bin': 3, 'volatility_bin': 1, 'portfolio_value_bin': 3}
    }
    
    # Manually set Q-values
    ai_trader._set_q_value(state_tuple, 'buy_asset1_sell_asset2', decimal.Decimal('10.0'))
    ai_trader._set_q_value(state_tuple, 'sell_asset1_buy_asset2', decimal.Decimal('5.0'))
    ai_trader._set_q_value(state_tuple, 'hold', decimal.Decimal('1.0'))
    
    # Set epsilon to 0 to force exploitation
    ai_trader.epsilon = decimal.Decimal('0')
    
    # Select action
    actions = ai_trader.select_action(state)
    
    # Should select the action with highest Q-value
    assert actions[('AAPL', 'MSFT')] == 'buy_asset1_sell_asset2', "Should select action with highest Q-value"
    
    print("Test passed: test_select_action_q_table_based")


def test_select_action_empty_q_table():
    """Test action selection with empty Q-table."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_012", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create a test state
    state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2},
        ('GOOG', 'TSLA'): {'z_score_bin': 3, 'volatility_bin': 1, 'portfolio_value_bin': 3}
    }
    
    # Set epsilon to 0 to force exploitation (but Q-table is empty)
    ai_trader.epsilon = decimal.Decimal('0')
    
    # Select action
    actions = ai_trader.select_action(state)
    
    # Should still return valid actions (random fallback)
    for pair in PAIRS:
        assert actions[pair] in ['buy_asset1_sell_asset2', 'sell_asset1_buy_asset2', 'hold'], f"Should return valid action for {pair}"
    
    print("Test passed: test_select_action_empty_q_table")


def test_execute_trades_success():
    """Test successful trade execution."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_013", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Add some returns data for risk dashboard
    for i in range(10):
        risk_dashboard.update_returns(decimal.Decimal('0.01'))
    
    # Create actions
    actions = {
        ('AAPL', 'MSFT'): 'buy_asset1_sell_asset2',
        ('GOOG', 'TSLA'): 'hold'
    }
    
    # Execute trades
    initial_portfolio_value = portfolio.get_portfolio_value()
    pnl_change = ai_trader.execute_trades(actions, TRADE_SIZE)
    final_portfolio_value = portfolio.get_portfolio_value()
    
    # Verify P&L calculation
    expected_pnl = final_portfolio_value - initial_portfolio_value
    assert pnl_change == expected_pnl, f"P&L change should match portfolio value change: {pnl_change} vs {expected_pnl}"
    
    print("Test passed: test_execute_trades_success")


def test_execute_trades_insufficient_funds():
    """Test trade execution with insufficient funds."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_014", decimal.Decimal('1000'))  # Very low cash
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add some returns data for risk dashboard
    for i in range(10):
        risk_dashboard.update_returns(decimal.Decimal('0.01'))
    
    # Create actions requiring large trades
    actions = {
        ('AAPL', 'MSFT'): 'buy_asset1_sell_asset2',
        ('GOOG', 'TSLA'): 'sell_asset1_buy_asset2'
    }
    
    # Execute trades (should handle insufficient funds gracefully)
    pnl_change = ai_trader.execute_trades(actions, TRADE_SIZE)
    
    # Should not raise exception and should return P&L change
    assert isinstance(pnl_change, decimal.Decimal), "Should return P&L change even with insufficient funds"
    
    print("Test passed: test_execute_trades_insufficient_funds")


def test_execute_trades_invalid_trade_size():
    """Test trade execution with invalid trade size."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_015", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create actions
    actions = {
        ('AAPL', 'MSFT'): 'buy_asset1_sell_asset2'
    }
    
    # Test with zero trade size
    try:
        ai_trader.execute_trades(actions, decimal.Decimal('0'))
        assert False, "Should raise ValueError for zero trade size"
    except ValueError:
        pass
    
    # Test with negative trade size
    try:
        ai_trader.execute_trades(actions, decimal.Decimal('-1000'))
        assert False, "Should raise ValueError for negative trade size"
    except ValueError:
        pass
    
    print("Test passed: test_execute_trades_invalid_trade_size")


def test_execute_trades_pnl_tracking():
    """Test P&L tracking accuracy."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_016", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Add some returns data for risk dashboard
    for i in range(10):
        risk_dashboard.update_returns(decimal.Decimal('0.01'))
    
    # Record initial state
    initial_cash = portfolio.get_cash_balance()
    initial_portfolio_value = portfolio.get_portfolio_value()
    
    # Execute trades
    actions = {
        ('AAPL', 'MSFT'): 'buy_asset1_sell_asset2'
    }
    
    pnl_change = ai_trader.execute_trades(actions, decimal.Decimal('100000'))
    
    # Verify P&L calculation
    final_portfolio_value = portfolio.get_portfolio_value()
    expected_pnl = final_portfolio_value - initial_portfolio_value
    
    assert pnl_change == expected_pnl, f"P&L change should be accurate: {pnl_change} vs {expected_pnl}"
    
    print("Test passed: test_execute_trades_pnl_tracking")


def test_execute_trades_hold_action():
    """Test trade execution with hold actions."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_017", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Create actions with all hold
    actions = {
        ('AAPL', 'MSFT'): 'hold',
        ('GOOG', 'TSLA'): 'hold'
    }
    
    # Execute trades
    initial_portfolio_value = portfolio.get_portfolio_value()
    pnl_change = ai_trader.execute_trades(actions, TRADE_SIZE)
    final_portfolio_value = portfolio.get_portfolio_value()
    
    # P&L should be zero for hold actions
    assert pnl_change == decimal.Decimal('0'), "P&L should be zero for hold actions"
    assert final_portfolio_value == initial_portfolio_value, "Portfolio value should not change for hold actions"
    
    print("Test passed: test_execute_trades_hold_action")


def test_update_q_table_positive_reward():
    """Test Q-table update with positive reward."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_018", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create states
    current_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    next_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 6, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    actions = {
        ('AAPL', 'MSFT'): 'buy_asset1_sell_asset2'
    }
    
    # Update Q-table with positive reward
    reward = decimal.Decimal('10.0')
    ai_trader.update_q_table(current_state, actions, reward, next_state)
    
    # Verify Q-value was updated
    state_tuple = (5, 2, 2)
    q_value = ai_trader._get_q_value(state_tuple, 'buy_asset1_sell_asset2')
    assert q_value > decimal.Decimal('0'), "Q-value should be positive after positive reward"
    
    print("Test passed: test_update_q_table_positive_reward")


def test_update_q_table_negative_reward():
    """Test Q-table update with negative reward."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_019", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create states
    current_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    next_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 4, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    actions = {
        ('AAPL', 'MSFT'): 'sell_asset1_buy_asset2'
    }
    
    # Update Q-table with negative reward
    reward = decimal.Decimal('-5.0')
    ai_trader.update_q_table(current_state, actions, reward, next_state)
    
    # Verify Q-value was updated
    state_tuple = (5, 2, 2)
    q_value = ai_trader._get_q_value(state_tuple, 'sell_asset1_buy_asset2')
    assert q_value < decimal.Decimal('0'), "Q-value should be negative after negative reward"
    
    print("Test passed: test_update_q_table_negative_reward")


def test_update_q_table_convergence():
    """Test Q-table convergence behavior."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_020", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create states
    current_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    next_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    actions = {
        ('AAPL', 'MSFT'): 'buy_asset1_sell_asset2'
    }
    
    # Update Q-table multiple times with same reward
    reward = decimal.Decimal('5.0')
    initial_q_value = ai_trader._get_q_value((5, 2, 2), 'buy_asset1_sell_asset2')
    
    for i in range(10):
        ai_trader.update_q_table(current_state, actions, reward, next_state)
    
    final_q_value = ai_trader._get_q_value((5, 2, 2), 'buy_asset1_sell_asset2')
    
    # Q-value should converge towards the reward
    assert final_q_value > initial_q_value, "Q-value should increase with repeated positive rewards"
    
    print("Test passed: test_update_q_table_convergence")


def test_update_q_table_temporal_difference():
    """Test temporal difference learning."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_021", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Create states with different next state values
    current_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 5, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    # Set high Q-value for next state
    next_state_tuple = (6, 2, 2)
    ai_trader._set_q_value(next_state_tuple, 'buy_asset1_sell_asset2', decimal.Decimal('20.0'))
    
    next_state = {
        ('AAPL', 'MSFT'): {'z_score_bin': 6, 'volatility_bin': 2, 'portfolio_value_bin': 2}
    }
    
    actions = {
        ('AAPL', 'MSFT'): 'buy_asset1_sell_asset2'
    }
    
    # Update Q-table
    reward = decimal.Decimal('5.0')
    ai_trader.update_q_table(current_state, actions, reward, next_state)
    
    # Verify temporal difference update
    state_tuple = (5, 2, 2)
    q_value = ai_trader._get_q_value(state_tuple, 'buy_asset1_sell_asset2')
    
    # Q-value should reflect both immediate reward and future value
    # Expected: 0 + 0.01 * (5.0 + 0.9 * 20.0 - 0) = 0.01 * 23.0 = 0.23
    expected_q = ai_trader.learning_rate * (reward + ai_trader.gamma * decimal.Decimal('20.0'))
    assert q_value == expected_q, f"Q-value should reflect temporal difference: {q_value} vs {expected_q}"
    
    print("Test passed: test_update_q_table_temporal_difference")


def test_get_trading_summary_complete():
    """Test complete trading summary."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_022", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add some Q-values
    ai_trader._set_q_value((5, 2, 2), 'buy_asset1_sell_asset2', decimal.Decimal('10.0'))
    ai_trader._set_q_value((5, 2, 2), 'sell_asset1_buy_asset2', decimal.Decimal('5.0'))
    
    # Update training metrics
    ai_trader._training_metrics['total_rewards'] = [decimal.Decimal('5.0'), decimal.Decimal('3.0')]
    
    # Get summary
    summary = ai_trader.get_trading_summary()
    
    # Verify summary contents
    assert 'total_trades' in summary, "Summary should contain total_trades"
    assert 'total_pnl' in summary, "Summary should contain total_pnl"
    assert 'avg_reward' in summary, "Summary should contain avg_reward"
    assert 'q_table_size' in summary, "Summary should contain q_table_size"
    assert 'total_q_values' in summary, "Summary should contain total_q_values"
    assert 'current_epsilon' in summary, "Summary should contain current_epsilon"
    assert 'iteration_count' in summary, "Summary should contain iteration_count"
    assert 'learning_rate' in summary, "Summary should contain learning_rate"
    assert 'gamma' in summary, "Summary should contain gamma"
    assert 'training_metrics' in summary, "Summary should contain training_metrics"
    
    # Verify values
    assert summary['q_table_size'] == 1, "Q-table should have 1 state"
    assert summary['total_q_values'] == 2, "Q-table should have 2 Q-values"
    assert summary['current_epsilon'] == INITIAL_EPSILON, "Epsilon should be initial value"
    assert summary['learning_rate'] == DEFAULT_LEARNING_RATE, "Learning rate should be default"
    assert summary['gamma'] == DEFAULT_GAMMA, "Gamma should be default"
    
    print("Test passed: test_get_trading_summary_complete")


def test_get_trading_summary_empty_data():
    """Test trading summary with empty data."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_023", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Get summary with empty data
    summary = ai_trader.get_trading_summary()
    
    # Verify empty data handling
    assert summary['total_trades'] == 0, "Total trades should be 0 with no trades"
    assert summary['total_pnl'] == decimal.Decimal('0'), "Total P&L should be 0 with no trades"
    assert summary['avg_reward'] == decimal.Decimal('0'), "Average reward should be 0 with no rewards"
    assert summary['q_table_size'] == 0, "Q-table size should be 0 with empty Q-table"
    assert summary['total_q_values'] == 0, "Total Q-values should be 0 with empty Q-table"
    
    print("Test passed: test_get_trading_summary_empty_data")


def test_get_trading_summary_metrics():
    """Test trading summary metric calculations."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_024", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add training metrics
    ai_trader._training_metrics['total_rewards'] = [decimal.Decimal('10.0'), decimal.Decimal('5.0'), decimal.Decimal('15.0')]
    ai_trader._training_metrics['q_table_updates'] = 5
    
    # Get summary
    summary = ai_trader.get_trading_summary()
    
    # Verify metric calculations
    expected_avg_reward = decimal.Decimal('10.0')  # (10 + 5 + 15) / 3
    assert summary['avg_reward'] == expected_avg_reward, f"Average reward should be {expected_avg_reward}, got {summary['avg_reward']}"
    
    assert summary['training_metrics']['q_table_updates'] == 5, "Q-table updates should be tracked"
    
    print("Test passed: test_get_trading_summary_metrics")


def test_train_basic():
    """Test basic training functionality."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_025", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Add some returns data for risk dashboard
    for i in range(10):
        risk_dashboard.update_returns(decimal.Decimal('0.01'))
    
    # Create price sequence
    prices_sequence = [
        {'AAPL': decimal.Decimal('155.00'), 'MSFT': decimal.Decimal('305.00'), 
         'GOOG': decimal.Decimal('2850.00'), 'TSLA': decimal.Decimal('255.00')},
        {'AAPL': decimal.Decimal('160.00'), 'MSFT': decimal.Decimal('310.00'), 
         'GOOG': decimal.Decimal('2900.00'), 'TSLA': decimal.Decimal('260.00')},
        {'AAPL': decimal.Decimal('165.00'), 'MSFT': decimal.Decimal('315.00'), 
         'GOOG': decimal.Decimal('2950.00'), 'TSLA': decimal.Decimal('265.00')}
    ]
    
    # Train for 2 episodes
    ai_trader.train(2, prices_sequence)
    
    # Verify training occurred
    assert len(ai_trader._training_metrics['episode_rewards']) == 2, "Should have 2 episode rewards"
    assert ai_trader._training_metrics['q_table_updates'] > 0, "Should have Q-table updates"
    assert len(ai_trader._training_metrics['total_rewards']) > 0, "Should have total rewards"
    
    print("Test passed: test_train_basic")


def test_train_invalid_parameters():
    """Test training with invalid parameters."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_026", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Test with zero episodes
    try:
        ai_trader.train(0, [{'AAPL': decimal.Decimal('150.00')}])
        assert False, "Should raise ValueError for zero episodes"
    except ValueError:
        pass
    
    # Test with empty price sequence
    try:
        ai_trader.train(1, [])
        assert False, "Should raise ValueError for empty price sequence"
    except ValueError:
        pass
    
    print("Test passed: test_train_invalid_parameters")


def test_train_convergence():
    """Test training convergence behavior."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_027", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Add some returns data for risk dashboard
    for i in range(10):
        risk_dashboard.update_returns(decimal.Decimal('0.01'))
    
    # Create price sequence
    prices_sequence = [
        {'AAPL': decimal.Decimal('155.00'), 'MSFT': decimal.Decimal('305.00'), 
         'GOOG': decimal.Decimal('2850.00'), 'TSLA': decimal.Decimal('255.00')},
        {'AAPL': decimal.Decimal('160.00'), 'MSFT': decimal.Decimal('310.00'), 
         'GOOG': decimal.Decimal('2900.00'), 'TSLA': decimal.Decimal('260.00')}
    ]
    
    # Train for multiple episodes
    ai_trader.train(5, prices_sequence)
    
    # Verify convergence indicators
    assert len(ai_trader.q_table) > 0, "Q-table should have entries after training"
    assert ai_trader._training_metrics['q_table_updates'] > 0, "Should have Q-table updates"
    assert len(ai_trader._training_metrics['episode_rewards']) == 5, "Should have 5 episode rewards"
    
    print("Test passed: test_train_convergence")


def test_stress_trading_cycles():
    """Test stress scenario with 1000 trading cycles."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_028", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add assets to portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('50'), decimal.Decimal('300.00'))
    
    # Add some returns data for risk dashboard
    for i in range(10):
        risk_dashboard.update_returns(decimal.Decimal('0.01'))
    
    # Create large price sequence
    prices_sequence = []
    for i in range(100):
        prices = {
            'AAPL': decimal.Decimal('150.00') + decimal.Decimal(str(i * 0.1)),
            'MSFT': decimal.Decimal('300.00') + decimal.Decimal(str(i * 0.2)),
            'GOOG': decimal.Decimal('2800.00') + decimal.Decimal(str(i * 1.0)),
            'TSLA': decimal.Decimal('250.00') + decimal.Decimal(str(i * 0.15))
        }
        prices_sequence.append(prices)
    
    # Train for 10 episodes
    ai_trader.train(10, prices_sequence)
    
    # Verify system stability
    assert len(ai_trader.q_table) > 0, "Q-table should have entries after stress test"
    assert ai_trader._training_metrics['q_table_updates'] > 0, "Should have Q-table updates"
    assert len(ai_trader._training_metrics['episode_rewards']) == 10, "Should have 10 episode rewards"
    
    # Verify portfolio integrity
    final_portfolio_value = portfolio.get_portfolio_value()
    assert final_portfolio_value > decimal.Decimal('0'), "Portfolio value should be positive after stress test"
    
    print("Test passed: test_stress_trading_cycles")


def test_clear_cache():
    """Test cache clearing functionality."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_AI_029", INITIAL_CASH)
    trader = StatArbTrader(bank, portfolio, PAIRS, TRADE_SIZE)
    risk_dashboard = RiskDashboard(bank, portfolio, trader)
    performance_report = PerformanceReport(bank, portfolio, trader, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, trader, risk_dashboard, performance_report)
    ai_trader = AITrader(bank, portfolio, trader, risk_dashboard, performance_report, optimizer)
    
    # Add some data
    ai_trader._set_q_value((5, 2, 2), 'buy_asset1_sell_asset2', decimal.Decimal('10.0'))
    ai_trader._training_metrics['total_rewards'] = [decimal.Decimal('5.0')]
    ai_trader._portfolio_value_history = [decimal.Decimal('1000000')]
    ai_trader.iteration_count = 100
    ai_trader.epsilon = decimal.Decimal('0.05')
    
    # Clear cache
    ai_trader.clear_cache()
    
    # Verify everything is reset
    assert len(ai_trader.q_table) == 0, "Q-table should be empty after clearing"
    assert len(ai_trader._training_metrics['total_rewards']) == 0, "Training metrics should be empty"
    assert len(ai_trader._portfolio_value_history) == 0, "Portfolio history should be empty"
    assert ai_trader.iteration_count == 0, "Iteration count should be reset"
    assert ai_trader.epsilon == INITIAL_EPSILON, "Epsilon should be reset to initial value"
    
    print("Test passed: test_clear_cache")


def run_all_tests():
    """Run all AI trader tests."""
    print("=== AI-Driven Trading System Test Suite ===")
    print(f"Running {29} test cases...")
    print()
    
    test_functions = [
        test_initialization_success,
        test_initialization_custom_parameters,
        test_initialization_invalid_parameters,
        test_update_state_basic,
        test_update_state_discretization,
        test_update_state_empty_prices,
        test_update_state_portfolio_history,
        test_update_state_history_limit,
        test_select_action_epsilon_greedy,
        test_select_action_epsilon_decay,
        test_select_action_q_table_based,
        test_select_action_empty_q_table,
        test_execute_trades_success,
        test_execute_trades_insufficient_funds,
        test_execute_trades_invalid_trade_size,
        test_execute_trades_pnl_tracking,
        test_execute_trades_hold_action,
        test_update_q_table_positive_reward,
        test_update_q_table_negative_reward,
        test_update_q_table_convergence,
        test_update_q_table_temporal_difference,
        test_get_trading_summary_complete,
        test_get_trading_summary_empty_data,
        test_get_trading_summary_metrics,
        test_train_basic,
        test_train_invalid_parameters,
        test_train_convergence,
        test_stress_trading_cycles,
        test_clear_cache
    ]
    
    passed = 0
    failed = 0
    
    for test_func in test_functions:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"Test failed: {test_func.__name__} - {str(e)}")
            failed += 1
    
    print()
    print("=== Test Results ===")
    print(f"Total tests: {len(test_functions)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success rate: {(passed / len(test_functions)) * 100:.1f}%")
    
    if failed == 0:
        print("🎉 All tests passed! AI-driven trading system is ready for production.")
    else:
        print(f"❌ {failed} tests failed. Please review and fix issues.")
    
    return failed == 0


if __name__ == "__main__":
    run_all_tests()
