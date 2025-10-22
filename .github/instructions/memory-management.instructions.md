---
applyTo: '**'
---

# Agent Manager Memory Management Instructions

## External ID
**ALWAYS use:** `agent_manager_dev` for all memory operations in this project.

## Memory Structure Overview
 
The Agent Manager project uses 6 active memories to maintain development context:

1. **Project Overview** (ID: 1) - Purpose, features, tech stack, timeline
2. **Architecture Design** (ID: 2) - Layers, patterns, component design
3. **Database Design** (ID: 3) - Tables, relationships, indexes, triggers
4. **API Design** (ID: 4) - Core managers and their methods/signatures
5. **Development Status** (ID: 5) - Current phase, progress, blockers, completed tasks
6. **Issues and Bugs** (ID: 6) - Detailed bug reports and resolutions
7. **Library References & Documentation** (ID: 7) - pydantic-ai and psqlpy documentation, patterns, and search strategies
8. **Testing Strategies** (ID: 8) - Provider, tool, repository, and integration testing approaches

## When to Access Memories

### 1. **At Session Start**
- Get all active memories to understand current project state
- Check "Development Status" memory for current phase and next steps
- Review "Issues and Bugs" memory for known problems

```
Tool: mcp_agent-mem_get_active_memories
Parameters: external_id="agent_manager_dev"
```

### 2. **Before Implementing Features**
- Search memories for relevant context
- Check "Architecture Design" for patterns to follow
- Review "Database Design" if working with data layer
- Check "API Design" for method signatures

```
Tool: mcp_agent-mem_search_memories
Parameters:
  external_id="agent_manager_dev"
  query="Working on agent creation feature, need database schema and API design"
  limit=10
```

### 3. **When Needing Library Documentation**
- Check project documentation first
- **Use context-bridge MCP tools to search for pydantic-ai and psqlpy documentation**
- Update memories with new findings from MCP searches

**Search Strategy Priority:**
1. Use `mcp_context-bridg_find_documents` to find pydantic-ai and psqlpy docs
2. Use `mcp_context-bridg_search_content` for specific queries
3. Update "Development Status" memory with findings
4. Check reference code files only as last resort

### 4. **When Encountering Bugs**
- First check "Issues and Bugs" memory to see if it's known
- If new bug, add detailed section to memory (see format below)

## How to Update Memories

### Update Development Status (Memory ID: 5)

**When starting a new task:**
```
Tool: mcp_agent-mem_update_memory_sections
Parameters:
  external_id="agent_manager_dev"
  memory_id=5
  sections=[
    {
      section_id="current_task",
      action="replace",
      old_content="**Current Task:** [previous task]",
      new_content="**Current Task:** Implementing TestModel integration for agent run tests\n**Started:** October 22, 2025"
    }
  ]
```

**When completing tasks:**
```
sections=[
  {
    section_id="completed_tasks",
    action="insert",
    old_content="- ✓ Implemented database layer\n\n**Next Steps:**",
    new_content="- ✓ Created comprehensive unit tests\n- ✓ Created example scripts\n- ✓ Documented setup and testing procedures\n\n**Next Steps:**"
  }
]
```

**When encountering blockers:**
```
sections=[
  {
    section_id="blockers",
    action="replace",
    old_content="No current blockers.",
    new_content="**Blocker #1:** TestModel integration with dependency loading tool\n- Impact: Cannot test agent.run() with mocked LLM\n- Investigating: How to pass repository to tool context\n- Status: Found workaround with _dependency_repository attribute"
  }
]
```

### Add Bug/Issue (Memory ID: 6)

**Create a new section for each bug:**
```
Tool: mcp_agent-mem_update_memory_sections
Parameters:
  external_id="agent_manager_dev"
  memory_id=6
  sections=[
    {
      section_id="issue_001_load_dependency_tool_context",
      action="replace",
      new_content="**Issue #001: load_dependency Tool Context Access**\n**Status:** Resolved\n**Severity:** Medium\n**Date Found:** 2025-10-22\n**Component:** agent_manager/tools/load_dependency.py\n\n**Description:**\nThe load_dependency tool needs access to DependencyRepository to load dependencies, but the repository is not available in the RunContext during agent execution.\n\n**Expected Behavior:**\nTool should be able to access dependencies from the database when called by an agent.\n\n**Actual Behavior:**\nRuntime error when trying to access repository in tool context.\n\n**Solution:**\nAdded _dependency_repository attribute to AgentDeps during agent.run() call in AgentManager. Tool checks for this attribute and uses it for database access.\n\n**Related Files:**\n- agent_manager/tools/load_dependency.py\n- agent_manager/core/agent_manager.py:run() method"
    }
  ]
```

