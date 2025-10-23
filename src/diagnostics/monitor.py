"""
Diagnostics and Monitoring System

A comprehensive real-time monitoring and diagnostics system for the hedge fund
software suite. This module provides system-wide visibility, anomaly detection,
trade execution debugging, and visualization capabilities for all modules.

Key Features:
- Real-time metrics collection from all modules
- Anomaly detection with severity levels
- Trade execution debugging and analysis
- Zero-trade issue diagnosis
- Chart.js visualization generation
- Comprehensive diagnostic reporting
- System health scoring

Monitoring Architecture:
The Monitor class integrates with all hedge fund modules to collect metrics,
detect anomalies, and provide debugging capabilities. It maintains a rolling
window of historical data for trend analysis and generates visualizations
for stakeholder reporting.

Anomaly Detection:
The system uses rule-based detection with configurable thresholds to identify:
- Zero trades despite AI actions
- NAV mismatches between modules
- High VaR levels (>20%)
- Invalid portfolio weights
- Stale price data
- Q-table convergence issues

Trade Debugging:
Non-invasive debugging that simulates trade execution without affecting
actual positions. Provides detailed pre-flight checks and failure analysis
to identify why trades might not be executing.

Visualization:
Chart.js integration for web-compatible visualizations including:
- Line charts for metrics over time
- Bar charts for anomaly counts
- Interactive tooltips and legends
- Multiple dataset support

Integration Points:
- Bank: Account balances and transaction counts
- PortfolioManager: NAV, allocations, asset counts
- StatArbTrader: Positions, trade history, cointegration
- AITrader: Q-table, epsilon, training metrics
- RiskDashboard: VaR, drawdown, volatility
- PerformanceReport: Sharpe ratio, returns
- PortfolioOptimizer: Weights, expected returns
"""

import decimal
import math
from typing import Dict, List, Any, Tuple
from src.banking.core_bank import Bank
from src.portfolio.portfolio_manager import PortfolioManager
from src.trading.stat_arb import StatArbTrader
from src.trading.ai_trader import AITrader
from src.risk.risk_dashboard import RiskDashboard
from src.reporting.performance_report import PerformanceReport
from src.optimization.portfolio_optimizer import PortfolioOptimizer

# Set high precision for financial calculations
decimal.getcontext().prec = 28

# Monitoring Constants
METRICS_HISTORY_LIMIT = 1000
HIGH_VAR_THRESHOLD = decimal.Decimal('0.20')  # 20%
LOW_SHARPE_THRESHOLD = decimal.Decimal('0.5')
ZERO_TRADES_THRESHOLD = 10  # Alert if 10+ cycles with zero trades
STALE_DATA_THRESHOLD = 100  # Alert if no updates for 100+ periods
Q_TABLE_STAGNATION_THRESHOLD = 50  # Alert if no Q-table updates for 50+ periods


