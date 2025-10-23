# Risk Management Framework

This document outlines the comprehensive risk management framework implemented in the hedge fund software suite, including risk metrics, controls, monitoring, and automated response mechanisms.

## Risk Management Overview

The system implements a multi-layered risk management approach that operates at three levels:

1. **Portfolio Level**: Overall portfolio risk assessment and limits
2. **Position Level**: Individual position risk controls and stop-losses
3. **System Level**: System-wide risk monitoring and automated responses

## Risk Metrics

### 1. Value at Risk (VaR)

Value at Risk measures the maximum expected loss over a specified time period with a given confidence level.

#### Historical Simulation VaR
```python
def calculate_var(self, returns, confidence_level=0.05):
    """Calculate VaR using historical simulation method."""
    sorted_returns = sorted(returns)
    var_index = int(len(sorted_returns) * confidence_level)
    return sorted_returns[var_index]
```

#### Parametric VaR
```python
def calculate_parametric_var(self, portfolio_value, volatility, confidence_level=0.05):
    """Calculate VaR using parametric method assuming normal distribution."""
    z_score = stats.norm.ppf(confidence_level)
    return portfolio_value * volatility * abs(z_score)
```

### 2. Conditional Value at Risk (CVaR)

CVaR (also known as Expected Shortfall) measures the expected loss given that the loss exceeds the VaR threshold.

```python
def calculate_cvar(self, returns, confidence_level=0.05):
    """Calculate CVaR as the mean of returns below VaR threshold."""
    var = self.calculate_var(returns, confidence_level)
    tail_returns = [r for r in returns if r <= var]
    return sum(tail_returns) / len(tail_returns) if tail_returns else 0
```

### 3. Maximum Drawdown

Maximum drawdown measures the largest peak-to-trough decline in portfolio value.

```python
def calculate_max_drawdown(self, portfolio_values):
    """Calculate maximum drawdown from portfolio value series."""
    peak = portfolio_values[0]
    max_dd = 0
    
    for value in portfolio_values:
        if value > peak:
            peak = value
        drawdown = (peak - value) / peak
        max_dd = max(max_dd, drawdown)
    
    return max_dd
```

### 4. Volatility

Portfolio volatility measures the standard deviation of returns.

```python
def calculate_volatility(self, returns, annualized=True):
    """Calculate portfolio volatility."""
    if len(returns) < 2:
        return 0
    
    mean_return = sum(returns) / len(returns)
    variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
    volatility = variance ** 0.5
    
    if annualized:
        volatility *= (252 ** 0.5)  # Annualize assuming 252 trading days
    
    return volatility
```

### 5. Sharpe Ratio

Sharpe ratio measures risk-adjusted returns.

```python
def calculate_sharpe_ratio(self, returns, risk_free_rate=0.02):
    """Calculate Sharpe ratio."""
    if not returns:
        return 0
    
    mean_return = sum(returns) / len(returns)
    volatility = self.calculate_volatility(returns)
    
    if volatility == 0:
        return 0
    
    return (mean_return - risk_free_rate) / volatility
```

## Risk Controls

### 1. Position-Level Controls

#### Maximum Position Size
```python
def validate_position_size(self, asset_id, quantity, price):
    """Validate position size against limits."""
    position_value = quantity * price
    max_position_value = self.portfolio_value * 0.5  # 50% max per asset
    
    if position_value > max_position_value:
        raise ValueError(f"Position size {position_value} exceeds limit {max_position_value}")
    
    return True
```

#### Stop-Loss Implementation
```python
def check_stop_loss(self, position):
    """Check if position should be closed due to stop-loss."""
    current_pnl = self.calculate_position_pnl(position)
    entry_value = position['quantity'] * position['entry_price']
    stop_loss_threshold = entry_value * 0.05  # 5% stop-loss
    
    return current_pnl < -stop_loss_threshold
```

### 2. Portfolio-Level Controls

#### Maximum Portfolio Drawdown
```python
def check_drawdown_limit(self, current_nav, max_nav):
    """Check if portfolio drawdown exceeds limit."""
    drawdown = (max_nav - current_nav) / max_nav
    max_drawdown_limit = 0.10  # 10% maximum drawdown
    
    return drawdown > max_drawdown_limit
```

#### Concentration Limits
```python
def check_concentration_limits(self, asset_allocations):
    """Check if any asset exceeds concentration limit."""
    max_allocation = 0.50  # 50% maximum allocation per asset
    
    for asset, allocation in asset_allocations.items():
        if allocation > max_allocation:
            return False
    
    return True
```

### 3. System-Level Controls

