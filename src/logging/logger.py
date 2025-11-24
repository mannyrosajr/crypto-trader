# src/logging/logger.py
"""
Configures and provides a centralized logging system for the application.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from typing import Dict

def setup_logging(config: Dict):
    """
    Initializes the logging configuration based on parameters from the config file.

    Args:
        config (Dict): The 'logging' section of the configuration YAML.
    """
    log_level = config.get("level", "INFO").upper()
    log_file = config.get("log_file", "logs/trading_activity.log")
    log_size_mb = config.get("log_size_mb", 5)
    log_rotations = config.get("log_rotations", 10)

    # Ensure the logs directory exists
    # TODO: Create the directory if it doesn't exist. For now, assume it does.

    # Get the root logger
    logger = logging.getLogger()
    logger.setLevel(log_level)

    # Prevent duplicate handlers if this function is called multiple times
    if logger.hasHandlers():
        logger.handlers.clear()

    # Create a formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Create a handler for console output
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setLevel(log_level)
    stdout_handler.setFormatter(formatter)
    logger.addHandler(stdout_handler)

    # Create a rotating file handler
    try:
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=log_size_mb * 1024 * 1024,
            backupCount=log_rotations
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except FileNotFoundError:
        # This can happen if the 'logs' directory doesn't exist.
        logging.error(f"Could not create log file at '{log_file}'. Please ensure the directory exists.")
        # Continue with just console logging.

    logging.info("Logging system initialized.")

def get_logger(name: str) -> logging.Logger:
    """
    Returns a logger instance for a specific module.

    Args:
        name (str): The name of the logger, typically __name__ of the calling module.

    Returns:
        logging.Logger: An instance of the logger.
    """
    return logging.getLogger(name)
