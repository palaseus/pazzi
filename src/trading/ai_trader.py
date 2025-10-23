"""
AI-Driven Trading Module

A sophisticated reinforcement learning system implementing tabular Q-learning
to optimize trading decisions for statistical arbitrage pairs. This module
replaces fixed z-score thresholds with a learned policy to increase trading
activity while maintaining risk management principles.

Key Features:
- Tabular Q-learning with discretized state space
- Epsilon-greedy exploration strategy with decay
- Risk-adjusted reward function (P&L - λ * VaR)
- Integration with all hedge fund modules
- Real-time state updates and action selection
- Comprehensive trading performance tracking

Q-Learning Algorithm:
Tabular Q-learning is a model-free reinforcement learning algorithm that learns
the optimal action-value function Q(s,a) through interaction with the environment.
The algorithm uses temporal difference learning to update Q-values based on
observed rewards and future state values.

State Space Design:
The state space is discretized to make the problem tractable for tabular methods:
- Spread z-score: 10 bins (-5 to 5+)
- Volatility: 5 bins (0-20%, 20-40%, 40-60%, 60-80%, 80%+)
- Portfolio value: 5 bins (quintiles of historical values)

Action Space:
- buy_asset1_sell_asset2: Long position in asset1, short in asset2
- sell_asset1_buy_asset2: Short position in asset1, long in asset2
- hold: No action, maintain current positions

Reward Function:
reward = P&L_change - λ * VaR
This balances profitability with risk, encouraging the agent to maximize returns
while penalizing high-risk trades through the VaR penalty term.

Integration Points:
- StatArbTrader: Pair data and trade execution
- RiskDashboard: VaR and volatility calculations
- PortfolioManager: P&L tracking and portfolio value
- PerformanceReport: Performance metrics
- PortfolioOptimizer: Trade sizing optimization
- Bank: Cash validation and atomic operations
"""

import decimal
import math
import random
from typing import Dict, List, Tuple, Any
from src.banking.core_bank import Bank, InsufficientFundsError
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport
from src.optimization.portfolio_optimizer import PortfolioOptimizer

# Set high precision for financial calculations
decimal.getcontext().prec = 28

# Q-Learning Parameters
DEFAULT_LEARNING_RATE = decimal.Decimal('0.01')
DEFAULT_GAMMA = decimal.Decimal('0.9')
INITIAL_EPSILON = decimal.Decimal('0.1')
FINAL_EPSILON = decimal.Decimal('0.01')
EPSILON_DECAY_ITERATIONS = 1000
RISK_PENALTY_LAMBDA = decimal.Decimal('0.5')

# State Discretization Bins
Z_SCORE_BINS = [decimal.Decimal(str(i)) for i in range(-5, 6)]  # -5, -4, ..., 4, 5+
VOLATILITY_BINS = [decimal.Decimal('0.2'), decimal.Decimal('0.4'), decimal.Decimal('0.6'), decimal.Decimal('0.8')]

# Action Space
ACTIONS = ['buy_asset1_sell_asset2', 'sell_asset1_buy_asset2', 'hold']


