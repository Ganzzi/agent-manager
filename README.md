# Agent Manager

**Dynamic AI Agent Management with PostgreSQL Backend**

Agent Manager is an open-source Python package that enables runtime creation, configuration, and execution of AI agents with persistent storage in PostgreSQL. Build, manage, and run AI agents across multiple LLM providers (OpenAI, Anthropic, Google, XAI) with a simple, intuitive API.

## Current Status

| Version | Status | Phase | Progress |
|---------|--------|-------|----------|
| **v0.1** | ✅ Released | Complete | Stable, production-ready |
| **v0.2** | 🚀 In Development | Phase 3b - Code Quality | 5/6 phases complete |

### v0.2 Development Progress

- ✅ **Phase 1:** 10 built-in tools implemented (847 lines)
- ✅ **Phase 2:** Dependency injection for external services (147 lines)
- ✅ **Phase 3:** 22 comprehensive unit tests (248 lines)
- ✅ **Phase 3b:** Code quality pass - **42 violations fixed, 0 remaining**
- ⏳ **Phase 4:** Integration testing with Docker (Next)
- ⏳ **Phase 5:** Examples and documentation updates
- ⏳ **Phase 6:** Release v0.2.0

## Features

### v0.1 Core Features
- 🚀 **Dynamic Agent Management**: Create, update, delete, and list agents at runtime
- 🤖 **Multi-Provider Support**: OpenAI, Anthropic, Google (Gemini), and XAI (Grok)
- 💾 **PostgreSQL Storage**: Persistent agent configuration and dependencies
- 🔧 **Tool System**: Built-in dependency loading and custom tool support
- 📝 **Dependency Management**: Store tasks, checklists, templates, and workflows
- 🎯 **Type-Safe**: Full type hints with Pydantic models
- ⚡ **Async-First**: Built on asyncio for high performance
- 🧪 **Testable**: Comprehensive test suite with pydantic-ai TestModel support

### v0.2 New Features (Built-in Tools) - In Development
- 🧠 **Memory Management**: Create and manage agent memories with Neo4j graph storage
- 📚 **Documentation Search**: Hybrid vector + BM25 search across documentation
- 📄 **Document Management**: Upload, version, and manage documents in S3-compatible storage
- 🔍 **AI-Powered Search**: Vector embeddings with Ollama for semantic search
- 📊 **Integrated Tools**: 10 built-in tools available to agents
- 🐳 **Docker Support**: Complete docker-compose stack for all v0.2 services

## Quick Start

### Installation

```bash
pip install agent-manager
```

For specific LLM providers:

```bash
# OpenAI
pip install agent-manager[openai]

# All providers
pip install agent-manager[all]
```

### Basic Usage

```python
import asyncio
from agent_manager import AgentManager, DependencyManager
from agent_manager.database import PostgresManager
from agent_manager.config import Config

async def main():
    # Initialize database connection
    config = Config()
    db_manager = PostgresManager(config.database)
    await db_manager.initialize()
    
    # Create agent manager
    agent_manager = AgentManager(db_manager)
    
    # Create a new agent
    agent_id = await agent_manager.create(
        name="assistant",
        system_prompt="You are a helpful AI assistant.",
        provider="openai",
        model_name="gpt-4",
        tools=["load_dependency"],
        settings={"temperature": 0.7},
        api_key_env_var="OPENAI_API_KEY",
    )
    
    print(f"Created agent: {agent_id}")
    
    # Run the agent
    result, messages = await agent_manager.run(
        agent_id=agent_id,
        user_prompt="Hello! What can you help me with?",
    )
    
    print(f"Agent response: {result}")
    
    # Clean up
    await db_manager.close()

asyncio.run(main())
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Agent Manager                           │
│                                                             │
│  ┌─────────────────┐                                       │
│  │  AgentManager   │  (create, update, delete, list, run)  │
│  └────────┬────────┘                                       │
│           │                                                 │
│  ┌────────┴─────────┬──────────────┬──────────────┐       │
│  │ AgentProvider    │ ModelProvider│ ToolProvider │       │
│  └──────────────────┴──────────────┴──────────────┘       │
│           │                                                 │
│  ┌────────┴─────────┬──────────────────────────────┐       │
│  │ AgentRepository  │  DependencyRepository       │       │
│  └──────────────────┴──────────────────────────────┘       │
│           │                                                 │
│  ┌────────┴────────┐                                       │
│  │ PostgresManager │                                       │
│  └─────────────────┘                                       │
└─────────────────────────────────────────────────────────────┘
                        │
                        ▼
                ┌───────────────┐
                │  PostgreSQL   │
                └───────────────┘
```

## Configuration

Create a `.env` file:

```bash
# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=agent_manager
DB_POOL_MAX=10

# LLM Providers
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
GOOGLE_API_KEY=xxx
XAI_API_KEY=xxx

LOG_LEVEL=INFO
```

## Database Setup

Run the SQL schema:

```bash
psql -U postgres -d agent_manager -f sql/schema.sql
```

Or use migrations:

```bash
psql -U postgres -d agent_manager -f sql/migrations/001_initial_schema.sql
```

## Core APIs

### AgentManager

