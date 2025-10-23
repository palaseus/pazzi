"""
Comprehensive Test Suite for Portfolio Management System

This test suite provides near-100% coverage of the portfolio management system,
testing all methods, edge cases, and stress scenarios. Each test is
self-contained and creates fresh Bank and PortfolioManager instances to ensure isolation.

Test Categories:
- Initialization (3 tests)
- Add Asset Operations (6 tests)
- Remove Asset Operations (6 tests)
- Portfolio Valuation & Allocation (4 tests)
- Price Updates (3 tests)
- Volatility Calculation (3 tests)
- Stress Testing & Integration (3+ tests)

Total: 28+ test cases covering all functionality and edge cases.
"""

import decimal
import math
from src.banking.core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT
from src.portfolio.portfolio_manager import PortfolioManager


# Mock data for testing
MOCK_ASSETS = ['AAPL', 'GOOG', 'TSLA', 'MSFT', 'AMZN']
MOCK_PRICES = {
    'AAPL': decimal.Decimal('150.00'),
    'GOOG': decimal.Decimal('2800.00'),
    'TSLA': decimal.Decimal('250.00'),
    'MSFT': decimal.Decimal('300.00'),
    'AMZN': decimal.Decimal('3200.00')
}
SAMPLE_RETURNS = [
    decimal.Decimal('0.01'), decimal.Decimal('-0.02'), decimal.Decimal('0.015'),
    decimal.Decimal('0.008'), decimal.Decimal('-0.012'), decimal.Decimal('0.025'),
    decimal.Decimal('-0.005'), decimal.Decimal('0.018')
]


def test_initialization_success():
    """Test successful portfolio initialization with positive balance."""
    bank = Bank()
    portfolio_id = "TEST_PORTFOLIO_001"
    initial_balance = decimal.Decimal('1000000.00')
    
    portfolio = PortfolioManager(bank, portfolio_id, initial_balance)
    
    assert portfolio.portfolio_id == portfolio_id, f"Portfolio ID should be {portfolio_id}"
    assert portfolio.account_id == f"portfolio_{portfolio_id}", "Account ID should be portfolio_{portfolio_id}"
    assert bank.account_exists(portfolio.account_id), "Portfolio account should exist in bank"
    assert portfolio.get_cash_balance() == initial_balance, f"Cash balance should be {initial_balance}"
    assert len(portfolio.assets) == 0, "Portfolio should start with no assets"
    print("Test passed: test_initialization_success")


def test_initialization_negative_balance_fail():
    """Test that initialization with negative balance raises ValueError."""
    bank = Bank()
    
    try:
        PortfolioManager(bank, "TEST_PORTFOLIO_002", decimal.Decimal('-1000'))
        assert False, "Should have raised ValueError for negative balance"
    except ValueError as e:
        assert "negative" in str(e).lower(), "Error message should mention negative balance"
    print("Test passed: test_initialization_negative_balance_fail")


def test_initialization_empty_portfolio_id_fail():
    """Test that initialization with empty portfolio ID raises ValueError."""
    bank = Bank()
    
    try:
        PortfolioManager(bank, "", decimal.Decimal('1000'))
        assert False, "Should have raised ValueError for empty portfolio ID"
    except ValueError as e:
        assert "empty" in str(e).lower(), "Error message should mention empty portfolio ID"
    print("Test passed: test_initialization_empty_portfolio_id_fail")