class AITrader:
    """
    AI-driven trading agent using tabular Q-learning for statistical arbitrage.
    
    This class implements a reinforcement learning agent that learns optimal
    trading policies through interaction with the market environment. The agent
    uses Q-learning to estimate the value of state-action pairs and selects
    actions using an epsilon-greedy strategy that balances exploration and
    exploitation.
    
    The agent integrates with all hedge fund modules to access market data,
    execute trades, calculate risk metrics, and track performance. It replaces
    traditional rule-based trading systems with a learned policy that can
    adapt to changing market conditions.
    
    Attributes:
        bank (Bank): Core banking system for cash management
        portfolio (PortfolioManager): Portfolio management system
        stat_arb (StatArbTrader): Statistical arbitrage trader
        risk_dashboard (RiskDashboard): Risk management dashboard
        performance_report (PerformanceReport): Performance reporting system
        optimizer (PortfolioOptimizer): Portfolio optimization system
        learning_rate (decimal.Decimal): Q-learning learning rate
        gamma (decimal.Decimal): Discount factor for future rewards
        q_table (Dict): Q-table storing state-action values
        epsilon (decimal.Decimal): Exploration rate for epsilon-greedy
        iteration_count (int): Number of iterations for epsilon decay
        _portfolio_value_history (List[decimal.Decimal]): Historical portfolio values
        _training_metrics (Dict): Training performance metrics
    """
    
    def __init__(self, bank: Bank, portfolio: PortfolioManager, stat_arb: StatArbTrader, 
                 risk_dashboard: RiskDashboard, performance_report: PerformanceReport, 
                 optimizer: PortfolioOptimizer, learning_rate: decimal.Decimal = DEFAULT_LEARNING_RATE, 
                 gamma: decimal.Decimal = DEFAULT_GAMMA):
        """
        Initialize the AI trading agent.
        
        Args:
            bank (Bank): Core banking system instance
            portfolio (PortfolioManager): Portfolio management system instance
            stat_arb (StatArbTrader): Statistical arbitrage trader instance
            risk_dashboard (RiskDashboard): Risk management dashboard instance
            performance_report (PerformanceReport): Performance reporting system instance
            optimizer (PortfolioOptimizer): Portfolio optimization system instance
            learning_rate (decimal.Decimal): Q-learning learning rate (0 < α ≤ 1)
            gamma (decimal.Decimal): Discount factor for future rewards (0 < γ ≤ 1)
        
        Raises:
            ValueError: If any parameter is None or learning_rate/gamma not in (0, 1]
        """
        # Validate inputs
        if bank is None or portfolio is None or stat_arb is None or risk_dashboard is None or performance_report is None or optimizer is None:
            raise ValueError("All module references must be non-None")
        
        if not (decimal.Decimal('0') < learning_rate <= decimal.Decimal('1')):
            raise ValueError(f"Learning rate must be in (0, 1], got {learning_rate}")
        
        if not (decimal.Decimal('0') < gamma <= decimal.Decimal('1')):
            raise ValueError(f"Gamma must be in (0, 1], got {gamma}")
        
        # Store module references
        self.bank = bank
        self.portfolio = portfolio
        self.stat_arb = stat_arb
        self.risk_dashboard = risk_dashboard
        self.performance_report = performance_report
        self.optimizer = optimizer
        
        # Q-learning parameters
        self.learning_rate = learning_rate
        self.gamma = gamma
        
        # Q-table: {state_tuple: {action: q_value}}
        self.q_table: Dict[Tuple, Dict[str, decimal.Decimal]] = {}
        
        # Exploration parameters
        self.epsilon = INITIAL_EPSILON
        self.iteration_count = 0
        
        # Historical data for state discretization
        self._portfolio_value_history: List[decimal.Decimal] = []
        
        # Training metrics
        self._training_metrics = {
            'total_rewards': [],
            'episode_rewards': [],
            'q_table_updates': 0,
            'exploration_rate': []
        }
    
    def update_state(self, prices: Dict[str, decimal.Decimal]) -> Dict[Tuple[str, str], Dict[str, int]]:
        """
        Update market state and compute discretized state representation.
        
        This method updates the statistical arbitrage trader with new prices,
        computes the current market state for each trading pair, and discretizes
        continuous state variables into bins for tabular Q-learning.
        
        The state representation includes:
        - Spread z-score: Measures deviation from historical mean spread
        - Volatility: Current market volatility from risk dashboard
        - Portfolio value: Current portfolio value discretized into quintiles
        
        Args:
            prices (Dict[str, decimal.Decimal]): Current market prices for all assets
        
        Returns:
            Dict[Tuple[str, str], Dict[str, int]]: Discretized state for each pair
                Format: {pair: {'z_score_bin': int, 'volatility_bin': int, 'portfolio_value_bin': int}}
        
        Raises:
            ValueError: If prices dict is empty or contains invalid values
        """
        if not prices:
            raise ValueError("Prices dictionary cannot be empty")
        
        # Update statistical arbitrage trader with new prices
        self.stat_arb.update_prices(prices)
        
        # Get current portfolio value and update history
        current_portfolio_value = self.portfolio.get_portfolio_value()
        self._portfolio_value_history.append(current_portfolio_value)
        
        # Keep only last 252 values (1 year of trading days)
        if len(self._portfolio_value_history) > 252:
            self._portfolio_value_history = self._portfolio_value_history[-252:]
        
        # Get risk metrics for volatility
        risk_metrics = self.risk_dashboard.get_portfolio_risk_metrics()
        current_volatility = risk_metrics.get('Volatility', decimal.Decimal('0'))
        
        # Compute discretized state for each pair
        discretized_states = {}
        
        for pair in self.stat_arb.pairs:
            asset1, asset2 = pair
            
            # Compute spread z-score
            z_score_bin = self._compute_z_score_bin(pair)
            
            # Discretize volatility
            volatility_bin = self._discretize_value(current_volatility, VOLATILITY_BINS)
            
            # Discretize portfolio value
            portfolio_value_bin = self._discretize_portfolio_value(current_portfolio_value)
            
            discretized_states[pair] = {
                'z_score_bin': z_score_bin,
                'volatility_bin': volatility_bin,
                'portfolio_value_bin': portfolio_value_bin
            }
        
        return discretized_states
    
    def select_action(self, state: Dict[Tuple[str, str], Dict[str, int]]) -> Dict[Tuple[str, str], str]:
        """
        Select actions for each trading pair using epsilon-greedy strategy.
        
        This method implements the epsilon-greedy action selection strategy,
        which balances exploration (random actions) with exploitation (best
        known actions). The exploration rate (epsilon) decays over time to
        gradually shift from exploration to exploitation as the agent learns.
        
        Epsilon-greedy strategy:
        - With probability ε: select random action (exploration)
        - With probability (1-ε): select action with highest Q-value (exploitation)
        
        Args:
            state (Dict[Tuple[str, str], Dict[str, int]]): Current discretized state
        
        Returns:
            Dict[Tuple[str, str], str]: Selected action for each pair
        """
        actions = {}
        
        for pair, pair_state in state.items():
            state_tuple = (
                pair_state['z_score_bin'],
                pair_state['volatility_bin'],
                pair_state['portfolio_value_bin']
            )
            
            # Epsilon-greedy action selection
            if random.random() < float(self.epsilon):
                # Exploration: random action
                action = random.choice(ACTIONS)
            else:
                # Exploitation: best known action
                action = self._get_best_action(state_tuple)
            
            actions[pair] = action
        
        # Update epsilon decay
        self._update_epsilon()
        
        return actions
    
    def execute_trades(self, actions: Dict[Tuple[str, str], str], trade_size: decimal.Decimal) -> decimal.Decimal:
        """
        Execute trades based on selected actions and track P&L change.
        
        This method executes the selected actions through the statistical
        arbitrage trader, using the portfolio optimizer to determine optimal
        trade sizes. It tracks the P&L change from the trades for reward
        calculation in the Q-learning update.
        
        Args:
            actions (Dict[Tuple[str, str], str]): Actions to execute for each pair
            trade_size (decimal.Decimal): Base trade size for optimization
        
        Returns:
            decimal.Decimal: P&L change from executed trades
        
        Raises:
            ValueError: If trade_size is not positive
        """
        if trade_size <= decimal.Decimal('0'):
            raise ValueError("Trade size must be positive")
        
        # Get initial portfolio value
        initial_portfolio_value = self.portfolio.get_portfolio_value()
        
        # Try to get optimized trade sizes from portfolio optimizer
        try:
            optimized_sizes = self.optimizer.optimize_trading_signals(self.stat_arb.pairs)
        except Exception:
            # Fallback to base trade size if optimization fails
            optimized_sizes = {pair: trade_size for pair in self.stat_arb.pairs}
        
        # Execute trades for each pair
        successful_trades = 0
        for pair, action in actions.items():
            if action != 'hold':
                # Use optimized trade size or fallback to base size
                pair_trade_size = optimized_sizes.get(pair, trade_size)
                
                # Execute RL action through statistical arbitrage trader
                success = self.stat_arb.execute_rl_action(pair, action, pair_trade_size)
                if success:
                    successful_trades += 1
        
        # Calculate P&L change
        final_portfolio_value = self.portfolio.get_portfolio_value()
        pnl_change = final_portfolio_value - initial_portfolio_value
        
        return pnl_change
    
    def update_q_table(self, state: Dict[Tuple[str, str], Dict[str, int]], 
                      actions: Dict[Tuple[str, str], str], 
                      reward: decimal.Decimal, 
                      next_state: Dict[Tuple[str, str], Dict[str, int]]) -> None:
        """
        Update Q-table using temporal difference learning.
        
        This method implements the core Q-learning update rule:
        Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]
        
        Where:
        - α (alpha) is the learning rate
        - γ (gamma) is the discount factor
        - r is the immediate reward
        - s' is the next state
        - max_a' Q(s',a') is the maximum Q-value for the next state
        
        Args:
            state (Dict[Tuple[str, str], Dict[str, int]]): Current state
            actions (Dict[Tuple[str, str], str]): Actions taken
            reward (decimal.Decimal): Immediate reward received
            next_state (Dict[Tuple[str, str], Dict[str, int]]): Next state
        """
        for pair in self.stat_arb.pairs:
            if pair in state and pair in actions and pair in next_state:
                # Convert state to tuple for Q-table lookup
                current_state_tuple = (
                    state[pair]['z_score_bin'],
                    state[pair]['volatility_bin'],
                    state[pair]['portfolio_value_bin']
                )
                
                next_state_tuple = (
                    next_state[pair]['z_score_bin'],
                    next_state[pair]['volatility_bin'],
                    next_state[pair]['portfolio_value_bin']
                )
                
                action = actions[pair]
                
                # Get current Q-value
                current_q = self._get_q_value(current_state_tuple, action)
                
                # Get maximum Q-value for next state
                max_next_q = self._get_max_q_value(next_state_tuple)
                
                # Q-learning update rule
                new_q = current_q + self.learning_rate * (reward + self.gamma * max_next_q - current_q)
                
                # Update Q-table
                self._set_q_value(current_state_tuple, action, new_q)
                
                # Track training metrics
                self._training_metrics['q_table_updates'] += 1
    
    def _calculate_reward(self, pnl_change: decimal.Decimal) -> decimal.Decimal:
        """
        Calculate risk-adjusted reward for Q-learning.
        
        The reward function balances profitability with risk:
        reward = P&L_change - λ * VaR
        
        This encourages the agent to maximize returns while penalizing
        high-risk trades through the VaR penalty term.
        
        Args:
            pnl_change (decimal.Decimal): P&L change from trades
        
        Returns:
            decimal.Decimal: Risk-adjusted reward
        """
        # Get VaR from risk dashboard
        var = self.risk_dashboard.calculate_var()
        
        # Calculate risk-adjusted reward
        reward = pnl_change - RISK_PENALTY_LAMBDA * var
        
        return reward
    
    def _compute_z_score_bin(self, pair: Tuple[str, str]) -> int:
        """
        Compute discretized z-score bin for a trading pair.
        
        This method calculates the z-score of the current spread relative to
        historical spreads and discretizes it into bins for the Q-table.
        
        Args:
            pair (Tuple[str, str]): Trading pair
        
        Returns:
            int: Z-score bin index (0-9)
        """
        asset1, asset2 = pair
        
        # Get price histories
        prices1 = self.stat_arb.get_price_history(asset1)
        prices2 = self.stat_arb.get_price_history(asset2)
        
        if len(prices1) < 2 or len(prices2) < 2:
            return 5  # Default to middle bin if insufficient data
        
        # Calculate current spread
        current_spread = prices1[-1] - prices2[-1]
        
        # Calculate historical spreads
        min_length = min(len(prices1), len(prices2))
        spreads = [prices1[i] - prices2[i] for i in range(min_length)]
        
        if len(spreads) < 2:
            return 5  # Default to middle bin
        
        # Calculate mean and standard deviation
        mean_spread = sum(spreads) / decimal.Decimal(str(len(spreads)))
        variance = sum([(s - mean_spread) ** 2 for s in spreads]) / decimal.Decimal(str(len(spreads) - 1))
        std_spread = variance.sqrt() if variance > decimal.Decimal('0') else decimal.Decimal('0.001')
        
        # Calculate z-score
        z_score = (current_spread - mean_spread) / std_spread
        
        # Discretize z-score
        return self._discretize_value(z_score, Z_SCORE_BINS)
    
    def _discretize_value(self, value: decimal.Decimal, bins: List[decimal.Decimal]) -> int:
        """
        Discretize a continuous value into bins.
        
        Args:
            value (decimal.Decimal): Value to discretize
            bins (List[decimal.Decimal]): Bin boundaries
        
        Returns:
            int: Bin index
        """
        for i, bin_boundary in enumerate(bins):
            if value <= bin_boundary:
                return i
        
        return len(bins)  # Value exceeds all bins
    
    def _discretize_portfolio_value(self, value: decimal.Decimal) -> int:
        """
        Discretize portfolio value into quintiles.
        
        Args:
            value (decimal.Decimal): Current portfolio value
        
        Returns:
            int: Quintile index (0-4)
        """
        if len(self._portfolio_value_history) < 5:
            return 2  # Default to middle quintile
        
        # Calculate quintiles from historical data
        sorted_values = sorted(self._portfolio_value_history)
        quintile_size = len(sorted_values) // 5
        
        quintiles = []
        for i in range(5):
            start_idx = i * quintile_size
            end_idx = (i + 1) * quintile_size if i < 4 else len(sorted_values)
            quintiles.append(sorted_values[end_idx - 1])
        
        # Find which quintile the current value belongs to
        for i, quintile_boundary in enumerate(quintiles):
            if value <= quintile_boundary:
                return i
        
        return 4  # Highest quintile
    
    def _get_q_value(self, state: Tuple, action: str) -> decimal.Decimal:
        """
        Get Q-value for a state-action pair.
        
        Args:
            state (Tuple): State tuple
            action (str): Action
        
        Returns:
            decimal.Decimal: Q-value (0 if not found)
        """
        if state not in self.q_table:
            return decimal.Decimal('0')
        
        return self.q_table[state].get(action, decimal.Decimal('0'))
    
    def _set_q_value(self, state: Tuple, action: str, value: decimal.Decimal) -> None:
        """
        Set Q-value for a state-action pair.
        
        Args:
            state (Tuple): State tuple
            action (str): Action
            value (decimal.Decimal): Q-value to set
        """
        if state not in self.q_table:
            self.q_table[state] = {}
        
        self.q_table[state][action] = value
    
    def _get_best_action(self, state: Tuple) -> str:
        """
        Get the best action for a state based on Q-values.
        
        Args:
            state (Tuple): State tuple
        
        Returns:
            str: Best action (random if no Q-values)
        """
        if state not in self.q_table or not self.q_table[state]:
            return random.choice(ACTIONS)
        
        # Find action with maximum Q-value
        best_action = max(self.q_table[state].items(), key=lambda x: x[1])[0]
        return best_action
    
    def _get_max_q_value(self, state: Tuple) -> decimal.Decimal:
        """
        Get maximum Q-value for a state.
        
        Args:
            state (Tuple): State tuple
        
        Returns:
            decimal.Decimal: Maximum Q-value (0 if no Q-values)
        """
        if state not in self.q_table or not self.q_table[state]:
            return decimal.Decimal('0')
        
        return max(self.q_table[state].values())
    
    def _update_epsilon(self) -> None:
        """
        Update epsilon for epsilon-greedy exploration decay.
        """
        self.iteration_count += 1
        
        # Linear decay from INITIAL_EPSILON to FINAL_EPSILON
        decay_rate = (INITIAL_EPSILON - FINAL_EPSILON) / decimal.Decimal(str(EPSILON_DECAY_ITERATIONS))
        self.epsilon = max(FINAL_EPSILON, INITIAL_EPSILON - decay_rate * decimal.Decimal(str(self.iteration_count)))
    
    def get_trading_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive trading performance summary.
        
        Returns:
            Dict[str, Any]: Trading summary including metrics and Q-table statistics
        """
        # Get trade history from statistical arbitrage trader
        trade_history = self.stat_arb.get_trade_history()
        
        # Calculate metrics
        total_trades = len(trade_history)
        total_pnl = sum([trade['pnl'] for trade in trade_history])
        
        # Calculate average reward
        avg_reward = decimal.Decimal('0')
        if self._training_metrics['total_rewards']:
            avg_reward = sum(self._training_metrics['total_rewards']) / decimal.Decimal(str(len(self._training_metrics['total_rewards'])))
        
        # Q-table statistics
        q_table_size = len(self.q_table)
        total_q_values = sum([len(actions) for actions in self.q_table.values()])
        
        return {
            'total_trades': total_trades,
            'total_pnl': total_pnl,
            'avg_reward': avg_reward,
            'q_table_size': q_table_size,
            'total_q_values': total_q_values,
            'current_epsilon': self.epsilon,
            'iteration_count': self.iteration_count,
            'learning_rate': self.learning_rate,
            'gamma': self.gamma,
            'training_metrics': self._training_metrics.copy()
        }
    
    def set_reward_weights(self, weights: Dict[str, decimal.Decimal]) -> None:
        """
        Set reward function weights for optimization.
        
        Args:
            weights: Dictionary with 'pnl', 'var', 'costs' weights
        """
        if not isinstance(weights, dict):
            raise ValueError("Weights must be a dictionary")
        
        required_keys = ['pnl', 'var', 'costs']
        if not all(key in weights for key in required_keys):
            raise ValueError(f"Weights must contain keys: {required_keys}")
        
        # Validate weights are positive and sum to 1
        total_weight = sum(weights.values())
        if abs(total_weight - decimal.Decimal('1')) > decimal.Decimal('0.01'):
            raise ValueError("Weights must sum to 1.0")
        
        if any(w < 0 for w in weights.values()):
            raise ValueError("All weights must be positive")
        
        self._reward_weights = weights.copy()
    
    def set_epsilon_params(self, start: decimal.Decimal, end: decimal.Decimal) -> None:
        """
        Set epsilon decay parameters for optimization.
        
        Args:
            start: Starting epsilon value
            end: Ending epsilon value
        """
        if not (decimal.Decimal('0') <= start <= decimal.Decimal('1')):
            raise ValueError("Start epsilon must be between 0 and 1")
        
        if not (decimal.Decimal('0') <= end <= decimal.Decimal('1')):
            raise ValueError("End epsilon must be between 0 and 1")
        
        if start < end:
            raise ValueError("Start epsilon must be >= end epsilon")
        
        self.epsilon_start = start
        self.epsilon_end = end
        self.epsilon = start  # Reset current epsilon
    
    def expand_state_space(self) -> None:
        """
        Expand state space for optimization (placeholder implementation).
        
        This method would expand the state discretization to include additional
        dimensions like volatility bins and position size bins. For now, it's
        a placeholder that could be implemented in future versions.
        """
        # Placeholder implementation - would require significant refactoring
        # to expand from (10, 5, 5) to (10, 5, 5, 5, 3) dimensions
        pass
    
    def train(self, num_episodes: int, prices_sequence: List[Dict[str, decimal.Decimal]]) -> None:
        """
        Train the AI trading agent using Q-learning.
        
        This method implements the main training loop for the reinforcement
        learning agent. It runs multiple episodes of interaction with the
        market environment, updating the Q-table based on observed rewards
        and state transitions.
        
        Args:
            num_episodes (int): Number of training episodes
            prices_sequence (List[Dict[str, decimal.Decimal]]): Sequence of price updates
        """
        if num_episodes <= 0:
            raise ValueError("Number of episodes must be positive")
        
        if not prices_sequence:
            raise ValueError("Prices sequence cannot be empty")
        
        # Reset training metrics
        self._training_metrics['episode_rewards'] = []
        
        for episode in range(num_episodes):
            episode_reward = decimal.Decimal('0')
            
            # Reset environment state
            current_state = None
            
            for i, prices in enumerate(prices_sequence):
                # Update state
                next_state = self.update_state(prices)
                
                if current_state is not None:
                    # Select action based on current state
                    actions = self.select_action(current_state)
                    
                    # Execute trades
                    trade_size = decimal.Decimal('100000')  # Base trade size
                    pnl_change = self.execute_trades(actions, trade_size)
                    
                    # Calculate reward
                    reward = self._calculate_reward(pnl_change)
                    episode_reward += reward
                    
                    # Update Q-table
                    self.update_q_table(current_state, actions, reward, next_state)
                    
                    # Track training metrics
                    self._training_metrics['total_rewards'].append(reward)
                
                # Move to next state
                current_state = next_state
            
            # Track episode metrics
            self._training_metrics['episode_rewards'].append(episode_reward)
            
            # Update exploration rate tracking
            self._training_metrics['exploration_rate'].append(self.epsilon)
    
    def clear_cache(self) -> None:
        """
        Clear all caches and reset training state.
        
        This method clears the Q-table, resets training metrics, and
        reinitializes the exploration parameters. Useful for testing
        or when starting fresh training sessions.
        """
        self.q_table.clear()
        self.epsilon = INITIAL_EPSILON
        self.iteration_count = 0
        self._portfolio_value_history.clear()
        self._training_metrics = {
            'total_rewards': [],
            'episode_rewards': [],
            'q_table_updates': 0,
            'exploration_rate': []
        }
