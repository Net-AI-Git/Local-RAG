"""
Centralized Logging Setup

This module configures the application-wide logger with color-coded output.
The logger uses HTML span-based color formatting for different log levels.

Why:
- Centralized logging ensures consistent log format across the application
- Color-coded output improves readability in console/terminal
- Single logger instance prevents configuration duplication
- HTML-based colors work with various output formats

What:
- Configures root logger with custom formatter
- Sets up color coding for different log levels
- Provides functions to get logger instances
- Ensures no print() statements are needed
"""

import logging
import sys
from typing import Optional

from ..config.settings import LOG_LEVEL, LOG_FORMAT


class ColoredFormatter(logging.Formatter):
    """
    Custom formatter that adds HTML span-based colors to log messages.

    This formatter wraps log messages in HTML span tags with appropriate
    colors based on the log level. This provides visual distinction
    between different types of log messages.

    Color scheme:
    - ERROR: Red
    - WARNING: Orange
    - INFO: White
    - DEBUG: Light Green
    """

    # Color mapping for log levels
    COLORS = {
        "ERROR": '<span style="color:red;">',
        "WARNING": '<span style="color:orange;">',
        "INFO": '<span style="color:white;">',
        "DEBUG": '<span style="color:lightgreen;">',
    }
    RESET = "</span>"

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record with color coding.

        Args:
            record: Log record to format.

        Returns:
            str: Formatted log message with color tags.
        """
        # Get base formatted message
        message = super().format(record)

        # Add color based on level
        level_name = record.levelname
        if level_name in self.COLORS:
            color_tag = self.COLORS[level_name]
            # Wrap the entire message in color span
            message = f"{color_tag}{message}{self.RESET}"

        return message


_logger: Optional[logging.Logger] = None


def setup_logger(name: str = "local_rag", level: str = LOG_LEVEL) -> logging.Logger:
    """
    Set up and configure the application logger.

    This function creates and configures the root logger for the application.
    It sets up a console handler with colored output and configures the
    log level. This should be called once at application startup.

    Why:
    - Provides single point of logger configuration
    - Ensures consistent logging across all modules
    - Sets up color-coded output for better readability

    What:
    - Creates logger with specified name
    - Adds console handler with colored formatter
    - Sets log level from configuration
    - Returns configured logger instance

    Args:
        name: Logger name (default: "local_rag").
        level: Log level string (default: from settings).

    Returns:
        logging.Logger: Configured logger instance.

    Example:
        >>> logger = setup_logger()
        >>> logger.info("Application started")
    """
    global _logger

    if _logger is not None:
        return _logger

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Create formatter
    formatter = ColoredFormatter(LOG_FORMAT)
    console_handler.setFormatter(formatter)

    # Add handler to logger
    logger.addHandler(console_handler)

    # Prevent propagation to root logger
    logger.propagate = False

    _logger = logger
    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get logger instance for a module.

    This function returns a logger instance. If the root logger has been
    set up, it returns a child logger with the specified name. Otherwise,
    it sets up the root logger first.

    Why:
    - Provides easy access to logger from any module
    - Ensures logger is set up if not already configured
    - Allows module-specific logger names

    What:
    - Checks if root logger exists
    - Sets up logger if needed
    - Returns child logger with specified name

    Args:
        name: Optional logger name. If None, returns root logger.

    Returns:
        logging.Logger: Logger instance for the module.

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Module initialized")
    """
    if _logger is None:
        setup_logger()

    if name is None:
        return _logger or logging.getLogger("local_rag")

    return logging.getLogger(f"local_rag.{name}")

