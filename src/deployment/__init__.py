"""
Deployment Orchestration Module

This module provides live deployment orchestration and monitoring capabilities
for the hedge fund software suite. It coordinates all 13 modules for production
deployment with real-time monitoring, drift detection, and automated repair.

Key Components:
- LiveOrchestrator: Central deployment coordinator
- Health monitoring and validation
- Parameter optimization and drift detection
- Real-time dashboard streaming
- Automated repair and recovery

Author: Hedge Fund Software Suite
Version: 1.0.0
"""

from .live_orchestrator import LiveOrchestrator

__all__ = ['LiveOrchestrator']
