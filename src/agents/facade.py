"""
Agents Facade

This module provides the main entry point for agent-based query processing.
It orchestrates the complete pipeline: retrieval, task decomposition,
agent execution, and MD document assembly.

Why:
- Provides simple, single-function interface for query processing
- Encapsulates complexity of multi-agent system
- Handles complete pipeline
- Follows Facade pattern for clean API

What:
- Coordinates retrieval
- Decomposes query into tasks
- Executes agents sequentially
- Writes results to MD file
"""

from pathlib import Path
from typing import Dict, Any, Optional

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from ..retrieval.facade import retrieve_context
from .task_decomposer import TaskDecomposer
from .agent_orchestrator import AgentOrchestrator
from .md_writer import MDWriter

logger = get_logger(__name__)


def process_query(
    query: str,
    vector_store: Any,
    md_file: Path,
    config: Dict[str, Any],
) -> str:
    """
    Process user query through complete agent pipeline.

    This is the main entry point for query processing. It retrieves context,
    decomposes the query into tasks, executes agents sequentially, and writes
    results to an MD file.

    Why:
    - Single function for query processing
    - Handles complete pipeline
    - Coordinates all components
    - Provides consistent interface

    What:
    - Retrieves relevant context
    - Decomposes query into tasks
    - Executes agents for each task
    - Writes results to MD file
    - Returns status message

    Args:
        query: User query string.
        vector_store: Vector store instance for retrieval.
        md_file: Path to MD file for writing results.
        config: Configuration dictionary.

    Returns:
        str: Status message indicating success and number of tasks processed.

    Raises:
        AgentError: If query processing fails.

    Example:
        >>> status = process_query(
        ...     query="Build test plan for rain test",
        ...     vector_store=client,
        ...     md_file=Path("output.md"),
        ...     config=config
        ... )
        >>> print(status)
    """
    try:
        logger.info(f"Processing query: {query}")

        # Create MD writer
        md_writer = MDWriter(md_file)

        # Step 1: Retrieve context
        logger.info("Step 1: Retrieving context...")
        context = retrieve_context(
            query=query,
            vector_store=vector_store,
            top_k=20,
        )
        logger.info(f"Retrieved {len(context)} context chunks")

        # Step 2: Decompose query into tasks
        logger.info("Step 2: Decomposing query into tasks...")
        decomposer = TaskDecomposer()
        tasks = decomposer.decompose(query, context)
        logger.info(f"Decomposed into {len(tasks)} tasks")

        # Step 3: Execute tasks sequentially
        logger.info("Step 3: Executing agents...")
        orchestrator = AgentOrchestrator(md_writer)
        results = orchestrator.execute_tasks(tasks, context, config)
        logger.info(f"Completed {len(results)} tasks")

        # Return status
        status = f"Successfully processed {len(results)} tasks"
        return status

    except Exception as e:
        raise AgentError(f"Query processing failed: {e}") from e