def test_add_asset_success_new():
    """Test successful addition of new asset to portfolio."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_003", decimal.Decimal('100000'))
    
    asset_id = 'AAPL'
    quantity = decimal.Decimal('100')
    price = MOCK_PRICES[asset_id]
    cost = quantity * price
    
    portfolio.add_asset(asset_id, quantity, price)
    
    # Verify asset was added
    assert asset_id in portfolio.assets, "Asset should be in portfolio"
    assert portfolio.assets[asset_id]['quantity'] == quantity, "Asset quantity should match"
    assert portfolio.assets[asset_id]['cost_basis'] == price, "Cost basis should equal purchase price"
    assert portfolio.assets[asset_id]['last_price'] == price, "Last price should equal purchase price"
    
    # Verify cash was withdrawn
    expected_cash = decimal.Decimal('100000') - cost
    assert portfolio.get_cash_balance() == expected_cash, f"Cash balance should be {expected_cash}"
    
    # Verify mock price was updated
    assert portfolio._mock_prices[asset_id] == price, "Mock price should be updated"
    print("Test passed: test_add_asset_success_new")


def test_add_asset_success_existing():
    """Test successful addition to existing asset (weighted average cost basis)."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_004", decimal.Decimal('200000'))
    
    asset_id = 'GOOG'
    initial_quantity = decimal.Decimal('10')
    initial_price = decimal.Decimal('2700.00')
    additional_quantity = decimal.Decimal('5')
    additional_price = decimal.Decimal('2900.00')
    
    # Add initial position
    portfolio.add_asset(asset_id, initial_quantity, initial_price)
    
    # Add to existing position
    portfolio.add_asset(asset_id, additional_quantity, additional_price)
    
    # Verify weighted average cost basis
    expected_quantity = initial_quantity + additional_quantity
    expected_cost_basis = (initial_quantity * initial_price + additional_quantity * additional_price) / expected_quantity
    
    assert portfolio.assets[asset_id]['quantity'] == expected_quantity, "Total quantity should be correct"
    assert portfolio.assets[asset_id]['cost_basis'] == expected_cost_basis, "Cost basis should be weighted average"
    assert portfolio.assets[asset_id]['last_price'] == additional_price, "Last price should be latest price"
    print("Test passed: test_add_asset_success_existing")


def test_add_asset_insufficient_funds_fail():
    """Test that adding asset with insufficient funds raises InsufficientFundsError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_005", decimal.Decimal('1000'))
    
    asset_id = 'TSLA'
    quantity = decimal.Decimal('100')
    price = MOCK_PRICES[asset_id]  # 250.00
    cost = quantity * price  # 25,000
    
    try:
        portfolio.add_asset(asset_id, quantity, price)
        assert False, "Should have raised InsufficientFundsError for insufficient funds"
    except InsufficientFundsError as e:
        assert "Insufficient funds" in str(e), "Error message should mention insufficient funds"
    
    # Verify no asset was added
    assert asset_id not in portfolio.assets, "Asset should not be added with insufficient funds"
    print("Test passed: test_add_asset_insufficient_funds_fail")


def test_add_asset_invalid_quantity_fail():
    """Test that adding asset with invalid quantity raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_006", decimal.Decimal('100000'))
    
    # Test zero quantity
    try:
        portfolio.add_asset('AAPL', decimal.Decimal('0'), MOCK_PRICES['AAPL'])
        assert False, "Should have raised ValueError for zero quantity"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive quantity"
    
    # Test negative quantity
    try:
        portfolio.add_asset('AAPL', decimal.Decimal('-10'), MOCK_PRICES['AAPL'])
        assert False, "Should have raised ValueError for negative quantity"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive quantity"
    print("Test passed: test_add_asset_invalid_quantity_fail")


def test_add_asset_invalid_price_fail():
    """Test that adding asset with invalid price raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_007", decimal.Decimal('100000'))
    
    # Test zero price
    try:
        portfolio.add_asset('AAPL', decimal.Decimal('10'), decimal.Decimal('0'))
        assert False, "Should have raised ValueError for zero price"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive price"
    
    # Test negative price
    try:
        portfolio.add_asset('AAPL', decimal.Decimal('10'), decimal.Decimal('-100'))
        assert False, "Should have raised ValueError for negative price"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive price"
    print("Test passed: test_add_asset_invalid_price_fail")


def test_add_asset_exceeds_max_limit_fail():
    """Test that adding asset exceeding max transaction limit raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_008", MAX_TRANSACTION_AMOUNT)
    
    asset_id = 'AAPL'
    quantity = decimal.Decimal('10000000')  # Very large quantity
    price = decimal.Decimal('200.00')  # High price
    cost = quantity * price  # 2 billion, exceeds limit
    
    try:
        portfolio.add_asset(asset_id, quantity, price)
        assert False, "Should have raised ValueError for exceeding max limit"
    except ValueError as e:
        assert "exceeds maximum limit" in str(e), "Error message should mention max limit"
    print("Test passed: test_add_asset_exceeds_max_limit_fail")


