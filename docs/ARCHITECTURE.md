# System Architecture

This document provides a detailed breakdown of the hedge fund software suite's architecture, including module interactions, data flow, and system design principles.

## High-Level Architecture

The system follows a modular, event-driven architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────┐
│                    Live Orchestrator                            │
│              (Central Coordination & Monitoring)                │
└─────────────────────┬───────────────────────────────────────────┘
                      │
    ┌─────────────────┼─────────────────┐
    │                 │                 │
┌───▼───┐    ┌────────▼────────┐    ┌───▼───┐
│Trading│    │   Risk &        │    │ Data  │
│Modules│    │  Monitoring     │    │Modules│
└───────┘    └─────────────────┘    └───────┘
```

## Module Architecture

### 1. Core Trading Modules

#### Banking System (`src/banking/core_bank.py`)
- **Purpose**: Core financial operations and account management
- **Key Components**:
  - Account creation and management
  - Atomic transfer operations
  - Balance tracking with decimal precision
  - Transaction logging and audit trail
- **Dependencies**: None (foundational module)
- **Data Flow**: Receives transfer requests, maintains account balances

#### Portfolio Manager (`src/portfolio/portfolio_manager.py`)
- **Purpose**: Asset allocation, tracking, and portfolio valuation
- **Key Components**:
  - Asset holdings management
  - Portfolio value calculation
  - Asset allocation analysis
  - Volatility calculation
- **Dependencies**: Banking System
- **Data Flow**: Manages asset positions, calculates NAV, provides allocation data

#### Statistical Arbitrage Trader (`src/trading/stat_arb.py`)
- **Purpose**: Cointegration-based pairs trading execution
- **Key Components**:
  - OLS regression for cointegration testing
  - Z-score signal generation
  - Position management and stop-loss
  - Price history tracking (20-period rolling window)
- **Dependencies**: Banking System, Portfolio Manager
- **Data Flow**: Receives price updates, generates signals, executes trades

#### AI Trader (`src/trading/ai_trader.py`)
- **Purpose**: Q-learning optimization for trading parameters
- **Key Components**:
  - Q-table for state-action value storage
  - Epsilon-greedy exploration strategy
  - Reward calculation and Q-value updates
  - State discretization for market conditions
- **Dependencies**: Banking System, Portfolio Manager, Statistical Arbitrage
- **Data Flow**: Observes market state, learns optimal actions, adjusts parameters

### 2. Risk & Monitoring Modules

#### Risk Dashboard (`src/risk/risk_dashboard.py`)
- **Purpose**: Real-time risk metrics calculation and monitoring
- **Key Components**:
  - VaR (Value at Risk) calculation
  - CVaR (Conditional Value at Risk) calculation
  - Volatility monitoring
  - Risk limit enforcement
- **Dependencies**: Banking System, Portfolio Manager, Statistical Arbitrage
- **Data Flow**: Receives portfolio data, calculates risk metrics, provides alerts

#### Performance Reporting (`src/reporting/performance_report.py`)
- **Purpose**: Comprehensive performance analytics and reporting
- **Key Components**:
  - P&L calculation and tracking
  - Sharpe ratio calculation
  - Drawdown analysis
  - Performance attribution
- **Dependencies**: Banking System, Portfolio Manager, Risk Dashboard
- **Data Flow**: Aggregates performance data, generates reports

#### System Monitor (`src/diagnostics/monitor.py`)
- **Purpose**: System health monitoring and anomaly detection
- **Key Components**:
  - Zero-trade anomaly detection
  - NAV mismatch detection
  - System health scoring
  - Alert generation
- **Dependencies**: All trading modules
- **Data Flow**: Monitors system state, detects anomalies, triggers alerts

#### Repair Engine (`src/repairs/repair_engine.py`)
- **Purpose**: Automated parameter adjustment and system recovery
- **Key Components**:
  - Repair plan generation
  - Parameter adjustment execution
  - Rollback strategies
  - Impact assessment
- **Dependencies**: All modules
- **Data Flow**: Receives anomaly alerts, generates fixes, executes repairs

### 3. Optimization & Validation Modules

#### Portfolio Optimizer (`src/optimization/portfolio_optimizer.py`)
- **Purpose**: Mean-variance portfolio optimization
- **Key Components**:
  - Expected return calculation
  - Covariance matrix computation
  - Efficient frontier generation
  - Rebalancing recommendations
- **Dependencies**: Banking System, Portfolio Manager, Risk Dashboard
- **Data Flow**: Receives historical data, optimizes allocations

#### Trade Optimizer (`src/optimization/trade_optimizer.py`)
- **Purpose**: Trading parameter optimization and A/B testing
- **Key Components**:
  - Parameter space exploration
  - A/B testing framework
  - Performance comparison
  - Optimal parameter identification
- **Dependencies**: All trading modules
- **Data Flow**: Tests parameter combinations, identifies optimal settings

#### Enhanced Demo (`src/validation/enhanced_demo.py`)
- **Purpose**: System validation and comprehensive testing
- **Key Components**:
  - End-to-end system testing
  - Performance validation
  - Report generation
  - JSON export functionality
- **Dependencies**: All modules
- **Data Flow**: Orchestrates testing, validates results

#### Optimization Dashboard (`src/monitoring/optimization_dashboard.py`)
- **Purpose**: Real-time monitoring and visualization
- **Key Components**:
  - Dynamic dashboard generation
  - Chart.js visualizations
  - Real-time metrics display
  - Anomaly prediction
- **Dependencies**: All modules
- **Data Flow**: Aggregates metrics, generates visualizations

### 4. Deployment & Data Modules

#### Live Trading Executor (`src/trading/live_trading_executor.py`)
- **Purpose**: Live trading execution with market simulation
- **Key Components**:
  - Ornstein-Uhlenbeck price simulation
  - Real-time trade execution
  - Performance tracking
  - Feedback loop implementation
- **Dependencies**: All trading modules
- **Data Flow**: Simulates market data, executes trades, tracks performance

#### Live Data Backtester (`src/data/live_data_backtester.py`)
- **Purpose**: Backtesting and parameter optimization
- **Key Components**:
  - Geometric Brownian motion simulation
  - Parameter optimization
  - Performance reporting
  - Deployment validation
- **Dependencies**: All modules
- **Data Flow**: Generates test data, runs backtests, optimizes parameters

#### Live Orchestrator (`src/deployment/live_orchestrator.py`)
- **Purpose**: Production deployment coordination and monitoring
- **Key Components**:
  - System health monitoring
  - Parameter application
  - Live trading coordination
  - Dashboard streaming
  - Drift detection and repair
- **Dependencies**: All modules
- **Data Flow**: Coordinates all modules, monitors system health

## Data Flow Architecture

### 1. Price Update Flow
```
Market Data → StatArbTrader → Portfolio Manager → Risk Dashboard
     ↓              ↓              ↓
