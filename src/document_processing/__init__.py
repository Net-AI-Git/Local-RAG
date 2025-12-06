"""
Document Processing Module (SPLITTER)

This module handles PDF document processing using LlamaParse API.
It converts PDFs to structured JSON with hierarchical nodes, preserving
document structure, metadata, and relationships.
"""

from .facade import process_document, process_document_by_name
from .models import Node, NodeMetadata
from .document_loader import (
    load_pdf,
    load_all_pdfs,
    get_pdf_path,
    get_documents_directory,
    validate_pdf_file,
)

__all__ = [
    "process_document",
    "process_document_by_name",
    "Node",
    "NodeMetadata",
    "load_pdf",
    "load_all_pdfs",
    "get_pdf_path",
    "get_documents_directory",
    "validate_pdf_file",
]

