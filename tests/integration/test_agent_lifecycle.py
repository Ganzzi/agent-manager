"""Integration tests for agent lifecycle and execution."""

import pytest
from pydantic_ai.models.test import TestModel

from agent_manager.core.agent_manager import AgentManager
from agent_manager.core.dependency_manager import DependencyManager


class TestAgentLifecycle:
    """Test suite for complete agent lifecycle."""

    @pytest.mark.asyncio
    async def test_create_and_run_agent(self, agent_manager: AgentManager):
        """Test creating and running an agent."""
        # Create agent
        agent_id = await agent_manager.create(
            name="lifecycle-agent",
            system_prompt="You are a helpful assistant",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="test",
        )

        assert agent_id is not None

        # Retrieve agent
        agent = await agent_manager.get(agent_id, org="test")
        assert agent.name == "lifecycle-agent"

    @pytest.mark.asyncio
    async def test_create_update_delete_agent(self, agent_manager: AgentManager):
        """Test full CRUD operations on agent."""
        # Create
        agent_id = await agent_manager.create(
            name="crud-agent",
            system_prompt="Original",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="test",
        )

        # Update
        updated = await agent_manager.update(
            agent_id,
            updates={"system_prompt": "Updated system prompt"},
            org="test",
        )
        assert updated.system_prompt == "Updated system prompt"

        # Get
        agent = await agent_manager.get(agent_id, org="test")
        assert agent.system_prompt == "Updated system prompt"

        # Delete
        deleted = await agent_manager.delete(agent_id, org="test")
        assert deleted is True

    @pytest.mark.asyncio
    async def test_list_agents(self, agent_manager: AgentManager):
        """Test listing agents."""
        # Create multiple agents
        agent_id1 = await agent_manager.create(
            name="list-agent-1",
            system_prompt="Test",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="test",
        )
        agent_id2 = await agent_manager.create(
            name="list-agent-2",
            system_prompt="Test",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="test",
        )

        # List
        agents = await agent_manager.list(org="test")

        agent_ids = [a.id for a in agents]
        assert agent_id1 in agent_ids
        assert agent_id2 in agent_ids

    @pytest.mark.asyncio
    async def test_agent_with_testmodel(self, agent_manager: AgentManager):
        """Test running agent with TestModel (no real LLM)."""
        # Create agent
        agent_id = await agent_manager.create(
            name="test-model-agent",
            system_prompt="You are helpful",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="test",
        )

        # Run with TestModel (mocked)
        result, messages = await agent_manager.run(
            agent_id=agent_id,
            user_prompt="Hello, how are you?",
            org="test",
            model=TestModel(),  # Use test model instead of real LLM
        )

        assert result is not None
        assert len(messages) > 0


class TestAgentWithDependencies:
    """Test suite for agent execution with dependencies."""

    @pytest.mark.asyncio
    async def test_agent_loads_dependency(
        self, agent_manager: AgentManager, dependency_manager: DependencyManager
    ):
        """Test agent loading a dependency."""
        # Create dependency
        await dependency_manager.create(
            name="workflow-1",
            type="workflow",
            content="Step 1: Do X\nStep 2: Do Y",
            org="test",
        )

        # Create agent with load_dependency tool
        agent_id = await agent_manager.create(
            name="dep-agent",
            system_prompt="Follow this workflow: load 'workflow-1'",
            provider="openai",
            model_name="gpt-4",
            tools=["load_dependency"],
            org="test",
        )

        # Run agent - it should be able to access dependencies
        result, messages = await agent_manager.run(
            agent_id=agent_id,
            user_prompt="Execute the workflow",
            org="test",
            model=TestModel(),
        )

        assert result is not None

    @pytest.mark.asyncio
    async def test_agent_with_multiple_dependencies(
        self, agent_manager: AgentManager, dependency_manager: DependencyManager
    ):
        """Test agent accessing multiple dependencies."""
        # Create multiple dependencies
        await dependency_manager.create(
            name="task-1",
            type="task",
            content="First task",
            org="test",
        )
        await dependency_manager.create(
            name="task-2",
            type="task",
            content="Second task",
            org="test",
        )

        # Create agent
        agent_id = await agent_manager.create(
            name="multi-dep-agent",
            system_prompt="You have multiple tasks available",
            provider="openai",
            model_name="gpt-4",
            tools=["load_dependency"],
            org="test",
        )

        # Agent should be able to load both
        result, messages = await agent_manager.run(
            agent_id=agent_id,
            user_prompt="What tasks are available?",
            org="test",
            model=TestModel(),
        )

        assert result is not None

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires PostgreSQL test database - run with INTEGRATION_TESTS=1")
    async def test_dependency_crud_lifecycle(self, dependency_manager: DependencyManager):
        """Test full CRUD for dependencies."""
        # Create
        dep_id = await dependency_manager.create(
            name="lifecycle-dep",
            type="data",
            content="Original content",
            org="test",
        )
        assert dep_id is not None
        # Get
        dep = await dependency_manager.get_by_id(dep_id)
        assert dep.content == "Original content"

        # Update
        updated = await dependency_manager.update(
            dep_id,
            content="Updated content",
        )
        assert updated is True

        # Verify update
        dep = await dependency_manager.get_by_id(dep_id)
        assert dep.content == "Updated content"

        # Delete
        deleted = await dependency_manager.delete(dep_id)
        assert deleted is True

    @pytest.mark.asyncio
    async def test_dependency_all_types(self, dependency_manager: DependencyManager):
        """Test creating dependencies of all types."""
        dep_types = ["task", "checklist", "data", "template", "workflow"]
        created_deps = {}

        for dep_type in dep_types:
            dep_id = await dependency_manager.create(
                name=f"test-{dep_type}",
                type=dep_type,
                content=f"Content for {dep_type}",
                org="test",
            )
            created_deps[dep_type] = dep_id

        # Verify all created
        for dep_type, dep_id in created_deps.items():
            dep = await dependency_manager.get_by_id(dep_id)
            assert dep.type == dep_type


