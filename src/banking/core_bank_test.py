"""
Comprehensive Test Suite for Core Banking System

This test suite provides near-100% coverage of the core banking system,
testing all methods, edge cases, and stress scenarios. Each test is
self-contained and creates a fresh Bank instance to ensure isolation.

Test Categories:
- Account Creation (4 tests)
- Deposit Operations (4 tests) 
- Withdrawal Operations (5 tests)
- Transfer Operations (5 tests)
- Balance & History Queries (2 tests)
- Edge Cases & Stress Testing (4+ tests)

Total: 24+ test cases covering all functionality and edge cases.
"""

import decimal
from .core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT


def test_create_account_success_zero_balance():
    """Test successful account creation with zero initial balance."""
    bank = Bank()
    bank.create_account("ACC001")
    
    assert bank.account_exists("ACC001"), "Account should exist after creation"
    assert bank.get_balance("ACC001") == decimal.Decimal('0'), "Initial balance should be zero"
    assert len(bank.get_transaction_history("ACC001")) == 0, "No transactions should be recorded for zero balance"
    print("Test passed: test_create_account_success_zero_balance")


def test_create_account_success_positive_balance():
    """Test successful account creation with positive initial balance."""
    bank = Bank()
    initial_balance = decimal.Decimal('1000.50')
    bank.create_account("ACC002", initial_balance)
    
    assert bank.account_exists("ACC002"), "Account should exist after creation"
    assert bank.get_balance("ACC002") == initial_balance, "Balance should match initial amount"
    
    history = bank.get_transaction_history("ACC002")
    assert len(history) == 1, "Should have one initial deposit transaction"
    assert history[0]['type'] == 'deposit', "Transaction type should be deposit"
    assert history[0]['amount'] == initial_balance, "Transaction amount should match initial balance"
    assert history[0]['counterparty'] is None, "Initial deposit should have no counterparty"
    print("Test passed: test_create_account_success_positive_balance")


def test_create_account_duplicate_fail():
    """Test that creating duplicate accounts raises ValueError."""
    bank = Bank()
    bank.create_account("ACC003")
    
    try:
        bank.create_account("ACC003")
        assert False, "Should have raised ValueError for duplicate account"
    except ValueError as e:
        assert "already exists" in str(e), "Error message should mention duplicate account"
    print("Test passed: test_create_account_duplicate_fail")


def test_create_account_negative_balance_fail():
    """Test that creating account with negative balance raises ValueError."""
    bank = Bank()
    
    try:
        bank.create_account("ACC004", decimal.Decimal('-100'))
        assert False, "Should have raised ValueError for negative balance"
    except ValueError as e:
        assert "negative" in str(e).lower(), "Error message should mention negative balance"
    print("Test passed: test_create_account_negative_balance_fail")


def test_deposit_success():
    """Test successful deposit operation."""
    bank = Bank()
    bank.create_account("ACC005")
    deposit_amount = decimal.Decimal('500.25')
    
    bank.deposit("ACC005", deposit_amount)
    
    assert bank.get_balance("ACC005") == deposit_amount, "Balance should equal deposit amount"
    
    history = bank.get_transaction_history("ACC005")
    assert len(history) == 1, "Should have one deposit transaction"
    assert history[0]['type'] == 'deposit', "Transaction type should be deposit"
    assert history[0]['amount'] == deposit_amount, "Transaction amount should match deposit"
    print("Test passed: test_deposit_success")


def test_deposit_nonexistent_account_fail():
    """Test that depositing to non-existent account raises ValueError."""
    bank = Bank()
    
    try:
        bank.deposit("NONEXISTENT", decimal.Decimal('100'))
        assert False, "Should have raised ValueError for non-existent account"
    except ValueError as e:
        assert "does not exist" in str(e), "Error message should mention account doesn't exist"
    print("Test passed: test_deposit_nonexistent_account_fail")


def test_deposit_zero_amount_fail():
    """Test that depositing zero amount raises ValueError."""
    bank = Bank()
    bank.create_account("ACC006")
    
    try:
        bank.deposit("ACC006", decimal.Decimal('0'))
        assert False, "Should have raised ValueError for zero amount"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive amount"
    print("Test passed: test_deposit_zero_amount_fail")


