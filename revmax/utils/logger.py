"""Logging utilities for the RevMax SDK"""

import logging
from typing import Dict, Any, Optional, Callable, Union

# Set up the default logger
default_logger = logging.getLogger('revmax')
default_logger.setLevel(logging.INFO)

# Add console handler if not already present
if not default_logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    default_logger.addHandler(handler)


class Logger:
    """Logger class for RevMax SDK"""
    
    LOG_LEVELS = {
        'debug': logging.DEBUG,
        'info': logging.INFO,
        'warn': logging.WARNING,
        'error': logging.ERROR
    }
    
    def __init__(self, options: Optional[Dict[str, Any]] = None):
        """
        Initialize the logger
        
        Args:
            options: Logging options
        """
        options = options or {}
        self.enabled = options.get('enabled', True)
        
        # Set log level
        level_name = options.get('level', 'info').lower()
        self.level = self.LOG_LEVELS.get(level_name, logging.INFO)
        
        # Set custom handler if provided
        self.custom_handler = options.get('handler')
        
        # Use default logger instance
        self.logger = default_logger
        self.logger.setLevel(self.level)
    
    def log(self, level: str, message: str, data: Any = None):
        """
        Log a message
        
        Args:
            level: Log level
            message: Log message
            data: Additional data to log
        """
        if not self.enabled:
            return
        
        # Get numeric log level
        numeric_level = self.LOG_LEVELS.get(level.lower(), logging.INFO)
        
        # Skip if level is below configured level
        if numeric_level < self.level:
            return
        
        # Use custom handler if available
        if self.custom_handler:
            self.custom_handler(level, message, data)
            return
        
        # Format message with data if available
        log_message = message
        if data:
            log_message = f"{message} {data}"
        
        # Log to the standard logger
        self.logger.log(numeric_level, log_message)
    
    def debug(self, message: str, data: Any = None):
        """
        Log a debug message
        
        Args:
            message: Log message
            data: Additional data to log
        """
        self.log('debug', message, data)
    
    def info(self, message: str, data: Any = None):
        """
        Log an info message
        
        Args:
            message: Log message
            data: Additional data to log
        """
        self.log('info', message, data)
    
    def warn(self, message: str, data: Any = None):
        """
        Log a warning message
        
        Args:
            message: Log message
            data: Additional data to log
        """
        self.log('warn', message, data)
    
    def error(self, message: str, data: Any = None):
        """
        Log an error message
        
        Args:
            message: Log message
            data: Additional data to log
        """
        self.log('error', message, data) 