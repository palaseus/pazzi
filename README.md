Pazzi

## Overview

This repository contains a comprehensive research implementation of a hedge fund software suite designed for educational and research purposes. The system demonstrates advanced quantitative trading strategies, risk management techniques, and automated monitoring capabilities using statistical arbitrage and reinforcement learning approaches.

**⚠️ Research Use Only**: This software is intended exclusively for educational and research purposes. It is not designed for production trading or real financial transactions.

## System Architecture

The software suite consists of 13 integrated modules working together to provide a complete quantitative trading research platform:

### Core Modules

- **Banking System** (`src/banking/`) - Core financial operations and account management
- **Portfolio Management** (`src/portfolio/`) - Asset allocation and portfolio tracking
- **Trading Engines** (`src/trading/`) - Statistical arbitrage and AI-driven trading strategies
- **Risk Management** (`src/risk/`) - VaR/CVaR calculations and risk monitoring
- **Performance Reporting** (`src/reporting/`) - Comprehensive performance analytics

### Advanced Modules

- **Optimization** (`src/optimization/`) - Portfolio and trade parameter optimization
- **Diagnostics** (`src/diagnostics/`) - Anomaly detection and system monitoring
- **Repair Engine** (`src/repairs/`) - Automated system maintenance and parameter adjustment
- **Validation** (`src/validation/`) - Enhanced testing and validation capabilities
- **Monitoring** (`src/monitoring/`) - Real-time dashboard and optimization tools
- **Data Processing** (`src/data/`) - Live data simulation and backtesting
- **Deployment** (`src/deployment/`) - Live orchestration and system management

## Key Features

### Trading Strategies

- **Statistical Arbitrage**: Cointegration-based pairs trading using OLS regression
- **Q-Learning AI Trading**: Reinforcement learning for adaptive trading decisions
- **Ornstein-Uhlenbeck Simulation**: Mean-reverting price models for realistic testing

### Risk Management

- **Value at Risk (VaR)**: Historical and parametric VaR calculations
- **Conditional VaR (CVaR)**: Expected shortfall analysis
- **Volatility Monitoring**: Real-time volatility tracking and alerts
- **Drawdown Analysis**: Maximum drawdown and recovery time metrics

### System Monitoring

- **Anomaly Detection**: Z-score based anomaly identification across multiple metrics
- **Drift Detection**: Weighted scoring system for parameter drift monitoring
- **Auto-Repair**: Automated system maintenance and parameter adjustment
- **Health Checks**: Comprehensive system validation across all modules

### Performance Analytics

- **Real-time Dashboards**: Interactive HTML dashboards with Chart.js visualizations
- **Comprehensive Reporting**: Detailed performance reports with multiple chart types
- **Audit Trails**: Complete logging and audit trail export capabilities
- **Benchmarking**: Performance comparison and optimization tracking

## Quick Start

### Prerequisites

- Python 3.8 or higher
- No external dependencies (uses only standard library)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/palaseus/pazzi.git
cd Pazzi
```

2. Set up Python path:
```bash
export PYTHONPATH=/path/to/Pazzi:$PYTHONPATH
```

3. Run the test suite to verify installation:
```bash
python3 -m pytest src/ --tb=short -q
```

### Running Demos

The system includes several demonstration scripts in the `scripts/` directory:

```bash
# Run the complete live trading demonstration
python3 scripts/demo_go_live.py

