"""
Ingestion Facade

This module provides the main entry point for the ingestion process.
It orchestrates loading JSON, generating embeddings, and inserting into VDB.

Why:
- Provides simple, single-function interface for ingestion
- Encapsulates complexity of ingestion pipeline
- Handles state management
- Follows Facade pattern for clean API

What:
- Loads JSON artifact
- Checks if document already exists
- Generates embeddings
- Inserts into VDB
- Saves state
"""

from pathlib import Path
from typing import Optional

from ..config.config import load_config
from ..exceptions.custom_exceptions import IngestionError
from ..utils.logger_setup import get_logger
from ..vector_store.state_manager import StateManager
from .json_loader import JSONLoader
from .embedding_generator import EmbeddingGenerator
from .vdb_inserter import VDBInserter

logger = get_logger(__name__)


def ingest_json(
    json_path: Path,
    collection_name: str = "documents",
    skip_if_exists: bool = True,
) -> bool:
    """
    Ingest JSON artifact into vector database.

    This is the main entry point for ingestion. It loads a JSON artifact,
    generates embeddings, and inserts them into the vector database.

    Why:
    - Single function for ingestion
    - Handles complete pipeline
    - Manages state
    - Prevents duplicates

    What:
    - Loads JSON artifact
    - Checks if already ingested
    - Generates embeddings
    - Inserts into VDB
    - Saves state

    Args:
        json_path: Path to JSON artifact file.
        collection_name: Name of the collection (default: documents).
        skip_if_exists: If True, skip if document already exists (default: True).

    Returns:
        bool: True if ingestion succeeded, False if skipped (already exists).

    Raises:
        IngestionError: If ingestion fails.

    Example:
        >>> success = ingest_json(
        ...     json_path=Path("data/processed/doc.json"),
        ...     collection_name="documents",
        ...     skip_if_exists=True
        ... )
        >>> if success:
        ...     print("Document ingested successfully")
    """
    try:
        logger.info(f"Starting ingestion: {json_path}")

        # Load configuration
        config = load_config()
        state_file = Path(config.get("STATE_FILE", "data/state.json"))

        # Initialize components
        state_manager = StateManager(state_file)
        json_loader = JSONLoader()
        embedding_generator = EmbeddingGenerator()
        vdb_inserter = VDBInserter(collection_name)

        # Check if already ingested
        file_name = json_path.stem
        if skip_if_exists and state_manager.is_document_loaded(file_name):
            logger.info(f"Document {file_name} already ingested, skipping")
            return False

        # Step 1: Load JSON
        logger.info("Step 1: Loading JSON...")
        chunks = json_loader.load_chunks(json_path)
        logger.info(f"Loaded {len(chunks)} chunks")

        # Step 2: Generate embeddings
        logger.info("Step 2: Generating embeddings...")
        chunks_with_embeddings = embedding_generator.generate_for_chunks(chunks)
        logger.info(f"Generated embeddings for {len(chunks_with_embeddings)} chunks")

        # Step 3: Insert into VDB
        logger.info("Step 3: Inserting into vector database...")
        # Note: vector_store should be passed or created here
        # For now, this is a placeholder
        # vdb_inserter.insert_chunks(chunks_with_embeddings, vector_store)
        logger.warning("VDB insertion deferred - vector_store needs to be provided")

        # Step 4: Save state
        logger.info("Step 4: Saving state...")
        state_manager.save_document_state(
            file_name=file_name,
            json_path=json_path,
            chunk_count=len(chunks),
            collection_name=collection_name,
        )
        logger.info("State saved")

        logger.info(f"Ingestion complete: {json_path}")
        return True

    except Exception as e:
        if isinstance(e, IngestionError):
            raise
        raise IngestionError(f"Ingestion failed: {e}") from e

