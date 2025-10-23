#!/usr/bin/env python3
"""
Trade Optimizer Demonstration Script

This script demonstrates the comprehensive TradeOptimizer functionality including:
- AI Trader optimization with multiple strategies
- Stress testing under extreme market scenarios
- Performance reporting and Chart.js visualization
- Production deployment script generation

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import sys
import os
import decimal
import json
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
from src.validation.final_validator import FinalValidator
from src.validation.enhanced_demo import EnhancedDemo
from src.optimization.trade_optimizer import TradeOptimizer

# Set precision for financial calculations
decimal.getcontext().prec = 28

def create_hedge_fund_system():
    """Create and initialize the complete hedge fund system."""
    print("🏦 Initializing Hedge Fund System...")
    
    # Core banking
    bank = Bank()
    bank.create_account('hedge_fund_main', decimal.Decimal('10000000'))
    
    # Portfolio management
    portfolio = PortfolioManager(
        bank, 'HEDGE_FUND_OPTIMIZER', decimal.Decimal('10000000')
    )
    
    # Add diversified assets
    portfolio.add_asset('AAPL', decimal.Decimal('1000'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('500'), decimal.Decimal('300.00'))
    portfolio.add_asset('GOOG', decimal.Decimal('200'), decimal.Decimal('2800.00'))
    portfolio.add_asset('TSLA', decimal.Decimal('300'), decimal.Decimal('250.00'))
    portfolio.add_asset('NVDA', decimal.Decimal('100'), decimal.Decimal('400.00'))
    portfolio.add_asset('AMZN', decimal.Decimal('150'), decimal.Decimal('3200.00'))
    
    # Trading systems
    pairs = [('AAPL', 'MSFT'), ('GOOG', 'TSLA'), ('NVDA', 'AMZN')]
    stat_arb = StatArbTrader(
        bank, portfolio, pairs, decimal.Decimal('500000')
    )
    
    # Risk and reporting
    risk_dashboard = RiskDashboard(bank, portfolio, stat_arb)
    performance_report = PerformanceReport(
        bank, portfolio, stat_arb, risk_dashboard
    )
    
    # Optimization
    optimizer = PortfolioOptimizer(
        bank, portfolio, stat_arb, risk_dashboard, performance_report
    )
    
    # AI trading
    ai_trader = AITrader(
        bank, portfolio, stat_arb, risk_dashboard,
        performance_report, optimizer
    )
    
    # Monitoring and repair
    monitor = Monitor(
        bank, portfolio, stat_arb, ai_trader,
        risk_dashboard, performance_report, optimizer
    )
    
    repair_engine = RepairEngine(
        bank, portfolio, stat_arb, ai_trader,
        risk_dashboard, performance_report, optimizer,
        monitor
    )
    
    # Final validator
    final_validator = FinalValidator(
        bank, portfolio, stat_arb, ai_trader,
        risk_dashboard, performance_report, optimizer,
        monitor, repair_engine
    )
    
    # Enhanced demo
    enhanced_demo = EnhancedDemo(
        bank, portfolio, stat_arb, ai_trader,
        risk_dashboard, performance_report, optimizer,
        monitor, repair_engine, final_validator
    )
    
    # Trade optimizer
    trade_optimizer = TradeOptimizer(
        bank, portfolio, stat_arb, ai_trader,
        risk_dashboard, performance_report, optimizer,
        monitor, repair_engine, enhanced_demo
    )
    
    print(f"✅ System initialized with {len(pairs)} trading pairs")
    print(f"💰 Initial NAV: {portfolio.get_portfolio_value():,.2f}")
    print(f"💵 Cash balance: {portfolio.get_cash_balance():,.2f}")
    
    return trade_optimizer, enhanced_demo

def demonstrate_ai_optimization(trade_optimizer):
    """Demonstrate AI Trader optimization with multiple strategies."""
    print("\n" + "="*60)
    print("🚀 AI TRADER OPTIMIZATION DEMONSTRATION")
    print("="*60)
    
    # Test all optimization strategies
    strategies = ['threshold', 'q_learning', 'state_space']
    
    print(f"\n📊 Testing optimization strategies: {', '.join(strategies)}")
    print("This will run A/B tests comparing baseline vs optimized performance...")
    
    # Run optimization
    optimization_results = trade_optimizer.optimize_ai_trader(strategies)
    
    # Display results
    print(f"\n🏆 OPTIMIZATION RESULTS:")
    print(f"Best strategy: {optimization_results['best_strategy']}")
    print(f"Best composite score: {optimization_results['best_score']:.2f}")
    
    print(f"\n📈 Strategy Performance:")
    for strategy, results in optimization_results['strategy_results'].items():
        if 'error' not in results:
            print(f"  {strategy}:")
            print(f"    Trades: {results['trades']}")
            print(f"    Trade increase: {results['trade_increase']:.1f}%")
            print(f"    P&L improvement: {results['pnl_improvement']:.1f}%")
            print(f"    Composite score: {results['composite_score']:.2f}")
        else:
            print(f"  {strategy}: Failed - {results['error']}")
    
    return optimization_results

def demonstrate_stress_testing(trade_optimizer):
    """Demonstrate comprehensive stress testing under extreme scenarios."""
    print("\n" + "="*60)
    print("🔥 STRESS TESTING DEMONSTRATION")
    print("="*60)
    
    scenarios = ['flash_crash', 'liquidity_crisis', 'correlation_breakdown', 'regime_shift']
    
    print(f"\n🌪️  Testing system resilience under extreme scenarios:")
    print(f"Scenarios: {', '.join(scenarios)}")
    print("Each scenario simulates different market stress conditions...")
    
    # Run stress tests
    stress_results = trade_optimizer.run_stress_test(
        cycles=50, 
        volatility=decimal.Decimal('0.25'),
        scenarios=scenarios
    )
    
    # Display results
    print(f"\n📊 STRESS TEST RESULTS:")
    overall_metrics = stress_results['overall_metrics']
    print(f"Total trades executed: {overall_metrics['total_trades']}")
    print(f"Total anomalies detected: {overall_metrics['total_anomalies']}")
    print(f"Total repairs applied: {overall_metrics['total_repairs']}")
    
    print(f"\n🎯 Scenario Performance:")
    for scenario, results in stress_results['scenario_results'].items():
        if 'error' not in results:
            print(f"  {scenario}:")
            print(f"    Trades: {results['trades']}")
            print(f"    Anomalies: {len(results['anomalies'])}")
            print(f"    Repairs: {results['repairs']}")
            print(f"    Final NAV: {results['nav'][-1] if results['nav'] else 'N/A':,.2f}")
    
    return stress_results

def demonstrate_performance_reporting(trade_optimizer, optimization_results, stress_results):
    """Demonstrate performance reporting and Chart.js visualization."""
    print("\n" + "="*60)
    print("📊 PERFORMANCE REPORTING DEMONSTRATION")
    print("="*60)
    
    # Generate performance report comparing baseline vs optimized
    if optimization_results['best_strategy']:
        baseline_results = optimization_results['baseline_results']
        optimized_results = optimization_results['strategy_results'][optimization_results['best_strategy']]['results']
        
        print(f"\n📈 Generating performance report: Baseline vs {optimization_results['best_strategy']}")
        
        performance_report = trade_optimizer.generate_performance_report(
            baseline_results, optimized_results
        )
        
        print(f"\n📊 PERFORMANCE METRICS:")
        print(f"Trade increase: {performance_report['trade_increase']:.1f}%")
        print(f"P&L improvement: {performance_report['pnl_improvement']:.1f}%")
        print(f"NAV stability: {performance_report['nav_stability']:.2f}")
        print(f"Anomaly reduction: {performance_report['anomaly_reduction']}")
        
        # Save Chart.js configuration
        charts_config = performance_report['charts']
        with open('performance_charts.json', 'w') as f:
            json.dump(charts_config, f, indent=2)
        print(f"\n📈 Chart.js configuration saved to: performance_charts.json")
    
    return performance_report if optimization_results['best_strategy'] else None

def demonstrate_deployment_script(trade_optimizer):
    """Demonstrate production deployment script generation."""
    print("\n" + "="*60)
    print("🚀 DEPLOYMENT SCRIPT GENERATION")
    print("="*60)
    
    script_filename = 'hedge_fund_production.py'
    
    print(f"\n📝 Generating production deployment script: {script_filename}")
    print("This script includes:")
    print("  - Complete system initialization")
    print("  - Optimized parameter loading")
    print("  - Production logging")
    print("  - Health monitoring every 60 seconds")
    print("  - Auto-repair on anomalies")
    print("  - Graceful shutdown handling")
    
    # Generate deployment script
    trade_optimizer.create_deployment_script(script_filename)
    
    print(f"\n✅ Deployment script created successfully!")
    print(f"📁 File: {script_filename}")
    print(f"🔧 Ready for production deployment")
    
    return script_filename

def demonstrate_optimization_summary(trade_optimizer):
    """Demonstrate optimization summary and recommendations."""
    print("\n" + "="*60)
    print("📋 OPTIMIZATION SUMMARY & RECOMMENDATIONS")
    print("="*60)
    
    summary = trade_optimizer.get_optimization_summary()
    
    print(f"\n📊 OPTIMIZATION SUMMARY:")
    print(f"Optimized trades: {summary['optimized_trades']}")
    print(f"Stress test cycles: {summary['stress_test_cycles']}")
    print(f"Anomaly handling rate: {summary['anomaly_handling_rate']:.1f}%")
    print(f"Best strategy: {summary['best_strategy']}")
    
    print(f"\n💡 RECOMMENDATIONS:")
    for i, recommendation in enumerate(summary['recommendations'], 1):
        print(f"  {i}. {recommendation}")
    
    return summary

def generate_executive_report(trade_optimizer, optimization_results, stress_results, performance_report, summary):
    """Generate comprehensive executive report."""
    print("\n" + "="*60)
    print("📄 EXECUTIVE SUMMARY REPORT")
    print("="*60)
    
    report = {
        'timestamp': datetime.now().isoformat(),
        'system_status': 'OPERATIONAL',
        'optimization_results': {
            'best_strategy': optimization_results.get('best_strategy'),
            'best_score': float(optimization_results.get('best_score', 0)),
            'strategies_tested': optimization_results.get('strategies_tested', [])
        },
        'stress_test_results': {
            'total_trades': stress_results['overall_metrics']['total_trades'],
            'total_anomalies': stress_results['overall_metrics']['total_anomalies'],
            'total_repairs': stress_results['overall_metrics']['total_repairs'],
            'scenarios_tested': list(stress_results['scenario_results'].keys())
        },
        'performance_metrics': {
            'trade_increase': float(performance_report.get('trade_increase', 0)) if performance_report else 0,
            'pnl_improvement': float(performance_report.get('pnl_improvement', 0)) if performance_report else 0,
            'nav_stability': float(performance_report.get('nav_stability', 0)) if performance_report else 0
        },
        'optimization_summary': {
            'optimized_trades': summary['optimized_trades'],
            'stress_test_cycles': summary['stress_test_cycles'],
            'anomaly_handling_rate': float(summary['anomaly_handling_rate']),
            'recommendations': summary['recommendations']
        }
    }
    
    # Save executive report
    with open('executive_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Executive report generated:")
    print(f"  📁 File: executive_report.json")
    print(f"  📊 Status: {report['system_status']}")
    print(f"  🏆 Best strategy: {report['optimization_results']['best_strategy']}")
    print(f"  📈 Trade increase: {report['performance_metrics']['trade_increase']:.1f}%")
    print(f"  🔧 Anomaly handling: {report['optimization_summary']['anomaly_handling_rate']:.1f}%")
    
    return report

def main():
    """Main demonstration function."""
    print("🎯 TRADE OPTIMIZER COMPREHENSIVE DEMONSTRATION")
    print("="*60)
    print("This demonstration showcases the complete TradeOptimizer system:")
    print("  • AI Trader optimization with multiple strategies")
    print("  • Comprehensive stress testing under extreme scenarios")
    print("  • Performance reporting with Chart.js visualization")
    print("  • Production deployment script generation")
    print("  • Executive summary and recommendations")
    print("="*60)
    
    try:
        # Initialize system
        trade_optimizer, enhanced_demo = create_hedge_fund_system()
        
        # Demonstrate AI optimization
        optimization_results = demonstrate_ai_optimization(trade_optimizer)
        
        # Demonstrate stress testing
        stress_results = demonstrate_stress_testing(trade_optimizer)
        
        # Demonstrate performance reporting
        performance_report = demonstrate_performance_reporting(
            trade_optimizer, optimization_results, stress_results
        )
        
        # Demonstrate deployment script generation
        script_filename = demonstrate_deployment_script(trade_optimizer)
        
        # Demonstrate optimization summary
        summary = demonstrate_optimization_summary(trade_optimizer)
        
        # Generate executive report
        executive_report = generate_executive_report(
            trade_optimizer, optimization_results, stress_results, 
            performance_report, summary
        )
        
        # Final summary
        print("\n" + "="*60)
        print("🎉 DEMONSTRATION COMPLETE")
        print("="*60)
        print("✅ All TradeOptimizer features demonstrated successfully!")
        print(f"📁 Generated files:")
        print(f"  • {script_filename} - Production deployment script")
        print(f"  • performance_charts.json - Chart.js visualization config")
        print(f"  • executive_report.json - Comprehensive executive report")
        print("\n🚀 The TradeOptimizer system is ready for production deployment!")
        
    except Exception as e:
        print(f"\n❌ Demonstration failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
