"""
Example: Agent searching and retrieving technical documentation.

This example demonstrates how agents can use documentation tools to:
- Find documents by name, version, or semantic search
- Search documentation with hybrid vector + BM25 search
- Use found documentation to support reasoning
- Provide citations and references in responses

This is useful for:
- Technical support agents
- Documentation assistants
- Research and analysis
- Knowledge-based question answering
"""

import asyncio


async def main() -> None:
    """Run the documentation search example."""
    print("=" * 70)
    print("Agent Manager v0.2 Example: Documentation Search")
    print("=" * 70)
    print()

    # Initialize agent manager with real service connections
    # (Unused in this example - shown for context of real usage)

    # For this example, we'll use a demo agent ID (shown for context)
    print("📚 Example: Using Agent to Search Documentation")
    print("-" * 70)
    print()

    # Example 1: Find documentation
    print("1️⃣ Find specific documentation by name or version")
    print()
    print("   Agent can locate documentation sources programmatically")
    print()
    print("   Simulated prompt:")
    print("   > 'Find the pydantic-ai documentation'")
    print()
    print("   Expected agent behavior:")
    print("   ✓ Call documentation_find tool")
    print("   ✓ Search query: 'pydantic-ai'")
    print("   ✓ Returns list of matching documents with metadata")
    print("   ✓ Can filter by version if specified")
    print()

    # Example 2: Hybrid search documentation
    print("2️⃣ Hybrid search with vector + BM25")
    print()
    print("   Agent searches across documentation using semantic similarity")
    print()
    print("   Simulated prompt:")
    print("   > 'How do I create tools in pydantic-ai?'")
    print()
    print("   Expected agent behavior:")
    print("   ✓ Call documentation_search tool")
    print("   ✓ Hybrid search: vector similarity + keyword matching")
    print("   ✓ Results ranked by relevance score")
    print("   ✓ Returns relevant documentation chunks")
    print("   ✓ Agent uses results to answer question with citations")
    print()

    # Example 3: Multi-step research
    print("3️⃣ Multi-step research with progressive refinement")
    print()
    print("   Agent searches, learns, then asks follow-up questions")
    print()
    print("   Conversation flow:")
    print("   Step 1: Search for 'agent architecture concepts'")
    print("   Step 2: Review results, identify knowledge gaps")
    print("   Step 3: Search for specific topics from results")
    print("   Step 4: Synthesize findings into comprehensive answer")
    print()
    print("   Key benefits:")
    print("   ✓ Iterative refinement of search results")
    print("   ✓ Agent identifies relevant follow-up questions")
    print("   ✓ Comprehensive answers with proper citations")
    print()

    # Example 4: Documentation with relevance scoring
    print("4️⃣ Understand search relevance and quality")
    print()
    print("   Each search result includes relevance scoring")
    print()
    print("   Search result format:")
    print("   {")
    print("       'document_name': 'pydantic-ai-docs',")
    print("       'chunk_id': 'section_3_1',")
    print("       'content': 'Tool documentation...',")
    print("       'vector_score': 0.92,     # semantic similarity")
    print("       'bm25_score': 0.87,       # keyword matching")
    print("       'relevance': 0.89,        # combined score")
    print("       'metadata': {'version': '1.0.1', 'language': 'en'}")
    print("   }")
    print()

    print("=" * 70)
    print("Documentation Tools Available:")
    print("=" * 70)
    print()
    print("1. documentation_find(query: str, limit: int = 10)")
    print("   Find documents by name, version, or description")
    print("   Parameters:")
    print("   - query: Search term for document names or versions")
    print("   - limit: Maximum results to return")
    print("   Returns: List of DocumentInfo with metadata")
    print()
    print("2. documentation_search(query: str, limit: int = 10,")
    print("                        document_id: Optional[int] = None,")
    print("                        vector_weight: float = 0.5,")
    print("                        bm25_weight: float = 0.5)")
    print("   Hybrid search across documentation content")
    print("   Parameters:")
    print("   - query: Search query (semantic + keyword)")
    print("   - limit: Maximum results to return")
    print("   - document_id: Search within specific document (optional)")
    print("   - vector_weight: Weight for vector similarity (0-1)")
    print("   - bm25_weight: Weight for BM25 keyword matching (0-1)")
    print("   Returns: List of SearchResult with relevance scores")
    print()

    print("=" * 70)
    print("Search Quality Tips:")
    print("=" * 70)
    print()
    print("✓ Vector Weight (semantic similarity)")
    print("  - Use high (0.7+) for conceptual searches")
    print("  - Examples: 'how to use tools', 'agent architecture'")
    print()
    print("✓ BM25 Weight (keyword matching)")
    print("  - Use high (0.7+) for specific term searches")
    print("  - Examples: 'Tool class', 'RunContext'")
    print()
    print("✓ Balanced Search")
    print("  - Use 0.5/0.5 for general searches")
    print("  - Balances concept matching with exact terms")
    print()

    print("=" * 70)
    print("Use Cases:")
    print("=" * 70)
    print()
    print("✓ Technical Support")
    print("  - Answer customer questions with documentation")
    print("  - Provide citations and references")
    print("  - Find solutions to common problems")
    print()
    print("✓ Code Assistant")
    print("  - Explain API usage with examples from docs")
    print("  - Guide developers through documentation")
    print("  - Answer 'How do I...' questions")
    print()
    print("✓ Research & Learning")
    print("  - Gather information from multiple sources")
    print("  - Compare approaches and alternatives")
    print("  - Build comprehensive understanding")
    print()
    print("✓ Knowledge Base Q&A")
    print("  - Answer frequently asked questions")
    print("  - Reduce support burden with self-service")
    print("  - Keep answers up-to-date with documentation")
    print()

    print("=" * 70)
    print("Setting Up Documentation Sources:")
    print("=" * 70)
    print()
    print("1. Prepare documentation files")
    print("   - Markdown, HTML, or PDF documents")
    print("   - Organized by version/language")
    print()
    print("2. Index with context-bridge")
    print("   - Generate embeddings with Ollama")
    print("   - Index content for BM25 search")
    print("   - Store in PostgreSQL")
    print()
    print("3. Query via documentation_find/search tools")
    print("   - Agent searches automatically")
    print("   - Results ranked by relevance")
    print("   - Use in prompts and responses")
    print()

    print("=" * 70)
    print("To run this with a real agent:")
    print("=" * 70)
    print()
    print("1. Ensure documentation is indexed in context-bridge")
    print("2. Update demo_agent_id with a real agent UUID")
    print("3. Call agent_manager.run() with documentation queries")
    print()
    print("Example usage:")
    print()
    print("  result, messages = await agent_manager.run(")
    print("      agent_id=real_agent_id,")
    print("      user_prompt='Search the docs for how to create tools'")
    print("  )")
    print()

    print("=" * 70)
    print("Example complete! Ready for real execution.")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