AI Trader ← Monitor ← Performance Report
```

### 2. Trading Signal Flow
```
Price Data → Cointegration Test → Z-Score Calculation → Signal Generation
     ↓              ↓                    ↓
Position Management → Trade Execution → P&L Calculation
```

### 3. Risk Management Flow
```
Portfolio Data → VaR/CVaR Calculation → Risk Limits Check
     ↓                    ↓
Anomaly Detection → Repair Engine → Parameter Adjustment
```

### 4. Optimization Flow
```
Historical Data → Parameter Testing → Performance Evaluation
     ↓                    ↓
Optimal Parameters → Live Application → Performance Monitoring
```

## Thread Safety and Concurrency

### Threading Model
- **Main Thread**: System initialization and coordination
- **Trading Thread**: Live trading execution (Ornstein-Uhlenbeck simulation)
- **Monitoring Thread**: Real-time dashboard updates and drift detection
- **Background Threads**: Various module operations

### Synchronization Mechanisms
- **Threading.Lock**: Shared state protection
- **Threading.Event**: Shutdown coordination
- **Thread-Safe Queues**: Inter-thread communication
- **Atomic Operations**: Banking system transfers

### Memory Management
- **Rolling Windows**: Fixed-size data structures (1000 periods max)
- **Garbage Collection**: Automatic cleanup of old data
- **Memory Monitoring**: Performance tracking and optimization

## Error Handling Strategy

### 1. Module-Level Error Handling
- **Input Validation**: Parameter validation at module boundaries
- **Exception Catching**: Graceful error handling with logging
- **Fallback Mechanisms**: Default behavior when operations fail

### 2. System-Level Error Handling
- **Health Monitoring**: Continuous system health assessment
- **Anomaly Detection**: Automated detection of system issues
- **Repair Mechanisms**: Automated parameter adjustment and recovery

### 3. Recovery Strategies
- **Graceful Degradation**: Continue operation with reduced functionality
- **Parameter Reset**: Return to known good parameters
- **System Restart**: Full system restart if critical errors occur

## Performance Characteristics

### Computational Complexity
- **Cointegration Testing**: O(n) where n is price history length (20 periods)
- **Q-Learning Updates**: O(1) for Q-table lookups
- **Portfolio Valuation**: O(m) where m is number of assets
- **Risk Calculations**: O(m²) for covariance matrix

### Memory Usage
- **Price History**: 20 periods × number of assets
- **Q-Table**: State space × action space
- **Performance History**: Rolling windows with fixed maximum size
- **Total Memory**: < 100MB for typical usage

### Scalability
- **Asset Count**: Linear scaling with number of assets
- **Trading Pairs**: Linear scaling with number of pairs
- **Historical Data**: Fixed-size rolling windows
- **Concurrent Operations**: Thread-safe design supports multiple operations

## Integration Points

### 1. Module Dependencies
```
Banking System (foundation)
    ↓
