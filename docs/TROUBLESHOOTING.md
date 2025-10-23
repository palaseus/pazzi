# Troubleshooting Guide

This document provides solutions to common issues encountered when using the hedge fund software suite, including debugging techniques, error resolution, and system maintenance procedures.

## Common Issues and Solutions

### 1. Zero-Trade Issue (RESOLVED)

**Problem**: System executes 0 trades despite having trading signals.

**Root Cause**: Suboptimal parameter settings (epsilon and z-threshold) preventing trade execution.

**Solution**: Use optimal parameters from backtesting:
```python
# Apply optimal parameters
orchestrator.apply_optimal_parameters()
# Results in: ε=0.3, z=0.5, achieving 20 trades per 30 cycles
```

**Prevention**: Always run parameter optimization before live trading.

### 2. Module Initialization Errors

**Problem**: Modules fail to initialize with "None module" errors.

**Symptoms**:
- `ValueError: All module references must be non-None`
- Module-specific initialization failures

**Solution**:
```python
# Ensure all modules are properly initialized
bank = Bank()
portfolio = PortfolioManager(bank, 'PORTFOLIO_ID', decimal.Decimal('1000000'))
# ... initialize all other modules in correct order
```

**Debugging Steps**:
1. Check module import statements
2. Verify module initialization order
3. Ensure all required parameters are provided
4. Check for circular dependencies

### 3. Thread Safety Issues

**Problem**: Race conditions and data corruption in multi-threaded operations.

**Symptoms**:
- Inconsistent data between threads
- Deadlocks or hanging operations
- Memory corruption

**Solution**:
```python
# Use proper locking mechanisms
with self.monitoring_lock:
    # Access shared data
    self.performance_history['nav_history'].append(nav)

# Use thread-safe data structures
from collections import deque
self.performance_history = {'nav_history': deque(maxlen=1000)}
```

**Prevention**:
- Always use locks for shared data access
- Use thread-safe data structures
- Avoid shared mutable state when possible

### 4. Memory Leaks

**Problem**: Memory usage continuously increases over time.

**Symptoms**:
- Memory usage grows beyond expected levels
- System becomes slow or unresponsive
- Out of memory errors

**Solution**:
```python
# Use rolling windows to limit memory usage
self._price_history[asset_id] = self._price_history[asset_id][-20:]

# Clear old data periodically
if len(self.performance_history['nav_history']) > 1000:
    self.performance_history['nav_history'].clear()
```

**Prevention**:
- Use fixed-size data structures
- Implement periodic cleanup routines
- Monitor memory usage regularly

### 5. Dashboard Generation Failures

**Problem**: HTML dashboards fail to generate or display incorrectly.

**Symptoms**:
- Missing dashboard files
- Broken HTML rendering
- JavaScript errors

**Solution**:
```python
# Ensure directory exists
os.makedirs('docs/reports', exist_ok=True)

# Validate HTML content
with open('dashboard.html', 'w') as f:
    f.write(html_content)

# Check file permissions
os.chmod('dashboard.html', 0o644)
```

**Debugging Steps**:
1. Check file permissions
2. Verify directory structure
3. Validate HTML content
4. Check JavaScript console for errors

### 6. Parameter Optimization Failures

**Problem**: Parameter optimization produces poor results or fails.

**Symptoms**:
- Low success rates
- No optimal parameters found
- Optimization process hangs

**Solution**:
```python
# Use appropriate parameter ranges
parameter_ranges = {
    'epsilon': [0.1, 0.3, 0.5, 0.7],
    'z_threshold': [0.5, 0.8, 1.0, 1.2]
}

# Ensure sufficient data for optimization
if len(price_history) < 20:
    raise ValueError("Insufficient price history for optimization")
```

**Prevention**:
- Use appropriate parameter ranges
- Ensure sufficient historical data
- Validate input data quality

### 7. Risk Calculation Errors

**Problem**: Risk metrics calculation fails or produces invalid results.

**Symptoms**:
- NaN or infinite values in risk metrics
- VaR/CVaR calculation errors
- Negative volatility values

**Solution**:
```python
# Validate input data
if not returns or len(returns) < 2:
    return 0

# Handle edge cases
if volatility == 0:
    return 0

# Use safe mathematical operations
try:
    sharpe_ratio = (mean_return - risk_free_rate) / volatility
except ZeroDivisionError:
    sharpe_ratio = 0
```

**Prevention**:
- Validate input data before calculations
- Handle edge cases appropriately
- Use safe mathematical operations

### 8. File I/O Errors

