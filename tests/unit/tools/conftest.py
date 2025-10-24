"""Test fixtures and utilities for tool testing."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from agent_manager.core.deps_models import AgentDeps


@pytest.fixture
def mock_agent_mem():
    """Mock AgentMem service."""
    mock = AsyncMock()
    mock.get_active_memories = AsyncMock(return_value=[])
    mock.create_active_memory = AsyncMock(return_value=1)
    mock.update_memory_sections = AsyncMock(return_value=True)
    mock.search_memories = AsyncMock(
        return_value={"active": [], "shortterm": [], "longterm": [], "summary": "No memories found"}
    )
    return mock


@pytest.fixture
def mock_context_bridge():
    """Mock ContextBridge service."""
    mock = AsyncMock()
    mock.find_documents = AsyncMock(return_value=[])
    mock.search_content = AsyncMock(return_value=[])
    return mock


@pytest.fixture
def mock_doc_vault():
    """Mock DocVaultSDK service."""
    mock = AsyncMock()
    mock.upload = AsyncMock(
        return_value={
            "document_id": str(uuid4()),
            "version": 1,
            "url": "http://vault/doc/1",
            "created_at": "2025-10-24T00:00:00Z",
        }
    )
    mock.download = AsyncMock(
        return_value={
            "content": b"document content",
            "name": "test.pdf",
            "document_type": "document",
            "version": 1,
            "created_at": "2025-10-24T00:00:00Z",
        }
    )
    mock.delete = AsyncMock(return_value=True)
    return mock


@pytest.fixture
def agent_deps(mock_agent_mem, mock_context_bridge, mock_doc_vault):
    """Create AgentDeps with mocked services."""
    deps = AgentDeps(
        agent_id=uuid4(),
        org="test_org",
        _dependency_repository=None,
        _agent_mem=mock_agent_mem,
        _context_bridge=mock_context_bridge,
        _doc_vault=mock_doc_vault,
    )
    return deps
