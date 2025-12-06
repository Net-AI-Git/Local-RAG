"""
JSON Loader for Ingestion

This module loads and validates JSON artifact files for ingestion.
It ensures the JSON structure is valid before processing.

Why:
- Loads JSON artifacts for ingestion
- Validates JSON structure
- Ensures data integrity
- Handles file I/O

What:
- Reads JSON files
- Validates structure
- Converts to internal format
- Returns chunk data
"""

import json
from pathlib import Path
from typing import List, Dict, Any

from ..exceptions.custom_exceptions import IngestionError
from ..utils.logger_setup import get_logger

logger = get_logger(__name__)


class JSONLoader:
    """
    Loader for JSON artifact files.

    This class handles loading and validation of JSON artifact files
    that were created by the document processing pipeline.

    Why:
    - Loads JSON artifacts
    - Validates structure
    - Ensures data integrity
    - Provides chunk data

    Attributes:
        None: This is a stateless loader class.
    """

    def __init__(self):
        """Initialize JSON loader."""
        pass

    def load_chunks(self, json_path: Path) -> List[Dict[str, Any]]:
        """
        Load chunks from JSON artifact file.

        This method reads a JSON artifact file, validates its structure,
        and returns the chunk data for ingestion.

        Why:
        - Main entry point for loading JSON
        - Validates file structure
        - Returns chunk data
        - Handles file errors

        What:
        - Reads JSON file
        - Validates structure
        - Validates each chunk
        - Returns chunk list

        Args:
            json_path: Path to JSON artifact file.

        Returns:
            List[Dict[str, Any]]: List of chunk dictionaries.

        Raises:
            IngestionError: If loading or validation fails.

        Example:
            >>> loader = JSONLoader()
            >>> chunks = loader.load_chunks(Path("data/processed/doc.json"))
            >>> print(f"Loaded {len(chunks)} chunks")
        """
        try:
            if not json_path.exists():
                raise IngestionError(f"JSON file not found: {json_path}")

            logger.info(f"Loading JSON from {json_path}")
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Validate structure
            if not isinstance(data, list):
                raise IngestionError("JSON must be a list of chunks")

            # Validate each chunk
            for idx, chunk in enumerate(data):
                if not self._validate_chunk(chunk):
                    raise IngestionError(f"Invalid chunk at index {idx}")

            logger.info(f"Loaded {len(data)} chunks from JSON")
            return data

        except Exception as e:
            if isinstance(e, IngestionError):
                raise
            raise IngestionError(f"Failed to load JSON: {e}") from e

    def _validate_chunk(self, chunk: Dict[str, Any]) -> bool:
        """
        Validate a single chunk structure.

        Args:
            chunk: Chunk dictionary to validate.

        Returns:
            bool: True if chunk is valid, False otherwise.
        """
        required_fields = ["id", "text", "metadata"]
        return all(field in chunk for field in required_fields)

