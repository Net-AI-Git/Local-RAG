"""
Retrieval Interfaces and Data Models

This module defines the base interfaces and data models for the retrieval system.
It provides the abstract base class for retrievers and the data structure for
retrieved chunks.

Why:
- Provides contract for all retrievers
- Ensures consistent data structures
- Enables polymorphism
- Makes testing easier

What:
- Defines BaseRetriever abstract class
- Defines RetrievedChunk dataclass
- Defines RetrieverType enum
- Documents expected behavior
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Any, Optional


class RetrieverType(Enum):
    """
    Enumeration of available retriever types.

    This enum lists all supported retriever types from LangChain and LlamaIndex.
    """

    # LangChain retrievers
    CONTEXTUAL_COMPRESSION = "contextual_compression"
    MULTI_QUERY = "multi_query"
    QUERY_DECOMPOSITION = "query_decomposition"

    # LlamaIndex retrievers
    RECURSIVE = "recursive"
    SENTENCE_WINDOW = "sentence_window"
    KNOWLEDGE_GRAPH = "knowledge_graph"


@dataclass
class RetrievedChunk:
    """
    Represents a retrieved chunk with metadata.

    This class represents a chunk retrieved from the vector database,
    including its content, metadata, and relevance score.

    Why:
    - Standardizes retrieved chunk structure
    - Includes all relevant information
    - Makes data access type-safe
    - Supports ranking and filtering

    Attributes:
        id: Unique identifier for the chunk.
        text: Text content of the chunk.
        metadata: Metadata associated with the chunk.
        score: Relevance score from retrieval.
        source: Source document information.
    """

    id: str
    text: str
    metadata: Dict[str, Any]
    score: float
    source: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary for serialization.

        Returns:
            Dict[str, Any]: Dictionary representation.
        """
        return {
            "id": self.id,
            "text": self.text,
            "metadata": self.metadata,
            "score": self.score,
            "source": self.source,
        }


class BaseRetriever(ABC):
    """
    Abstract base class for all retrievers.

    This class defines the interface that all retrievers must implement.
    This allows the system to work with different retrieval strategies
    through a consistent interface.

    Why:
    - Provides contract for retrievers
    - Enables polymorphism
    - Makes code more testable
    - Follows dependency inversion principle

    Attributes:
        None: Abstract class, attributes defined by implementations.
    """

    @abstractmethod
    def retrieve(
        self, query: str, top_k: int = 20
    ) -> List[RetrievedChunk]:
        """
        Retrieve relevant chunks for a query.

        This method performs retrieval using the specific retriever strategy.
        It returns a list of retrieved chunks sorted by relevance.

        Why:
        - Core functionality for retrieval
        - Consistent interface across retrievers
        - Supports different retrieval strategies

        What:
        - Takes query string
        - Performs retrieval
        - Returns sorted list of chunks

        Args:
            query: Query string to search for.
            top_k: Number of results to return (default: 20).

        Returns:
            List[RetrievedChunk]: List of retrieved chunks, sorted by relevance.

        Raises:
            RetrievalError: If retrieval fails.
        """
        pass

    @abstractmethod
    def get_retriever_type(self) -> RetrieverType:
        """
        Get the type of this retriever.

        Returns:
            RetrieverType: Type of the retriever.
        """
        pass

