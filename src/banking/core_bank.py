"""
Core Banking System Module

A simulated core banking system designed for hedge fund software suites.
Provides secure account management, transaction processing, and immutable ledgers
using only Python standard library for maximum portability and security.

Key Features:
- High-precision decimal arithmetic to avoid floating-point errors
- Atomic transaction semantics with rollback capability
- Immutable transaction ledger for audit trails
- O(1) account lookups using dictionary-based storage
- Comprehensive input validation and error handling

Design Philosophy:
- Financial accuracy through decimal.Decimal for all monetary calculations
- Simulated atomicity without threading complexity for single-threaded environments
- Extensible architecture for future integration with trading modules
- Risk management through transaction amount limits and validation
"""

import decimal
from typing import Dict, List, Optional
from copy import deepcopy


# Set high precision for financial calculations to avoid rounding errors
decimal.getcontext().prec = 28

# Maximum transaction amount for risk management (1 billion)
MAX_TRANSACTION_AMOUNT = decimal.Decimal('1_000_000_000')


class InsufficientFundsError(Exception):
    """
    Custom exception raised when attempting to withdraw or transfer
    more funds than available in the account.
    
    This exception provides clear error messaging for insufficient balance
    scenarios, which are common in banking operations and require
    specific handling in financial applications.
    """
    pass