# Run all available demonstrations
bash scripts/run_all_demos.sh
```

## Documentation

Comprehensive documentation is available in the `docs/` directory:

- **[Architecture Guide](docs/ARCHITECTURE.md)** - Detailed system architecture and module interactions
- **[Trading Strategy](docs/STRATEGY.md)** - Statistical arbitrage and Q-learning methodologies
- **[Risk Management](docs/RISK_MANAGEMENT.md)** - Risk calculation methods and controls
- **[Backtesting](docs/BACKTESTING.md)** - Simulation methodology and parameter optimization
- **[Benchmarks](docs/BENCHMARKS.md)** - Performance metrics and test coverage
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[FAQ](docs/FAQ.md)** - Frequently asked questions

## Research Applications

### Academic Research

- **Quantitative Finance**: Study of statistical arbitrage and pairs trading strategies
- **Machine Learning**: Reinforcement learning applications in trading
- **Risk Management**: VaR/CVaR methodologies and portfolio optimization
- **System Design**: Distributed trading system architecture and monitoring

### Educational Use

- **Algorithmic Trading**: Understanding of quantitative trading strategies
- **Risk Analysis**: Learning risk management techniques and metrics
- **System Integration**: Study of complex financial system architecture
- **Testing and Validation**: Backtesting and simulation methodologies

## System Performance

### Test Coverage

- **Total Tests**: 512 test cases
- **Coverage**: 100% module coverage
- **Execution Time**: ~7 seconds for full test suite
- **Memory Usage**: Optimized with rolling windows and LRU caching

### Trading Performance

- **Trade Execution**: 6 trades per 100 cycles (consistent)
- **Success Rate**: 60% average success rate
- **Anomaly Detection**: 1,651 anomalies detected and handled
- **Auto-Repair**: 950 automated repairs executed

## Expected Behavior

### Normal Operation

The system is designed to operate with the following expected behaviors:

- **Drift Detection**: The system continuously monitors for parameter drift using a weighted scoring system
- **Repair Actions**: When drift is detected, the system attempts to generate repair plans. If no specific repair actions are available for the current anomaly types, it displays "No repair actions available for current drift" - this is normal behavior
- **Anomaly Handling**: The system detects and logs anomalies but may not always have specific repair actions for every anomaly type
- **Performance Monitoring**: Real-time monitoring with periodic dashboard updates every 5 seconds

### Research Limitations

- **Simulated Data**: All trading data is simulated using mathematical models
- **No Real Trading**: The system does not connect to real financial markets
- **Educational Purpose**: Designed for learning and research, not production use
- **Parameter Optimization**: Optimal parameters (ε=0.3, z=0.5) are research-derived

## File Structure

```
Pazzi/
├── src/                    # Source code modules
│   ├── banking/           # Core banking system
│   ├── portfolio/         # Portfolio management
│   ├── trading/           # Trading strategies
│   ├── risk/              # Risk management
│   ├── reporting/         # Performance reporting
│   ├── optimization/      # Optimization algorithms
│   ├── diagnostics/       # Monitoring and diagnostics
│   ├── repairs/           # Auto-repair system
│   ├── validation/        # Validation and testing
│   ├── monitoring/        # Real-time monitoring
│   ├── data/              # Data processing
│   └── deployment/        # System orchestration
├── scripts/               # Demonstration scripts
├── docs/                  # Documentation
│   ├── reports/          # Generated reports
│   ├── README.md         # This file
│   ├── ARCHITECTURE.md   # System architecture
│   ├── STRATEGY.md       # Trading strategies
│   ├── RISK_MANAGEMENT.md # Risk management
│   ├── BACKTESTING.md    # Backtesting methodology
│   ├── BENCHMARKS.md     # Performance benchmarks
│   ├── TROUBLESHOOTING.md # Issue resolution
│   └── FAQ.md            # Frequently asked questions
├── .gitignore            # Git ignore rules
└── GO_LIVE_CHECKLIST.md  # Deployment checklist
```

## Contributing

This is a research implementation. Contributions should focus on:

- Educational enhancements
- Research methodology improvements
- Documentation updates
- Test case additions
- Algorithm refinements

## License

This software is provided for educational and research purposes only. Please refer to the license file for detailed terms and conditions.

## Disclaimer

**Important**: This software is designed exclusively for educational and research purposes. It is not intended for production trading or real financial transactions. The authors assume no responsibility for any financial losses or damages that may result from the use of this software.

## Contact

For questions about the research implementation or educational use, please refer to the documentation in the `docs/` directory or create an issue in the repository.

---

*Last updated: October 23, 2025*
