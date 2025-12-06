"""
LlamaParse API Wrapper

This module provides a wrapper around the LlamaParse API for parsing PDF documents.
It handles API communication, error handling, and converts API responses to
our internal Node structure.

Why:
- Encapsulates LlamaParse API complexity
- Provides consistent interface for PDF parsing
- Handles API errors gracefully
- Converts API response to our data models

What:
- Initializes LlamaParse client with API key
- Sends PDF to API with result_type="json"
- Processes API response into Node objects
- Handles errors and retries
"""

from pathlib import Path
from typing import List, Optional, Dict

from llama_parse import LlamaParse

from ..exceptions.custom_exceptions import LlamaParseError, DocumentLoadError
from ..utils.logger_setup import get_logger
from .models import Node, NodeMetadata

logger = get_logger(__name__)


class LlamaParseWrapper:
    """
    Wrapper for LlamaParse API.

    This class provides a high-level interface to the LlamaParse API for
    parsing PDF documents. It handles API initialization, PDF parsing,
    and response conversion to our internal Node structure.

    Why:
    - Abstracts LlamaParse API details
    - Provides consistent error handling
    - Converts API responses to our data models
    - Handles API configuration (result_type="json")

    Attributes:
        api_key: LlamaParse API key.
        parser: LlamaParse client instance.
    """

    def __init__(
        self,
        api_key: str,
        parsing_instruction: Optional[str] = None,
    ):
        """
        Initialize LlamaParse wrapper.

        Args:
            api_key: LlamaParse API key from environment or config.
            parsing_instruction: Optional instructions for parsing
                (e.g., "Extract all tables, preserve hierarchy").
        """
        self.api_key = api_key
        self.parsing_instruction = parsing_instruction

        # Initialize LlamaParse with result_type="json" to get structured nodes
        self.parser = LlamaParse(
            api_key=api_key,
            result_type="json",  # Critical: returns JSON with nodes, not markdown
            parsing_instruction=parsing_instruction
            or "Extract all tables, preserve hierarchy, include page numbers",
        )

    def parse_pdf(self, pdf_path: Path) -> List[Node]:
        """
        Parse PDF file and return structured nodes.

        This method reads a PDF file, sends it to LlamaParse API, and
        converts the JSON response into our Node structure. LlamaParse
        returns nodes with hierarchical structure, metadata, and content.

        Why:
        - Main entry point for PDF parsing
        - Handles file reading and API communication
        - Converts API response to our data models
        - Provides error handling for common failures

        What:
        - Reads PDF file as bytes
        - Sends to LlamaParse API
        - Processes JSON response
        - Converts to List[Node]
        - Handles errors appropriately

        Args:
            pdf_path: Path to PDF file to parse.

        Returns:
            List[Node]: List of nodes representing the document structure.

        Raises:
            DocumentLoadError: If PDF file cannot be read.
            LlamaParseError: If API call fails or returns error.

        Example:
            >>> wrapper = LlamaParseWrapper(api_key="...")
            >>> nodes = wrapper.parse_pdf(Path("document.pdf"))
            >>> print(f"Parsed {len(nodes)} nodes")
        """
        if not pdf_path.exists():
            raise DocumentLoadError(f"PDF file not found: {pdf_path}")

        try:
            # Read PDF file
            logger.info(f"Reading PDF file: {pdf_path}")
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()

            # Call LlamaParse API
            logger.info("Sending PDF to LlamaParse API...")
            result = self.parser.get_data_from_bytes(pdf_bytes)

            # Convert API response to Node objects
            nodes = self._convert_to_nodes(result, pdf_path.name)
            logger.info(f"Successfully parsed PDF, got {len(nodes)} nodes")

            return nodes

        except Exception as e:
            if isinstance(e, (DocumentLoadError, LlamaParseError)):
                raise
            raise LlamaParseError(f"Failed to parse PDF: {str(e)}") from e

    def _convert_to_nodes(
        self, api_result: List[Dict], file_name: str
    ) -> List[Node]:
        """
        Convert LlamaParse API response to Node objects.

        This method processes the JSON response from LlamaParse and converts
        each item into a Node object with appropriate metadata.

        Args:
            api_result: List of dictionaries from LlamaParse API.
            file_name: Name of the source PDF file.

        Returns:
            List[Node]: Converted node objects.
        """
        nodes: List[Node] = []

        for idx, item in enumerate(api_result):
            # Extract node data from API response
            node_id = item.get("id", f"node_{idx}")
            text = item.get("text", "")
            page = item.get("page", 0)
            section_path = item.get("section_path", "")
            parent_id = item.get("parent_id")
            node_type = item.get("type", "text")

            # Create metadata
            metadata = NodeMetadata(
                file_name=file_name,
                page_number=page,
                section_path=section_path,
                parent_id=parent_id,
                node_type=node_type,
                is_parent_document=False,  # LlamaParse doesn't mark parent docs
                additional_metadata=item.get("metadata", {}),
            )

            # Create node
            node = Node(id=node_id, text=text, metadata=metadata)
            nodes.append(node)

        return nodes

