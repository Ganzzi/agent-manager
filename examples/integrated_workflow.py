"""
Example: Agent using all v0.2 tools together in an integrated workflow.

This example demonstrates a comprehensive workflow that combines:
- Memory tools: Create and update memories for task tracking
- Documentation tools: Search reference materials
- Document tools: Upload analysis results
- LLM reasoning: Orchestrate all tools toward a goal

This is useful for:
- Complex multi-step workflows
- Research and analysis projects
- Report generation pipelines
- Knowledge synthesis tasks
"""

import asyncio


async def main() -> None:
    """Run the integrated workflow example."""
    print("=" * 80)
    print("Agent Manager v0.2 Example: Integrated Workflow")
    print("=" * 80)
    print()

    # Initialize agent manager with real service connections
    # (Unused in this example - shown for context of real usage)

    # For this example, we'll use a demo agent ID (shown for context)
    print("🚀 Example: Complete Research and Report Workflow")
    print("-" * 80)
    print()

    # Scenario description
    print("SCENARIO: Research Project Execution")
    print()
    print("Goal: Execute a research project from start to finish")
    print("      using all v0.2 tools to manage context and results")
    print()

    # Workflow visualization
    print("=" * 80)
    print("WORKFLOW STEPS:")
    print("=" * 80)
    print()

    print("Step 1: Initialize Project Memory")
    print("-" * 80)
    print()
    print("  Agent prompt:")
    print("  > 'Start a research project on agent architecture patterns.'")
    print("  >  'Create a memory to track goals, progress, and findings.'")
    print()
    print("  Tools used:")
    print("  ✓ memory_create")
    print("    - Title: 'Research: Agent Architecture Patterns'")
    print("    - Sections: goals, progress, findings, blockers")
    print()
    print("  Result:")
    print("  - Memory created for project tracking")
    print("  - Structured template for organizing work")
    print("  - Ready for progress updates")
    print()

    print("Step 2: Search Documentation for Context")
    print("-" * 80)
    print()
    print("  Agent prompt:")
    print("  > 'Search documentation for agent architecture patterns.")
    print("  >  What are the key design patterns to study?'")
    print()
    print("  Tools used:")
    print("  ✓ documentation_find")
    print("    - Query: 'agent architecture'")
    print("    - Find relevant documentation sources")
    print()
    print("  ✓ documentation_search")
    print("    - Query: 'design patterns for agents'")
    print("    - Hybrid search (semantic + keyword)")
    print("    - Get ranked results with relevance scores")
    print()
    print("  Result:")
    print("  - Agent identifies key patterns to research")
    print("  - Collects relevant documentation chunks")
    print("  - Uses as foundation for analysis")
    print()

    print("Step 3: Update Memory with Initial Findings")
    print("-" * 80)
    print()
    print("  Agent prompt:")
    print("  > 'Based on the documentation, update my research memory")
    print("  >  with the key patterns I found.'")
    print()
    print("  Tools used:")
    print("  ✓ memory_update_sections")
    print("    - Update findings section with discovered patterns")
    print("    - Update goals with refined research direction")
    print("    - Update progress with initial analysis")
    print()
    print("  Result:")
    print("  - Memory captures key findings")
    print("  - Progress tracked for accountability")
    print("  - Foundation set for deep dive")
    print()

    print("Step 4: Generate Analysis Report")
    print("-" * 80)
    print()
    print("  Agent prompt:")
    print("  > 'Write a comprehensive analysis of agent patterns.")
    print("  >  Reference the documentation you found and current findings.'")
    print()
    print("  Tools used:")
    print("  ✓ memory_search")
    print("    - Query: 'agent architecture findings'")
    print("    - Retrieve all findings for synthesis")
    print()
    print("  ✓ Agent reasoning")
    print("    - Synthesize documentation + findings")
    print("    - Write comprehensive analysis")
    print("    - Generate report document")
    print()
    print("  Result:")
    print("  - Comprehensive analysis document created")
    print("  - References documentation sources")
    print("  - Ready for upload and sharing")
    print()

    print("Step 5: Upload Report to Document Vault")
    print("-" * 80)
    print()
    print("  Agent prompt:")
    print("  > 'Save the analysis report as final research output.'")
    print()
    print("  Tools used:")
    print("  ✓ document_upload")
    print("    - Upload analysis report")
    print("    - Name: 'Agent Architecture Research Report'")
    print("    - Type: pdf")
    print("    - Access: internal (team only)")
    print()
    print("  Result:")
    print("  - Report securely stored in vault")
    print("  - Versioned for change tracking")
    print("  - Available for team access")
    print("  - Audit trail recorded")
    print()

    print("Step 6: Finalize and Archive")
    print("-" * 80)
    print()
    print("  Agent prompt:")
    print("  > 'Update my research memory marking project complete.'")
    print()
    print("  Tools used:")
    print("  ✓ memory_update_sections")
    print("    - Update progress: 'Complete'")
    print("    - Add notes: 'Report uploaded and ready'")
    print("    - Record completion timestamp")
    print()
    print("  Result:")
    print("  - Project marked complete in memory")
    print("  - Full audit trail available")
    print("  - Ready for next phases")
    print()

    print("=" * 80)
    print("COMPLETE WORKFLOW MAP:")
    print("=" * 80)
    print()
    print(
        """
    ┌─────────────────────────┐
    │  Step 1: Create Memory  │
    │  memory_create()        │
    └────────────┬────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │  Step 2: Search Documentation   │
    │  documentation_find()           │
    │  documentation_search()         │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │  Step 3: Update Memory          │
    │  memory_update_sections()       │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │  Step 4: Generate Report        │
    │  memory_search()                │
    │  [Agent reasoning]              │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │  Step 5: Upload Report          │
    │  document_upload()              │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────┐
    │  Step 6: Archive & Complete     │
    │  memory_update_sections()       │
    └─────────────────────────────────┘
    """
    )

    print("=" * 80)
    print("DATA FLOW THROUGH SYSTEMS:")
    print("=" * 80)
    print()
    print(
        """
    Input Prompt
       │
       ▼
    ┌──────────────────────┐
    │   AgentManager       │ Orchestrates workflow
    │   & AgentProvider    │
    └──────────┬───────────┘
               │
    ┌──────────┴──────────────────────┐
    │                                  │
    ▼                                  ▼
    ┌─────────────────────┐    ┌──────────────────┐
    │  Memory Service     │    │ Documentation    │
    │  (Neo4j + PostgreSQL)  │    │ Service          │
    │  - Store memories   │    │ (Ollama +        │
    │  - Search with AI   │    │  PostgreSQL)     │
    └─────────────────────┘    │ - Find docs      │
                              │ - Hybrid search  │
                              └────────┬─────────┘
                                       │
                                       ▼
                              ┌──────────────────┐
                              │  Agent Reasoning │
                              │  Synthesize      │
                              │  Results         │
                              └────────┬─────────┘
                                       │
                                       ▼
                              ┌──────────────────┐
                              │ Document Service │
                              │ (MinIO + PostgreSQL)
                              │ - Upload results │
                              │ - Version track  │
                              └──────────────────┘
    """
    )

    print("=" * 80)
    print("KEY BENEFITS OF INTEGRATED WORKFLOW:")
    print("=" * 80)
    print()
    print("✓ Context Preservation")
    print("  - Memory maintains task context across steps")
    print("  - Agent can reference prior findings")
    print("  - No context loss between operations")
    print()
    print("✓ Knowledge Leverage")
    print("  - Search documentation for reference")
    print("  - Use findings in reasoning")
    print("  - Create knowledge synthesis")
    print()
    print("✓ Result Persistence")
    print("  - Store outputs securely")
    print("  - Version control for changes")
    print("  - Audit trail for compliance")
    print()
    print("✓ Scalability")
    print("  - Handle complex multi-step projects")
    print("  - Each tool specialized and optimized")
    print("  - Can extend with additional steps")
    print()
    print("✓ Transparency")
    print("  - Full audit trail of work")
    print("  - Versioned outputs")
    print("  - Structured memory of process")
    print()

    print("=" * 80)
    print("REAL-WORLD APPLICATIONS:")
    print("=" * 80)
    print()
    print("1. Research Project Management")
    print("   - Multi-week research initiatives")
    print("   - Search documentation for background")
    print("   - Track progress and findings")
    print("   - Generate research papers")
    print()
    print("2. Report Generation Pipeline")
    print("   - Gather data from documentation")
    print("   - Analyze and synthesize")
    print("   - Generate formatted reports")
    print("   - Store for distribution")
    print()
    print("3. Technical Documentation")
    print("   - Search existing docs")
    print("   - Identify gaps")
    print("   - Create new documentation")
    print("   - Version and maintain")
    print()
    print("4. Knowledge Management System")
    print("   - Capture expert knowledge")
    print("   - Organize in memory system")
    print("   - Search and retrieve on demand")
    print("   - Archive and version")
    print()
    print("5. Compliance & Audit")
    print("   - Track all work done")
    print("   - Reference source materials")
    print("   - Store evidence of decisions")
    print("   - Maintain audit trail")
    print()

    print("=" * 80)
    print("RUNNING THE INTEGRATED WORKFLOW:")
    print("=" * 80)
    print()
    print("1. Start all v0.2 services:")
    print("   $ docker-compose up -d")
    print()
    print("2. Create a test agent (if needed):")
    print("   $ python scripts/create_test_agent.py")
    print()
    print("3. Run the workflow with prompts:")
    print()
    print("   result1, _ = await agent_manager.run(")
    print("       agent_id=demo_agent_id,")
    print("       user_prompt='Start research project on agent patterns'")
    print("   )")
    print()
    print("   result2, _ = await agent_manager.run(")
    print("       agent_id=demo_agent_id,")
    print("       user_prompt='Search documentation and update findings'")
    print("   )")
    print()
    print("   result3, _ = await agent_manager.run(")
    print("       agent_id=demo_agent_id,")
    print("       user_prompt='Generate final report and upload'")
    print("   )")
    print()

    print("=" * 80)
    print("PERFORMANCE EXPECTATIONS:")
    print("=" * 80)
    print()
    print("Step 1 (Memory create):           ~0.5 sec")
    print("Step 2 (Documentation search):     ~2-3 sec (depends on embeddings)")
    print("Step 3 (Memory update):            ~0.5 sec")
    print("Step 4 (Generate report):          ~5-30 sec (depends on LLM)")
    print("Step 5 (Document upload):          ~1-2 sec")
    print("Step 6 (Finalize):                 ~0.5 sec")
    print()
    print("Total time: ~10-40 sec (mostly LLM reasoning)")
    print()

    print("=" * 80)
    print("Example complete! Ready for real execution.")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
