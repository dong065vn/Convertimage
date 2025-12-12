"""
Logging Module
Hệ thống logging cho ứng dụng
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, List
from logging.handlers import RotatingFileHandler


# Global logger instance
_logger: Optional[logging.Logger] = None


def init_logger(level: str = "INFO", log_dir: str = "logs") -> logging.Logger:
    """
    Initialize logger with file and console handlers
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory to store log files
    
    Returns:
        Logger instance
    """
    global _logger
    
    # Create logs directory
    os.makedirs(log_dir, exist_ok=True)
    
    # Create logger
    _logger = logging.getLogger("ImageConverter")
    _logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    # Remove existing handlers
    _logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler with rotation
    log_file = os.path.join(log_dir, f"app_{datetime.now().strftime('%Y%m%d')}.log")
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Add handlers
    _logger.addHandler(file_handler)
    _logger.addHandler(console_handler)
    
    _logger.info("=" * 80)
    _logger.info("Logger initialized")
    _logger.info("=" * 80)
    
    return _logger


def get_logger() -> logging.Logger:
    """
    Get logger instance
    
    Returns:
        Logger instance
    """
    global _logger
    if _logger is None:
        _logger = init_logger()
    return _logger


class ErrorTracker:
    """Track and manage application errors"""
    
    def __init__(self, max_errors: int = 100):
        self.max_errors = max_errors
        self.errors: List[dict] = []
        self.logger = get_logger()
    
    def add_error(self, error_type: str, message: str, details: Optional[str] = None):
        """Add error to tracker"""
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'type': error_type,
            'message': message,
            'details': details
        }
        
        self.errors.insert(0, error_entry)
        
        # Limit size
        if len(self.errors) > self.max_errors:
            self.errors = self.errors[:self.max_errors]
        
        # Log error
        self.logger.error(f"{error_type}: {message}")
        if details:
            self.logger.debug(f"Details: {details}")
    
    def get_recent_errors(self, count: int = 10) -> List[dict]:
        """Get recent errors"""
        return self.errors[:count]
    
    def clear_errors(self):
        """Clear all errors"""
        self.errors.clear()
        self.logger.info("Error tracker cleared")
    
    def get_error_count(self) -> int:
        """Get total error count"""
        return len(self.errors)
    
    def export_errors(self, file_path: str) -> bool:
        """Export errors to file"""
        try:
            import json
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.errors, f, indent=4, ensure_ascii=False)
            self.logger.info(f"Errors exported to {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to export errors: {e}")
            return False
