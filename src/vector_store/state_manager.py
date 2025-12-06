"""
State Manager for Document Tracking

This module manages the state of ingested documents, tracking which documents
have been processed and stored in the vector database. It uses a JSON file
to persist state information.

Why:
- Tracks which documents are already ingested
- Prevents duplicate ingestion
- Maintains document metadata
- Supports state persistence

What:
- Saves document state after ingestion
- Checks if document already exists
- Loads state from file
- Manages state file
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

from ..exceptions.custom_exceptions import IngestionError
from ..utils.logger_setup import get_logger
from ..utils.file_utils import ensure_directory_exists, get_file_checksum

logger = get_logger(__name__)


class StateManager:
    """
    Manager for document ingestion state.

    This class tracks which documents have been ingested into the vector
    database. It uses a JSON file to persist state information.

    Why:
    - Prevents duplicate document ingestion
    - Tracks document metadata
    - Supports state persistence
    - Enables state recovery

    Attributes:
        state_file: Path to state JSON file.
    """

    def __init__(self, state_file: Path):
        """
        Initialize state manager.

        Args:
            state_file: Path to state JSON file.
        """
        self.state_file = state_file
        self._ensure_state_file()

    def _ensure_state_file(self) -> None:
        """
        Ensure state file exists, creating it if necessary.

        This method creates the state file with initial structure if it
        doesn't exist. This ensures the state file is always available.

        Why:
        - Prevents errors from missing state file
        - Initializes state structure
        - Handles file creation

        What:
        - Checks if file exists
        - Creates file with initial structure
        - Handles directory creation
        """
        if not self.state_file.exists():
            ensure_directory_exists(self.state_file.parent)
            initial_state = {
                "version": "1.0",
                "last_updated": datetime.now().isoformat(),
                "documents": [],
            }
            self._save_state(initial_state)
            logger.info(f"Created state file: {self.state_file}")

    def is_document_loaded(
        self, file_name: str, checksum: Optional[str] = None
    ) -> bool:
        """
        Check if a document is already loaded in the vector database.

        This method checks the state file to see if a document with the given
        name (and optionally checksum) has already been ingested.

        Why:
        - Prevents duplicate ingestion
        - Checks document state
        - Supports skip_if_exists functionality
        - Uses checksum for accuracy

        What:
        - Loads state from file
        - Searches for document by name
        - Optionally checks checksum
        - Returns boolean result

        Args:
            file_name: Name of the document file.
            checksum: Optional checksum for more accurate matching.

        Returns:
            bool: True if document is loaded, False otherwise.
        """
        state = self._load_state()
        documents = state.get("documents", [])

        for doc in documents:
            if doc["file_name"] == file_name:
                if checksum is None:
                    return True
                if doc.get("checksum") == checksum:
                    return True

        return False

    def save_document_state(
        self,
        file_name: str,
        json_path: Path,
        chunk_count: int,
        collection_name: str,
        checksum: Optional[str] = None,
    ) -> None:
        """
        Save document state after successful ingestion.

        This method records that a document has been successfully ingested
        into the vector database. It saves metadata about the document.

        Why:
        - Records successful ingestion
        - Stores document metadata
        - Enables duplicate detection
        - Supports state tracking

        What:
        - Calculates checksum if not provided
        - Creates document record
        - Updates state file
        - Handles file writing

        Args:
            file_name: Name of the document file.
            json_path: Path to the JSON artifact file.
            chunk_count: Number of chunks in the document.
            collection_name: Name of the collection where document is stored.
            checksum: Optional checksum (calculated if not provided).

        Raises:
            IngestionError: If state saving fails.
        """
        try:
            state = self._load_state()

            # Calculate checksum if not provided
            if checksum is None:
                checksum = get_file_checksum(json_path)

            # Create document record
            doc_record = {
                "file_name": file_name,
                "checksum": checksum,
                "json_path": str(json_path),
                "chunk_count": chunk_count,
                "collection_name": collection_name,
                "ingested_at": datetime.now().isoformat(),
                "embedding_model": "google-gemini",
            }

            # Remove existing record for this file (if any)
            documents = state.get("documents", [])
            documents = [d for d in documents if d["file_name"] != file_name]

            # Add new record
            documents.append(doc_record)
            state["documents"] = documents
            state["last_updated"] = datetime.now().isoformat()

            # Save state
            self._save_state(state)
            logger.info(f"Saved state for document: {file_name}")

        except Exception as e:
            raise IngestionError(f"Failed to save document state: {e}") from e

    def get_loaded_documents(self) -> List[str]:
        """
        Get list of all loaded document names.

        Returns:
            List[str]: List of document file names that have been ingested.
        """
        state = self._load_state()
        return [doc["file_name"] for doc in state.get("documents", [])]

    def _load_state(self) -> Dict[str, Any]:
        """
        Load state from file.

        Returns:
            Dict[str, Any]: State dictionary.

        Raises:
            IngestionError: If state loading fails.
        """
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            raise IngestionError(f"Failed to load state: {e}") from e

    def _save_state(self, state: Dict[str, Any]) -> None:
        """
        Save state to file.

        Args:
            state: State dictionary to save.
        """
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

