"""Unit tests for DependencyManager."""

from uuid import UUID

import pytest

from agent_manager.core.dependency_manager import DependencyManager
from agent_manager.exceptions import DependencyNotFoundException


@pytest.mark.asyncio
async def test_create_dependency(dependency_manager: DependencyManager):
    """Test creating a new dependency."""
    dep_id = await dependency_manager.create(
        name="test-dep",
        type="data",
        content="# Test Content\n\nThis is a test.",
        org="test",
        metadata={"version": "1.0"},
    )

    assert isinstance(dep_id, UUID)


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires PostgreSQL test database - run with INTEGRATION_TESTS=1")
async def test_get_dependency(dependency_manager: DependencyManager):
    """Test getting a dependency by name and type."""
    # Create dependency
    await dependency_manager.create(
        name="test-dep-get",
        type="task",
        content="Complete the task.",
        org="test",
    )

    # Get dependency
    dep = await dependency_manager.get("test-dep-get", "task", org="test")

    assert dep.name == "test-dep-get"
    assert dep.type == "task"
    assert dep.content == "Complete the task."


@pytest.mark.asyncio
async def test_get_dependency_by_id(dependency_manager: DependencyManager):
    """Test getting a dependency by ID."""
    # Create dependency
    dep_id = await dependency_manager.create(
        name="test-dep-id",
        type="checklist",
        content="- [ ] Item 1\n- [ ] Item 2",
        org="test",
    )

    # Get by ID
    dep = await dependency_manager.get_by_id(dep_id)

    assert dep.id == dep_id
    assert dep.name == "test-dep-id"
    assert dep.type == "checklist"


@pytest.mark.asyncio
async def test_list_dependencies(dependency_manager: DependencyManager):
    """Test listing dependencies."""
    # Create multiple dependencies
    for i in range(3):
        await dependency_manager.create(
            name=f"test-dep-list-{i}",
            type="data",
            content=f"Content {i}",
            org="test",
        )

    # List dependencies
    deps = await dependency_manager.list(org="test")

    assert len(deps) >= 3
    assert all(dep.org == "test" for dep in deps)


@pytest.mark.asyncio
async def test_list_dependencies_by_type(dependency_manager: DependencyManager):
    """Test listing dependencies filtered by type."""
    # Create dependencies of different types
    await dependency_manager.create(name="task-1", type="task", content="Task", org="test")
    await dependency_manager.create(name="data-1", type="data", content="Data", org="test")
    await dependency_manager.create(name="task-2", type="task", content="Task", org="test")

    # List only tasks
    tasks = await dependency_manager.list(org="test", type="task")

    assert len(tasks) >= 2
    assert all(dep.type == "task" for dep in tasks)


@pytest.mark.asyncio
async def test_update_dependency(dependency_manager: DependencyManager):
    """Test updating a dependency."""
    # Create dependency
    dep_id = await dependency_manager.create(
        name="test-dep-update",
        type="template",
        content="Original template",
        org="test",
    )

    # Update dependency
    updated = await dependency_manager.update(dep_id, content="Updated template")

    assert updated is True

    # Verify update
    dep = await dependency_manager.get_by_id(dep_id)
    assert dep.content == "Updated template"


@pytest.mark.asyncio
async def test_delete_dependency(dependency_manager: DependencyManager):
    """Test deleting a dependency."""
    # Create dependency
    dep_id = await dependency_manager.create(
        name="test-dep-delete",
        type="workflow",
        content="workflow: test",
        org="test",
    )

    # Delete dependency
    deleted = await dependency_manager.delete(dep_id)
    assert deleted is True

    # Verify deletion
    with pytest.raises(DependencyNotFoundException):
        await dependency_manager.get_by_id(dep_id)


@pytest.mark.asyncio
async def test_dependency_not_found(dependency_manager: DependencyManager):
    """Test getting non-existent dependency raises exception."""
    fake_uuid = UUID("00000000-0000-0000-0000-000000000000")

    with pytest.raises(DependencyNotFoundException):
        await dependency_manager.get_by_id(fake_uuid)
