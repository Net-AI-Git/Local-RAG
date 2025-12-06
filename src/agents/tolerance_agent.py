"""
Tolerance Agent

This module implements the Tolerance Agent, which extracts and adds
tolerances allowed for tests from documents.

Why:
- Specialized in test tolerances
- Adds tolerance information
- Ensures tolerance relevance
- Supports test planning

What:
- Retrieves tolerances from documents
- Adds relevant tolerances
- Ensures tolerances match test type
- Formats tolerances clearly
"""

from typing import List, Dict, Any, Optional

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from ..retrieval.interfaces import RetrievedChunk
from .base_agent import BaseAgent, Task, AgentResult

logger = get_logger(__name__)


class ToleranceAgent(BaseAgent):
    """
    Agent specialized in test tolerances.

    This agent extracts tolerances allowed for tests from documents and
    adds them to the test plan.

    Why:
    - Specialized in tolerance extraction
    - Adds tolerance information
    - Ensures relevance
    - Supports test planning

    Attributes:
        Inherits from BaseAgent: role, system_prompt, output_schema.
    """

    def __init__(self, llm: Optional[Any] = None, **kwargs: Any):
        """Initialize tolerance agent."""
        role = "Expert in test tolerances"
        system_prompt = """You are an expert agent specialized in test tolerances.
Your role:
1. Extract all tolerances for the test from documents
2. Add them in an organized manner
3. Ensure each tolerance is relevant to the specific test"""
        output_schema = {
            "tolerances": [
                {
                    "tolerance": "string",
                    "value": "string",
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
        Execute tolerance extraction task.

        Args:
            task: Task to execute.
            context: Retrieved context.
            previous_results: Previous results.

        Returns:
            AgentResult: Result with test tolerances.
        """
        try:
            logger.info(f"Executing tolerance extraction for task {task.id}")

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
            raise AgentError(f"Tolerance agent execution failed: {e}") from e

    def _generate_response(
        self,
        task: Task,
        context: List[RetrievedChunk],
        previous_results: List[AgentResult],
    ) -> str:
        """Generate tolerance response."""
        return "Test tolerances response (to be implemented with LLM)"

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

