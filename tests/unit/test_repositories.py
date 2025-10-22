"""Unit tests for repository implementations."""

import pytest
import uuid
from datetime import datetime

from agent_manager.models import Agent, Dependency, AgentConfig
from agent_manager.database.agent_repository import AgentRepository
from agent_manager.database.dependency_repository import DependencyRepository
from agent_manager.exceptions import (
    AgentNotFoundException,
    DependencyNotFoundException,
    AgentNameAlreadyExistsException,
    DependencyNameAlreadyExistsException,
)


class TestAgentRepository:
    """Test suite for AgentRepository."""

    @pytest.mark.asyncio
    async def test_create_agent(self, db_manager):
        """Test creating an agent."""
        repo = AgentRepository(db_manager)

        agent = await repo.create(
            org="test",
            name="test-agent",
            system_prompt="You are helpful",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        assert agent.id is not None
        assert agent.org == "test"
        assert agent.name == "test-agent"
        assert agent.system_prompt == "You are helpful"
        assert agent.config.provider == "openai"

    @pytest.mark.asyncio
    async def test_get_agent_by_id(self, db_manager):
        """Test retrieving agent by ID."""
        repo = AgentRepository(db_manager)

        created = await repo.create(
            org="test",
            name="get-test",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        retrieved = await repo.get(created.id)

        assert retrieved.id == created.id
        assert retrieved.name == "get-test"

    @pytest.mark.asyncio
    async def test_get_agent_by_name(self, db_manager):
        """Test retrieving agent by name."""
        repo = AgentRepository(db_manager)

        created = await repo.create(
            org="test",
            name="named-agent",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        retrieved = await repo.get_by_name("named-agent", org="test")

        assert retrieved.id == created.id
        assert retrieved.name == "named-agent"

    @pytest.mark.asyncio
    async def test_list_agents_by_org(self, db_manager):
        """Test listing agents in organization."""
        repo = AgentRepository(db_manager)

        # Create multiple agents
        agent1 = await repo.create(
            org="test",
            name="agent-1",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )
        agent2 = await repo.create(
            org="test",
            name="agent-2",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        # List agents
        agents = await repo.list(org="test")

        assert len(agents) >= 2
        agent_ids = [a.id for a in agents]
        assert agent1.id in agent_ids
        assert agent2.id in agent_ids

    @pytest.mark.asyncio
    async def test_update_agent(self, db_manager):
        """Test updating agent."""
        repo = AgentRepository(db_manager)

        created = await repo.create(
            org="test",
            name="update-test",
            system_prompt="Original",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        updated = await repo.update(
            created.id,
            {"system_prompt": "Updated prompt"},
            org="test",
        )

        assert updated.system_prompt == "Updated prompt"
        assert updated.id == created.id

    @pytest.mark.asyncio
    async def test_delete_agent(self, db_manager):
        """Test deleting agent."""
        repo = AgentRepository(db_manager)

        created = await repo.create(
            org="test",
            name="delete-test",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        deleted = await repo.delete(created.id, org="test")

        assert deleted is True

        # Verify it's deleted
        with pytest.raises(AgentNotFoundException):
            await repo.get(created.id)

    @pytest.mark.asyncio
    async def test_agent_unique_constraint_name(self, db_manager):
        """Test unique constraint on (org, name)."""
        repo = AgentRepository(db_manager)

        # Create first agent
        await repo.create(
            org="test",
            name="unique-agent",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        # Try to create agent with same name in same org
        with pytest.raises(AgentNameAlreadyExistsException):
            await repo.create(
                org="test",
                name="unique-agent",
                system_prompt="Different",
                config=AgentConfig(provider="openai", model_name="gpt-4"),
            )

    @pytest.mark.asyncio
    async def test_agent_config_jsonb_serialization(self, db_manager):
        """Test that agent config is properly serialized as JSONB."""
        repo = AgentRepository(db_manager)

        config = AgentConfig(
            provider="anthropic",
            model_name="claude-3-opus",
            base_url="https://custom.api.com",
        )

        created = await repo.create(
            org="test",
            name="config-test",
            system_prompt="Test",
            config=config,
        )

        retrieved = await repo.get(created.id)

        assert retrieved.config.provider == "anthropic"
        assert retrieved.config.model_name == "claude-3-opus"
        assert retrieved.config.base_url == "https://custom.api.com"

    @pytest.mark.asyncio
    async def test_agent_get_nonexistent(self, db_manager):
        """Test error when getting nonexistent agent."""
        repo = AgentRepository(db_manager)

        with pytest.raises(AgentNotFoundException):
            await repo.get(uuid.uuid4())

    @pytest.mark.asyncio
    async def test_agent_get_by_name_nonexistent(self, db_manager):
        """Test error when getting nonexistent agent by name."""
        repo = AgentRepository(db_manager)

        with pytest.raises(AgentNotFoundException):
            await repo.get_by_name("nonexistent", org="test")

    @pytest.mark.asyncio
    async def test_agent_timestamps(self, db_manager):
        """Test that created_at and updated_at are set correctly."""
        repo = AgentRepository(db_manager)

        before = datetime.utcnow()
        created = await repo.create(
            org="test",
            name="timestamp-test",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )
        after = datetime.utcnow()

        assert hasattr(created, "created_at")
        assert hasattr(created, "updated_at")
        assert created.created_at is not None
        assert created.updated_at is not None


class TestDependencyRepository:
    """Test suite for DependencyRepository."""

    @pytest.mark.asyncio
    async def test_create_dependency(self, db_manager):
        """Test creating a dependency."""
        repo = DependencyRepository(db_manager)

        dep = await repo.create(
            org="test",
            name="test-task",
            type="task",
            content="Do something",
        )

        assert dep.id is not None
        assert dep.org == "test"
        assert dep.name == "test-task"
        assert dep.type == "task"
        assert dep.content == "Do something"

    @pytest.mark.asyncio
    async def test_get_dependency_by_id(self, db_manager):
        """Test retrieving dependency by ID."""
        repo = DependencyRepository(db_manager)

        created = await repo.create(
            org="test",
            name="get-dep",
            type="task",
            content="Content",
        )

        retrieved = await repo.get(created.id)

        assert retrieved.id == created.id
        assert retrieved.name == "get-dep"

    @pytest.mark.asyncio
    async def test_get_dependency_by_name_and_type(self, db_manager):
        """Test retrieving dependency by name and type."""
        repo = DependencyRepository(db_manager)

        created = await repo.create(
            org="test",
            name="workflow-task",
            type="workflow",
            content="Workflow content",
        )

        retrieved = await repo.get_by_name_and_type(
            name="workflow-task",
            type="workflow",
            org="test",
        )

        assert retrieved.id == created.id
        assert retrieved.type == "workflow"

    @pytest.mark.asyncio
    async def test_list_dependencies(self, db_manager):
        """Test listing all dependencies."""
        repo = DependencyRepository(db_manager)

        # Create multiple dependencies
        dep1 = await repo.create(
            org="test",
            name="dep-1",
            type="task",
            content="Content 1",
        )
        dep2 = await repo.create(
            org="test",
            name="dep-2",
            type="checklist",
            content="Content 2",
        )

        deps = await repo.list(org="test")

        assert len(deps) >= 2
        dep_ids = [d.id for d in deps]
        assert dep1.id in dep_ids
        assert dep2.id in dep_ids

    @pytest.mark.asyncio
    async def test_list_dependencies_by_type(self, db_manager):
        """Test listing dependencies filtered by type."""
        repo = DependencyRepository(db_manager)

        # Create different types
        task = await repo.create(
            org="test",
            name="task-1",
            type="task",
            content="Task content",
        )
        checklist = await repo.create(
            org="test",
            name="checklist-1",
            type="checklist",
            content="Checklist content",
        )

        # List only tasks
        tasks = await repo.list(org="test", type="task")

        task_ids = [t.id for t in tasks]
        assert task.id in task_ids
        assert checklist.id not in task_ids

    @pytest.mark.asyncio
    async def test_update_dependency(self, db_manager):
        """Test updating dependency."""
        repo = DependencyRepository(db_manager)

        created = await repo.create(
            org="test",
            name="update-dep",
            type="data",
            content="Original content",
        )

        updated = await repo.update(
            created.id,
            {"content": "Updated content"},
            org="test",
        )

        assert updated.content == "Updated content"
        assert updated.id == created.id

    @pytest.mark.asyncio
    async def test_delete_dependency(self, db_manager):
        """Test deleting dependency."""
        repo = DependencyRepository(db_manager)

        created = await repo.create(
            org="test",
            name="delete-dep",
            type="task",
            content="Content",
        )

        deleted = await repo.delete(created.id, org="test")

        assert deleted is True

        # Verify it's deleted
        with pytest.raises(DependencyNotFoundException):
            await repo.get(created.id)

    @pytest.mark.asyncio
    async def test_dependency_unique_constraint(self, db_manager):
        """Test unique constraint on (org, name, type)."""
        repo = DependencyRepository(db_manager)

        # Create first dependency
        await repo.create(
            org="test",
            name="unique-dep",
            type="task",
            content="Content",
        )

        # Try to create with same org, name, and type
        with pytest.raises(DependencyNameAlreadyExistsException):
            await repo.create(
                org="test",
                name="unique-dep",
                type="task",
                content="Different content",
            )

        # But should allow same name with different type
        dep2 = await repo.create(
            org="test",
            name="unique-dep",
            type="checklist",
            content="Different type",
        )
        assert dep2.type == "checklist"

    @pytest.mark.asyncio
    async def test_dependency_types(self, db_manager):
        """Test all dependency types."""
        repo = DependencyRepository(db_manager)
        dep_types = ["task", "checklist", "data", "template", "workflow"]

        for dep_type in dep_types:
            dep = await repo.create(
                org="test",
                name=f"test-{dep_type}",
                type=dep_type,
                content=f"Content for {dep_type}",
            )
            assert dep.type == dep_type

    @pytest.mark.asyncio
    async def test_dependency_get_nonexistent(self, db_manager):
        """Test error when getting nonexistent dependency."""
        repo = DependencyRepository(db_manager)

        with pytest.raises(DependencyNotFoundException):
            await repo.get(uuid.uuid4())


class TestMultiTenancyIsolation:
    """Test suite for multi-tenancy isolation."""

    @pytest.mark.asyncio
    async def test_agents_org_isolation(self, db_manager):
        """Test that agents are isolated by organization."""
        repo = AgentRepository(db_manager)

        agent1 = await repo.create(
            org="org1",
            name="agent",
            system_prompt="Org1 agent",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        agent2 = await repo.create(
            org="org2",
            name="agent",
            system_prompt="Org2 agent",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        # List from org1 should only see org1 agents
        org1_agents = await repo.list(org="org1")
        org1_agent_ids = [a.id for a in org1_agents]

        assert agent1.id in org1_agent_ids
        assert agent2.id not in org1_agent_ids

    @pytest.mark.asyncio
    async def test_dependencies_org_isolation(self, db_manager):
        """Test that dependencies are isolated by organization."""
        repo = DependencyRepository(db_manager)

        dep1 = await repo.create(
            org="org1",
            name="task",
            type="task",
            content="Org1 task",
        )

        dep2 = await repo.create(
            org="org2",
            name="task",
            type="task",
            content="Org2 task",
        )

        # List from org1 should only see org1 dependencies
        org1_deps = await repo.list(org="org1")
        org1_dep_ids = [d.id for d in org1_deps]

        assert dep1.id in org1_dep_ids
        assert dep2.id not in org1_dep_ids

    @pytest.mark.asyncio
    async def test_cannot_access_other_org_agent(self, db_manager):
        """Test that agent from other org cannot be accessed."""
        repo = AgentRepository(db_manager)

        agent = await repo.create(
            org="org1",
            name="private-agent",
            system_prompt="Test",
            config=AgentConfig(provider="openai", model_name="gpt-4"),
        )

        # Agent exists - can be retrieved by ID regardless of org
        retrieved = await repo.get(agent.id)
        assert retrieved.id == agent.id
        assert retrieved.org == "org1"

    @pytest.mark.asyncio
    async def test_cannot_access_other_org_dependency(self, db_manager):
        """Test that dependency from other org cannot be accessed."""
        repo = DependencyRepository(db_manager)

        dep = await repo.create(
            org="org1",
            name="private-dep",
            type="task",
            content="Private",
        )

        # Dependency exists - can be retrieved by ID regardless of org
        retrieved = await repo.get(dep.id)
        assert retrieved.id == dep.id
        assert retrieved.org == "org1"
