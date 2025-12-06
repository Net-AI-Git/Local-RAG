"""
Agent Orchestrator

This module orchestrates the sequential execution of multiple agents.
It manages the execution order, state preservation, and result collection.

Why:
- Coordinates multiple agents
- Manages execution order
- Handles state between tasks
- Collects and combines results

What:
- Executes tasks sequentially
- Manages agent execution
- Preserves state between tasks
- Combines results
"""

from typing import List, Dict, Any

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from ..retrieval.interfaces import RetrievedChunk
from .base_agent import BaseAgent, Task, AgentResult
from .agent_factory import create_agent
from .md_writer import MDWriter

logger = get_logger(__name__)


class AgentOrchestrator:
    """
    Orchestrates sequential agent execution.

    This class manages the execution of multiple agents in sequence,
    ensuring that each task is executed by the appropriate agent and
    that results are properly collected and written to the MD file.

    Why:
    - Coordinates agent execution
    - Manages task dependencies
    - Handles state preservation
    - Writes results to MD file

    Attributes:
        md_writer: MDWriter instance for writing results.
    """

    def __init__(self, md_writer: MDWriter):
        """
        Initialize agent orchestrator.

        Args:
            md_writer: MDWriter instance for writing results.
        """
        self.md_writer = md_writer

    def execute_tasks(
        self,
        tasks: List[Task],
        context: List[RetrievedChunk],
        config: Dict[str, Any],
    ) -> List[AgentResult]:
        """
        Execute tasks sequentially using appropriate agents.

        This method executes each task in order, using the appropriate
        agent for each task type. It collects results and writes them
        to the MD file.

        Why:
        - Main entry point for agent execution
        - Handles sequential execution
        - Manages agent selection
        - Writes results to MD

        What:
        - Iterates through tasks
        - Creates appropriate agent for each
        - Executes task
        - Writes result to MD
        - Collects results

        Args:
            tasks: List of tasks to execute.
            context: Retrieved context chunks.
            config: Configuration dictionary.

        Returns:
            List[AgentResult]: List of results from all executed tasks.

        Raises:
            AgentError: If task execution fails.
        """
        results: List[AgentResult] = []
        previous_results: List[AgentResult] = []

        try:
            for task in tasks:
                logger.info(f"Executing task {task.id}: {task.type}")

                # Create agent for task type
                agent = create_agent(task.type, **config)

                # Execute task
                result = agent.execute(task, context, previous_results)

                # Write result to MD file
                self._write_result_to_md(task, result)

                # Collect result
                results.append(result)
                previous_results.append(result)

                logger.info(f"Completed task {task.id}")

            logger.info(f"Completed {len(results)} tasks")
            return results

        except Exception as e:
            raise AgentError(f"Failed to execute tasks: {e}") from e

    def _write_result_to_md(self, task: Task, result: AgentResult) -> None:
        """
        Write agent result to MD file.

        This method writes the agent's result to the MD file with appropriate
        formatting, including the content and citations.

        Args:
            task: Task that was executed.
            result: Result from agent execution.
        """
        # Determine section title based on task type
        title_map = {
            "question_generation": "Relevant Questions",
            "criteria": "Success Criteria",
            "highlights": "Pre-Test Highlights",
            "tolerance": "Test Tolerances",
            "procedure": "Test Procedure and Conditions",
        }

        title = title_map.get(task.type, task.description)

        # Add section to MD file
        self.md_writer.add_section(
            title=title,
            content=result.content,
            level=2,
        )

        # Add citations
        if result.citations:
            self.md_writer.add_citations(result.citations)

