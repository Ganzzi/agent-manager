"""
Memory management tools for agents using agent-reminiscence package.

Provides agents with the ability to create, retrieve, update, and search
memories with template-based structure and AI-powered search capabilities.
"""

import logging
from typing import Any, Optional
from uuid import UUID

from pydantic_ai import RunContext, ModelRetry

from agent_manager.core.deps_models import AgentDeps

logger = logging.getLogger(__name__)


async def memory_get_active(
    ctx: RunContext[AgentDeps],
) -> list[dict[str, Any]]:
    """
    Get all active memories for the current agent.

    Retrieves all active (working) memories for the agent, including their
    sections, templates, and metadata.

    Args:
        ctx: Run context containing agent dependencies

    Returns:
        List of active memory objects with their structure and content

    Raises:
        ModelRetry: If the memory service is unavailable or retrieval fails

    Example:
        Agent can call this to review all its working memories:
        "Show me all my active memories"
    """
    try:
        agent_mem = ctx.deps._agent_mem
        if not agent_mem:
            raise ModelRetry(
                "Memory service is not available. "
                "Please ensure the agent is properly configured with memory support."
            )

        agent_id = str(ctx.deps.agent_id)
        logger.debug(f"Agent {agent_id} retrieving active memories")

        # Call agent-reminiscence API
        memories = await agent_mem.get_active_memories(agent_id)

        logger.info(f"Agent {agent_id} retrieved {len(memories)} active memories")

        return memories

    except Exception as e:
        error_msg = (
            f"Failed to retrieve active memories: {str(e)}. " "Please try again or contact support."
        )
        logger.error(
            f"Agent {ctx.deps.agent_id} error retrieving memories: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e


async def memory_create(
    ctx: RunContext[AgentDeps],
    title: str,
    template_id: str,
    initial_sections: Optional[dict[str, str]] = None,
) -> int:
    """
    Create a new active memory with template structure.

    Creates a new active memory using a specified template, with optional
    initial section content.

    Args:
        ctx: Run context containing agent dependencies
        title: Title for the new memory
        template_id: Template identifier to use (e.g., 'task_memory_v1')
        initial_sections: Optional dict mapping section IDs to initial content

    Returns:
        Integer ID of the newly created memory

    Raises:
        ModelRetry: If memory creation fails

    Example:
        Agent can call this to create a task tracking memory:
        "Create a new task memory called 'Project Alpha Tasks' using task_memory template"
    """
    try:
        agent_mem = ctx.deps._agent_mem
        if not agent_mem:
            raise ModelRetry(
                "Memory service is not available. "
                "Please ensure the agent is properly configured with memory support."
            )

        agent_id = str(ctx.deps.agent_id)
        logger.debug(f"Agent {agent_id} creating memory: title={title}, template={template_id}")

        # Call agent-reminiscence API
        memory_id = await agent_mem.create_active_memory(
            external_id=agent_id,
            title=title,
            template_id=template_id,
            initial_sections=initial_sections or {},
        )

        logger.info(f"Agent {agent_id} created memory {memory_id} with title '{title}'")

        return memory_id

    except Exception as e:
        error_msg = (
            f"Failed to create memory '{title}': {str(e)}. "
            "Please check the template ID and try again."
        )
        logger.error(
            f"Agent {ctx.deps.agent_id} error creating memory: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e


async def memory_update_sections(
    ctx: RunContext[AgentDeps],
    memory_id: int,
    sections: list[dict[str, Any]],
) -> bool:
    """
    Batch update multiple sections in a memory.

    Updates one or more sections in an active memory. Each section update
    specifies the action (replace or insert) and content.

    Args:
        ctx: Run context containing agent dependencies
        memory_id: ID of the memory to update
        sections: List of section updates, each with:
            - section_id (str): ID of the section
            - new_content (str): Content to set or insert
            - action (str): 'replace' (default) or 'insert'
            - old_content (str, optional): Pattern to find before action

    Returns:
        True if update was successful

    Raises:
        ModelRetry: If update fails

    Example:
        Agent can update memory sections:
        "Update the progress section to say 'Phase 2 complete', and add new notes"
    """
    try:
        agent_mem = ctx.deps._agent_mem
        if not agent_mem:
            raise ModelRetry(
                "Memory service is not available. "
                "Please ensure the agent is properly configured with memory support."
            )

        agent_id = str(ctx.deps.agent_id)
        logger.debug(f"Agent {agent_id} updating memory {memory_id} sections")

        # Validate sections format
        if not isinstance(sections, list) or len(sections) == 0:
            raise ValueError("sections must be a non-empty list")

        for section in sections:
            if "section_id" not in section or "new_content" not in section:
                raise ValueError("Each section must have 'section_id' and 'new_content'")

        # Call agent-reminiscence API
        success = await agent_mem.update_memory_sections(
            external_id=agent_id,
            memory_id=memory_id,
            sections=sections,
        )

        logger.info(f"Agent {agent_id} updated {len(sections)} sections in memory {memory_id}")

        return success

    except (ValueError, KeyError) as e:
        error_msg = f"Invalid section format: {str(e)}"
        logger.error(f"Agent {ctx.deps.agent_id} format error: {e}")
        raise ModelRetry(error_msg) from e

    except Exception as e:
        error_msg = (
            f"Failed to update memory sections: {str(e)}. "
            "Please verify the memory ID and section format."
        )
        logger.error(
            f"Agent {ctx.deps.agent_id} error updating memory: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e


async def memory_search(
    ctx: RunContext[AgentDeps],
    query: str,
    limit: int = 10,
    synthesis: bool = True,
) -> dict[str, Any]:
    """
    Search across memory tiers with optional AI synthesis.

    Performs intelligent search across active, short-term, and long-term
    memories using vector similarity and BM25. Can generate AI-synthesized
    summary of results.

    Args:
        ctx: Run context containing agent dependencies
        query: Natural language search query
        limit: Maximum number of results to return per tier (default: 10)
        synthesis: Whether to generate AI-synthesized summary (default: True)

    Returns:
        Dictionary with search results and optional summary:
        {
            'active': [...],
            'shortterm': [...],
            'longterm': [...],
            'summary': '...' (if synthesis=True)
        }

    Raises:
        ModelRetry: If search fails

    Example:
        Agent can search for relevant memories:
        "Search my memories for information about authentication tokens"
    """
    try:
        agent_mem = ctx.deps._agent_mem
        if not agent_mem:
            raise ModelRetry(
                "Memory service is not available. "
                "Please ensure the agent is properly configured with memory support."
            )

        agent_id = str(ctx.deps.agent_id)
        logger.debug(f"Agent {agent_id} searching memories with query: {query[:50]}...")

        # Call agent-reminiscence API
        results = await agent_mem.search_memories(
            external_id=agent_id,
            query=query,
            limit=limit,
            synthesis=synthesis,
        )

        result_count = sum(
            len(results.get(tier, [])) for tier in ["active", "shortterm", "longterm"]
        )
        logger.info(f"Agent {agent_id} found {result_count} memory results")

        return results

    except Exception as e:
        error_msg = (
            f"Failed to search memories: {str(e)}. " "Please try a different query or try again."
        )
        logger.error(
            f"Agent {ctx.deps.agent_id} error searching memories: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e