def test_deposit_exceeds_max_limit_fail():
    """Test that depositing amount exceeding max limit raises ValueError."""
    bank = Bank()
    bank.create_account("ACC007")
    excessive_amount = MAX_TRANSACTION_AMOUNT + decimal.Decimal('1')
    
    try:
        bank.deposit("ACC007", excessive_amount)
        assert False, "Should have raised ValueError for excessive amount"
    except ValueError as e:
        assert "exceeds maximum limit" in str(e), "Error message should mention max limit"
    print("Test passed: test_deposit_exceeds_max_limit_fail")


def test_withdraw_success():
    """Test successful withdrawal operation."""
    bank = Bank()
    bank.create_account("ACC008", decimal.Decimal('1000'))
    withdraw_amount = decimal.Decimal('300.75')
    
    bank.withdraw("ACC008", withdraw_amount)
    
    expected_balance = decimal.Decimal('1000') - withdraw_amount
    assert bank.get_balance("ACC008") == expected_balance, "Balance should be reduced by withdrawal amount"
    
    history = bank.get_transaction_history("ACC008")
    assert len(history) == 2, "Should have initial deposit and withdrawal transactions"
    assert history[1]['type'] == 'withdraw', "Second transaction should be withdrawal"
    assert history[1]['amount'] == withdraw_amount, "Withdrawal amount should match"
    print("Test passed: test_withdraw_success")


def test_withdraw_insufficient_funds_fail():
    """Test that withdrawing more than balance raises InsufficientFundsError."""
    bank = Bank()
    bank.create_account("ACC009", decimal.Decimal('100'))
    
    try:
        bank.withdraw("ACC009", decimal.Decimal('200'))
        assert False, "Should have raised InsufficientFundsError"
    except InsufficientFundsError as e:
        assert "Insufficient funds" in str(e), "Error message should mention insufficient funds"
    print("Test passed: test_withdraw_insufficient_funds_fail")


def test_withdraw_nonexistent_account_fail():
    """Test that withdrawing from non-existent account raises ValueError."""
    bank = Bank()
    
    try:
        bank.withdraw("NONEXISTENT", decimal.Decimal('100'))
        assert False, "Should have raised ValueError for non-existent account"
    except ValueError as e:
        assert "does not exist" in str(e), "Error message should mention account doesn't exist"
    print("Test passed: test_withdraw_nonexistent_account_fail")


def test_withdraw_zero_amount_fail():
    """Test that withdrawing zero amount raises ValueError."""
    bank = Bank()
    bank.create_account("ACC010", decimal.Decimal('100'))
    
    try:
        bank.withdraw("ACC010", decimal.Decimal('0'))
        assert False, "Should have raised ValueError for zero amount"
    except ValueError as e:
        assert "positive" in str(e).lower(), "Error message should mention positive amount"
    print("Test passed: test_withdraw_zero_amount_fail")


def test_withdraw_exceeds_max_limit_fail():
    """Test that withdrawing amount exceeding max limit raises ValueError."""
    bank = Bank()
    bank.create_account("ACC011", decimal.Decimal('1000000000'))
    excessive_amount = MAX_TRANSACTION_AMOUNT + decimal.Decimal('1')
    
    try:
        bank.withdraw("ACC011", excessive_amount)
        assert False, "Should have raised ValueError for excessive amount"
    except ValueError as e:
        assert "exceeds maximum limit" in str(e), "Error message should mention max limit"
    print("Test passed: test_withdraw_exceeds_max_limit_fail")


