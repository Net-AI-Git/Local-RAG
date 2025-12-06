"""
Main Entry Point for POC Application

This module is the main entry point for the Local RAG POC application.
It initializes the system, loads configuration, and starts the Gradio UI.

Why:
- Application entry point
- Handles startup sequence
- Loads configuration and VDB
- Launches UI

What:
- Loads and validates configuration
- Loads vector database
- Creates Gradio interface
- Launches application
"""

import sys
from pathlib import Path

from .config.config import load_config, validate_config
from .vector_store.facade import load_vdb
from .ui.gradio_interface import create_gradio_app
from .utils.logger_setup import setup_logger

logger = setup_logger()


def main() -> None:
    """
    Main entry point for the application.

    This function initializes the application by:
    1. Loading and validating configuration
    2. Loading vector database (if available)
    3. Creating and launching Gradio UI

    Why:
    - Application startup
    - Coordinates initialization
    - Handles errors gracefully
    - Launches user interface

    What:
    - Sets up logging
    - Loads configuration
    - Validates configuration
    - Loads VDB
    - Creates UI
    - Launches application

    Raises:
        SystemExit: If initialization fails.
    """
    logger.info("Starting Local RAG POC...")

    # Step 1: Load configuration
    logger.info("Loading configuration...")
    try:
        config = load_config()
        validate_config(config)
        logger.info("Configuration loaded successfully")
    except Exception as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    # Step 2: Load vector database
    logger.info("Loading vector database...")
    try:
        vdb_path = Path(config.get("VDB_PATH", "data/vdb/vectors.milvus"))
        vector_store = load_vdb(vdb_path)
        if vector_store:
            logger.info(f"VDB loaded from {vdb_path}")
        else:
            logger.warning("VDB file not found, starting with empty database")
            vector_store = None
    except Exception as e:
        logger.error(f"Error loading VDB: {e}")
        sys.exit(1)

    # Step 3: Create and launch Gradio UI
    logger.info("Starting Gradio interface...")
    try:
        app = create_gradio_app(vector_store, config)
        app.launch(share=False, server_name="127.0.0.1", server_port=7860)
    except Exception as e:
        logger.error(f"Error launching UI: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

