"""
Logger Module - Centralized logging for AI Employee System
Handles all logging operations with file and console output.
"""

import logging
import os
from datetime import datetime
from pathlib import Path


class Logger:
    """Centralized logger for the AI Employee System."""
    
    def __init__(self, log_dir: str = "Logs", log_file: str = "app.log"):
        """
        Initialize the logger.
        
        Args:
            log_dir: Directory to store log files
            log_file: Name of the log file
        """
        self.log_dir = Path(log_dir)
        self.log_file = self.log_dir / log_file
        
        # Create logs directory if it doesn't exist
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Configure logger
        self.logger = logging.getLogger("AI_Employee")
        self.logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # File handler - for detailed logs
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(module)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        
        # Console handler - for important messages
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(message)
    
    def info(self, message: str) -> None:
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str) -> None:
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str) -> None:
        """Log error message."""
        self.logger.error(message)
    
    def critical(self, message: str) -> None:
        """Log critical message."""
        self.logger.critical(message)
    
    def task_start(self, task_name: str) -> None:
        """Log task start."""
        self.info(f"🚀 STARTING TASK: {task_name}")
    
    def task_complete(self, task_name: str) -> None:
        """Log task completion."""
        self.info(f"✅ COMPLETED TASK: {task_name}")
    
    def task_error(self, task_name: str, error: str) -> None:
        """Log task error."""
        self.error(f"❌ ERROR IN TASK: {task_name} - {error}")
    
    def plan_generated(self, task_name: str) -> None:
        """Log plan generation."""
        self.info(f"📋 PLAN GENERATED: {task_name}")
    
    def web_scraping(self, url: str) -> None:
        """Log web scraping action."""
        self.info(f"🌐 SCRAPING: {url}")
    
    def file_moved(self, src: str, dest: str) -> None:
        """Log file move operation."""
        self.info(f"📁 MOVED: {src} → {dest}")


# Global logger instance
_logger = None


def get_logger() -> Logger:
    """Get or create the global logger instance."""
    global _logger
    if _logger is None:
        _logger = Logger()
    return _logger


def log_debug(message: str) -> None:
    """Log debug message using global logger."""
    get_logger().debug(message)


def log_info(message: str) -> None:
    """Log info message using global logger."""
    get_logger().info(message)


def log_warning(message: str) -> None:
    """Log warning message using global logger."""
    get_logger().warning(message)


def log_error(message: str) -> None:
    """Log error message using global logger."""
    get_logger().error(message)


def log_critical(message: str) -> None:
    """Log critical message using global logger."""
    get_logger().critical(message)