def test_remove_asset_success_partial():
    """Test successful removal of partial asset quantity."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_009", decimal.Decimal('100000'))
    
    asset_id = 'MSFT'
    initial_quantity = decimal.Decimal('100')
    initial_price = MOCK_PRICES[asset_id]
    sell_quantity = decimal.Decimal('30')
    sell_price = decimal.Decimal('310.00')
    
    # Add asset first
    portfolio.add_asset(asset_id, initial_quantity, initial_price)
    initial_cash = portfolio.get_cash_balance()
    
    # Remove partial quantity
    portfolio.remove_asset(asset_id, sell_quantity, sell_price)
    
    # Verify quantity reduced
    expected_quantity = initial_quantity - sell_quantity
    assert portfolio.assets[asset_id]['quantity'] == expected_quantity, "Quantity should be reduced"
    
    # Verify cash increased
    expected_cash = initial_cash + (sell_quantity * sell_price)
    assert portfolio.get_cash_balance() == expected_cash, "Cash should increase by sale proceeds"
    
    # Verify last price updated
    assert portfolio.assets[asset_id]['last_price'] == sell_price, "Last price should be updated"
    print("Test passed: test_remove_asset_success_partial")


def test_remove_asset_success_all():
    """Test successful removal of all asset quantity (asset deleted)."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_010", decimal.Decimal('100000'))
    
    asset_id = 'AMZN'
    quantity = decimal.Decimal('20')
    price = MOCK_PRICES[asset_id]
    sell_price = decimal.Decimal('3300.00')
    
    # Add asset first
    portfolio.add_asset(asset_id, quantity, price)
    initial_cash = portfolio.get_cash_balance()
    
    # Remove all quantity
    portfolio.remove_asset(asset_id, quantity, sell_price)
    
    # Verify asset removed
    assert asset_id not in portfolio.assets, "Asset should be removed when quantity is zero"
    
    # Verify cash increased
    expected_cash = initial_cash + (quantity * sell_price)
    assert portfolio.get_cash_balance() == expected_cash, "Cash should increase by sale proceeds"
    print("Test passed: test_remove_asset_success_all")


def test_remove_asset_nonexistent_fail():
    """Test that removing non-existent asset raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_011", decimal.Decimal('100000'))
    
    try:
        portfolio.remove_asset('NONEXISTENT', decimal.Decimal('10'), decimal.Decimal('100'))
        assert False, "Should have raised ValueError for non-existent asset"
    except ValueError as e:
        assert "not found" in str(e).lower(), "Error message should mention asset not found"
    print("Test passed: test_remove_asset_nonexistent_fail")


def test_remove_asset_insufficient_quantity_fail():
    """Test that removing more quantity than available raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_012", decimal.Decimal('100000'))
    
    asset_id = 'AAPL'
    quantity = decimal.Decimal('50')
    price = MOCK_PRICES[asset_id]
    
    # Add asset
    portfolio.add_asset(asset_id, quantity, price)
    
    # Try to remove more than available
    try:
        portfolio.remove_asset(asset_id, quantity + decimal.Decimal('10'), decimal.Decimal('200'))
        assert False, "Should have raised ValueError for insufficient quantity"
    except ValueError as e:
        assert "Insufficient quantity" in str(e), "Error message should mention insufficient quantity"
    print("Test passed: test_remove_asset_insufficient_quantity_fail")


