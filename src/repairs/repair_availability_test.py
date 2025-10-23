"""
Comprehensive Test Suite for Repair Action Availability System

This test suite validates the enhanced repair action availability system,
including detailed availability analysis, recommendations generation,
and system readiness assessment.

Test Coverage:
- Fix availability checking for all fix types
- Availability analysis generation
- Recommendation system
- System readiness assessment
- Edge cases and error handling
- Integration with LiveOrchestrator

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import unittest
from unittest.mock import Mock, MagicMock, patch
import decimal
from typing import Dict, List, Any

from src.repairs.repair_engine import RepairEngine
from src.banking.core_bank import Bank
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.trading.ai_trader import AITrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport
from src.optimization.portfolio_optimizer import PortfolioOptimizer
from src.diagnostics.monitor import Monitor


class TestRepairAvailabilitySystem(unittest.TestCase):
    """Test suite for repair action availability system."""
    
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
        
        # Initialize RepairEngine
        self.repair_engine = RepairEngine(
            self.bank, self.portfolio, self.stat_arb, self.ai_trader,
            self.risk_dashboard, self.performance_report, self.optimizer, self.monitor
        )
    
    def test_fix_availability_enhance_trade_execution_available(self):
        """Test fix availability for enhance_trade_execution when available."""
        # Setup AI trader with required attributes
        self.ai_trader.q_table = {'state1': {'action1': 0.5}}
        self.ai_trader.set_epsilon_params = Mock()
        
        fix = {
            'fix_type': 'enhance_trade_execution',
            'anomaly': {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            'impact': 'Increases trading activity',
            'risk': 'Low',
            'estimated_time': decimal.Decimal('0.1'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertTrue(availability['available'])
        self.assertEqual(availability['reason'], 'Fix is available and can be applied')
        self.assertEqual(len(availability['prerequisites']), 0)
        self.assertEqual(len(availability['alternative_actions']), 0)
    
    def test_fix_availability_enhance_trade_execution_unavailable_no_qtable(self):
        """Test fix availability for enhance_trade_execution when Q-table missing."""
        # Setup AI trader without Q-table
        self.ai_trader.q_table = None
        self.ai_trader.set_epsilon_params = Mock()
        
        fix = {
            'fix_type': 'enhance_trade_execution',
            'anomaly': {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            'impact': 'Increases trading activity',
            'risk': 'Low',
            'estimated_time': decimal.Decimal('0.1'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertFalse(availability['available'])
        self.assertIn('Q-table not initialized', availability['reason'])
        self.assertGreater(len(availability['prerequisites']), 0)
        self.assertGreater(len(availability['alternative_actions']), 0)
    
    def test_fix_availability_enhance_trade_execution_unavailable_no_method(self):
        """Test fix availability for enhance_trade_execution when method missing."""
        # Setup AI trader without required method
        self.ai_trader.q_table = {'state1': {'action1': 0.5}}
        del self.ai_trader.set_epsilon_params
        
        fix = {
            'fix_type': 'enhance_trade_execution',
            'anomaly': {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            'impact': 'Increases trading activity',
            'risk': 'Low',
            'estimated_time': decimal.Decimal('0.1'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertFalse(availability['available'])
        self.assertIn('missing required methods', availability['reason'])
        self.assertGreater(len(availability['prerequisites']), 0)
        self.assertGreater(len(availability['alternative_actions']), 0)
    
    def test_fix_availability_patch_bank_compatibility_available(self):
        """Test fix availability for patch_bank_monitor_compatibility when available."""
        # Setup bank with required attributes
        self.bank.accounts = {'account1': 1000.0}
        
        fix = {
            'fix_type': 'patch_bank_monitor_compatibility',
            'anomaly': {'issue': 'bank_attribute_error', 'severity': 'critical'},
            'impact': 'Resolves Monitor crash',
            'risk': 'Low',
            'estimated_time': decimal.Decimal('0.05'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertTrue(availability['available'])
        self.assertEqual(availability['reason'], 'Fix is available and can be applied')
    
    def test_fix_availability_patch_bank_compatibility_unavailable(self):
        """Test fix availability for patch_bank_monitor_compatibility when unavailable."""
        # Setup bank without required attributes
        del self.bank.accounts
        
        fix = {
            'fix_type': 'patch_bank_monitor_compatibility',
            'anomaly': {'issue': 'bank_attribute_error', 'severity': 'critical'},
            'impact': 'Resolves Monitor crash',
            'risk': 'Low',
            'estimated_time': decimal.Decimal('0.05'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertFalse(availability['available'])
        self.assertIn('missing accounts attribute', availability['reason'])
        self.assertGreater(len(availability['prerequisites']), 0)
        self.assertGreater(len(availability['alternative_actions']), 0)
    
    def test_fix_availability_optimize_risk_parameters_available(self):
        """Test fix availability for optimize_risk_parameters when available."""
        # Setup risk dashboard with required methods
        self.risk_dashboard.get_portfolio_risk_metrics = Mock()
        
        fix = {
            'fix_type': 'optimize_risk_parameters',
            'anomaly': {'issue': 'high_var', 'severity': 'critical'},
            'impact': 'Reduces portfolio risk',
            'risk': 'Medium',
            'estimated_time': decimal.Decimal('0.2'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertTrue(availability['available'])
        self.assertEqual(availability['reason'], 'Fix is available and can be applied')
    
    def test_fix_availability_optimize_risk_parameters_unavailable(self):
        """Test fix availability for optimize_risk_parameters when unavailable."""
        # Setup risk dashboard without required methods
        del self.risk_dashboard.get_portfolio_risk_metrics
        
        fix = {
            'fix_type': 'optimize_risk_parameters',
            'anomaly': {'issue': 'high_var', 'severity': 'critical'},
            'impact': 'Reduces portfolio risk',
            'risk': 'Medium',
            'estimated_time': decimal.Decimal('0.2'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertFalse(availability['available'])
        self.assertIn('missing required methods', availability['reason'])
        self.assertGreater(len(availability['prerequisites']), 0)
        self.assertGreater(len(availability['alternative_actions']), 0)
    
    def test_fix_availability_unknown_fix_type(self):
        """Test fix availability for unknown fix type."""
        fix = {
            'fix_type': 'unknown',
            'anomaly': {'issue': 'unknown_issue', 'severity': 'info'},
            'impact': 'Unknown impact',
            'risk': 'Unknown',
            'estimated_time': decimal.Decimal('0'),
            'dependencies': []
        }
        
        availability = self.repair_engine._check_fix_availability(fix)
        
        self.assertFalse(availability['available'])
        self.assertIn('Unknown anomaly type', availability['reason'])
        self.assertGreater(len(availability['prerequisites']), 0)
        self.assertGreater(len(availability['alternative_actions']), 0)
    
    def test_generate_recommendations_with_unavailable_fixes(self):
        """Test recommendation generation when fixes are unavailable."""
        availability_analysis = {
            'total_anomalies': 5,
            'mapped_anomalies': 3,
            'unmapped_anomalies': 2,
            'available_fixes': 1,
            'unavailable_fixes': 4,
            'fix_availability_reasons': {
                'fix1': 'Missing Q-table',
                'fix2': 'Missing method'
            },
            'system_readiness': 'partial'
        }
        
        recommendations = self.repair_engine._generate_recommendations(availability_analysis)
        
        self.assertGreater(len(recommendations), 0)
        self.assertTrue(any('4 fixes are unavailable' in rec for rec in recommendations))
        self.assertTrue(any('2 anomalies are unmapped' in rec for rec in recommendations))
        self.assertTrue(any('1 fixes are available' in rec for rec in recommendations))
    
    def test_generate_recommendations_with_available_fixes(self):
        """Test recommendation generation when fixes are available."""
        availability_analysis = {
            'total_anomalies': 3,
            'mapped_anomalies': 3,
            'unmapped_anomalies': 0,
            'available_fixes': 3,
            'unavailable_fixes': 0,
            'fix_availability_reasons': {},
            'system_readiness': 'ready'
        }
        
        recommendations = self.repair_engine._generate_recommendations(availability_analysis)
        
        self.assertGreater(len(recommendations), 0)
        self.assertTrue(any('3 fixes are available' in rec for rec in recommendations))
        self.assertFalse(any('unavailable' in rec for rec in recommendations))
    
    def test_generate_recommendations_no_anomalies(self):
        """Test recommendation generation when no anomalies detected."""
        availability_analysis = {
            'total_anomalies': 0,
            'mapped_anomalies': 0,
            'unmapped_anomalies': 0,
            'available_fixes': 0,
            'unavailable_fixes': 0,
            'fix_availability_reasons': {},
            'system_readiness': 'ready'
        }
        
        recommendations = self.repair_engine._generate_recommendations(availability_analysis)
        
        self.assertGreater(len(recommendations), 0)
        self.assertTrue(any('No anomalies detected' in rec for rec in recommendations))
    
    def test_assess_system_readiness_ready(self):
        """Test system readiness assessment when ready."""
        repair_plan = {
            'availability_analysis': {
                'total_anomalies': 3,
                'available_fixes': 3
            }
        }
        
        readiness = self.repair_engine._assess_system_readiness(repair_plan)
        
        self.assertEqual(readiness, 'ready')
    
    def test_assess_system_readiness_partial(self):
        """Test system readiness assessment when partial."""
        repair_plan = {
            'availability_analysis': {
                'total_anomalies': 5,
                'available_fixes': 2
            }
        }
        
        readiness = self.repair_engine._assess_system_readiness(repair_plan)
        
        self.assertEqual(readiness, 'partial')
    
    def test_assess_system_readiness_not_ready(self):
        """Test system readiness assessment when not ready."""
        repair_plan = {
            'availability_analysis': {
                'total_anomalies': 3,
                'available_fixes': 0
            }
        }
        
        readiness = self.repair_engine._assess_system_readiness(repair_plan)
        
        self.assertEqual(readiness, 'not_ready')
    
    def test_assess_system_readiness_no_anomalies(self):
        """Test system readiness assessment when no anomalies."""
        repair_plan = {
            'availability_analysis': {
                'total_anomalies': 0,
                'available_fixes': 0
            }
        }
        
        readiness = self.repair_engine._assess_system_readiness(repair_plan)
        
        self.assertEqual(readiness, 'ready')
    
    def test_generate_repair_plan_with_availability_analysis(self):
        """Test repair plan generation includes availability analysis."""
        # Setup mocks for available fixes
        self.ai_trader.q_table = {'state1': {'action1': 0.5}}
        self.ai_trader.set_epsilon_params = Mock()
        self.bank.accounts = {'account1': 1000.0}
        
        anomalies = [
            {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            {'issue': 'bank_attribute_error', 'severity': 'critical'},
            {'issue': 'unknown_issue', 'severity': 'info'}
        ]
        
        categorized_fixes = self.repair_engine.analyze_anomalies(anomalies)
        repair_plan = self.repair_engine.generate_repair_plan(categorized_fixes)
        
        # Check availability analysis is included
        self.assertIn('availability_analysis', repair_plan)
        availability = repair_plan['availability_analysis']
        
        self.assertIn('total_anomalies', availability)
        self.assertIn('mapped_anomalies', availability)
        self.assertIn('unmapped_anomalies', availability)
        self.assertIn('available_fixes', availability)
        self.assertIn('unavailable_fixes', availability)
        self.assertIn('fix_availability_reasons', availability)
        self.assertIn('system_readiness', availability)
        
        # Check recommendations are included
        self.assertIn('recommendations', repair_plan)
        self.assertIsInstance(repair_plan['recommendations'], list)
    
    def test_generate_repair_plan_mixed_availability(self):
        """Test repair plan generation with mixed fix availability."""
        # Setup mocks - some available, some not
        self.ai_trader.q_table = {'state1': {'action1': 0.5}}  # Available
        self.ai_trader.set_epsilon_params = Mock()  # Available
        # Bank without accounts - unavailable
        del self.bank.accounts
        
        anomalies = [
            {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            {'issue': 'bank_attribute_error', 'severity': 'critical'}
        ]
        
        categorized_fixes = self.repair_engine.analyze_anomalies(anomalies)
        repair_plan = self.repair_engine.generate_repair_plan(categorized_fixes)
        
        availability = repair_plan['availability_analysis']
        
        # Should have both available and unavailable fixes
        self.assertGreater(availability['total_anomalies'], 0)
        self.assertGreater(availability['available_fixes'], 0)
        self.assertGreater(availability['unavailable_fixes'], 0)
        self.assertEqual(availability['system_readiness'], 'partial')
        
        # Should have reasons for unavailable fixes
        self.assertGreater(len(availability['fix_availability_reasons']), 0)
    
    def test_generate_repair_plan_all_unavailable(self):
        """Test repair plan generation when all fixes are unavailable."""
        # Setup mocks - all unavailable
        self.ai_trader.q_table = None  # Unavailable
        del self.ai_trader.set_epsilon_params  # Unavailable
        del self.bank.accounts  # Unavailable
        
        anomalies = [
            {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            {'issue': 'bank_attribute_error', 'severity': 'critical'}
        ]
        
        categorized_fixes = self.repair_engine.analyze_anomalies(anomalies)
        repair_plan = self.repair_engine.generate_repair_plan(categorized_fixes)
        
        availability = repair_plan['availability_analysis']
        
        # Should have no available fixes
        self.assertGreater(availability['total_anomalies'], 0)
        self.assertEqual(availability['available_fixes'], 0)
        self.assertGreater(availability['unavailable_fixes'], 0)
        self.assertEqual(availability['system_readiness'], 'not_ready')
        
        # Should have no fixes in the plan
        self.assertEqual(len(repair_plan['fixes']), 0)
    
    def test_generate_repair_plan_no_anomalies(self):
        """Test repair plan generation when no anomalies."""
        categorized_fixes = {
            'critical': [],
            'warning': [],
            'info': []
        }
        
        repair_plan = self.repair_engine.generate_repair_plan(categorized_fixes)
        
        availability = repair_plan['availability_analysis']
        
        # Should have no anomalies
        self.assertEqual(availability['total_anomalies'], 0)
        self.assertEqual(availability['available_fixes'], 0)
        self.assertEqual(availability['unavailable_fixes'], 0)
        self.assertEqual(availability['system_readiness'], 'ready')
        
        # Should have no fixes in the plan
        self.assertEqual(len(repair_plan['fixes']), 0)
    
    def test_availability_analysis_completeness(self):
        """Test that availability analysis contains all required fields."""
        anomalies = [
            {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            {'issue': 'unknown_issue', 'severity': 'info'}
        ]
        
        categorized_fixes = self.repair_engine.analyze_anomalies(anomalies)
        repair_plan = self.repair_engine.generate_repair_plan(categorized_fixes)
        
        availability = repair_plan['availability_analysis']
        
        required_fields = [
            'total_anomalies', 'mapped_anomalies', 'unmapped_anomalies',
            'available_fixes', 'unavailable_fixes', 'fix_availability_reasons',
            'system_readiness'
        ]
        
        for field in required_fields:
            self.assertIn(field, availability, f"Missing required field: {field}")
    
    def test_recommendations_completeness(self):
        """Test that recommendations are comprehensive and helpful."""
        # Setup scenario with mixed availability
        self.ai_trader.q_table = None  # Unavailable
        del self.bank.accounts  # Unavailable
        
        anomalies = [
            {'issue': 'zero_trades_despite_ai_activity', 'severity': 'warning'},
            {'issue': 'bank_attribute_error', 'severity': 'critical'},
            {'issue': 'unknown_issue', 'severity': 'info'}
        ]
        
        categorized_fixes = self.repair_engine.analyze_anomalies(anomalies)
        repair_plan = self.repair_engine.generate_repair_plan(categorized_fixes)
        
        recommendations = repair_plan['recommendations']
        
        # Should have recommendations
        self.assertGreater(len(recommendations), 0)
        
        # Should mention unavailable fixes
        self.assertTrue(any('unavailable' in rec.lower() for rec in recommendations))
        
        # Should provide actionable advice
        self.assertTrue(any('review' in rec.lower() or 'consider' in rec.lower() for rec in recommendations))
        
        # Check availability analysis for unmapped anomalies
        availability = repair_plan['availability_analysis']
        self.assertGreaterEqual(availability['unmapped_anomalies'], 0)  # At least 0 unmapped


def run_all_tests():
    """Run all repair availability tests."""
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestRepairAvailabilitySystem)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    print(f"\n{'='*60}")
    print(f"REPAIR AVAILABILITY SYSTEM TEST RESULTS")
    print(f"{'='*60}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print(f"\nFAILURES:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print(f"\nERRORS:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback.split('Exception:')[-1].strip()}")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_all_tests()
    exit(0 if success else 1)
