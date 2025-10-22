"""
Tool provider module for mapping tool names to their implementations.
Provides runtime tool loading and registration.
"""

import inspect
import logging
from typing import Callable, Dict, List, Optional

from pydantic_ai import Tool

from agent_manager.exceptions import ToolProviderException

logger = logging.getLogger(__name__)

# Tool registry: maps tool names to their function objects
# This will be populated with built-in tools and can be extended
TOOL_REGISTRY: Dict[str, Callable] = {}


class ToolProvider:
    """
    Provides tool instances based on tool names.
    Maps tool names to their available implementations.
    """

    def __init__(self) -> None:
        """Initialize the ToolProvider."""
        logger.debug("ToolProvider initialized")

    def get_tools(self, tool_names: List[str]) -> List[Tool]:
        """
        Get a list of Tool instances for the specified tool names.

        Args:
            tool_names: List of tool names to load

        Returns:
            List of Tool instances

        Raises:
            ToolProviderException: If a tool is not found
        """
        tools = []

        for tool_name in tool_names:
            tool_func = self._get_tool_function(tool_name)
            if tool_func:
                # Check if the function signature includes RunContext parameter
                sig = inspect.signature(tool_func)
                params = list(sig.parameters.values())
                takes_ctx = len(params) > 0 and "ctx" in sig.parameters

                # Create a Tool instance with the appropriate takes_ctx parameter
                tool = Tool(tool_func, takes_ctx=takes_ctx, docstring_format="google")
                tools.append(tool)
                logger.debug(f"Loaded tool '{tool_name}' (takes_ctx={takes_ctx})")
            else:
                raise ToolProviderException(
                    f"Tool '{tool_name}' not found in registry. "
                    f"Available tools: {list(TOOL_REGISTRY.keys())}"
                )

        return tools

    def _get_tool_function(self, tool_name: str) -> Optional[Callable]:
        """
        Get a tool function by name from the tool registry.

        Args:
            tool_name: The name of the tool function

        Returns:
            The tool function, or None if not found
        """
        return TOOL_REGISTRY.get(tool_name)

    def register_tool(self, name: str, func: Callable) -> None:
        """
        Register a custom tool in the registry.

        Args:
            name: Tool name
            func: Tool function

        Raises:
            ToolProviderException: If tool name already exists
        """
        if name in TOOL_REGISTRY:
            raise ToolProviderException(
                f"Tool '{name}' is already registered. Use a different name."
            )

        TOOL_REGISTRY[name] = func
        logger.info(f"Registered custom tool: {name}")

    def unregister_tool(self, name: str) -> bool:
        """
        Unregister a tool from the registry.

        Args:
            name: Tool name to unregister

        Returns:
            True if tool was unregistered, False if not found
        """
        if name in TOOL_REGISTRY:
            del TOOL_REGISTRY[name]
            logger.info(f"Unregistered tool: {name}")
            return True
        return False

    def list_available_tools(self) -> List[str]:
        """
        Get a list of all available tool names.

        Returns:
            List of tool names
        """
        return list(TOOL_REGISTRY.keys())