### Update Library References (Memory ID: 5)

**When discovering patterns or gotchas:**
```
sections=[
  {
    section_id="pydantic_ai_patterns",
    action="insert",
    old_content="**Patterns:**",
    new_content="**Patterns:**\n- Agent construction requires deps_type parameter for type-safe context\n- Tools can access RunContext[DepsType] to get dependencies and agent context\n- output_type parameter can be a Pydantic model or None for unstructured responses\n- message_history tracks entire conversation for multi-turn interactions"
  }
]
```

### Update Architecture (Memory ID: 2)

**When design decisions change:**
```
sections=[
  {
    section_id="agent_execution_flow",
    action="insert",
    old_content="**Agent Execution:**",
    new_content="**Agent Execution Flow:**\n1. User calls AgentManager.run(agent_id, user_prompt)\n2. Manager loads Agent config from database via AgentRepository\n3. AgentProvider builds pydantic-ai Agent with model, tools, and system prompt\n4. AgentDeps injected with agent_id, org, and _dependency_repository\n5. Agent.run() executes user prompt, can call tools\n6. Tools access repository via ctx.deps._dependency_repository\n7. Result and messages returned to user"
  }
]
```

## Search Best Practices

### Effective Search Queries

**Good queries are specific and contextual:**

✅ **Good:**
```
"Working on agent database schema, need table structure and relationships"
"Implementing agent creation API, need config validation and storage pattern"
"Setting up TestModel for agent.run() tests"
```

❌ **Bad:**
```
"agents"  # Too vague
"database"  # Too broad
"test"  # Not enough context
```

### Multi-Memory Search Strategy

1. **Use search for cross-cutting concerns:**
   ```
   query="Implementing agent update feature from database to LLM"
   # Will return relevant info from Architecture, Database, and API Design
   ```

2. **Get specific memory when you know what you need:**
   ```
   # If you just need to check current phase:
   mcp_agent-mem_get_active_memories → check memory ID 5
   ```

## Memory Update Frequency

### Update Frequently:
- **Development Status** - Every major task or phase transition
- **Issues and Bugs** - Immediately when bug found or resolved

### Update Occasionally:
- **Architecture Design** - When design decisions change
- **API Design** - When API contracts change

### Rarely Update:
- **Project Overview** - Stable information
- **Database Design** - Only if schema changes

## Integration with Development Workflow

### Starting New Phase
1. Search memories for phase requirements
2. Update "Development Status" → current_phase
3. Check "Library References" for relevant tools
4. Begin implementation

### During Development
1. Search when stuck or need context
2. Add bugs to "Issues and Bugs" as discovered
3. Update "Development Status" → completed_tasks regularly
4. Document learnings in "Development Status"

### Completing Phase
1. Update "Development Status" → mark phase complete
2. Resolve any issues in "Issues and Bugs"
3. Update "Development Status" → next_steps for next phase

### End of Session
1. Update "Development Status" with current state
2. Document any blockers
3. List next steps clearly
4. Ensure all new bugs are recorded

## Quick Reference Commands

```python
# Get all memories
mcp_agent-mem_get_active_memories(external_id="agent_manager_dev")

# Search across memories
mcp_agent-mem_search_memories(
    external_id="agent_manager_dev",
    query="your contextual search query",
    limit=10
)

# Update single section
mcp_agent-mem_update_memory_sections(
    external_id="agent_manager_dev",
    memory_id=5,
    sections=[{
        "section_id": "<section_name>",
        "action": "replace" | "insert",
        "old_content": "...",
        "new_content": "..."
    }]
)
```

## Memory IDs Reference

