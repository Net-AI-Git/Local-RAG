"""
Data Models for Document Processing

This module defines data models used throughout the document processing pipeline.
These models represent the structure of documents, nodes, and metadata.

Why:
- Provides type safety with dataclasses
- Ensures consistent data structure across the pipeline
- Makes data serialization/deserialization straightforward
- Documents the expected data format

What:
- Defines Node structure with text and metadata
- Defines NodeMetadata with all document metadata fields
- Provides validation and serialization methods
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, Optional, Any


@dataclass
class NodeMetadata:
    """
    Metadata associated with a document node.

    This class represents all metadata information for a document chunk/node.
    It includes file information, page numbers, section paths, hierarchy
    relationships, and node type.

    Why:
    - Centralizes metadata structure
    - Ensures consistent metadata format
    - Makes metadata access type-safe
    - Supports hierarchical document structure

    Attributes:
        file_name: Name of the source PDF file.
        page_number: Page number where this node appears (0-indexed or 1-indexed).
        section_path: Hierarchical path to the section (e.g., "Chapter 3 / Section 2").
        parent_id: ID of the parent node (None for root nodes).
        node_type: Type of node (e.g., "text", "table", "image").
        is_parent_document: Whether this is a parent document node (for filtering).
        additional_metadata: Any additional metadata fields.
    """

    file_name: str
    page_number: int = 0
    section_path: str = ""
    parent_id: Optional[str] = None
    node_type: str = "text"
    is_parent_document: bool = False
    additional_metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert metadata to dictionary for serialization.

        Returns:
            Dict[str, Any]: Dictionary representation of metadata.
        """
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NodeMetadata":
        """
        Create NodeMetadata from dictionary.

        Args:
            data: Dictionary containing metadata fields.

        Returns:
            NodeMetadata: Metadata object created from dictionary.
        """
        # Extract additional_metadata if present
        known_fields = {
            "file_name",
            "page_number",
            "section_path",
            "parent_id",
            "node_type",
            "is_parent_document",
        }
        additional = {k: v for k, v in data.items() if k not in known_fields}

        return cls(
            file_name=data.get("file_name", ""),
            page_number=data.get("page_number", 0),
            section_path=data.get("section_path", ""),
            parent_id=data.get("parent_id"),
            node_type=data.get("node_type", "text"),
            is_parent_document=data.get("is_parent_document", False),
            additional_metadata=additional,
        )


@dataclass
class Node:
    """
    Represents a single document node/chunk.

    A node is a piece of content from a document (text, table, image, etc.)
    with associated metadata. Nodes form a hierarchical structure through
    parent_id relationships.

    Why:
    - Represents the core data structure of processed documents
    - Maintains relationship between content and metadata
    - Supports hierarchical document structure
    - Enables easy serialization to JSON

    Attributes:
        id: Unique identifier for the node.
        text: Text content of the node.
        metadata: Metadata associated with the node.
    """

    id: str
    text: str
    metadata: NodeMetadata

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert node to dictionary for JSON serialization.

        Returns:
            Dict[str, Any]: Dictionary representation suitable for JSON.
        """
        return {
            "id": self.id,
            "text": self.text,
            "metadata": self.metadata.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Node":
        """
        Create Node from dictionary.

        Args:
            data: Dictionary containing node data.

        Returns:
            Node: Node object created from dictionary.
        """
        return cls(
            id=data["id"],
            text=data["text"],
            metadata=NodeMetadata.from_dict(data["metadata"]),
        )

