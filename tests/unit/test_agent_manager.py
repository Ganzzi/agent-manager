"""Unit tests for AgentManager."""

from uuid import UUID

import pytest

from agent_manager.core.agent_manager import AgentManager
from agent_manager.exceptions import AgentNotFoundException


@pytest.mark.asyncio
async def test_create_agent(agent_manager: AgentManager):
    """Test creating a new agent."""
    agent_id = await agent_manager.create(
        name="test-agent",
        system_prompt="You are a helpful assistant.",
        provider="openai",
        model_name="gpt-4",
        org="test",
        tools=["load_dependency"],
        settings={"temperature": 0.7},
        api_key_env_var="OPENAI_API_KEY",
    )

    assert isinstance(agent_id, UUID)


@pytest.mark.asyncio
async def test_get_agent(agent_manager: AgentManager):
    """Test getting an agent by ID."""
    # Create agent
    agent_id = await agent_manager.create(
        name="test-agent-get",
        system_prompt="You are helpful.",
        provider="openai",
        model_name="gpt-4",
        org="test",
    )

    # Get agent
    agent = await agent_manager.get(agent_id)

    assert agent.id == agent_id
    assert agent.name == "test-agent-get"
    assert agent.system_prompt == "You are helpful."
    assert agent.config.provider == "openai"
    assert agent.config.model_name == "gpt-4"


@pytest.mark.asyncio
async def test_get_agent_by_name(agent_manager: AgentManager):
    """Test getting an agent by name."""
    # Create agent
    await agent_manager.create(
        name="test-agent-name",
        system_prompt="You are helpful.",
        provider="anthropic",
        model_name="claude-3-opus",
        org="test",
    )

    # Get by name
    agent = await agent_manager.get_by_name("test-agent-name", org="test")

    assert agent.name == "test-agent-name"
    assert agent.config.provider == "anthropic"


@pytest.mark.asyncio
async def test_list_agents(agent_manager: AgentManager):
    """Test listing agents."""
    # Create multiple agents
    for i in range(3):
        await agent_manager.create(
            name=f"test-agent-list-{i}",
            system_prompt="You are helpful.",
            provider="openai",
            model_name="gpt-4",
            org="test",
        )

    # List agents
    agents = await agent_manager.list(org="test")

    assert len(agents) >= 3
    assert all(agent.org == "test" for agent in agents)


@pytest.mark.asyncio
async def test_update_agent(agent_manager: AgentManager):
    """Test updating an agent."""
    # Create agent
    agent_id = await agent_manager.create(
        name="test-agent-update",
        system_prompt="Original prompt.",
        provider="openai",
        model_name="gpt-4",
        org="test",
    )

    # Update agent
    updated = await agent_manager.update(
        agent_id=agent_id,
        system_prompt="Updated prompt.",
    )

    assert updated is True

    # Verify update
    agent = await agent_manager.get(agent_id)
    assert agent.system_prompt == "Updated prompt."


@pytest.mark.asyncio
async def test_update_agent_settings(agent_manager: AgentManager):
    """Test updating agent settings."""
    # Create agent
    agent_id = await agent_manager.create(
        name="test-agent-settings",
        system_prompt="You are helpful.",
        provider="openai",
        model_name="gpt-4",
        org="test",
        settings={"temperature": 0.7},
    )

    # Update settings
    updated = await agent_manager.update(
        agent_id=agent_id,
        settings={"temperature": 0.9, "max_tokens": 2000},
    )

    assert updated is True

    # Verify update
    agent = await agent_manager.get(agent_id)
    assert agent.config.settings["temperature"] == 0.9
    assert agent.config.settings["max_tokens"] == 2000


@pytest.mark.asyncio
async def test_delete_agent(agent_manager: AgentManager):
    """Test deleting an agent."""
    # Create agent
    agent_id = await agent_manager.create(
        name="test-agent-delete",
        system_prompt="You are helpful.",
        provider="openai",
        model_name="gpt-4",
        org="test",
    )

    # Delete agent
    deleted = await agent_manager.delete(agent_id)
    assert deleted is True

    # Verify deletion
    with pytest.raises(AgentNotFoundException):
        await agent_manager.get(agent_id)


@pytest.mark.asyncio
async def test_agent_not_found(agent_manager: AgentManager):
    """Test getting non-existent agent raises exception."""
    fake_uuid = UUID("00000000-0000-0000-0000-000000000000")

    with pytest.raises(AgentNotFoundException):
        await agent_manager.get(fake_uuid)
