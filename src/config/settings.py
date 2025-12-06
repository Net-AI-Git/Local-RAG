"""
Settings and Constants

This module defines default settings and constants used throughout the application.
All constants are defined here to ensure consistency and easy configuration management.
"""

from typing import Dict, List

# Required environment variables that must be present for the application to run
REQUIRED_ENV_VARS: List[str] = [
    "LLAMAPARSE_API_KEY",
    "GEMINI_API_KEY",
    "MILVUS_HOST",
    "MILVUS_PORT",
]

# Default settings used when environment variables are not provided
DEFAULT_SETTINGS: Dict[str, str] = {
    "VDB_PATH": "data/vdb/vectors.milvus",
    "OUTPUT_DIR": "data/outputs",
    "PROCESSED_DIR": "data/processed",
    "DOCUMENTS_DIR": "data/documents",
    "STATE_FILE": "data/state.json",
}

# Milvus connection settings
MILVUS_DEFAULT_HOST: str = "localhost"
MILVUS_DEFAULT_PORT: int = 19530

# Collection settings
DEFAULT_COLLECTION_NAME: str = "documents"

# Retrieval settings
DEFAULT_TOP_K: int = 20
DEFAULT_TOP_K_INITIAL: int = 200
RRF_K: int = 60  # RRF constant for fusion

# Agent settings
MAX_TASK_LENGTH: int = 500  # Maximum words per task response
CITATION_COUNT: int = 3  # Number of citations per section

# Embedding settings
EMBEDDING_BATCH_SIZE: int = 10
EMBEDDING_DIMENSION: int = 768  # Default dimension (may vary by model)

# Logging settings
LOG_LEVEL: str = "INFO"
LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

