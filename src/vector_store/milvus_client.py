"""
Milvus Client for Vector Database Operations

This module provides a client for interacting with Milvus vector database.
It handles connection management, collection operations, and vector storage/retrieval.

Why:
- Encapsulates Milvus API complexity
- Provides consistent interface for vector operations
- Handles connection management
- Supports exact search (100% coverage)

What:
- Manages Milvus connections
- Creates and manages collections
- Stores vectors with metadata
- Performs exact search operations
"""

from typing import List, Dict, Any, Optional

from pymilvus import (
    connections,
    Collection,
    FieldSchema,
    CollectionSchema,
    DataType,
    utility,
)

from ..exceptions.custom_exceptions import VectorStoreError
from ..utils.logger_setup import get_logger

logger = get_logger(__name__)


class MilvusClient:
    """
    Client for Milvus vector database operations.

    This class provides a high-level interface to Milvus for storing and
    searching vectors. It handles connection management, collection creation,
    and vector operations.

    Why:
    - Abstracts Milvus API details
    - Provides consistent error handling
    - Manages connections efficiently
    - Supports exact search requirement

    Attributes:
        host: Milvus server host.
        port: Milvus server port.
        collection_name: Name of the collection to use.
        connection_alias: Alias for the connection.
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 19530,
        collection_name: str = "documents",
    ):
        """
        Initialize Milvus client.

        Args:
            host: Milvus server host (default: localhost).
            port: Milvus server port (default: 19530).
            collection_name: Name of the collection (default: documents).
        """
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.connection_alias = "default"
        self._connected = False

    def connect(self) -> None:
        """
        Connect to Milvus server.

        This method establishes a connection to the Milvus server. It should
        be called before performing any operations.

        Why:
        - Establishes connection to Milvus
        - Required before any operations
        - Handles connection errors

        What:
        - Connects to Milvus server
        - Sets connection status
        - Handles connection errors

        Raises:
            VectorStoreError: If connection fails.
        """
        try:
            connections.connect(
                alias=self.connection_alias,
                host=self.host,
                port=self.port,
            )
            self._connected = True
            logger.info(f"Connected to Milvus at {self.host}:{self.port}")

        except Exception as e:
            raise VectorStoreError(f"Failed to connect to Milvus: {e}") from e

    def disconnect(self) -> None:
        """
        Disconnect from Milvus server.

        This method closes the connection to Milvus. It should be called
        when done with operations to free resources.

        Why:
        - Closes connection properly
        - Frees resources
        - Good practice for cleanup

        What:
        - Disconnects from Milvus
        - Updates connection status
        """
        if self._connected:
            try:
                connections.disconnect(self.connection_alias)
                self._connected = False
                logger.info("Disconnected from Milvus")
            except Exception as e:
                logger.warning(f"Error disconnecting from Milvus: {e}")

    def create_collection(
        self, dimension: int, collection_name: Optional[str] = None
    ) -> None:
        """
        Create a new collection in Milvus.

        This method creates a collection with the specified dimension for
        storing vectors. The collection includes fields for id, vector, and metadata.

        Why:
        - Sets up collection structure
        - Defines schema for vectors
        - Required before storing vectors
        - Supports metadata storage

        What:
        - Defines collection schema
        - Creates collection in Milvus
        - Handles existing collection

        Args:
            dimension: Dimension of embedding vectors.
            collection_name: Optional collection name (uses instance default if not provided).

        Raises:
            VectorStoreError: If collection creation fails.
        """
        collection_name = collection_name or self.collection_name

        try:
            # Check if collection already exists
            if utility.has_collection(collection_name, using=self.connection_alias):
                logger.info(f"Collection {collection_name} already exists")
                return

            # Define schema
            fields = [
                FieldSchema(
                    name="id",
                    dtype=DataType.VARCHAR,
                    max_length=255,
                    is_primary=True,
                ),
                FieldSchema(
                    name="vector",
                    dtype=DataType.FLOAT_VECTOR,
                    dim=dimension,
                ),
                FieldSchema(
                    name="metadata",
                    dtype=DataType.JSON,
                ),
            ]

            schema = CollectionSchema(
                fields=fields,
                description="Document chunks with embeddings",
            )

            # Create collection
            collection = Collection(
                name=collection_name,
                schema=schema,
                using=self.connection_alias,
            )

            logger.info(f"Created collection {collection_name} with dimension {dimension}")

        except Exception as e:
            raise VectorStoreError(f"Failed to create collection: {e}") from e

    def get_collection(
        self, collection_name: Optional[str] = None
    ) -> Collection:
        """
        Get collection instance.

        Args:
            collection_name: Optional collection name.

        Returns:
            Collection: Milvus collection instance.

        Raises:
            VectorStoreError: If collection does not exist.
        """
        collection_name = collection_name or self.collection_name

        if not utility.has_collection(collection_name, using=self.connection_alias):
            raise VectorStoreError(f"Collection {collection_name} does not exist")

        return Collection(
            name=collection_name,
            using=self.connection_alias,
        )

    def insert_vectors(
        self,
        vectors: List[List[float]],
        ids: List[str],
        metadatas: List[Dict[str, Any]],
        collection_name: Optional[str] = None,
    ) -> None:
        """
        Insert vectors into Milvus collection.

        This method inserts vectors along with their IDs and metadata into
        the specified collection. It handles batch insertion.

        Why:
        - Stores vectors in database
        - Associates vectors with metadata
        - Supports batch operations
        - Required for document indexing

        What:
        - Validates input data
        - Prepares data for insertion
        - Inserts into collection
        - Handles insertion errors

        Args:
            vectors: List of embedding vectors.
            ids: List of unique IDs for each vector.
            metadatas: List of metadata dictionaries for each vector.
            collection_name: Optional collection name.

        Raises:
            VectorStoreError: If insertion fails.
        """
        collection_name = collection_name or self.collection_name

        if not self._connected:
            self.connect()

        try:
            collection = self.get_collection(collection_name)

            # Prepare data for insertion
            data = [
                ids,
                vectors,
                metadatas,
            ]

            # Insert data
            collection.insert(data)
            collection.flush()

            logger.info(f"Inserted {len(vectors)} vectors into {collection_name}")

        except Exception as e:
            raise VectorStoreError(f"Failed to insert vectors: {e}") from e

    def search_vectors(
        self,
        query_vector: List[float],
        top_k: int = 20,
        collection_name: Optional[str] = None,
        search_params: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for similar vectors using exact search.

        This method performs a similarity search in the collection. For exact
        search (100% coverage), it uses linear search without indexes.

        Why:
        - Main search functionality
        - Supports exact search requirement
        - Returns top-k similar vectors
        - Includes metadata in results

        What:
        - Performs similarity search
        - Returns top-k results
        - Includes scores and metadata
        - Handles search errors

        Args:
            query_vector: Query embedding vector.
            top_k: Number of results to return (default: 20).
            collection_name: Optional collection name.
            search_params: Optional search parameters for exact search.

        Returns:
            List[Dict[str, Any]]: List of search results, each containing:
                - id: Vector ID
                - score: Similarity score
                - metadata: Associated metadata

        Raises:
            VectorStoreError: If search fails.
        """
        collection_name = collection_name or self.collection_name

        if not self._connected:
            self.connect()

        try:
            collection = self.get_collection(collection_name)

            # For exact search, use linear search without index
            # This ensures 100% coverage
            search_params = search_params or {
                "metric_type": "L2",
                "params": {"nprobe": 1},  # Linear search
            }

            # Perform search
            results = collection.search(
                data=[query_vector],
                anns_field="vector",
                param=search_params,
                limit=top_k,
                output_fields=["metadata"],
            )

            # Format results
            formatted_results: List[Dict[str, Any]] = []
            for hit in results[0]:
                formatted_results.append(
                    {
                        "id": hit.id,
                        "score": hit.score,
                        "metadata": hit.entity.get("metadata", {}),
                    }
                )

            logger.debug(f"Search returned {len(formatted_results)} results")
            return formatted_results

        except Exception as e:
            raise VectorStoreError(f"Failed to search vectors: {e}") from e