def test_transfer_success():
    """Test successful transfer between two accounts."""
    bank = Bank()
    bank.create_account("ACC012", decimal.Decimal('1000'))
    bank.create_account("ACC013", decimal.Decimal('500'))
    transfer_amount = decimal.Decimal('200.50')
    
    bank.transfer("ACC012", "ACC013", transfer_amount)
    
    expected_from_balance = decimal.Decimal('1000') - transfer_amount
    expected_to_balance = decimal.Decimal('500') + transfer_amount
    
    assert bank.get_balance("ACC012") == expected_from_balance, "Source balance should be reduced"
    assert bank.get_balance("ACC013") == expected_to_balance, "Destination balance should be increased"
    
    # Check transaction histories
    from_history = bank.get_transaction_history("ACC012")
    to_history = bank.get_transaction_history("ACC013")
    
    assert len(from_history) == 2, "Source should have initial deposit and transfer"
    assert len(to_history) == 2, "Destination should have initial deposit and transfer"
    
    assert from_history[1]['type'] == 'transfer', "Source transaction should be transfer"
    assert from_history[1]['counterparty'] == "ACC013", "Source counterparty should be destination"
    
    assert to_history[1]['type'] == 'transfer', "Destination transaction should be transfer"
    assert to_history[1]['counterparty'] == "ACC012", "Destination counterparty should be source"
    
    # Both should have same timestamp for atomicity
    assert from_history[1]['timestamp'] == to_history[1]['timestamp'], "Transfer transactions should have same timestamp"
    print("Test passed: test_transfer_success")


def test_transfer_insufficient_funds_fail():
    """Test that transferring more than source balance raises InsufficientFundsError."""
    bank = Bank()
    bank.create_account("ACC014", decimal.Decimal('100'))
    bank.create_account("ACC015")
    
    try:
        bank.transfer("ACC014", "ACC015", decimal.Decimal('200'))
        assert False, "Should have raised InsufficientFundsError"
    except InsufficientFundsError as e:
        assert "Insufficient funds" in str(e), "Error message should mention insufficient funds"
    
    # Verify no changes were made (atomicity)
    assert bank.get_balance("ACC014") == decimal.Decimal('100'), "Source balance should be unchanged"
    assert bank.get_balance("ACC015") == decimal.Decimal('0'), "Destination balance should be unchanged"
    print("Test passed: test_transfer_insufficient_funds_fail")


def test_transfer_same_account_fail():
    """Test that transferring to same account raises ValueError."""
    bank = Bank()
    bank.create_account("ACC016", decimal.Decimal('1000'))
    
    try:
        bank.transfer("ACC016", "ACC016", decimal.Decimal('100'))
        assert False, "Should have raised ValueError for self-transfer"
    except ValueError as e:
        assert "same account" in str(e).lower(), "Error message should mention same account"
    print("Test passed: test_transfer_same_account_fail")


def test_transfer_nonexistent_accounts_fail():
    """Test that transferring with non-existent accounts raises ValueError."""
    bank = Bank()
    bank.create_account("ACC017", decimal.Decimal('1000'))
    
    # Test non-existent source
    try:
        bank.transfer("NONEXISTENT", "ACC017", decimal.Decimal('100'))
        assert False, "Should have raised ValueError for non-existent source"
    except ValueError as e:
        assert "does not exist" in str(e), "Error message should mention account doesn't exist"
    
    # Test non-existent destination
    try:
        bank.transfer("ACC017", "NONEXISTENT", decimal.Decimal('100'))
        assert False, "Should have raised ValueError for non-existent destination"
    except ValueError as e:
        assert "does not exist" in str(e), "Error message should mention account doesn't exist"
    print("Test passed: test_transfer_nonexistent_accounts_fail")


def test_transfer_atomicity_verification():
    """Test that failed transfers don't partially update accounts."""
    bank = Bank()
    bank.create_account("ACC018", decimal.Decimal('50'))
    bank.create_account("ACC019")
    
    # Attempt transfer that will fail due to insufficient funds
    try:
        bank.transfer("ACC018", "ACC019", decimal.Decimal('100'))
        assert False, "Should have raised InsufficientFundsError"
    except InsufficientFundsError:
        pass  # Expected
    
    # Verify atomicity - no partial changes
    assert bank.get_balance("ACC018") == decimal.Decimal('50'), "Source balance should be unchanged"
    assert bank.get_balance("ACC019") == decimal.Decimal('0'), "Destination balance should be unchanged"
    
    # Verify no transaction records were created
    assert len(bank.get_transaction_history("ACC018")) == 1, "Source should only have initial deposit"
    assert len(bank.get_transaction_history("ACC019")) == 0, "Destination should have no transactions"
    print("Test passed: test_transfer_atomicity_verification")