```python
# Create agent
agent_id = await agent_manager.create(
    name="my-agent",
    system_prompt="You are helpful.",
    provider="openai",
    model_name="gpt-4",
    tools=["load_dependency"],
)

# Update agent
await agent_manager.update(
    agent_id=agent_id,
    system_prompt="You are very helpful.",
    settings={"temperature": 0.8},
)

# List agents
agents = await agent_manager.list(org="default", limit=10)

# Run agent
result, messages = await agent_manager.run(
    agent_id=agent_id,
    user_prompt="Hello!",
)

# Delete agent
await agent_manager.delete(agent_id=agent_id)
```

### DependencyManager

```python
dependency_manager = DependencyManager(db_manager)

# Create dependency
dep_id = await dependency_manager.create(
    name="user-guide",
    type="data",
    content="# User Guide\n\nHow to use the system...",
    org="default",
)

# Get dependency
dependency = await dependency_manager.get(
    name="user-guide",
    type="data",
    org="default",
)

# Update dependency
await dependency_manager.update(
    dependency_id=dep_id,
    content="# Updated Guide\n\n...",
)

# Delete dependency
await dependency_manager.delete(dependency_id=dep_id)
```

## Tools

### v0.1: load_dependency Tool

Agents can load dependencies using the built-in tool:

```python
# Agent can use this in conversation
"Load the user-guide data dependency"
```

The tool automatically:
- Uses agent's org context
- Validates dependency exists
- Returns content to the LLM
- Handles errors gracefully

### v0.2: Memory Tools

Agents can create and manage structured memories:

```python
# Create memory for task tracking
"Create a memory to track my research project"

# Update memory sections
"Add these findings to my research memory"

# Search memories with AI synthesis
"What are my key findings from the research?"
```

Available functions:
- `memory_get_active()` - Get all active memories
- `memory_create()` - Create memory with template
- `memory_update_sections()` - Batch update sections
- `memory_search()` - Search with AI synthesis

### v0.2: Documentation Tools

Agents can search and retrieve documentation:

```python
# Find documentation sources
"Find the pydantic-ai documentation"

# Search with hybrid (vector + keyword) search
"How do I create tools in pydantic-ai?"
```

Available functions:
- `documentation_find()` - Find docs by name/version
- `documentation_search()` - Hybrid search (vector + BM25)

### v0.2: Document Management Tools

Agents can upload, download, and manage documents:

```python
# Upload documents
"Save this report to the document vault"

# Retrieve documents
"Download the Q3 report and summarize it"

# Manage versions
"Compare the draft and final versions of the report"
```

Available functions:
- `document_upload()` - Upload with versioning
- `document_download()` - Retrieve specific version
- `document_delete()` - Delete document

## Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/yourusername/agent-manager.git
cd agent-manager

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev,all]"

# Set up pre-commit hooks (optional)
pre-commit install
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=agent_manager --cov-report=html

# Run specific test file
pytest tests/unit/test_agent_manager.py

# Run integration tests only
pytest tests/integration/
```

### Code Quality

```bash
# Format code
black agent_manager/ tests/

# Lint code
ruff check agent_manager/ tests/

# Type check
mypy agent_manager/
```

## Examples

### v0.1 Examples

See the [examples/](examples/) directory for complete examples:

- `basic_usage.py` - Simple agent creation and execution
- `multi_agent.py` - Multiple agents working together
- `dependency_workflow.py` - Using dependencies in agent workflows

### v0.2 Examples (New)

- `memory_workflow.py` - Agent using memories for task tracking
- `documentation_search.py` - Agent searching documentation
- `document_management.py` - Agent uploading and managing documents
- `integrated_workflow.py` - Complete workflow using all v0.2 tools

## Documentation

- [API Reference](docs/api/)
- [Quick Start Guide](docs/guides/quick_start.md)
- [Advanced Usage](docs/guides/advanced_usage.md)
- [Architecture Overview](docs/plan/v0.1-plan.md)

## Supported LLM Providers

| Provider | Models | Status |
|----------|--------|--------|
| OpenAI | GPT-4, GPT-3.5, etc. | ✅ Supported |
| Anthropic | Claude 3 Opus, Sonnet, Haiku | ✅ Supported |
| Google | Gemini 1.5 Pro, Flash | ✅ Supported |
| XAI | Grok | ✅ Supported |

## Requirements

- Python 3.10+
- PostgreSQL 12+
- pydantic-ai >= 1.0.1
- psqlpy >= 0.11.6

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Run the test suite
5. Submit a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [pydantic-ai](https://ai.pydantic.dev/) for AI agent framework
- Uses [psqlpy](https://psqlpy-python.github.io/) for high-performance PostgreSQL access
- Inspired by modern agent management patterns

## Support

- 📧 Email: support@example.com
- 💬 Discord: [Join our community](https://discord.gg/example)
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/agent-manager/issues)

## Roadmap

- [x] **v0.1:** Core agent management and multi-provider support
  - ✅ Released and stable
- [🚀 **v0.2:** Built-in tools (memories, documents, documentation search)
  - ✅ Phase 1-3b: Tools, injection, tests, code quality complete
  - ⏳ Phase 4-6: Integration, examples, release (in progress)
- [ ] **v0.3:** Multi-agent communication and messaging
- [ ] **v0.4:** Web UI dashboard and admin
- [ ] **v0.5:** Advanced memory consolidation and analytics

---

**Made with ❤️ by the Agent Manager community**