class TestAgentMessageHistory:
    """Test suite for agent message history."""

    @pytest.mark.asyncio
    async def test_run_returns_message_history(self, agent_manager: AgentManager):
        """Test that agent.run returns message history."""
        agent_id = await agent_manager.create(
            name="history-agent",
            system_prompt="You are helpful",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="test",
        )

        result, messages = await agent_manager.run(
            agent_id=agent_id,
            user_prompt="Hello",
            org="test",
            model=TestModel(),
        )

        # Verify message history
        assert messages is not None
        assert len(messages) > 0
        # First message should be user message
        assert messages[0].role == "user"

    @pytest.mark.asyncio
    async def test_multi_turn_conversation(self, agent_manager: AgentManager):
        """Test multi-turn conversation with agent."""
        agent_id = await agent_manager.create(
            name="multi-turn-agent",
            system_prompt="You are helpful",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="test",
        )

        # First turn
        result1, messages1 = await agent_manager.run(
            agent_id=agent_id,
            user_prompt="What is 2+2?",
            org="test",
            model=TestModel(),
        )

        assert len(messages1) >= 1

        # Messages should include user and assistant messages
        roles = [m.role for m in messages1]
        assert "user" in roles


class TestAgentMultiTenancy:
    """Test suite for multi-tenancy in agent operations."""

    @pytest.mark.asyncio
    async def test_agents_isolated_by_org(self, agent_manager: AgentManager):
        """Test that agents are isolated by organization."""
        # Create in org1
        agent_id_1 = await agent_manager.create(
            name="org-agent",
            system_prompt="Org1",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="org1",
        )

        # Create in org2 with same name
        agent_id_2 = await agent_manager.create(
            name="org-agent",
            system_prompt="Org2",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="org2",
        )

        # List from org1 should only see org1 agents
        agents_org1 = await agent_manager.list(org="org1")
        agent_ids = [a.id for a in agents_org1]

        assert agent_id_1 in agent_ids
        assert agent_id_2 not in agent_ids

    @pytest.mark.asyncio
    async def test_dependencies_isolated_by_org(self, dependency_manager: DependencyManager):
        """Test that dependencies are isolated by organization."""
        # Create in org1
        dep_id_1 = await dependency_manager.create(
            name="task",
            type="task",
            content="Org1",
            org="org1",
        )

        # Create in org2 with same name
        await dependency_manager.create(
            name="task",
            type="task",
            content="Org2",
            org="org2",
        )

        # Get from org1 should only see org1 dependency
        from_org1 = await dependency_manager.get_by_id(dep_id_1)
        assert from_org1.content == "Org1"

    @pytest.mark.asyncio
    async def test_cross_org_access_prevented(self, agent_manager: AgentManager):
        """Test that agents cannot be accessed from different org."""
        from agent_manager.exceptions import AgentNotFoundException

        agent_id = await agent_manager.create(
            name="private-agent",
            system_prompt="Test",
            provider="openai",
            model_name="gpt-4",
            tools=[],
            org="org1",
        )

        # Try to access from org2
        with pytest.raises(AgentNotFoundException):
            await agent_manager.get(agent_id, org="org2")
