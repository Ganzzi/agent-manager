"""Unit tests for memory tools."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from pydantic_ai import RunContext, ModelRetry

from agent_manager.tools.memory import (
    memory_get_active,
    memory_create,
    memory_update_sections,
    memory_search,
)
from agent_manager.core.deps_models import AgentDeps


@pytest.mark.asyncio
async def test_memory_get_active_success(agent_deps):
    """Test successful retrieval of active memories."""
    expected_memories = [
        {"id": 1, "title": "Task Memory", "sections": []},
        {"id": 2, "title": "Project Memory", "sections": []},
    ]
    agent_deps._agent_mem.get_active_memories.return_value = expected_memories

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await memory_get_active(ctx)

    assert result == expected_memories
    agent_deps._agent_mem.get_active_memories.assert_called_once()


@pytest.mark.asyncio
async def test_memory_get_active_service_unavailable(agent_deps):
    """Test error when memory service is unavailable."""
    agent_deps._agent_mem = None

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await memory_get_active(ctx)

    assert "not available" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_memory_create_success(agent_deps):
    """Test successful memory creation."""
    agent_deps._agent_mem.create_active_memory.return_value = 42

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await memory_create(
        ctx,
        title="New Task Memory",
        template_id="task_memory_v1"
    )

    assert result == 42
    agent_deps._agent_mem.create_active_memory.assert_called_once()


@pytest.mark.asyncio
async def test_memory_create_with_initial_sections(agent_deps):
    """Test memory creation with initial sections."""
    agent_deps._agent_mem.create_active_memory.return_value = 42

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    initial_sections = {"current_task": "Start project"}

    result = await memory_create(
        ctx,
        title="New Task Memory",
        template_id="task_memory_v1",
        initial_sections=initial_sections
    )

    assert result == 42
    call_args = agent_deps._agent_mem.create_active_memory.call_args
    assert call_args.kwargs["initial_sections"] == initial_sections


@pytest.mark.asyncio
async def test_memory_update_sections_success(agent_deps):
    """Test successful memory section update."""
    agent_deps._agent_mem.update_memory_sections.return_value = True

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    sections = [
        {"section_id": "current_task", "new_content": "Updated task", "action": "replace"}
    ]

    result = await memory_update_sections(ctx, memory_id=1, sections=sections)

    assert result is True
    agent_deps._agent_mem.update_memory_sections.assert_called_once()


@pytest.mark.asyncio
async def test_memory_update_sections_invalid_format(agent_deps):
    """Test error on invalid section format."""
    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    # Missing required fields
    invalid_sections = [{"section_id": "current_task"}]  # missing new_content

    with pytest.raises(ModelRetry) as exc_info:
        await memory_update_sections(ctx, memory_id=1, sections=invalid_sections)

    assert "format" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_memory_search_success(agent_deps):
    """Test successful memory search."""
    expected_results = {
        "active": [{"memory_id": 1, "relevance": 0.95}],
        "shortterm": [],
        "longterm": [],
        "summary": "Found 1 relevant memory"
    }
    agent_deps._agent_mem.search_memories.return_value = expected_results

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await memory_search(ctx, query="authentication tokens")

    assert result == expected_results
    agent_deps._agent_mem.search_memories.assert_called_once()


@pytest.mark.asyncio
async def test_memory_search_with_parameters(agent_deps):
    """Test memory search with custom parameters."""
    expected_results = {
        "active": [],
        "shortterm": [],
        "longterm": [],
        "summary": ""
    }
    agent_deps._agent_mem.search_memories.return_value = expected_results

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await memory_search(
        ctx,
        query="test query",
        limit=20,
        synthesis=False
    )

    assert result == expected_results
    call_args = agent_deps._agent_mem.search_memories.call_args
    assert call_args.kwargs["limit"] == 20
    assert call_args.kwargs["synthesis"] is False


@pytest.mark.asyncio
async def test_memory_search_service_error(agent_deps):
    """Test error handling on service failure."""
    agent_deps._agent_mem.search_memories.side_effect = Exception("Database error")

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await memory_search(ctx, query="test")

    assert "search" in str(exc_info.value).lower()
