"""
Document management tools for agents using docvault-sdk package.

Provides agents with the ability to upload, download, and delete documents
with version control and access management.
"""

import logging
from typing import Any, Optional

from pydantic_ai import RunContext, ModelRetry

from agent_manager.core.deps_models import AgentDeps

logger = logging.getLogger(__name__)


async def document_upload(
    ctx: RunContext[AgentDeps],
    file_path: str,
    name: str,
    document_type: str = "document",
    metadata: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Upload a document to the document vault.

    Uploads a file from the local filesystem to the document management vault
    with automatic versioning and metadata storage.

    Args:
        ctx: Run context containing agent dependencies
        file_path: Path to the file to upload
        name: Document name/title in the vault
        document_type: Type/category of document (default: 'document')
        metadata: Optional metadata dictionary to store with document

    Returns:
        Document info dictionary with:
        - document_id: UUID of uploaded document
        - version: Version number
        - url: Access URL
        - created_at: Upload timestamp
        - metadata: Stored metadata

    Raises:
        ModelRetry: If upload fails or service unavailable

    Example:
        Agent can upload documents:
        "Upload the report.pdf with name 'Q4 Financial Report'"
        "Save this analysis as a document"
    """
    try:
        doc_vault = ctx.deps._doc_vault
        if not doc_vault:
            raise ModelRetry(
                "Document vault service is not available. "
                "Please ensure the agent is properly configured with document support."
            )

        agent_id = ctx.deps.agent_id
        org = ctx.deps.org
        logger.debug(f"Agent {agent_id} uploading document: {name} from {file_path}")

        # Call docvault-sdk API
        document = await doc_vault.upload(
            file_path=file_path,
            name=name,
            document_type=document_type,
            organization_id=org,
            agent_id=str(agent_id),
            metadata=metadata or {},
        )

        logger.info(
            f"Agent {agent_id} uploaded document '{name}' " f"(ID: {document.get('document_id')})"
        )

        return document

    except FileNotFoundError as e:
        error_msg = f"File not found at path: {file_path}"
        logger.error(f"Agent {agent_id} file error: {e}")
        raise ModelRetry(error_msg) from e

    except Exception as e:
        error_msg = (
            f"Failed to upload document '{name}': {str(e)}. "
            "Please verify the file exists and try again."
        )
        logger.error(
            f"Agent {agent_id} error uploading document: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e


async def document_download(
    ctx: RunContext[AgentDeps],
    document_id: str,
    version: Optional[int] = None,
) -> dict[str, Any]:
    """
    Download or retrieve a document from the vault.

    Downloads a document (or specific version) from the vault, returning
    the content and metadata.

    Args:
        ctx: Run context containing agent dependencies
        document_id: UUID of the document to download
        version: Optional specific version number (default: latest)

    Returns:
        Dictionary with:
        - content: File content (bytes)
        - name: Document name
        - document_type: Document type
        - version: Version number
        - created_at: Creation timestamp
        - metadata: Document metadata

    Raises:
        ModelRetry: If download fails or document not found

    Example:
        Agent can retrieve documents:
        "Download the document with ID abc-123"
        "Get me version 2 of the report"
    """
    try:
        doc_vault = ctx.deps._doc_vault
        if not doc_vault:
            raise ModelRetry(
                "Document vault service is not available. "
                "Please ensure the agent is properly configured with document support."
            )

        agent_id = ctx.deps.agent_id
        org = ctx.deps.org
        version_str = f" (version {version})" if version else " (latest)"
        logger.debug(f"Agent {agent_id} downloading document {document_id}{version_str}")

        # Call docvault-sdk API
        document = await doc_vault.download(
            document_id=document_id,
            version=version,
            organization_id=org,
            agent_id=str(agent_id),
        )

        logger.info(f"Agent {agent_id} downloaded document {document_id}{version_str}")

        return document

    except Exception as e:
        error_msg = (
            f"Failed to download document {document_id}: {str(e)}. "
            "Please verify the document ID and try again."
        )
        logger.error(
            f"Agent {agent_id} error downloading document: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e


async def document_delete(
    ctx: RunContext[AgentDeps],
    document_id: str,
) -> bool:
    """
    Delete a document from the vault.

    Permanently deletes a document from the vault. Requires appropriate
    permissions. The delete includes all versions of the document.

    Args:
        ctx: Run context containing agent dependencies
        document_id: UUID of the document to delete

    Returns:
        True if deletion was successful

    Raises:
        ModelRetry: If deletion fails or permission denied

    Example:
        Agent can delete documents:
        "Delete the document with ID abc-123"
        "Remove the old report"
    """
    try:
        doc_vault = ctx.deps._doc_vault
        if not doc_vault:
            raise ModelRetry(
                "Document vault service is not available. "
                "Please ensure the agent is properly configured with document support."
            )

        agent_id = ctx.deps.agent_id
        org = ctx.deps.org
        logger.debug(f"Agent {agent_id} deleting document {document_id}")

        # Call docvault-sdk API
        success = await doc_vault.delete(
            document_id=document_id,
            organization_id=org,
            agent_id=str(agent_id),
        )

        logger.info(f"Agent {agent_id} deleted document {document_id}")

        return success

    except PermissionError as e:
        error_msg = f"Permission denied: You don't have permission to delete document {document_id}"
        logger.warning(f"Agent {agent_id} permission error: {e}")
        raise ModelRetry(error_msg) from e

    except Exception as e:
        error_msg = (
            f"Failed to delete document {document_id}: {str(e)}. "
            "Please verify the document ID and try again."
        )
        logger.error(
            f"Agent {agent_id} error deleting document: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e
