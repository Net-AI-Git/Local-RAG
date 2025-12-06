"""
Test Procedure Agent

This module implements the Test Procedure Agent, which extracts and adds
test procedures and conditions from documents.

Why:
- Specialized in test procedures
- Adds procedure information
- Ensures procedure completeness
- Supports test planning

What:
- Retrieves test procedures from documents
- Adds relevant procedures
- Retrieves test conditions
- Formats procedures clearly
"""

from typing import List, Dict, Any, Optional

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from ..retrieval.interfaces import RetrievedChunk
from .base_agent import BaseAgent, Task, AgentResult

logger = get_logger(__name__)


class ProcedureAgent(BaseAgent):
    """
    Agent specialized in test procedures and conditions.

    This agent extracts test procedures and conditions from documents and
    adds them to the test plan in a detailed and organized manner.

    Why:
    - Specialized in procedure extraction
    - Adds detailed procedures
    - Retrieves test conditions
    - Supports test planning

    Attributes:
        Inherits from BaseAgent: role, system_prompt, output_schema.
    """

    def __init__(self, llm: Optional[Any] = None, **kwargs: Any):
        """Initialize procedure agent."""
        role = "Expert in test procedures"
        system_prompt = """You are an expert agent specialized in test procedures.
Your role:
1. Extract test procedures from documents
2. Extract required test conditions
3. Add them in a detailed and organized manner"""
        output_schema = {
            "procedure": "string",
            "conditions": [
                {
                    "condition": "string",
                    "value": "string",
                    "source": "string",
                }
            ],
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
        Execute procedure extraction task.

        Args:
            task: Task to execute.
            context: Retrieved context.
            previous_results: Previous results.

        Returns:
            AgentResult: Result with test procedures and conditions.
        """
        try:
            logger.info(f"Executing procedure extraction for task {task.id}")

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
            raise AgentError(f"Procedure agent execution failed: {e}") from e

    def _generate_response(
        self,
        task: Task,
        context: List[RetrievedChunk],
        previous_results: List[AgentResult],
    ) -> str:
        """Generate procedure response."""
        return "Test procedure response (to be implemented with LLM)"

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

