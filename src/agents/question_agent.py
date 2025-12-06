"""
Question Generation Agent

This module implements the Question Generation Agent, which identifies
missing parameters in test queries and generates relevant questions.

Why:
- Identifies missing information
- Generates clarifying questions
- Fills in parameters from documents
- Supports test plan creation

What:
- Analyzes query for missing parameters
- Generates relevant questions
- Searches documents for answers
- Fills parameters based on findings
"""

from typing import List, Dict, Any, Optional

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from ..retrieval.interfaces import RetrievedChunk
from .base_agent import BaseAgent, Task, AgentResult

logger = get_logger(__name__)


class QuestionAgent(BaseAgent):
    """
    Agent specialized in generating relevant questions for tests.

    This agent identifies missing parameters in test queries and generates
    questions to fill them. It searches documents for answers and fills
    parameters accordingly.

    Why:
    - Specialized in question generation
    - Identifies missing information
    - Fills parameters from documents
    - Supports test plan completeness

    Attributes:
        Inherits from BaseAgent: role, system_prompt, output_schema.
    """

    def __init__(self, llm: Optional[Any] = None, **kwargs: Any):
        """
        Initialize question generation agent.

        Args:
            llm: Optional LLM instance for agent use.
            **kwargs: Additional configuration.
        """
        role = "Expert in generating relevant questions for test plans"
        system_prompt = """You are an expert agent specialized in generating relevant questions for test plans.
Your role:
1. Identify missing parameters in test queries
2. Generate focused questions
3. Search documents for answers
4. Fill parameters based on findings

Example: For a rain test, if climatic zone is not specified:
- Ask: "What is the climatic zone?"
- Search documents for zone conditions
- Fill criteria according to the zone"""
        output_schema = {
            "questions": [
                {
                    "question": "string",
                    "reason": "string",
                    "answer_found": "boolean",
                    "answer": "string",
                }
            ],
            "parameters_filled": {},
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
        Execute question generation task.

        This method identifies missing parameters, generates questions,
        searches for answers in context, and fills parameters.

        Why:
        - Main execution method for question generation
        - Identifies missing information
        - Generates and answers questions
        - Fills parameters

        What:
        - Analyzes query for missing parameters
        - Generates relevant questions
        - Searches context for answers
        - Creates response with questions and filled parameters
        - Performs self-consistency check
        - Returns agent result

        Args:
            task: Task to execute.
            context: Retrieved context chunks.
            previous_results: Results from previous tasks.

        Returns:
            AgentResult: Result with questions and filled parameters.

        Raises:
            AgentError: If execution fails.
        """
        try:
            logger.info(f"Executing question generation for task {task.id}")

            # Generate response (implementation will use LLM)
            response = self._generate_response(task, context, previous_results)

            # Select top 3 citations (excluding parent documents)
            citations = self._select_citations(context, task)

            # Perform self-consistency check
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
            raise AgentError(f"Question agent execution failed: {e}") from e

    def _generate_response(
        self,
        task: Task,
        context: List[RetrievedChunk],
        previous_results: List[AgentResult],
    ) -> str:
        """
        Generate response for question generation task.

        Args:
            task: Task to execute.
            context: Retrieved context.
            previous_results: Previous task results.

        Returns:
            str: Generated response.
        """
        # Implementation will use LLM to generate questions
        # For now, return placeholder
        return "Question generation response (to be implemented with LLM)"

    def _select_citations(
        self, context: List[RetrievedChunk], task: Task
    ) -> List[Dict[str, Any]]:
        """
        Select top 3 citations, excluding parent documents.

        Args:
            context: Retrieved context chunks.
            task: Current task.

        Returns:
            List[Dict[str, Any]]: Top 3 citations.
        """
        # Filter out parent documents
        filtered_chunks = [
            chunk
            for chunk in context
            if not chunk.metadata.get("is_parent_document", False)
        ]

        # Select top 3 by score
        sorted_chunks = sorted(
            filtered_chunks, key=lambda x: x.score, reverse=True
        )[:3]

        # Convert to citation format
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

