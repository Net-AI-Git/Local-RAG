"""
Agents Module

This module implements the multi-agent system for complex query processing.
It handles task decomposition, sequential agent execution, and self-consistency checks.
"""

from .facade import process_query
from .base_agent import BaseAgent
from .task_decomposer import TaskDecomposer
from .agent_orchestrator import AgentOrchestrator

__all__ = [
    "process_query",
    "BaseAgent",
    "TaskDecomposer",
    "AgentOrchestrator",
]

