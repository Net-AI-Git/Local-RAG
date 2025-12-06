"""
Document Processing Facade

This module provides the main entry point for document processing.
It orchestrates the entire PDF to JSON pipeline: LlamaParse parsing,
JSON processing, and serialization.

Why:
- Provides simple, single-function interface for document processing
- Encapsulates complexity of the processing pipeline
- Handles error coordination between components
- Follows Facade pattern for clean API

What:
- Coordinates LlamaParse wrapper, JSON processor, and serializer
- Handles errors at high level
- Manages file paths and directories
- Returns path to created JSON file
"""

from pathlib import Path
from typing import Optional

from ..exceptions.custom_exceptions import (
    LlamaParseError,
    ProcessingError,
    SerializationError,
)
from ..utils.logger_setup import get_logger
from ..utils.file_utils import ensure_directory_exists
from .llamaparse_wrapper import LlamaParseWrapper
from .json_processor import JSONProcessor
from .json_serializer import JSONSerializer
from .document_loader import load_pdf

logger = get_logger(__name__)


def process_document(
    pdf_path: Path,
    output_dir: Path,
    api_key: Optional[str] = None,
    parsing_instruction: Optional[str] = None,
) -> Path:
    """
    Process PDF document through complete pipeline.

    This is the main entry point for document processing. It takes a PDF file,
    processes it through LlamaParse, validates and processes the JSON, and
    saves the result as a JSON artifact.

    Why:
    - Single function for complete document processing
    - Simplifies usage for callers
    - Handles all pipeline steps
    - Provides consistent error handling

    What:
    - Parses PDF using LlamaParse
    - Processes and validates JSON
    - Serializes to JSON file
    - Returns path to output file

    Args:
        pdf_path: Path to PDF file to process.
        output_dir: Directory where JSON artifact will be saved.
        api_key: LlamaParse API key (if not in environment).
        parsing_instruction: Optional parsing instructions for LlamaParse.

    Returns:
        Path: Path to the created JSON artifact file.

    Raises:
        LlamaParseError: If PDF parsing fails.
        ProcessingError: If JSON processing fails.
        SerializationError: If JSON serialization fails.

    Example:
        >>> json_path = process_document(
        ...     pdf_path=Path("data/documents/manual.pdf"),
        ...     output_dir=Path("data/processed")
        ... )
        >>> print(f"JSON saved to: {json_path}")
    """
    logger.info(f"Starting document processing: {pdf_path}")

    # Ensure output directory exists
    ensure_directory_exists(output_dir)

    # Step 1: Parse PDF with LlamaParse
    try:
        logger.info("Step 1: Parsing PDF with LlamaParse...")
        wrapper = LlamaParseWrapper(api_key=api_key, parsing_instruction=parsing_instruction)
        nodes = wrapper.parse_pdf(pdf_path)
        logger.info(f"Parsed PDF successfully, got {len(nodes)} nodes")

    except Exception as e:
        logger.error(f"LlamaParse failed: {e}")
        raise LlamaParseError(f"Failed to parse PDF: {e}") from e

    # Step 2: Process JSON (validation and enrichment)
    try:
        logger.info("Step 2: Processing JSON...")
        processor = JSONProcessor()
        # Convert nodes to JSON format for processing
        # (In practice, LlamaParse already returns nodes, so this is mainly validation)
        processed_nodes = processor.process_llamaparse_json(
            {"nodes": [node.to_dict() for node in nodes]}, pdf_path.name
        )
        logger.info(f"Processed {len(processed_nodes)} nodes")

    except Exception as e:
        logger.error(f"JSON processing failed: {e}")
        raise ProcessingError(f"Failed to process JSON: {e}") from e

    # Step 3: Serialize to JSON file
    try:
        logger.info("Step 3: Serializing to JSON file...")
        serializer = JSONSerializer()
        json_data = serializer.serialize_nodes(processed_nodes)

        # Validate schema before saving
        if not serializer.validate_schema(json_data):
            raise SerializationError("Invalid JSON schema")

        # Generate output filename
        output_filename = f"{pdf_path.stem}_chunks.json"
        output_path = output_dir / output_filename

        # Save to file
        serializer.save_to_file(json_data, output_path)
        logger.info(f"Document processing complete: {output_path}")

        return output_path

    except Exception as e:
        logger.error(f"Serialization failed: {e}")
        raise SerializationError(f"Failed to save JSON: {e}") from e


def process_document_by_name(
    file_name: str,
    output_dir: Path,
    documents_dir: Optional[Path] = None,
    api_key: Optional[str] = None,
    parsing_instruction: Optional[str] = None,
) -> Path:
    """
    Process PDF document by file name from documents directory.

    This is a convenience function that loads a PDF by name from the documents
    directory and processes it. It uses load_pdf() to resolve the file path
    and then calls process_document().

    Why:
    - Convenient wrapper for common use case
    - Handles file loading automatically
    - Keeps FACADE minimal by delegating to load_pdf
    - Provides simple interface for processing by name

    What:
    - Loads PDF file by name using load_pdf()
    - Calls process_document() with resolved path
    - Returns path to created JSON file

    Args:
        file_name: Name of the PDF file (e.g., "manual.pdf" or "subfolder/manual.pdf").
        output_dir: Directory where JSON artifact will be saved.
        documents_dir: Optional custom documents directory. If None, uses DOCUMENTS_DIR from config.
        api_key: LlamaParse API key (if not in environment).
        parsing_instruction: Optional parsing instructions for LlamaParse.

    Returns:
        Path: Path to the created JSON artifact file.

    Raises:
        DocumentLoadError: If PDF file not found.
        LlamaParseError: If PDF parsing fails.
        ProcessingError: If JSON processing fails.
        SerializationError: If JSON serialization fails.

    Example:
        >>> json_path = process_document_by_name(
        ...     file_name="manual.pdf",
        ...     output_dir=Path("data/processed")
        ... )
        >>> print(f"JSON saved to: {json_path}")
    """
    # Load PDF file by name
    pdf_path = load_pdf(file_name, documents_dir=documents_dir)
    
    # Process the document
    return process_document(
        pdf_path=pdf_path,
        output_dir=output_dir,
        api_key=api_key,
        parsing_instruction=parsing_instruction,
    )

