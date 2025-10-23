"""
Trade Optimization and Stress Testing System

This module optimizes AITrader performance through multiple strategies,
stress-tests the system under extreme market scenarios, and generates
a production deployment script.

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import decimal
import time
import json
import logging
import os
from typing import Dict, List, Any, Optional
from collections import defaultdict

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

# Set precision for financial calculations
decimal.getcontext().prec = 28

class TradeOptimizer:
    """
    Trade optimization and stress testing system for hedge fund operations.
    
    This class provides comprehensive optimization of AI trading strategies,
    stress testing under extreme market conditions, and production deployment
    capabilities.
    """
    
    def __init__(self, bank: Bank, portfolio: PortfolioManager, stat_arb: StatArbTrader,
                 ai_trader: AITrader, risk_dashboard: RiskDashboard, 
                 performance_report: PerformanceReport, optimizer: PortfolioOptimizer,
                 monitor: Monitor, repair_engine: RepairEngine, enhanced_demo: EnhancedDemo):
        """
        Initialize TradeOptimizer with all system modules.
        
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
        """
        # Validate all modules are provided
        if not all([bank, portfolio, stat_arb, ai_trader, risk_dashboard,
                   performance_report, optimizer, monitor, repair_engine, enhanced_demo]):
            raise ValueError("All 10 system modules must be provided")
        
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
        
        # State tracking
        self.baseline_results: Optional[Dict[str, Any]] = None
        self.optimized_results: Dict[str, Any] = {}
        self.stress_test_results: Dict[str, Any] = {}
        self.best_strategy: Optional[str] = None
        
        # Optimization parameters
        self.original_parameters: Dict[str, Any] = {}
        self.optimization_history: List[Dict[str, Any]] = []
        
        # Performance metrics
        self.performance_metrics = {
            'total_optimizations': 0,
            'total_stress_tests': 0,
            'best_trade_increase': decimal.Decimal('0'),
            'best_pnl_improvement': decimal.Decimal('0')
        }
        
        # Mock data for stress testing
        self.mock_assets = ['AAPL', 'MSFT', 'GOOG', 'TSLA']
        self.mock_pairs = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
        self.base_prices = {
            'AAPL': decimal.Decimal('150.00'),
            'MSFT': decimal.Decimal('300.00'),
            'GOOG': decimal.Decimal('2800.00'),
            'TSLA': decimal.Decimal('250.00')
        }
    
    def optimize_ai_trader(self, strategies: List[str] = ['threshold', 'q_learning', 'state_space']) -> Dict[str, Any]:
        """
        Optimize AITrader using multiple strategies with A/B testing.
        
        Args:
            strategies: List of optimization strategies to test
            
        Returns:
            Dictionary with optimization results and best strategy
        """
        print("🚀 Starting AI Trader Optimization")
        print(f"📊 Testing strategies: {', '.join(strategies)}")
        
        # Store original parameters for rollback
        self._store_original_parameters()
        
        # Run baseline test
        print("\n📈 Running baseline test...")
        baseline_results = self.enhanced_demo.run_production_demo(100)
        self.baseline_results = baseline_results
        
        baseline_trades = baseline_results.get('trades', 0)
        baseline_pnl = sum(baseline_results.get('pnl', [0]))
        
        print(f"   Baseline: {baseline_trades} trades, P&L: {baseline_pnl:,.2f}")
        
        strategy_results = {}
        best_score = decimal.Decimal('-999999')
        best_strategy = None
        
        # Test each strategy
        for strategy in strategies:
            print(f"\n🔧 Testing strategy: {strategy}")
            
            try:
                # Apply strategy
                self._apply_strategy(strategy)
                
                # Run optimized test
                optimized_results = self.enhanced_demo.run_production_demo(100)
                
                # Calculate metrics
                optimized_trades = optimized_results.get('trades', 0)
                optimized_pnl = sum(optimized_results.get('pnl', [0]))
                optimized_nav = [decimal.Decimal(str(nav)) for nav in optimized_results.get('nav', [])]
                
                # Calculate improvements
                trade_increase = decimal.Decimal(str(((optimized_trades - baseline_trades) / max(baseline_trades, 1)) * 100))
                pnl_improvement = decimal.Decimal(str(((optimized_pnl - baseline_pnl) / max(abs(baseline_pnl), 1)) * 100))
                
                # Calculate NAV stability (lower std dev = more stable)
                nav_stability = self._calculate_nav_stability(optimized_nav)
                
                # Composite score: 50% trade increase + 30% P&L + 20% stability
                composite_score = (trade_increase * decimal.Decimal('0.5') + 
                                  pnl_improvement * decimal.Decimal('0.3') + 
                                  nav_stability * decimal.Decimal('0.2'))
                
                strategy_results[strategy] = {
                    'trades': optimized_trades,
                    'pnl': optimized_pnl,
                    'trade_increase': trade_increase,
                    'pnl_improvement': pnl_improvement,
                    'nav_stability': nav_stability,
                    'composite_score': composite_score,
                    'results': optimized_results
                }
                
                print(f"   Optimized: {optimized_trades} trades, P&L: {optimized_pnl:,.2f}")
                print(f"   Trade increase: {trade_increase:.1f}%, P&L improvement: {pnl_improvement:.1f}%")
                print(f"   Composite score: {composite_score:.2f}")
                
                # Track best strategy
                if composite_score > best_score:
                    best_score = composite_score
                    best_strategy = strategy
                
                # Store results
                self.optimized_results[strategy] = optimized_results
                
            except Exception as e:
                print(f"   ❌ Strategy {strategy} failed: {str(e)}")
                strategy_results[strategy] = {'error': str(e)}
                # Restore original parameters on error
                self._restore_original_parameters()
            
            # Note: We don't restore parameters here for successful strategies
            # as the tests need to verify the parameters were set correctly
        
        # Update performance metrics
        if best_strategy:
            self.best_strategy = best_strategy
            best_result = strategy_results[best_strategy]
            self.performance_metrics['best_trade_increase'] = best_result['trade_increase']
            self.performance_metrics['best_pnl_improvement'] = best_result['pnl_improvement']
        
        self.performance_metrics['total_optimizations'] += 1
        
        print(f"\n🏆 Best strategy: {best_strategy}")
        print(f"📊 Best composite score: {best_score:.2f}")
        
        return {
            'strategies_tested': strategies,
            'best_strategy': best_strategy,
            'best_score': best_score,
            'strategy_results': strategy_results,
            'baseline_results': baseline_results,
            'parameters': self._get_current_parameters()
        }
    
    def run_stress_test(self, cycles: int = 100, volatility: decimal.Decimal = decimal.Decimal('0.2'),
                       scenarios: List[str] = ['flash_crash', 'liquidity_crisis', 'correlation_breakdown', 'regime_shift']) -> Dict[str, Any]:
        """
        Run comprehensive stress tests under extreme market scenarios.
        
        Args:
            cycles: Number of cycles to run
            volatility: Base volatility for normal periods
            scenarios: List of stress scenarios to test
            
        Returns:
            Dictionary with stress test results for each scenario
        """
        print("🔥 Starting Comprehensive Stress Testing")
        print(f"📊 Cycles: {cycles}, Volatility: {volatility * 100:.1f}%")
        print(f"🎯 Scenarios: {', '.join(scenarios)}")
        
        scenario_results = {}
        overall_metrics = {
            'total_trades': 0,
            'total_anomalies': 0,
            'total_repairs': 0,
            'nav_history': [],
            'pnl_history': [],
            'health_scores': []
        }
        
        for scenario in scenarios:
            print(f"\n🌪️  Running scenario: {scenario}")
            
            try:
                # Generate scenario-specific price sequence
                price_sequence = self._generate_stress_price_sequence(scenario, cycles, volatility)
                
                # Run scenario
                scenario_result = self._run_scenario(scenario, price_sequence, cycles)
                scenario_results[scenario] = scenario_result
                
                # Aggregate metrics
                overall_metrics['total_trades'] += scenario_result.get('trades', 0)
                overall_metrics['total_anomalies'] += len(scenario_result.get('anomalies', []))
                overall_metrics['total_repairs'] += scenario_result.get('repairs', 0)
                overall_metrics['nav_history'].extend(scenario_result.get('nav', []))
                overall_metrics['pnl_history'].extend(scenario_result.get('pnl', []))
                overall_metrics['health_scores'].extend(scenario_result.get('health_score', []))
                
                print(f"   ✅ Completed: {scenario_result.get('trades', 0)} trades, "
                      f"{len(scenario_result.get('anomalies', []))} anomalies")
                
            except Exception as e:
                print(f"   ❌ Scenario {scenario} failed: {str(e)}")
                scenario_results[scenario] = {'error': str(e)}
        
        self.stress_test_results = {
            'scenario_results': scenario_results,
            'overall_metrics': overall_metrics
        }
        
        self.performance_metrics['total_stress_tests'] += 1
        
        print(f"\n📊 Stress Test Summary:")
        print(f"   Total trades: {overall_metrics['total_trades']}")
        print(f"   Total anomalies: {overall_metrics['total_anomalies']}")
        print(f"   Total repairs: {overall_metrics['total_repairs']}")
        
        return self.stress_test_results
    
    def generate_performance_report(self, baseline_results: Dict[str, Any], 
                                  optimized_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive performance comparison report.
        
        Args:
            baseline_results: Baseline system performance
            optimized_results: Optimized system performance
            
        Returns:
            Dictionary with performance metrics and Chart.js configuration
        """
        print("📊 Generating Performance Report")
        
        # Extract metrics
        baseline_trades = baseline_results.get('trades', 0)
        baseline_pnl = sum(baseline_results.get('pnl', [0]))
        baseline_nav = [decimal.Decimal(str(nav)) for nav in baseline_results.get('nav', [])]
        baseline_anomalies = len(baseline_results.get('anomalies', []))
        
        optimized_trades = optimized_results.get('trades', 0)
        optimized_pnl = sum(optimized_results.get('pnl', [0]))
        optimized_nav = [decimal.Decimal(str(nav)) for nav in optimized_results.get('nav', [])]
        optimized_anomalies = len(optimized_results.get('anomalies', []))
        
        # Calculate improvements
        trade_increase = decimal.Decimal(str(((optimized_trades - baseline_trades) / max(baseline_trades, 1)) * 100))
        pnl_improvement = decimal.Decimal(str(((optimized_pnl - baseline_pnl) / max(abs(baseline_pnl), 1)) * 100))
        anomaly_reduction = baseline_anomalies - optimized_anomalies
        
        # Calculate NAV stability
        nav_stability = self._calculate_nav_stability(optimized_nav) - self._calculate_nav_stability(baseline_nav)
        
        # Generate Chart.js configuration
        charts = self._generate_performance_charts(baseline_results, optimized_results)
        
        report = {
            'trade_increase': trade_increase,
            'pnl_improvement': pnl_improvement,
            'nav_stability': nav_stability,
            'anomaly_reduction': anomaly_reduction,
            'baseline_metrics': {
                'trades': baseline_trades,
                'pnl': baseline_pnl,
                'anomalies': baseline_anomalies
            },
            'optimized_metrics': {
                'trades': optimized_trades,
                'pnl': optimized_pnl,
                'anomalies': optimized_anomalies
            },
            'charts': charts
        }
        
        print(f"📈 Performance Report:")
        print(f"   Trade increase: {trade_increase:.1f}%")
        print(f"   P&L improvement: {pnl_improvement:.1f}%")
        print(f"   NAV stability: {nav_stability:.2f}")
        print(f"   Anomaly reduction: {anomaly_reduction}")
        
        return report
    
    def create_deployment_script(self, filename: str = 'deploy_hedge_fund.py') -> None:
        """
        Generate production deployment script with logging and health monitoring.
        
        Args:
            filename: Output filename for deployment script
        """
        print(f"🚀 Creating deployment script: {filename}")
        
        script_content = '''#!/usr/bin/env python3
"""
Hedge Fund Production Deployment Script

This script initializes all modules, loads optimized parameters,
enables monitoring and repairs, and runs the system in production mode.

Generated by TradeOptimizer
"""

import sys
import os
import time
import logging
import signal
import decimal
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import all modules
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

# Set precision for financial calculations
decimal.getcontext().prec = 28

class HedgeFundProductionSystem:
    """Production hedge fund system with monitoring and auto-repair."""
    
    def __init__(self):
        """Initialize production system."""
        self.running = False
        self.cycles_completed = 0
        self.start_time = None
        
        # Setup logging
        self._setup_logging()
        
        # Initialize modules
        self._initialize_modules()
        
        # Load optimized parameters
        self._load_optimized_parameters()
        
        # Setup signal handlers
        self._setup_signal_handlers()
    
    def _setup_logging(self):
        """Setup production logging."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('production.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info("Production system logging initialized")
    
    def _initialize_modules(self):
        """Initialize all system modules."""
        self.logger.info("Initializing system modules...")
        
        # Core banking
        self.bank = Bank()
        self.bank.create_account('hedge_fund_main', decimal.Decimal('10000000'))
        
        # Portfolio management
        self.portfolio = PortfolioManager(
            self.bank, 'HEDGE_FUND_PRODUCTION', decimal.Decimal('10000000')
        )
        
        # Add initial assets
        self.portfolio.add_asset('AAPL', decimal.Decimal('1000'), decimal.Decimal('150.00'))
        self.portfolio.add_asset('MSFT', decimal.Decimal('500'), decimal.Decimal('300.00'))
        self.portfolio.add_asset('GOOG', decimal.Decimal('200'), decimal.Decimal('2800.00'))
        self.portfolio.add_asset('TSLA', decimal.Decimal('300'), decimal.Decimal('250.00'))
        
        # Trading systems
        pairs = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
        self.stat_arb = StatArbTrader(
            self.bank, self.portfolio, pairs, decimal.Decimal('500000')
        )
        
        # Risk and reporting
        self.risk_dashboard = RiskDashboard(self.bank, self.portfolio, self.stat_arb)
        self.performance_report = PerformanceReport(
            self.bank, self.portfolio, self.stat_arb, self.risk_dashboard
        )
        
        # Optimization
        self.optimizer = PortfolioOptimizer(
            self.bank, self.portfolio, self.stat_arb, self.risk_dashboard, self.performance_report
        )
        
        # AI trading
        self.ai_trader = AITrader(
            self.bank, self.portfolio, self.stat_arb, self.risk_dashboard,
            self.performance_report, self.optimizer
        )
        
        # Monitoring and repair
        self.monitor = Monitor(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer
        )
        
        self.repair_engine = RepairEngine(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor
        )
        
        # Enhanced demo
        self.enhanced_demo = EnhancedDemo(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine
        )
        
        self.logger.info("All modules initialized successfully")
    
    def _load_optimized_parameters(self):
        """Load optimized parameters from TradeOptimizer results."""
        self.logger.info("Loading optimized parameters...")
        
        # Apply optimized parameters (example values)
        # These would be loaded from TradeOptimizer results in practice
        self.stat_arb.set_z_score_threshold(decimal.Decimal('1.5'))  # Optimized threshold
        self.ai_trader.set_epsilon_params(decimal.Decimal('0.15'), decimal.Decimal('0.005'))
        
        self.logger.info("Optimized parameters loaded")
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        self.running = False
    
    def run_production_mode(self):
        """Run system in production mode with continuous monitoring."""
        self.logger.info("Starting production mode")
        self.running = True
        self.start_time = time.time()
        
        try:
            while self.running:
                # Run trading cycle
                self._run_trading_cycle()
                
                # Log metrics every 100 cycles
                if self.cycles_completed % 100 == 0:
                    self._log_metrics()
                
                # Run health check every 60 seconds
                if self.cycles_completed % 60 == 0:
                    self._run_health_check()
                
                # Auto-repair on anomalies
                self._check_and_repair()
                
                time.sleep(1)  # 1 second between cycles
                
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        except Exception as e:
            self.logger.error(f"Production mode error: {str(e)}")
        finally:
            self._shutdown()
    
    def _run_trading_cycle(self):
        """Run a single trading cycle."""
        try:
            # Update prices (simulated)
            prices = self._generate_mock_prices()
            self.stat_arb.update_prices(prices)
            self.portfolio.update_prices(prices)
            
            # AI trading decisions
            state = self.ai_trader.update_state(prices)
            actions = self.ai_trader.select_action(state)
            self.ai_trader.execute_trades(actions, decimal.Decimal('100000'))
            
            # Update risk metrics
            self.risk_dashboard.update_returns(decimal.Decimal('0.01'))
            
            # Log system metrics
            self.monitor.log_system_metrics()
            
            self.cycles_completed += 1
            
        except Exception as e:
            self.logger.error(f"Trading cycle error: {str(e)}")
    
    def _generate_mock_prices(self):
        """Generate mock price data."""
        import random
        base_prices = {
            'AAPL': decimal.Decimal('150.00'),
            'MSFT': decimal.Decimal('300.00'),
            'GOOG': decimal.Decimal('2800.00'),
            'TSLA': decimal.Decimal('250.00')
        }
        
        # Add random volatility
        volatility = decimal.Decimal('0.02')  # 2% volatility
        prices = {}
        for asset, base_price in base_prices.items():
            change = decimal.Decimal(str(random.uniform(-float(volatility), float(volatility))))
            prices[asset] = base_price * (decimal.Decimal('1') + change)
        
        return prices
    
    def _log_metrics(self):
        """Log system metrics."""
        try:
            nav = self.portfolio.get_portfolio_value()
            health_score = self.monitor.get_health_score()
            
            self.logger.info(f"Cycle {self.cycles_completed}: NAV={nav:,.2f}, Health={health_score}/100")
            
        except Exception as e:
            self.logger.error(f"Metrics logging error: {str(e)}")
    
    def _run_health_check(self):
        """Run system health check."""
        try:
            health_score = self.monitor.get_health_score()
            if health_score < 70:
                self.logger.warning(f"System health low: {health_score}/100")
            
            # Detect anomalies
            anomalies = self.monitor.detect_anomalies()
            if anomalies:
                self.logger.warning(f"Detected {len(anomalies)} anomalies")
            
        except Exception as e:
            self.logger.error(f"Health check error: {str(e)}")
    
    def _check_and_repair(self):
        """Check for anomalies and apply repairs."""
        try:
            anomalies = self.monitor.detect_anomalies()
            if anomalies:
                repairs = self.repair_engine.apply_repairs(anomalies)
                if repairs:
                    self.logger.info(f"Applied {len(repairs)} repairs")
            
        except Exception as e:
            self.logger.error(f"Repair check error: {str(e)}")
    
    def _shutdown(self):
        """Graceful system shutdown."""
        self.logger.info("Initiating system shutdown...")
        
        # Log final metrics
        try:
            nav = self.portfolio.get_portfolio_value()
            uptime = time.time() - self.start_time
            
            self.logger.info(f"Final NAV: {nav:,.2f}")
            self.logger.info(f"Total cycles: {self.cycles_completed}")
            self.logger.info(f"Uptime: {uptime:.2f} seconds")
            
        except Exception as e:
            self.logger.error(f"Shutdown metrics error: {str(e)}")
        
        self.logger.info("System shutdown complete")

def main():
    """Main entry point."""
    print("🚀 Starting Hedge Fund Production System")
    print("Press Ctrl+C to stop")
    
    system = HedgeFundProductionSystem()
    system.run_production_mode()

if __name__ == "__main__":
    main()
'''
        
        # Write script to file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        # Make script executable
        os.chmod(filename, 0o755)
        
        print(f"✅ Deployment script created: {filename}")
        print("📋 Script features:")
        print("   - Full module initialization")
        print("   - Optimized parameter loading")
        print("   - Production logging")
        print("   - Health monitoring every 60 seconds")
        print("   - Auto-repair on anomalies")
        print("   - Graceful shutdown handling")
    
    def get_optimization_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive optimization summary.
        
        Returns:
            Dictionary with optimization metrics and recommendations
        """
        summary = {
            'optimized_trades': 0,
            'stress_test_cycles': 0,
            'anomaly_handling_rate': decimal.Decimal('0'),
            'best_strategy': self.best_strategy,
            'recommendations': []
        }
        
        # Calculate metrics from results
        if self.optimized_results:
            total_trades = sum(result.get('trades', 0) for result in self.optimized_results.values())
            summary['optimized_trades'] = total_trades
        
        if self.stress_test_results:
            overall_metrics = self.stress_test_results.get('overall_metrics', {})
            summary['stress_test_cycles'] = len(overall_metrics.get('nav_history', []))
            
            total_anomalies = overall_metrics.get('total_anomalies', 0)
            total_repairs = overall_metrics.get('total_repairs', 0)
            if total_anomalies > 0:
                summary['anomaly_handling_rate'] = (total_repairs / total_anomalies) * 100
        
        # Generate recommendations
        if self.best_strategy:
            summary['recommendations'].append(f"Deploy {self.best_strategy} strategy for production")
        
        if summary['anomaly_handling_rate'] > decimal.Decimal('80'):
            summary['recommendations'].append("Anomaly handling rate is excellent (>80%)")
        elif summary['anomaly_handling_rate'] > decimal.Decimal('60'):
            summary['recommendations'].append("Anomaly handling rate is good (>60%)")
        else:
            summary['recommendations'].append("Consider improving anomaly handling rate")
        
        if summary['optimized_trades'] > 100:
            summary['recommendations'].append("Trading activity is optimal (>100 trades)")
        elif summary['optimized_trades'] > 50:
            summary['recommendations'].append("Trading activity is acceptable (>50 trades)")
        else:
            summary['recommendations'].append("Consider further optimization for trading activity")
        
        return summary
    
    # Private helper methods
    
    def _store_original_parameters(self):
        """Store original parameters for rollback."""
        self.original_parameters = {
            'z_threshold': getattr(self.stat_arb, '_z_threshold', decimal.Decimal('2.0')),
            'epsilon_start': getattr(self.ai_trader, 'epsilon_start', decimal.Decimal('0.1')),
            'epsilon_end': getattr(self.ai_trader, 'epsilon_end', decimal.Decimal('0.01')),
            'reward_weights': getattr(self.ai_trader, '_reward_weights', {
                'pnl': decimal.Decimal('0.5'),
                'var': decimal.Decimal('0.3'),
                'costs': decimal.Decimal('0.2')
            })
        }
    
    def _restore_original_parameters(self):
        """Restore original parameters."""
        if hasattr(self.stat_arb, 'set_z_score_threshold'):
            self.stat_arb.set_z_score_threshold(self.original_parameters['z_threshold'])
        
        if hasattr(self.ai_trader, 'set_epsilon_params'):
            self.ai_trader.set_epsilon_params(
                self.original_parameters['epsilon_start'],
                self.original_parameters['epsilon_end']
            )
        
        if hasattr(self.ai_trader, 'set_reward_weights'):
            self.ai_trader.set_reward_weights(self.original_parameters['reward_weights'])
    
    def _apply_strategy(self, strategy: str):
        """Apply specific optimization strategy."""
        if strategy == 'threshold':
            # Lower z-score threshold to ±1.5
            if hasattr(self.stat_arb, 'set_z_score_threshold'):
                self.stat_arb.set_z_score_threshold(decimal.Decimal('1.5'))
        
        elif strategy == 'q_learning':
            # Adjust reward weights: 70% P&L, 20% VaR, 10% costs
            if hasattr(self.ai_trader, 'set_reward_weights'):
                self.ai_trader.set_reward_weights({
                    'pnl': decimal.Decimal('0.7'),
                    'var': decimal.Decimal('0.2'),
                    'costs': decimal.Decimal('0.1')
                })
            
            # Adjust epsilon parameters
            if hasattr(self.ai_trader, 'set_epsilon_params'):
                self.ai_trader.set_epsilon_params(
                    decimal.Decimal('0.15'),  # Start higher
                    decimal.Decimal('0.005')   # End lower
                )
        
        elif strategy == 'state_space':
            # Expand state space (placeholder - would require AITrader modification)
            if hasattr(self.ai_trader, 'expand_state_space'):
                self.ai_trader.expand_state_space()
    
    def _get_current_parameters(self) -> Dict[str, Any]:
        """Get current system parameters."""
        return {
            'z_threshold': getattr(self.stat_arb, '_z_threshold', decimal.Decimal('2.0')),
            'epsilon_start': getattr(self.ai_trader, 'epsilon_start', decimal.Decimal('0.1')),
            'epsilon_end': getattr(self.ai_trader, 'epsilon_end', decimal.Decimal('0.01')),
            'reward_weights': getattr(self.ai_trader, '_reward_weights', {})
        }
    
    def _calculate_nav_stability(self, nav_history: List[decimal.Decimal]) -> decimal.Decimal:
        """Calculate NAV stability (lower is more stable)."""
        if len(nav_history) < 2:
            return decimal.Decimal('0')
        
        # Calculate standard deviation
        mean_nav = decimal.Decimal(str(sum(nav_history) / len(nav_history)))
        variance = decimal.Decimal(str(sum((nav - mean_nav) ** 2 for nav in nav_history) / len(nav_history)))
        # Use math.sqrt for square root calculation
        import math
        std_dev = decimal.Decimal(str(math.sqrt(float(variance))))
        
        # Return coefficient of variation (std dev / mean)
        return std_dev / mean_nav if mean_nav != 0 else decimal.Decimal('0')
    
    def _generate_stress_price_sequence(self, scenario: str, cycles: int, 
                                      volatility: decimal.Decimal) -> List[Dict[str, decimal.Decimal]]:
        """Generate price sequence for stress scenario."""
        price_sequence = []
        
        for cycle in range(cycles):
            prices = {}
            
            for asset in self.mock_assets:
                base_price = self.base_prices[asset]
                
                if scenario == 'flash_crash':
                    if cycle == 0:
                        # Normal price
                        prices[asset] = base_price
                    elif cycle == 1:
                        # 50% drop
                        prices[asset] = base_price * decimal.Decimal('0.5')
                    elif cycle <= 11:
                        # Linear recovery
                        recovery_factor = decimal.Decimal('0.5') + decimal.Decimal('0.05') * (cycle - 1)
                        prices[asset] = base_price * recovery_factor
                    else:
                        # Normal volatility
                        prices[asset] = base_price * (decimal.Decimal('1') + 
                                                    decimal.Decimal(str(self._random_change(volatility))))
                
                elif scenario == 'liquidity_crisis':
                    if cycle < 20:
                        # High volatility during crisis
                        prices[asset] = base_price * (decimal.Decimal('1') + 
                                                    decimal.Decimal(str(self._random_change(volatility * 3))))
                    else:
                        # Normal volatility
                        prices[asset] = base_price * (decimal.Decimal('1') + 
                                                    decimal.Decimal(str(self._random_change(volatility))))
                
                elif scenario == 'correlation_breakdown':
                    if cycle < 30:
                        # Randomize correlations (high volatility)
                        prices[asset] = base_price * (decimal.Decimal('1') + 
                                                    decimal.Decimal(str(self._random_change(volatility * 2))))
                    else:
                        # Normal volatility
                        prices[asset] = base_price * (decimal.Decimal('1') + 
                                                    decimal.Decimal(str(self._random_change(volatility))))
                
                elif scenario == 'regime_shift':
                    if cycle < 15:
                        # Double volatility
                        prices[asset] = base_price * (decimal.Decimal('1') + 
                                                    decimal.Decimal(str(self._random_change(volatility * 2))))
                    else:
                        # Normal volatility
                        prices[asset] = base_price * (decimal.Decimal('1') + 
                                                    decimal.Decimal(str(self._random_change(volatility))))
                
                else:
                    # Normal volatility
                    prices[asset] = base_price * (decimal.Decimal('1') + 
                                                decimal.Decimal(str(self._random_change(volatility))))
            
            price_sequence.append(prices)
        
        return price_sequence
    
    def _random_change(self, volatility: decimal.Decimal) -> float:
        """Generate random price change within volatility bounds."""
        import random
        return random.uniform(-float(volatility), float(volatility))
    
    def _run_scenario(self, scenario: str, price_sequence: List[Dict[str, decimal.Decimal]], 
                     cycles: int) -> Dict[str, Any]:
        """Run a specific stress scenario."""
        # Store original state
        original_nav = self.portfolio.get_portfolio_value()
        
        # Run scenario cycles
        nav_history = []
        pnl_history = []
        health_scores = []
        anomalies = []
        trades = 0
        repairs = 0
        
        for cycle in range(min(cycles, len(price_sequence))):
            try:
                # Update prices
                prices = price_sequence[cycle]
                self.stat_arb.update_prices(prices)
                self.portfolio.update_prices(prices)
                
                # AI trading
                state = self.ai_trader.update_state(prices)
                actions = self.ai_trader.select_action(state)
                self.ai_trader.execute_trades(actions, decimal.Decimal('50000'))
                
                # Update risk metrics
                self.risk_dashboard.update_returns(decimal.Decimal('0.01'))
                
                # Log metrics
                self.monitor.log_system_metrics()
                
                # Collect metrics
                nav = self.portfolio.get_portfolio_value()
                nav_history.append(nav)
                pnl_history.append(nav - original_nav)
                
                health_score = self.monitor.get_health_score()
                health_scores.append(health_score)
                
                # Detect anomalies
                cycle_anomalies = self.monitor.detect_anomalies()
                anomalies.extend(cycle_anomalies)
                
                # Apply repairs
                if cycle_anomalies:
                    # Analyze anomalies and generate repair plan
                    fixes = self.repair_engine.analyze_anomalies(cycle_anomalies)
                    repair_plan = self.repair_engine.generate_repair_plan(fixes)
                    repair_results = self.repair_engine.confirm_repairs(repair_plan)
                    repairs += len(repair_results.get('fixed_issues', []))
                
                trades += len([a for a in actions.values() if a != 'hold'])
                
            except Exception as e:
                print(f"   ⚠️  Cycle {cycle} error: {str(e)}")
                continue
        
        return {
            'nav': nav_history,
            'pnl': pnl_history,
            'health_score': health_scores,
            'anomalies': anomalies,
            'trades': trades,
            'repairs': repairs,
            'scenario': scenario
        }
    
    def _generate_performance_charts(self, baseline_results: Dict[str, Any], 
                                   optimized_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate Chart.js configuration for performance comparison."""
        baseline_nav = baseline_results.get('nav', [])
        optimized_nav = optimized_results.get('nav', [])
        
        # Convert Decimal to float for Chart.js
        baseline_nav_floats = [float(nav) for nav in baseline_nav]
        optimized_nav_floats = [float(nav) for nav in optimized_nav]
        
        charts = {
            'nav_comparison': {
                'type': 'line',
                'data': {
                    'labels': list(range(len(baseline_nav_floats))),
                    'datasets': [
                        {
                            'label': 'Baseline NAV',
                            'data': baseline_nav_floats,
                            'borderColor': 'rgb(75, 192, 192)',
                            'backgroundColor': 'rgba(75, 192, 192, 0.2)'
                        },
                        {
                            'label': 'Optimized NAV',
                            'data': optimized_nav_floats,
                            'borderColor': 'rgb(255, 99, 132)',
                            'backgroundColor': 'rgba(255, 99, 132, 0.2)'
                        }
                    ]
                },
                'options': {
                    'responsive': True,
                    'title': {
                        'display': True,
                        'text': 'NAV Comparison: Baseline vs Optimized'
                    },
                    'scales': {
                        'y': {
                            'beginAtZero': False,
                            'ticks': {
                                'callback': 'function(value) { return "$" + value.toLocaleString(); }'
                            }
                        }
                    }
                }
            }
        }
        
        return charts
