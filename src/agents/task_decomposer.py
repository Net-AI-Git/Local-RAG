"""
Task Decomposer

This module handles decomposition of user queries into smaller, focused tasks.
Each task is assigned to a specialized agent for execution.

Why:
- Breaks complex queries into manageable tasks
- Enables specialized agent execution
- Manages task dependencies
- Ensures tasks are appropriately sized

What:
- Analyzes user query
- Identifies required tasks
- Creates task objects with dependencies
- Returns ordered task list
"""

from typing import List, Dict, Any

from ..exceptions.custom_exceptions import TaskDecompositionError
from ..utils.logger_setup import get_logger
from ..retrieval.interfaces import RetrievedChunk
from .base_agent import Task

logger = get_logger(__name__)


class TaskDecomposer:
    """
    Decomposes user queries into tasks.

    This class analyzes user queries and breaks them down into smaller tasks
    that can be handled by specialized agents. It identifies task types and
    manages dependencies between tasks.

    Why:
    - Handles query analysis
    - Creates task structure
    - Manages task dependencies
    - Ensures appropriate task size

    Attributes:
        None: This is a stateless decomposer class.
    """

    def __init__(self):
        """Initialize task decomposer."""
        pass

    def decompose(
        self,
        user_query: str,
        context: List[RetrievedChunk],
    ) -> List[Task]:
        """
        Decompose user query into tasks.

        This method analyzes the user query and the retrieved context to
        determine what tasks need to be performed. It creates Task objects
        for each identified task.

        Why:
        - Main entry point for task decomposition
        - Analyzes query structure
        - Identifies required tasks
        - Creates task objects

        What:
        - Analyzes query and context
        - Identifies task types needed
        - Creates Task objects
        - Sets up dependencies
        - Returns ordered task list

        Args:
            user_query: User's query string.
            context: Retrieved context chunks.

        Returns:
            List[Task]: List of tasks to execute, ordered by dependencies.

        Raises:
            TaskDecompositionError: If decomposition fails.

        Example:
            >>> decomposer = TaskDecomposer()
            >>> tasks = decomposer.decompose("Build test plan for rain test", context)
            >>> print(f"Created {len(tasks)} tasks")
        """
        try:
            logger.info(f"Decomposing query: {user_query}")

            # Analyze query to determine required tasks
            # This is a simplified version - full implementation will use LLM
            tasks = self._analyze_query(user_query, context)

            # Order tasks by dependencies
            ordered_tasks = self._order_tasks(tasks)

            logger.info(f"Decomposed into {len(ordered_tasks)} tasks")
            return ordered_tasks

        except Exception as e:
            raise TaskDecompositionError(f"Failed to decompose query: {e}") from e

    def _analyze_query(
        self, query: str, context: List[RetrievedChunk]
    ) -> List[Task]:
        """
        Analyze query to identify required tasks.

        This method uses the query and context to determine what tasks
        need to be performed. It identifies task types based on query content.

        Args:
            query: User query.
            context: Retrieved context.

        Returns:
            List[Task]: List of identified tasks.
        """
        tasks: List[Task] = []

        # Simplified task identification
        # Full implementation will use LLM to analyze query

        # Example: If query mentions "test plan" or "test procedure"
        if any(keyword in query.lower() for keyword in ["test plan", "test procedure", "build", "create"]):
            # Add standard test plan tasks
            tasks.append(
                Task(
                    task_id="task_1",
                    task_type="question_generation",
                    description="Generate relevant questions for the test",
                    dependencies=[],
                )
            )
            tasks.append(
                Task(
                    task_id="task_2",
                    task_type="criteria",
                    description="Add success criteria for the test",
                    dependencies=["task_1"],
                )
            )
            tasks.append(
                Task(
                    task_id="task_3",
                    task_type="highlights",
                    description="Add pre-test highlights",
                    dependencies=["task_2"],
                )
            )
            tasks.append(
                Task(
                    task_id="task_4",
                    task_type="tolerance",
                    description="Add tolerances for the test",
                    dependencies=["task_3"],
                )
            )
            tasks.append(
                Task(
                    task_id="task_5",
                    task_type="procedure",
                    description="Add test procedure and conditions",
                    dependencies=["task_4"],
                )
            )

        return tasks

    def _order_tasks(self, tasks: List[Task]) -> List[Task]:
        """
        Order tasks by dependencies.

        This method orders tasks so that dependencies are executed before
        dependent tasks. It uses topological sorting.

        Args:
            tasks: List of tasks to order.

        Returns:
            List[Task]: Ordered list of tasks.
        """
        # Simple dependency ordering
        # Full implementation will use topological sort
        task_dict = {task.id: task for task in tasks}
        ordered: List[Task] = []
        added = set()

        def add_task(task: Task):
            if task.id in added:
                return
            for dep_id in task.dependencies:
                if dep_id in task_dict:
                    add_task(task_dict[dep_id])
            ordered.append(task)
            added.add(task.id)

        for task in tasks:
            add_task(task)

        return ordered

