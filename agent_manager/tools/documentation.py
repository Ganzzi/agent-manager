"""
Documentation search tools for agents using context-bridge package.

Provides agents with the ability to search technical documentation using
hybrid vector + BM25 search and find specific documents.
"""

import logging
from typing import Any, Optional

from pydantic_ai import RunContext, ModelRetry

from agent_manager.core.deps_models import AgentDeps

logger = logging.getLogger(__name__)


async def documentation_find(
    ctx: RunContext[AgentDeps],
    query: str,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """
    Find documentation by name, version, or query.

    Searches through available documentation sources to locate specific
    documents or browse all available documentation.

    Args:
        ctx: Run context containing agent dependencies
        query: Search query for document names or descriptions
        limit: Maximum number of results to return (default: 10, max: 100)

    Returns:
        List of document information objects containing:
        - id, name, version, description, source_url
        - total_pages, total_chunks, created_at

    Raises:
        ModelRetry: If search fails or service unavailable

    Example:
        Agent can search for documentation:
        "Find documentation about authentication"
        "What documentation do we have about database setup?"
    """
    try:
        context_bridge = ctx.deps._context_bridge
        if not context_bridge:
            raise ModelRetry(
                "Documentation service is not available. "
                "Please ensure the agent is properly configured with documentation support."
            )

        agent_id = ctx.deps.agent_id
        logger.debug(f"Agent {agent_id} finding documents matching: {query}")

        # Validate limit
        if limit < 1 or limit > 100:
            limit = max(1, min(limit, 100))

        # Call context-bridge API
        documents = await context_bridge.find_documents(query=query, limit=limit)

        logger.info(f"Agent {agent_id} found {len(documents)} documents matching query")

        return documents

    except Exception as e:
        error_msg = (
            f"Failed to find documentation: {str(e)}. " "Please try a different query or try again."
        )
        logger.error(
            f"Agent {agent_id} error finding documents: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e


async def documentation_search(
    ctx: RunContext[AgentDeps],
    query: str,
    document_id: Optional[int] = None,
    limit: int = 10,
    vector_weight: float = 0.5,
    bm25_weight: float = 0.5,
) -> list[dict[str, Any]]:
    """
    Search documentation content with hybrid vector + BM25 search.

    Performs intelligent search across all processed documentation content
    using a combination of vector similarity and BM25 text matching.

    Args:
        ctx: Run context containing agent dependencies
        query: Search query for documentation content
        document_id: Optional document ID to limit search to specific document
        limit: Maximum number of results to return (default: 10, max: 50)
        vector_weight: Weight for vector similarity search (0-1, default: 0.5)
        bm25_weight: Weight for BM25 text matching (0-1, default: 0.5)

    Returns:
        List of search results with:
        - document_name, document_version
        - chunk_content, page_url
        - score (relevance), rank

    Raises:
        ModelRetry: If search fails or service unavailable

    Example:
        Agent can search documentation content:
        "Search the API documentation for information about authentication endpoints"
        "Find examples of error handling in the Python documentation"
    """
    try:
        context_bridge = ctx.deps._context_bridge
        if not context_bridge:
            raise ModelRetry(
                "Documentation service is not available. "
                "Please ensure the agent is properly configured with documentation support."
            )

        agent_id = ctx.deps.agent_id
        logger.debug(f"Agent {agent_id} searching documentation content: {query[:50]}...")

        # Validate parameters
        if limit < 1 or limit > 50:
            limit = max(1, min(limit, 50))

        if not (0 <= vector_weight <= 1):
            vector_weight = 0.5
        if not (0 <= bm25_weight <= 1):
            bm25_weight = 0.5

        # Normalize weights
        total_weight = vector_weight + bm25_weight
        if total_weight > 0:
            vector_weight = vector_weight / total_weight
            bm25_weight = bm25_weight / total_weight

        # Call context-bridge API
        results = await context_bridge.search_content(
            query=query,
            document_id=document_id,
            limit=limit,
            vector_weight=vector_weight,
            bm25_weight=bm25_weight,
        )

        logger.info(f"Agent {agent_id} found {len(results)} documentation results")

        return results

    except Exception as e:
        error_msg = (
            f"Failed to search documentation: {str(e)}. "
            "Please try a different query or try again."
        )
        logger.error(
            f"Agent {agent_id} error searching documentation: {e}",
            exc_info=True,
        )
        raise ModelRetry(error_msg) from e
