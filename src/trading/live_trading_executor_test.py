"""
Live Trading Execution and Feedback Loop Test Suite

Comprehensive test suite for the LiveTradingExecutor module covering all
functionality including parameter adjustment, live trading simulation,
post-trade reporting, deployment checklist, and stress testing.

Test Coverage:
- Initialization and module validation
- Parameter adjustment with weighted averaging
- Ornstein-Uhlenbeck simulation
- Post-trade report generation
- Deployment checklist creation
- Execution summary and recommendations
- Stress testing and edge cases

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import unittest
import decimal
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from collections import deque

from src.trading.live_trading_executor import LiveTradingExecutor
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

class TestLiveTradingExecutor(unittest.TestCase):
    """Test suite for LiveTradingExecutor class."""
    
    def setUp(self):
        """Set up test fixtures with mocked modules."""
        # Create mock modules
        self.bank = Mock(spec=Bank)
        self.portfolio = Mock(spec=PortfolioManager)
        self.stat_arb = Mock(spec=StatArbTrader)
        self.ai_trader = Mock(spec=AITrader)
        self.risk_dashboard = Mock(spec=RiskDashboard)
        self.performance_report = Mock(spec=PerformanceReport)
        self.optimizer = Mock(spec=PortfolioOptimizer)
        self.monitor = Mock(spec=Monitor)
        self.repair_engine = Mock(spec=RepairEngine)
        self.enhanced_demo = Mock(spec=EnhancedDemo)
        self.trade_optimizer = Mock(spec=TradeOptimizer)
        self.optimization_dashboard = Mock(spec=OptimizationDashboard)
        
        # Configure mock return values
        self.ai_trader.get_trading_summary.return_value = {
            'total_trades': 5,
            'total_pnl': decimal.Decimal('1000.00')
        }
        self.portfolio.get_portfolio_value.return_value = decimal.Decimal('1000000.00')
        self.monitor.log_system_metrics.return_value = {
            'portfolio_nav': decimal.Decimal('1000000.00'),
            'total_trades': 5
        }
        self.optimization_dashboard.predict_anomalies.return_value = []
        self.repair_engine.analyze_anomalies.return_value = {}
        self.repair_engine.confirm_repairs.return_value = 0
        
        # Create executor instance
        self.executor = LiveTradingExecutor(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine, self.enhanced_demo,
            self.trade_optimizer, self.optimization_dashboard
        )
    
    def test_initialization_success(self):
        """Test successful initialization with valid modules."""
        self.assertIsNotNone(self.executor)
        self.assertEqual(len(self.executor._historical_data), 0)
        self.assertIsNone(self.executor._simulation_results)
        self.assertEqual(len(self.executor._parameter_history), 0)
        self.assertEqual(len(self.executor._adjustment_cache), 0)
    
    def test_initialization_invalid_modules(self):
        """Test initialization with invalid modules."""
        with self.assertRaises(ValueError):
            LiveTradingExecutor(
                None, self.portfolio, self.stat_arb, self.ai_trader,
                self.risk_dashboard, self.performance_report, self.optimizer,
                self.monitor, self.repair_engine, self.enhanced_demo,
                self.trade_optimizer, self.optimization_dashboard
            )
    
    def test_initialization_state_tracking(self):
        """Test state tracking initialization."""
        self.assertIsInstance(self.executor._historical_data, deque)
        self.assertEqual(self.executor._historical_data.maxlen, 1000)
        self.assertEqual(self.executor._total_trades, 0)
        self.assertEqual(self.executor._total_anomalies, 0)
        self.assertEqual(self.executor._total_repairs, 0)
    
    def test_adjust_trading_parameters_weighted_averaging(self):
        """Test parameter adjustment with weighted averaging."""
        performance_metrics = {
            'volatility': decimal.Decimal('0.2'),
            'trade_success_rate': decimal.Decimal('0.4'),
            'pnl': decimal.Decimal('500.00')
        }
        historical_data = {
            'nav': [decimal.Decimal('1000000.00'), decimal.Decimal('1000500.00')],
            'pnl': [decimal.Decimal('0.00'), decimal.Decimal('500.00')],
            'trades': [0, 1]
        }
        
        result = self.executor.adjust_trading_parameters(performance_metrics, historical_data)
        
        self.assertIn('parameters', result)
        self.assertIn('adjustment_reason', result)
        self.assertIn('weighted_score', result)
        self.assertIn('real_time_score', result)
        self.assertIn('historical_score', result)
        self.assertEqual(len(self.executor._parameter_history), 1)
    
    def test_adjust_trading_parameters_real_time_only(self):
        """Test parameter adjustment with real-time metrics only."""
        performance_metrics = {
            'volatility': decimal.Decimal('0.1'),
            'trade_success_rate': decimal.Decimal('0.8'),
            'pnl': decimal.Decimal('2000.00')
        }
        historical_data = {}
        
        result = self.executor.adjust_trading_parameters(performance_metrics, historical_data)
        
        self.assertIn('parameters', result)
        self.assertIn('adjustment_reason', result)
        self.assertGreater(result['weighted_score'], decimal.Decimal('0'))
    
    def test_adjust_trading_parameters_historical_only(self):
        """Test parameter adjustment with historical data only."""
        performance_metrics = {
            'volatility': decimal.Decimal('0.2'),
            'trade_success_rate': decimal.Decimal('0.5'),
            'pnl': decimal.Decimal('0.00')
        }
        historical_data = {
            'nav': [decimal.Decimal('1000000.00'), decimal.Decimal('1001000.00')],
            'pnl': [decimal.Decimal('0.00'), decimal.Decimal('1000.00')],
            'trades': [0, 2]
        }
        
        result = self.executor.adjust_trading_parameters(performance_metrics, historical_data)
        
        self.assertIn('parameters', result)
        self.assertIn('adjustment_reason', result)
        self.assertIn('historical_score', result)
    
    def test_adjust_trading_parameters_edge_cases(self):
        """Test parameter adjustment with edge case values."""
        # Test with zero values
        performance_metrics = {
            'volatility': decimal.Decimal('0.0'),
            'trade_success_rate': decimal.Decimal('0.0'),
            'pnl': decimal.Decimal('0.00')
        }
        historical_data = {}
        
        result = self.executor.adjust_trading_parameters(performance_metrics, historical_data)
        self.assertIn('parameters', result)
    
    def test_adjust_trading_parameters_negative_pnl(self):
        """Test parameter adjustment with negative P&L."""
        performance_metrics = {
            'volatility': decimal.Decimal('0.2'),
            'trade_success_rate': decimal.Decimal('0.3'),
            'pnl': decimal.Decimal('-1000.00')
        }
        historical_data = {}
        
        result = self.executor.adjust_trading_parameters(performance_metrics, historical_data)
        
        self.assertIn('parameters', result)
        self.assertIn('adjustment_reason', result)
        self.assertIn('Negative P&L', result['adjustment_reason'])
    
    def test_adjust_trading_parameters_high_volatility(self):
        """Test parameter adjustment with high volatility."""
        performance_metrics = {
            'volatility': decimal.Decimal('0.3'),
            'trade_success_rate': decimal.Decimal('0.5'),
            'pnl': decimal.Decimal('1000.00')
        }
        historical_data = {}
        
        result = self.executor.adjust_trading_parameters(performance_metrics, historical_data)
        
        self.assertIn('parameters', result)
        self.assertIn('adjustment_reason', result)
        self.assertIn('High volatility', result['adjustment_reason'])
    
    def test_simulate_live_trading_ornstein_uhlenbeck_execution(self):
        """Test live trading simulation with Ornstein-Uhlenbeck process."""
        result = self.executor.simulate_live_trading(
            cycles=5,
            volatility=decimal.Decimal('0.2'),
            mean=decimal.Decimal('150.00'),
            theta=decimal.Decimal('0.1'),
            sigma=decimal.Decimal('0.2')
        )
        
        self.assertIn('nav', result)
        self.assertIn('pnl', result)
        self.assertIn('trades', result)
        self.assertIn('anomalies', result)
        self.assertIn('repairs', result)
        self.assertIn('execution_time', result)
        self.assertEqual(len(result['nav']), 5)
        self.assertEqual(len(result['pnl']), 5)
    
    def test_simulate_live_trading_anomaly_detection(self):
        """Test live trading simulation with anomaly detection."""
        # Configure mocks for anomaly detection
        self.optimization_dashboard.predict_anomalies.return_value = [
            {'type': 'high_var', 'severity': 'medium'}
        ]
        self.repair_engine.analyze_anomalies.return_value = {'repairs': 1}
        self.repair_engine.confirm_repairs.return_value = 1
        
        result = self.executor.simulate_live_trading(cycles=3)
        
        self.assertGreaterEqual(len(result['anomalies']), 1)
        self.assertGreaterEqual(result['repairs'], 1)
    
    def test_simulate_live_trading_trade_execution(self):
        """Test live trading simulation with trade execution."""
        # Configure AI trader to return different trade counts
        trade_counts = [0, 1, 2, 3, 4, 4, 4, 4, 4, 4]  # Provide enough values for 5 cycles
        self.ai_trader.get_trading_summary.side_effect = [
            {'total_trades': count, 'total_pnl': decimal.Decimal('100.00')}
            for count in trade_counts
        ]
        
        result = self.executor.simulate_live_trading(cycles=5)
        
        self.assertEqual(result['trades'], 4)  # Final trade count
        self.assertEqual(len(result['nav']), 5)
    
    def test_simulate_live_trading_zero_trades(self):
        """Test live trading simulation with zero trades."""
        self.ai_trader.get_trading_summary.return_value = {
            'total_trades': 0,
            'total_pnl': decimal.Decimal('0.00')
        }
        
        result = self.executor.simulate_live_trading(cycles=3)
        
        self.assertEqual(result['trades'], 0)
        self.assertEqual(len(result['nav']), 3)
    
    def test_simulate_live_trading_extreme_volatility(self):
        """Test live trading simulation with extreme volatility."""
        result = self.executor.simulate_live_trading(
            cycles=3,
            volatility=decimal.Decimal('0.5'),
            sigma=decimal.Decimal('0.5')
        )
        
        self.assertIn('nav', result)
        self.assertIn('pnl', result)
        self.assertEqual(len(result['nav']), 3)
    
    def test_simulate_live_trading_repair_integration(self):
        """Test live trading simulation with repair engine integration."""
        # Configure repair engine
        self.optimization_dashboard.predict_anomalies.return_value = [
            {'type': 'nav_mismatch', 'severity': 'high'}
        ]
        self.repair_engine.analyze_anomalies.return_value = {
            'repairs': [{'type': 'fix_nav', 'impact': 'high'}]
        }
        self.repair_engine.confirm_repairs.return_value = 1
        
        result = self.executor.simulate_live_trading(cycles=2)
        
        self.assertGreaterEqual(len(result['anomalies']), 1)
        self.assertGreaterEqual(result['repairs'], 1)
    
    def test_generate_post_trade_report_metrics_calculation(self):
        """Test post-trade report metrics calculation."""
        simulation_results = {
            'nav': [decimal.Decimal('1000000.00'), decimal.Decimal('1001000.00')],
            'pnl': [decimal.Decimal('0.00'), decimal.Decimal('1000.00')],
            'trades': 2,
            'anomalies': [{'type': 'test'}],
            'repairs': 1,
            'cycles': 2
        }
        
        result = self.executor.generate_post_trade_report(simulation_results)
        
        self.assertIn('success_rate', result)
        self.assertIn('pnl_summary', result)
        self.assertIn('anomaly_impact', result)
        self.assertIn('charts', result)
        self.assertIn('metrics', result)
        self.assertEqual(result['success_rate'], decimal.Decimal('1.0'))
        self.assertEqual(result['pnl_summary'], decimal.Decimal('1000.00'))
    
    def test_generate_post_trade_report_five_charts(self):
        """Test post-trade report with 5 Chart.js charts."""
        simulation_results = {
            'nav': [decimal.Decimal('1000000.00'), decimal.Decimal('1001000.00')],
            'pnl': [decimal.Decimal('0.00'), decimal.Decimal('1000.00')],
            'trades': 1,
            'anomalies': [],
            'repairs': 0,
            'cycles': 2
        }
        
        result = self.executor.generate_post_trade_report(simulation_results)
        
        charts = result['charts']
        self.assertIn('nav_chart', charts)
        self.assertIn('pnl_chart', charts)
        self.assertIn('trades_chart', charts)
        self.assertIn('anomalies_chart', charts)
        self.assertIn('parameters_chart', charts)
        
        # Verify chart structure
        for chart_name, chart_config in charts.items():
            self.assertIn('type', chart_config)
            self.assertIn('data', chart_config)
            self.assertIn('options', chart_config)
    
    def test_generate_post_trade_report_empty_data(self):
        """Test post-trade report with empty simulation data."""
        simulation_results = {
            'nav': [],
            'pnl': [],
            'trades': 0,
            'anomalies': [],
            'repairs': 0,
            'cycles': 0
        }
        
        result = self.executor.generate_post_trade_report(simulation_results)
        
        self.assertEqual(result['success_rate'], decimal.Decimal('0'))
        self.assertEqual(result['pnl_summary'], decimal.Decimal('0'))
        self.assertEqual(result['anomaly_impact'], decimal.Decimal('0'))
    
    def test_generate_post_trade_report_large_dataset(self):
        """Test post-trade report with large dataset."""
        # Create large dataset
        nav_data = [decimal.Decimal('1000000.00') + decimal.Decimal(str(i * 100)) for i in range(100)]
        pnl_data = [decimal.Decimal(str(i * 10)) for i in range(100)]
        
        simulation_results = {
            'nav': nav_data,
            'pnl': pnl_data,
            'trades': 50,
            'anomalies': [{'type': 'test'} for _ in range(10)],
            'repairs': 5,
            'cycles': 100
        }
        
        result = self.executor.generate_post_trade_report(simulation_results)
        
        self.assertEqual(result['success_rate'], decimal.Decimal('0.5'))
        self.assertEqual(len(result['charts']['nav_chart']['data']['datasets'][0]['data']), 100)
    
    def test_generate_post_trade_report_chart_structure_validation(self):
        """Test post-trade report chart structure validation."""
        simulation_results = {
            'nav': [decimal.Decimal('1000000.00'), decimal.Decimal('1001000.00')],
            'pnl': [decimal.Decimal('0.00'), decimal.Decimal('1000.00')],
            'trades': 1,
            'anomalies': [],
            'repairs': 0,
            'cycles': 2
        }
        
        result = self.executor.generate_post_trade_report(simulation_results)
        
        charts = result['charts']
        for chart_name, chart_config in charts.items():
            # Verify required Chart.js structure
            self.assertIn('type', chart_config)
            self.assertIn('data', chart_config)
            self.assertIn('options', chart_config)
            self.assertIn('datasets', chart_config['data'])
            self.assertIn('labels', chart_config['data'])
    
    def test_create_deployment_checklist_technical_section(self):
        """Test deployment checklist technical section."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            filename = f.name
        
        try:
            self.executor.create_deployment_checklist(filename)
            
            with open(filename, 'r') as f:
                content = f.read()
            
            self.assertIn('Technical Checklist', content)
            self.assertIn('Module Initialization', content)
            self.assertIn('System Integration', content)
            self.assertIn('Verify Bank module initialized', content)
            self.assertIn('Verify PortfolioManager initialized', content)
            
        finally:
            os.unlink(filename)
    
    def test_create_deployment_checklist_operational_section(self):
        """Test deployment checklist operational section."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            filename = f.name
        
        try:
            self.executor.create_deployment_checklist(filename)
            
            with open(filename, 'r') as f:
                content = f.read()
            
            self.assertIn('Operational Checklist', content)
            self.assertIn('Stakeholder Approval', content)
            self.assertIn('Risk Management', content)
            self.assertIn('Compliance & Monitoring', content)
            self.assertIn('Post-Deployment', content)
            
        finally:
            os.unlink(filename)
    
    def test_create_deployment_checklist_file_write(self):
        """Test deployment checklist file write functionality."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            filename = f.name
        
        try:
            self.executor.create_deployment_checklist(filename)
            
            # Verify file exists and has content
            self.assertTrue(os.path.exists(filename))
            with open(filename, 'r') as f:
                content = f.read()
            self.assertGreater(len(content), 1000)  # Substantial content
            
        finally:
            os.unlink(filename)
    
    def test_create_deployment_checklist_invalid_filename(self):
        """Test deployment checklist with invalid filename."""
        with self.assertRaises(ValueError):
            self.executor.create_deployment_checklist("")
        
        with self.assertRaises(ValueError):
            self.executor.create_deployment_checklist(None)
    
    def test_get_execution_summary_full_report(self):
        """Test execution summary with full data."""
        # Add historical data
        self.executor._historical_data.append({
            'timestamp': '2025-01-01T00:00:00',
            'nav': [decimal.Decimal('1000000.00'), decimal.Decimal('1001000.00')],
            'pnl': [decimal.Decimal('0.00'), decimal.Decimal('1000.00')],
            'trades': 2,
            'anomalies': 1,
            'repairs': 1,
            'cycles': 2,
            'execution_time': 1.0
        })
        
        # Add parameter history
        self.executor._parameter_history.append({
            'timestamp': '2025-01-01T00:00:00',
            'adjustments': {'epsilon': 0.4},
            'weighted_score': 0.6
        })
        
        result = self.executor.get_execution_summary()
        
        self.assertIn('total_trades', result)
        self.assertIn('success_rate', result)
        self.assertIn('anomalies_handled', result)
        self.assertIn('avg_pnl', result)
        self.assertIn('recommendations', result)
        self.assertIn('total_simulations', result)
        self.assertIn('parameter_adjustments', result)
    
    def test_get_execution_summary_no_data(self):
        """Test execution summary with no historical data."""
        result = self.executor.get_execution_summary()
        
        self.assertEqual(result['total_trades'], 0)
        self.assertEqual(result['success_rate'], decimal.Decimal('0'))
        self.assertEqual(result['anomalies_handled'], decimal.Decimal('0'))
        self.assertEqual(result['avg_pnl'], decimal.Decimal('0'))
        self.assertEqual(result['total_simulations'], 0)
    
    def test_get_execution_summary_recommendations(self):
        """Test execution summary recommendation generation."""
        # Add data that should trigger recommendations
        self.executor._historical_data.append({
            'timestamp': '2025-01-01T00:00:00',
            'nav': [decimal.Decimal('1000000.00')],
            'pnl': [decimal.Decimal('-1000.00')],
            'trades': 0,
            'anomalies': 10,
            'repairs': 2,
            'cycles': 10,
            'execution_time': 1.0
        })
        
        result = self.executor.get_execution_summary()
        
        self.assertIn('recommendations', result)
        self.assertIsInstance(result['recommendations'], list)
        self.assertGreater(len(result['recommendations']), 0)
    
    def test_get_execution_summary_aggregation_accuracy(self):
        """Test execution summary aggregation accuracy."""
        # Add multiple historical entries
        for i in range(3):
            self.executor._historical_data.append({
                'timestamp': f'2025-01-0{i+1}T00:00:00',
                'nav': [decimal.Decimal('1000000.00')],
                'pnl': [decimal.Decimal('1000.00')],
                'trades': i + 1,
                'anomalies': i,
                'repairs': i,
                'cycles': 1,
                'execution_time': 1.0
            })
        
        result = self.executor.get_execution_summary()
        
        self.assertEqual(result['total_simulations'], 3)
        self.assertEqual(result['total_trades'], 6)  # 1+2+3
        self.assertEqual(result['total_anomalies'], 3)  # 0+1+2
        self.assertEqual(result['total_repairs'], 3)  # 0+1+2
    
    def test_stress_test_1000_cycles(self):
        """Test stress test with 1000 cycles."""
        result = self.executor.simulate_live_trading(cycles=1000)
        
        self.assertEqual(len(result['nav']), 1000)
        self.assertEqual(len(result['pnl']), 1000)
        self.assertGreater(result['execution_time'], 0)
    
    def test_stress_test_high_volatility(self):
        """Test stress test with high volatility."""
        result = self.executor.simulate_live_trading(
            cycles=100,
            volatility=decimal.Decimal('0.5'),
            sigma=decimal.Decimal('0.5')
        )
        
        self.assertEqual(len(result['nav']), 100)
        self.assertEqual(len(result['pnl']), 100)
    
    def test_stress_test_concurrent_simulations(self):
        """Test concurrent simulation handling."""
        # Run multiple simulations
        results = []
        for i in range(3):
            result = self.executor.simulate_live_trading(cycles=10)
            results.append(result)
        
        # Verify all simulations completed
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertEqual(len(result['nav']), 10)
            self.assertEqual(len(result['pnl']), 10)
    
    def test_stress_test_memory_usage(self):
        """Test memory usage validation during operations."""
        # Run simulation that should trigger memory management
        result = self.executor.simulate_live_trading(cycles=100)
        
        # Verify historical data is limited
        self.assertLessEqual(len(self.executor._historical_data), 1000)
        
        # Verify cache doesn't grow unbounded
        self.assertLessEqual(len(self.executor._adjustment_cache), 1000)
    
    def test_ornstein_uhlenbeck_step_calculation(self):
        """Test Ornstein-Uhlenbeck step calculation."""
        current_price = decimal.Decimal('150.00')
        mean = decimal.Decimal('150.00')
        theta = decimal.Decimal('0.1')
        sigma = decimal.Decimal('0.2')
        dt = decimal.Decimal('0.01')
        
        next_price = self.executor._ornstein_uhlenbeck_step(
            current_price, mean, theta, sigma, dt
        )
        
        self.assertIsInstance(next_price, decimal.Decimal)
        self.assertGreater(next_price, decimal.Decimal('0'))
    
    def test_calculate_weighted_score_functionality(self):
        """Test weighted score calculation functionality."""
        real_time_metrics = {
            'volatility': decimal.Decimal('0.2'),
            'trade_success_rate': decimal.Decimal('0.6'),
            'pnl': decimal.Decimal('1000.00')
        }
        historical_data = {
            'nav': [decimal.Decimal('1000000.00'), decimal.Decimal('1001000.00')],
            'pnl': [decimal.Decimal('0.00'), decimal.Decimal('1000.00')],
            'trades': [0, 1]
        }
        
        score = self.executor._calculate_weighted_score(real_time_metrics, historical_data)
        
        self.assertIsInstance(score, decimal.Decimal)
        self.assertGreaterEqual(score, decimal.Decimal('-1'))
        self.assertLessEqual(score, decimal.Decimal('1'))
    
    def test_generate_chart_config_structure(self):
        """Test chart configuration structure."""
        data = [1.0, 2.0, 3.0]
        labels = ['A', 'B', 'C']
        title = 'Test Chart'
        
        config = self.executor._generate_chart_config('line', data, labels, title)
        
        self.assertIn('type', config)
        self.assertIn('data', config)
        self.assertIn('options', config)
        self.assertEqual(config['type'], 'line')
        self.assertEqual(config['data']['labels'], labels)
        self.assertEqual(config['data']['datasets'][0]['data'], data)
    
    def test_calculate_volatility_functionality(self):
        """Test volatility calculation functionality."""
        prices = [
            decimal.Decimal('100.00'),
            decimal.Decimal('101.00'),
            decimal.Decimal('99.00'),
            decimal.Decimal('102.00')
        ]
        
        volatility = self.executor._calculate_volatility(prices)
        
        self.assertIsInstance(volatility, decimal.Decimal)
        self.assertGreaterEqual(volatility, decimal.Decimal('0'))
    
    def test_error_handling_invalid_inputs(self):
        """Test error handling for invalid inputs."""
        # Test adjust_trading_parameters with invalid inputs
        with self.assertRaises(ValueError):
            self.executor.adjust_trading_parameters({}, {})
        
        # Test simulate_live_trading with invalid parameters
        with self.assertRaises(ValueError):
            self.executor.simulate_live_trading(cycles=0)
        
        # Test generate_post_trade_report with invalid data
        with self.assertRaises(ValueError):
            self.executor.generate_post_trade_report({})
    
    def test_error_handling_runtime_errors(self):
        """Test error handling for runtime errors."""
        # Mock a method to raise an exception
        self.ai_trader.update_state.side_effect = Exception("Test error")
        
        with self.assertRaises(RuntimeError):
            self.executor.simulate_live_trading(cycles=1)

def run_all_tests():
    """Run all tests in the LiveTradingExecutor test suite."""
    print("🧪 Running Live Trading Executor Test Suite")
    print("=" * 50)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestLiveTradingExecutor)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print(f"   Tests run: {result.testsRun}")
    print(f"   Failures: {len(result.failures)}")
    print(f"   Errors: {len(result.errors)}")
    print(f"   Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\n❌ Failures:")
        for test, traceback in result.failures:
            print(f"   {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print("\n💥 Errors:")
        for test, traceback in result.errors:
            print(f"   {test}: {traceback.split('Exception:')[-1].strip()}")
    
    if result.wasSuccessful():
        print("\n✅ All tests passed!")
        print("🎉 Live Trading Executor is ready for production.")
    else:
        print(f"\n❌ {len(result.failures) + len(result.errors)} test(s) failed")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    run_all_tests()
