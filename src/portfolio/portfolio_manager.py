"""
Portfolio Management System Module

A comprehensive portfolio management system designed for hedge fund software suites.
Integrates with the core banking system to provide asset allocation, performance tracking,
and risk metrics using high-precision decimal arithmetic for financial accuracy.

Key Features:
- Real-time portfolio valuation with mark-to-market accounting
- Asset allocation tracking and risk management
- Integration with core banking system for cash flow management
- Volatility calculation for risk assessment
- Cost basis tracking for P&L attribution
- Mock price feeds for realistic market simulation

Design Philosophy:
- Financial accuracy through decimal.Decimal for all monetary calculations
- Integration with Bank system for atomic cash operations and audit trails
- Dual price tracking (cost basis vs market price) for accurate P&L calculation
- Extensible architecture for future integration with trading algorithms
- Risk management through position sizing and allocation controls

Hedge Fund Accounting Principles:
- Cost Basis: Original purchase price used for realized P&L calculation
- Mark-to-Market: Current market price for unrealized P&L and NAV calculation
- Cash Flow Tracking: All asset purchases reduce cash, sales increase cash
- NAV Calculation: Total portfolio value = Cash + Sum(Quantity × Market Price)
- Realized P&L: (Sale Price - Cost Basis) × Quantity sold
- Unrealized P&L: (Market Price - Cost Basis) × Current Quantity
"""

import decimal
import math
from typing import Dict, List
from src.banking.core_bank import Bank, InsufficientFundsError, MAX_TRANSACTION_AMOUNT


# Set high precision for financial calculations to avoid rounding errors
decimal.getcontext().prec = 28


