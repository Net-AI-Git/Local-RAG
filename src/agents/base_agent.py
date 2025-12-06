"""
Base Agent Abstract Class

This module defines the base class for all agents in the multi-agent system.
All specialized agents inherit from this class and implement the execute method.

Why:
- Provides common interface for all agents
- Enforces consistent agent structure
- Enables polymorphism
- Supports self-consistency mechanism

What:
- Defines abstract execute method
- Handles self-consistency checks
- Manages agent state
- Provides common functionality
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

from ..utils.logger_setup import get_logger
from ..retrieval.interfaces import RetrievedChunk
from .self_consistency.self_review import SelfReviewer
from .self_consistency.citation_verifier import CitationVerifier
from .self_consistency.response_refiner import ResponseRefiner
from .self_consistency.final_validator import FinalValidator

logger = get_logger(__name__)


class AgentResult:
    """
    Result from agent execution.

    This class represents the result of an agent's execution, including
    the generated content, citations, and consistency check results.

    Attributes:
        content: Generated content from the agent.
        citations: List of citations used.
        consistency_checks: Results of self-consistency checks.
        task_id: ID of the task that was executed.
    """

    def __init__(
        self,
        content: str,
        citations: List[Dict[str, Any]],
        consistency_checks: Dict[str, Any],
        task_id: str,
    ):
        """Initialize agent result."""
        self.content = content
        self.citations = citations
        self.consistency_checks = consistency_checks
        self.task_id = task_id


class Task:
    """
    Represents a task for an agent to execute.

    This class represents a decomposed task that an agent will execute.
    It includes the task description, type, and dependencies.

    Attributes:
        id: Unique task identifier.
        type: Type of task (e.g., "question_generation", "criteria").
        description: Description of what the task should accomplish.
        dependencies: List of task IDs this task depends on.
    """

    def __init__(
        self,
        task_id: str,
        task_type: str,
        description: str,
        dependencies: Optional[List[str]] = None,
    ):
        """Initialize task."""
        self.id = task_id
        self.type = task_type
        self.description = description
        self.dependencies = dependencies or []


class BaseAgent(ABC):
    """
    Abstract base class for all agents.

    This class defines the interface and common functionality for all agents.
    Each specialized agent inherits from this class and implements the
    execute method with agent-specific logic.

    Why:
    - Provides consistent agent interface
    - Handles self-consistency mechanism
    - Manages common agent functionality
    - Enables agent specialization

    Attributes:
        role: Role description of the agent.
        system_prompt: System prompt for the agent.
        output_schema: Expected output schema.
    """

    def __init__(
        self,
        role: str,
        system_prompt: str,
        output_schema: Dict[str, Any],
    ):
        """
        Initialize base agent.

        Args:
            role: Role description of the agent.
            system_prompt: System prompt defining agent behavior.
            output_schema: Expected output schema for agent responses.
        """
        self.role = role
        self.system_prompt = system_prompt
        self.output_schema = output_schema

        # Initialize self-consistency components
        self.self_reviewer = SelfReviewer()
        self.citation_verifier = CitationVerifier()
        self.response_refiner = ResponseRefiner()
        self.final_validator = FinalValidator()

    @abstractmethod
    def execute(
        self,
        task: Task,
        context: List[RetrievedChunk],
        previous_results: List[AgentResult],
    ) -> AgentResult:
        """
        Execute a task and return result.

        This method is implemented by each specialized agent. It performs
        the agent's specific task and returns a result with self-consistency
        checks applied.

        Why:
        - Core agent functionality
        - Handles task execution
        - Applies self-consistency
        - Returns structured result

        What:
        - Generates response for task
        - Performs self-consistency checks
        - Selects citations
        - Returns agent result

        Args:
            task: Task to execute.
            context: Retrieved context chunks.
            previous_results: Results from previous tasks.

        Returns:
            AgentResult: Result with content, citations, and consistency checks.

        Raises:
            AgentError: If execution fails.
        """
        pass

    def _self_consistency_check(
        self,
        response: str,
        context: List[RetrievedChunk],
        citations: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Perform self-consistency check on agent response.

        This method orchestrates the self-consistency mechanism:
        1. Self-review
        2. Citation verification
        3. Response refinement
        4. Final validation

        Why:
        - Ensures response quality
        - Verifies citation accuracy
        - Refines response if needed
        - Validates final output

        What:
        - Performs all consistency checks
        - Refines response if issues found
        - Validates final response
        - Returns check results

        Args:
            response: Agent-generated response.
            context: Retrieved context chunks.
            citations: Citations used in response.

        Returns:
            Dict[str, Any]: Results of consistency checks.
        """
        consistency_results = {
            "self_review": None,
            "citation_verification": None,
            "refinement": None,
            "final_validation": None,
        }

        try:
            # Step 1: Self-review
            review_result = self.self_reviewer.review(response, context)
            consistency_results["self_review"] = review_result

            # Step 2: Citation verification
            verification_result = self.citation_verifier.verify(
                response, citations, context
            )
            consistency_results["citation_verification"] = verification_result

            # Step 3: Refinement (if needed)
            if review_result.get("issues_found") or not verification_result.get("valid"):
                refined_response = self.response_refiner.refine(
                    response, review_result, verification_result
                )
                consistency_results["refinement"] = {
                    "refined": True,
                    "original": response,
                    "refined_response": refined_response,
                }
                response = refined_response

            # Step 4: Final validation
            validation_result = self.final_validator.validate(
                response, self.output_schema
            )
            consistency_results["final_validation"] = validation_result

        except Exception as e:
            logger.warning(f"Self-consistency check failed: {e}")
            consistency_results["error"] = str(e)

        return consistency_results

