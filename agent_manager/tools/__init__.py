"""Built-in tools for agents."""

from agent_manager.tools.load_dependency import load_dependency
from agent_manager.tools.memory import (
    memory_get_active,
    memory_create,
    memory_update_sections,
    memory_search,
)
from agent_manager.tools.documentation import (
    documentation_find,
    documentation_search,
)
from agent_manager.tools.documents import (
    document_upload,
    document_download,
    document_delete,
)
from agent_manager.providers.tool_provider import TOOL_REGISTRY

# Register all built-in tools
TOOL_REGISTRY["load_dependency"] = load_dependency

# v0.2 Memory tools
TOOL_REGISTRY["memory_get_active"] = memory_get_active
TOOL_REGISTRY["memory_create"] = memory_create
TOOL_REGISTRY["memory_update_sections"] = memory_update_sections
TOOL_REGISTRY["memory_search"] = memory_search

# v0.2 Documentation tools
TOOL_REGISTRY["documentation_find"] = documentation_find
TOOL_REGISTRY["documentation_search"] = documentation_search

# v0.2 Document tools
TOOL_REGISTRY["document_upload"] = document_upload
TOOL_REGISTRY["document_download"] = document_download
TOOL_REGISTRY["document_delete"] = document_delete

__all__ = [
    "load_dependency",
    "memory_get_active",
    "memory_create",
    "memory_update_sections",
    "memory_search",
    "documentation_find",
    "documentation_search",
    "document_upload",
    "document_download",
    "document_delete",
]
