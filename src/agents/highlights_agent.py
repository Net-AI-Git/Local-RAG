"""
Pre-Test Highlights Agent

This module implements the Pre-Test Highlights Agent, which extracts and
adds important highlights that should be noted before performing tests.

Why:
- Specialized in pre-test highlights
- Adds important notes before tests
- Ensures test preparation completeness
- Supports test planning

What:
- Retrieves pre-test highlights from documents
- Adds relevant highlights
- Ensures highlights match test type
- Formats highlights clearly
"""

from typing import List, Dict, Any, Optional

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from ..retrieval.interfaces import RetrievedChunk
from .base_agent import BaseAgent, Task, AgentResult

logger = get_logger(__name__)


class HighlightsAgent(BaseAgent):
    """
    Agent specialized in pre-test highlights.

    This agent extracts important highlights that should be noted before
    performing tests and adds them to the test plan.

    Why:
    - Specialized in pre-test highlights
    - Adds important preparation notes
    - Ensures completeness
    - Supports test planning

    Attributes:
        Inherits from BaseAgent: role, system_prompt, output_schema.
    """

    def __init__(self, llm: Optional[Any] = None, **kwargs: Any):
        """Initialize highlights agent."""
        role = "Expert in pre-test highlights"
        system_prompt = """You are an expert agent specialized in pre-test highlights.
Your role:
1. Extract all pre-test highlights from documents
2. Add them in an organized manner
3. Ensure each highlight is relevant to the specific test"""
        output_schema = {
            "highlights": [
                {
                    "highlight": "string",
                    "source": "string",
                    "page": "int",
                }
            ]
        }

        super().__init__(role, system_prompt, output_schema)
        self.llm = llm

    def execute(
        self,
        task: Task,
        context: List[RetrievedChunk],
        previous_results: List[AgentResult],
    ) -> AgentResult:
        """
        Execute highlights extraction task.

        Args:
            task: Task to execute.
            context: Retrieved context.
            previous_results: Previous results.

        Returns:
            AgentResult: Result with pre-test highlights.
        """
        try:
            logger.info(f"Executing highlights extraction for task {task.id}")

            response = self._generate_response(task, context, previous_results)
            citations = self._select_citations(context, task)
            consistency_checks = self._self_consistency_check(
                response, context, citations
            )

            return AgentResult(
                content=response,
                citations=citations,
                consistency_checks=consistency_checks,
                task_id=task.id,
            )

        except Exception as e:
            raise AgentError(f"Highlights agent execution failed: {e}") from e

    def _generate_response(
        self,
        task: Task,
        context: List[RetrievedChunk],
        previous_results: List[AgentResult],
    ) -> str:
        """Generate highlights response."""
        return "Pre-test highlights response (to be implemented with LLM)"

    def _select_citations(
        self, context: List[RetrievedChunk], task: Task
    ) -> List[Dict[str, Any]]:
        """Select top 3 citations."""
        filtered_chunks = [
            chunk
            for chunk in context
            if not chunk.metadata.get("is_parent_document", False)
        ]
        sorted_chunks = sorted(
            filtered_chunks, key=lambda x: x.score, reverse=True
        )[:3]

        citations = []
        for chunk in sorted_chunks:
            citations.append(
                {
                    "text": chunk.text[:200] + "..." if len(chunk.text) > 200 else chunk.text,
                    "source": chunk.metadata.get("file_name", "Unknown"),
                    "section": chunk.metadata.get("section_path", ""),
                    "page": chunk.metadata.get("page_number", 0),
                    "chunk_id": chunk.id,
                }
            )
        return citations