#### Volatility Limits
```python
def check_volatility_limit(self, current_volatility):
    """Check if portfolio volatility exceeds limit."""
    max_volatility = 0.50  # 50% maximum volatility
    
    return current_volatility > max_volatility
```

#### VaR Limits
```python
def check_var_limit(self, current_var, portfolio_value):
    """Check if VaR exceeds limit."""
    max_var_ratio = 0.05  # 5% maximum VaR as % of portfolio
    
    return current_var > portfolio_value * max_var_ratio
```

## Risk Monitoring

### 1. Real-Time Risk Dashboard

The risk dashboard provides continuous monitoring of key risk metrics:

```python
def get_risk_metrics(self):
    """Get comprehensive risk metrics."""
    portfolio_value = self.portfolio.get_portfolio_value()
    returns = self.calculate_returns()
    
    return {
        'portfolio_value': portfolio_value,
        'var_1d': self.calculate_var(returns, 0.05),
        'cvar_1d': self.calculate_cvar(returns, 0.05),
        'max_drawdown': self.calculate_max_drawdown(self.nav_history),
        'volatility': self.calculate_volatility(returns),
        'sharpe_ratio': self.calculate_sharpe_ratio(returns),
        'concentration': self.calculate_concentration(),
        'risk_score': self.calculate_risk_score()
    }
```

### 2. Anomaly Detection

The system monitors for various risk-related anomalies:

```python
def detect_risk_anomalies(self):
    """Detect risk-related anomalies."""
    anomalies = []
    
    # Check for excessive volatility
    current_vol = self.calculate_volatility(self.recent_returns)
    if current_vol > self.volatility_threshold:
        anomalies.append({
            'type': 'volatility_spike',
            'severity': 'warning',
            'value': current_vol,
            'threshold': self.volatility_threshold
        })
    
    # Check for VaR breach
    current_var = self.calculate_var(self.recent_returns)
    if current_var > self.var_threshold:
        anomalies.append({
            'type': 'var_breach',
            'severity': 'critical',
            'value': current_var,
            'threshold': self.var_threshold
        })
    
    return anomalies
```

### 3. Risk Score Calculation

The system calculates a composite risk score:

```python
def calculate_risk_score(self):
    """Calculate composite risk score (0-100)."""
    score = 0
    
    # Volatility component (0-30 points)
    vol_score = min(30, self.current_volatility * 100)
    score += vol_score
    
    # Drawdown component (0-25 points)
    dd_score = min(25, self.current_drawdown * 250)
    score += dd_score
    
    # VaR component (0-25 points)
    var_ratio = self.current_var / self.portfolio_value
    var_score = min(25, var_ratio * 500)
    score += var_score
    
    # Concentration component (0-20 points)
    max_concentration = max(self.asset_allocations.values())
    conc_score = min(20, max_concentration * 40)
    score += conc_score
    
    return min(100, score)
```

## Automated Risk Response

### 1. Risk-Based Position Sizing

The system adjusts position sizes based on current risk levels:

```python
def calculate_risk_adjusted_size(self, base_size, risk_score):
    """Calculate risk-adjusted position size."""
    if risk_score < 30:
        risk_multiplier = 1.0  # Full size
    elif risk_score < 60:
        risk_multiplier = 0.8  # Reduce by 20%
    elif risk_score < 80:
        risk_multiplier = 0.5  # Reduce by 50%
    else:
        risk_multiplier = 0.2  # Reduce by 80%
    
    return base_size * risk_multiplier
```

### 2. Automatic Position Reduction

When risk limits are breached, the system automatically reduces positions:

```python
def reduce_positions_on_risk_breach(self, risk_anomalies):
    """Reduce positions when risk limits are breached."""
    for anomaly in risk_anomalies:
        if anomaly['severity'] == 'critical':
            # Close all positions
            self.close_all_positions()
        elif anomaly['severity'] == 'warning':
            # Reduce position sizes by 50%
            self.reduce_position_sizes(0.5)
```

### 3. Emergency Stop Mechanism

The system includes an emergency stop mechanism:

```python
def emergency_stop(self, reason):
    """Execute emergency stop of all trading activities."""
    self.logger.critical(f"Emergency stop triggered: {reason}")
    
    # Close all positions
    self.close_all_positions()
    
    # Stop all trading
    self.stop_trading()
    
    # Notify risk management
    self.notify_risk_management(reason)
```

## Risk Reporting

### 1. Daily Risk Report

The system generates daily risk reports:

```python
def generate_daily_risk_report(self):
    """Generate daily risk report."""
    return {
        'date': datetime.now().date(),
        'portfolio_value': self.portfolio_value,
        'daily_pnl': self.daily_pnl,
        'var_1d': self.var_1d,
        'cvar_1d': self.cvar_1d,
        'max_drawdown': self.max_drawdown,
        'volatility': self.volatility,
        'sharpe_ratio': self.sharpe_ratio,
        'risk_score': self.risk_score,
        'anomalies': self.detect_risk_anomalies(),
        'recommendations': self.generate_risk_recommendations()
    }
```

### 2. Risk Dashboard Visualization

The risk dashboard provides real-time visualization of risk metrics:

```python
def generate_risk_dashboard(self):
    """Generate risk dashboard with charts."""
    return {
        'var_chart': self.create_var_chart(),
        'drawdown_chart': self.create_drawdown_chart(),
        'volatility_chart': self.create_volatility_chart(),
        'concentration_chart': self.create_concentration_chart(),
        'risk_score_gauge': self.create_risk_score_gauge()
    }
```

## Stress Testing

### 1. Historical Stress Tests

The system performs historical stress tests:

```python
def run_historical_stress_test(self, stress_scenarios):
    """Run historical stress tests."""
    results = {}
    
    for scenario_name, scenario_data in stress_scenarios.items():
        # Apply stress scenario
        stressed_returns = self.apply_stress_scenario(scenario_data)
        
        # Calculate stressed VaR
        stressed_var = self.calculate_var(stressed_returns)
        
        # Calculate stressed CVaR
        stressed_cvar = self.calculate_cvar(stressed_returns)
        
        results[scenario_name] = {
            'var': stressed_var,
            'cvar': stressed_cvar,
            'max_loss': min(stressed_returns),
            'recovery_time': self.calculate_recovery_time(stressed_returns)
        }
    
    return results
```

### 2. Monte Carlo Simulation

The system uses Monte Carlo simulation for risk assessment:

```python
def run_monte_carlo_simulation(self, num_simulations=10000):
    """Run Monte Carlo simulation for risk assessment."""
    simulated_returns = []
    
    for _ in range(num_simulations):
        # Generate random scenario
        scenario = self.generate_random_scenario()
        simulated_return = self.calculate_scenario_return(scenario)
        simulated_returns.append(simulated_return)
    
    return {
        'var_95': self.calculate_var(simulated_returns, 0.05),
        'var_99': self.calculate_var(simulated_returns, 0.01),
        'cvar_95': self.calculate_cvar(simulated_returns, 0.05),
        'cvar_99': self.calculate_cvar(simulated_returns, 0.01),
        'expected_return': sum(simulated_returns) / len(simulated_returns),
        'worst_case': min(simulated_returns)
    }
```

## Risk Limits Configuration

### 1. Default Risk Limits

The system uses the following default risk limits:

```python
DEFAULT_RISK_LIMITS = {
    'max_position_size': 0.50,      # 50% of portfolio per asset
    'max_portfolio_drawdown': 0.10,  # 10% maximum drawdown
    'max_volatility': 0.50,          # 50% maximum volatility
    'max_var_ratio': 0.05,           # 5% maximum VaR as % of portfolio
    'max_concentration': 0.50,       # 50% maximum allocation per asset
    'stop_loss_threshold': 0.05,     # 5% stop-loss per position
    'risk_score_threshold': 80       # 80 maximum risk score
}
```

### 2. Dynamic Risk Limits

The system can adjust risk limits based on market conditions:

```python
def adjust_risk_limits(self, market_conditions):
    """Adjust risk limits based on market conditions."""
    if market_conditions['volatility_regime'] == 'high':
        self.max_volatility *= 0.8  # Reduce volatility limit
        self.max_position_size *= 0.7  # Reduce position size limit
    elif market_conditions['volatility_regime'] == 'low':
        self.max_volatility *= 1.2  # Increase volatility limit
        self.max_position_size *= 1.1  # Increase position size limit
```

## Risk Management Integration

### 1. Trading System Integration

Risk management is integrated throughout the trading system:

- **Pre-Trade**: Risk checks before position entry
- **During Trade**: Continuous risk monitoring
- **Post-Trade**: Risk impact assessment

### 2. Portfolio Management Integration

Risk management informs portfolio decisions:

- **Asset Allocation**: Risk-adjusted allocation
- **Rebalancing**: Risk-based rebalancing triggers
- **Diversification**: Risk concentration monitoring

### 3. System Monitoring Integration

Risk management is part of the overall system monitoring:

- **Health Checks**: Risk metrics included in system health
- **Anomaly Detection**: Risk anomalies trigger system alerts
- **Automated Response**: Risk breaches trigger automated actions

This comprehensive risk management framework ensures that the trading system operates within acceptable risk parameters while maintaining the ability to generate returns through statistical arbitrage strategies.
