"""
Configuration Loading and Validation

This module provides functions to load configuration from environment variables
and validate that all required settings are present. It follows the POC requirement
that missing environment variables should stop the application.

Why:
- Centralized configuration management ensures consistency across the application
- Validation prevents runtime errors from missing configuration
- Environment-based configuration follows 12-factor app principles

What:
- Loads environment variables from .env file or system environment
- Validates that all required variables are present
- Returns a dictionary with all configuration values
"""

import os
from pathlib import Path
from typing import Dict, Any

from dotenv import load_dotenv

from .settings import REQUIRED_ENV_VARS, DEFAULT_SETTINGS
from ..exceptions.custom_exceptions import ConfigError


def load_config() -> Dict[str, Any]:
    """
    Load configuration from environment variables.

    This function loads all configuration from the .env file (if present) and
    system environment variables. It combines required and optional variables
    into a single configuration dictionary.

    Why:
    - Provides a single entry point for configuration loading
    - Handles both .env file and system environment variables
    - Sets up defaults for optional configuration

    What:
    - Loads .env file from project root
    - Collects all required environment variables
    - Adds default values for optional settings
    - Returns complete configuration dictionary

    Returns:
        Dict[str, Any]: Configuration dictionary containing all settings.
            Keys include:
            - Required: LLAMAPARSE_API_KEY, GEMINI_API_KEY, MILVUS_HOST, MILVUS_PORT
            - Optional: VDB_PATH, OUTPUT_DIR, PROCESSED_DIR, DOCUMENTS_DIR, STATE_FILE

    Raises:
        ConfigError: If any required environment variable is missing.

    Example:
        >>> config = load_config()
        >>> api_key = config["GEMINI_API_KEY"]
    """
    # Find project root (parent of src directory)
    project_root = Path(__file__).parent.parent.parent
    env_path = project_root / ".env"

    # Load .env file if it exists
    if env_path.exists():
        load_dotenv(env_path)
    else:
        # Try loading from current directory as fallback
        load_dotenv()

    config: Dict[str, Any] = {}

    # Load required environment variables
    for var in REQUIRED_ENV_VARS:
        value = os.getenv(var)
        if value is None:
            raise ConfigError(f"Missing required environment variable: {var}")
        config[var] = value

    # Add default values for optional settings
    for key, default_value in DEFAULT_SETTINGS.items():
        config[key] = os.getenv(key, default_value)

    return config


def validate_config(config: Dict[str, Any]) -> None:
    """
    Validate that configuration contains all required values.

    This function performs validation on the configuration dictionary to ensure
    that all required settings are present and non-empty. This is a safety check
    that can be called after load_config() or when using a pre-loaded config.

    Why:
    - Provides explicit validation separate from loading
    - Allows validation of configuration from other sources
    - Ensures configuration integrity before application startup

    What:
    - Checks that all required environment variables are present
    - Verifies that values are non-empty strings
    - Raises exception if validation fails

    Args:
        config: Configuration dictionary to validate.

    Returns:
        None: Function returns nothing if validation succeeds.

    Raises:
        ConfigError: If any required configuration is missing or empty.

    Example:
        >>> config = load_config()
        >>> validate_config(config)  # Raises ConfigError if invalid
    """
    for var in REQUIRED_ENV_VARS:
        if var not in config:
            raise ConfigError(f"Missing required configuration: {var}")
        if not config[var] or not isinstance(config[var], str):
            raise ConfigError(f"Empty or invalid configuration: {var}")

