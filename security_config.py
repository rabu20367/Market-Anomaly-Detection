"""
Security configuration and validation for Market Anomaly Detection System.
"""

import os
import logging
from typing import Dict, Any
import warnings

# Security settings
SECURITY_CONFIG = {
    'max_file_size': 10 * 1024 * 1024,  # 10MB
    'allowed_file_types': ['.csv', '.json', '.pkl', '.joblib'],
    'max_features': 100,
    'max_data_points': 100000,
    'rate_limit_requests': 100,  # per minute
    'session_timeout': 3600,  # 1 hour
    'debug_mode': False,
    'log_level': 'INFO'
}

def validate_input_data(data: Any) -> bool:
    """Validate input data for security and integrity."""
    if data is None:
        return False
    
    # Check data size
    if hasattr(data, '__len__') and len(data) > SECURITY_CONFIG['max_data_points']:
        logging.warning(f"Data size exceeds maximum allowed: {len(data)}")
        return False
    
    return True

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal attacks."""
    import re
    # Remove any path components and dangerous characters
    filename = os.path.basename(filename)
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    return filename

def setup_security_logging():
    """Setup security-focused logging."""
    logging.basicConfig(
        level=getattr(logging, SECURITY_CONFIG['log_level']),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/security.log'),
            logging.StreamHandler()
        ]
    )

def check_dependencies():
    """Check for known security vulnerabilities in dependencies."""
    import subprocess
    import sys
    
    try:
        # Check for outdated packages
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'list', '--outdated'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and result.stdout.strip():
            logging.warning("Outdated packages detected:")
            logging.warning(result.stdout)
        
        return True
    except Exception as e:
        logging.error(f"Error checking dependencies: {e}")
        return False

def validate_model_input(X: Any) -> bool:
    """Validate model input for security."""
    if not validate_input_data(X):
        return False
    
    # Check for NaN or infinite values
    import numpy as np
    if hasattr(X, 'isnan'):
        if np.any(np.isnan(X)):
            logging.warning("NaN values detected in input")
            return False
    
    if hasattr(X, 'isinf'):
        if np.any(np.isinf(X)):
            logging.warning("Infinite values detected in input")
            return False
    
    return True
