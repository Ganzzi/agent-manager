"""
Example: Agent using memories for task tracking and context management.

This example demonstrates how agents can use the memory tools to:
- Create and update memories for long-running tasks
- Search for relevant memories to provide context
- Track task progress across multiple conversations
- Maintain structured knowledge bases

This is useful for:
- Multi-turn conversations where context matters
- Task tracking and status management
- Knowledge base building
- Context-aware reasoning across multiple agent runs
"""

import asyncio


async def main() -> None:
    """Run the memory workflow example."""
    print("=" * 70)
    print("Agent Manager v0.2 Example: Memory Workflow")
    print("=" * 70)
    print()

    # Initialize agent manager with real service connections
    # (Unused in this example - shown for context of real usage)

    # For this example, we'll use a demo agent ID (shown for context)
    print("📝 Example: Using Agent Memory for Task Tracking")
    print("-" * 70)
    print()

    # Example 1: Create a memory for a task
    print("1️⃣ Create a memory for tracking a research project")
    print()
    print("   Agent will create a memory with template for 'Research Project'")
    print("   Memory includes sections for: goals, progress, findings, blockers")
    print()
    print("   Simulated prompt:")
    print("   > 'Create a memory to track my research on AI agents'")
    print()
    print("   Expected agent behavior:")
    print("   ✓ Call memory_create tool")
    print("   ✓ Set title = 'Research Project: AI Agents'")
    print("   ✓ Add sections: goals, progress, findings, blockers")
    print()

    # Example 2: Update memory with progress
    print("2️⃣ Update memory with research progress")
    print()
    print("   Agent will update memory sections with new information")
    print()
    print("   Simulated prompt:")
    print("   > 'I've completed reading 5 papers on agent architectures.'")
    print("   > 'Add this to my research memory under findings.'")
    print()
    print("   Expected agent behavior:")
    print("   ✓ Call memory_update_sections tool")
    print("   ✓ Update findings section with research results")
    print("   ✓ Update progress with completion status")
    print()

    # Example 3: Search memories for context
    print("3️⃣ Search memories to provide context")
    print()
    print("   Agent will search for relevant memories before reasoning")
    print()
    print("   Simulated prompt:")
    print("   > 'What were the key findings from my AI agents research?'")
    print()
    print("   Expected agent behavior:")
    print("   ✓ Call memory_search tool")
    print("   ✓ Search query: 'findings from research'")
    print("   ✓ AI synthesizes results into coherent response")
    print("   ✓ Returns relevant findings from memory")
    print()

    # Example 4: Multi-turn with persistent context
    print("4️⃣ Multi-turn conversation with persistent context")
    print()
    print("   Agent maintains context across multiple messages using memory")
    print()
    print("   Conversation flow:")
    print("   Turn 1: Create memory for project")
    print("   Turn 2: Add initial findings")
    print("   Turn 3: Ask questions about findings (searches memory)")
    print("   Turn 4: Update progress based on analysis")
    print("   Turn 5: Export complete research summary")
    print()
    print("   Key benefits:")
    print("   ✓ Context preserved across runs")
    print("   ✓ Structured knowledge organization")
    print("   ✓ AI-synthesized summaries on demand")
    print("   ✓ Easy to search and retrieve information")
    print()

    print("=" * 70)
    print("Memory Tools Available:")
    print("=" * 70)
    print()
    print("1. memory_get_active(agent_id: str) -> List[MemoryInfo]")
    print("   Get all active memories for an agent")
    print()
    print("2. memory_create(agent_id: str, title: str, template_content: dict)")
    print("   Create a new active memory with a template")
    print()
    print("3. memory_update_sections(agent_id: str, memory_id: int, sections: list)")
    print("   Update multiple sections of a memory in one call")
    print()
    print("4. memory_search(agent_id: str, query: str, limit: int = 10)")
    print("   Search memories with AI-synthesized results")
    print()

    print("=" * 70)
    print("Use Cases:")
    print("=" * 70)
    print()
    print("✓ Project Management")
    print("  - Track goals, milestones, and blockers")
    print("  - Update progress as tasks complete")
    print("  - Query status and blockers")
    print()
    print("✓ Research & Learning")
    print("  - Store research findings as you discover them")
    print("  - Organize by topic or date")
    print("  - Retrieve relevant papers on demand")
    print()
    print("✓ Multi-Agent Coordination")
    print("  - Agents share context via memories")
    print("  - Search for relevant information from other agents")
    print("  - Maintain shared knowledge bases")
    print()
    print("✓ Debugging & Analysis")
    print("  - Store error logs and solutions")
    print("  - Search for similar issues")
    print("  - Build knowledge base of fixes")
    print()

    print("=" * 70)
    print("To run this with a real agent:")
    print("=" * 70)
    print()
    print("1. Update demo_agent_id with a real agent UUID from database")
    print("2. Ensure all v0.2 services are running (docker-compose up -d)")
    print("3. Call agent_manager.run() with prompts that use memory tools")
    print()
    print("Example usage:")
    print()
    print("  result, messages = await agent_manager.run(")
    print("      agent_id=real_agent_id,")
    print("      user_prompt='Create a memory for tracking my tasks'")
    print("  )")
    print()

    print("=" * 70)
    print("Example complete! Ready for real execution.")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