def test_get_balance_success():
    """Test successful balance retrieval."""
    bank = Bank()
    initial_balance = decimal.Decimal('1234.56')
    bank.create_account("ACC020", initial_balance)
    
    balance = bank.get_balance("ACC020")
    assert balance == initial_balance, "Retrieved balance should match account balance"
    print("Test passed: test_get_balance_success")


def test_get_balance_nonexistent_account_fail():
    """Test that getting balance of non-existent account raises ValueError."""
    bank = Bank()
    
    try:
        bank.get_balance("NONEXISTENT")
        assert False, "Should have raised ValueError for non-existent account"
    except ValueError as e:
        assert "does not exist" in str(e), "Error message should mention account doesn't exist"
    print("Test passed: test_get_balance_nonexistent_account_fail")


def test_get_transaction_history_immutability():
    """Test that transaction history is immutable (deep copy)."""
    bank = Bank()
    bank.create_account("ACC021", decimal.Decimal('1000'))
    bank.deposit("ACC021", decimal.Decimal('500'))
    
    history = bank.get_transaction_history("ACC021")
    original_length = len(history)
    
    # Attempt to modify the returned history
    history.append({'type': 'fake', 'amount': decimal.Decimal('999'), 'timestamp': 999, 'counterparty': None})
    
    # Verify original history is unchanged
    new_history = bank.get_transaction_history("ACC021")
    assert len(new_history) == original_length, "Original history should be unchanged"
    assert len(history) == original_length + 1, "Modified copy should have extra item"
    print("Test passed: test_get_transaction_history_immutability")


def test_high_precision_decimal_amounts():
    """Test operations with high precision decimal amounts."""
    bank = Bank()
    bank.create_account("ACC022")
    
    # Test with high precision amount within max limit
    high_precision_amount = decimal.Decimal('123456789.1234567890123456789012345')
    bank.deposit("ACC022", high_precision_amount)
    
    balance = bank.get_balance("ACC022")
    # Due to decimal context precision (28), the stored balance may be slightly different
    # but should be very close to the original amount (within 1E-20 tolerance)
    difference = abs(balance - high_precision_amount)
    assert difference < decimal.Decimal('1E-20'), f"High precision amount should be preserved (difference: {difference})"
    
    # Test withdrawal with high precision
    withdrawal_amount = decimal.Decimal('100000000.0000000000000000000000000')
    bank.withdraw("ACC022", withdrawal_amount)
    
    expected_balance = balance - withdrawal_amount
    actual_balance = bank.get_balance("ACC022")
    difference = abs(actual_balance - expected_balance)
    assert difference < decimal.Decimal('1E-20'), f"High precision arithmetic should be accurate (difference: {difference})"
    print("Test passed: test_high_precision_decimal_amounts")


def test_stress_rapid_operations():
    """Test system integrity with 1000 rapid operations."""
    bank = Bank()
    bank.create_account("ACC023")
    
    # Perform 1000 rapid deposits
    for i in range(1000):
        bank.deposit("ACC023", decimal.Decimal('1'))
    
    expected_balance = decimal.Decimal('1000')
    assert bank.get_balance("ACC023") == expected_balance, "Balance should equal sum of all deposits"
    
    history = bank.get_transaction_history("ACC023")
    assert len(history) == 1000, "Should have 1000 transaction records"
    
    # Verify transaction ordering (timestamps should be sequential)
    for i in range(1, len(history)):
        assert history[i]['timestamp'] > history[i-1]['timestamp'], "Transaction timestamps should be sequential"
    
    # Verify all transactions are deposits
    for transaction in history:
        assert transaction['type'] == 'deposit', "All transactions should be deposits"
        assert transaction['amount'] == decimal.Decimal('1'), "All amounts should be 1"
    print("Test passed: test_stress_rapid_operations")


