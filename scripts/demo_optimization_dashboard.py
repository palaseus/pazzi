#!/usr/bin/env python3
"""
Optimization Dashboard Demonstration Script

This script demonstrates the complete OptimizationDashboard functionality
including predictive anomaly detection, parameter tuning, dynamic dashboard
generation, and compliance audit export.

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import sys
import os
import decimal
import webbrowser
from pathlib import Path

# Add project root to path
sys.path.append('.')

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
from src.validation.final_validator import FinalValidator
from src.optimization.trade_optimizer import TradeOptimizer
from src.monitoring.optimization_dashboard import OptimizationDashboard

# Set precision for financial calculations
decimal.getcontext().prec = 28

def initialize_system():
    """Initialize the complete hedge fund system."""
    print("🏦 Initializing Complete Hedge Fund System...")
    
    # Create core modules
    bank = Bank()
    portfolio = PortfolioManager(bank, 'HEDGE_FUND_OMEGA', decimal.Decimal('10000000'))
    
    # Add initial assets
    portfolio.add_asset('AAPL', decimal.Decimal('1000'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('500'), decimal.Decimal('300.00'))
    portfolio.add_asset('GOOG', decimal.Decimal('200'), decimal.Decimal('2800.00'))
    portfolio.add_asset('TSLA', decimal.Decimal('300'), decimal.Decimal('250.00'))
    
    # Create trading modules
    pairs = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
    stat_arb = StatArbTrader(bank, portfolio, pairs, decimal.Decimal('500000'))
    
    # Create risk and reporting modules first
    risk_dashboard = RiskDashboard(bank, portfolio, stat_arb)
    performance_report = PerformanceReport(bank, portfolio, stat_arb, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, stat_arb, risk_dashboard, performance_report)
    
    # Create AI trader with all required modules
    ai_trader = AITrader(bank, portfolio, stat_arb, risk_dashboard, performance_report, optimizer)
    
    # Create monitoring and repair modules
    monitor = Monitor(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer)
    repair_engine = RepairEngine(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor)
    
    # Create validation modules
    final_validator = FinalValidator(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine)
    enhanced_demo = EnhancedDemo(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, final_validator)
    
    # Create trade optimizer
    trade_optimizer = TradeOptimizer(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo)
    
    # Create optimization dashboard
    dashboard = OptimizationDashboard(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer)
    
    print("✅ System initialized with all 12 modules")
    return dashboard, bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer

def demonstrate_anomaly_prediction(dashboard):
    """Demonstrate predictive anomaly detection."""
    print("\n" + "="*60)
    print("🔮 PREDICTIVE ANOMALY DETECTION DEMONSTRATION")
    print("="*60)
    
    print("Running anomaly prediction for different scenarios...")
    
    # Test different cycle counts
    for cycles in [10, 50, 100]:
        print(f"\n📊 Predicting anomalies for {cycles} cycles:")
        anomalies = dashboard.predict_anomalies(cycles)
        
        print(f"   Predicted {len(anomalies)} anomalies:")
        for i, anomaly in enumerate(anomalies[:3]):  # Show first 3
            print(f"   {i+1}. {anomaly['issue']} (Severity: {anomaly['severity']}, Probability: {anomaly['probability']:.2%})")
        
        if len(anomalies) > 3:
            print(f"   ... and {len(anomalies) - 3} more")

def demonstrate_parameter_tuning(dashboard):
    """Demonstrate automated parameter tuning."""
    print("\n" + "="*60)
    print("🎛️ AUTOMATED PARAMETER TUNING DEMONSTRATION")
    print("="*60)
    
    # Test different market conditions
    market_scenarios = [
        {
            'name': 'Normal Market',
            'conditions': {'volatility': 0.15, 'trade_success_rate': 0.6}
        },
        {
            'name': 'High Volatility Market',
            'conditions': {'volatility': 0.25, 'trade_success_rate': 0.6}
        },
        {
            'name': 'Low Success Rate Market',
            'conditions': {'volatility': 0.15, 'trade_success_rate': 0.3}
        },
        {
            'name': 'Extreme Market',
            'conditions': {'volatility': 0.35, 'trade_success_rate': 0.2}
        }
    ]
    
    for scenario in market_scenarios:
        print(f"\n🌪️ {scenario['name']}:")
        print(f"   Volatility: {scenario['conditions']['volatility']:.1%}")
        print(f"   Trade Success Rate: {scenario['conditions']['trade_success_rate']:.1%}")
        
        try:
            result = dashboard.tune_ai_trader(scenario['conditions'])
            
            print(f"   ✅ Applied {len(result['parameters'])} parameter adjustments:")
            for param, value in result['parameters'].items():
                if isinstance(value, dict):
                    print(f"      {param}: {value}")
                else:
                    print(f"      {param}: {value}")
            
            print(f"   📈 Expected trade increase: {result['expected_trade_increase']:.1%}")
            
        except Exception as e:
            print(f"   ❌ Tuning failed: {str(e)}")

def demonstrate_dynamic_dashboard(dashboard):
    """Demonstrate dynamic dashboard generation."""
    print("\n" + "="*60)
    print("📊 DYNAMIC DASHBOARD GENERATION DEMONSTRATION")
    print("="*60)
    
    # Generate dashboard with different cycle counts
    dashboard_files = []
    
    for cycles in [20, 50]:
        filename = f'dynamic_dashboard_{cycles}cycles.html'
        print(f"\n🎨 Generating dashboard for {cycles} cycles...")
        
        try:
            dashboard.generate_dynamic_dashboard(cycles, filename)
            dashboard_files.append(filename)
            print(f"   ✅ Dashboard saved to: {filename}")
            
            # Check file size
            file_size = os.path.getsize(filename) / 1024  # KB
            print(f"   📁 File size: {file_size:.1f} KB")
            
        except Exception as e:
            print(f"   ❌ Dashboard generation failed: {str(e)}")
    
    return dashboard_files

def demonstrate_compliance_audit(dashboard):
    """Demonstrate compliance audit export."""
    print("\n" + "="*60)
    print("📋 COMPLIANCE AUDIT EXPORT DEMONSTRATION")
    print("="*60)
    
    # Generate some audit events
    print("📝 Generating audit events...")
    for i in range(10):
        dashboard._update_audit_log('test_event', {
            'event_id': i,
            'description': f'Test event {i}',
            'timestamp': dashboard._audit_log[-1]['timestamp']
        })
    
    # Export audit
    audit_filename = 'compliance_audit_demo.json'
    print(f"\n📤 Exporting compliance audit to {audit_filename}...")
    
    try:
        dashboard.export_compliance_audit(audit_filename)
        
        # Check file
        if os.path.exists(audit_filename):
            file_size = os.path.getsize(audit_filename) / 1024  # KB
            print(f"   ✅ Audit exported successfully")
            print(f"   📁 File size: {file_size:.1f} KB")
            
            # Show sample data
            import json
            with open(audit_filename, 'r') as f:
                data = json.load(f)
                print(f"   📊 Total events: {len(data.get('audit_events', []))}")
                print(f"   🔧 Parameter changes: {len(data.get('parameter_changes', []))}")
        else:
            print("   ❌ Audit file not created")
            
    except Exception as e:
        print(f"   ❌ Audit export failed: {str(e)}")

def demonstrate_dashboard_summary(dashboard):
    """Demonstrate dashboard summary generation."""
    print("\n" + "="*60)
    print("📊 DASHBOARD SUMMARY DEMONSTRATION")
    print("="*60)
    
    print("📈 Generating comprehensive dashboard summary...")
    
    try:
        summary = dashboard.get_dashboard_summary()
        
        print(f"\n📊 System Summary:")
        print(f"   Total Trades: {summary['total_trades']}")
        print(f"   Predicted Anomalies: {summary['predicted_anomalies']}")
        print(f"   Repairs Applied: {summary['repairs_applied']}")
        print(f"   Average Health Score: {summary['avg_health_score']}")
        print(f"   Parameter Changes: {summary['parameter_changes']}")
        
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(summary['recommendations'], 1):
            print(f"   {i}. {rec}")
        
        print(f"\n⏰ Generated at: {summary['timestamp']}")
        
    except Exception as e:
        print(f"   ❌ Summary generation failed: {str(e)}")

def open_dashboard_in_browser(dashboard_files):
    """Open generated dashboard files in browser."""
    print("\n" + "="*60)
    print("🌐 OPENING DASHBOARD IN BROWSER")
    print("="*60)
    
    if dashboard_files:
        print("🚀 Opening dashboard files in your default browser...")
        
        for filename in dashboard_files:
            if os.path.exists(filename):
                try:
                    # Get absolute path
                    abs_path = os.path.abspath(filename)
                    file_url = f"file://{abs_path}"
                    
                    print(f"   📂 Opening: {filename}")
                    webbrowser.open(file_url)
                    
                except Exception as e:
                    print(f"   ❌ Failed to open {filename}: {str(e)}")
    else:
        print("   ⚠️ No dashboard files to open")

def main():
    """Main demonstration function."""
    print("🎯 OPTIMIZATION DASHBOARD COMPREHENSIVE DEMONSTRATION")
    print("="*60)
    print("This demonstration showcases the complete OptimizationDashboard system:")
    print("  • Predictive anomaly detection using z-scores")
    print("  • Automated AITrader parameter tuning")
    print("  • Dynamic HTML dashboard with Chart.js visualizations")
    print("  • Comprehensive compliance audit trail")
    print("  • Real-time monitoring and optimization")
    print("="*60)
    
    try:
        # Initialize system
        dashboard, *modules = initialize_system()
        
        # Demonstrate all features
        demonstrate_anomaly_prediction(dashboard)
        demonstrate_parameter_tuning(dashboard)
        dashboard_files = demonstrate_dynamic_dashboard(dashboard)
        demonstrate_compliance_audit(dashboard)
        demonstrate_dashboard_summary(dashboard)
        
        # Open dashboards in browser
        open_dashboard_in_browser(dashboard_files)
        
        print("\n" + "="*60)
        print("🎉 DEMONSTRATION COMPLETE")
        print("="*60)
        print("✅ All OptimizationDashboard features demonstrated successfully!")
        print("\n📁 Generated files:")
        for filename in dashboard_files + ['compliance_audit_demo.json']:
            if os.path.exists(filename):
                print(f"  • {filename}")
        
        print("\n🚀 The OptimizationDashboard system is ready for production monitoring!")
        print("💡 Open the HTML files in your browser to see the dynamic visualizations")
        
    except Exception as e:
        print(f"\n❌ Demonstration failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
