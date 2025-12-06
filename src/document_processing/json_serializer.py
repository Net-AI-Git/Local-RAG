"""
JSON Serializer for Document Nodes

This module handles serialization of Node objects to JSON format for storage.
It validates the schema before saving to ensure data integrity.

Why:
- Provides consistent JSON serialization
- Validates data before saving
- Handles file I/O operations
- Ensures proper JSON formatting

What:
- Converts Node objects to JSON-serializable dictionaries
- Validates JSON schema
- Saves JSON to file
- Handles encoding and formatting
"""

import json
from pathlib import Path
from typing import List, Dict, Any

from ..exceptions.custom_exceptions import SerializationError
from ..utils.logger_setup import get_logger
from ..utils.file_utils import ensure_directory_exists
from .models import Node

logger = get_logger(__name__)


class JSONSerializer:
    """
    Serializer for converting Nodes to JSON format.

    This class handles the serialization of Node objects to JSON files.
    It ensures proper formatting, validation, and file writing.

    Why:
    - Centralizes JSON serialization logic
    - Validates data before saving
    - Handles file operations safely
    - Ensures consistent JSON format

    Attributes:
        None: This is a stateless serializer class.
    """

    def __init__(self):
        """Initialize JSON serializer."""
        pass

    def serialize_nodes(self, nodes: List[Node]) -> List[Dict[str, Any]]:
        """
        Serialize Node objects to JSON-serializable dictionaries.

        This method converts a list of Node objects to dictionaries that
        can be serialized to JSON. Each node is converted using its to_dict()
        method.

        Why:
        - Converts our data models to JSON format
        - Prepares data for file storage
        - Maintains data structure integrity

        What:
        - Iterates through nodes
        - Converts each node to dictionary
        - Returns list of dictionaries

        Args:
            nodes: List of Node objects to serialize.

        Returns:
            List[Dict[str, Any]]: List of dictionaries ready for JSON serialization.

        Example:
            >>> serializer = JSONSerializer()
            >>> json_data = serializer.serialize_nodes(nodes)
            >>> serializer.save_to_file(json_data, "output.json")
        """
        return [node.to_dict() for node in nodes]

    def save_to_file(
        self, data: List[Dict[str, Any]], output_path: Path
    ) -> None:
        """
        Save serialized data to JSON file.

        This method writes the serialized node data to a JSON file with
        proper formatting and encoding. It ensures the output directory
        exists before writing.

        Why:
        - Provides file writing functionality
        - Handles directory creation
        - Ensures proper JSON formatting
        - Uses UTF-8 encoding for international characters

        What:
        - Ensures output directory exists
        - Writes JSON with indentation
        - Uses UTF-8 encoding
        - Handles file writing errors

        Args:
            data: List of dictionaries to save.
            output_path: Path to output JSON file.

        Returns:
            None: Function returns nothing.

        Raises:
            SerializationError: If file writing fails.

        Example:
            >>> serializer.save_to_file(json_data, Path("data/processed/doc.json"))
        """
        try:
            # Ensure output directory exists
            ensure_directory_exists(output_path.parent)

            # Write JSON file
            logger.info(f"Saving JSON to {output_path}")
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.info(f"Successfully saved {len(data)} nodes to {output_path}")

        except Exception as e:
            raise SerializationError(f"Failed to save JSON file: {str(e)}") from e

    def validate_schema(self, data: List[Dict[str, Any]]) -> bool:
        """
        Validate that data conforms to expected JSON schema.

        This method checks that all items in the data list have the required
        fields: "id", "text", and "metadata". This ensures data integrity
        before saving or processing.

        Why:
        - Prevents saving invalid data
        - Catches schema errors early
        - Ensures data consistency
        - Provides validation before operations

        What:
        - Checks each item has required fields
        - Validates field types
        - Returns validation result

        Args:
            data: List of dictionaries to validate.

        Returns:
            bool: True if schema is valid, False otherwise.

        Example:
            >>> if serializer.validate_schema(json_data):
            ...     serializer.save_to_file(json_data, path)
        """
        required_fields = ["id", "text", "metadata"]

        for idx, item in enumerate(data):
            if not isinstance(item, dict):
                logger.error(f"Item {idx} is not a dictionary")
                return False

            for field in required_fields:
                if field not in item:
                    logger.error(f"Item {idx} missing required field: {field}")
                    return False

            # Validate metadata is a dictionary
            if not isinstance(item["metadata"], dict):
                logger.error(f"Item {idx} metadata is not a dictionary")
                return False

        return True

