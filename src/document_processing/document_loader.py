"""
Document Loader

This module provides functions for loading PDF documents from the documents directory.
It handles path resolution, file validation, and provides a consistent interface
for accessing PDF files throughout the application.

Why:
- Centralizes PDF file loading logic
- Provides consistent path resolution using config
- Handles file validation and error handling
- Makes PDF files accessible from anywhere in the application
- Follows single responsibility principle

What:
- Loads PDF files by name from documents directory
- Scans documents directory for all PDFs
- Validates file existence and format
- Resolves paths using config or custom directories
"""

from pathlib import Path
from typing import List, Optional

from ..config.config import load_config
from ..exceptions.custom_exceptions import DocumentLoadError
from ..utils.logger_setup import get_logger
from ..utils.file_utils import scan_directory, ensure_directory_exists

logger = get_logger(__name__)


def get_documents_directory(custom_dir: Optional[Path] = None) -> Path:
    """
    Get the documents directory path.

    This function returns the path to the documents directory, either from
    config (DOCUMENTS_DIR) or a custom directory if provided. It ensures
    the directory exists.

    Why:
    - Provides consistent path resolution
    - Uses config for default location
    - Allows custom directory override
    - Ensures directory exists

    What:
    - Loads config to get DOCUMENTS_DIR
    - Uses custom_dir if provided
    - Ensures directory exists
    - Returns Path object

    Args:
        custom_dir: Optional custom directory path. If None, uses DOCUMENTS_DIR from config.

    Returns:
        Path: Path to the documents directory.

    Example:
        >>> docs_dir = get_documents_directory()
        >>> print(f"Documents directory: {docs_dir}")
    """
    if custom_dir is not None:
        documents_dir = Path(custom_dir)
    else:
        try:
            config = load_config()
            documents_dir = Path(config.get("DOCUMENTS_DIR", "data/documents"))
        except Exception as e:
            logger.warning(f"Failed to load config, using default: {e}")
            documents_dir = Path("data/documents")

    # Ensure directory exists
    ensure_directory_exists(documents_dir)
    return documents_dir


def load_pdf(
    file_name: str,
    documents_dir: Optional[Path] = None,
    raise_if_not_found: bool = True,
) -> Optional[Path]:
    """
    Load a PDF file by name from the documents directory.

    This function takes a PDF file name and returns the full path to the file.
    It searches in the documents directory (from config or custom) and validates
    that the file exists and is a PDF.

    Why:
    - Main entry point for loading PDF files
    - Handles path resolution automatically
    - Validates file existence and format
    - Provides consistent error handling
    - Accessible from anywhere in the application

    What:
    - Resolves documents directory path
    - Constructs full file path
    - Validates file exists
    - Validates file is PDF
    - Returns Path object

    Args:
        file_name: Name of the PDF file (e.g., "document.pdf" or "subfolder/document.pdf").
        documents_dir: Optional custom documents directory. If None, uses DOCUMENTS_DIR from config.
        raise_if_not_found: If True, raises DocumentLoadError if file not found. If False, returns None.

    Returns:
        Path: Full path to the PDF file.

    Raises:
        DocumentLoadError: If file not found (when raise_if_not_found=True) or if file is not a PDF.

    Example:
        >>> pdf_path = load_pdf("manual.pdf")
        >>> print(f"PDF path: {pdf_path}")
        >>> # Or with subdirectory:
        >>> pdf_path = load_pdf("manuals/technical_manual.pdf")
    """
    docs_dir = get_documents_directory(documents_dir)
    pdf_path = docs_dir / file_name

    if not pdf_path.exists():
        error_msg = f"PDF file not found: {pdf_path}"
        if raise_if_not_found:
            raise DocumentLoadError(error_msg)
        logger.warning(error_msg)
        return None

    if not pdf_path.is_file():
        raise DocumentLoadError(f"Path is not a file: {pdf_path}")

    # Validate it's a PDF file
    if pdf_path.suffix.lower() != ".pdf":
        raise DocumentLoadError(f"File is not a PDF: {pdf_path}")

    logger.debug(f"Loaded PDF: {pdf_path}")
    return pdf_path


def load_all_pdfs(
    documents_dir: Optional[Path] = None,
    recursive: bool = True,
) -> List[Path]:
    """
    Load all PDF files from the documents directory.

    This function scans the documents directory and returns a list of all
    PDF files found. It can search recursively in subdirectories.

    Why:
    - Provides batch loading of PDFs
    - Useful for processing multiple documents
    - Handles directory scanning automatically
    - Returns list of Path objects for easy iteration

    What:
    - Resolves documents directory path
    - Scans directory for PDF files
    - Optionally searches subdirectories
    - Returns list of PDF paths

    Args:
        documents_dir: Optional custom documents directory. If None, uses DOCUMENTS_DIR from config.
        recursive: If True, searches subdirectories recursively (default: True).

    Returns:
        List[Path]: List of paths to all PDF files found.

    Example:
        >>> pdf_files = load_all_pdfs()
        >>> print(f"Found {len(pdf_files)} PDF files")
        >>> for pdf in pdf_files:
        ...     print(f"  - {pdf.name}")
    """
    docs_dir = get_documents_directory(documents_dir)

    try:
        pdf_files = scan_directory(docs_dir, pattern="*.pdf", recursive=recursive)
        logger.info(f"Found {len(pdf_files)} PDF files in {docs_dir}")
        return pdf_files
    except FileNotFoundError:
        logger.warning(f"Documents directory not found: {docs_dir}")
        return []


def get_pdf_path(
    file_name: str,
    documents_dir: Optional[Path] = None,
) -> Path:
    """
    Get the path to a PDF file without validating it exists.

    This function constructs the path to a PDF file without checking if it exists.
    Useful when you want to check existence yourself or create the file.

    Why:
    - Provides path construction without validation
    - Useful for conditional logic
    - Faster than load_pdf when validation not needed

    What:
    - Resolves documents directory path
    - Constructs file path
    - Returns Path object (may not exist)

    Args:
        file_name: Name of the PDF file.
        documents_dir: Optional custom documents directory. If None, uses DOCUMENTS_DIR from config.

    Returns:
        Path: Path to the PDF file (may not exist).

    Example:
        >>> pdf_path = get_pdf_path("document.pdf")
        >>> if pdf_path.exists():
        ...     print("File exists!")
    """
    docs_dir = get_documents_directory(documents_dir)
    return docs_dir / file_name


def validate_pdf_file(pdf_path: Path) -> bool:
    """
    Validate that a path points to an existing PDF file.

    This function checks if a path exists, is a file, and has a .pdf extension.
    It does not validate the PDF content itself.

    Why:
    - Provides reusable validation logic
    - Separates validation from loading
    - Useful for pre-checking files

    What:
    - Checks file exists
    - Checks is a file (not directory)
    - Checks has .pdf extension
    - Returns validation result

    Args:
        pdf_path: Path to validate.

    Returns:
        bool: True if path is a valid PDF file, False otherwise.

    Example:
        >>> path = Path("document.pdf")
        >>> if validate_pdf_file(path):
        ...     print("Valid PDF file")
    """
    if not pdf_path.exists():
        logger.debug(f"File does not exist: {pdf_path}")
        return False

    if not pdf_path.is_file():
        logger.debug(f"Path is not a file: {pdf_path}")
        return False

    if pdf_path.suffix.lower() != ".pdf":
        logger.debug(f"File is not a PDF: {pdf_path}")
        return False

    return True

