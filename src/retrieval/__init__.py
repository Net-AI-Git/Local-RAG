"""
Retrieval Module

This module handles retrieval of relevant context from the vector database.
It supports multiple retrievers from LangChain and LlamaIndex, with RRF fusion
and re-ranking capabilities.
"""

from .facade import retrieve_context
from .interfaces import BaseRetriever, RetrievedChunk, RetrieverType

__all__ = [
    "retrieve_context",
    "BaseRetriever",
    "RetrievedChunk",
    "RetrieverType",
]

