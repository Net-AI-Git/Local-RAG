"""
Custom Exception Classes

This module defines all custom exceptions used throughout the application.
Each exception is specific to a module or operation, allowing for precise
error handling and clearer error messages.

Why:
- Provides specific exception types for different error scenarios
- Allows callers to catch and handle specific errors appropriately
- Improves debugging with clear error categorization
- Follows Python best practices for exception handling

What:
- Defines base exception class for the application
- Defines specific exceptions for each module
- Each exception includes descriptive error messages
"""


class LocalRAGError(Exception):
    """
    Base exception class for all Local RAG system errors.

    All custom exceptions inherit from this class, allowing for
    catching all application-specific errors with a single exception type.
    """

    pass


class ConfigError(LocalRAGError):
    """
    Exception raised for configuration-related errors.

    This exception is raised when:
    - Required environment variables are missing
    - Configuration values are invalid
    - Configuration file cannot be loaded
    """

    pass


class DocumentLoadError(LocalRAGError):
    """
    Exception raised when document loading fails.

    This exception is raised when:
    - PDF file cannot be read
    - File format is invalid
    - File is corrupted
    """

    pass


class LlamaParseError(LocalRAGError):
    """
    Exception raised for LlamaParse API errors.

    This exception is raised when:
    - API key is invalid
    - API request fails
    - API returns an error response
    - Network issues prevent API access
    """

    pass


class ProcessingError(LocalRAGError):
    """
    Exception raised during document processing.

    This exception is raised when:
    - JSON processing fails
    - Metadata extraction fails
    - Document structure is invalid
    """

    pass


class SerializationError(LocalRAGError):
    """
    Exception raised during data serialization.

    This exception is raised when:
    - JSON serialization fails
    - Data structure is invalid for serialization
    - File writing fails
    """

    pass


class EmbeddingError(LocalRAGError):
    """
    Exception raised during embedding generation.

    This exception is raised when:
    - Embedding API call fails
    - API key is invalid
    - Embedding generation times out
    - Invalid text input provided
    """

    pass


class VectorStoreError(LocalRAGError):
    """
    Exception raised for vector store operations.

    This exception is raised when:
    - Connection to Milvus fails
    - Collection operations fail
    - Vector insertion fails
    - Search operations fail
    """

    pass


class RetrievalError(LocalRAGError):
    """
    Exception raised during retrieval operations.

    This exception is raised when:
    - Retriever initialization fails
    - Retrieval query fails
    - Fusion operation fails
    - Re-ranking fails
    """

    pass


class AgentError(LocalRAGError):
    """
    Exception raised during agent operations.

    This exception is raised when:
    - Agent execution fails
    - Agent initialization fails
    - Agent response generation fails
    """

    pass


class TaskDecompositionError(LocalRAGError):
    """
    Exception raised during task decomposition.

    This exception is raised when:
    - Query cannot be decomposed into tasks
    - Task decomposition logic fails
    - Invalid task structure is generated
    """

    pass


class SelfConsistencyError(LocalRAGError):
    """
    Exception raised during self-consistency checks.

    This exception is raised when:
    - Self-review fails
    - Citation verification fails
    - Response refinement fails
    - Final validation fails
    """

    pass


class IngestionError(LocalRAGError):
    """
    Exception raised during ingestion process.

    This exception is raised when:
    - JSON loading fails
    - Embedding generation fails during ingestion
    - Vector insertion fails during ingestion
    - State management fails
    """

    pass