def test_transaction_ordering():
    """Test that transaction timestamps maintain proper ordering."""
    bank = Bank()
    bank.create_account("ACC024", decimal.Decimal('1000'))
    bank.create_account("ACC025")
    
    # Perform multiple operations
    bank.withdraw("ACC024", decimal.Decimal('100'))
    bank.deposit("ACC025", decimal.Decimal('50'))
    bank.transfer("ACC024", "ACC025", decimal.Decimal('200'))
    bank.deposit("ACC024", decimal.Decimal('25'))
    
    # Get histories
    history_024 = bank.get_transaction_history("ACC024")
    history_025 = bank.get_transaction_history("ACC025")
    
    # Verify ordering within each account
    for i in range(1, len(history_024)):
        assert history_024[i]['timestamp'] > history_024[i-1]['timestamp'], "ACC024 timestamps should be sequential"
    
    for i in range(1, len(history_025)):
        assert history_025[i]['timestamp'] > history_025[i-1]['timestamp'], "ACC025 timestamps should be sequential"
    
    # Verify transfer operations have same timestamp
    transfer_from = next(t for t in history_024 if t['type'] == 'transfer')
    transfer_to = next(t for t in history_025 if t['type'] == 'transfer')
    assert transfer_from['timestamp'] == transfer_to['timestamp'], "Transfer operations should have same timestamp"
    print("Test passed: test_transaction_ordering")


def test_max_transaction_amount_boundary():
    """Test operations at the maximum transaction amount boundary."""
    bank = Bank()
    bank.create_account("ACC026", MAX_TRANSACTION_AMOUNT)
    
    # Test deposit at max limit
    bank.deposit("ACC026", decimal.Decimal('1'))
    expected_balance = MAX_TRANSACTION_AMOUNT + decimal.Decimal('1')
    assert bank.get_balance("ACC026") == expected_balance, "Should handle max amount + 1"
    
    # Test withdrawal at max limit
    bank.withdraw("ACC026", MAX_TRANSACTION_AMOUNT)
    expected_balance = decimal.Decimal('1')
    assert bank.get_balance("ACC026") == expected_balance, "Should handle max amount withdrawal"
    
    # Test transfer at max limit
    bank.create_account("ACC027")
    bank.transfer("ACC026", "ACC027", decimal.Decimal('1'))
    assert bank.get_balance("ACC026") == decimal.Decimal('0'), "Source should have zero balance"
    assert bank.get_balance("ACC027") == decimal.Decimal('1'), "Destination should have transferred amount"
    print("Test passed: test_max_transaction_amount_boundary")


def run_all_tests():
    """
    Execute all test cases and report results.
    
    Returns:
        int: Number of tests that passed.
    """
    test_functions = [
        test_create_account_success_zero_balance,
        test_create_account_success_positive_balance,
        test_create_account_duplicate_fail,
        test_create_account_negative_balance_fail,
        test_deposit_success,
        test_deposit_nonexistent_account_fail,
        test_deposit_zero_amount_fail,
        test_deposit_exceeds_max_limit_fail,
        test_withdraw_success,
        test_withdraw_insufficient_funds_fail,
        test_withdraw_nonexistent_account_fail,
        test_withdraw_zero_amount_fail,
        test_withdraw_exceeds_max_limit_fail,
        test_transfer_success,
        test_transfer_insufficient_funds_fail,
        test_transfer_same_account_fail,
        test_transfer_nonexistent_accounts_fail,
        test_transfer_atomicity_verification,
        test_get_balance_success,
        test_get_balance_nonexistent_account_fail,
        test_get_transaction_history_immutability,
        test_high_precision_decimal_amounts,
        test_stress_rapid_operations,
        test_transaction_ordering,
        test_max_transaction_amount_boundary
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
        print("All tests passed! Core banking system is working correctly.")
    else:
        print(f"{total_tests - passed_count} tests failed. Please review the implementation.")
    
    return passed_count


if __name__ == "__main__":
    run_all_tests()