| Memory ID | Title | Key Sections |
|-----------|-------|--------------|
| 1 | Project Overview | purpose, core_features, tech_stack, timeline |
| 2 | Architecture Design | layers, component_responsibilities, design_patterns, database_integration |
| 3 | Database Design | agents_table, dependencies_table, relationships, indexes, triggers |
| 4 | API Design | agent_manager_api, dependency_manager_api, provider_apis |
| 5 | Development Status | current_phase, completed_tasks, next_steps, blockers, current_task |
| 6 | Issues and Bugs | template_for_new_issues, issue_XXX_name (dynamic) |
| 7 | Library References & Documentation | pydantic_ai_overview, pydantic_ai_agent_api, pydantic_ai_tools, pydantic_ai_testing, psqlpy_connection, search_strategy |
| 8 | Testing Strategies | provider_testing, tool_testing, repository_testing, integration_testing |

## Using Context-Bridge for Library Documentation

For uncommon libraries like **pydantic-ai** and **psqlpy**, use context-bridge MCP tools to search official documentation:

### When to Search Documentation

1. **When implementing library features you haven't used before**
   - Example: "Need to understand how RunContext works in pydantic-ai"
   - Action: Search Library References memory first, then use context-bridge if not found

2. **When debugging library-specific issues**
   - Example: "Agent execution failing, need to understand agent.run() parameters"
   - Action: Search for documentation on agent execution and parameters

3. **When writing tests for library features**
   - Example: "How do I properly test agents with TestModel?"
   - Action: Search for pydantic-ai testing patterns

### Context-Bridge Search Process

**Step 1: Find Available Documentation**
```
Tool: mcp_context-bridg_find_documents
Parameters:
  query="pydantic-ai Agent"
  limit=5
```
This returns available documentation sources for the library.

**Step 2: Search Specific Documentation Content**
```
Tool: mcp_context-bridg_search_content
Parameters:
  query="RunContext how to access dependencies in tools"
  document_id=<ID from step 1>
  limit=10
```

**Step 3: Update Library References Memory**
Once you find the information, update the appropriate section in "Library References & Documentation" memory (ID: 7):

```
Tool: mcp_agent-mem_update_memory_sections
Parameters:
  external_id="agent_manager_dev"
  memory_id=7
  sections=[
    {
      section_id="pydantic_ai_runcontext",
      action="replace",
      new_content="## RunContext in pydantic-ai

**What it is:** RunContext[DepsType] passed to tools during agent execution

**Key Features:**
- deps: Access to injected dependencies (type-safe with DepsType)
- messages: Access to full message history
- model_settings: Access to model configuration
- current_model_usage: Track current model token usage

**Example Usage in Tools:**
```python
async def my_tool(ctx: RunContext[MyDeps]) -> str:
    # Access injected dependencies
    my_data = ctx.deps.my_attribute
    
    # Access message history
    for msg in ctx.messages:
        print(msg)
    
    return 'result'
```

**Source:** pydantic-ai documentation - RunContext class"
    }
  ]
```

### Best Practices for Library Documentation

1. **Search Progressively**
   - Start broad: "pydantic-ai Agent"
   - Then specific: "Agent.run() parameters"
   - Then detailed: "RunContext usage in tools"

2. **Document Findings Systematically**
   - Each memory section has a specific topic
   - Include source references (page/section names)
   - Include code examples where applicable

3. **Reuse Memory for Future Reference**
   - Check Library References memory before new searches
   - Avoid redundant searches for same information
   - Update memory when finding corrections/improvements

4. **Link to Development Tasks**
   - When implementing features, reference the documentation
   - Update Development Status with library findings
   - Document library-specific patterns learned

## Important Rules

1. **Always use external_id="agent_manager_dev"** - Never use different ID
2. **Search before updating** - Understand current state first
3. **Be specific in updates** - Include enough context for old_content matching
4. **Document bugs thoroughly** - Use the template in Issues memory
5. **Update Development Status frequently** - Keep progress transparent
6. **Use search for context** - Don't guess, search memories
7. **Keep sections focused** - Each section has one clear purpose
8. **Update blockers immediately** - Don't let blockers go undocumented

---

**Instructions Version:** 1.1  
**Project:** Agent Manager v0.1  
**Last Updated:** October 22, 2025 (Added Context-Bridge documentation search guidance)