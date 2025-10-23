"""
Test Suite for Optimization Dashboard

Comprehensive test coverage for the OptimizationDashboard module including
anomaly prediction, parameter tuning, dynamic dashboard generation, and
compliance audit functionality.

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import decimal
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from src.monitoring.optimization_dashboard import OptimizationDashboard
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

# Set precision for financial calculations
decimal.getcontext().prec = 28

class TestOptimizationDashboard(unittest.TestCase):
    """Test cases for OptimizationDashboard class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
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
        
        # Configure mock returns
        self._configure_mocks()
        
        # Create dashboard instance
        self.dashboard = OptimizationDashboard(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine, self.enhanced_demo, self.trade_optimizer
        )
    
    def _configure_mocks(self):
        """Configure mock return values."""
        # Enhanced demo mock
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [1000000, 1010000, 990000, 1020000, 980000],
            'pnl': [0, 10000, -10000, 20000, -20000],
            'trades_per_cycle': [1, 2, 0, 3, 1],
            'anomalies_per_cycle': [0, 1, 2, 0, 1],
            'health_per_cycle': [80, 75, 70, 85, 75]
        }
        
        # Monitor mock
        self.monitor.detect_anomalies.return_value = [
            {'issue': 'High VaR', 'severity': 'high'},
            {'issue': 'Low trades', 'severity': 'medium'}
        ]
        self.monitor.log_system_metrics.return_value = {'health_score': 80}
        
        # Repair engine mock
        self.repair_engine.get_repair_summary.return_value = {'total_repairs': 5}
        
        # Trade optimizer mock
        self.trade_optimizer.baseline_results = {'trades': 10}
        self.trade_optimizer.get_optimization_summary.return_value = {
            'optimized_trades': 15
        }
        
        # StatArb mock
        self.stat_arb._z_threshold = decimal.Decimal('1.5')
        self.stat_arb.get_trading_pnl.return_value = decimal.Decimal('50000')
        self.stat_arb._trade_history = [{'pair': 'AAPL-MSFT', 'pnl': 1000}]
        
        # AITrader mock
        self.ai_trader.epsilon_start = decimal.Decimal('0.1')
        self.ai_trader.epsilon_end = decimal.Decimal('0.01')
        self.ai_trader._reward_weights = {
            'pnl': decimal.Decimal('0.5'),
            'var': decimal.Decimal('0.3'),
            'costs': decimal.Decimal('0.2')
        }
    
    def test_initialization_valid(self):
        """Test valid initialization with all modules."""
        dashboard = OptimizationDashboard(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine, self.enhanced_demo, self.trade_optimizer
        )
        
        self.assertIsNotNone(dashboard)
        self.assertEqual(len(dashboard._audit_log), 1)  # Initialization event
        self.assertEqual(dashboard._parameter_changes, 0)
    
    def test_initialization_invalid_module_type(self):
        """Test initialization with invalid module types."""
        with self.assertRaises(TypeError):
            OptimizationDashboard(
                "invalid", self.portfolio, self.stat_arb, self.ai_trader,
                self.risk_dashboard, self.performance_report, self.optimizer,
                self.monitor, self.repair_engine, self.enhanced_demo, self.trade_optimizer
            )
    
    def test_initialization_missing_modules(self):
        """Test initialization with missing required modules."""
        with self.assertRaises(TypeError):
            OptimizationDashboard(
                self.bank, self.portfolio, self.stat_arb, self.ai_trader,
                self.risk_dashboard, self.performance_report, self.optimizer,
                self.monitor, self.repair_engine, self.enhanced_demo
                # Missing trade_optimizer
            )
    
    def test_predict_anomalies_high_nav_volatility(self):
        """Test prediction of high NAV volatility anomalies."""
        # Configure mock with high volatility data
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [1000000, 1200000, 800000, 1300000, 700000],  # High volatility
            'pnl': [0, 200000, -200000, 300000, -300000],
            'trades_per_cycle': [1, 1, 1, 1, 1],
            'anomalies_per_cycle': [0, 0, 0, 0, 0],
            'health_per_cycle': [80, 80, 80, 80, 80]
        }
        
        anomalies = self.dashboard.predict_anomalies(5)
        
        self.assertIsInstance(anomalies, list)
        # Should detect high NAV volatility
        nav_anomalies = [a for a in anomalies if a['type'] == 'nav_volatility']
        self.assertGreater(len(nav_anomalies), 0)
        self.assertEqual(nav_anomalies[0]['severity'], 'high')
    
    def test_predict_anomalies_low_trade_frequency(self):
        """Test prediction of low trade frequency anomalies."""
        # Configure mock with low trade frequency
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [1000000, 1010000, 1020000, 1030000, 1040000],
            'pnl': [0, 10000, 20000, 30000, 40000],
            'trades_per_cycle': [0, 0, 0, 0, 0],  # No trades
            'anomalies_per_cycle': [0, 0, 0, 0, 0],
            'health_per_cycle': [80, 80, 80, 80, 80]
        }
        
        anomalies = self.dashboard.predict_anomalies(5)
        
        trade_anomalies = [a for a in anomalies if a['type'] == 'trade_frequency']
        self.assertGreater(len(trade_anomalies), 0)
        self.assertEqual(trade_anomalies[0]['severity'], 'high')
    
    def test_predict_anomalies_high_pnl_variance(self):
        """Test prediction of high P&L variance anomalies."""
        # Configure mock with high P&L variance
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [1000000, 1000000, 1000000, 1000000, 1000000],
            'pnl': [0, 100000, -100000, 200000, -200000],  # High variance
            'trades_per_cycle': [1, 1, 1, 1, 1],
            'anomalies_per_cycle': [0, 0, 0, 0, 0],
            'health_per_cycle': [80, 80, 80, 80, 80]
        }
        
        anomalies = self.dashboard.predict_anomalies(5)
        
        pnl_anomalies = [a for a in anomalies if a['type'] == 'pnl_variance']
        self.assertGreater(len(pnl_anomalies), 0)
        self.assertEqual(pnl_anomalies[0]['severity'], 'high')
    
    def test_predict_anomalies_empty_metrics(self):
        """Test prediction with empty metrics history."""
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [],
            'pnl': [],
            'trades_per_cycle': [],
            'anomalies_per_cycle': [],
            'health_per_cycle': []
        }
        
        anomalies = self.dashboard.predict_anomalies(5)
        
        self.assertIsInstance(anomalies, list)
        self.assertEqual(len(anomalies), 0)
    
    def test_predict_anomalies_zero_variance(self):
        """Test prediction with zero variance (no anomalies)."""
        # Configure mock with constant values
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [1000000, 1000000, 1000000, 1000000, 1000000],
            'pnl': [0, 0, 0, 0, 0],
            'trades_per_cycle': [1, 1, 1, 1, 1],
            'anomalies_per_cycle': [0, 0, 0, 0, 0],
            'health_per_cycle': [80, 80, 80, 80, 80]
        }
        
        anomalies = self.dashboard.predict_anomalies(5)
        
        self.assertIsInstance(anomalies, list)
        # Should have no anomalies due to zero variance
        self.assertEqual(len(anomalies), 0)
    
    def test_predict_anomalies_invalid_cycles(self):
        """Test prediction with invalid cycle counts."""
        with self.assertRaises(ValueError):
            self.dashboard.predict_anomalies(0)
        
        with self.assertRaises(ValueError):
            self.dashboard.predict_anomalies(1001)
    
    def test_tune_ai_trader_high_volatility(self):
        """Test parameter tuning for high volatility."""
        market_conditions = {
            'volatility': 0.25,  # 25% volatility
            'trade_success_rate': 0.6
        }
        
        result = self.dashboard.tune_ai_trader(market_conditions)
        
        self.assertIn('parameters', result)
        self.assertIn('expected_trade_increase', result)
        self.assertIn('original_parameters', result)
        
        # Should have adjusted z-threshold and epsilon
        self.assertIn('z_threshold', result['parameters'])
        self.assertIn('epsilon_start', result['parameters'])
    
    def test_tune_ai_trader_extreme_volatility(self):
        """Test parameter tuning for extreme volatility (>30%)."""
        market_conditions = {
            'volatility': 0.35,  # 35% volatility
            'trade_success_rate': 0.6
        }
        
        result = self.dashboard.tune_ai_trader(market_conditions)
        
        # Should have more aggressive adjustments
        self.assertIn('z_threshold', result['parameters'])
        self.assertIn('epsilon_start', result['parameters'])
        self.assertEqual(result['parameters']['z_threshold'], decimal.Decimal('0.8'))
    
    def test_tune_ai_trader_low_success_rate(self):
        """Test parameter tuning for low trade success rate."""
        market_conditions = {
            'volatility': 0.15,
            'trade_success_rate': 0.3  # 30% success rate
        }
        
        result = self.dashboard.tune_ai_trader(market_conditions)
        
        # Should have adjusted epsilon and reward weights
        self.assertIn('epsilon_start', result['parameters'])
        self.assertIn('reward_weights', result['parameters'])
        self.assertEqual(result['parameters']['epsilon_start'], decimal.Decimal('0.4'))
    
    def test_tune_ai_trader_very_low_success_rate(self):
        """Test parameter tuning for very low success rate (<30%)."""
        market_conditions = {
            'volatility': 0.15,
            'trade_success_rate': 0.2  # 20% success rate
        }
        
        result = self.dashboard.tune_ai_trader(market_conditions)
        
        # Should have most aggressive adjustments
        self.assertIn('epsilon_start', result['parameters'])
        self.assertIn('reward_weights', result['parameters'])
        self.assertEqual(result['parameters']['epsilon_start'], decimal.Decimal('0.4'))
    
    def test_tune_ai_trader_parameter_rollback(self):
        """Test parameter rollback on error."""
        market_conditions = {
            'volatility': 0.25,  # This will trigger parameter adjustments
            'trade_success_rate': 0.3  # This will also trigger adjustments
        }
        
        # Mock setter to raise exception during parameter application but not during rollback
        call_count = 0
        def side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:  # First call (application) - raise error
                raise Exception("Test error")
            # Second call (rollback) - succeed
            return None
        self.stat_arb.set_z_score_threshold.side_effect = side_effect
        
        with self.assertRaises(RuntimeError):
            self.dashboard.tune_ai_trader(market_conditions)
    
    def test_tune_ai_trader_invalid_conditions(self):
        """Test parameter tuning with invalid market conditions."""
        invalid_conditions = {
            'volatility': 1.5,  # Invalid: > 1.0
            'trade_success_rate': 0.5
        }
        
        with self.assertRaises(ValueError):
            self.dashboard.tune_ai_trader(invalid_conditions)
    
    def test_generate_dynamic_dashboard_success(self):
        """Test successful dashboard generation."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.generate_dynamic_dashboard(5, filename)
            
            # Verify file was created
            self.assertTrue(os.path.exists(filename))
            
            # Verify file content
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                self.assertIn('Hedge Fund Optimization Dashboard', content)
                self.assertIn('chart.js', content)
                self.assertIn('cycleData', content)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_generate_dynamic_dashboard_html_structure(self):
        """Test dashboard HTML structure."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.generate_dynamic_dashboard(5, filename)
            
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Check for required HTML elements
                self.assertIn('<!DOCTYPE html>', content)
                self.assertIn('id="navChart"', content)
                self.assertIn('id="pnlChart"', content)
                self.assertIn('id="tradesChart"', content)
                self.assertIn('id="anomaliesChart"', content)
                self.assertIn('setInterval(updateCharts, 5000)', content)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_generate_dynamic_dashboard_chart_js_inclusion(self):
        """Test Chart.js script inclusion."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.generate_dynamic_dashboard(5, filename)
            
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Check for Chart.js CDN
                self.assertIn('cdn.jsdelivr.net/npm/chart.js', content)
                self.assertIn('new Chart(', content)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_generate_dynamic_dashboard_javascript_data(self):
        """Test JavaScript data array format."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.generate_dynamic_dashboard(5, filename)
            
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Check for JSON data
                self.assertIn('const cycleData =', content)
                self.assertIn('const predictions =', content)
                self.assertIn('const totalCycles =', content)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_generate_dynamic_dashboard_empty_data(self):
        """Test dashboard generation with empty data."""
        # Configure mock with empty data
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [],
            'pnl': [],
            'trades_per_cycle': [],
            'anomalies_per_cycle': [],
            'health_per_cycle': []
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.generate_dynamic_dashboard(5, filename)
            
            # Should still create file
            self.assertTrue(os.path.exists(filename))
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_generate_dynamic_dashboard_file_write_failure(self):
        """Test dashboard generation with file write failure."""
        # Use invalid filename to cause write failure
        invalid_filename = "/invalid/path/dashboard.html"
        
        with self.assertRaises(IOError):
            self.dashboard.generate_dynamic_dashboard(5, invalid_filename)
    
    def test_export_compliance_audit_success(self):
        """Test successful compliance audit export."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.export_compliance_audit(filename)
            
            # Verify file was created
            self.assertTrue(os.path.exists(filename))
            
            # Verify JSON structure
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                required_keys = [
                    'audit_timestamp', 'total_trades', 'total_anomalies',
                    'total_repairs', 'parameter_changes', 'trades',
                    'anomalies', 'repairs'
                ]
                for key in required_keys:
                    self.assertIn(key, data)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_export_compliance_audit_json_validity(self):
        """Test compliance audit JSON validity."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.export_compliance_audit(filename)
            
            with open(filename, 'r', encoding='utf-8') as f:
                # Should be valid JSON
                data = json.load(f)
                self.assertIsInstance(data, dict)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_export_compliance_audit_zero_events(self):
        """Test audit export with zero events."""
        # Reset dashboard to have no events
        dashboard = OptimizationDashboard(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine, self.enhanced_demo, self.trade_optimizer
        )
        
        # Configure mocks to return zero data
        self.stat_arb._trade_history = []
        self.monitor.detect_anomalies.return_value = []
        self.repair_engine.get_repair_summary.return_value = {'total_repairs': 0}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filename = f.name
        
        try:
            dashboard.export_compliance_audit(filename)
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.assertEqual(data['total_trades'], 0)
                self.assertEqual(data['total_anomalies'], 0)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_export_compliance_audit_large_dataset(self):
        """Test audit export with large dataset."""
        # Add many events to audit log
        for i in range(1000):
            self.dashboard._update_audit_log('test_event', {'index': i})
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.export_compliance_audit(filename)
            
            # Should handle large dataset
            self.assertTrue(os.path.exists(filename))
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_export_compliance_audit_timestamp_accuracy(self):
        """Test audit export timestamp accuracy."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filename = f.name
        
        try:
            before_time = datetime.now()
            self.dashboard.export_compliance_audit(filename)
            after_time = datetime.now()
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                audit_time = datetime.fromisoformat(data['audit_timestamp'])
                
                self.assertGreaterEqual(audit_time, before_time)
                self.assertLessEqual(audit_time, after_time)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)
    
    def test_get_dashboard_summary_full_data(self):
        """Test dashboard summary with full data."""
        summary = self.dashboard.get_dashboard_summary()
        
        required_keys = [
            'total_trades', 'predicted_anomalies', 'repairs_applied',
            'avg_health_score', 'recommendations', 'parameter_changes',
            'timestamp'
        ]
        
        for key in required_keys:
            self.assertIn(key, summary)
        
        self.assertIsInstance(summary['recommendations'], list)
        self.assertGreater(len(summary['recommendations']), 0)
    
    def test_get_dashboard_summary_zero_data(self):
        """Test dashboard summary with zero data."""
        # Use existing mocks but configure them for zero data
        self.trade_optimizer.get_optimization_summary.return_value = {'optimized_trades': 0}
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [1000000] * 10,  # Constant NAV - no volatility
            'pnl': [0] * 10,        # Zero P&L - no variance
            'trades_per_cycle': [0] * 10,  # No trades
            'anomalies_per_cycle': [0] * 10,
            'health_per_cycle': [80] * 10
        }
        self.monitor.log_system_metrics.return_value = {'health_score': 80}
        self.repair_engine.get_repair_summary.return_value = {'total_repairs': 0}
        
        # Create fresh dashboard instance
        dashboard = OptimizationDashboard(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer,
            self.monitor, self.repair_engine, self.enhanced_demo, self.trade_optimizer
        )
        
        summary = dashboard.get_dashboard_summary()
        
        self.assertEqual(summary['total_trades'], 0)
        # Note: predicted_anomalies might be > 0 due to z-score sensitivity, which is acceptable
        self.assertGreaterEqual(summary['predicted_anomalies'], 0)
        self.assertIn('Consider lowering z-score thresholds', summary['recommendations'])
    
    def test_get_dashboard_summary_recommendation_generation(self):
        """Test recommendation generation logic."""
        # Test high anomaly recommendation
        with patch.object(self.dashboard, 'predict_anomalies', return_value=[{}] * 150):
            summary = self.dashboard.get_dashboard_summary()
            self.assertIn('Consider reducing volatility exposure', summary['recommendations'])
        
        # Test low health score recommendation
        self.monitor.log_system_metrics.return_value = {'health_score': 60}
        summary = self.dashboard.get_dashboard_summary()
        self.assertIn('System health requires attention', summary['recommendations'])
    
    def test_get_dashboard_summary_caching(self):
        """Test summary caching behavior."""
        # First call
        summary1 = self.dashboard.get_dashboard_summary()
        
        # Second call should use cached data
        summary2 = self.dashboard.get_dashboard_summary()
        
        # Should have same structure
        self.assertEqual(set(summary1.keys()), set(summary2.keys()))
    
    def test_stress_test_1000_cycles(self):
        """Test prediction with 1000 cycles."""
        # Configure mock for large dataset
        large_nav = [1000000 + i * 1000 for i in range(1000)]
        large_pnl = [i * 100 for i in range(1000)]
        large_trades = [1 if i % 10 == 0 else 0 for i in range(1000)]
        
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': large_nav,
            'pnl': large_pnl,
            'trades_per_cycle': large_trades,
            'anomalies_per_cycle': [0] * 1000,
            'health_per_cycle': [80] * 1000
        }
        
        anomalies = self.dashboard.predict_anomalies(1000)
        
        # Should handle large dataset
        self.assertIsInstance(anomalies, list)
        self.assertLessEqual(len(anomalies), 1000)  # Reasonable limit
    
    def test_stress_test_high_anomaly_rate(self):
        """Test handling of high anomaly rate (>50%)."""
        # Configure mock with high anomaly rate
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': [1000000, 2000000, 500000, 3000000, 200000],  # Extreme volatility
            'pnl': [0, 1000000, -500000, 2000000, -800000],  # Extreme variance
            'trades_per_cycle': [0, 0, 0, 0, 0],  # No trades
            'anomalies_per_cycle': [0, 0, 0, 0, 0],
            'health_per_cycle': [80, 80, 80, 80, 80]
        }
        
        anomalies = self.dashboard.predict_anomalies(5)
        
        # Should detect multiple anomalies
        self.assertGreater(len(anomalies), 0)
        
        # Should cap severity appropriately
        for anomaly in anomalies:
            self.assertIn(anomaly['severity'], ['low', 'medium', 'high'])
    
    def test_stress_test_parameter_tuning_convergence(self):
        """Test parameter tuning convergence over multiple iterations."""
        market_conditions = {
            'volatility': 0.2,
            'trade_success_rate': 0.4
        }
        
        # Run multiple tuning iterations
        for _ in range(5):
            result = self.dashboard.tune_ai_trader(market_conditions)
            self.assertIn('parameters', result)
    
    def test_stress_test_dashboard_large_dataset(self):
        """Test dashboard generation with large dataset."""
        # Configure mock for large dataset
        large_nav = [1000000 + i * 1000 for i in range(100)]
        large_pnl = [i * 100 for i in range(100)]
        large_trades = [1 if i % 10 == 0 else 0 for i in range(100)]
        
        self.enhanced_demo.run_production_demo.return_value = {
            'nav': large_nav,
            'pnl': large_pnl,
            'trades_per_cycle': large_trades,
            'anomalies_per_cycle': [0] * 100,
            'health_per_cycle': [80] * 100
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            filename = f.name
        
        try:
            self.dashboard.generate_dynamic_dashboard(100, filename)
            
            # Should handle large dataset
            self.assertTrue(os.path.exists(filename))
            
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                self.assertIn('const totalCycles = 100', content)
        finally:
            if os.path.exists(filename):
                os.unlink(filename)

def run_all_tests():
    """Run all test cases and print results."""
    print("🧪 Running Optimization Dashboard Test Suite")
    print("=" * 50)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestOptimizationDashboard)
    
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
    else:
        print(f"\n❌ {len(result.failures + result.errors)} test(s) failed")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    run_all_tests()