def test_remove_asset_invalid_quantity_fail():
    """Test that removing asset with invalid quantity raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_013", decimal.Decimal('100000'))
    
    asset_id = 'AAPL'
    portfolio.add_asset(asset_id, decimal.Decimal('100'), MOCK_PRICES[asset_id])
    
    # Test zero quantity
    try:
        portfolio.remove_asset(asset_id, decimal.Decimal('0'), decimal.Decimal('200'))
        assert False, "Should have raised ValueError for zero quantity"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive quantity"
    
    # Test negative quantity
    try:
        portfolio.remove_asset(asset_id, decimal.Decimal('-10'), decimal.Decimal('200'))
        assert False, "Should have raised ValueError for negative quantity"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive quantity"
    print("Test passed: test_remove_asset_invalid_quantity_fail")


def test_remove_asset_invalid_price_fail():
    """Test that removing asset with invalid price raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_014", decimal.Decimal('100000'))
    
    asset_id = 'AAPL'
    portfolio.add_asset(asset_id, decimal.Decimal('100'), MOCK_PRICES[asset_id])
    
    # Test zero price
    try:
        portfolio.remove_asset(asset_id, decimal.Decimal('10'), decimal.Decimal('0'))
        assert False, "Should have raised ValueError for zero price"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive price"
    
    # Test negative price
    try:
        portfolio.remove_asset(asset_id, decimal.Decimal('10'), decimal.Decimal('-100'))
        assert False, "Should have raised ValueError for negative price"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive price"
    print("Test passed: test_remove_asset_invalid_price_fail")


def test_get_portfolio_value_cash_only():
    """Test portfolio value calculation with cash only."""
    bank = Bank()
    initial_balance = decimal.Decimal('500000.00')
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_015", initial_balance)
    
    portfolio_value = portfolio.get_portfolio_value()
    assert portfolio_value == initial_balance, f"Portfolio value should equal cash balance {initial_balance}"
    print("Test passed: test_get_portfolio_value_cash_only")


def test_get_portfolio_value_with_assets():
    """Test portfolio value calculation with cash and assets."""
    bank = Bank()
    initial_balance = decimal.Decimal('1000000.00')
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_016", initial_balance)
    
    # Add multiple assets
    portfolio.add_asset('AAPL', decimal.Decimal('100'), MOCK_PRICES['AAPL'])
    portfolio.add_asset('GOOG', decimal.Decimal('10'), MOCK_PRICES['GOOG'])
    
    # Calculate expected value
    cash_balance = portfolio.get_cash_balance()
    aapl_value = decimal.Decimal('100') * MOCK_PRICES['AAPL']
    goog_value = decimal.Decimal('10') * MOCK_PRICES['GOOG']
    expected_value = cash_balance + aapl_value + goog_value
    
    portfolio_value = portfolio.get_portfolio_value()
    assert portfolio_value == expected_value, f"Portfolio value should be {expected_value}, got {portfolio_value}"
    print("Test passed: test_get_portfolio_value_with_assets")


def test_get_asset_allocation_multiple_assets():
    """Test asset allocation calculation with multiple assets."""
    bank = Bank()
    initial_balance = decimal.Decimal('100000.00')  # Smaller initial balance
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_017", initial_balance)
    
    # Add assets with different values
    portfolio.add_asset('AAPL', decimal.Decimal('100'), MOCK_PRICES['AAPL'])  # 15,000
    portfolio.add_asset('GOOG', decimal.Decimal('5'), MOCK_PRICES['GOOG'])    # 14,000
    portfolio.add_asset('TSLA', decimal.Decimal('50'), MOCK_PRICES['TSLA'])   # 12,500
    
    allocations = portfolio.get_asset_allocation()
    
    # Verify all assets have allocations
    assert 'AAPL' in allocations, "AAPL should have allocation"
    assert 'GOOG' in allocations, "GOOG should have allocation"
    assert 'TSLA' in allocations, "TSLA should have allocation"
    
    # Verify allocations sum to less than 100% (since cash is not included)
    total_allocation = sum(allocations.values())
    assert total_allocation < decimal.Decimal('100'), f"Asset allocations should sum to less than 100% (excluding cash), got {total_allocation}"
    assert total_allocation > decimal.Decimal('0'), f"Asset allocations should be positive, got {total_allocation}"
    print("Test passed: test_get_asset_allocation_multiple_assets")


