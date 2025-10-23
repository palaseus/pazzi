"""
Live Trading Execution and Feedback Loop Module

This module provides live trading execution with adaptive parameter tuning,
realistic market simulation using Ornstein-Uhlenbeck process, comprehensive
post-trade reporting, and production deployment checklist.

Key Features:
- Feedback loop with weighted averaging (70% real-time, 30% historical)
- Ornstein-Uhlenbeck process for realistic pairs trading simulation
- Post-trade analysis with 5 Chart.js visualizations
- Comprehensive deployment checklist (technical + operational)
- Integration with all 12 hedge fund modules

Feedback Loop Algorithm:
The feedback loop uses weighted averaging to balance real-time performance
metrics with historical data. Real-time metrics (trade success rate, volatility,
P&L) are weighted at 70%, while historical performance from the last 100 cycles
is weighted at 30%. This approach ensures responsiveness to current conditions
while maintaining stability based on past performance.

Ornstein-Uhlenbeck Process:
The Ornstein-Uhlenbeck process simulates mean-reverting price dynamics:
dX = theta * (mean - X) * dt + sigma * sqrt(dt) * N(0,1)
This is ideal for pairs trading as it captures the mean-reverting behavior
that statistical arbitrage strategies exploit.

Integration Points:
- OptimizationDashboard: Parameter tuning and anomaly prediction
- TradeOptimizer: Stress testing and validation
- EnhancedDemo: Historical data and readiness checks
- RepairEngine: Anomaly analysis and repair execution
- AITrader: State updates, action selection, and trade execution
- Monitor: System metrics and anomaly detection

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import decimal
import time
import random
import math
import json
from typing import Dict, List, Any, Optional
from collections import deque
from datetime import datetime

from src.banking.core_bank import Bank
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.trading.ai_trader import AITrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport
from src.optimization.portfolio_optimizer import PortfolioOptimizer
from src.diagnostics.monitor import Monitor
from src.repairs.repair_engine import RepairEngine
from src.validation.enhanced_demo import EnhancedDemo
from src.optimization.trade_optimizer import TradeOptimizer
from src.monitoring.optimization_dashboard import OptimizationDashboard

# Set precision for financial calculations
decimal.getcontext().prec = 28

class LiveTradingExecutor:
    """
    Live trading execution system with feedback loop optimization.
    
    This class provides comprehensive live trading capabilities including
    adaptive parameter tuning, realistic market simulation, post-trade analysis,
    and production deployment checklist generation.
    """
    
    def __init__(self, bank: Bank, portfolio: PortfolioManager, stat_arb: StatArbTrader,
                 ai_trader: AITrader, risk_dashboard: RiskDashboard, 
                 performance_report: PerformanceReport, optimizer: PortfolioOptimizer,
                 monitor: Monitor, repair_engine: RepairEngine, enhanced_demo: EnhancedDemo,
                 trade_optimizer: TradeOptimizer, optimization_dashboard: OptimizationDashboard):
        """
        Initialize LiveTradingExecutor with all system modules.
        
        Args:
            bank: Core banking system
            portfolio: Portfolio management system
            stat_arb: Statistical arbitrage trader
            ai_trader: AI-driven trading system
            risk_dashboard: Risk management dashboard
            performance_report: Performance reporting system
            optimizer: Portfolio optimization system
            monitor: Diagnostics and monitoring system
            repair_engine: System repair and enhancement engine
            enhanced_demo: Enhanced validation demo system
            trade_optimizer: Trade optimization system
            optimization_dashboard: Production monitoring and optimization dashboard
            
        Raises:
            ValueError: If any module is None or invalid type
        """
        # Validate module types
        required_modules = [
            (bank, Bank), (portfolio, PortfolioManager), (stat_arb, StatArbTrader),
            (ai_trader, AITrader), (risk_dashboard, RiskDashboard), 
            (performance_report, PerformanceReport), (optimizer, PortfolioOptimizer),
            (monitor, Monitor), (repair_engine, RepairEngine), 
            (enhanced_demo, EnhancedDemo), (trade_optimizer, TradeOptimizer),
            (optimization_dashboard, OptimizationDashboard)
        ]
        
        for module, expected_type in required_modules:
            if module is None:
                raise ValueError(f"All module references must be non-None")
            if not isinstance(module, expected_type):
                raise TypeError(f"Expected {expected_type.__name__}, got {type(module).__name__}")
        
        # Store module references
        self.bank = bank
        self.portfolio = portfolio
        self.stat_arb = stat_arb
        self.ai_trader = ai_trader
        self.risk_dashboard = risk_dashboard
        self.performance_report = performance_report
        self.optimizer = optimizer
        self.monitor = monitor
        self.repair_engine = repair_engine
        self.enhanced_demo = enhanced_demo
        self.trade_optimizer = trade_optimizer
        self.optimization_dashboard = optimization_dashboard
        
        # State tracking
        self._historical_data: deque = deque(maxlen=1000)  # NAV, P&L, trades
        self._simulation_results: Optional[Dict[str, Any]] = None
        self._parameter_history: List[Dict[str, Any]] = []
        self._adjustment_cache: Dict[str, decimal.Decimal] = {}
        
        # Performance tracking
        self._total_trades: int = 0
        self._total_anomalies: int = 0
        self._total_repairs: int = 0
        self._execution_start_time: Optional[float] = None
    
    def adjust_trading_parameters(self, performance_metrics: Dict[str, Any], 
                                historical_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Adjust AITrader parameters using weighted averaging of real-time and historical data.
        
        Args:
            performance_metrics: Real-time metrics {'volatility': Decimal, 'trade_success_rate': Decimal, 'pnl': Decimal}
            historical_data: Historical data {'nav': List[Decimal], 'pnl': List[Decimal], 'trades': List[int]}
            
        Returns:
            Dict containing adjusted parameters and reason for adjustment
            
        Raises:
            ValueError: If inputs are invalid
            RuntimeError: If parameter adjustment fails
        """
        # Validate inputs
        if not isinstance(performance_metrics, dict) or not isinstance(historical_data, dict):
            raise ValueError("Performance metrics and historical data must be dictionaries")
        
        required_metrics = ['volatility', 'trade_success_rate', 'pnl']
        for metric in required_metrics:
            if metric not in performance_metrics:
                raise ValueError(f"Missing required metric: {metric}")
        
        volatility = performance_metrics['volatility']
        trade_success_rate = performance_metrics['trade_success_rate']
        pnl = performance_metrics['pnl']
        
        # Validate metric ranges
        if not (decimal.Decimal('0') <= volatility <= decimal.Decimal('1')):
            raise ValueError("Volatility must be between 0 and 1")
        if not (decimal.Decimal('0') <= trade_success_rate <= decimal.Decimal('1')):
            raise ValueError("Trade success rate must be between 0 and 1")
        if not isinstance(pnl, decimal.Decimal):
            raise ValueError("P&L must be a Decimal")
        
        try:
            # Calculate real-time score
            pnl_normalized = min(max(pnl / decimal.Decimal('10000'), decimal.Decimal('-1')), decimal.Decimal('1'))
            real_time_score = (trade_success_rate + pnl_normalized - volatility) / decimal.Decimal('3')
            
            # Calculate historical score from last 100 cycles
            historical_score = self._calculate_weighted_score(performance_metrics, historical_data)
            
            # Weighted average: 70% real-time, 30% historical
            weighted_score = decimal.Decimal('0.7') * real_time_score + decimal.Decimal('0.3') * historical_score
            
            # Determine parameter adjustments
            adjustments = {}
            adjustment_reasons = []
            
            # Epsilon adjustments based on trade success rate
            if trade_success_rate < decimal.Decimal('0.5'):
                adjustments['epsilon'] = decimal.Decimal('0.4')
                adjustment_reasons.append("Low success rate: increasing epsilon for more exploration")
            elif trade_success_rate < decimal.Decimal('0.3'):
                adjustments['epsilon'] = decimal.Decimal('0.5')
                adjustment_reasons.append("Very low success rate: increasing epsilon significantly")
            
            # Z-threshold adjustments based on volatility
            if volatility > decimal.Decimal('0.2'):
                adjustments['z_threshold'] = decimal.Decimal('0.8')
                adjustment_reasons.append("High volatility: lowering z-threshold for more trades")
            elif volatility > decimal.Decimal('0.3'):
                adjustments['z_threshold'] = decimal.Decimal('0.7')
                adjustment_reasons.append("Very high volatility: lowering z-threshold significantly")
            
            # Additional adjustments for negative P&L
            if pnl < decimal.Decimal('0'):
                adjustments['epsilon'] = decimal.Decimal('0.5')
                adjustments['z_threshold'] = decimal.Decimal('0.7')
                adjustment_reasons.append("Negative P&L: increasing exploration and lowering thresholds")
            
            # Apply adjustments via optimization dashboard
            if adjustments:
                market_conditions = {
                    'volatility': float(volatility),
                    'trade_success_rate': float(trade_success_rate)
                }
                self.optimization_dashboard.tune_ai_trader(market_conditions)
            
            # Store adjustment history
            adjustment_record = {
                'timestamp': datetime.now().isoformat(),
                'adjustments': adjustments,
                'weighted_score': float(weighted_score),
                'real_time_score': float(real_time_score),
                'historical_score': float(historical_score)
            }
            self._parameter_history.append(adjustment_record)
            
            # Cache the weighted score
            cache_key = f"{volatility}_{trade_success_rate}_{pnl}"
            self._adjustment_cache[cache_key] = weighted_score
            
            return {
                'parameters': adjustments,
                'adjustment_reason': '; '.join(adjustment_reasons) if adjustment_reasons else 'No adjustments needed',
                'weighted_score': weighted_score,
                'real_time_score': real_time_score,
                'historical_score': historical_score
            }
            
        except Exception as e:
            raise RuntimeError(f"Parameter adjustment failed: {str(e)}")
    
    def simulate_live_trading(self, cycles: int = 100, 
                            volatility: decimal.Decimal = decimal.Decimal('0.2'),
                            mean: decimal.Decimal = decimal.Decimal('150.00'),
                            theta: decimal.Decimal = decimal.Decimal('0.1'),
                            sigma: decimal.Decimal = decimal.Decimal('0.2')) -> Dict[str, Any]:
        """
        Simulate live trading using Ornstein-Uhlenbeck process for realistic market conditions.
        
        Args:
            cycles: Number of trading cycles to simulate
            volatility: Market volatility parameter
            mean: Mean price for Ornstein-Uhlenbeck process
            theta: Speed of mean reversion
            sigma: Volatility parameter for OU process
            
        Returns:
            Dict containing simulation results: nav, pnl, trades, anomalies, repairs, execution_time
            
        Raises:
            ValueError: If parameters are invalid
            RuntimeError: If simulation fails
        """
        # Validate parameters
        if cycles <= 0:
            raise ValueError("Cycles must be positive")
        if volatility < decimal.Decimal('0'):
            raise ValueError("Volatility must be non-negative")
        if mean <= decimal.Decimal('0'):
            raise ValueError("Mean must be positive")
        if theta <= decimal.Decimal('0'):
            raise ValueError("Theta must be positive")
        if sigma <= decimal.Decimal('0'):
            raise ValueError("Sigma must be positive")
        
        try:
            self._execution_start_time = time.time()
            
            # Initialize simulation data
            nav_history = []
            pnl_history = []
            anomaly_history = []
            repair_history = []
            total_trades = 0
            total_anomalies = 0
            total_repairs = 0
            
            # Initialize asset prices using Ornstein-Uhlenbeck process
            asset_prices = {
                'AAPL': mean,
                'MSFT': mean * decimal.Decimal('2.0'),  # Different base prices
                'GOOG': mean * decimal.Decimal('18.67'),
                'TSLA': mean * decimal.Decimal('1.67')
            }
            
            dt = decimal.Decimal('0.01')  # Time step
            
            for cycle in range(cycles):
                # Update prices using Ornstein-Uhlenbeck process
                new_prices = {}
                for asset, current_price in asset_prices.items():
                    new_price = self._ornstein_uhlenbeck_step(current_price, mean, theta, sigma, dt)
                    new_prices[asset] = new_price
                    asset_prices[asset] = new_price
                
                # Update StatArbTrader with new prices
                self.stat_arb.update_prices(new_prices)
                
                # Update AITrader state
                state = self.ai_trader.update_state(new_prices)
                
                # Select actions
                actions = self.ai_trader.select_action(state)
                
                # Execute trades
                trade_size = decimal.Decimal('100000')  # Fixed trade size for simulation
                self.ai_trader.execute_trades(actions, trade_size)
                
                # Collect system metrics
                metrics = self.monitor.log_system_metrics()
                
                # Detect anomalies
                anomalies = self.optimization_dashboard.predict_anomalies(1)
                if anomalies:
                    total_anomalies += len(anomalies)
                    anomaly_history.extend(anomalies)
                    
                    # Apply repairs
                    repair_plan = self.repair_engine.analyze_anomalies(anomalies)
                    if repair_plan:
                        repairs_applied = self.repair_engine.confirm_repairs(repair_plan)
                        total_repairs += repairs_applied
                        repair_history.append(repairs_applied)
                
                # Track performance
                current_nav = self.portfolio.get_portfolio_value()
                current_pnl = self.ai_trader.get_trading_summary()['total_pnl']
                
                nav_history.append(current_nav)
                pnl_history.append(current_pnl)
                
                # Count trades from AI trader summary
                trader_summary = self.ai_trader.get_trading_summary()
                total_trades = trader_summary['total_trades']
                
                # Progress tracking for long simulations
                if cycles > 50 and (cycle + 1) % 10 == 0:
                    print(f"   Completed {cycle + 1}/{cycles} cycles (NAV: {current_nav:,.2f}, Trades: {total_trades})")
            
            execution_time = time.time() - self._execution_start_time
            
            # Store results
            simulation_results = {
                'nav': nav_history,
                'pnl': pnl_history,
                'trades': total_trades,
                'anomalies': anomaly_history,
                'repairs': total_repairs,
                'execution_time': execution_time,
                'cycles': cycles,
                'parameters': {
                    'volatility': volatility,
                    'mean': mean,
                    'theta': theta,
                    'sigma': sigma
                }
            }
            
            self._simulation_results = simulation_results
            
            # Update historical data
            historical_entry = {
                'timestamp': datetime.now().isoformat(),
                'nav': nav_history,
                'pnl': pnl_history,
                'trades': total_trades,
                'anomalies': total_anomalies,
                'repairs': total_repairs,
                'execution_time': execution_time
            }
            self._historical_data.append(historical_entry)
            
            # Update totals (accumulate across simulations)
            self._total_trades += total_trades
            self._total_anomalies += total_anomalies
            self._total_repairs += total_repairs
            
            return simulation_results
            
        except Exception as e:
            raise RuntimeError(f"Live trading simulation failed: {str(e)}")
    
    def generate_post_trade_report(self, simulation_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive post-trade analysis report with Chart.js visualizations.
        
        Args:
            simulation_results: Results from simulate_live_trading
            
        Returns:
            Dict containing success rate, P&L summary, anomaly impact, and 5 charts
            
        Raises:
            ValueError: If simulation results are invalid
            RuntimeError: If report generation fails
        """
        if not isinstance(simulation_results, dict):
            raise ValueError("Simulation results must be a dictionary")
        
        required_keys = ['nav', 'pnl', 'trades', 'anomalies', 'repairs', 'cycles']
        for key in required_keys:
            if key not in simulation_results:
                raise ValueError(f"Missing required key in simulation results: {key}")
        
        try:
            nav_history = simulation_results['nav']
            pnl_history = simulation_results['pnl']
            total_trades = simulation_results['trades']
            anomalies = simulation_results['anomalies']
            repairs = simulation_results['repairs']
            cycles = simulation_results['cycles']
            
            # Calculate metrics
            success_rate = decimal.Decimal(str(total_trades)) / decimal.Decimal(str(cycles)) if cycles > 0 else decimal.Decimal('0')
            pnl_summary = pnl_history[-1] - pnl_history[0] if len(pnl_history) > 1 else decimal.Decimal('0')
            anomaly_impact = decimal.Decimal(str(len(anomalies))) / decimal.Decimal(str(cycles)) * decimal.Decimal('100') if cycles > 0 else decimal.Decimal('0')
            
            # Generate 5 Chart.js configurations
            charts = {}
            
            # 1. NAV over time (line chart)
            charts['nav_chart'] = self._generate_chart_config(
                'line',
                [float(nav) for nav in nav_history],
                [f"Cycle {i+1}" for i in range(len(nav_history))],
                'Portfolio NAV Over Time'
            )
            
            # 2. P&L over time (line chart)
            charts['pnl_chart'] = self._generate_chart_config(
                'line',
                [float(pnl) for pnl in pnl_history],
                [f"Cycle {i+1}" for i in range(len(pnl_history))],
                'Trading P&L Over Time'
            )
            
            # 3. Trade count per cycle (bar chart)
            trades_per_cycle = [1 if i < total_trades else 0 for i in range(cycles)]
            charts['trades_chart'] = self._generate_chart_config(
                'bar',
                trades_per_cycle,
                [f"Cycle {i+1}" for i in range(cycles)],
                'Trade Activity Per Cycle'
            )
            
            # 4. Anomaly timeline (scatter chart)
            anomaly_counts = [len([a for a in anomalies if a.get('cycle', 0) == i]) for i in range(cycles)]
            charts['anomalies_chart'] = self._generate_chart_config(
                'scatter',
                anomaly_counts,
                [f"Cycle {i+1}" for i in range(cycles)],
                'Anomaly Detection Timeline'
            )
            
            # 5. Parameter adjustment history (line chart)
            epsilon_history = [adj.get('adjustments', {}).get('epsilon', 0.1) for adj in self._parameter_history]
            z_threshold_history = [adj.get('adjustments', {}).get('z_threshold', 2.0) for adj in self._parameter_history]
            
            charts['parameters_chart'] = {
                'type': 'line',
                'data': {
                    'labels': [f"Adjustment {i+1}" for i in range(len(self._parameter_history))],
                    'datasets': [
                        {
                            'label': 'Epsilon',
                            'data': epsilon_history,
                            'borderColor': 'rgb(75, 192, 192)',
                            'backgroundColor': 'rgba(75, 192, 192, 0.2)'
                        },
                        {
                            'label': 'Z-Threshold',
                            'data': z_threshold_history,
                            'borderColor': 'rgb(255, 99, 132)',
                            'backgroundColor': 'rgba(255, 99, 132, 0.2)'
                        }
                    ]
                },
                'options': {
                    'responsive': True,
                    'title': {
                        'display': True,
                        'text': 'Parameter Adjustment History'
                    },
                    'scales': {
                        'y': {
                            'beginAtZero': True
                        }
                    }
                }
            }
            
            # Additional metrics
            metrics = {
                'total_cycles': cycles,
                'total_trades': total_trades,
                'total_anomalies': len(anomalies),
                'total_repairs': repairs,
                'repair_rate': float(repairs / len(anomalies)) if anomalies else 0.0,
                'avg_nav': float(sum(nav_history) / len(nav_history)) if nav_history else 0.0,
                'nav_volatility': float(self._calculate_volatility(nav_history)) if len(nav_history) > 1 else 0.0,
                'execution_time': simulation_results.get('execution_time', 0.0)
            }
            
            return {
                'success_rate': success_rate,
                'pnl_summary': pnl_summary,
                'anomaly_impact': anomaly_impact,
                'charts': charts,
                'metrics': metrics
            }
            
        except Exception as e:
            raise RuntimeError(f"Post-trade report generation failed: {str(e)}")
    
    def create_deployment_checklist(self, filename: str = 'deployment_checklist.txt') -> None:
        """
        Generate comprehensive deployment checklist with technical and operational sections.
        
        Args:
            filename: Output filename for the checklist
            
        Raises:
            ValueError: If filename is invalid
            RuntimeError: If file write fails
        """
        if not filename or not isinstance(filename, str):
            raise ValueError("Filename must be a non-empty string")
        
        try:
            checklist_content = f"""# Hedge Fund System Deployment Checklist
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Technical Checklist

### Module Initialization
- [ ] Verify Bank module initialized with proper account structure
- [ ] Verify PortfolioManager initialized with correct balance and assets
- [ ] Verify StatArbTrader pairs configured: {self.stat_arb._pairs if hasattr(self.stat_arb, '_pairs') else 'N/A'}
- [ ] Verify AITrader Q-table loaded and epsilon parameters set
- [ ] Validate RiskDashboard VaR calculations and confidence levels
- [ ] Test PerformanceReport metrics and Chart.js generation
- [ ] Confirm PortfolioOptimizer weights valid and constraints met
- [ ] Verify Monitor anomaly detection active and thresholds set
- [ ] Test RepairEngine repair plans and rollback procedures
- [ ] Validate EnhancedDemo readiness checklist passed
- [ ] Confirm TradeOptimizer stress tests passed
- [ ] Verify OptimizationDashboard parameter tuning active

### System Integration
- [ ] Test all 12 modules integration and communication
- [ ] Verify atomic operations and transaction consistency
- [ ] Confirm error handling and rollback mechanisms
- [ ] Test performance under load (1000+ cycles)
- [ ] Validate memory usage and cache limits

## Operational Checklist

### Stakeholder Approval
- [ ] Obtain stakeholder approval for live trading operations
- [ ] Confirm risk tolerance and investment objectives
- [ ] Validate trading strategy and pair selection
- [ ] Review performance benchmarks and targets

### Risk Management
- [ ] Set risk limits: VaR <= 5%, Max Drawdown <= 10%
- [ ] Confirm stop-loss mechanisms active
- [ ] Validate position sizing and leverage limits
- [ ] Test emergency shutdown procedures
- [ ] Verify cash reserve thresholds and liquidity requirements

### Compliance & Monitoring
- [ ] Confirm market connectivity tests passed
- [ ] Verify audit trail logging active and complete
- [ ] Validate regulatory compliance documentation
- [ ] Test real-time monitoring and alerting
- [ ] Confirm data retention and backup procedures

### Post-Deployment
- [ ] Schedule post-deployment review within 24 hours
- [ ] Plan regular performance reviews (weekly/monthly)
- [ ] Establish escalation procedures for anomalies
- [ ] Confirm support team availability and contact information

## Final Validation

### Live Data Test
- [ ] Run full system test with live data feed
- [ ] Verify trade execution and settlement
- [ ] Confirm risk metrics calculation accuracy
- [ ] Test anomaly detection and repair mechanisms
- [ ] Validate performance reporting and visualization

---

**Deployment Approval:**
- [ ] Technical Lead: _________________ Date: _______
- [ ] Risk Manager: _________________ Date: _______
- [ ] Compliance Officer: _________________ Date: _______
- [ ] Portfolio Manager: _________________ Date: _______

**Notes:**
- All checklist items must be completed before live deployment
- Any failed items require immediate attention and re-validation
- System should be monitored continuously for first 48 hours post-deployment
"""
            
            with open(filename, 'w') as f:
                f.write(checklist_content)
                
        except Exception as e:
            raise RuntimeError(f"Deployment checklist creation failed: {str(e)}")
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive execution summary with recommendations.
        
        Returns:
            Dict containing total trades, success rate, anomalies handled, avg P&L, and recommendations
        """
        try:
            # Aggregate data from simulation results and historical data
            total_trades = self._total_trades
            total_anomalies = self._total_anomalies
            total_repairs = self._total_repairs
            
            # Add trades from historical data if not already counted
            if self._historical_data:
                historical_trades = sum(entry.get('trades', 0) for entry in self._historical_data)
                total_trades += historical_trades
                historical_anomalies = sum(entry.get('anomalies', 0) for entry in self._historical_data)
                total_anomalies += historical_anomalies
                historical_repairs = sum(entry.get('repairs', 0) for entry in self._historical_data)
                total_repairs += historical_repairs
            
            # Calculate success rate from historical data
            if self._historical_data:
                total_cycles = sum(entry.get('cycles', 0) for entry in self._historical_data)
                success_rate = decimal.Decimal(str(total_trades)) / decimal.Decimal(str(total_cycles)) if total_cycles > 0 else decimal.Decimal('0')
            else:
                success_rate = decimal.Decimal('0')
            
            # Calculate anomalies handled rate
            anomalies_handled = decimal.Decimal(str(total_repairs)) / decimal.Decimal(str(total_anomalies)) if total_anomalies > 0 else decimal.Decimal('0')
            
            # Calculate average P&L
            if self._historical_data:
                all_pnl = []
                for entry in self._historical_data:
                    if 'pnl' in entry and entry['pnl']:
                        all_pnl.extend(entry['pnl'])
                avg_pnl = sum(all_pnl) / len(all_pnl) if all_pnl else decimal.Decimal('0')
            else:
                avg_pnl = decimal.Decimal('0')
            
            # Generate recommendations
            recommendations = []
            
            if success_rate < decimal.Decimal('0.3'):
                recommendations.append("Increase epsilon for more exploration")
            
            if anomalies_handled < decimal.Decimal('0.5'):
                recommendations.append("Review RepairEngine repair plans")
            
            if avg_pnl < decimal.Decimal('0'):
                recommendations.append("Review risk limits and trade sizing")
            
            if total_trades == 0:
                recommendations.append("Investigate zero-trade issue with parameter tuning")
            
            if success_rate > decimal.Decimal('0.8'):
                recommendations.append("Consider reducing epsilon for more exploitation")
            
            if not recommendations:
                recommendations.append("System operating within normal parameters")
            
            return {
                'total_trades': total_trades,
                'success_rate': success_rate,
                'anomalies_handled': anomalies_handled,
                'avg_pnl': avg_pnl,
                'recommendations': recommendations,
                'total_simulations': len(self._historical_data),
                'parameter_adjustments': len(self._parameter_history),
                'cache_hits': len(self._adjustment_cache),
                'total_anomalies': total_anomalies,
                'total_repairs': total_repairs
            }
            
        except Exception as e:
            raise RuntimeError(f"Execution summary generation failed: {str(e)}")
    
    def _ornstein_uhlenbeck_step(self, current_price: decimal.Decimal, mean: decimal.Decimal,
                               theta: decimal.Decimal, sigma: decimal.Decimal, dt: decimal.Decimal) -> decimal.Decimal:
        """
        Calculate next price using Ornstein-Uhlenbeck process.
        
        Args:
            current_price: Current asset price
            mean: Mean reversion level
            theta: Speed of mean reversion
            sigma: Volatility parameter
            dt: Time step
            
        Returns:
            Next price in the OU process
        """
        # OU process: dX = theta * (mean - X) * dt + sigma * sqrt(dt) * N(0,1)
        drift = theta * (mean - current_price) * dt
        diffusion = sigma * decimal.Decimal(str(math.sqrt(float(dt)))) * decimal.Decimal(str(random.gauss(0, 1)))
        
        next_price = current_price + drift + diffusion
        
        # Ensure price stays positive
        return max(next_price, decimal.Decimal('0.01'))
    
    def _calculate_weighted_score(self, real_time_metrics: Dict[str, Any], 
                                historical_data: Dict[str, Any]) -> decimal.Decimal:
        """
        Calculate weighted score from real-time metrics and historical data.
        
        Args:
            real_time_metrics: Current performance metrics
            historical_data: Historical performance data
            
        Returns:
            Weighted score combining real-time and historical performance
        """
        try:
            # Calculate real-time score
            volatility = real_time_metrics.get('volatility', decimal.Decimal('0.2'))
            trade_success_rate = real_time_metrics.get('trade_success_rate', decimal.Decimal('0.5'))
            pnl = real_time_metrics.get('pnl', decimal.Decimal('0'))
            
            pnl_normalized = min(max(pnl / decimal.Decimal('10000'), decimal.Decimal('-1')), decimal.Decimal('1'))
            real_time_score = (trade_success_rate + pnl_normalized - volatility) / decimal.Decimal('3')
            
            # Calculate historical score from last 100 cycles
            historical_score = decimal.Decimal('0.5')  # Default neutral score
            
            if historical_data and 'nav' in historical_data and historical_data['nav']:
                nav_history = historical_data['nav']
                if len(nav_history) > 1:
                    # Calculate NAV growth rate
                    nav_growth = (nav_history[-1] - nav_history[0]) / nav_history[0]
                    historical_score = min(max(nav_growth, decimal.Decimal('-1')), decimal.Decimal('1'))
            
            # Weighted average: 70% real-time, 30% historical
            return decimal.Decimal('0.7') * real_time_score + decimal.Decimal('0.3') * historical_score
            
        except Exception:
            return decimal.Decimal('0.5')  # Return neutral score on error
    
    def _generate_chart_config(self, chart_type: str, data: List[float], 
                              labels: List[str], title: str) -> Dict[str, Any]:
        """
        Generate Chart.js configuration for visualization.
        
        Args:
            chart_type: Type of chart ('line', 'bar', 'scatter')
            data: Data points for the chart
            labels: Labels for data points
            title: Chart title
            
        Returns:
            Chart.js configuration dictionary
        """
        colors = {
            'line': {'borderColor': 'rgb(75, 192, 192)', 'backgroundColor': 'rgba(75, 192, 192, 0.2)'},
            'bar': {'borderColor': 'rgb(54, 162, 235)', 'backgroundColor': 'rgba(54, 162, 235, 0.2)'},
            'scatter': {'borderColor': 'rgb(255, 99, 132)', 'backgroundColor': 'rgba(255, 99, 132, 0.2)'}
        }
        
        color_config = colors.get(chart_type, colors['line'])
        
        return {
            'type': chart_type,
            'data': {
                'labels': labels,
                'datasets': [{
                    'label': title,
                    'data': data,
                    **color_config
                }]
            },
            'options': {
                'responsive': True,
                'title': {
                    'display': True,
                    'text': title
                },
                'scales': {
                    'y': {
                        'beginAtZero': True
                    }
                }
            }
        }
    
    def _calculate_volatility(self, prices: List[decimal.Decimal]) -> decimal.Decimal:
        """
        Calculate volatility of price series.
        
        Args:
            prices: List of prices
            
        Returns:
            Volatility (standard deviation)
        """
        if len(prices) < 2:
            return decimal.Decimal('0')
        
        # Calculate returns
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] != decimal.Decimal('0'):
                ret = (prices[i] - prices[i-1]) / prices[i-1]
                returns.append(ret)
        
        if not returns:
            return decimal.Decimal('0')
        
        # Calculate mean return
        mean_return = sum(returns) / len(returns)
        
        # Calculate variance
        variance = sum((ret - mean_return) ** 2 for ret in returns) / len(returns)
        
        # Return standard deviation
        return decimal.Decimal(str(math.sqrt(float(variance))))
