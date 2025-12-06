"""
Retrieval Facade

This module provides the main entry point for retrieval operations.
It orchestrates multi-retriever search, RRF fusion, and re-ranking.

Why:
- Provides simple, single-function interface for retrieval
- Encapsulates complexity of multi-retriever system
- Handles fusion and re-ranking
- Follows Facade pattern for clean API

What:
- Coordinates multiple retrievers
- Performs RRF fusion
- Applies re-ranking (if enabled)
- Returns top-k results
"""

from typing import List, Optional, Any

from ..config.settings import DEFAULT_TOP_K, DEFAULT_TOP_K_INITIAL
from ..exceptions.custom_exceptions import RetrievalError
from ..utils.logger_setup import get_logger
from .interfaces import RetrievedChunk, RetrieverType
from .retriever_factory import create_retriever
from .fusion_retriever import RRFFusionRetriever
from .rerankers import BaseReranker

logger = get_logger(__name__)


def retrieve_context(
    query: str,
    vector_store: Any,
    top_k: int = DEFAULT_TOP_K,
    retriever_types: Optional[List[RetrieverType]] = None,
    reranker: Optional[BaseReranker] = None,
) -> List[RetrievedChunk]:
    """
    Retrieve relevant context for a query using multi-retriever fusion.

    This is the main entry point for retrieval. It uses multiple retrievers,
    fuses their results with RRF, and optionally re-ranks the results.

    Why:
    - Single function for retrieval
    - Combines multiple retrieval strategies
    - Provides best results through fusion
    - Handles complex retrieval pipeline

    What:
    - Creates multiple retrievers
    - Performs retrieval from each
    - Fuses results with RRF
    - Re-ranks if reranker provided
    - Returns top-k results

    Args:
        query: Query string to search for.
        vector_store: Vector store instance to search.
        top_k: Number of results to return (default: 20).
        retriever_types: Optional list of retriever types to use.
            If None, uses default set: Multi-Query, Recursive, Sentence Window.
        reranker: Optional reranker to apply (deferred for POC).

    Returns:
        List[RetrievedChunk]: List of retrieved chunks, sorted by relevance.

    Raises:
        RetrievalError: If retrieval fails.

    Example:
        >>> results = retrieve_context(
        ...     query="What are the test conditions?",
        ...     vector_store=client,
        ...     top_k=20
        ... )
        >>> print(f"Retrieved {len(results)} chunks")
    """
    try:
        # Default retriever types if not specified
        if retriever_types is None:
            retriever_types = [
                RetrieverType.MULTI_QUERY,
                RetrieverType.RECURSIVE,
                RetrieverType.SENTENCE_WINDOW,
            ]

        logger.info(f"Retrieving context for query with {len(retriever_types)} retrievers")

        # Create retrievers
        retrievers = []
        for retriever_type in retriever_types:
            try:
                retriever = create_retriever(retriever_type, vector_store)
                retrievers.append(retriever)
            except Exception as e:
                logger.warning(f"Failed to create {retriever_type}: {e}")
                continue

        if not retrievers:
            raise RetrievalError("No retrievers could be created")

        # Perform RRF fusion
        fusion_retriever = RRFFusionRetriever(retrievers)
        results = fusion_retriever.fuse(
            query=query,
            top_k=DEFAULT_TOP_K_INITIAL,  # Get more results before re-ranking
            top_k_per_retriever=50,
        )

        # Apply re-ranking if provided (deferred for POC)
        if reranker is not None:
            logger.info("Applying re-ranking...")
            results = reranker.rerank(query, results, top_k)
        else:
            # Just take top-k if no reranker
            results = results[:top_k]

        logger.info(f"Retrieved {len(results)} chunks for query")
        return results

    except Exception as e:
        if isinstance(e, RetrievalError):
            raise
        raise RetrievalError(f"Failed to retrieve context: {e}") from e

