"""
Citation Verifier Component

This module verifies that citations in agent responses match the source
chunks. It ensures citation accuracy and validity.

Why:
- Ensures citation accuracy
- Validates citation-source matching
- Prevents incorrect citations
- Maintains citation integrity

What:
- Verifies citations against source chunks
- Checks citation text matches
- Validates source information
- Reports invalid citations
"""

from typing import List, Dict, Any

from ...exceptions.custom_exceptions import SelfConsistencyError
from ...utils.logger_setup import get_logger
from ...retrieval.interfaces import RetrievedChunk

logger = get_logger(__name__)


class CitationVerifier:
    """
    Citation verification component.

    This class verifies that citations in agent responses accurately match
    the source chunks. It checks citation text and source information.

    Why:
    - Ensures citation accuracy
    - Validates source matching
    - Prevents citation errors
    - Maintains data integrity

    Attributes:
        None: This is a stateless verifier class.
    """

    def __init__(self):
        """Initialize citation verifier."""
        pass

    def verify(
        self,
        response: str,
        citations: List[Dict[str, Any]],
        context: List[RetrievedChunk],
    ) -> Dict[str, Any]:
        """
        Verify citations against source chunks.

        This method checks that each citation accurately references a chunk
        in the context and that the citation text matches the source.

        Why:
        - Main entry point for citation verification
        - Validates citation accuracy
        - Checks source matching
        - Reports verification results

        What:
        - Matches citations to chunks
        - Verifies citation text
        - Checks source information
        - Returns verification results

        Args:
            response: Agent response containing citations.
            citations: List of citations to verify.
            context: Retrieved context chunks.

        Returns:
            Dict[str, Any]: Verification results containing:
                - valid: Whether all citations are valid
                - invalid_citations: List of invalid citations
                - verified_count: Number of verified citations

        Raises:
            SelfConsistencyError: If verification fails.

        Example:
            >>> verifier = CitationVerifier()
            >>> result = verifier.verify(response, citations, context)
            >>> if not result["valid"]:
            ...     print("Invalid citations found")
        """
        try:
            logger.debug(f"Verifying {len(citations)} citations")

            # Create chunk lookup by ID
            chunk_dict = {chunk.id: chunk for chunk in context}

            invalid_citations: List[Dict[str, Any]] = []
            verified_count = 0

            for citation in citations:
                chunk_id = citation.get("chunk_id") or citation.get("id")
                if not chunk_id:
                    invalid_citations.append(citation)
                    continue

                # Find chunk
                chunk = chunk_dict.get(chunk_id)
                if not chunk:
                    invalid_citations.append(citation)
                    continue

                # Verify citation text matches chunk
                citation_text = citation.get("text", "")
                if citation_text and citation_text not in chunk.text:
                    invalid_citations.append(citation)
                    continue

                verified_count += 1

            verification_result = {
                "valid": len(invalid_citations) == 0,
                "invalid_citations": invalid_citations,
                "verified_count": verified_count,
            }

            logger.debug(f"Verified {verified_count}/{len(citations)} citations")
            return verification_result

        except Exception as e:
            raise SelfConsistencyError(f"Citation verification failed: {e}") from e

