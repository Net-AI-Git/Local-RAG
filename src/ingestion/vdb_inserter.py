"""
VDB Inserter for Ingestion

This module handles insertion of chunks with embeddings into the Milvus
vector database during the ingestion process.

Why:
- Inserts vectors into VDB
- Handles batch insertion
- Manages collection operations
- Supports ingestion pipeline

What:
- Prepares data for insertion
- Inserts vectors with metadata
- Handles insertion errors
- Manages collection state
"""

from typing import List, Dict, Any

from ..exceptions.custom_exceptions import IngestionError, VectorStoreError
from ..utils.logger_setup import get_logger
from ..vector_store.facade import store_vectors

logger = get_logger(__name__)


class VDBInserter:
    """
    Inserter for vector database operations.

    This class handles insertion of chunks with embeddings into the Milvus
    vector database. It prepares data and manages insertion operations.

    Why:
    - Inserts vectors into VDB
    - Handles data preparation
    - Manages insertion operations
    - Supports ingestion pipeline

    Attributes:
        collection_name: Name of the collection to insert into.
    """

    def __init__(self, collection_name: str = "documents"):
        """
        Initialize VDB inserter.

        Args:
            collection_name: Name of the collection (default: documents).
        """
        self.collection_name = collection_name

    def insert_chunks(
        self,
        chunks: List[Dict[str, Any]],
        vector_store: Any,
    ) -> None:
        """
        Insert chunks with embeddings into vector database.

        This method prepares chunks for insertion and inserts them into
        the Milvus vector database with their embeddings and metadata.

        Why:
        - Main entry point for VDB insertion
        - Prepares data for insertion
        - Inserts vectors and metadata
        - Handles insertion errors

        What:
        - Extracts vectors, IDs, and metadata
        - Inserts into vector database
        - Handles errors
        - Logs insertion progress

        Args:
            chunks: List of chunks with embeddings.
            vector_store: Vector store instance for insertion.

        Raises:
            IngestionError: If insertion fails.

        Example:
            >>> inserter = VDBInserter()
            >>> inserter.insert_chunks(chunks_with_embeddings, client)
            >>> print("Chunks inserted successfully")
        """
        try:
            if not chunks:
                logger.warning("No chunks to insert")
                return

            logger.info(f"Inserting {len(chunks)} chunks into {self.collection_name}")

            # Prepare data for insertion
            vectors = [chunk["embedding"] for chunk in chunks]
            ids = [chunk["id"] for chunk in chunks]
            metadatas = [chunk["metadata"] for chunk in chunks]

            # Insert into vector database
            try:
                store_vectors(
                    vectors=vectors,
                    ids=ids,
                    metadatas=metadatas,
                    collection_name=self.collection_name,
                )
            except VectorStoreError as e:
                raise IngestionError(f"Vector store insertion failed: {e}") from e

            logger.info(f"Successfully inserted {len(chunks)} chunks")

        except Exception as e:
            if isinstance(e, IngestionError):
                raise
            raise IngestionError(f"Failed to insert chunks: {e}") from e

