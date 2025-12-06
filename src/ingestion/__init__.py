"""
Ingestion Module

This module handles the ingestion process: loading JSON artifacts,
generating embeddings, and inserting into the vector database.
This is a separate process from the main application.
"""

from .facade import ingest_json

__all__ = [
    "ingest_json",
]

