"""
Agent Factory

This module provides a factory function for creating agent instances.
It handles the creation of different agent types based on task requirements.

Why:
- Centralizes agent creation
- Simplifies agent instantiation
- Handles agent configuration
- Follows Factory pattern

What:
- Creates agent instances
- Handles configuration
- Returns appropriate agent type
"""

from typing import Dict, Any, Optional

from ..exceptions.custom_exceptions import AgentError
from ..utils.logger_setup import get_logger
from .base_agent import BaseAgent
from .question_agent import QuestionAgent
from .criteria_agent import CriteriaAgent
from .highlights_agent import HighlightsAgent
from .tolerance_agent import ToleranceAgent
from .procedure_agent import ProcedureAgent

logger = get_logger(__name__)


def create_agent(
    agent_type: str,
    llm: Optional[Any] = None,
    **kwargs: Any,
) -> BaseAgent:
    """
    Create an agent instance of the specified type.

    This function creates and returns an agent instance based on the
    specified type. It handles configuration and initialization.

    Why:
    - Single entry point for agent creation
    - Simplifies agent instantiation
    - Handles type-specific configuration
    - Provides consistent interface

    What:
    - Determines agent type
    - Creates appropriate agent instance
    - Configures agent
    - Returns agent

    Args:
        agent_type: Type of agent to create (e.g., "question_generation").
        llm: Optional LLM instance for agent use.
        **kwargs: Additional configuration for the agent.

    Returns:
        BaseAgent: Agent instance of the specified type.

    Raises:
        AgentError: If agent creation fails.

    Example:
        >>> agent = create_agent("question_generation", llm=llm_instance)
        >>> result = agent.execute(task, context, [])
    """
    try:
        if agent_type == "question_generation":
            return QuestionAgent(llm=llm, **kwargs)

        elif agent_type == "criteria":
            return CriteriaAgent(llm=llm, **kwargs)

        elif agent_type == "highlights":
            return HighlightsAgent(llm=llm, **kwargs)

        elif agent_type == "tolerance":
            return ToleranceAgent(llm=llm, **kwargs)

        elif agent_type == "procedure":
            return ProcedureAgent(llm=llm, **kwargs)

        else:
            raise AgentError(f"Unknown agent type: {agent_type}")

    except Exception as e:
        if isinstance(e, AgentError):
            raise
        raise AgentError(f"Failed to create agent: {e}") from e

