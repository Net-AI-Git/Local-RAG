"""
Embedding Generator for Ingestion

This module generates embeddings for chunks during the ingestion process.
It handles batch processing for efficiency.

Why:
- Generates embeddings for ingestion
- Handles batch processing
- Integrates with embedding API
- Supports efficient ingestion

What:
- Processes chunks in batches
- Generates embeddings via API
- Adds embeddings to chunks
- Returns chunks with embeddings
"""

from typing import List, Dict, Any

from ..exceptions.custom_exceptions import IngestionError, EmbeddingError
from ..utils.logger_setup import get_logger
from ..embedding.facade import generate_embeddings
from ..config.settings import EMBEDDING_BATCH_SIZE

logger = get_logger(__name__)


class EmbeddingGenerator:
    """
    Generator for embeddings during ingestion.

    This class generates embeddings for chunks in batches during the
    ingestion process. It integrates with the embedding API.

    Why:
    - Generates embeddings efficiently
    - Handles batch processing
    - Integrates with embedding system
    - Supports ingestion pipeline

    Attributes:
        batch_size: Number of chunks to process per batch.
    """

    def __init__(self, batch_size: int = EMBEDDING_BATCH_SIZE):
        """
        Initialize embedding generator.

        Args:
            batch_size: Number of chunks per batch (default: from settings).
        """
        self.batch_size = batch_size

    def generate_for_chunks(
        self, chunks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Generate embeddings for all chunks.

        This method processes chunks in batches, generating embeddings
        for each batch and adding them to the chunks.

        Why:
        - Main entry point for embedding generation
        - Handles batch processing
        - Adds embeddings to chunks
        - Returns enriched chunks

        What:
        - Processes chunks in batches
        - Generates embeddings per batch
        - Adds embeddings to chunks
        - Returns chunks with embeddings

        Args:
            chunks: List of chunk dictionaries.

        Returns:
            List[Dict[str, Any]]: Chunks with embeddings added.

        Raises:
            IngestionError: If embedding generation fails.

        Example:
            >>> generator = EmbeddingGenerator()
            >>> chunks_with_embeddings = generator.generate_for_chunks(chunks)
            >>> print(f"Generated embeddings for {len(chunks_with_embeddings)} chunks")
        """
        try:
            logger.info(f"Generating embeddings for {len(chunks)} chunks")

            result: List[Dict[str, Any]] = []

            # Process in batches
            for i in range(0, len(chunks), self.batch_size):
                batch = chunks[i : i + self.batch_size]
                logger.debug(f"Processing batch {i // self.batch_size + 1}")

                # Extract texts
                texts = [chunk["text"] for chunk in batch]

                # Generate embeddings
                try:
                    embeddings = generate_embeddings(texts)
                except EmbeddingError as e:
                    raise IngestionError(f"Embedding generation failed: {e}") from e

                # Add embeddings to chunks
                for chunk, embedding in zip(batch, embeddings):
                    chunk["embedding"] = embedding
                    result.append(chunk)

                logger.debug(f"Generated embeddings for batch {i // self.batch_size + 1}")

            logger.info(f"Successfully generated embeddings for {len(result)} chunks")
            return result

        except Exception as e:
            if isinstance(e, IngestionError):
                raise
            raise IngestionError(f"Failed to generate embeddings: {e}") from e