def test_get_asset_allocation_empty_portfolio():
    """Test asset allocation with empty portfolio returns empty dict."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_018", decimal.Decimal('100000'))
    
    allocations = portfolio.get_asset_allocation()
    assert allocations == {}, "Empty portfolio should return empty allocation dict"
    print("Test passed: test_get_asset_allocation_empty_portfolio")


def test_update_prices_success():
    """Test successful price updates."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_019", decimal.Decimal('100000'))
    
    # Add asset
    portfolio.add_asset('AAPL', decimal.Decimal('100'), MOCK_PRICES['AAPL'])
    
    # Update prices
    new_prices = {
        'AAPL': decimal.Decimal('160.00'),
        'GOOG': decimal.Decimal('2900.00'),
        'TSLA': decimal.Decimal('260.00')
    }
    portfolio.update_prices(new_prices)
    
    # Verify prices updated
    for asset_id, price in new_prices.items():
        assert portfolio._mock_prices[asset_id] == price, f"Price for {asset_id} should be {price}"
    print("Test passed: test_update_prices_success")


def test_update_prices_negative_price_fail():
    """Test that updating with negative price raises ValueError."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_020", decimal.Decimal('100000'))
    
    try:
        portfolio.update_prices({'AAPL': decimal.Decimal('-100')})
        assert False, "Should have raised ValueError for negative price"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive price"
    print("Test passed: test_update_prices_negative_price_fail")


def test_portfolio_value_changes_with_price_updates():
    """Test that portfolio value changes when prices are updated."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_021", decimal.Decimal('100000'))
    
    # Add asset
    portfolio.add_asset('AAPL', decimal.Decimal('100'), MOCK_PRICES['AAPL'])
    initial_value = portfolio.get_portfolio_value()
    
    # Update price
    new_price = decimal.Decimal('160.00')
    portfolio.update_prices({'AAPL': new_price})
    new_value = portfolio.get_portfolio_value()
    
    # Verify value changed
    expected_change = decimal.Decimal('100') * (new_price - MOCK_PRICES['AAPL'])
    expected_value = initial_value + expected_change
    assert new_value == expected_value, f"Portfolio value should change with price update"
    print("Test passed: test_portfolio_value_changes_with_price_updates")


def test_calculate_volatility_success():
    """Test successful volatility calculation."""
    volatility = PortfolioManager.calculate_volatility(SAMPLE_RETURNS)
    
    # Verify volatility is positive and reasonable
    assert volatility > 0, "Volatility should be positive"
    assert volatility < decimal.Decimal('10'), "Volatility should be reasonable (less than 1000%)"
    
    # Verify it's annualized (should be higher than daily volatility)
    daily_vol = decimal.Decimal('0.01')  # Rough estimate
    assert volatility > daily_vol, "Annualized volatility should be higher than daily"
    print("Test passed: test_calculate_volatility_success")


def test_calculate_volatility_empty_returns_fail():
    """Test that calculating volatility with empty returns raises ValueError."""
    try:
        PortfolioManager.calculate_volatility([])
        assert False, "Should have raised ValueError for empty returns"
    except ValueError as e:
        assert "empty" in str(e).lower(), "Error message should mention empty returns"
    print("Test passed: test_calculate_volatility_empty_returns_fail")


def test_calculate_volatility_various_patterns():
    """Test volatility calculation with various return patterns."""
    # Test with constant returns (should give zero volatility)
    constant_returns = [decimal.Decimal('0.01')] * 10
    vol_constant = PortfolioManager.calculate_volatility(constant_returns)
    assert vol_constant == 0, "Constant returns should give zero volatility"
    
    # Test with high volatility returns
    high_vol_returns = [decimal.Decimal('0.1'), decimal.Decimal('-0.1')] * 5
    vol_high = PortfolioManager.calculate_volatility(high_vol_returns)
    assert vol_high > 0, "High volatility returns should give positive volatility"
    
    # Test with two returns (minimum for variance calculation)
    two_returns = [decimal.Decimal('0.01'), decimal.Decimal('0.02')]
    vol_two = PortfolioManager.calculate_volatility(two_returns)
    assert vol_two >= 0, "Two returns should give non-negative volatility"
    print("Test passed: test_calculate_volatility_various_patterns")