class Bank:
    """
    Core banking system managing multiple accounts with secure transaction processing.
    
    This class provides the foundation for a hedge fund's core banking operations,
    supporting account creation, deposits, withdrawals, transfers, and transaction
    history tracking. All operations use decimal arithmetic for financial precision
    and include comprehensive validation for security and data integrity.
    
    Attributes:
        _accounts (Dict[str, Dict]): Account storage with O(1) lookup performance.
            Each account contains 'balance' (Decimal) and 'history' (List[Dict]).
        _transaction_counter (int): Incrementing counter for transaction timestamps,
            ensuring deterministic ordering without time.time() complexity.
    
    Thread Safety:
        This implementation uses simulated atomicity without actual threading.
        For production multi-threaded environments, consider adding threading.Lock
        around critical sections or implementing a proper transaction manager.
    """
    
    def __init__(self):
        """
        Initialize a new Bank instance with empty account storage.
        
        The transaction counter starts at 0 and increments with each operation
        to provide deterministic ordering for the immutable transaction ledger.
        """
        self._accounts: Dict[str, Dict] = {}
        self._transaction_counter: int = 0
    
    def create_account(self, account_id: str, initial_balance: decimal.Decimal = decimal.Decimal('0')) -> None:
        """
        Create a new account with the specified ID and initial balance.
        
        Args:
            account_id (str): Unique identifier for the account. Must be non-empty.
            initial_balance (decimal.Decimal): Starting balance for the account.
                Must be non-negative. Defaults to zero.
        
        Raises:
            ValueError: If account_id is empty, account already exists,
                       or initial_balance is negative.
        
        Note:
            If initial_balance > 0, an initial deposit transaction is recorded
            in the account's transaction history for complete audit trail.
        """
        # Validate account ID
        if not account_id or not account_id.strip():
            raise ValueError("Account ID cannot be empty or whitespace")
        
        # Validate initial balance
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")
        
        # Check for duplicate account
        if account_id in self._accounts:
            raise ValueError(f"Account '{account_id}' already exists")
        
        # Create account with empty transaction history
        self._accounts[account_id] = {
            'balance': initial_balance,
            'history': []
        }
        
        # Record initial deposit if balance > 0
        if initial_balance > 0:
            self._transaction_counter += 1
            self._accounts[account_id]['history'].append({
                'type': 'deposit',
                'amount': initial_balance,
                'timestamp': self._transaction_counter,
                'counterparty': None
            })
    
    def deposit(self, account_id: str, amount: decimal.Decimal) -> None:
        """
        Deposit funds into the specified account.
        
        Args:
            account_id (str): ID of the account to deposit into.
            amount (decimal.Decimal): Amount to deposit. Must be positive
                and not exceed MAX_TRANSACTION_AMOUNT.
        
        Raises:
            ValueError: If account doesn't exist, amount is non-positive,
                       or amount exceeds maximum transaction limit.
        """
        # Validate account exists
        if account_id not in self._accounts:
            raise ValueError(f"Account '{account_id}' does not exist")
        
        # Validate amount
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        
        if amount > MAX_TRANSACTION_AMOUNT:
            raise ValueError(f"Transaction amount exceeds maximum limit of {MAX_TRANSACTION_AMOUNT}")
        
        # Update balance and record transaction
        self._transaction_counter += 1
        self._accounts[account_id]['balance'] += amount
        self._accounts[account_id]['history'].append({
            'type': 'deposit',
            'amount': amount,
            'timestamp': self._transaction_counter,
            'counterparty': None
        })
    
    def withdraw(self, account_id: str, amount: decimal.Decimal) -> None:
        """
        Withdraw funds from the specified account.
        
        Args:
            account_id (str): ID of the account to withdraw from.
            amount (decimal.Decimal): Amount to withdraw. Must be positive
                and not exceed MAX_TRANSACTION_AMOUNT.
        
        Raises:
            ValueError: If account doesn't exist, amount is non-positive,
                       or amount exceeds maximum transaction limit.
            InsufficientFundsError: If account balance is insufficient
                                   for the withdrawal amount.
        """
        # Validate account exists
        if account_id not in self._accounts:
            raise ValueError(f"Account '{account_id}' does not exist")
        
        # Validate amount
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if amount > MAX_TRANSACTION_AMOUNT:
            raise ValueError(f"Transaction amount exceeds maximum limit of {MAX_TRANSACTION_AMOUNT}")
        
        # Check sufficient balance
        current_balance = self._accounts[account_id]['balance']
        if current_balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds: requested {amount}, available {current_balance}"
            )
        
        # Update balance and record transaction
        self._transaction_counter += 1
        self._accounts[account_id]['balance'] -= amount
        self._accounts[account_id]['history'].append({
            'type': 'withdraw',
            'amount': amount,
            'timestamp': self._transaction_counter,
            'counterparty': None
        })
    
    def transfer(self, from_id: str, to_id: str, amount: decimal.Decimal) -> None:
        """
        Transfer funds between two accounts atomically.
        
        This method ensures atomicity by validating all conditions before
        making any state changes. If any validation fails, no changes are made.
        
        Args:
            from_id (str): ID of the source account.
            to_id (str): ID of the destination account.
            amount (decimal.Decimal): Amount to transfer. Must be positive
                and not exceed MAX_TRANSACTION_AMOUNT.
        
        Raises:
            ValueError: If either account doesn't exist, amount is non-positive,
                       amount exceeds maximum limit, or from_id equals to_id.
            InsufficientFundsError: If source account has insufficient balance.
        """
        # Validate both accounts exist
        if from_id not in self._accounts:
            raise ValueError(f"Source account '{from_id}' does not exist")
        
        if to_id not in self._accounts:
            raise ValueError(f"Destination account '{to_id}' does not exist")
        
        # Validate amount
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        
        if amount > MAX_TRANSACTION_AMOUNT:
            raise ValueError(f"Transaction amount exceeds maximum limit of {MAX_TRANSACTION_AMOUNT}")
        
        # Prevent self-transfer
        if from_id == to_id:
            raise ValueError("Cannot transfer to the same account")
        
        # Check sufficient balance in source account
        source_balance = self._accounts[from_id]['balance']
        if source_balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds for transfer: requested {amount}, available {source_balance}"
            )
        
        # Perform atomic transfer with shared timestamp
        # This simulates atomicity without actual threading - in a multi-threaded
        # environment, this section would be protected by locks
        self._transaction_counter += 1
        shared_timestamp = self._transaction_counter
        
        # Update source account (withdrawal)
        self._accounts[from_id]['balance'] -= amount
        self._accounts[from_id]['history'].append({
            'type': 'transfer',
            'amount': amount,
            'timestamp': shared_timestamp,
            'counterparty': to_id
        })
        
        # Update destination account (deposit)
        self._accounts[to_id]['balance'] += amount
        self._accounts[to_id]['history'].append({
            'type': 'transfer',
            'amount': amount,
            'timestamp': shared_timestamp,
            'counterparty': from_id
        })
    
    def get_balance(self, account_id: str) -> decimal.Decimal:
        """
        Get the current balance of the specified account.
        
        Args:
            account_id (str): ID of the account to query.
        
        Returns:
            decimal.Decimal: Current account balance.
        
        Raises:
            ValueError: If account doesn't exist.
        """
        if account_id not in self._accounts:
            raise ValueError(f"Account '{account_id}' does not exist")
        
        return self._accounts[account_id]['balance']
    
    def get_transaction_history(self, account_id: str) -> List[Dict]:
        """
        Get an immutable copy of the account's transaction history.
        
        The returned list is a deep copy to prevent external modification
        of the internal transaction ledger, maintaining data integrity.
        
        Args:
            account_id (str): ID of the account to query.
        
        Returns:
            List[Dict]: Deep copy of transaction history. Each transaction
            contains 'type', 'amount', 'timestamp', and 'counterparty' fields.
        
        Raises:
            ValueError: If account doesn't exist.
        """
        if account_id not in self._accounts:
            raise ValueError(f"Account '{account_id}' does not exist")
        
        # Return deep copy to ensure immutability
        return deepcopy(self._accounts[account_id]['history'])
    
    def get_account_count(self) -> int:
        """
        Get the total number of accounts in the bank.
        
        Returns:
            int: Number of accounts.
        """
        return len(self._accounts)
    
    def account_exists(self, account_id: str) -> bool:
        """
        Check if an account exists.
        
        Args:
            account_id (str): ID of the account to check.
        
        Returns:
            bool: True if account exists, False otherwise.
        """
        return account_id in self._accounts
