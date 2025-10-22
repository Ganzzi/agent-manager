"""Built-in tools for agents."""

from agent_manager.tools.load_dependency import load_dependency
from agent_manager.providers.tool_provider import TOOL_REGISTRY

# Register built-in tools
TOOL_REGISTRY["load_dependency"] = load_dependency

__all__ = ["load_dependency"]
