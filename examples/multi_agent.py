"""
Multi-agent example for Agent Manager.

This example demonstrates:
1. Creating multiple agents with different providers
2. Running agents in sequence
3. Passing context between agents
"""

import asyncio

from dotenv import load_dotenv

from agent_manager import AgentManager, Config, PostgresManager

load_dotenv()


async def main():
    """Main example function."""
    print("=" * 60)
    print("Agent Manager - Multi-Agent Example")
    print("=" * 60)

    # Initialize
    config = Config()
    db_manager = PostgresManager(config.database)
    await db_manager.initialize()
    agent_manager = AgentManager(db_manager)

    try:
        # Create multiple agents with different providers
        print("\n1. Creating multiple agents...")

        # Agent 1: OpenAI GPT-4
        agent1_id = await agent_manager.create(
            name="researcher",
            system_prompt=(
                "You are a research assistant. " "Provide factual, well-researched information."
            ),
            provider="openai",
            model_name="gpt-4",
            org="multi-agent-demo",
            settings={"temperature": 0.3},
            api_key_env_var="OPENAI_API_KEY",
        )
        print(f"✓ Created researcher agent (OpenAI GPT-4): {agent1_id}")

        # Agent 2: Anthropic Claude
        agent2_id = await agent_manager.create(
            name="writer",
            system_prompt="You are a creative writer. Transform information into engaging content.",
            provider="anthropic",
            model_name="claude-3-opus-20240229",
            org="multi-agent-demo",
            settings={"temperature": 0.7},
            api_key_env_var="ANTHROPIC_API_KEY",
        )
        print(f"✓ Created writer agent (Anthropic Claude): {agent2_id}")

        # Agent 3: Google Gemini
        agent3_id = await agent_manager.create(
            name="reviewer",
            system_prompt="You are a quality reviewer. Provide constructive feedback.",
            provider="google",
            model_name="gemini-1.5-pro",
            org="multi-agent-demo",
            settings={"temperature": 0.5},
            api_key_env_var="GOOGLE_API_KEY",
        )
        print(f"✓ Created reviewer agent (Google Gemini): {agent3_id}")

        # List all agents
        print("\n2. Listing all agents...")
        agents = await agent_manager.list(org="multi-agent-demo")
        for agent in agents:
            print(f"   - {agent.name} ({agent.config.provider}:{agent.config.model_name})")

        print("\n3. Multi-agent workflow simulation:")
        print("   (Note: Actual execution requires valid API keys)")

        # Simulated workflow
        topic = "artificial intelligence in healthcare"
        print(f"\n   Topic: {topic}")
        print("\n   Workflow:")
        print("   1. Researcher gathers information")
        print("   2. Writer creates content from research")
        print("   3. Reviewer provides feedback")

        # In a real scenario with API keys, you would do:
        # result1, _ = await agent_manager.run(agent1_id, f"Research: {topic}")
        # result2, _ = await agent_manager.run(agent2_id, f"Write about: {result1}")
        # result3, _ = await agent_manager.run(agent3_id, f"Review: {result2}")

        # Clean up
        print("\n4. Cleaning up...")
        await agent_manager.delete(agent1_id)
        await agent_manager.delete(agent2_id)
        await agent_manager.delete(agent3_id)
        print("✓ All agents deleted")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise

    finally:
        await db_manager.close()
        print("\n✓ Database connection closed")

    print("\n" + "=" * 60)
    print("Multi-agent example completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
