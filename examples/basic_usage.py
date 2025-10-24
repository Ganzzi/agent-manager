"""
Basic usage example for Agent Manager.

This example demonstrates:
1. Creating an agent
2. Creating a dependency
3. Running an agent that loads a dependency
4. Cleaning up
"""

import asyncio
import os

from dotenv import load_dotenv

from agent_manager import AgentManager, Config, DependencyManager, PostgresManager

load_dotenv()


async def main():
    """Main example function."""
    print("=" * 60)
    print("Agent Manager - Basic Usage Example")
    print("=" * 60)

    # Initialize database connection
    config = Config()
    db_manager = PostgresManager(config.database)
    await db_manager.initialize()

    print("\n✓ Database connected")

    # Create managers
    agent_manager = AgentManager(db_manager)
    dependency_manager = DependencyManager(db_manager)

    try:
        # 1. Create a dependency
        print("\n1. Creating a dependency...")
        dep_id = await dependency_manager.create(
            name="user-guide",
            type="data",
            content="""# User Guide

Welcome to Agent Manager!

## Features
- Create and manage AI agents
- Store dependencies
- Run agents dynamically

## Getting Started
1. Set up your database
2. Configure environment variables
3. Create your first agent
""",
            org="example",
            metadata={"version": "1.0", "author": "system"},
        )
        print(f"✓ Created dependency: {dep_id}")

        # 2. Create an agent
        print("\n2. Creating an agent...")
        agent_id = await agent_manager.create(
            name="assistant",
            system_prompt="You are a helpful AI assistant with access to documentation.",
            provider="openai",
            model_name="gpt-4",
            org="example",
            tools=["load_dependency"],
            settings={"temperature": 0.7, "max_tokens": 1000},
            api_key_env_var="OPENAI_API_KEY",
        )
        print(f"✓ Created agent: {agent_id}")

        # 3. Get agent info
        print("\n3. Agent information:")
        agent = await agent_manager.get(agent_id)
        print(f"   Name: {agent.name}")
        print(f"   Provider: {agent.config.provider}")
        print(f"   Model: {agent.config.model_name}")
        print(f"   Tools: {', '.join(agent.tools)}")

        # 4. Run the agent (if API key is available)
        if os.getenv("OPENAI_API_KEY"):
            print("\n4. Running agent...")
            print("   Note: This will make an actual API call to OpenAI")

            result, messages = await agent_manager.run(
                agent_id=agent_id,
                user_prompt="Can you load the user-guide dependency "
                "and tell me about the features?",
            )

            print("\n   Agent response:")
            print(f"   {result}")
            print(f"\n   Messages exchanged: {len(messages)}")
        else:
            print("\n4. Skipping agent run (OPENAI_API_KEY not set)")
            print("   Set OPENAI_API_KEY to test agent execution")

        # 5. Update agent
        print("\n5. Updating agent...")
        await agent_manager.update(
            agent_id=agent_id,
            system_prompt="You are a very helpful AI assistant with access to documentation.",
        )
        print("✓ Agent updated")

        # 6. List agents
        print("\n6. Listing agents...")
        agents = await agent_manager.list(org="example")
        print(f"✓ Found {len(agents)} agent(s) in 'example' org")

        # 7. List dependencies
        print("\n7. Listing dependencies...")
        deps = await dependency_manager.list(org="example")
        print(f"✓ Found {len(deps)} dependency(ies) in 'example' org")

        # 8. Clean up
        print("\n8. Cleaning up...")
        await agent_manager.delete(agent_id)
        await dependency_manager.delete(dep_id)
        print("✓ Cleanup complete")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise

    finally:
        # Close database connection
        await db_manager.close()
        print("\n✓ Database connection closed")

    print("\n" + "=" * 60)
    print("Example completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