def test_stress_rapid_operations():
    """Test system integrity with 1000 rapid buy/sell operations."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_022", decimal.Decimal('10000000'))
    
    # Perform 1000 rapid operations
    for i in range(1000):
        asset_id = MOCK_ASSETS[i % len(MOCK_ASSETS)]
        quantity = decimal.Decimal('1')
        price = MOCK_PRICES[asset_id]
        
        if i % 2 == 0:
            # Buy operation
            portfolio.add_asset(asset_id, quantity, price)
        else:
            # Sell operation (if asset exists)
            if asset_id in portfolio.assets and portfolio.assets[asset_id]['quantity'] > 0:
                portfolio.remove_asset(asset_id, quantity, price)
    
    # Verify portfolio state is consistent
    portfolio_value = portfolio.get_portfolio_value()
    cash_balance = portfolio.get_cash_balance()
    
    # Calculate expected asset value
    asset_value = decimal.Decimal('0')
    for asset_id, asset_data in portfolio.assets.items():
        current_price = portfolio._mock_prices.get(asset_id, asset_data['last_price'])
        asset_value += asset_data['quantity'] * current_price
    
    expected_value = cash_balance + asset_value
    assert portfolio_value == expected_value, f"Portfolio value should be consistent after stress test"
    print("Test passed: test_stress_rapid_operations")


def test_complex_multi_asset_scenario():
    """Test complex multi-asset portfolio scenario."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_023", decimal.Decimal('2000000'))
    
    # Build complex portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('200'), MOCK_PRICES['AAPL'])
    portfolio.add_asset('GOOG', decimal.Decimal('20'), MOCK_PRICES['GOOG'])
    portfolio.add_asset('TSLA', decimal.Decimal('100'), MOCK_PRICES['TSLA'])
    portfolio.add_asset('MSFT', decimal.Decimal('150'), MOCK_PRICES['MSFT'])
    
    # Update prices
    new_prices = {
        'AAPL': decimal.Decimal('160.00'),
        'GOOG': decimal.Decimal('2900.00'),
        'TSLA': decimal.Decimal('260.00'),
        'MSFT': decimal.Decimal('320.00')
    }
    portfolio.update_prices(new_prices)
    
    # Perform some trades
    portfolio.remove_asset('AAPL', decimal.Decimal('50'), decimal.Decimal('165.00'))
    portfolio.add_asset('AMZN', decimal.Decimal('10'), MOCK_PRICES['AMZN'])
    
    # Verify portfolio state
    portfolio_value = portfolio.get_portfolio_value()
    allocations = portfolio.get_asset_allocation()
    
    # Verify all assets have allocations (should be 5: AAPL, GOOG, TSLA, MSFT, AMZN)
    assert len(allocations) == 5, f"Should have 5 assets with allocations, got {len(allocations)}"
    
    # Verify allocations sum to less than 100% (since cash is not included)
    total_allocation = sum(allocations.values())
    assert total_allocation < decimal.Decimal('100'), f"Asset allocations should sum to less than 100% (excluding cash), got {total_allocation}"
    assert total_allocation > decimal.Decimal('0'), f"Asset allocations should be positive, got {total_allocation}"
    
    # Verify portfolio value is positive
    assert portfolio_value > 0, "Portfolio value should be positive"
    print("Test passed: test_complex_multi_asset_scenario")


