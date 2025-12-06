"""
Retriever Factory

This module provides a factory function for creating retriever instances.
It handles the creation of different retriever types based on configuration.

Why:
- Centralizes retriever creation
- Simplifies retriever instantiation
- Handles configuration
- Follows Factory pattern

What:
- Creates retriever instances
- Handles configuration
- Returns appropriate retriever type
"""

from typing import Optional, Any

from ..exceptions.custom_exceptions import RetrievalError
from ..utils.logger_setup import get_logger
from .interfaces import BaseRetriever, RetrieverType
from .langchain_retrievers import (
    ContextualCompressionRetrieverWrapper,
    MultiQueryRetrieverWrapper,
    QueryDecompositionRetrieverWrapper,
)
from .llamaindex_retrievers import (
    RecursiveRetrieverWrapper,
    SentenceWindowRetrieverWrapper,
    KnowledgeGraphRetrieverWrapper,
)

logger = get_logger(__name__)


def create_retriever(
    retriever_type: RetrieverType,
    vector_store: Any,
    **kwargs: Any,
) -> BaseRetriever:
    """
    Create a retriever instance of the specified type.

    This function creates and returns a retriever instance based on the
    specified type. It handles configuration and initialization.

    Why:
    - Single entry point for retriever creation
    - Simplifies retriever instantiation
    - Handles type-specific configuration
    - Provides consistent interface

    What:
    - Determines retriever type
    - Creates appropriate retriever instance
    - Configures retriever
    - Returns retriever

    Args:
        retriever_type: Type of retriever to create.
        vector_store: Vector store instance to use.
        **kwargs: Additional configuration for the retriever.

    Returns:
        BaseRetriever: Retriever instance of the specified type.

    Raises:
        RetrievalError: If retriever creation fails.

    Example:
        >>> retriever = create_retriever(
        ...     RetrieverType.MULTI_QUERY,
        ...     vector_store=client
        ... )
    """
    try:
        if retriever_type == RetrieverType.CONTEXTUAL_COMPRESSION:
            return ContextualCompressionRetrieverWrapper(
                vector_store=vector_store, **kwargs
            )

        elif retriever_type == RetrieverType.MULTI_QUERY:
            return MultiQueryRetrieverWrapper(
                vector_store=vector_store, **kwargs
            )

        elif retriever_type == RetrieverType.QUERY_DECOMPOSITION:
            return QueryDecompositionRetrieverWrapper(
                vector_store=vector_store, **kwargs
            )

        elif retriever_type == RetrieverType.RECURSIVE:
            return RecursiveRetrieverWrapper(
                vector_store=vector_store, **kwargs
            )

        elif retriever_type == RetrieverType.SENTENCE_WINDOW:
            return SentenceWindowRetrieverWrapper(
                vector_store=vector_store, **kwargs
            )

        elif retriever_type == RetrieverType.KNOWLEDGE_GRAPH:
            return KnowledgeGraphRetrieverWrapper(
                vector_store=vector_store, **kwargs
            )

        else:
            raise RetrievalError(f"Unknown retriever type: {retriever_type}")

    except Exception as e:
        if isinstance(e, RetrievalError):
            raise
        raise RetrievalError(f"Failed to create retriever: {e}") from e

