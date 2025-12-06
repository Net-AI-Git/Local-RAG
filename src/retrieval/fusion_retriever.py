"""
Reciprocal Rank Fusion (RRF) Retriever

This module implements RRF (Reciprocal Rank Fusion) for combining results
from multiple retrievers. RRF is the ONLY fusion method used in the system.

Why:
- Combines strengths of multiple retrievers
- RRF is stable and scale-independent
- Proven in industry
- Simple to implement

What:
- Implements RRF formula
- Combines results from multiple retrievers
- Ranks results by RRF score
- Returns top-k fused results
"""

from typing import List, Dict, Tuple
from collections import defaultdict

from ..config.settings import RRF_K
from ..utils.logger_setup import get_logger
from .interfaces import BaseRetriever, RetrievedChunk

logger = get_logger(__name__)


class RRFFusionRetriever:
    """
    Reciprocal Rank Fusion (RRF) implementation.

    This class implements RRF to combine results from multiple retrievers.
    RRF score is calculated as: RRF_score(d) = Σ [1 / (k + rank_i(d))]

    Why:
    - Combines multiple retriever results
    - RRF is stable and effective
    - Handles different score scales
    - Provides unified ranking

    Attributes:
        retrievers: List of retrievers to fuse.
        k: RRF constant (default: 60).
    """

    def __init__(self, retrievers: List[BaseRetriever], k: int = RRF_K):
        """
        Initialize RRF fusion retriever.

        Args:
            retrievers: List of retrievers to fuse.
            k: RRF constant (default: 60).
        """
        self.retrievers = retrievers
        self.k = k

    def fuse(
        self, query: str, top_k: int = 20, top_k_per_retriever: int = 50
    ) -> List[RetrievedChunk]:
        """
        Fuse results from multiple retrievers using RRF.

        This method retrieves results from all retrievers, calculates RRF
        scores for each unique chunk, and returns the top-k chunks by RRF score.

        Why:
        - Combines multiple retrieval strategies
        - Provides unified ranking
        - Handles duplicate chunks across retrievers
        - Returns best results overall

        What:
        - Retrieves from all retrievers
        - Calculates RRF scores
        - Ranks by RRF score
        - Returns top-k

        Args:
            query: Query string.
            top_k: Final number of results to return.
            top_k_per_retriever: Number of results to get from each retriever.

        Returns:
            List[RetrievedChunk]: Fused and ranked results.
        """
        # Retrieve from all retrievers
        all_results: Dict[str, List[int]] = defaultdict(list)

        for retriever_idx, retriever in enumerate(self.retrievers):
            try:
                results = retriever.retrieve(query, top_k=top_k_per_retriever)

                # Track rank for each chunk
                for rank, chunk in enumerate(results, start=1):
                    chunk_id = chunk.id
                    all_results[chunk_id].append((chunk, rank, retriever_idx))

            except Exception as e:
                logger.warning(f"Retriever {retriever_idx} failed: {e}")
                continue

        # Calculate RRF scores
        scored_chunks: List[Tuple[RetrievedChunk, float]] = []

        for chunk_id, occurrences in all_results.items():
            # Calculate RRF score: Σ [1 / (k + rank_i)]
            rrf_score = 0.0
            best_chunk = None

            for chunk, rank, retriever_idx in occurrences:
                rrf_score += 1.0 / (self.k + rank)
                # Use the chunk with highest individual score
                if best_chunk is None or chunk.score > best_chunk.score:
                    best_chunk = chunk

            if best_chunk:
                # Update score with RRF score
                best_chunk.score = rrf_score
                scored_chunks.append((best_chunk, rrf_score))

        # Sort by RRF score (descending)
        scored_chunks.sort(key=lambda x: x[1], reverse=True)

        # Return top-k
        result = [chunk for chunk, _ in scored_chunks[:top_k]]
        logger.info(f"RRF fusion returned {len(result)} results from {len(self.retrievers)} retrievers")

        return result

