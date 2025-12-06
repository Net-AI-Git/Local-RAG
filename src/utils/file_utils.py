"""
File Utility Functions

This module provides utility functions for file and directory operations.
These functions are used throughout the application for common file tasks.

Why:
- Centralizes file operations to avoid code duplication
- Provides consistent error handling for file operations
- Makes file operations reusable across modules
- Follows DRY principle

What:
- Directory scanning and creation
- File path validation
- Directory existence checks
"""

from pathlib import Path
from typing import List, Optional

from .logger_setup import get_logger

logger = get_logger(__name__)


def scan_directory(
    directory_path: Path, pattern: str = "*.pdf", recursive: bool = True
) -> List[Path]:
    """
    Scan directory for files matching a pattern.

    This function searches a directory (and optionally subdirectories) for
    files matching a specified pattern. It's commonly used to find PDF files
    in the documents directory.

    Why:
    - Provides reusable directory scanning functionality
    - Handles both recursive and non-recursive searches
    - Returns list of Path objects for easy manipulation
    - Centralizes file discovery logic

    What:
    - Validates directory exists
    - Scans for files matching pattern
    - Optionally searches subdirectories
    - Returns list of matching file paths

    Args:
        directory_path: Path to directory to scan.
        pattern: File pattern to match (default: "*.pdf").
        recursive: Whether to search subdirectories (default: True).

    Returns:
        List[Path]: List of file paths matching the pattern.

    Raises:
        FileNotFoundError: If directory does not exist.
        PermissionError: If directory cannot be accessed.

    Example:
        >>> pdf_files = scan_directory(Path("data/documents"))
        >>> print(f"Found {len(pdf_files)} PDF files")
    """
    if not directory_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory_path}")

    if not directory_path.is_dir():
        raise ValueError(f"Path is not a directory: {directory_path}")

    files: List[Path] = []

    if recursive:
        files = list(directory_path.rglob(pattern))
    else:
        files = list(directory_path.glob(pattern))

    logger.debug(f"Scanned {directory_path}, found {len(files)} files matching {pattern}")
    return files


def ensure_directory_exists(directory_path: Path) -> None:
    """
    Ensure a directory exists, creating it if necessary.

    This function checks if a directory exists and creates it (including
    parent directories) if it doesn't. This is useful for ensuring output
    directories exist before writing files.

    Why:
    - Prevents FileNotFoundError when writing to directories
    - Creates parent directories automatically
    - Provides consistent directory creation across the application
    - Handles race conditions (directory created by another process)

    What:
    - Checks if directory exists
    - Creates directory and parents if needed
    - Handles existing directory gracefully
    - Logs directory creation

    Args:
        directory_path: Path to directory to ensure exists.

    Returns:
        None: Function returns nothing.

    Example:
        >>> ensure_directory_exists(Path("data/outputs"))
        # Directory is created if it doesn't exist
    """
    if directory_path.exists():
        if not directory_path.is_dir():
            raise ValueError(f"Path exists but is not a directory: {directory_path}")
        return

    directory_path.mkdir(parents=True, exist_ok=True)
    logger.debug(f"Created directory: {directory_path}")


def get_file_checksum(file_path: Path) -> str:
    """
    Calculate MD5 checksum of a file.

    This function calculates the MD5 hash of a file's contents. This is used
    for detecting duplicate documents and tracking document state.

    Why:
    - Provides file integrity checking
    - Enables duplicate detection
    - Used for state management
    - Standard way to identify file changes

    What:
    - Reads file in binary mode
    - Calculates MD5 hash
    - Returns hexadecimal hash string

    Args:
        file_path: Path to file to checksum.

    Returns:
        str: MD5 checksum as hexadecimal string.

    Raises:
        FileNotFoundError: If file does not exist.

    Example:
        >>> checksum = get_file_checksum(Path("document.pdf"))
        >>> print(f"File checksum: {checksum}")
    """
    import hashlib

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)

    return hash_md5.hexdigest()

