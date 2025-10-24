"""Unit tests for document tools."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from pydantic_ai import RunContext, ModelRetry

from agent_manager.tools.documents import (
    document_upload,
    document_download,
    document_delete,
)
from agent_manager.core.deps_models import AgentDeps


@pytest.mark.asyncio
async def test_document_upload_success(agent_deps):
    """Test successful document upload."""
    expected_response = {
        "document_id": str(uuid4()),
        "version": 1,
        "url": "http://vault/docs/123",
        "created_at": "2025-10-24T00:00:00Z",
        "metadata": {}
    }
    agent_deps._doc_vault.upload.return_value = expected_response

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await document_upload(
        ctx,
        file_path="/path/to/report.pdf",
        name="Q4 Report"
    )

    assert result == expected_response
    agent_deps._doc_vault.upload.assert_called_once()


@pytest.mark.asyncio
async def test_document_upload_with_metadata(agent_deps):
    """Test document upload with metadata."""
    expected_response = {"document_id": "123", "version": 1}
    agent_deps._doc_vault.upload.return_value = expected_response

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    metadata = {"category": "financial", "quarter": "Q4"}
    result = await document_upload(
        ctx,
        file_path="/path/to/report.pdf",
        name="Q4 Report",
        document_type="report",
        metadata=metadata
    )

    assert result == expected_response
    call_args = agent_deps._doc_vault.upload.call_args
    assert call_args.kwargs["metadata"] == metadata


@pytest.mark.asyncio
async def test_document_upload_file_not_found(agent_deps):
    """Test error when file not found."""
    agent_deps._doc_vault.upload.side_effect = FileNotFoundError()

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await document_upload(ctx, file_path="/missing/file.pdf", name="Missing")

    assert "file" in str(exc_info.value).lower() or "not found" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_document_upload_service_unavailable(agent_deps):
    """Test error when service unavailable."""
    agent_deps._doc_vault = None

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await document_upload(ctx, file_path="/path/doc.pdf", name="Doc")

    assert "not available" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_document_download_success(agent_deps):
    """Test successful document download."""
    expected_response = {
        "content": b"PDF content here",
        "name": "report.pdf",
        "document_type": "report",
        "version": 1,
        "created_at": "2025-10-24T00:00:00Z"
    }
    agent_deps._doc_vault.download.return_value = expected_response

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await document_download(ctx, document_id="doc-123")

    assert result == expected_response
    agent_deps._doc_vault.download.assert_called_once()


@pytest.mark.asyncio
async def test_document_download_specific_version(agent_deps):
    """Test document download of specific version."""
    expected_response = {"content": b"content", "version": 2}
    agent_deps._doc_vault.download.return_value = expected_response

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await document_download(ctx, document_id="doc-123", version=2)

    assert result == expected_response
    call_args = agent_deps._doc_vault.download.call_args
    assert call_args.kwargs["version"] == 2


@pytest.mark.asyncio
async def test_document_download_not_found(agent_deps):
    """Test error when document not found."""
    agent_deps._doc_vault.download.side_effect = Exception("Document not found")

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await document_download(ctx, document_id="missing-123")

    assert "failed" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_document_delete_success(agent_deps):
    """Test successful document deletion."""
    agent_deps._doc_vault.delete.return_value = True

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    result = await document_delete(ctx, document_id="doc-123")

    assert result is True
    agent_deps._doc_vault.delete.assert_called_once()


@pytest.mark.asyncio
async def test_document_delete_permission_denied(agent_deps):
    """Test error when permission denied."""
    agent_deps._doc_vault.delete.side_effect = PermissionError()

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await document_delete(ctx, document_id="doc-123")

    assert "permission" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_document_delete_service_error(agent_deps):
    """Test error handling on service failure."""
    agent_deps._doc_vault.delete.side_effect = Exception("Service error")

    ctx = MagicMock(spec=RunContext)
    ctx.deps = agent_deps

    with pytest.raises(ModelRetry) as exc_info:
        await document_delete(ctx, document_id="doc-123")

    assert "failed" in str(exc_info.value).lower()