Portfolio Manager
    ↓
Statistical Arbitrage ← AI Trader
    ↓
Risk Dashboard ← Performance Report
    ↓
System Monitor ← Repair Engine
    ↓
Live Orchestrator (coordinator)
```

### 2. Data Exchange
- **Decimal Precision**: All financial calculations use decimal.Decimal
- **JSON Serialization**: Configuration and audit data
- **File I/O**: Reports and dashboard generation
- **Memory Storage**: In-memory data structures for performance

### 3. Communication Patterns
- **Synchronous**: Direct method calls for immediate operations
- **Asynchronous**: Thread-based operations for long-running tasks
- **Event-Driven**: Anomaly detection and repair triggers
- **Polling**: Dashboard updates and health monitoring

## Security Considerations

### 1. Data Integrity
- **Atomic Operations**: Banking transfers are atomic
- **Input Validation**: All inputs are validated before processing
- **Audit Trails**: Complete transaction logging

### 2. System Security
- **No External Dependencies**: Reduces attack surface
- **Input Sanitization**: All user inputs are sanitized
- **Error Information**: Limited error information exposure

### 3. Financial Security
- **Precision Handling**: Decimal arithmetic prevents rounding errors
- **Balance Validation**: Account balances are validated before operations
- **Transaction Limits**: Maximum transaction size limits

## Future Extensibility

### 1. New Trading Strategies
- **Strategy Interface**: Abstract base class for trading strategies
- **Parameter Framework**: Standardized parameter management
- **Performance Metrics**: Common performance measurement interface

### 2. Additional Risk Models
- **Risk Interface**: Abstract base class for risk models
- **Metric Framework**: Standardized risk metric calculation
- **Alert System**: Configurable alert thresholds

### 3. Enhanced Monitoring
- **Dashboard Framework**: Pluggable dashboard components
- **Alert Channels**: Multiple alert delivery methods
- **Logging Framework**: Structured logging with different levels

This architecture provides a solid foundation for algorithmic trading research while maintaining flexibility for future enhancements and extensions.
