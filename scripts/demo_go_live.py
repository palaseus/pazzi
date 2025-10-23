#!/usr/bin/env python3
"""
Go-Live Demonstration Script

This script demonstrates the complete live deployment orchestration system
for the hedge fund software suite. It showcases all 13 modules working
together in a production-like environment with real-time monitoring,
drift detection, and automated repair capabilities.

Demonstration Flow:
1. Initialize all 13 modules
2. Apply optimal parameters (ε=0.3, z=0.5)
3. Run comprehensive health check
4. Start live trading for 252 cycles
5. Stream real-time metrics to dual dashboards
6. Monitor for parameter drift and trigger repairs
7. Generate comprehensive Go-Live report
8. Perform graceful shutdown with audit export

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

import sys
import os
import time
import decimal
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
from src.trading.live_trading_executor import LiveTradingExecutor
from src.data.live_data_backtester import LiveDataBacktester
from src.deployment.live_orchestrator import LiveOrchestrator


def print_header(title: str):
    """Print formatted header."""
    print(f"\n{'='*80}")
    print(f"🚀 {title}")
    print(f"{'='*80}")


def print_step(step: str, status: str = "✓"):
    """Print formatted step."""
    print(f"{status} {step}")


def main():
    """Main demonstration function."""
    print_header("HEDGE FUND SOFTWARE SUITE - GO-LIVE DEMONSTRATION")
    print(f"Demo started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Step 1: Initialize Core Banking System
        print_header("STEP 1: CORE SYSTEM INITIALIZATION")
        print_step("Initializing core banking system...")
        bank = Bank()
        print_step("Core banking system initialized", "✓")
        
        # Step 2: Initialize Portfolio Management
        print_step("Initializing portfolio management system...")
        portfolio = PortfolioManager(bank, 'GO_LIVE_DEMO', decimal.Decimal('10000000'))
        
        # Add initial assets
        portfolio.add_asset('AAPL', decimal.Decimal('1000'), decimal.Decimal('150.00'))
        portfolio.add_asset('MSFT', decimal.Decimal('500'), decimal.Decimal('300.00'))
        portfolio.add_asset('GOOG', decimal.Decimal('200'), decimal.Decimal('2800.00'))
        portfolio.add_asset('TSLA', decimal.Decimal('300'), decimal.Decimal('250.00'))
        print_step(f"Portfolio initialized with 4 assets, NAV: ${portfolio.get_portfolio_value():,.2f}", "✓")
        
        # Step 3: Initialize Trading Systems
        print_step("Initializing statistical arbitrage trader...")
        pairs = [('AAPL', 'MSFT'), ('GOOG', 'TSLA')]
        stat_arb = StatArbTrader(bank, portfolio, pairs, decimal.Decimal('500000'))
        print_step(f"Statistical arbitrage trader initialized with {len(pairs)} pairs", "✓")
        
        # Step 4: Initialize AI Trading Agent
        print_step("Initializing AI trading agent...")
        risk_dashboard = RiskDashboard(bank, portfolio, stat_arb)
        performance_report = PerformanceReport(bank, portfolio, stat_arb, risk_dashboard)
        optimizer = PortfolioOptimizer(bank, portfolio, stat_arb, risk_dashboard, performance_report)
        ai_trader = AITrader(bank, portfolio, stat_arb, risk_dashboard, performance_report, optimizer)
        print_step("AI trading agent initialized with Q-learning", "✓")
        
        # Step 5: Initialize Monitoring and Repair Systems
        print_step("Initializing monitoring and repair systems...")
        monitor = Monitor(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer)
        repair_engine = RepairEngine(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor)
        print_step("Monitoring and repair systems initialized", "✓")
        
        # Step 6: Initialize Validation and Optimization Systems
        print_step("Initializing validation and optimization systems...")
        from src.validation.final_validator import FinalValidator
        final_validator = FinalValidator(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine)
        enhanced_demo = EnhancedDemo(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, final_validator)
        trade_optimizer = TradeOptimizer(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo)
        optimization_dashboard = OptimizationDashboard(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer)
        live_executor = LiveTradingExecutor(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer, optimization_dashboard)
        backtester = LiveDataBacktester(bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer, optimization_dashboard, live_executor)
        print_step("Validation and optimization systems initialized", "✓")
        
        # Step 7: Initialize Live Orchestrator
        print_header("STEP 2: LIVE ORCHESTRATOR INITIALIZATION")
        print_step("Initializing live deployment orchestrator...")
        orchestrator = LiveOrchestrator(
            bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report,
            optimizer, monitor, repair_engine, enhanced_demo, trade_optimizer,
            optimization_dashboard, live_executor, backtester
        )
        print_step("Live orchestrator initialized with all 13 modules", "✓")
        
        # Step 8: Apply Optimal Parameters
        print_header("STEP 3: OPTIMAL PARAMETER APPLICATION")
        print_step("Applying optimal parameters from backtesting (ε=0.3, z=0.5)...")
        param_result = orchestrator.apply_optimal_parameters()
        if param_result['status'] == 'success':
            print_step("Optimal parameters applied successfully", "✓")
            print(f"  - Epsilon: {param_result['applied_parameters']['epsilon']}")
            print(f"  - Z-Threshold: {param_result['applied_parameters']['z_threshold']}")
            print(f"  - Reward Weights: PnL={param_result['applied_parameters']['reward_weights']['pnl']}, VaR={param_result['applied_parameters']['reward_weights']['var']}, Costs={param_result['applied_parameters']['reward_weights']['costs']}")
        else:
            print_step(f"Parameter application failed: {param_result.get('error', 'Unknown error')}", "❌")
            return False
        
        # Step 9: Run Health Check
        print_header("STEP 4: SYSTEM HEALTH VALIDATION")
        print_step("Running comprehensive health check across all 13 modules...")
        health_status = orchestrator.run_health_check()
        
        healthy_modules = sum(1 for status in health_status.values() if status)
        total_modules = len(health_status) - 1  # Exclude 'overall' from count
        
        if health_status['overall']:
            print_step(f"All {total_modules} modules healthy - System ready for live trading", "✓")
        else:
            print_step(f"Only {healthy_modules}/{total_modules} modules healthy - System not ready", "❌")
            print("Unhealthy modules:")
            for module, status in health_status.items():
                if module != 'overall' and not status:
                    print(f"  - {module}: ❌")
            return False
        
        # Step 10: Start Live Trading
        print_header("STEP 5: LIVE TRADING EXECUTION")
        print_step("Starting live trading with Ornstein-Uhlenbeck simulation...")
        trading_thread = orchestrator.start_live_trading(cycles=252)
        print_step(f"Live trading started - Thread ID: {trading_thread.ident}", "✓")
        
        # Step 11: Start Dashboard Streaming
        print_step("Starting real-time dashboard streaming...")
        orchestrator.stream_to_dashboard()
        print_step("Dashboard streaming active - Updates every 5 seconds", "✓")
        
        # Step 12: Monitor and Report Progress
        print_header("STEP 6: LIVE MONITORING AND DRIFT DETECTION")
        print_step("Monitoring system performance and parameter drift...")
        
        # Monitor for a short period
        monitoring_duration = 30  # 30 seconds for demo
        start_time = time.time()
        
        while time.time() - start_time < monitoring_duration:
            # Check system status
            status = orchestrator.get_system_status()
            
            # Monitor drift
            orchestrator.monitor_drift_and_repair()
            
            # Print progress
            elapsed = int(time.time() - start_time)
            remaining = monitoring_duration - elapsed
            print(f"\r  Monitoring progress: {elapsed}s elapsed, {remaining}s remaining...", end='', flush=True)
            
            time.sleep(1)
        
        print(f"\n✓ Monitoring completed - {monitoring_duration} seconds")
        
        # Step 13: Generate Go-Live Report
        print_header("STEP 7: GO-LIVE REPORT GENERATION")
        print_step("Generating comprehensive Go-Live report...")
        orchestrator.generate_go_live_report()
        print_step("Go-Live report generated: docs/reports/GO_LIVE_REPORT.html", "✓")
        
        # Step 14: Display Final Status
        print_header("STEP 8: FINAL SYSTEM STATUS")
        final_status = orchestrator.get_system_status()
        
        print(f"System Status:")
        print(f"  - Live Trading: {'Active' if final_status['is_live'] else 'Inactive'}")
        print(f"  - Start Time: {final_status.get('start_time', 'N/A')}")
        print(f"  - Health Status: {sum(1 for s in final_status['health_status'].values() if s)}/{len(final_status['health_status'])-1} modules healthy")
        print(f"  - Trading Summary: {final_status['trading_summary']}")
        print(f"  - Performance History: {final_status['performance_history']}")
        
        # Step 15: Graceful Shutdown
        print_header("STEP 9: GRACEFUL SHUTDOWN")
        print_step("Initiating graceful shutdown...")
        orchestrator.shutdown_gracefully()
        print_step("Graceful shutdown completed", "✓")
        
        # Final Summary
        print_header("DEMONSTRATION COMPLETED SUCCESSFULLY")
        print("✅ All 13 modules operational and integrated")
        print("✅ Optimal parameters applied and validated")
        print("✅ Live trading executed with Ornstein-Uhlenbeck simulation")
        print("✅ Real-time monitoring and drift detection active")
        print("✅ Dual dashboard streaming operational")
        print("✅ Go-Live report generated for stakeholder approval")
        print("✅ Graceful shutdown with audit trail export")
        
        print(f"\nKey Files Generated:")
        print(f"  - docs/reports/GO_LIVE_REPORT.html (Stakeholder report)")
        print(f"  - docs/reports/live_monitoring_dashboard.html (Real-time monitoring)")
        print(f"  - docs/reports/final_audit_export.json (Audit trail)")
        
        print(f"\nNext Steps:")
        print(f"  1. Review Go-Live report with stakeholders")
        print(f"  2. Obtain required approvals and signatures")
        print(f"  3. Execute production deployment")
        print(f"  4. Monitor live trading performance")
        print(f"  5. Adjust parameters based on real market conditions")
        
        print(f"\nDemo completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        return True
        
    except Exception as e:
        print_header("DEMONSTRATION FAILED")
        print(f"❌ Error during demonstration: {e}")
        print(f"Error type: {type(e).__name__}")
        
        # Attempt graceful shutdown if orchestrator exists
        try:
            if 'orchestrator' in locals():
                orchestrator.shutdown_gracefully()
        except:
            pass
        
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