def test_bank_account_consistency():
    """Test that bank account state is consistent with portfolio state."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_024", decimal.Decimal('1000000'))
    
    # Add some assets
    portfolio.add_asset('AAPL', decimal.Decimal('100'), MOCK_PRICES['AAPL'])
    portfolio.add_asset('GOOG', decimal.Decimal('10'), MOCK_PRICES['GOOG'])
    
    # Verify bank account balance matches portfolio cash
    bank_balance = bank.get_balance(portfolio.account_id)
    portfolio_cash = portfolio.get_cash_balance()
    assert bank_balance == portfolio_cash, "Bank balance should match portfolio cash"
    
    # Perform some operations
    portfolio.remove_asset('AAPL', decimal.Decimal('50'), decimal.Decimal('160.00'))
    
    # Verify consistency after operations
    bank_balance_after = bank.get_balance(portfolio.account_id)
    portfolio_cash_after = portfolio.get_cash_balance()
    assert bank_balance_after == portfolio_cash_after, "Bank balance should remain consistent"
    
    # Verify transaction history exists
    history = bank.get_transaction_history(portfolio.account_id)
    assert len(history) > 0, "Should have transaction history"
    print("Test passed: test_bank_account_consistency")


def test_realized_pnl_calculation():
    """Test realized P&L calculation helper method."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_025", decimal.Decimal('100000'))
    
    # Add asset
    cost_basis = decimal.Decimal('100.00')
    portfolio.add_asset('AAPL', decimal.Decimal('100'), cost_basis)
    
    # Calculate P&L for potential sale
    sale_price = decimal.Decimal('120.00')
    quantity = decimal.Decimal('50')
    realized_pnl = portfolio.get_realized_pnl('AAPL', sale_price, quantity)
    
    expected_pnl = (sale_price - cost_basis) * quantity
    assert realized_pnl == expected_pnl, f"Realized P&L should be {expected_pnl}, got {realized_pnl}"
    
    # Test with loss
    loss_price = decimal.Decimal('80.00')
    loss_pnl = portfolio.get_realized_pnl('AAPL', loss_price, quantity)
    expected_loss = (loss_price - cost_basis) * quantity
    assert loss_pnl == expected_loss, f"Loss P&L should be {expected_loss}, got {loss_pnl}"
    print("Test passed: test_realized_pnl_calculation")


def test_asset_holdings_copy():
    """Test that get_asset_holdings returns a proper copy."""
    bank = Bank()
    portfolio = PortfolioManager(bank, "TEST_PORTFOLIO_026", decimal.Decimal('100000'))
    
    # Add asset
    portfolio.add_asset('AAPL', decimal.Decimal('100'), MOCK_PRICES['AAPL'])
    
    # Get holdings copy
    holdings = portfolio.get_asset_holdings()
    
    # Modify the copy
    holdings['AAPL']['quantity'] = decimal.Decimal('999')
    
    # Verify original is unchanged
    assert portfolio.assets['AAPL']['quantity'] == decimal.Decimal('100'), "Original should be unchanged"
    print("Test passed: test_asset_holdings_copy")


def run_all_tests():
    """
    Execute all test cases and report results.
    
    Returns:
        int: Number of tests that passed.
    """
    test_functions = [
        test_initialization_success,
        test_initialization_negative_balance_fail,
        test_initialization_empty_portfolio_id_fail,
        test_add_asset_success_new,
        test_add_asset_success_existing,
        test_add_asset_insufficient_funds_fail,
        test_add_asset_invalid_quantity_fail,
        test_add_asset_invalid_price_fail,
        test_add_asset_exceeds_max_limit_fail,
        test_remove_asset_success_partial,
        test_remove_asset_success_all,
        test_remove_asset_nonexistent_fail,
        test_remove_asset_insufficient_quantity_fail,
        test_remove_asset_invalid_quantity_fail,
        test_remove_asset_invalid_price_fail,
        test_get_portfolio_value_cash_only,
        test_get_portfolio_value_with_assets,
        test_get_asset_allocation_multiple_assets,
        test_get_asset_allocation_empty_portfolio,
        test_update_prices_success,
        test_update_prices_negative_price_fail,
        test_portfolio_value_changes_with_price_updates,
        test_calculate_volatility_success,
        test_calculate_volatility_empty_returns_fail,
        test_calculate_volatility_various_patterns,
        test_stress_rapid_operations,
        test_complex_multi_asset_scenario,
        test_bank_account_consistency,
        test_realized_pnl_calculation,
        test_asset_holdings_copy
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
        print("All tests passed! Portfolio management system is working correctly.")
    else:
        print(f"{total_tests - passed_count} tests failed. Please review the implementation.")
    
    return passed_count


if __name__ == "__main__":
    run_all_tests()
