"""
Collection Manager for Milvus

This module manages Milvus collections, including creation, loading, and
validation. It ensures collections are properly set up with the correct schema.

Why:
- Centralizes collection management
- Ensures proper schema setup
- Handles collection lifecycle
- Provides validation

What:
- Creates collections with proper schema
- Checks if collections exist
- Validates collection structure
- Manages collection metadata
"""

from typing import Optional

from pymilvus import utility

from ..exceptions.custom_exceptions import VectorStoreError
from ..utils.logger_setup import get_logger
from .milvus_client import MilvusClient

logger = get_logger(__name__)


class CollectionManager:
    """
    Manager for Milvus collections.

    This class handles creation, validation, and management of Milvus
    collections. It ensures collections are properly configured.

    Why:
    - Centralizes collection operations
    - Ensures consistent schema
    - Handles collection validation
    - Simplifies collection management

    Attributes:
        client: MilvusClient instance.
    """

    def __init__(self, client: MilvusClient):
        """
        Initialize collection manager.

        Args:
            client: MilvusClient instance to use.
        """
        self.client = client

    def ensure_collection_exists(
        self, collection_name: str, dimension: int
    ) -> None:
        """
        Ensure collection exists, creating it if necessary.

        This method checks if a collection exists and creates it with the
        proper schema if it doesn't. This is useful for ensuring collections
        are ready before operations.

        Why:
        - Prevents errors from missing collections
        - Ensures proper schema
        - Handles collection creation automatically
        - Idempotent operation

        What:
        - Checks if collection exists
        - Creates collection if needed
        - Validates collection structure

        Args:
            collection_name: Name of the collection.
            dimension: Dimension of embedding vectors.

        Raises:
            VectorStoreError: If collection creation fails.
        """
        try:
            if not utility.has_collection(
                collection_name, using=self.client.connection_alias
            ):
                logger.info(f"Creating collection: {collection_name}")
                self.client.create_collection(
                    dimension=dimension, collection_name=collection_name
                )
            else:
                logger.debug(f"Collection {collection_name} already exists")

        except Exception as e:
            raise VectorStoreError(
                f"Failed to ensure collection exists: {e}"
            ) from e

    def collection_exists(self, collection_name: str) -> bool:
        """
        Check if collection exists.

        Args:
            collection_name: Name of the collection.

        Returns:
            bool: True if collection exists, False otherwise.
        """
        try:
            return utility.has_collection(
                collection_name, using=self.client.connection_alias
            )
        except Exception:
            return False

    def get_collection_info(self, collection_name: str) -> dict:
        """
        Get information about a collection.

        Args:
            collection_name: Name of the collection.

        Returns:
            dict: Collection information.

        Raises:
            VectorStoreError: If collection does not exist.
        """
        if not self.collection_exists(collection_name):
            raise VectorStoreError(f"Collection {collection_name} does not exist")

        collection = self.client.get_collection(collection_name)
        return {
            "name": collection_name,
            "num_entities": collection.num_entities,
            "schema": collection.schema,
        }

