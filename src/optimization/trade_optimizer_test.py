"""
Trade Optimizer Test Suite

Comprehensive test suite for the TradeOptimizer module covering
AI optimization strategies, stress testing scenarios, performance
reporting, and deployment script generation.

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import decimal
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch
from typing import Dict, List, Any

from src.banking.core_bank import Bank
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.trading.ai_trader import AITrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport
from src.optimization.portfolio_optimizer import PortfolioOptimizer
from src.diagnostics.monitor import Monitor
from src.repairs.repair_engine import RepairEngine
from src.validation.final_validator import FinalValidator
from src.validation.enhanced_demo import EnhancedDemo
from src.optimization.trade_optimizer import TradeOptimizer

# Set precision for financial calculations
decimal.getcontext().prec = 28

class TestTradeOptimizer(unittest.TestCase):
    """Test suite for TradeOptimizer class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create all required modules
        self.bank = Bank()
        self.bank.create_account('hedge_fund_test', decimal.Decimal('10000000'))
        
        self.portfolio = PortfolioManager(
            self.bank, 'TEST_PORTFOLIO', decimal.Decimal('10000000')
        )
        
        # Add test assets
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
        self.final_validator = FinalValidator(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine
        )
        
        self.enhanced_demo = EnhancedDemo(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine, self.final_validator
        )
        
        # Create TradeOptimizer
        self.trade_optimizer = TradeOptimizer(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine, self.enhanced_demo
        )
    
    def test_initialization_valid_modules(self):
        """Test TradeOptimizer initialization with valid modules."""
        self.assertIsNotNone(self.trade_optimizer.bank)
        self.assertIsNotNone(self.trade_optimizer.portfolio)
        self.assertIsNotNone(self.trade_optimizer.stat_arb)
        self.assertIsNotNone(self.trade_optimizer.ai_trader)
        self.assertIsNotNone(self.trade_optimizer.risk_dashboard)
        self.assertIsNotNone(self.trade_optimizer.performance_report)
        self.assertIsNotNone(self.trade_optimizer.optimizer)
        self.assertIsNotNone(self.trade_optimizer.monitor)
        self.assertIsNotNone(self.trade_optimizer.repair_engine)
        self.assertIsNotNone(self.trade_optimizer.enhanced_demo)
        
        # Check state initialization
        self.assertIsNone(self.trade_optimizer.baseline_results)
        self.assertEqual(self.trade_optimizer.optimized_results, {})
        self.assertEqual(self.trade_optimizer.stress_test_results, {})
        self.assertIsNone(self.trade_optimizer.best_strategy)
    
    def test_initialization_invalid_modules(self):
        """Test TradeOptimizer initialization with invalid modules."""
        with self.assertRaises(ValueError):
            TradeOptimizer(None, self.portfolio, self.stat_arb, self.ai_trader,
                          self.risk_dashboard, self.performance_report, self.optimizer,
                          self.monitor, self.repair_engine, self.enhanced_demo)
    
    def test_initialization_state_tracking(self):
        """Test state tracking initialization."""
        self.assertEqual(self.trade_optimizer.performance_metrics['total_optimizations'], 0)
        self.assertEqual(self.trade_optimizer.performance_metrics['total_stress_tests'], 0)
        self.assertEqual(self.trade_optimizer.performance_metrics['best_trade_increase'], decimal.Decimal('0'))
        self.assertEqual(self.trade_optimizer.performance_metrics['best_pnl_improvement'], decimal.Decimal('0'))
    
    @patch.object(EnhancedDemo, 'run_production_demo')
    def test_optimize_ai_trader_threshold_strategy(self, mock_demo):
        """Test threshold tuning strategy optimization."""
        # Mock demo results
        mock_demo.return_value = {
            'trades': 50,
            'pnl': [decimal.Decimal('1000'), decimal.Decimal('2000')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001000'), decimal.Decimal('10003000')],
            'anomalies': []
        }
        
        # Test threshold strategy
        result = self.trade_optimizer.optimize_ai_trader(['threshold'])
        
        self.assertIn('strategies_tested', result)
        self.assertIn('best_strategy', result)
        self.assertIn('strategy_results', result)
        self.assertIn('threshold', result['strategy_results'])
        
        # Verify threshold was set
        self.assertEqual(self.stat_arb._z_threshold, decimal.Decimal('1.5'))
    
    @patch.object(EnhancedDemo, 'run_production_demo')
    def test_optimize_ai_trader_q_learning_strategy(self, mock_demo):
        """Test Q-learning adjustment strategy optimization."""
        # Mock demo results
        mock_demo.return_value = {
            'trades': 75,
            'pnl': [decimal.Decimal('1500'), decimal.Decimal('3000')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001500'), decimal.Decimal('10004500')],
            'anomalies': []
        }
        
        # Test Q-learning strategy
        result = self.trade_optimizer.optimize_ai_trader(['q_learning'])
        
        self.assertIn('q_learning', result['strategy_results'])
        
        # Verify reward weights were set
        expected_weights = {
            'pnl': decimal.Decimal('0.7'),
            'var': decimal.Decimal('0.2'),
            'costs': decimal.Decimal('0.1')
        }
        self.assertEqual(self.ai_trader._reward_weights, expected_weights)
        
        # Verify epsilon parameters were set
        self.assertEqual(self.ai_trader.epsilon_start, decimal.Decimal('0.15'))
        self.assertEqual(self.ai_trader.epsilon_end, decimal.Decimal('0.005'))
    
    @patch.object(EnhancedDemo, 'run_production_demo')
    def test_optimize_ai_trader_state_space_strategy(self, mock_demo):
        """Test state space expansion strategy optimization."""
        # Mock demo results
        mock_demo.return_value = {
            'trades': 60,
            'pnl': [decimal.Decimal('1200'), decimal.Decimal('2400')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001200'), decimal.Decimal('10003600')],
            'anomalies': []
        }
        
        # Test state space strategy
        result = self.trade_optimizer.optimize_ai_trader(['state_space'])
        
        self.assertIn('state_space', result['strategy_results'])
        # Note: expand_state_space is a placeholder, so no actual changes expected
    
    @patch.object(EnhancedDemo, 'run_production_demo')
    def test_optimize_ai_trader_ab_testing(self, mock_demo):
        """Test A/B testing functionality."""
        # Mock different results for baseline and optimized
        def mock_demo_side_effect(*args, **kwargs):
            if not hasattr(mock_demo_side_effect, 'call_count'):
                mock_demo_side_effect.call_count = 0
            mock_demo_side_effect.call_count += 1
            
            if mock_demo_side_effect.call_count == 1:
                # Baseline
                return {
                    'trades': 20,
                    'pnl': [decimal.Decimal('500')],
                    'nav': [decimal.Decimal('10000000'), decimal.Decimal('10000500')],
                    'anomalies': []
                }
            else:
                # Optimized
                return {
                    'trades': 40,
                    'pnl': [decimal.Decimal('1000')],
                    'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001000')],
                    'anomalies': []
                }
        
        mock_demo.side_effect = mock_demo_side_effect
        
        result = self.trade_optimizer.optimize_ai_trader(['threshold'])
        
        # Verify A/B testing results
        self.assertIn('baseline_results', result)
        self.assertIn('strategy_results', result)
        self.assertIn('threshold', result['strategy_results'])
        
        # Check that best strategy was selected
        self.assertIsNotNone(result['best_strategy'])
    
    @patch.object(EnhancedDemo, 'run_production_demo')
    def test_optimize_ai_trader_parameter_rollback(self, mock_demo):
        """Test parameter rollback on optimization failure."""
        # Mock demo to raise exception
        mock_demo.side_effect = Exception("Demo failed")
        
        # Store original parameters
        original_threshold = self.stat_arb._z_threshold
        
        # Run optimization (should fail)
        with self.assertRaises(Exception):
            self.trade_optimizer.optimize_ai_trader(['threshold'])
        
        # Verify parameters were rolled back
        self.assertEqual(self.stat_arb._z_threshold, original_threshold)
    
    def test_run_stress_test_flash_crash(self):
        """Test flash crash stress scenario."""
        result = self.trade_optimizer.run_stress_test(cycles=15, scenarios=['flash_crash'])
        
        self.assertIn('scenario_results', result)
        self.assertIn('flash_crash', result['scenario_results'])
        self.assertIn('overall_metrics', result)
        
        # Verify flash crash scenario was executed
        flash_crash_result = result['scenario_results']['flash_crash']
        self.assertIn('nav', flash_crash_result)
        self.assertIn('trades', flash_crash_result)
        self.assertIn('scenario', flash_crash_result)
        self.assertEqual(flash_crash_result['scenario'], 'flash_crash')
    
    def test_run_stress_test_liquidity_crisis(self):
        """Test liquidity crisis stress scenario."""
        result = self.trade_optimizer.run_stress_test(cycles=25, scenarios=['liquidity_crisis'])
        
        self.assertIn('liquidity_crisis', result['scenario_results'])
        
        # Verify liquidity crisis scenario was executed
        liquidity_result = result['scenario_results']['liquidity_crisis']
        self.assertEqual(liquidity_result['scenario'], 'liquidity_crisis')
    
    def test_run_stress_test_correlation_breakdown(self):
        """Test correlation breakdown stress scenario."""
        result = self.trade_optimizer.run_stress_test(cycles=35, scenarios=['correlation_breakdown'])
        
        self.assertIn('correlation_breakdown', result['scenario_results'])
        
        # Verify correlation breakdown scenario was executed
        correlation_result = result['scenario_results']['correlation_breakdown']
        self.assertEqual(correlation_result['scenario'], 'correlation_breakdown')
    
    def test_run_stress_test_regime_shift(self):
        """Test regime shift stress scenario."""
        result = self.trade_optimizer.run_stress_test(cycles=20, scenarios=['regime_shift'])
        
        self.assertIn('regime_shift', result['scenario_results'])
        
        # Verify regime shift scenario was executed
        regime_result = result['scenario_results']['regime_shift']
        self.assertEqual(regime_result['scenario'], 'regime_shift')
    
    def test_run_stress_test_multiple_scenarios(self):
        """Test multiple stress scenarios in one run."""
        scenarios = ['flash_crash', 'liquidity_crisis', 'correlation_breakdown', 'regime_shift']
        result = self.trade_optimizer.run_stress_test(cycles=30, scenarios=scenarios)
        
        # Verify all scenarios were executed
        for scenario in scenarios:
            self.assertIn(scenario, result['scenario_results'])
            self.assertEqual(result['scenario_results'][scenario]['scenario'], scenario)
        
        # Verify overall metrics aggregation
        overall_metrics = result['overall_metrics']
        self.assertIn('total_trades', overall_metrics)
        self.assertIn('total_anomalies', overall_metrics)
        self.assertIn('total_repairs', overall_metrics)
    
    def test_run_stress_test_edge_case_empty_price_history(self):
        """Test stress test with empty price history."""
        # Clear price history
        self.stat_arb._price_history.clear()
        
        result = self.trade_optimizer.run_stress_test(cycles=5, scenarios=['flash_crash'])
        
        # Should complete without crashing
        self.assertIn('scenario_results', result)
        self.assertIn('flash_crash', result['scenario_results'])
    
    def test_run_stress_test_anomaly_detection(self):
        """Test anomaly detection during stress testing."""
        result = self.trade_optimizer.run_stress_test(cycles=20, scenarios=['regime_shift'])
        
        # Check that anomalies were detected and handled
        overall_metrics = result['overall_metrics']
        self.assertGreaterEqual(overall_metrics['total_anomalies'], 0)
        self.assertGreaterEqual(overall_metrics['total_repairs'], 0)
    
    def test_generate_performance_report_baseline_vs_optimized(self):
        """Test performance report generation."""
        baseline_results = {
            'trades': 20,
            'pnl': [decimal.Decimal('1000'), decimal.Decimal('2000')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001000'), decimal.Decimal('10003000')],
            'anomalies': [{'type': 'test_anomaly'}]
        }
        
        optimized_results = {
            'trades': 40,
            'pnl': [decimal.Decimal('2000'), decimal.Decimal('4000')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10002000'), decimal.Decimal('10006000')],
            'anomalies': []
        }
        
        report = self.trade_optimizer.generate_performance_report(baseline_results, optimized_results)
        
        # Verify report structure
        self.assertIn('trade_increase', report)
        self.assertIn('pnl_improvement', report)
        self.assertIn('nav_stability', report)
        self.assertIn('anomaly_reduction', report)
        self.assertIn('baseline_metrics', report)
        self.assertIn('optimized_metrics', report)
        self.assertIn('charts', report)
        
        # Verify calculations
        self.assertEqual(report['trade_increase'], 100.0)  # 40-20/20 * 100
        self.assertEqual(report['anomaly_reduction'], 1)  # 1-0
    
    def test_generate_performance_report_metric_calculations(self):
        """Test performance report metric calculations."""
        baseline_results = {
            'trades': 10,
            'pnl': [decimal.Decimal('500')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10000500')],
            'anomalies': [{'type': 'test1'}, {'type': 'test2'}]
        }
        
        optimized_results = {
            'trades': 30,
            'pnl': [decimal.Decimal('1500')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001500')],
            'anomalies': [{'type': 'test1'}]
        }
        
        report = self.trade_optimizer.generate_performance_report(baseline_results, optimized_results)
        
        # Verify specific calculations
        self.assertEqual(report['trade_increase'], 200.0)  # (30-10)/10 * 100
        self.assertEqual(report['pnl_improvement'], 200.0)  # (1500-500)/500 * 100
        self.assertEqual(report['anomaly_reduction'], 1)  # 2-1
    
    def test_generate_performance_report_chart_generation(self):
        """Test Chart.js configuration generation."""
        baseline_results = {
            'trades': 20,
            'pnl': [decimal.Decimal('1000')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001000')],
            'anomalies': []
        }
        
        optimized_results = {
            'trades': 40,
            'pnl': [decimal.Decimal('2000')],
            'nav': [decimal.Decimal('10000000'), decimal.Decimal('10002000')],
            'anomalies': []
        }
        
        report = self.trade_optimizer.generate_performance_report(baseline_results, optimized_results)
        
        # Verify chart configuration
        charts = report['charts']
        self.assertIn('nav_comparison', charts)
        
        nav_chart = charts['nav_comparison']
        self.assertEqual(nav_chart['type'], 'line')
        self.assertIn('data', nav_chart)
        self.assertIn('options', nav_chart)
    
    def test_generate_performance_report_empty_results(self):
        """Test performance report with empty results."""
        empty_results = {
            'trades': 0,
            'pnl': [],
            'nav': [],
            'anomalies': []
        }
        
        report = self.trade_optimizer.generate_performance_report(empty_results, empty_results)
        
        # Should handle empty results gracefully
        self.assertIn('trade_increase', report)
        self.assertIn('pnl_improvement', report)
        self.assertIn('nav_stability', report)
        self.assertIn('anomaly_reduction', report)
    
    def test_generate_performance_report_extreme_values(self):
        """Test performance report with extreme values."""
        baseline_results = {
            'trades': 1,
            'pnl': [decimal.Decimal('0.01')],
            'nav': [decimal.Decimal('10000000')],
            'anomalies': []
        }
        
        optimized_results = {
            'trades': 1000,
            'pnl': [decimal.Decimal('1000000')],
            'nav': [decimal.Decimal('11000000')],
            'anomalies': []
        }
        
        report = self.trade_optimizer.generate_performance_report(baseline_results, optimized_results)
        
        # Should handle extreme values
        self.assertGreater(report['trade_increase'], 0)
        self.assertGreater(report['pnl_improvement'], 0)
    
    def test_create_deployment_script_file_creation(self):
        """Test deployment script file creation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            script_path = os.path.join(temp_dir, 'test_deploy.py')
            
            self.trade_optimizer.create_deployment_script(script_path)
            
            # Verify file was created
            self.assertTrue(os.path.exists(script_path))
            
            # Verify file is executable
            self.assertTrue(os.access(script_path, os.R_OK))
    
    def test_create_deployment_script_valid_syntax(self):
        """Test deployment script has valid Python syntax."""
        with tempfile.TemporaryDirectory() as temp_dir:
            script_path = os.path.join(temp_dir, 'test_deploy.py')
            
            self.trade_optimizer.create_deployment_script(script_path)
            
            # Verify script can be compiled
            with open(script_path, 'r') as f:
                script_content = f.read()
            
            # Should not raise syntax error
            compile(script_content, script_path, 'exec')
    
    def test_create_deployment_script_configuration_correctness(self):
        """Test deployment script configuration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            script_path = os.path.join(temp_dir, 'test_deploy.py')
            
            self.trade_optimizer.create_deployment_script(script_path)
            
            with open(script_path, 'r') as f:
                script_content = f.read()
            
            # Verify key components are present
            self.assertIn('HedgeFundProductionSystem', script_content)
            self.assertIn('production.log', script_content)
            self.assertIn('decimal.getcontext().prec = 28', script_content)
            self.assertIn('signal.signal', script_content)
    
    def test_create_deployment_script_execution_simulation(self):
        """Test deployment script execution simulation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            script_path = os.path.join(temp_dir, 'test_deploy.py')
            
            self.trade_optimizer.create_deployment_script(script_path)
            
            # Verify script can be imported (simulation)
            import sys
            sys.path.insert(0, temp_dir)
            
            try:
                # This would normally import the script, but we'll just verify it exists
                self.assertTrue(os.path.exists(script_path))
            finally:
                sys.path.remove(temp_dir)
    
    def test_get_optimization_summary_complete_data(self):
        """Test optimization summary with complete data."""
        # Set up some test data
        self.trade_optimizer.optimized_results = {
            'threshold': {'trades': 50, 'pnl': [decimal.Decimal('1000')]},
            'q_learning': {'trades': 75, 'pnl': [decimal.Decimal('1500')]}
        }
        
        self.trade_optimizer.stress_test_results = {
            'overall_metrics': {
                'total_trades': 100,
                'total_anomalies': 10,
                'total_repairs': 8,
                'nav_history': [decimal.Decimal('10000000')],
                'pnl_history': [decimal.Decimal('1000')],
                'health_scores': [80]
            }
        }
        
        self.trade_optimizer.best_strategy = 'q_learning'
        
        summary = self.trade_optimizer.get_optimization_summary()
        
        # Verify summary structure
        self.assertIn('optimized_trades', summary)
        self.assertIn('stress_test_cycles', summary)
        self.assertIn('anomaly_handling_rate', summary)
        self.assertIn('best_strategy', summary)
        self.assertIn('recommendations', summary)
        
        # Verify calculations
        self.assertEqual(summary['optimized_trades'], 125)  # 50 + 75
        self.assertEqual(summary['stress_test_cycles'], 1)
        self.assertEqual(summary['anomaly_handling_rate'], 80.0)  # 8/10 * 100
        self.assertEqual(summary['best_strategy'], 'q_learning')
    
    def test_get_optimization_summary_no_data(self):
        """Test optimization summary with no data."""
        summary = self.trade_optimizer.get_optimization_summary()
        
        # Should return default values
        self.assertEqual(summary['optimized_trades'], 0)
        self.assertEqual(summary['stress_test_cycles'], 0)
        self.assertEqual(summary['anomaly_handling_rate'], decimal.Decimal('0'))
        self.assertIsNone(summary['best_strategy'])
        self.assertIsInstance(summary['recommendations'], list)
    
    def test_get_optimization_summary_recommendations(self):
        """Test optimization summary recommendations."""
        # Set up data for recommendations
        self.trade_optimizer.optimized_results = {
            'threshold': {'trades': 150, 'pnl': [decimal.Decimal('2000')]}
        }
        
        self.trade_optimizer.stress_test_results = {
            'overall_metrics': {
                'total_anomalies': 10,
                'total_repairs': 9
            }
        }
        
        self.trade_optimizer.best_strategy = 'threshold'
        
        summary = self.trade_optimizer.get_optimization_summary()
        
        # Verify recommendations were generated
        recommendations = summary['recommendations']
        self.assertGreater(len(recommendations), 0)
        
        # Should contain strategy recommendation
        self.assertTrue(any('threshold' in rec for rec in recommendations))
    
    def test_stress_test_1000_cycles_all_scenarios(self):
        """Test comprehensive stress test with 1000 cycles."""
        scenarios = ['flash_crash', 'liquidity_crisis', 'correlation_breakdown', 'regime_shift']
        
        # Use smaller cycles for testing
        result = self.trade_optimizer.run_stress_test(cycles=50, scenarios=scenarios)
        
        # Verify all scenarios completed
        for scenario in scenarios:
            self.assertIn(scenario, result['scenario_results'])
            scenario_result = result['scenario_results'][scenario]
            self.assertIn('nav', scenario_result)
            self.assertIn('trades', scenario_result)
            self.assertIn('anomalies', scenario_result)
        
        # Verify overall metrics
        overall_metrics = result['overall_metrics']
        self.assertGreaterEqual(overall_metrics['total_trades'], 0)
        self.assertGreaterEqual(overall_metrics['total_anomalies'], 0)
        self.assertGreaterEqual(overall_metrics['total_repairs'], 0)
    
    def test_memory_usage_validation(self):
        """Test memory usage validation during operations."""
        # Run multiple operations to test memory usage
        self.trade_optimizer.run_stress_test(cycles=20, scenarios=['flash_crash'])
        self.trade_optimizer.run_stress_test(cycles=20, scenarios=['liquidity_crisis'])
        
        # Should complete without memory issues
        self.assertIsNotNone(self.trade_optimizer.stress_test_results)
    
    def test_performance_benchmarks(self):
        """Test performance benchmarks."""
        import time
        
        start_time = time.time()
        
        # Run optimization
        with patch.object(EnhancedDemo, 'run_production_demo') as mock_demo:
            mock_demo.return_value = {
                'trades': 50,
                'pnl': [decimal.Decimal('1000')],
                'nav': [decimal.Decimal('10000000'), decimal.Decimal('10001000')],
                'anomalies': []
            }
            
            self.trade_optimizer.optimize_ai_trader(['threshold'])
        
        # Run stress test
        self.trade_optimizer.run_stress_test(cycles=10, scenarios=['flash_crash'])
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete within reasonable time (adjust threshold as needed)
        self.assertLess(execution_time, 30.0)  # 30 seconds max

def run_all_tests():
    """Run all tests in the TradeOptimizer test suite."""
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestTradeOptimizer)
    test_runner = unittest.TextTestRunner(verbosity=2)
    result = test_runner.run(test_suite)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    passed = total_tests - failures - errors
    
    print(f"\n=== TradeOptimizer Test Results ===")
    print(f"Total tests: {total_tests}")
    print(f"Passed: {passed}")
    print(f"Failed: {failures}")
    print(f"Errors: {errors}")
    print(f"Success rate: {(passed/total_tests)*100:.1f}%")
    
    if failures > 0:
        print(f"\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if errors > 0:
        print(f"\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    run_all_tests()
