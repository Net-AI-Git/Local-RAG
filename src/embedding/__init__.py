"""
Embedding Generation Module

This module handles generation of embeddings for text using Google Gemini API.
It provides an interface for creating vector representations of text that can
be stored in the vector database.
"""

from .facade import generate_embeddings
from .embedding_api import GeminiEmbeddingAPI
from .embedding_interface import BaseEmbeddingInterface

__all__ = [
    "generate_embeddings",
    "GeminiEmbeddingAPI",
    "BaseEmbeddingInterface",
]

