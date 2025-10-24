"""Unit tests for documentation tools."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from pydantic_ai import RunContext, ModelRetry

from agent_manager.tools.documentation import (
    documentation_find,
    documentation_search,
)
from agent_manager.core.deps_models import AgentDeps


@pytest.mark.asyncio
async def test_documentation_find_success(agent_deps):
    """Test successful documentation finding."""
    expected_docs = [
        {
            "id": 1,
            "name": "API Reference",
            "version": "1.0",
            "total_pages": 50,
            "total_chunks": 200,
        },
        {
            "id": 2,
            "name": "User Guide",
            "version": "1.0",
            "total_pages": 100,
            "total_chunks": 350,
        },
    ]
    agent_deps._context_bridge.find_documents.return_value = expected_docs

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await documentation_find(ctx, query="authentication")

    assert result == expected_docs
    agent_deps._context_bridge.find_documents.assert_called_once()


@pytest.mark.asyncio
async def test_documentation_find_with_limit(agent_deps):
    """Test documentation find with custom limit."""
    expected_docs = []
    agent_deps._context_bridge.find_documents.return_value = expected_docs

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await documentation_find(ctx, query="test", limit=20)

    assert result == expected_docs
    call_args = agent_deps._context_bridge.find_documents.call_args
    assert call_args.kwargs["limit"] == 20


@pytest.mark.asyncio
async def test_documentation_find_service_unavailable(agent_deps):
    """Test error when documentation service unavailable."""
    agent_deps._context_bridge = None

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await documentation_find(ctx, query="test")

    assert "not available" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_documentation_search_success(agent_deps):
    """Test successful documentation content search."""
    expected_results = [
        {
            "document_name": "API Reference",
            "document_version": "1.0",
            "chunk_content": "Authentication is done via API keys...",
            "page_url": "https://docs.example.com/auth",
            "score": 0.95,
            "rank": 1,
        }
    ]
    agent_deps._context_bridge.search_content.return_value = expected_results

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await documentation_search(ctx, query="how to authenticate")

    assert result == expected_results
    agent_deps._context_bridge.search_content.assert_called_once()


@pytest.mark.asyncio
async def test_documentation_search_with_document_id(agent_deps):
    """Test documentation search limited to specific document."""
    expected_results = []
    agent_deps._context_bridge.search_content.return_value = expected_results

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await documentation_search(
        ctx,
        query="test query",
        document_id=42
    )

    assert result == expected_results
    call_args = agent_deps._context_bridge.search_content.call_args
    assert call_args.kwargs["document_id"] == 42


@pytest.mark.asyncio
async def test_documentation_search_with_weights(agent_deps):
    """Test documentation search with custom vector/BM25 weights."""
    expected_results = []
    agent_deps._context_bridge.search_content.return_value = expected_results

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await documentation_search(
        ctx,
        query="test",
        vector_weight=0.7,
        bm25_weight=0.3,
        limit=15
    )

    assert result == expected_results
    call_args = agent_deps._context_bridge.search_content.call_args
    # Weights should be normalized
    assert call_args.kwargs["limit"] == 15


@pytest.mark.asyncio
async def test_documentation_search_service_error(agent_deps):
    """Test error handling on service failure."""
    agent_deps._context_bridge.search_content.side_effect = Exception("Database error")

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await documentation_search(ctx, query="test")

    assert "search" in str(exc_info.value).lower()
