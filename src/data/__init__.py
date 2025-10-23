"""
Live Data Integration and Backtesting Module

This module provides live data simulation, backtesting framework, performance reporting,
and deployment validation for the hedge fund software suite.

Key Components:
- LiveDataBacktester: Main class for live data simulation and backtesting
- Random walk price generation with geometric Brownian motion
- Backtest execution with AITrader integration
- Performance reporting with Chart.js visualizations
- Deployment validation script generation

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

from .live_data_backtester import LiveDataBacktester

__all__ = ['LiveDataBacktester']