**Problem**: File operations fail due to permissions or disk space.

**Symptoms**:
- Permission denied errors
- Disk space errors
- File not found errors

**Solution**:
```python
# Check file permissions
if not os.access('file.txt', os.W_OK):
    os.chmod('file.txt', 0o644)

# Check disk space
import shutil
free_space = shutil.disk_usage('.').free
if free_space < 1024 * 1024:  # 1MB
    raise OSError("Insufficient disk space")

# Use absolute paths
absolute_path = os.path.abspath('file.txt')
```

**Prevention**:
- Check file permissions before writing
- Monitor disk space usage
- Use absolute paths for file operations

## Debugging Techniques

### 1. Logging and Monitoring

**Enable Debug Logging**:
```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)

# Use in code
logger = logging.getLogger(__name__)
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

**Performance Monitoring**:
```python
import time
import psutil

# Monitor execution time
start_time = time.perf_counter()
# ... perform operation
end_time = time.perf_counter()
execution_time = end_time - start_time
print(f"Operation took {execution_time:.4f} seconds")

# Monitor memory usage
memory_usage = psutil.Process().memory_info().rss / 1024 / 1024
print(f"Memory usage: {memory_usage:.2f} MB")
```

### 2. Unit Testing

**Test Individual Components**:
```python
def test_portfolio_valuation():
    """Test portfolio valuation calculation."""
    bank = Bank()
    portfolio = PortfolioManager(bank, 'TEST', decimal.Decimal('1000000'))
    
    # Add test assets
    portfolio.add_asset('AAPL', decimal.Decimal('100'), decimal.Decimal('150.00'))
    
    # Test valuation
    value = portfolio.get_portfolio_value()
    assert value == decimal.Decimal('15000.00')
```

**Test Error Conditions**:
```python
def test_invalid_input_handling():
    """Test handling of invalid inputs."""
    with pytest.raises(ValueError):
        portfolio.add_asset('', decimal.Decimal('100'), decimal.Decimal('150.00'))
    
    with pytest.raises(ValueError):
        portfolio.add_asset('AAPL', decimal.Decimal('-100'), decimal.Decimal('150.00'))
```

### 3. System Health Checks

**Comprehensive Health Check**:
```python
def run_system_health_check():
    """Run comprehensive system health check."""
    health_status = {}
    
    # Check module initialization
    try:
        bank = Bank()
        health_status['bank'] = True
    except Exception as e:
        health_status['bank'] = False
        print(f"Bank initialization failed: {e}")
    
    # Check memory usage
    memory_usage = psutil.Process().memory_info().rss / 1024 / 1024
    health_status['memory'] = memory_usage < 100  # 100MB limit
    
    # Check disk space
    free_space = shutil.disk_usage('.').free / 1024 / 1024
    health_status['disk'] = free_space > 100  # 100MB free space
    
    return health_status
```

### 4. Performance Profiling

**Profile Execution Time**:
```python
import cProfile
import pstats

# Profile function execution
profiler = cProfile.Profile()
profiler.enable()

# Run your code
run_trading_simulation()

profiler.disable()

# Analyze results
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # Top 10 functions
```

**Memory Profiling**:
```python
from memory_profiler import profile

@profile
def memory_intensive_function():
    """Function to profile for memory usage."""
    # Your code here
    pass
```

## Error Resolution Procedures

### 1. System Recovery

**Graceful Shutdown**:
```python
def emergency_shutdown():
    """Emergency shutdown procedure."""
    try:
        # Stop all threads
        orchestrator.shutdown_gracefully()
        
        # Save current state
        save_system_state()
        
        # Log shutdown reason
        logger.critical("Emergency shutdown executed")
        
    except Exception as e:
        logger.error(f"Emergency shutdown failed: {e}")
```

**State Recovery**:
```python
def recover_system_state():
    """Recover system from saved state."""
    try:
        # Load saved state
        state = load_system_state()
        
        # Reinitialize modules
        reinitialize_modules(state)
        
        # Validate system health
        health_status = run_system_health_check()
        
        if all(health_status.values()):
            logger.info("System recovery successful")
        else:
            logger.error("System recovery failed")
            
    except Exception as e:
        logger.error(f"System recovery failed: {e}")
```

### 2. Data Recovery

**Backup Critical Data**:
```python
def backup_system_data():
    """Backup critical system data."""
    backup_files = [
        'portfolio_state.json',
        'trading_history.json',
        'risk_metrics.json',
        'performance_data.json'
    ]
    
    for file in backup_files:
        if os.path.exists(file):
            shutil.copy2(file, f'backup/{file}')
