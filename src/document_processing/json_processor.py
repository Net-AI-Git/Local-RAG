"""
JSON Processor for LlamaParse Output

This module processes and validates JSON output from LlamaParse API.
It ensures the JSON structure is valid and enriches metadata as needed.

Why:
- Validates JSON structure before further processing
- Provides opportunity to enrich metadata
- Ensures data consistency
- Handles edge cases in API responses

What:
- Validates JSON structure
- Processes nodes from JSON
- Enriches metadata if needed
- Converts to our Node structure
"""

from typing import Dict, List, Any

from ..exceptions.custom_exceptions import ProcessingError
from ..utils.logger_setup import get_logger
from .models import Node, NodeMetadata

logger = get_logger(__name__)


class JSONProcessor:
    """
    Processor for JSON output from LlamaParse.

    This class handles validation and processing of JSON data from LlamaParse.
    It ensures the structure is valid and can enrich metadata as needed.

    Why:
    - Centralizes JSON validation logic
    - Provides metadata enrichment capabilities
    - Ensures data quality before serialization
    - Handles edge cases in API responses

    Attributes:
        None: This is a stateless processor class.
    """

    def __init__(self):
        """Initialize JSON processor."""
        pass

    def process_llamaparse_json(
        self, llamaparse_json: Dict[str, Any], file_name: str
    ) -> List[Node]:
        """
        Process JSON from LlamaParse into Node objects.

        This method validates the JSON structure and converts it to our
        Node format. LlamaParse already provides structured nodes with
        hierarchy, so this mainly validates and enriches metadata.

        Why:
        - Validates JSON structure before use
        - Converts to our internal Node format
        - Enriches metadata if needed
        - Ensures data consistency

        What:
        - Validates JSON structure
        - Processes each node in the JSON
        - Enriches metadata
        - Returns list of Node objects

        Args:
            llamaparse_json: JSON dictionary from LlamaParse API.
            file_name: Name of the source PDF file.

        Returns:
            List[Node]: Processed node objects.

        Raises:
            ProcessingError: If JSON structure is invalid or processing fails.

        Example:
            >>> processor = JSONProcessor()
            >>> nodes = processor.process_llamaparse_json(json_data, "doc.pdf")
        """
        # Validate structure
        if not self.validate_structure(llamaparse_json):
            raise ProcessingError("Invalid LlamaParse JSON structure")

        # Extract nodes from JSON
        nodes_data = llamaparse_json.get("nodes", [])
        if not nodes_data:
            logger.warning("No nodes found in LlamaParse JSON")
            return []

        # Process each node
        nodes: List[Node] = []
        for item in nodes_data:
            try:
                node = self._process_node(item, file_name)
                nodes.append(node)
            except Exception as e:
                logger.warning(f"Failed to process node: {e}")
                continue

        logger.info(f"Processed {len(nodes)} nodes from LlamaParse JSON")
        return nodes

    def validate_structure(self, json_data: Dict[str, Any]) -> bool:
        """
        Validate JSON structure from LlamaParse.

        This method checks that the JSON has the expected structure with
        a "nodes" key containing a list of node objects.

        Why:
        - Catches invalid JSON early
        - Prevents processing errors downstream
        - Provides clear validation logic

        What:
        - Checks JSON is a dictionary
        - Verifies "nodes" key exists
        - Validates nodes is a list

        Args:
            json_data: JSON dictionary to validate.

        Returns:
            bool: True if structure is valid, False otherwise.
        """
        if not isinstance(json_data, dict):
            logger.error("JSON data is not a dictionary")
            return False

        if "nodes" not in json_data:
            logger.error("JSON missing 'nodes' key")
            return False

        if not isinstance(json_data["nodes"], list):
            logger.error("'nodes' is not a list")
            return False

        return True

    def _process_node(self, item: Dict[str, Any], file_name: str) -> Node:
        """
        Process a single node from JSON.

        Args:
            item: Node data from JSON.
            file_name: Name of the source file.

        Returns:
            Node: Processed node object.
        """
        node_id = item.get("id", f"node_{hash(str(item))}")
        text = item.get("text", "")

        # Create metadata
        metadata = NodeMetadata(
            file_name=file_name,
            page_number=item.get("page", 0),
            section_path=item.get("section_path", ""),
            parent_id=item.get("parent_id"),
            node_type=item.get("type", "text"),
            is_parent_document=item.get("is_parent_document", False),
            additional_metadata=self._enrich_metadata(item),
        )

        return Node(id=node_id, text=text, metadata=metadata)

    def _enrich_metadata(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich metadata with additional information if needed.

        This method can add additional metadata fields that aren't provided
        by LlamaParse but are useful for our system.

        Args:
            item: Node data from JSON.

        Returns:
            Dict[str, Any]: Additional metadata dictionary.
        """
        # Placeholder for future metadata enrichment
        # For example: checksum, processing_date, etc.
        return item.get("metadata", {})