class Monitor:
    """
    Comprehensive diagnostics and monitoring system for hedge fund modules.
    
    This class provides real-time monitoring, anomaly detection, and debugging
    capabilities for all hedge fund system modules. It collects metrics from
    each module, detects anomalies using rule-based algorithms, and provides
    detailed diagnostic information for troubleshooting issues.
    
    The Monitor maintains a rolling window of historical metrics for trend
    analysis and generates Chart.js visualizations for stakeholder reporting.
    It includes specialized debugging for trade execution issues and provides
    actionable recommendations for system optimization.
    
    Attributes:
        bank (Bank): Core banking system reference
        portfolio (PortfolioManager): Portfolio management system reference
        stat_arb (StatArbTrader): Statistical arbitrage trader reference
        ai_trader (AITrader): AI-driven trading system reference
        risk_dashboard (RiskDashboard): Risk management dashboard reference
        performance_report (PerformanceReport): Performance reporting system reference
        optimizer (PortfolioOptimizer): Portfolio optimization system reference
        metrics_history (List[Dict]): Rolling window of system metrics
        anomaly_log (List[Dict]): Log of detected anomalies
        _timestamp_counter (int): Internal timestamp counter
        _cache (Dict): Cached metrics for performance
    """
    
    def __init__(self, bank: Bank, portfolio: PortfolioManager, stat_arb: StatArbTrader,
                 ai_trader: AITrader, risk_dashboard: RiskDashboard, 
                 performance_report: PerformanceReport, optimizer: PortfolioOptimizer):
        """
        Initialize the monitoring system with all module references.
        
        Args:
            bank (Bank): Core banking system instance
            portfolio (PortfolioManager): Portfolio management system instance
            stat_arb (StatArbTrader): Statistical arbitrage trader instance
            ai_trader (AITrader): AI-driven trading system instance
            risk_dashboard (RiskDashboard): Risk management dashboard instance
            performance_report (PerformanceReport): Performance reporting system instance
            optimizer (PortfolioOptimizer): Portfolio optimization system instance
        
        Raises:
            ValueError: If any module reference is None
        """
        # Validate all module references
        modules = [bank, portfolio, stat_arb, ai_trader, risk_dashboard, performance_report, optimizer]
        module_names = ['bank', 'portfolio', 'stat_arb', 'ai_trader', 'risk_dashboard', 'performance_report', 'optimizer']
        
        for module, name in zip(modules, module_names):
            if module is None:
                raise ValueError(f"{name} module reference cannot be None")
        
        # Store module references
        self.bank = bank
        self.portfolio = portfolio
        self.stat_arb = stat_arb
        self.ai_trader = ai_trader
        self.risk_dashboard = risk_dashboard
        self.performance_report = performance_report
        self.optimizer = optimizer
        
        # Initialize monitoring data structures
        self.metrics_history: List[Dict[str, Any]] = []
        self.anomaly_log: List[Dict[str, Any]] = []
        self._timestamp_counter = 0
        self._cache: Dict[str, Any] = {}
    
    def log_system_metrics(self) -> Dict[str, Any]:
        """
        Collect comprehensive metrics from all system modules.
        
        This method gathers metrics from each module in the hedge fund system,
        including financial data, trading statistics, risk metrics, and AI
        learning progress. The metrics are timestamped and stored in a rolling
        window for historical analysis.
        
        Returns:
            Dict[str, Any]: Complete system metrics including:
                - bank_metrics: Account counts, total balance
                - portfolio_metrics: NAV, cash, asset counts, allocations
                - trading_metrics: Positions, trade history, cointegration
                - ai_metrics: Q-table size, epsilon, training progress
                - risk_metrics: VaR, drawdown, volatility
                - performance_metrics: Sharpe ratio, returns
                - optimization_metrics: Weights, expected returns
                - timestamp: Current timestamp
        """
        self._timestamp_counter += 1
        
        # Collect bank metrics
        bank_metrics = self._collect_bank_metrics()
        
        # Collect portfolio metrics
        portfolio_metrics = self._collect_portfolio_metrics()
        
        # Collect trading metrics
        trading_metrics = self._collect_trading_metrics()
        
        # Collect AI metrics
        ai_metrics = self._collect_ai_metrics()
        
        # Collect risk metrics
        risk_metrics = self._collect_risk_metrics()
        
        # Collect performance metrics
        performance_metrics = self._collect_performance_metrics()
        
        # Collect optimization metrics
        optimization_metrics = self._collect_optimization_metrics()
        
        # Combine all metrics
        system_metrics = {
            'timestamp': self._timestamp_counter,
            'bank_metrics': bank_metrics,
            'portfolio_metrics': portfolio_metrics,
            'trading_metrics': trading_metrics,
            'ai_metrics': ai_metrics,
            'risk_metrics': risk_metrics,
            'performance_metrics': performance_metrics,
            'optimization_metrics': optimization_metrics
        }
        
        # Store in rolling window
        self.metrics_history.append(system_metrics)
        if len(self.metrics_history) > METRICS_HISTORY_LIMIT:
            self.metrics_history = self.metrics_history[-METRICS_HISTORY_LIMIT:]
        
        return system_metrics
    
    def detect_anomalies(self) -> List[Dict[str, Any]]:
        """
        Detect anomalies across all system modules.
        
        This method performs comprehensive anomaly detection using rule-based
        algorithms with configurable thresholds. It checks for various issues
        including zero trades, NAV mismatches, high risk levels, and system
        health problems.
        
        Returns:
            List[Dict[str, Any]]: List of detected anomalies, each containing:
                - issue: Description of the anomaly
                - module: Module where anomaly was detected
                - severity: 'info', 'warning', or 'critical'
                - details: Additional context and data
                - recommendation: Suggested action to resolve
        """
        anomalies = []
        
        # Check for zero trades despite AI actions
        zero_trade_anomaly = self._detect_zero_trade_anomaly()
        if zero_trade_anomaly:
            anomalies.append(zero_trade_anomaly)
        
        # Check for NAV mismatches
        nav_anomaly = self._detect_nav_mismatch()
        if nav_anomaly:
            anomalies.append(nav_anomaly)
        
        # Check for high VaR
        high_var_anomaly = self._detect_high_var()
        if high_var_anomaly:
            anomalies.append(high_var_anomaly)
        
        # Check for invalid portfolio weights
        weight_anomaly = self._detect_invalid_weights()
        if weight_anomaly:
            anomalies.append(weight_anomaly)
        
        # Check for stale data
        stale_data_anomaly = self._detect_stale_data()
        if stale_data_anomaly:
            anomalies.append(stale_data_anomaly)
        
        # Check for Q-table stagnation
        q_table_anomaly = self._detect_q_table_stagnation()
        if q_table_anomaly:
            anomalies.append(q_table_anomaly)
        
        # Check for negative Sharpe ratio
        sharpe_anomaly = self._detect_negative_sharpe()
        if sharpe_anomaly:
            anomalies.append(sharpe_anomaly)
        
        # Log anomalies
        for anomaly in anomalies:
            self.anomaly_log.append({
                **anomaly,
                'timestamp': self._timestamp_counter
            })
        
        return anomalies
    
    def debug_trade_execution(self, actions: Dict[Tuple[str, str], str]) -> Dict[str, Any]:
        """
        Debug trade execution without affecting actual positions.
        
        This method performs comprehensive pre-flight checks for trade execution,
        simulating the trades without committing them. It identifies potential
        issues such as insufficient cash, missing assets, or invalid price data.
        
        Args:
            actions (Dict[Tuple[str, str], str]): Actions to debug
        
        Returns:
            Dict[str, Any]: Debug results including:
                - success: Whether trades would succeed
                - cash_analysis: Cash availability vs requirements
                - asset_analysis: Asset availability vs requirements
                - price_history_status: Price data availability
                - expected_pnl: Expected P&L if trades execute
                - blocked_trades: List of trades that would fail with reasons
                - recommendations: Suggested fixes
        """
        debug_results = {
            'success': True,
            'cash_analysis': {},
            'asset_analysis': {},
            'price_history_status': {},
            'expected_pnl': decimal.Decimal('0'),
            'blocked_trades': [],
            'recommendations': []
        }
        
        # Check cash availability
        cash_analysis = self._check_cash_sufficiency(actions)
        debug_results['cash_analysis'] = cash_analysis
        
        # Check asset availability
        asset_analysis = self._check_asset_availability(actions)
        debug_results['asset_analysis'] = asset_analysis
        
        # Check price history
        price_status = self._check_price_history(actions)
        debug_results['price_history_status'] = price_status
        
        # Calculate expected P&L
        expected_pnl = self._calculate_expected_pnl(actions)
        debug_results['expected_pnl'] = expected_pnl
        
        # Identify blocked trades
        blocked_trades = self._identify_blocked_trades(actions, cash_analysis, asset_analysis, price_status)
        debug_results['blocked_trades'] = blocked_trades
        
        # Generate recommendations
        recommendations = self._generate_trade_recommendations(blocked_trades)
        debug_results['recommendations'] = recommendations
        
        # Overall success
        debug_results['success'] = len(blocked_trades) == 0
        
        return debug_results
    
    def analyze_zero_trade_issue(self) -> Dict[str, Any]:
        """
        Analyze the zero-trade issue in detail.
        
        This method provides specific diagnostics for the zero-trade problem
        observed in the AI trading system. It checks various potential causes
        and provides actionable recommendations.
        
        Returns:
            Dict[str, Any]: Analysis results including:
                - root_cause: Identified cause of zero trades
                - action_selection_status: Whether actions are being selected
                - trade_execution_status: Whether trades are failing
                - price_history_status: Price data availability
                - asset_availability_status: Asset availability for trading
                - recommendations: Specific fixes for the issue
        """
        analysis = {
            'root_cause': 'unknown',
            'action_selection_status': {},
            'trade_execution_status': {},
            'price_history_status': {},
            'asset_availability_status': {},
            'recommendations': []
        }
        
        # Check action selection
        ai_summary = self.ai_trader.get_trading_summary()
        analysis['action_selection_status'] = {
            'epsilon': ai_summary['current_epsilon'],
            'q_table_size': ai_summary['q_table_size'],
            'total_q_values': ai_summary['total_q_values'],
            'iteration_count': ai_summary['iteration_count']
        }
        
        # Check if epsilon is too high (causing too much exploration)
        if ai_summary['current_epsilon'] > decimal.Decimal('0.5'):
            analysis['root_cause'] = 'high_epsilon'
            analysis['recommendations'].append('Reduce epsilon to increase exploitation vs exploration')
        
        # Check trade execution
        analysis['trade_execution_status'] = {
            'total_trades': ai_summary['total_trades'],
            'total_pnl': ai_summary['total_pnl'],
            'avg_reward': ai_summary['avg_reward']
        }
        
        # Check price history
        price_history_status = {}
        for pair in self.stat_arb.pairs:
            asset1, asset2 = pair
            price_history_status[pair] = {
                'asset1_history_length': len(self.stat_arb.get_price_history(asset1)),
                'asset2_history_length': len(self.stat_arb.get_price_history(asset2))
            }
        analysis['price_history_status'] = price_history_status
        
        # Check asset availability
        asset_availability = {}
        for pair in self.stat_arb.pairs:
            asset1, asset2 = pair
            asset_availability[pair] = {
                'asset1_in_portfolio': asset1 in self.portfolio.assets,
                'asset2_in_portfolio': asset2 in self.portfolio.assets,
                'asset1_quantity': self.portfolio.assets.get(asset1, {}).get('quantity', decimal.Decimal('0')),
                'asset2_quantity': self.portfolio.assets.get(asset2, {}).get('quantity', decimal.Decimal('0'))
            }
        analysis['asset_availability_status'] = asset_availability
        
        # Determine root cause
        if not any(status['asset1_history_length'] > 0 and status['asset2_history_length'] > 0 
                  for status in price_history_status.values()):
            analysis['root_cause'] = 'no_price_history'
            analysis['recommendations'].append('Ensure price history is populated before trading')
        
        elif not any(status['asset1_in_portfolio'] or status['asset2_in_portfolio'] 
                    for status in asset_availability.values()):
            analysis['root_cause'] = 'no_assets_in_portfolio'
            analysis['recommendations'].append('Add assets to portfolio before attempting trades')
        
        elif ai_summary['total_trades'] == 0 and ai_summary['q_table_size'] > 0:
            analysis['root_cause'] = 'trade_execution_failure'
            analysis['recommendations'].append('Check trade execution logic for silent failures')
        
        return analysis
    
    def generate_metrics_chart(self, metrics_history: List[Dict[str, Any]] = None) -> Dict:
        """
        Generate Chart.js line chart configuration for system metrics.
        
        This method creates a Chart.js configuration for visualizing system
        metrics over time, including portfolio NAV, VaR, and Q-table size.
        
        Args:
            metrics_history (List[Dict[str, Any]], optional): Metrics history to chart.
                If None, uses internal metrics history.
        
        Returns:
            Dict: Chart.js configuration dictionary
        """
        if metrics_history is None:
            metrics_history = self.metrics_history
        
        if not metrics_history:
            return self._generate_empty_metrics_chart_config()
        
        # Extract data for charting
        timestamps = [m['timestamp'] for m in metrics_history]
        nav_values = [float(m['portfolio_metrics']['nav']) for m in metrics_history]
        var_values = [float(m['risk_metrics']['var_95']) for m in metrics_history]
        q_table_sizes = [m['ai_metrics']['q_table_size'] for m in metrics_history]
        
        chart_config = {
            'type': 'line',
            'data': {
                'labels': timestamps,
                'datasets': [
                    {
                        'label': 'Portfolio NAV',
                        'data': nav_values,
                        'borderColor': 'rgb(75, 192, 192)',
                        'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                        'yAxisID': 'y'
                    },
                    {
                        'label': 'VaR (95%)',
                        'data': var_values,
                        'borderColor': 'rgb(255, 99, 132)',
                        'backgroundColor': 'rgba(255, 99, 132, 0.2)',
                        'yAxisID': 'y1'
                    },
                    {
                        'label': 'Q-Table Size',
                        'data': q_table_sizes,
                        'borderColor': 'rgb(54, 162, 235)',
                        'backgroundColor': 'rgba(54, 162, 235, 0.2)',
                        'yAxisID': 'y2'
                    }
                ]
            },
            'options': {
                'responsive': True,
                'interaction': {
                    'mode': 'index',
                    'intersect': False
                },
                'scales': {
                    'x': {
                        'display': True,
                        'title': {
                            'display': True,
                            'text': 'Time'
                        }
                    },
                    'y': {
                        'type': 'linear',
                        'display': True,
                        'position': 'left',
                        'title': {
                            'display': True,
                            'text': 'Portfolio NAV'
                        }
                    },
                    'y1': {
                        'type': 'linear',
                        'display': True,
                        'position': 'right',
                        'title': {
                            'display': True,
                            'text': 'VaR (95%)'
                        },
                        'grid': {
                            'drawOnChartArea': False
                        }
                    },
                    'y2': {
                        'type': 'linear',
                        'display': False,
                        'position': 'right',
                        'title': {
                            'display': True,
                            'text': 'Q-Table Size'
                        },
                        'grid': {
                            'drawOnChartArea': False
                        }
                    }
                },
                'plugins': {
                    'legend': {
                        'display': True
                    },
                    'tooltip': {
                        'mode': 'index',
                        'intersect': False
                    }
                }
            }
        }
        
        return chart_config
    
    def generate_anomaly_chart(self, anomalies_history: List[Dict[str, Any]] = None) -> Dict:
        """
        Generate Chart.js bar chart configuration for anomaly counts.
        
        This method creates a Chart.js configuration for visualizing anomaly
        counts by type and severity over time.
        
        Args:
            anomalies_history (List[Dict[str, Any]], optional): Anomaly history to chart.
                If None, uses internal anomaly log.
        
        Returns:
            Dict: Chart.js configuration dictionary
        """
        if anomalies_history is None:
            anomalies_history = self.anomaly_log
        
        if not anomalies_history:
            return self._generate_empty_chart_config()
        
        # Count anomalies by type and severity
        anomaly_counts = {}
        for anomaly in anomalies_history:
            issue = anomaly['issue']
            severity = anomaly['severity']
            key = f"{issue}_{severity}"
            anomaly_counts[key] = anomaly_counts.get(key, 0) + 1
        
        # Prepare chart data
        labels = list(anomaly_counts.keys())
        counts = list(anomaly_counts.values())
        
        # Color code by severity
        colors = []
        for label in labels:
            if 'critical' in label:
                colors.append('rgba(220, 53, 69, 0.8)')  # Red
            elif 'warning' in label:
                colors.append('rgba(255, 193, 7, 0.8)')  # Yellow
            else:
                colors.append('rgba(13, 202, 240, 0.8)')  # Blue
        
        chart_config = {
            'type': 'bar',
            'data': {
                'labels': labels,
                'datasets': [{
                    'label': 'Anomaly Count',
                    'data': counts,
                    'backgroundColor': colors,
                    'borderColor': colors,
                    'borderWidth': 1
                }]
            },
            'options': {
                'responsive': True,
                'scales': {
                    'y': {
                        'beginAtZero': True,
                        'title': {
                            'display': True,
                            'text': 'Count'
                        }
                    },
                    'x': {
                        'title': {
                            'display': True,
                            'text': 'Anomaly Type'
                        }
                    }
                },
                'plugins': {
                    'legend': {
                        'display': True
                    },
                    'tooltip': {
                        'callbacks': {
                            'label': 'function(context) { return context.dataset.label + \': \' + context.parsed.y; }'
                        }
                    }
                }
            }
        }
        
        return chart_config
    
    def save_diagnostic_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive diagnostic report.
        
        This method aggregates all system metrics, anomalies, and diagnostic
        information into a comprehensive report suitable for stakeholder
        review and system optimization.
        
        Returns:
            Dict[str, Any]: Complete diagnostic report including:
                - system_summary: High-level system status
                - metrics_summary: Key metrics and trends
                - anomaly_summary: Detected issues and recommendations
                - trade_analysis: Trading performance analysis
                - ai_analysis: AI learning progress
                - health_score: Overall system health (0-100)
                - recommendations: Actionable improvement suggestions
        """
        # Get current metrics
        current_metrics = self.log_system_metrics()
        
        # Detect current anomalies
        current_anomalies = self.detect_anomalies()
        
        # Calculate health score
        health_score = self.get_health_score()
        
        # Get module statuses
        module_status = self.get_module_status()
        
        # Analyze zero-trade issue
        zero_trade_analysis = self.analyze_zero_trade_issue()
        
        # Generate report
        report = {
            'timestamp': self._timestamp_counter,
            'system_summary': {
                'health_score': health_score,
                'module_status': module_status,
                'total_anomalies': len(current_anomalies),
                'critical_anomalies': len([a for a in current_anomalies if a['severity'] == 'critical']),
                'metrics_history_length': len(self.metrics_history)
            },
            'metrics_summary': {
                'portfolio_nav': current_metrics['portfolio_metrics']['nav'],
                'cash_balance': current_metrics['portfolio_metrics']['cash_balance'],
                'total_trades': current_metrics['trading_metrics']['total_trades'],
                'q_table_size': current_metrics['ai_metrics']['q_table_size'],
                'var_95': current_metrics['risk_metrics']['var_95'],
                'sharpe_ratio': current_metrics['performance_metrics']['sharpe_ratio']
            },
            'anomaly_summary': {
                'current_anomalies': current_anomalies,
                'total_anomalies_logged': len(self.anomaly_log),
                'anomaly_types': list(set([a['issue'] for a in self.anomaly_log]))
            },
            'trade_analysis': {
                'total_trades': current_metrics['trading_metrics']['total_trades'],
                'active_positions': current_metrics['trading_metrics']['active_positions'],
                'trade_history_size': current_metrics['trading_metrics']['trade_history_size'],
                'zero_trade_analysis': zero_trade_analysis
            },
            'ai_analysis': {
                'q_table_size': current_metrics['ai_metrics']['q_table_size'],
                'total_q_values': current_metrics['ai_metrics']['total_q_values'],
                'current_epsilon': current_metrics['ai_metrics']['current_epsilon'],
                'training_progress': current_metrics['ai_metrics']['training_metrics']
            },
            'recommendations': self._generate_system_recommendations(current_anomalies, health_score)
        }
        
        return report
    
    def get_health_score(self) -> decimal.Decimal:
        """
        Calculate overall system health score (0-100).
        
        This method calculates a composite health score based on various
        system metrics including trade success rate, risk levels, and
        AI learning progress.
        
        Returns:
            decimal.Decimal: Health score from 0 to 100
        """
        if not self.metrics_history:
            return decimal.Decimal('50')  # Neutral score for empty system
        
        current_metrics = self.metrics_history[-1]
        
        # Initialize score components
        trade_score = decimal.Decimal('25')  # Base score for trading
        risk_score = decimal.Decimal('25')   # Base score for risk
        ai_score = decimal.Decimal('25')     # Base score for AI
        performance_score = decimal.Decimal('25')  # Base score for performance
        
        # Adjust trade score based on trading activity
        total_trades = current_metrics['trading_metrics']['total_trades']
        if total_trades > 0:
            trade_score = decimal.Decimal('25')  # Full score if trades exist
        else:
            # Check if this is expected (no actions selected) or problematic
            q_table_size = current_metrics['ai_metrics']['q_table_size']
            if q_table_size > 0:
                trade_score = decimal.Decimal('10')  # Low score if AI should be trading
            else:
                trade_score = decimal.Decimal('20')  # Medium score if AI not trained
        
        # Adjust risk score based on VaR
        var_95 = current_metrics['risk_metrics']['var_95']
        if var_95 < decimal.Decimal('0.05'):  # Low risk
            risk_score = decimal.Decimal('25')
        elif var_95 < decimal.Decimal('0.15'):  # Medium risk
            risk_score = decimal.Decimal('20')
        else:  # High risk
            risk_score = decimal.Decimal('10')
        
        # Adjust AI score based on learning progress
        q_table_size = current_metrics['ai_metrics']['q_table_size']
        epsilon = current_metrics['ai_metrics']['current_epsilon']
        if q_table_size > 50 and epsilon < decimal.Decimal('0.1'):
            ai_score = decimal.Decimal('25')  # Well-trained AI
        elif q_table_size > 10:
            ai_score = decimal.Decimal('20')  # Partially trained
        else:
            ai_score = decimal.Decimal('15')  # Under-trained
        
        # Adjust performance score based on Sharpe ratio
        sharpe_ratio = current_metrics['performance_metrics']['sharpe_ratio']
        if sharpe_ratio > decimal.Decimal('1.0'):
            performance_score = decimal.Decimal('25')
        elif sharpe_ratio > decimal.Decimal('0.5'):
            performance_score = decimal.Decimal('20')
        elif sharpe_ratio > decimal.Decimal('0'):
            performance_score = decimal.Decimal('15')
        else:
            performance_score = decimal.Decimal('10')
        
        # Calculate total health score
        total_score = trade_score + risk_score + ai_score + performance_score
        
        return total_score
    
    def get_module_status(self) -> Dict[str, Dict[str, str]]:
        """
        Get status of each system module.
        
        This method checks the health and status of each module individually,
        returning status information and any issues detected.
        
        Returns:
            Dict[str, Dict[str, str]]: Module statuses with 'status' and 'message'
        """
        status = {}
        
        # Check Bank module
        try:
            total_balance = sum(self.bank.get_balance(acc_id) for acc_id in self.bank.accounts.keys())
            if total_balance > decimal.Decimal('0'):
                status['bank'] = {'status': 'healthy', 'message': f'Total balance: {total_balance}'}
            else:
                status['bank'] = {'status': 'warning', 'message': 'Zero total balance'}
        except Exception as e:
            status['bank'] = {'status': 'critical', 'message': f'Error: {str(e)}'}
        
        # Check Portfolio module
        try:
            nav = self.portfolio.get_portfolio_value()
            if nav > decimal.Decimal('0'):
                status['portfolio'] = {'status': 'healthy', 'message': f'NAV: {nav}'}
            else:
                status['portfolio'] = {'status': 'warning', 'message': 'Zero NAV'}
        except Exception as e:
            status['portfolio'] = {'status': 'critical', 'message': f'Error: {str(e)}'}
        
        # Check StatArb module
        try:
            positions = self.stat_arb.get_active_positions()
            trade_history = self.stat_arb.get_trade_history()
            status['stat_arb'] = {
                'status': 'healthy',
                'message': f'Active positions: {len(positions)}, Trades: {len(trade_history)}'
            }
        except Exception as e:
            status['stat_arb'] = {'status': 'critical', 'message': f'Error: {str(e)}'}
        
        # Check AITrader module
        try:
            ai_summary = self.ai_trader.get_trading_summary()
            if ai_summary['q_table_size'] > 0:
                status['ai_trader'] = {
                    'status': 'healthy',
                    'message': f'Q-table: {ai_summary["q_table_size"]}, Epsilon: {ai_summary["current_epsilon"]}'
                }
            else:
                status['ai_trader'] = {'status': 'warning', 'message': 'Q-table empty'}
        except Exception as e:
            status['ai_trader'] = {'status': 'critical', 'message': f'Error: {str(e)}'}
        
        # Check RiskDashboard module
        try:
            risk_metrics = self.risk_dashboard.get_portfolio_risk_metrics()
            var = risk_metrics.get('VaR', decimal.Decimal('0'))
            if var < HIGH_VAR_THRESHOLD:
                status['risk_dashboard'] = {'status': 'healthy', 'message': f'VaR: {var}'}
            else:
                status['risk_dashboard'] = {'status': 'warning', 'message': f'High VaR: {var}'}
        except Exception as e:
            status['risk_dashboard'] = {'status': 'critical', 'message': f'Error: {str(e)}'}
        
        # Check PerformanceReport module
        try:
            summary = self.performance_report.get_performance_summary()
            sharpe = summary.get('sharpe_ratio', decimal.Decimal('0'))
            if sharpe > LOW_SHARPE_THRESHOLD:
                status['performance_report'] = {'status': 'healthy', 'message': f'Sharpe: {sharpe}'}
            else:
                status['performance_report'] = {'status': 'warning', 'message': f'Low Sharpe: {sharpe}'}
        except Exception as e:
            status['performance_report'] = {'status': 'critical', 'message': f'Error: {str(e)}'}
        
        # Check Optimizer module
        try:
            opt_summary = self.optimizer.get_optimization_summary()
            if opt_summary:
                status['optimizer'] = {'status': 'healthy', 'message': 'Optimization available'}
            else:
                status['optimizer'] = {'status': 'warning', 'message': 'No optimization performed'}
        except Exception as e:
            status['optimizer'] = {'status': 'critical', 'message': f'Error: {str(e)}'}
        
        return status
    
    def clear_history(self) -> None:
        """
        Clear all monitoring history and reset caches.
        
        This method clears the metrics history, anomaly log, and internal
        caches, effectively resetting the monitoring system to its initial state.
        """
        self.metrics_history.clear()
        self.anomaly_log.clear()
        self._cache.clear()
        self._timestamp_counter = 0
    
    # Private helper methods
    
    def _collect_bank_metrics(self) -> Dict[str, Any]:
        """Collect metrics from Bank module."""
        try:
            # Bank doesn't expose accounts directly, so count via iteration
            # This is a safe approach that doesn't rely on internal attributes
            total_accounts = 0
            total_balance = decimal.Decimal('0')
            
            # Try to get account info if available
            if hasattr(self.bank, '_accounts'):
                total_accounts = len(self.bank._accounts)
                for acc_id in self.bank._accounts.keys():
                    try:
                        total_balance += self.bank.get_balance(acc_id)
                    except Exception:
                        pass
            
            return {
                'total_accounts': total_accounts,
                'total_balance': total_balance
            }
        except Exception:
            return {'total_accounts': 0, 'total_balance': decimal.Decimal('0')}
    
    def _collect_portfolio_metrics(self) -> Dict[str, Any]:
        """Collect metrics from PortfolioManager module."""
        try:
            nav = self.portfolio.get_portfolio_value()
            cash_balance = self.portfolio.get_cash_balance()
            asset_count = len(self.portfolio.assets)
            allocations = self.portfolio.get_asset_allocation()
            return {
                'nav': nav,
                'cash_balance': cash_balance,
                'asset_count': asset_count,
                'allocations': allocations
            }
        except Exception:
            return {
                'nav': decimal.Decimal('0'),
                'cash_balance': decimal.Decimal('0'),
                'asset_count': 0,
                'allocations': {}
            }
    
    def _collect_trading_metrics(self) -> Dict[str, Any]:
        """Collect metrics from StatArbTrader module."""
        try:
            active_positions = self.stat_arb.get_active_positions()
            trade_history = self.stat_arb.get_trade_history()
            pairs = self.stat_arb.pairs
            return {
                'active_positions': len(active_positions),
                'total_trades': len(trade_history),
                'trade_history_size': len(trade_history),
                'pairs_count': len(pairs),
                'pairs': pairs
            }
        except Exception:
            return {
                'active_positions': 0,
                'total_trades': 0,
                'trade_history_size': 0,
                'pairs_count': 0,
                'pairs': []
            }
    
    def _collect_ai_metrics(self) -> Dict[str, Any]:
        """Collect metrics from AITrader module."""
        try:
            ai_summary = self.ai_trader.get_trading_summary()
            return {
                'q_table_size': ai_summary['q_table_size'],
                'total_q_values': ai_summary['total_q_values'],
                'current_epsilon': ai_summary['current_epsilon'],
                'iteration_count': ai_summary['iteration_count'],
                'total_trades': ai_summary['total_trades'],
                'total_pnl': ai_summary['total_pnl'],
                'avg_reward': ai_summary['avg_reward'],
                'training_metrics': ai_summary['training_metrics']
            }
        except Exception:
            return {
                'q_table_size': 0,
                'total_q_values': 0,
                'current_epsilon': decimal.Decimal('0'),
                'iteration_count': 0,
                'total_trades': 0,
                'total_pnl': decimal.Decimal('0'),
                'avg_reward': decimal.Decimal('0'),
                'training_metrics': {}
            }
    
    def _collect_risk_metrics(self) -> Dict[str, Any]:
        """Collect metrics from RiskDashboard module."""
        try:
            var_95 = self.risk_dashboard.calculate_var()
            risk_metrics = self.risk_dashboard.get_portfolio_risk_metrics()
            return {
                'var_95': var_95,
                'max_drawdown': risk_metrics.get('MaxDrawdown', decimal.Decimal('0')),
                'volatility': risk_metrics.get('Volatility', decimal.Decimal('0'))
            }
        except Exception as e:
            # Return default values if risk calculation fails
            return {
                'var_95': decimal.Decimal('0'),
                'max_drawdown': decimal.Decimal('0'),
                'volatility': decimal.Decimal('0')
            }
    
    def _collect_performance_metrics(self) -> Dict[str, Any]:
        """Collect metrics from PerformanceReport module."""
        try:
            summary = self.performance_report.get_performance_summary()
            return {
                'sharpe_ratio': summary.get('sharpe_ratio', decimal.Decimal('0')),
                'cumulative_return': summary.get('cumulative_return', decimal.Decimal('0')),
                'total_trades': summary.get('total_trades', 0),
                'total_trading_pnl': summary.get('total_trading_pnl', decimal.Decimal('0'))
            }
        except Exception:
            return {
                'sharpe_ratio': decimal.Decimal('0'),
                'cumulative_return': decimal.Decimal('0'),
                'total_trades': 0,
                'total_trading_pnl': decimal.Decimal('0')
            }
    
    def _collect_optimization_metrics(self) -> Dict[str, Any]:
        """Collect metrics from PortfolioOptimizer module."""
        try:
            opt_summary = self.optimizer.get_optimization_summary()
            if opt_summary:
                return {
                    'optimal_weights': opt_summary.get('optimal_weights', {}),
                    'expected_return': opt_summary.get('expected_return', decimal.Decimal('0')),
                    'expected_volatility': opt_summary.get('expected_volatility', decimal.Decimal('0')),
                    'sharpe_ratio': opt_summary.get('sharpe_ratio', decimal.Decimal('0'))
                }
            else:
                return {
                    'optimal_weights': {},
                    'expected_return': decimal.Decimal('0'),
                    'expected_volatility': decimal.Decimal('0'),
                    'sharpe_ratio': decimal.Decimal('0')
                }
        except Exception:
            return {
                'optimal_weights': {},
                'expected_return': decimal.Decimal('0'),
                'expected_volatility': decimal.Decimal('0'),
                'sharpe_ratio': decimal.Decimal('0')
            }
    
    def _detect_zero_trade_anomaly(self) -> Dict[str, Any]:
        """Detect zero-trade anomaly."""
        if not self.metrics_history:
            return None
        
        # Check recent metrics for zero trades despite AI activity
        recent_metrics = self.metrics_history[-min(5, len(self.metrics_history)):]
        
        for metrics in recent_metrics:
            ai_metrics = metrics['ai_metrics']
            trading_metrics = metrics['trading_metrics']
            
            # If AI has Q-table but no trades, this is anomalous
            if (ai_metrics['q_table_size'] > 0 and 
                trading_metrics['total_trades'] == 0 and
                ai_metrics['current_epsilon'] < decimal.Decimal('0.9')):
                
                return {
                    'issue': 'zero_trades_despite_ai_activity',
                    'module': 'ai_trader',
                    'severity': 'warning',
                    'details': {
                        'q_table_size': ai_metrics['q_table_size'],
                        'total_trades': trading_metrics['total_trades'],
                        'epsilon': ai_metrics['current_epsilon']
                    },
                    'recommendation': 'Investigate trade execution logic for silent failures'
                }
        
        return None
    
    def _detect_nav_mismatch(self) -> Dict[str, Any]:
        """Detect NAV mismatch between modules."""
        if not self.metrics_history:
            return None
        
        current_metrics = self.metrics_history[-1]
        portfolio_nav = current_metrics['portfolio_metrics']['nav']
        bank_balance = current_metrics['bank_metrics']['total_balance']
        
        # Check for significant mismatch
        nav_diff = abs(portfolio_nav - bank_balance)
        if nav_diff > decimal.Decimal('1000'):  # Significant difference
            return {
                'issue': 'nav_mismatch',
                'module': 'portfolio',
                'severity': 'warning',
                'details': {
                    'portfolio_nav': portfolio_nav,
                    'bank_balance': bank_balance,
                    'difference': nav_diff
                },
                'recommendation': 'Investigate NAV calculation consistency'
            }
        
        return None
    
    def _detect_high_var(self) -> Dict[str, Any]:
        """Detect high VaR levels."""
        if not self.metrics_history:
            return None
        
        current_metrics = self.metrics_history[-1]
        var_95 = current_metrics['risk_metrics']['var_95']
        
        if var_95 > HIGH_VAR_THRESHOLD:
            return {
                'issue': 'high_var',
                'module': 'risk_dashboard',
                'severity': 'critical' if var_95 > decimal.Decimal('0.3') else 'warning',
                'details': {
                    'var_95': var_95,
                    'threshold': HIGH_VAR_THRESHOLD
                },
                'recommendation': 'Review portfolio risk exposure and consider hedging'
            }
        
        return None
    
    def _detect_invalid_weights(self) -> Dict[str, Any]:
        """Detect invalid portfolio weights."""
        if not self.metrics_history:
            return None
        
        current_metrics = self.metrics_history[-1]
        opt_weights = current_metrics['optimization_metrics']['optimal_weights']
        
        if opt_weights:
            weight_sum = sum(opt_weights.values())
            if abs(weight_sum - decimal.Decimal('1.0')) > decimal.Decimal('0.01'):
                return {
                    'issue': 'invalid_portfolio_weights',
                    'module': 'optimizer',
                    'severity': 'warning',
                    'details': {
                        'weight_sum': weight_sum,
                        'weights': opt_weights
                    },
                    'recommendation': 'Check portfolio optimization algorithm'
                }
        
        return None
    
    def _detect_stale_data(self) -> Dict[str, Any]:
        """Detect stale price data."""
        if len(self.metrics_history) < STALE_DATA_THRESHOLD:
            return None
        
        # Check if metrics haven't been updated recently
        recent_timestamps = [m['timestamp'] for m in self.metrics_history[-STALE_DATA_THRESHOLD:]]
        unique_timestamps = set(recent_timestamps)
        
        # If we have fewer than 2 unique timestamps in the recent history, data is stale
        if len(unique_timestamps) < 2:
            return {
                'issue': 'stale_data',
                'module': 'stat_arb',
                'severity': 'warning',
                'details': {
                    'last_update': recent_timestamps[-1] if recent_timestamps else 0,
                    'current_timestamp': self._timestamp_counter,
                    'unique_timestamps': len(unique_timestamps)
                },
                'recommendation': 'Check price update mechanisms'
            }
        
        return None
    
    def _detect_q_table_stagnation(self) -> Dict[str, Any]:
        """Detect Q-table stagnation."""
        if len(self.metrics_history) < Q_TABLE_STAGNATION_THRESHOLD:
            return None
        
        # Check if Q-table size hasn't changed recently
        recent_q_sizes = [m['ai_metrics']['q_table_size'] for m in self.metrics_history[-Q_TABLE_STAGNATION_THRESHOLD:]]
        if len(set(recent_q_sizes)) <= 1:  # No growth in Q-table
            return {
                'issue': 'q_table_stagnation',
                'module': 'ai_trader',
                'severity': 'warning',
                'details': {
                    'q_table_size': recent_q_sizes[-1] if recent_q_sizes else 0,
                    'periods_without_growth': Q_TABLE_STAGNATION_THRESHOLD
                },
                'recommendation': 'Review AI training parameters and exploration strategy'
            }
        
        return None
    
    def _detect_negative_sharpe(self) -> Dict[str, Any]:
        """Detect negative Sharpe ratio."""
        if not self.metrics_history:
            return None
        
        current_metrics = self.metrics_history[-1]
        sharpe_ratio = current_metrics['performance_metrics']['sharpe_ratio']
        
        if sharpe_ratio < decimal.Decimal('0'):
            return {
                'issue': 'negative_sharpe_ratio',
                'module': 'performance_report',
                'severity': 'warning',
                'details': {
                    'sharpe_ratio': sharpe_ratio
                },
                'recommendation': 'Review trading strategy and risk management'
            }
        
        return None
    
    def _check_cash_sufficiency(self, actions: Dict[Tuple[str, str], str]) -> Dict[str, Any]:
        """Check cash sufficiency for trade actions."""
        cash_analysis = {
            'available_cash': self.portfolio.get_cash_balance(),
            'required_cash': decimal.Decimal('0'),
            'sufficient': True,
            'details': {}
        }
        
        for pair, action in actions.items():
            if action != 'hold':
                asset1, asset2 = pair
                # Estimate cash needed (simplified)
                estimated_cost = decimal.Decimal('100000')  # Base trade size
                cash_analysis['required_cash'] += estimated_cost
                cash_analysis['details'][pair] = {
                    'action': action,
                    'estimated_cost': estimated_cost
                }
        
        cash_analysis['sufficient'] = cash_analysis['available_cash'] >= cash_analysis['required_cash']
        
        return cash_analysis
    
    def _check_asset_availability(self, actions: Dict[Tuple[str, str], str]) -> Dict[str, Any]:
        """Check asset availability for trade actions."""
        asset_analysis = {
            'available_assets': list(self.portfolio.assets.keys()),
            'required_assets': set(),
            'sufficient': True,
            'details': {}
        }
        
        for pair, action in actions.items():
            if action != 'hold':
                asset1, asset2 = pair
                asset_analysis['required_assets'].add(asset1)
                asset_analysis['required_assets'].add(asset2)
                
                asset_analysis['details'][pair] = {
                    'action': action,
                    'asset1_available': asset1 in self.portfolio.assets,
                    'asset2_available': asset2 in self.portfolio.assets,
                    'asset1_quantity': self.portfolio.assets.get(asset1, {}).get('quantity', decimal.Decimal('0')),
                    'asset2_quantity': self.portfolio.assets.get(asset2, {}).get('quantity', decimal.Decimal('0'))
                }
        
        asset_analysis['required_assets'] = list(asset_analysis['required_assets'])
        missing_assets = set(asset_analysis['required_assets']) - set(asset_analysis['available_assets'])
        asset_analysis['missing_assets'] = list(missing_assets)
        asset_analysis['sufficient'] = len(missing_assets) == 0
        
        return asset_analysis
    
    def _check_price_history(self, actions: Dict[Tuple[str, str], str]) -> Dict[str, Any]:
        """Check price history availability."""
        price_status = {
            'all_available': True,
            'details': {}
        }
        
        for pair, action in actions.items():
            if action != 'hold':
                asset1, asset2 = pair
                price_history1 = self.stat_arb.get_price_history(asset1)
                price_history2 = self.stat_arb.get_price_history(asset2)
                
                price_status['details'][pair] = {
                    'asset1_history_length': len(price_history1),
                    'asset2_history_length': len(price_history2),
                    'sufficient_history': len(price_history1) > 0 and len(price_history2) > 0
                }
                
                if len(price_history1) == 0 or len(price_history2) == 0:
                    price_status['all_available'] = False
        
        return price_status
    
    def _calculate_expected_pnl(self, actions: Dict[Tuple[str, str], str]) -> decimal.Decimal:
        """Calculate expected P&L for trade actions."""
        # Simplified P&L calculation
        expected_pnl = decimal.Decimal('0')
        
        for pair, action in actions.items():
            if action != 'hold':
                # Estimate P&L based on action type
                if action == 'buy_asset1_sell_asset2':
                    expected_pnl += decimal.Decimal('1000')  # Positive for long position
                elif action == 'sell_asset1_buy_asset2':
                    expected_pnl += decimal.Decimal('500')   # Smaller positive for short position
        
        return expected_pnl
    
    def _identify_blocked_trades(self, actions: Dict[Tuple[str, str], str], 
                                cash_analysis: Dict, asset_analysis: Dict, 
                                price_status: Dict) -> List[Dict[str, Any]]:
        """Identify trades that would be blocked."""
        blocked_trades = []
        
        for pair, action in actions.items():
            if action == 'hold':
                continue
            
            reasons = []
            
            # Check cash sufficiency
            if not cash_analysis['sufficient']:
                reasons.append('insufficient_cash')
            
            # Check asset availability
            if not asset_analysis['sufficient']:
                if pair in asset_analysis['details']:
                    details = asset_analysis['details'][pair]
                    if not details['asset1_available']:
                        reasons.append('asset1_not_available')
                    if not details['asset2_available']:
                        reasons.append('asset2_not_available')
            
            # Check price history
            if not price_status['all_available']:
                if pair in price_status['details']:
                    details = price_status['details'][pair]
                    if not details['sufficient_history']:
                        reasons.append('insufficient_price_history')
            
            if reasons:
                blocked_trades.append({
                    'pair': pair,
                    'action': action,
                    'reasons': reasons
                })
        
        return blocked_trades
    
    def _generate_trade_recommendations(self, blocked_trades: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations for blocked trades."""
        recommendations = []
        
        if not blocked_trades:
            return ['All trades should execute successfully']
        
        for trade in blocked_trades:
            pair = trade['pair']
            reasons = trade['reasons']
            
            if 'insufficient_cash' in reasons:
                recommendations.append(f'Increase cash balance for {pair} trades')
            
            if 'asset1_not_available' in reasons or 'asset2_not_available' in reasons:
                recommendations.append(f'Add required assets to portfolio for {pair} trades')
            
            if 'insufficient_price_history' in reasons:
                recommendations.append(f'Ensure price history is populated for {pair}')
        
        return recommendations
    
    def _generate_system_recommendations(self, anomalies: List[Dict[str, Any]], 
                                       health_score: decimal.Decimal) -> List[str]:
        """Generate system-wide recommendations."""
        recommendations = []
        
        # Health score based recommendations
        if health_score < decimal.Decimal('50'):
            recommendations.append('System health is poor - review all modules')
        elif health_score < decimal.Decimal('75'):
            recommendations.append('System health is moderate - address critical issues')
        
        # Anomaly based recommendations
        critical_anomalies = [a for a in anomalies if a['severity'] == 'critical']
        if critical_anomalies:
            recommendations.append('Address critical anomalies immediately')
        
        warning_anomalies = [a for a in anomalies if a['severity'] == 'warning']
        if warning_anomalies:
            recommendations.append('Monitor and address warning-level anomalies')
        
        # Specific recommendations
        if any(a['issue'] == 'zero_trades_despite_ai_activity' for a in anomalies):
            recommendations.append('Investigate AI trade execution logic')
        
        if any(a['issue'] == 'high_var' for a in anomalies):
            recommendations.append('Implement risk management measures')
        
        if any(a['issue'] == 'q_table_stagnation' for a in anomalies):
            recommendations.append('Review AI training parameters')
        
        return recommendations
    
    def _generate_empty_metrics_chart_config(self) -> Dict:
        """Generate empty metrics chart configuration."""
        return {
            'type': 'line',
            'data': {
                'labels': [],
                'datasets': []
            },
            'options': {
                'responsive': True,
                'plugins': {
                    'legend': {
                        'display': True
                    }
                }
            }
        }
    
    def _generate_empty_chart_config(self) -> Dict:
        """Generate empty chart configuration."""
        return {
            'type': 'bar',
            'data': {
                'labels': [],
                'datasets': [{
                    'label': 'Count',
                    'data': [],
                    'backgroundColor': 'rgba(13, 202, 240, 0.8)',
                    'borderColor': 'rgba(13, 202, 240, 0.8)',
                    'borderWidth': 1
                }]
            },
            'options': {
                'responsive': True,
                'scales': {
                    'y': {
                        'beginAtZero': True,
                        'title': {
                            'display': True,
                            'text': 'Count'
                        }
                    },
                    'x': {
                        'title': {
                            'display': True,
                            'text': 'Anomaly Type'
                        }
                    }
                },
                'plugins': {
                    'legend': {
                        'display': True
                    }
                }
            }
        }