```

**Restore from Backup**:
```python
def restore_system_data():
    """Restore system data from backup."""
    backup_files = glob.glob('backup/*.json')
    
    for backup_file in backup_files:
        original_file = backup_file.replace('backup/', '')
        shutil.copy2(backup_file, original_file)
```

### 3. Configuration Recovery

**Reset to Default Configuration**:
```python
def reset_to_default_config():
    """Reset system to default configuration."""
    default_config = {
        'epsilon': 0.3,
        'z_threshold': 0.5,
        'trade_size': 500000,
        'volatility': 0.2
    }
    
    # Apply default configuration
    apply_configuration(default_config)
```

## Maintenance Procedures

### 1. Regular Maintenance

**Daily Maintenance**:
```python
def daily_maintenance():
    """Perform daily maintenance tasks."""
    # Clean up old log files
    cleanup_old_logs()
    
    # Backup critical data
    backup_system_data()
    
    # Check system health
    health_status = run_system_health_check()
    
    # Generate maintenance report
    generate_maintenance_report(health_status)
```

**Weekly Maintenance**:
```python
def weekly_maintenance():
    """Perform weekly maintenance tasks."""
    # Clean up old data
    cleanup_old_data()
    
    # Optimize database
    optimize_database()
    
    # Update system metrics
    update_system_metrics()
    
    # Generate performance report
    generate_performance_report()
```

### 2. Performance Optimization

**Memory Optimization**:
```python
def optimize_memory_usage():
    """Optimize memory usage."""
    # Clear old data
    clear_old_data()
    
    # Compact data structures
    compact_data_structures()
    
    # Force garbage collection
    import gc
    gc.collect()
```

**CPU Optimization**:
```python
def optimize_cpu_usage():
    """Optimize CPU usage."""
    # Reduce calculation frequency
    reduce_calculation_frequency()
    
    # Use more efficient algorithms
    use_efficient_algorithms()
    
    # Cache frequently used data
    cache_frequent_data()
```

### 3. Security Maintenance

**Access Control**:
```python
def check_access_permissions():
    """Check file access permissions."""
    critical_files = [
        'portfolio_state.json',
        'trading_history.json',
        'risk_metrics.json'
    ]
    
    for file in critical_files:
        if os.path.exists(file):
            permissions = oct(os.stat(file).st_mode)[-3:]
            if permissions != '644':
                os.chmod(file, 0o644)
```

**Data Validation**:
```python
def validate_system_data():
    """Validate system data integrity."""
    # Check portfolio data
    validate_portfolio_data()
    
    # Check trading history
    validate_trading_history()
    
    # Check risk metrics
    validate_risk_metrics()
```

## Prevention Strategies

### 1. Proactive Monitoring

**Continuous Health Monitoring**:
```python
def continuous_health_monitor():
    """Continuously monitor system health."""
    while True:
        health_status = run_system_health_check()
        
        if not all(health_status.values()):
            logger.warning("System health degraded")
            # Take corrective action
        
        time.sleep(60)  # Check every minute
```

**Performance Monitoring**:
```python
def performance_monitor():
    """Monitor system performance."""
    while True:
        # Monitor response times
        response_time = measure_response_time()
        
        if response_time > 5.0:  # 5 second threshold
            logger.warning(f"High response time: {response_time}s")
        
        # Monitor memory usage
        memory_usage = psutil.Process().memory_info().rss / 1024 / 1024
        
        if memory_usage > 100:  # 100MB threshold
            logger.warning(f"High memory usage: {memory_usage}MB")
        
        time.sleep(30)  # Check every 30 seconds
```

### 2. Error Prevention

**Input Validation**:
```python
def validate_inputs(asset_id, quantity, price):
    """Validate input parameters."""
    if not asset_id or not isinstance(asset_id, str):
        raise ValueError("Asset ID must be a non-empty string")
    
    if quantity <= 0:
        raise ValueError("Quantity must be positive")
    
    if price <= 0:
        raise ValueError("Price must be positive")
```

**Resource Management**:
```python
def manage_resources():
    """Manage system resources."""
    # Set memory limits
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (100 * 1024 * 1024, 100 * 1024 * 1024))  # 100MB
    
    # Set CPU limits
    resource.setrlimit(resource.RLIMIT_CPU, (300, 300))  # 5 minutes
```

This troubleshooting guide provides comprehensive solutions for common issues and maintenance procedures to ensure the hedge fund software suite operates reliably and efficiently.
