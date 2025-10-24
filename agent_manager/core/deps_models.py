"""Dependencies model for agents."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Optional
from uuid import UUID

if TYPE_CHECKING:
    from agent_manager.database.dependency_repository import DependencyRepository
    from agent_reminiscence import AgentMem
    from context_bridge import ContextBridge
    from docvault_sdk import DocVaultSDK


@dataclass
class AgentDeps:
    """Dependencies passed to agent during execution."""

    agent_id: UUID
    org: str
    _dependency_repository: Optional["DependencyRepository"] = None

    # v0.2 Service instances (optional)
    _agent_mem: Optional["AgentMem"] = None
    _context_bridge: Optional["ContextBridge"] = None
    _doc_vault: Optional["DocVaultSDK"] = None
