"""Dependencies model for agents."""

from dataclasses import dataclass
from uuid import UUID


@dataclass
class AgentDeps:
    """Dependencies passed to agent during execution."""

    agent_id: UUID
    org: str
