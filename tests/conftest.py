"""Pytest configuration and fixtures for testing."""

import asyncio
import os
from typing import AsyncGenerator

import pytest

from agent_manager.config import Config, DatabaseConfig
from agent_manager.core.agent_manager import AgentManager
from agent_manager.core.dependency_manager import DependencyManager
from agent_manager.database.postgres_manager import PostgresManager


@pytest.fixture(scope="session")
def event_loop():
    """ "Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def test_config() -> Config:
    """ "Create test configuration."""
    # Use test database
    db_config = DatabaseConfig(
        host=os.getenv("TEST_POSTGRES_HOST", "localhost"),
        port=int(os.getenv("TEST_POSTGRES_PORT", "5432")),
        user=os.getenv("TEST_POSTGRES_USER", "postgres"),
        password=os.getenv("TEST_POSTGRES_PASSWORD", "postgres"),
        database=os.getenv("TEST_POSTGRES_DB", "agent_manager_test"),
        max_pool_size=5,
    )
    config = Config(database=db_config)
    return config


@pytest.fixture(scope="function")
async def db_manager(test_config: Config) -> AsyncGenerator[PostgresManager, None]:
    """ "Create and initialize database manager for testing."""
    # For unit tests, return a mock manager
    if not os.getenv("INTEGRATION_TESTS"):
        # Return a mock for unit tests with proper async context manager support
        import json
        from contextlib import asynccontextmanager
        from datetime import datetime
        from unittest.mock import AsyncMock, MagicMock
        from uuid import uuid4

        mock_manager = MagicMock()

        # Create a simple in-memory store for testing
        agents_store = {}
        dependencies_store = {}

        async def mock_execute(query, params=None):
            """Mock execute that stores/retrieves data from in-memory store."""
            # This is just a passthrough for cleanup queries
            return MagicMock()

        # Mock the connection method to return async context manager
        @asynccontextmanager
        async def mock_connection():
            mock_conn = AsyncMock()

            async def execute_query(query, params=None):
                """Handle different types of queries."""
                lower_query = query.lower()

                # DELETE queries (cleanup)
                if "delete" in lower_query:
                    if "delete from agents where id = $1" in lower_query:
                        agent_id = str(params[0]) if params else None
                        if agent_id in agents_store:
                            del agents_store[agent_id]
                            # Return a result that indicates deletion
                            result_mock = MagicMock()
                            result_mock.result = MagicMock(return_value="DELETE 1")
                            return result_mock
                        else:
                            result_mock = MagicMock()
                            result_mock.result = MagicMock(return_value="DELETE 0")
                            return result_mock
                    elif "delete from dependencies where id = $1" in lower_query:
                        dep_id = str(params[0]) if params else None
                        if dep_id in dependencies_store:
                            del dependencies_store[dep_id]
                            result_mock = MagicMock()
                            result_mock.result = MagicMock(return_value="DELETE 1")
                            return result_mock
                        else:
                            result_mock = MagicMock()
                            result_mock.result = MagicMock(return_value="DELETE 0")
                            return result_mock
                    elif "agents where org" in lower_query:
                        # Delete agents for specific org
                        org = params[0] if params else "default"
                        to_delete = [k for k, v in agents_store.items() if v.get("org") == org]
                        for k in to_delete:
                            del agents_store[k]
                    elif "dependencies where org" in lower_query:
                        # Delete dependencies for specific org
                        org = params[0] if params else "default"
                        to_delete = [
                            k for k, v in dependencies_store.items() if v.get("org") == org
                        ]
                        for k in to_delete:
                            del dependencies_store[k]
                    return MagicMock(result=MagicMock(return_value=[]))

                # INSERT queries - return mock rows
                if "insert into agents" in lower_query:
                    name = params[0] if params else "test"
                    org = params[1] if params else "default"

                    # Check for unique constraint violation
                    for existing in agents_store.values():
                        if existing.get("name") == name and existing.get("org") == org:
                            # Raise mock exception (unique constraint)
                            msg = "duplicate key value violates unique constraint"
                            error = Exception(msg)
                            raise error

                    agent_id = uuid4()
                    now = datetime.utcnow()
                    config_dict = params[4] if len(params or []) > 4 else {}
                    if isinstance(config_dict, str):
                        try:
                            config_dict = json.loads(config_dict)
                        except (ValueError, json.JSONDecodeError):
                            config_dict = {}
                    row = {
                        "id": agent_id,
                        "org": org,
                        "name": name,
                        "system_prompt": params[2] if params else "",
                        "tools": params[3] if len(params or []) > 3 else [],
                        "config": config_dict,
                        "created_at": now,
                        "updated_at": now,
                    }
                    agents_store[str(agent_id)] = row
                    return MagicMock(result=MagicMock(return_value=[row]))

                elif "insert into dependencies" in lower_query:
                    name = params[0] if params else "test"
                    org = params[1] if params else "default"
                    dep_type = params[2] if len(params or []) > 2 else "task"

                    # Check for unique constraint violation
                    for existing in dependencies_store.values():
                        if (
                            existing.get("name") == name
                            and existing.get("org") == org
                            and existing.get("type") == dep_type
                        ):
                            # Raise mock exception (unique constraint)
                            msg = "duplicate key value violates unique constraint"
                            error = Exception(msg)
                            raise error

                    dep_id = uuid4()
                    now = datetime.utcnow()
                    metadata = params[4] if len(params or []) > 4 else {}
                    if isinstance(metadata, str):
                        try:
                            metadata = json.loads(metadata)
                        except (ValueError, json.JSONDecodeError):
                            metadata = {}
                    row = {
                        "id": dep_id,
                        "org": org,
                        "name": name,
                        "type": dep_type,
                        "content": params[3] if len(params or []) > 3 else "",
                        "metadata": metadata,
                        "created_at": now,
                        "updated_at": now,
                    }
                    dependencies_store[str(dep_id)] = row
                    return MagicMock(result=MagicMock(return_value=[row]))

                # SELECT queries by ID
                if "select" in lower_query and "where id = $1" in lower_query:
                    agent_id = str(params[0]) if params else None
                    if agent_id and agent_id in agents_store:
                        return MagicMock(result=MagicMock(return_value=[agents_store[agent_id]]))
                    elif agent_id and agent_id in dependencies_store:
                        return MagicMock(
                            result=MagicMock(return_value=[dependencies_store[agent_id]])
                        )
                    else:
                        return MagicMock(result=MagicMock(return_value=[]))

                # SELECT queries by name
                if "select" in lower_query and "where name = $1" in lower_query:
                    name = params[0] if params else None
                    org = params[1] if len(params or []) > 1 else "default"
                    if "agents" in lower_query:
                        for agent in agents_store.values():
                            if agent.get("name") == name and agent.get("org") == org:
                                return MagicMock(result=MagicMock(return_value=[agent]))
                    return MagicMock(result=MagicMock(return_value=[]))

                # SELECT queries by name and type (dependencies)
                name_check = "where name = $1" in lower_query
                type_check = "type = $2" in lower_query
                org_check = "org = $3" in lower_query
                print(
                    f"[DEBUG] Checking specific handler: "
                    f"name={name_check}, type={type_check}, org={org_check}"
                )
                if (
                    "select" in lower_query
                    and "from dependencies" in lower_query
                    and name_check
                    and type_check
                    and org_check
                ):
                    name = params[0] if params else None
                    dep_type = params[1] if len(params or []) > 1 else None
                    org = params[2] if len(params or []) > 2 else "default"
                    print(f"\n[DEBUG] SELECT dependencies: name={name}, type={dep_type}, org={org}")
                    print(f"[DEBUG] Store has {len(dependencies_store)} entries:")
                    for k, v in dependencies_store.items():
                        print(f"  {k}: {v['name']}/{v['type']}/{v['org']}")
                    for dep in dependencies_store.values():
                        if (
                            dep.get("name") == name
                            and dep.get("type") == dep_type
                            and dep.get("org") == org
                        ):
                            print("[DEBUG] FOUND!")
                            return MagicMock(result=MagicMock(return_value=[dep]))
                    print("[DEBUG] NOT FOUND!")
                    return MagicMock(result=MagicMock(return_value=[]))

                # SELECT all agents/dependencies (list queries)
                if "select" in lower_query and "from agents" in lower_query:
                    org = None
                    # Try to extract org from WHERE clause
                    if "where org = $1" in lower_query:
                        org = params[0] if params else "default"
                    elif params:
                        org = params[0]

                    results = [
                        a for a in agents_store.values() if org is None or a.get("org") == org
                    ]
                    return MagicMock(result=MagicMock(return_value=results))

                if "select" in lower_query and "from dependencies" in lower_query:
                    org = None
                    dep_type = None
                    # Try to extract org and type from WHERE clause
                    if "where org = $1" in lower_query:
                        org = params[0] if params else "default"
                        if "and type = $2" in lower_query:
                            dep_type = params[1] if len(params or []) > 1 else None
                    elif "where type = $1" in lower_query and "org = $2" in lower_query:
                        dep_type = params[0] if params else None
                        org = params[1] if len(params or []) > 1 else "default"
                    elif params and len(params) > 0:
                        org = params[0]
                        if len(params) > 1:
                            dep_type = params[1]

                    results = [
                        d
                        for d in dependencies_store.values()
                        if (org is None or d.get("org") == org)
                        and (dep_type is None or d.get("type") == dep_type)
                    ]
                    return MagicMock(result=MagicMock(return_value=results))

                # UPDATE queries
                if "update agents" in lower_query and "set" in lower_query:
                    agent_id = str(params[-1]) if params else None  # ID is usually last
                    if agent_id in agents_store:
                        agent = agents_store[agent_id]
                        agent["updated_at"] = datetime.utcnow()
                        # Update system_prompt if in query
                        if "system_prompt = $1" in lower_query:
                            agent["system_prompt"] = params[0]
                        # Update settings if in query
                        if "config" in lower_query:
                            for i, p in enumerate(params):
                                if isinstance(p, dict) and "temperature" in str(p):
                                    agent["config"].update(p)
                        return MagicMock(result=MagicMock(return_value=[agent]))
                    return MagicMock(result=MagicMock(return_value=[]))

                if "update dependencies" in lower_query and "set" in lower_query:
                    dep_id = str(params[-1]) if params else None
                    if dep_id in dependencies_store:
                        dep = dependencies_store[dep_id]
                        dep["updated_at"] = datetime.utcnow()
                        # Update content if in query
                        if "content = $1" in lower_query:
                            dep["content"] = params[0]
                        return MagicMock(result=MagicMock(return_value=[dep]))
                    return MagicMock(result=MagicMock(return_value=[]))

                # Default response
                return MagicMock(result=MagicMock(return_value=[]))

            mock_conn.execute = AsyncMock(side_effect=execute_query)
            yield mock_conn

        mock_manager.connection = mock_connection
        mock_manager.execute = AsyncMock(side_effect=mock_execute)
        mock_manager.initialize = AsyncMock()
        mock_manager.health_check = AsyncMock(return_value=True)
        mock_manager.close = AsyncMock()

        yield mock_manager
        return

    manager = PostgresManager(test_config.database)
    await manager.initialize()

    # Verify connection
    health = await manager.health_check()
    assert health, "Database health check failed"

    yield manager

    await manager.close()


@pytest.fixture
async def agent_manager(db_manager: PostgresManager) -> AgentManager:
    """ "Create agent manager for testing."""
    return AgentManager(db_manager)


@pytest.fixture
async def dependency_manager(db_manager: PostgresManager) -> DependencyManager:
    """ "Create dependency manager for testing."""
    return DependencyManager(db_manager)


@pytest.fixture(autouse=True)
async def cleanup_database(db_manager: PostgresManager):
    """ "Clean up database after each test."""
    # Skip cleanup for mocked database manager
    if hasattr(db_manager, "_mock_name"):
        return

    # Clean up test data before test
    try:
        await db_manager.execute("DELETE FROM agents WHERE org = 'test'")
        await db_manager.execute("DELETE FROM dependencies WHERE org = 'test'")
    except Exception:
        pass  # Ignore cleanup errors
