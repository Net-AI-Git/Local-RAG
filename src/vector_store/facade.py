"""
Vector Store Facade

This module provides the main entry points for vector store operations.
It orchestrates vector storage, search, and VDB loading operations.

Why:
- Provides simple, single-function interfaces for vector operations
- Encapsulates complexity of vector store operations
- Handles error coordination
- Follows Facade pattern for clean API

What:
- Coordinates Milvus client operations
- Handles vector storage
- Performs vector search
- Loads VDB from file (POC)
"""

from pathlib import Path
from typing import List, Dict, Any, Optional

from ..config.config import load_config
from ..exceptions.custom_exceptions import VectorStoreError
from ..utils.logger_setup import get_logger
from .milvus_client import MilvusClient
from .milvus_loader import load_vdb_from_file
from .collection_manager import CollectionManager
from .state_manager import StateManager

logger = get_logger(__name__)


def store_vectors(
    vectors: List[List[float]],
    ids: List[str],
    metadatas: List[Dict[str, Any]],
    collection_name: str = "documents",
    host: Optional[str] = None,
    port: Optional[int] = None,
) -> None:
    """
    Store vectors in Milvus vector database.

    This is the main entry point for storing vectors. It creates a Milvus
    client, ensures the collection exists, and inserts the vectors.

    Why:
    - Single function for vector storage
    - Simplifies usage for callers
    - Handles collection setup
    - Provides consistent interface

    What:
    - Creates Milvus client
    - Ensures collection exists
    - Inserts vectors with metadata
    - Handles errors

    Args:
        vectors: List of embedding vectors to store.
        ids: List of unique IDs for each vector.
        metadatas: List of metadata dictionaries for each vector.
        collection_name: Name of the collection (default: documents).
        host: Optional Milvus host (from config if not provided).
        port: Optional Milvus port (from config if not provided).

    Raises:
        VectorStoreError: If vector storage fails.

    Example:
        >>> store_vectors(
        ...     vectors=embeddings,
        ...     ids=chunk_ids,
        ...     metadatas=metadata_list
        ... )
    """
    try:
        # Load config if not provided
        if host is None or port is None:
            config = load_config()
            host = host or config.get("MILVUS_HOST", "localhost")
            port = port or int(config.get("MILVUS_PORT", 19530))

        # Create client and connect
        client = MilvusClient(host=host, port=port, collection_name=collection_name)
        client.connect()

        # Ensure collection exists
        if vectors:
            dimension = len(vectors[0])
            collection_manager = CollectionManager(client)
            collection_manager.ensure_collection_exists(collection_name, dimension)

        # Insert vectors
        client.insert_vectors(
            vectors=vectors,
            ids=ids,
            metadatas=metadatas,
            collection_name=collection_name,
        )

        logger.info(f"Stored {len(vectors)} vectors in {collection_name}")

    except Exception as e:
        if isinstance(e, VectorStoreError):
            raise
        raise VectorStoreError(f"Failed to store vectors: {e}") from e


def search_vectors(
    query_vector: List[float],
    top_k: int = 20,
    collection_name: str = "documents",
    host: Optional[str] = None,
    port: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """
    Search for similar vectors in Milvus.

    This is the main entry point for vector search. It performs exact search
    (100% coverage) to find the most similar vectors to the query vector.

    Why:
    - Single function for vector search
    - Simplifies usage for callers
    - Handles exact search requirement
    - Provides consistent interface

    What:
    - Creates Milvus client
    - Performs similarity search
    - Returns top-k results
    - Handles errors

    Args:
        query_vector: Query embedding vector.
        top_k: Number of results to return (default: 20).
        collection_name: Name of the collection (default: documents).
        host: Optional Milvus host (from config if not provided).
        port: Optional Milvus port (from config if not provided).

    Returns:
        List[Dict[str, Any]]: List of search results with id, score, and metadata.

    Raises:
        VectorStoreError: If search fails.

    Example:
        >>> results = search_vectors(query_vector, top_k=20)
        >>> print(f"Found {len(results)} results")
    """
    try:
        # Load config if not provided
        if host is None or port is None:
            config = load_config()
            host = host or config.get("MILVUS_HOST", "localhost")
            port = port or int(config.get("MILVUS_PORT", 19530))

        # Create client and connect
        client = MilvusClient(host=host, port=port, collection_name=collection_name)
        client.connect()

        # Perform search
        results = client.search_vectors(
            query_vector=query_vector,
            top_k=top_k,
            collection_name=collection_name,
        )

        logger.debug(f"Search returned {len(results)} results")
        return results

    except Exception as e:
        if isinstance(e, VectorStoreError):
            raise
        raise VectorStoreError(f"Failed to search vectors: {e}") from e


def load_vdb(vdb_path: Path) -> Optional[MilvusClient]:
    """
    Load vector database from file (POC mode).

    This function loads the vector database from a file for POC purposes.
    It creates a Milvus client and loads the VDB data.

    Why:
    - Supports POC file-based VDB requirement
    - Simplifies POC setup
    - Handles file-based persistence
    - Provides consistent interface

    What:
    - Creates Milvus client
    - Loads VDB from file
    - Returns client instance
    - Handles missing file

    Args:
        vdb_path: Path to VDB file.

    Returns:
        Optional[MilvusClient]: Client instance if successful, None if file doesn't exist.

    Raises:
        VectorStoreError: If VDB loading fails.

    Example:
        >>> client = load_vdb(Path("data/vdb/vectors.milvus"))
        >>> if client:
        ...     print("VDB loaded successfully")
    """
    try:
        config = load_config()
        host = config.get("MILVUS_HOST", "localhost")
        port = int(config.get("MILVUS_PORT", 19530))

        client = MilvusClient(host=host, port=port)
        return load_vdb_from_file(client, vdb_path)

    except Exception as e:
        if isinstance(e, VectorStoreError):
            raise
        raise VectorStoreError(f"Failed to load VDB: {e}") from e