class PortfolioManager:
    """
    Portfolio management system integrated with core banking functionality.
    
    This class manages asset allocations, tracks portfolio performance, and computes
    risk metrics while maintaining integration with the Bank system for cash flow
    management. All operations use decimal arithmetic for financial precision.
    
    The portfolio manager creates a dedicated bank account for each portfolio,
    ensuring proper cash flow tracking and audit trails for all transactions.
    
    Attributes:
        bank (Bank): Core banking system instance for cash management
        portfolio_id (str): Unique identifier for this portfolio
        account_id (str): Bank account ID for this portfolio (portfolio_{portfolio_id})
        assets (Dict[str, Dict]): Asset holdings with quantity, cost basis, and last price
        _mock_prices (Dict[str, decimal.Decimal]): Mock market prices for valuation
    
    Integration Design:
        - All cash movements go through the Bank system for atomicity
        - Portfolio account naming: portfolio_{portfolio_id}
        - Asset purchases withdraw cash, sales deposit cash
        - Maintains cost basis for realized P&L calculation
        - Uses market prices for unrealized P&L and NAV calculation
    """
    
    def __init__(self, bank: Bank, portfolio_id: str, initial_balance: decimal.Decimal):
        """
        Initialize a new portfolio manager with initial funding.
        
        Creates a dedicated bank account for the portfolio and funds it with the
        specified initial balance. This enforces proper capitalization discipline
        and ensures the portfolio has cash available for asset purchases.
        
        Args:
            bank (Bank): Core banking system instance for cash management
            portfolio_id (str): Unique identifier for this portfolio. Must be non-empty.
            initial_balance (decimal.Decimal): Initial cash funding for the portfolio.
                Must be non-negative.
        
        Raises:
            ValueError: If portfolio_id is empty or initial_balance is negative.
            InsufficientFundsError: If bank account creation fails (should not occur
                with proper initial_balance >= 0).
        
        Note:
            The portfolio account is created as 'portfolio_{portfolio_id}' in the bank
            system to ensure unique naming and easy identification.
        """
        # Validate portfolio ID
        if not portfolio_id or not portfolio_id.strip():
            raise ValueError("Portfolio ID cannot be empty or whitespace")
        
        # Validate initial balance
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")
        
        # Store references
        self.bank = bank
        self.portfolio_id = portfolio_id
        self.account_id = f"portfolio_{portfolio_id}"
        
        # Create and fund the portfolio account
        self.bank.create_account(self.account_id, initial_balance)
        
        # Initialize asset storage and mock prices
        self.assets: Dict[str, Dict] = {}
        self._mock_prices: Dict[str, decimal.Decimal] = {}
    
    def add_asset(self, asset_id: str, quantity: decimal.Decimal, price: decimal.Decimal) -> None:
        """
        Add an asset to the portfolio by purchasing it with cash.
        
        This method implements the core buy operation for portfolio management.
        It calculates the total cost, withdraws cash from the portfolio account,
        and records the asset purchase. For existing assets, it updates the
        weighted average cost basis.
        
        Cash Flow Mechanics:
        - Asset purchase requires cash outflow from portfolio account
        - Cost = quantity × price (validated against transaction limits)
        - Bank.withdraw() ensures atomic cash deduction
        - Cost basis tracking enables accurate P&L calculation
        
        Args:
            asset_id (str): Unique identifier for the asset. Must be non-empty.
            quantity (decimal.Decimal): Number of units to purchase. Must be positive.
            price (decimal.Decimal): Price per unit. Must be positive.
        
        Raises:
            ValueError: If asset_id is empty, quantity/price are non-positive,
                       or total cost exceeds maximum transaction limit.
            InsufficientFundsError: If portfolio account has insufficient cash
                                   for the purchase.
        
        Note:
            For existing assets, the cost basis is updated using weighted average:
            new_cost_basis = (old_quantity × old_cost_basis + new_quantity × price) / total_quantity
        """
        # Validate asset ID
        if not asset_id or not asset_id.strip():
            raise ValueError("Asset ID cannot be empty or whitespace")
        
        # Validate quantity and price
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        if price <= 0:
            raise ValueError("Price must be positive")
        
        # Calculate total cost
        cost = quantity * price
        
        # Validate cost against maximum transaction limit
        if cost > MAX_TRANSACTION_AMOUNT:
            raise ValueError(f"Transaction cost {cost} exceeds maximum limit of {MAX_TRANSACTION_AMOUNT}")
        
        # Withdraw cash from portfolio account (atomic operation)
        self.bank.withdraw(self.account_id, cost)
        
        # Update or create asset record
        if asset_id in self.assets:
            # Existing asset: update quantity and weighted average cost basis
            existing_asset = self.assets[asset_id]
            old_quantity = existing_asset['quantity']
            old_cost_basis = existing_asset['cost_basis']
            
            # Calculate new weighted average cost basis
            total_quantity = old_quantity + quantity
            new_cost_basis = (old_quantity * old_cost_basis + quantity * price) / total_quantity
            
            # Update asset record
            existing_asset['quantity'] = total_quantity
            existing_asset['cost_basis'] = new_cost_basis
            existing_asset['last_price'] = price
        else:
            # New asset: create record
            self.assets[asset_id] = {
                'quantity': quantity,
                'cost_basis': price,  # Initial cost basis is the purchase price
                'last_price': price
            }
        
        # Update mock price for market valuation
        self._mock_prices[asset_id] = price
    
    def remove_asset(self, asset_id: str, quantity: decimal.Decimal, price: decimal.Decimal) -> None:
        """
        Remove an asset from the portfolio by selling it for cash.
        
        This method implements the core sell operation for portfolio management.
        It calculates the sale proceeds, reduces the asset quantity, and deposits
        cash back to the portfolio account. If all quantity is sold, the asset
        is removed from the portfolio.
        
        Sale Proceeds Mechanics:
        - Asset sale generates cash inflow to portfolio account
        - Proceeds = quantity × price (validated against transaction limits)
        - Bank.deposit() ensures atomic cash addition
        - Realized P&L = (sale_price - cost_basis) × quantity_sold
        
        Args:
            asset_id (str): Unique identifier for the asset to sell.
            quantity (decimal.Decimal): Number of units to sell. Must be positive.
            price (decimal.Decimal): Price per unit. Must be positive.
        
        Raises:
            ValueError: If asset_id is empty, quantity/price are non-positive,
                       quantity exceeds current holdings, or proceeds exceed
                       maximum transaction limit.
        
        Note:
            When selling partial quantity, the cost basis of remaining holdings
            remains unchanged (FIFO accounting principle).
        """
        # Validate asset ID
        if not asset_id or not asset_id.strip():
            raise ValueError("Asset ID cannot be empty or whitespace")
        
        # Validate quantity and price
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        if price <= 0:
            raise ValueError("Price must be positive")
        
        # Check if asset exists
        if asset_id not in self.assets:
            raise ValueError(f"Asset '{asset_id}' not found in portfolio")
        
        # Check sufficient quantity
        current_quantity = self.assets[asset_id]['quantity']
        if quantity > current_quantity:
            raise ValueError(f"Insufficient quantity: requested {quantity}, available {current_quantity}")
        
        # Calculate sale proceeds
        proceeds = quantity * price
        
        # Validate proceeds against maximum transaction limit
        if proceeds > MAX_TRANSACTION_AMOUNT:
            raise ValueError(f"Sale proceeds {proceeds} exceed maximum limit of {MAX_TRANSACTION_AMOUNT}")
        
        # Deposit proceeds to portfolio account (atomic operation)
        self.bank.deposit(self.account_id, proceeds)
        
        # Update asset quantity
        new_quantity = current_quantity - quantity
        
        if new_quantity == 0:
            # Remove asset if all quantity is sold
            del self.assets[asset_id]
        else:
            # Update quantity and last price
            self.assets[asset_id]['quantity'] = new_quantity
            self.assets[asset_id]['last_price'] = price
        
        # Update mock price for market valuation
        self._mock_prices[asset_id] = price
    
    def update_prices(self, prices: Dict[str, decimal.Decimal]) -> None:
        """
        Update mock market prices for portfolio valuation.
        
        This method simulates receiving market data feeds and updates the
        mock price table used for mark-to-market valuation. All prices
        are validated to ensure they are positive.
        
        Market Data Simulation:
        - Simulates live market data feeds for realistic portfolio valuation
        - Enables mark-to-market accounting for accurate NAV calculation
        - Supports volatility tracking and risk assessment
        - Allows testing with various market scenarios
        
        Args:
            prices (Dict[str, decimal.Decimal]): Dictionary mapping asset IDs
                to their current market prices. All prices must be positive.
        
        Raises:
            ValueError: If any price in the dictionary is non-positive.
        """
        # Validate all prices are positive
        for asset_id, price in prices.items():
            if price <= 0:
                raise ValueError(f"Price for asset '{asset_id}' must be positive, got {price}")
        
        # Update mock prices
        self._mock_prices.update(prices)
    
    def get_portfolio_value(self) -> decimal.Decimal:
        """
        Calculate the total Net Asset Value (NAV) of the portfolio.
        
        The NAV represents the total value of the portfolio and is calculated
        as the sum of cash balance and the market value of all asset holdings.
        This uses mark-to-market accounting for accurate valuation.
        
        NAV Calculation Formula:
        NAV = Cash Balance + Sum(Quantity × Market Price) for all assets
        
        Mark-to-Market Valuation:
        - Uses current market prices from mock_prices for asset valuation
        - Provides real-time portfolio value for performance tracking
        - Enables accurate P&L calculation and risk assessment
        - Supports investor reporting and regulatory compliance
        
        Returns:
            decimal.Decimal: Total portfolio value (NAV).
        
        Note:
            If an asset is not in mock_prices, it uses the last_price
            from the asset record as a fallback.
        """
        # Get cash balance from bank account
        cash_balance = self.bank.get_balance(self.account_id)
        
        # Calculate market value of all assets
        total_asset_value = decimal.Decimal('0')
        
        for asset_id, asset_data in self.assets.items():
            quantity = asset_data['quantity']
            
            # Use current market price if available, otherwise use last known price
            current_price = self._mock_prices.get(asset_id, asset_data['last_price'])
            
            # Add to total asset value
            total_asset_value += quantity * current_price
        
        # Return total NAV
        return cash_balance + total_asset_value
    
    def get_asset_allocation(self) -> Dict[str, decimal.Decimal]:
        """
        Calculate the percentage allocation of each asset in the portfolio.
        
        This method returns the percentage of total portfolio value represented
        by each asset, which is essential for risk management and rebalancing
        decisions. The allocation is calculated using current market prices.
        
        Allocation Formula:
        Asset Allocation % = (Asset Market Value / Total Portfolio Value) × 100
        
        Risk Management Applications:
        - Position sizing and concentration risk assessment
        - Portfolio rebalancing and optimization
        - Regulatory compliance and reporting
        - Performance attribution analysis
        
        Returns:
            Dict[str, decimal.Decimal]: Dictionary mapping asset IDs to their
                percentage allocation of total portfolio value.
        
        Note:
            Returns empty dictionary if portfolio has no assets or zero value.
            Cash allocation is not included - only asset allocations are returned.
        """
        # Get total portfolio value
        total_value = self.get_portfolio_value()
        
        # Handle empty portfolio or zero value
        if total_value == 0:
            return {}
        
        # Calculate allocation for each asset
        allocations = {}
        
        for asset_id, asset_data in self.assets.items():
            quantity = asset_data['quantity']
            
            # Use current market price if available, otherwise use last known price
            current_price = self._mock_prices.get(asset_id, asset_data['last_price'])
            
            # Calculate asset market value
            asset_value = quantity * current_price
            
            # Calculate percentage allocation
            allocation_percentage = (asset_value / total_value) * decimal.Decimal('100')
            allocations[asset_id] = allocation_percentage
        
        return allocations
    
    def get_cash_balance(self) -> decimal.Decimal:
        """
        Get the current cash balance in the portfolio account.
        
        This helper method provides transparency into the portfolio's cash
        position, which is essential for liquidity management and cash
        flow planning.
        
        Returns:
            decimal.Decimal: Current cash balance in the portfolio account.
        """
        return self.bank.get_balance(self.account_id)
    
    @staticmethod
    def calculate_volatility(returns: List[decimal.Decimal]) -> decimal.Decimal:
        """
        Calculate the annualized volatility from a series of returns.
        
        This static utility method computes the annualized volatility using
        the standard deviation of returns multiplied by the square root of
        252 trading days. This is a standard approach in quantitative finance
        for risk assessment and portfolio optimization.
        
        Volatility Calculation:
        1. Calculate mean return from the returns series
        2. Compute variance: sum((return - mean)²) / (n-1)
        3. Calculate standard deviation: sqrt(variance)
        4. Annualize: std_dev × sqrt(252)
        
        Why 252 Trading Days:
        - Standard assumption in quantitative finance
        - Accounts for weekends and market holidays
        - Provides consistent annualized risk metrics
        - Enables comparison across different time periods
        
        Args:
            returns (List[decimal.Decimal]): List of daily returns (e.g., 0.01 for 1%).
                Must not be empty.
        
        Returns:
            decimal.Decimal: Annualized volatility as a decimal (e.g., 0.20 for 20%).
        
        Raises:
            ValueError: If returns list is empty.
        
        Note:
            This method is static to enable reuse across different portfolio
            instances and other modules in the hedge fund software suite.
        """
        # Validate returns list is not empty
        if not returns:
            raise ValueError("Returns list cannot be empty")
        
        # Calculate mean return
        mean_return = sum(returns) / decimal.Decimal(str(len(returns)))
        
        # Calculate variance
        variance = decimal.Decimal('0')
        for return_value in returns:
            deviation = return_value - mean_return
            variance += deviation * deviation
        
        # Use sample variance (n-1 denominator)
        variance = variance / decimal.Decimal(str(len(returns) - 1))
        
        # Calculate standard deviation
        std_dev = variance.sqrt()
        
        # Annualize using 252 trading days
        annualized_volatility = std_dev * decimal.Decimal(str(math.sqrt(252)))
        
        return annualized_volatility
    
    def get_asset_holdings(self) -> Dict[str, Dict]:
        """
        Get a copy of all asset holdings in the portfolio.
        
        This method returns a deep copy of the asset holdings for external
        analysis and reporting. The returned data includes quantity, cost basis,
        and last known price for each asset.
        
        Returns:
            Dict[str, Dict]: Copy of asset holdings with quantity, cost_basis,
                and last_price for each asset.
        """
        from copy import deepcopy
        return deepcopy(self.assets)
    
    def get_realized_pnl(self, asset_id: str, sale_price: decimal.Decimal, quantity: decimal.Decimal) -> decimal.Decimal:
        """
        Calculate realized P&L for a potential asset sale.
        
        This helper method calculates the realized profit or loss that would
        result from selling a specific quantity of an asset at a given price.
        This is useful for trade analysis and decision support.
        
        Realized P&L Formula:
        Realized P&L = (Sale Price - Cost Basis) × Quantity Sold
        
        Args:
            asset_id (str): Asset to calculate P&L for.
            sale_price (decimal.Decimal): Proposed sale price per unit.
            quantity (decimal.Decimal): Quantity to sell.
        
        Returns:
            decimal.Decimal: Realized P&L (positive for profit, negative for loss).
        
        Raises:
            ValueError: If asset is not in portfolio or quantity exceeds holdings.
        """
        if asset_id not in self.assets:
            raise ValueError(f"Asset '{asset_id}' not found in portfolio")
        
        if quantity > self.assets[asset_id]['quantity']:
            raise ValueError(f"Insufficient quantity: requested {quantity}, available {self.assets[asset_id]['quantity']}")
        
        cost_basis = self.assets[asset_id]['cost_basis']
        realized_pnl = (sale_price - cost_basis) * quantity
        
        return realized_pnl
