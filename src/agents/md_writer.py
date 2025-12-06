"""
MD File Writer

This module handles writing and editing of Markdown files for agent results.
It provides functionality for adding sections, citations, and updating content.

Why:
- Centralizes MD file operations
- Provides consistent MD formatting
- Handles file I/O safely
- Supports incremental writing

What:
- Creates and manages MD files
- Adds sections with proper formatting
- Adds citations in standard format
- Updates existing sections
"""

from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from ..utils.logger_setup import get_logger
from ..utils.file_utils import ensure_directory_exists

logger = get_logger(__name__)


class MDWriter:
    """
    Writer for Markdown files.

    This class handles writing and editing of Markdown files used to store
    agent results. It provides methods for adding sections, citations, and
    updating content.

    Why:
    - Manages MD file operations
    - Provides consistent formatting
    - Handles file I/O
    - Supports incremental updates

    Attributes:
        md_file_path: Path to the MD file.
    """

    def __init__(self, md_file_path: Path):
        """
        Initialize MD writer.

        Args:
            md_file_path: Path to MD file to write/edit.
        """
        self.md_file_path = md_file_path
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """
        Ensure MD file exists, creating it if necessary.

        This method creates the MD file with a basic header if it doesn't exist.
        This ensures the file is always available for writing.

        Why:
        - Prevents errors from missing file
        - Initializes file structure
        - Handles directory creation

        What:
        - Checks if file exists
        - Creates file with header
        - Handles directory creation
        """
        if not self.md_file_path.exists():
            ensure_directory_exists(self.md_file_path.parent)
            with open(self.md_file_path, "w", encoding="utf-8") as f:
                f.write("# Response\n\n")
            logger.debug(f"Created MD file: {self.md_file_path}")

    def add_section(
        self, title: str, content: str, level: int = 2
    ) -> None:
        """
        Add a new section to the MD file.

        This method appends a new section to the MD file with the specified
        title and content. The section level determines the heading level
        (2 = ##, 3 = ###, etc.).

        Why:
        - Adds structured content to MD
        - Maintains proper MD formatting
        - Supports hierarchical structure
        - Enables incremental writing

        What:
        - Appends section header
        - Appends content
        - Maintains proper spacing
        - Handles file writing

        Args:
            title: Section title.
            content: Section content.
            level: Heading level (default: 2 for ##).

        Example:
            >>> writer.add_section("Test Criteria", "The test must...", level=2)
        """
        with open(self.md_file_path, "a", encoding="utf-8") as f:
            f.write(f"\n{'#' * level} {title}\n\n")
            f.write(f"{content}\n\n")

        logger.debug(f"Added section: {title}")

    def add_citations(self, citations: List[Dict[str, Any]]) -> None:
        """
        Add citations to the last section.

        This method appends citations to the end of the MD file. Citations
        are formatted in a standard way with numbering and source information.

        Why:
        - Adds citations in standard format
        - Provides source attribution
        - Maintains citation structure
        - Supports 3 citations per section requirement

        What:
        - Appends citation header
        - Formats each citation
        - Numbers citations
        - Includes source information

        Args:
            citations: List of citation dictionaries, each containing:
                - text: Citation text
                - source: Source document name
                - section: Section path
                - page: Page number

        Example:
            >>> citations = [
            ...     {"text": "Test condition...", "source": "doc.pdf", "section": "4.1", "page": 42}
            ... ]
            >>> writer.add_citations(citations)
        """
        with open(self.md_file_path, "a", encoding="utf-8") as f:
            f.write("### Citations\n\n")
            for i, citation in enumerate(citations, 1):
                text = citation.get("text", "")
                source = citation.get("source", "Unknown")
                section = citation.get("section", "")
                page = citation.get("page", 0)

                f.write(f'{i}. "{text}" ')
                f.write(f"({source}, {section}, Page {page})\n\n")

        logger.debug(f"Added {len(citations)} citations")

    def update_section(self, title: str, new_content: str) -> None:
        """
        Update an existing section in the MD file.

        This method finds a section by title and replaces its content.
        This is useful for refining agent responses.

        Why:
        - Allows content refinement
        - Updates existing sections
        - Maintains file structure
        - Supports iterative improvement

        What:
        - Reads file content
        - Finds section by title
        - Replaces content
        - Writes updated file

        Args:
            title: Title of section to update.
            new_content: New content for the section.
        """
        # Implementation will read file, find section, and update
        # This is a simplified version
        logger.debug(f"Updating section: {title}")
        # Full implementation will handle section finding and replacement
        raise NotImplementedError("Section update not yet implemented")

    def get_content(self) -> str:
        """
        Get the current content of the MD file.

        Returns:
            str: Complete content of the MD file.
        """
        with open(self.md_file_path, "r", encoding="utf-8") as f:
            return f.read()


def create_md_file(output_dir: Path) -> Path:
    """
    Create a new MD file with unique name.

    This function creates a new MD file in the output directory with a
    timestamp-based name to ensure uniqueness.

    Why:
    - Creates unique MD files
    - Prevents file overwrites
    - Uses timestamps for naming
    - Initializes file structure

    What:
    - Generates unique filename
    - Creates file with header
    - Returns file path

    Args:
        output_dir: Directory where MD file will be created.

    Returns:
        Path: Path to the created MD file.

    Example:
        >>> md_file = create_md_file(Path("data/outputs"))
        >>> print(f"Created: {md_file}")
    """
    ensure_directory_exists(output_dir)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    md_file = output_dir / f"response_{timestamp}.md"

    with open(md_file, "w", encoding="utf-8") as f:
        f.write("# Response\n\n")

    logger.info(f"Created MD file: {md_file}")
    return md_file


def get_md_path(md_file: Path) -> str:
    """
    Get absolute path string for MD file.

    Args:
        md_file: Path to MD file.

    Returns:
        str: Absolute path as string.
    """
    return str(md_file.absolute())

