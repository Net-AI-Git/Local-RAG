"""
Utilities Module

This module provides shared utility functions used throughout the application.
These are general-purpose functions that don't belong to any specific module.
"""

from .logger_setup import setup_logger, get_logger
from .file_utils import scan_directory, ensure_directory_exists

__all__ = [
    "setup_logger",
    "get_logger",
    "scan_directory",
    "ensure_directory_exists",
]

