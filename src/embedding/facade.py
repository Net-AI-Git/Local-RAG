"""
Embedding Generation Facade

This module provides the main entry point for embedding generation.
It creates the appropriate embedding interface and generates embeddings
for the provided texts.

Why:
- Provides simple, single-function interface for embedding generation
- Encapsulates embedding interface creation
- Handles configuration and initialization
- Follows Facade pattern for clean API

What:
- Creates embedding API instance
- Generates embeddings for texts
- Returns embedding vectors
"""

from typing import List, Optional

from ..config.config import load_config
from ..exceptions.custom_exceptions import EmbeddingError
from ..utils.logger_setup import get_logger
from .embedding_api import GeminiEmbeddingAPI

logger = get_logger(__name__)


def generate_embeddings(
    texts: List[str], api_key: Optional[str] = None
) -> List[List[float]]:
    """
    Generate embeddings for a list of texts.

    This is the main entry point for embedding generation. It creates
    the embedding API instance and generates embeddings for all provided texts.

    Why:
    - Single function for embedding generation
    - Simplifies usage for callers
    - Handles API initialization
    - Provides consistent interface

    What:
    - Loads API key from config if not provided
    - Creates Gemini embedding API instance
    - Generates embeddings for all texts
    - Returns list of embedding vectors

    Args:
        texts: List of text strings to generate embeddings for.
        api_key: Optional Gemini API key (loaded from config if not provided).

    Returns:
        List[List[float]]: List of embedding vectors, one per input text.

    Raises:
        EmbeddingError: If embedding generation fails.

    Example:
        >>> embeddings = generate_embeddings(["text1", "text2"])
        >>> print(f"Generated {len(embeddings)} embeddings")
    """
    try:
        # Load API key if not provided
        if api_key is None:
            config = load_config()
            api_key = config.get("GEMINI_API_KEY")
            if not api_key:
                raise EmbeddingError("GEMINI_API_KEY not found in configuration")

        # Create embedding API instance
        embedding_api = GeminiEmbeddingAPI(api_key=api_key)

        # Generate embeddings
        embeddings = embedding_api.generate_embeddings(texts)

        return embeddings

    except Exception as e:
        if isinstance(e, EmbeddingError):
            raise
        raise EmbeddingError(f"Failed to generate embeddings: {e}") from e

