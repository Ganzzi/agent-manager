# Quick Start Guide

Get started with Agent Manager in 5 minutes!

## Prerequisites

- Python 3.10 or higher
- PostgreSQL 12 or higher
- LLM API keys (OpenAI, Anthropic, Google, or XAI)

## Installation

### 1. Install Agent Manager

```bash
pip install agent-manager
```

For specific providers:

```bash
# OpenAI only
pip install agent-manager[openai]

# All providers
pip install agent-manager[all]
```

### 2. Set Up Database

Create a PostgreSQL database:

```bash
createdb agent_manager
```

Run the schema:

```bash
psql -U postgres -d agent_manager -f sql/schema.sql
```

Or use migrations:

```bash
psql -U postgres -d agent_manager -f sql/migrations/001_initial_schema.sql
```

### 3. Configure Environment

Create a `.env` file:

```bash
# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=agent_manager

# LLM Providers (add the ones you need)
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
GOOGLE_API_KEY=xxx
XAI_API_KEY=xxx
```

## Basic Usage

### 1. Initialize Managers

```python
import asyncio
from agent_manager import AgentManager, DependencyManager, PostgresManager, Config

async def main():
    # Initialize database
    config = Config()
    db_manager = PostgresManager(config.database)
    await db_manager.initialize()
    
    # Create managers
    agent_manager = AgentManager(db_manager)
    dependency_manager = DependencyManager(db_manager)
```

### 2. Create an Agent

```python
agent_id = await agent_manager.create(
    name="my-assistant",
    system_prompt="You are a helpful AI assistant.",
    provider="openai",
    model_name="gpt-4",
    tools=["load_dependency"],
    settings={"temperature": 0.7},
    api_key_env_var="OPENAI_API_KEY",
)
```

### 3. Create a Dependency

```python
dep_id = await dependency_manager.create(
    name="user-guide",
    type="data",
    content="# User Guide\n\nHow to use the system...",
)
```

### 4. Run the Agent

```python
result, messages = await agent_manager.run(
    agent_id=agent_id,
    user_prompt="Hello! Can you help me?",
)

print(result)
```

### 5. Clean Up

```python
# Clean up
await agent_manager.delete(agent_id)
await dependency_manager.delete(dep_id)
await db_manager.close()
```

## Complete Example

```python
import asyncio
from agent_manager import AgentManager, PostgresManager, Config

async def main():
    config = Config()
    db_manager = PostgresManager(config.database)
    await db_manager.initialize()
    
    agent_manager = AgentManager(db_manager)
    
    # Create agent
    agent_id = await agent_manager.create(
        name="assistant",
        system_prompt="You are helpful.",
        provider="openai",
        model_name="gpt-4",
        api_key_env_var="OPENAI_API_KEY",
    )
    
    # Run agent
    result, _ = await agent_manager.run(
        agent_id=agent_id,
        user_prompt="What is 2+2?",
    )
    
    print(f"Result: {result}")
    
    # Cleanup
    await agent_manager.delete(agent_id)
    await db_manager.close()

asyncio.run(main())
```

## Next Steps

- Check out the [examples](../../examples/) directory for more complex usage
- Read the [API Reference](../api/) for detailed documentation
- See [Advanced Usage](advanced_usage.md) for advanced features

## Troubleshooting

### Database Connection Issues

```python
# Check database health
health = await db_manager.health_check()
print(f"Database healthy: {health}")
```

### API Key Issues

Make sure your API keys are properly set in the `.env` file and the environment variable names match in your agent configuration.

### Import Errors

If you get import errors, make sure you installed the package with the correct provider extras:

```bash
pip install agent-manager[openai]
```

## Support

- GitHub Issues: [Report a bug](https://github.com/yourusername/agent-manager/issues)
- Documentation: [Full docs](https://github.com/yourusername/agent-manager/docs)

---

**Happy agent building! 🚀**
