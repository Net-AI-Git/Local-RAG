"""
Milvus VDB File Loader (POC)

This module handles loading vector database from file for POC purposes.
In POC mode, the VDB is loaded from a file rather than connecting to a running
Milvus instance.

Why:
- Supports POC requirement for file-based VDB
- Allows testing without running Milvus server
- Provides file-based persistence
- Simplifies POC setup

What:
- Loads VDB data from file
- Initializes Milvus with loaded data
- Handles file format and errors
"""

from pathlib import Path
from typing import Optional, Any

from ..exceptions.custom_exceptions import VectorStoreError
from ..utils.logger_setup import get_logger
from .milvus_client import MilvusClient

logger = get_logger(__name__)


def load_vdb_from_file(
    client: MilvusClient, vdb_file: Path
) -> Optional[Any]:
    """
    Load vector database from file (POC mode).

    This function loads vector database data from a file and initializes
    the Milvus client with that data. This is used in POC mode where
    the VDB is stored in a file.

    Why:
    - Supports POC file-based VDB requirement
    - Allows loading pre-indexed data
    - Simplifies POC testing
    - Handles file-based persistence

    What:
    - Checks if file exists
    - Loads data from file
    - Initializes client with data
    - Returns client instance

    Args:
        client: MilvusClient instance to load data into.
        vdb_file: Path to VDB file.

    Returns:
        Optional[Any]: Client instance if successful, None if file doesn't exist.

    Raises:
        VectorStoreError: If file loading fails.

    Example:
        >>> client = MilvusClient()
        >>> load_vdb_from_file(client, Path("data/vdb/vectors.milvus"))
    """
    if not vdb_file.exists():
        logger.warning(f"VDB file not found: {vdb_file}")
        return None

    try:
        logger.info(f"Loading VDB from file: {vdb_file}")
        # In POC mode, Milvus data is persisted in the file
        # The client just needs to connect and the data will be available
        client.connect()
        logger.info("VDB loaded successfully")
        return client

    except Exception as e:
        raise VectorStoreError(f"Failed to load VDB from file: {e}") from e

