"""
Configuration settings for the Market Anomaly Detection System.
"""

import os
from typing import Dict, List

# Data Configuration
DATA_CONFIG = {
    'symbols': ['^GSPC', '^VIX', '^TNX', '^TYX', 'GLD', 'TLT'],
    'period': '5y',
    'interval': '1d',
    'cache_dir': 'data/cache'
}

# Model Configuration
MODEL_CONFIG = {
    'contamination': 0.1,
    'test_size': 0.2,
    'random_state': 42,
    'n_estimators': 100,
    'max_depth': 10,
    'learning_rate': 0.1
}

# Feature Configuration
FEATURE_CONFIG = {
    'lookback_windows': [5, 10, 20, 50, 200],
    'volatility_windows': [5, 20, 60],
    'momentum_windows': [5, 20, 60],
    'rsi_window': 14
}

# Strategy Configuration
STRATEGY_CONFIG = {
    'base_capital': 1000000,
    'risk_free_rate': 0.02,
    'crash_thresholds': [0.4, 0.6, 0.8],
    'hedge_threshold': 0.6
}

# Dashboard Configuration
DASHBOARD_CONFIG = {
    'refresh_interval': 30,  # seconds
    'max_history': 1000,
    'chart_height': 400
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'logs/system.log'
}

# API Configuration
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 8000,
    'debug': False
}

# Environment Configuration
ENV_CONFIG = {
    'development': {
        'debug': True,
        'log_level': 'DEBUG',
        'auto_refresh': True
    },
    'production': {
        'debug': False,
        'log_level': 'INFO',
        'auto_refresh': False
    }
}

def get_config(environment: str = 'development') -> Dict:
    """Get configuration for specified environment."""
    config = {
        'data': DATA_CONFIG,
        'model': MODEL_CONFIG,
        'features': FEATURE_CONFIG,
        'strategy': STRATEGY_CONFIG,
        'dashboard': DASHBOARD_CONFIG,
        'logging': LOGGING_CONFIG,
        'api': API_CONFIG,
        'environment': ENV_CONFIG.get(environment, ENV_CONFIG['development'])
    }
    
    return config

def create_directories():
    """Create necessary directories."""
    directories = [
        'data/cache',
        'models',
        'logs',
        'reports'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
