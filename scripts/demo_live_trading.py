#!/usr/bin/env python3
"""
Live Trading Executor Demo Script

This script demonstrates the Live Trading Executor module's capabilities including:
- Feedback loop parameter adjustment with weighted averaging
- Ornstein-Uhlenbeck process simulation for realistic market conditions
- Post-trade analysis with 5 Chart.js visualizations
- Deployment checklist generation
- Comprehensive execution summary with recommendations

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import sys
import os
sys.path.append('.')

import decimal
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
from src.monitoring.optimization_dashboard import OptimizationDashboard
from src.trading.live_trading_executor import LiveTradingExecutor

def create_demo_system():
    """Create a complete hedge fund system for demonstration."""
    print("🏗️  Creating Live Trading Executor Demo System")
    print("=" * 60)
    
    # Initialize core modules
    bank = Bank()
    portfolio = PortfolioManager(bank, 'LIVE_TRADING_DEMO', decimal.Decimal('10000000'))
    
    # Build initial portfolio
    portfolio.add_asset('AAPL', decimal.Decimal('1000'), decimal.Decimal('150.00'))
    portfolio.add_asset('MSFT', decimal.Decimal('500'), decimal.Decimal('300.00'))
    portfolio.add_asset('GOOG', decimal.Decimal('200'), decimal.Decimal('2800.00'))
    portfolio.add_asset('TSLA', decimal.Decimal('300'), decimal.Decimal('250.00'))
    
    # Initialize trading modules
    pairs = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
    stat_arb = StatArbTrader(bank, portfolio, pairs, decimal.Decimal('500000'))
    
    # Initialize other modules
    risk_dashboard = RiskDashboard(bank, portfolio, stat_arb)
    performance_report = PerformanceReport(bank, portfolio, stat_arb, risk_dashboard)
    optimizer = PortfolioOptimizer(bank, portfolio, stat_arb, risk_dashboard, performance_report)
    
    # Initialize AI trader
    ai_trader = AITrader(bank, portfolio, stat_arb, risk_dashboard, performance_report, optimizer)
    
    # Initialize monitoring and repair modules
    monitor = Monitor(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer)
    repair_engine = RepairEngine(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor)
    
    # Initialize validation and optimization modules
    final_validator = FinalValidator(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine)
    enhanced_demo = EnhancedDemo(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, final_validator)
    trade_optimizer = TradeOptimizer(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo)
    optimization_dashboard = OptimizationDashboard(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer)
    
    # Create Live Trading Executor
    live_executor = LiveTradingExecutor(
        bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report,
        optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer, optimization_dashboard
    )
    
    print(f"✅ System initialized successfully")
    print(f"   Portfolio NAV: {portfolio.get_portfolio_value():,.2f}")
    print(f"   Cash Balance: {portfolio.get_cash_balance():,.2f}")
    print(f"   Trading Pairs: {pairs}")
    print()
    
    return live_executor, portfolio, ai_trader

def demonstrate_feedback_loop(live_executor):
    """Demonstrate the feedback loop parameter adjustment."""
    print("🔄 Demonstrating Feedback Loop Parameter Adjustment")
    print("=" * 60)
    
    # Test different performance scenarios
    scenarios = [
        {
            'name': 'Low Success Rate',
            'metrics': {
                'volatility': decimal.Decimal('0.15'),
                'trade_success_rate': decimal.Decimal('0.3'),
                'pnl': decimal.Decimal('500.00')
            },
            'historical': {
                'nav': [decimal.Decimal('10000000.00'), decimal.Decimal('10000500.00')],
                'pnl': [decimal.Decimal('0.00'), decimal.Decimal('500.00')],
                'trades': [0, 1]
            }
        },
        {
            'name': 'High Volatility',
            'metrics': {
                'volatility': decimal.Decimal('0.3'),
                'trade_success_rate': decimal.Decimal('0.6'),
                'pnl': decimal.Decimal('1000.00')
            },
            'historical': {
                'nav': [decimal.Decimal('10000000.00'), decimal.Decimal('10001000.00')],
                'pnl': [decimal.Decimal('0.00'), decimal.Decimal('1000.00')],
                'trades': [0, 2]
            }
        },
        {
            'name': 'Negative P&L',
            'metrics': {
                'volatility': decimal.Decimal('0.2'),
                'trade_success_rate': decimal.Decimal('0.4'),
                'pnl': decimal.Decimal('-2000.00')
            },
            'historical': {
                'nav': [decimal.Decimal('10000000.00'), decimal.Decimal('9998000.00')],
                'pnl': [decimal.Decimal('0.00'), decimal.Decimal('-2000.00')],
                'trades': [0, 1]
            }
        }
    ]
    
    for scenario in scenarios:
        print(f"📊 Scenario: {scenario['name']}")
        result = live_executor.adjust_trading_parameters(
            scenario['metrics'], scenario['historical']
        )
        
        print(f"   Adjustment Reason: {result['adjustment_reason']}")
        print(f"   Weighted Score: {result['weighted_score']:.4f}")
        print(f"   Real-time Score: {result['real_time_score']:.4f}")
        print(f"   Historical Score: {result['historical_score']:.4f}")
        if result['parameters']:
            print(f"   Parameters Adjusted: {result['parameters']}")
        else:
            print(f"   Parameters Adjusted: None")
        print()
    
    print(f"✅ Feedback loop demonstrated with {len(scenarios)} scenarios")
    print()

def demonstrate_live_simulation(live_executor):
    """Demonstrate live trading simulation with Ornstein-Uhlenbeck process."""
    print("📈 Demonstrating Live Trading Simulation")
    print("=" * 60)
    
    # Run simulation with different parameters
    simulation_params = [
        {
            'name': 'Normal Market Conditions',
            'cycles': 50,
            'volatility': decimal.Decimal('0.2'),
            'mean': decimal.Decimal('150.00'),
            'theta': decimal.Decimal('0.1'),
            'sigma': decimal.Decimal('0.2')
        },
        {
            'name': 'High Volatility Market',
            'cycles': 30,
            'volatility': decimal.Decimal('0.4'),
            'mean': decimal.Decimal('150.00'),
            'theta': decimal.Decimal('0.15'),
            'sigma': decimal.Decimal('0.4')
        }
    ]
    
    for params in simulation_params:
        print(f"🎯 Running Simulation: {params['name']}")
        print(f"   Cycles: {params['cycles']}")
        print(f"   Volatility: {params['volatility']}")
        print(f"   Mean Reversion: {params['theta']}")
        
        # Remove 'name' from params before passing to simulate_live_trading
        simulation_params_only = {k: v for k, v in params.items() if k != 'name'}
        result = live_executor.simulate_live_trading(**simulation_params_only)
        
        print(f"   ✅ Simulation completed in {result['execution_time']:.2f} seconds")
        print(f"   📊 Results:")
        print(f"      Total Trades: {result['trades']}")
        print(f"      Anomalies Detected: {len(result['anomalies'])}")
        print(f"      Repairs Applied: {result['repairs']}")
        print(f"      Final NAV: {result['nav'][-1]:,.2f}")
        print(f"      Final P&L: {result['pnl'][-1]:,.2f}")
        print()
    
    print(f"✅ Live simulation demonstrated with {len(simulation_params)} scenarios")
    print()

def demonstrate_post_trade_report(live_executor):
    """Demonstrate post-trade report generation."""
    print("📋 Demonstrating Post-Trade Report Generation")
    print("=" * 60)
    
    # Run a simulation to get data for the report
    print("🎯 Running simulation for report generation...")
    simulation_result = live_executor.simulate_live_trading(
        cycles=20,
        volatility=decimal.Decimal('0.25'),
        mean=decimal.Decimal('150.00'),
        theta=decimal.Decimal('0.1'),
        sigma=decimal.Decimal('0.25')
    )
    
    # Generate post-trade report
    report = live_executor.generate_post_trade_report(simulation_result)
    
    print(f"📊 Post-Trade Report Generated:")
    print(f"   Success Rate: {report['success_rate']:.2%}")
    print(f"   P&L Summary: {report['pnl_summary']:,.2f}")
    print(f"   Anomaly Impact: {report['anomaly_impact']:.2f}%")
    print(f"   Charts Generated: {len(report['charts'])}")
    
    # Display chart information
    print(f"   📈 Chart Details:")
    for chart_name, chart_config in report['charts'].items():
        print(f"      {chart_name}: {chart_config['type']} chart")
    
    print(f"   📊 Additional Metrics:")
    metrics = report['metrics']
    print(f"      Total Cycles: {metrics['total_cycles']}")
    print(f"      Average NAV: {metrics['avg_nav']:,.2f}")
    print(f"      NAV Volatility: {metrics['nav_volatility']:.4f}")
    print(f"      Repair Rate: {metrics['repair_rate']:.2%}")
    print()
    
    print(f"✅ Post-trade report generated successfully")
    print()

def demonstrate_deployment_checklist(live_executor):
    """Demonstrate deployment checklist generation."""
    print("📝 Demonstrating Deployment Checklist Generation")
    print("=" * 60)
    
    # Generate deployment checklist
    checklist_filename = 'live_trading_deployment_checklist.txt'
    live_executor.create_deployment_checklist(checklist_filename)
    
    print(f"📋 Deployment Checklist Generated: {checklist_filename}")
    
    # Read and display key sections
    with open(checklist_filename, 'r') as f:
        content = f.read()
    
    # Count checklist items
    technical_items = content.count('Technical Checklist') + content.count('Verify Bank module') + content.count('Verify PortfolioManager')
    operational_items = content.count('Operational Checklist') + content.count('Stakeholder') + content.count('Risk Management')
    
    print(f"   📊 Checklist Statistics:")
    print(f"      Technical Items: {technical_items}")
    print(f"      Operational Items: {operational_items}")
    print(f"      Total Content Length: {len(content):,} characters")
    
    # Display first few lines
    lines = content.split('\n')[:10]
    print(f"   📄 Preview:")
    for line in lines:
        if line.strip():
            print(f"      {line}")
    print(f"      ... (and {len(content.split(chr(10)))-10} more lines)")
    print()
    
    print(f"✅ Deployment checklist generated successfully")
    print()

def demonstrate_execution_summary(live_executor):
    """Demonstrate execution summary with recommendations."""
    print("📊 Demonstrating Execution Summary")
    print("=" * 60)
    
    # Get execution summary
    summary = live_executor.get_execution_summary()
    
    print(f"📈 Execution Summary:")
    print(f"   Total Trades: {summary['total_trades']}")
    print(f"   Success Rate: {summary['success_rate']:.2%}")
    print(f"   Anomalies Handled: {summary['anomalies_handled']:.2%}")
    print(f"   Average P&L: {summary['avg_pnl']:,.2f}")
    print(f"   Total Simulations: {summary['total_simulations']}")
    print(f"   Parameter Adjustments: {summary['parameter_adjustments']}")
    print(f"   Cache Hits: {summary['cache_hits']}")
    
    print(f"   💡 Recommendations:")
    for i, recommendation in enumerate(summary['recommendations'], 1):
        print(f"      {i}. {recommendation}")
    
    print()
    print(f"✅ Execution summary generated successfully")
    print()

def main():
    """Main demonstration function."""
    print("🚀 Live Trading Executor Demonstration")
    print("=" * 80)
    print("This demo showcases the Live Trading Executor module's capabilities:")
    print("• Feedback loop parameter adjustment with weighted averaging")
    print("• Ornstein-Uhlenbeck process simulation for realistic market conditions")
    print("• Post-trade analysis with 5 Chart.js visualizations")
    print("• Deployment checklist generation")
    print("• Comprehensive execution summary with recommendations")
    print()
    
    try:
        # Create demo system
        live_executor, portfolio, ai_trader = create_demo_system()
        
        # Demonstrate feedback loop
        demonstrate_feedback_loop(live_executor)
        
        # Demonstrate live simulation
        demonstrate_live_simulation(live_executor)
        
        # Demonstrate post-trade report
        demonstrate_post_trade_report(live_executor)
        
        # Demonstrate deployment checklist
        demonstrate_deployment_checklist(live_executor)
        
        # Demonstrate execution summary
        demonstrate_execution_summary(live_executor)
        
        # Final summary
        print("🎉 Live Trading Executor Demo Complete!")
        print("=" * 80)
        print("✅ All demonstrations completed successfully")
        print("📊 Key Features Demonstrated:")
        print("   • Adaptive parameter tuning with weighted averaging")
        print("   • Realistic market simulation using Ornstein-Uhlenbeck process")
        print("   • Comprehensive post-trade analysis and reporting")
        print("   • Production-ready deployment checklist")
        print("   • Intelligent execution summary with recommendations")
        print()
        print("🚀 The Live Trading Executor is ready for production deployment!")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
