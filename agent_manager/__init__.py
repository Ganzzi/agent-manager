"""
Agent Manager - Dynamic AI Agent Management with PostgreSQL Backend

A Python package for runtime creation, configuration, and execution of AI agents
with persistent storage in PostgreSQL. Supports multiple LLM providers.
"""

__version__ = "0.1.0"

from agent_manager.core.agent_manager import AgentManager
from agent_manager.core.dependency_manager import DependencyManager
from agent_manager.database.postgres_manager import PostgresManager
from agent_manager.config import Config, DatabaseConfig

__all__ = [
    "AgentManager",
    "DependencyManager",
    "PostgresManager",
    "Config",
    "DatabaseConfig",
    "__version__",
]
