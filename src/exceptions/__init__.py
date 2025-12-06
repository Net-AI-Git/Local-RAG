"""
Custom Exceptions Module

This module defines all custom exceptions used throughout the application.
Custom exceptions provide better error handling and more specific error messages
than generic exceptions.
"""

from .custom_exceptions import (
    ConfigError,
    DocumentLoadError,
    LlamaParseError,
    ProcessingError,
    SerializationError,
    EmbeddingError,
    VectorStoreError,
    RetrievalError,
    AgentError,
    TaskDecompositionError,
    SelfConsistencyError,
    IngestionError,
)

__all__ = [
    "ConfigError",
    "DocumentLoadError",
    "LlamaParseError",
    "ProcessingError",
    "SerializationError",
    "EmbeddingError",
    "VectorStoreError",
    "RetrievalError",
    "AgentError",
    "TaskDecompositionError",
    "SelfConsistencyError",
    "IngestionError",
]

