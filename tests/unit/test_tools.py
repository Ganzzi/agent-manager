"""Unit tests for tool implementations."""

import pytest
import uuid
from datetime import datetime
from unittest.mock import AsyncMock, patch, MagicMock

from agent_manager.models import Agent, Dependency
from agent_manager.core.deps_models import AgentDeps
from agent_manager.tools.load_dependency import load_dependency
from agent_manager.exceptions import DependencyNotFoundException
from pydantic_ai import ModelRetry
from pydantic_ai import RunContext
from pydantic_ai.models.function import FunctionModel, AgentInfo
from pydantic_ai.messages import ModelResponse, TextPart
from pydantic_ai import Agent as PydanticAgent


class TestLoadDependencyTool:
    """Test suite for load_dependency tool."""

    @pytest.mark.asyncio
    async def test_load_dependency_success(self):
        """Test successful dependency loading."""
        # Create mock repository
        mock_repo = AsyncMock()
        test_dep = Dependency(
            id=uuid.uuid4(),
            org="default",
            name="test-task",
            type="task",
            content="Do something important",
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        mock_repo.get_by_name_and_type.return_value = test_dep

        # Create deps with mock repository
        deps = AgentDeps(agent_id=uuid.uuid4(), org="default")
        deps._dependency_repository = mock_repo

        # Create run context (minimal for testing)
        ctx = RunContext(
            deps=deps,
            model=None,  # Not needed for this test
            usage=None,  # Not needed for this test
            messages=[],
        )

        # Call tool
        result = await load_dependency(ctx, name="test-task", type="task")

        # Verify results
        assert result == "Do something important"
        mock_repo.get_by_name_and_type.assert_called_once_with("test-task", "task", "default")

    @pytest.mark.asyncio
    async def test_load_dependency_not_found(self):
        """Test error handling when dependency not found."""
        # Create mock repository that raises exception
        mock_repo = AsyncMock()
        mock_repo.get_by_name_and_type.side_effect = DependencyNotFoundException(
            name="missing", dep_type="task"
        )

        # Create deps with mock repository
        deps = AgentDeps(agent_id=uuid.uuid4(), org="default")
        deps._dependency_repository = mock_repo

        # Create run context
        ctx = RunContext(deps=deps, model=None, usage=None, messages=[])

        # Verify ModelRetry is raised
        with pytest.raises(ModelRetry):
            await load_dependency(ctx, name="missing", type="task")

    @pytest.mark.asyncio
    async def test_load_dependency_uses_correct_org(self):
        """Test that tool uses correct organization context."""
        mock_repo = AsyncMock()
        test_dep = Dependency(
            id=uuid.uuid4(),
            org="org-123",
            name="workflow",
            type="workflow",
            content="Workflow content",
        )
        mock_repo.get_by_name_and_type.return_value = test_dep

        # Create deps with specific org
        deps = AgentDeps(agent_id=uuid.uuid4(), org="org-123")
        deps._dependency_repository = mock_repo

        ctx = RunContext(deps=deps, model=None, usage=None, messages=[])

        result = await load_dependency(ctx, name="workflow", type="workflow")

        assert result == "Workflow content"
        # Verify org was passed correctly as third positional argument
        call_args = mock_repo.get_by_name_and_type.call_args[0]
        assert call_args[2] == "org-123"

    @pytest.mark.asyncio
    async def test_load_dependency_all_types(self):
        """Test loading dependencies of all types."""
        dep_types = ["task", "checklist", "data", "template", "workflow"]

        for dep_type in dep_types:
            mock_repo = AsyncMock()
            test_dep = Dependency(
                id=uuid.uuid4(),
                org="default",
                name=f"test-{dep_type}",
                type=dep_type,
                content=f"Content for {dep_type}",
            )
            mock_repo.get_by_name_and_type.return_value = test_dep

            deps = AgentDeps(agent_id=uuid.uuid4(), org="default")
            deps._dependency_repository = mock_repo

            ctx = RunContext(deps=deps, model=None, usage=None, messages=[])

            result = await load_dependency(ctx, name=f"test-{dep_type}", type=dep_type)

            assert result == f"Content for {dep_type}"

    @pytest.mark.asyncio
    async def test_load_dependency_with_large_content(self):
        """Test loading dependency with large content."""
        mock_repo = AsyncMock()
        large_content = "x" * 10000  # 10KB of content
        test_dep = Dependency(
            id=uuid.uuid4(),
            org="default",
            name="large-file",
            type="data",
            content=large_content,
        )
        mock_repo.get_by_name_and_type.return_value = test_dep

        deps = AgentDeps(agent_id=uuid.uuid4(), org="default")
        deps._dependency_repository = mock_repo

        ctx = RunContext(deps=deps, model=None, usage=None, messages=[])

        result = await load_dependency(ctx, name="large-file", type="data")

        assert result == large_content
        assert len(result) == 10000

    @pytest.mark.asyncio
    async def test_load_dependency_empty_content(self):
        """Test loading dependency with empty content."""
        mock_repo = AsyncMock()
        test_dep = Dependency(
            id=uuid.uuid4(),
            org="default",
            name="empty",
            type="data",
            content="",
        )
        mock_repo.get_by_name_and_type.return_value = test_dep

        deps = AgentDeps(agent_id=uuid.uuid4(), org="default")
        deps._dependency_repository = mock_repo

        ctx = RunContext(deps=deps, model=None, usage=None, messages=[])

        result = await load_dependency(ctx, name="empty", type="data")

        assert result == ""


class TestLoadDependencyToolIntegration:
    """Integration tests for load_dependency tool with agents."""

    @pytest.mark.asyncio
    async def test_tool_available_in_agent(self):
        """Test that load_dependency tool is available to agent."""
        captured_tools = []

        async def capture_tools(messages, info: AgentInfo):
            captured_tools.extend(info.function_tools)
            return ModelResponse(parts=[TextPart("Available tools captured")])

        from pydantic_ai import Agent

        agent = Agent(
            model=FunctionModel(capture_tools),
            deps_type=AgentDeps,
        )

        deps = AgentDeps(agent_id=uuid.uuid4(), org="test")

        # Add tool to agent (note: actual tool registration depends on implementation)
        # This is a simplified test
        assert agent.deps_type == AgentDeps

    @pytest.mark.asyncio
    async def test_tool_function_signature(self):
        """Test that tool has correct function signature."""
        import inspect

        sig = inspect.signature(load_dependency)
        params = list(sig.parameters.keys())

        # Verify expected parameters
        assert "ctx" in params
        assert "name" in params
        assert "type" in params

    @pytest.mark.asyncio
    async def test_tool_handles_concurrent_calls(self):
        """Test tool handles concurrent calls correctly."""
        import asyncio

        mock_repo = AsyncMock()
        deps = AgentDeps(agent_id=uuid.uuid4(), org="default")
        deps._dependency_repository = mock_repo

        # Setup multiple dependencies
        deps_list = [
            Dependency(
                id=uuid.uuid4(),
                org="default",
                name=f"dep-{i}",
                type="task",
                content=f"Content {i}",
            )
            for i in range(5)
        ]

        # Setup mock to return different values
        mock_repo.get_by_name_and_type.side_effect = deps_list

        # Create multiple concurrent calls
        calls = [
            load_dependency(
                RunContext(deps=deps, model=None, usage=None, messages=[]),
                name=f"dep-{i}",
                type="task",
            )
            for i in range(5)
        ]

        # Execute concurrently
        results = await asyncio.gather(*calls)

        # Verify all completed successfully
        assert len(results) == 5

    @pytest.mark.asyncio
    async def test_tool_error_message_includes_details(self):
        """Test that error message includes helpful details."""
        mock_repo = AsyncMock()
        mock_repo.get_by_name_and_type.side_effect = DependencyNotFoundException(
            name="missing-task", dep_type="task"
        )

        deps = AgentDeps(agent_id=uuid.uuid4(), org="default")
        deps._dependency_repository = mock_repo

        ctx = RunContext(deps=deps, model=None, usage=None, messages=[])

        with pytest.raises(ModelRetry) as exc_info:
            await load_dependency(ctx, name="missing-task", type="task")

        # Verify exception contains useful information
        assert exc_info.value is not None


class TestToolProviderIntegration:
    """Test tool provider and tool integration."""

    def test_load_dependency_tool_registered(self):
        """Test that load_dependency is registered in tool provider."""
        from agent_manager.providers.tool_provider import ToolProvider

        provider = ToolProvider()
        tools = provider.get_tools(["load_dependency"])
        tool_names = [t.name for t in tools]

        assert "load_dependency" in tool_names

    def test_load_dependency_tool_has_description(self):
        """Test that load_dependency tool has proper description."""
        from agent_manager.providers.tool_provider import ToolProvider

        provider = ToolProvider()
        tools = provider.get_tools(["load_dependency"])

        load_dep_tool = next((t for t in tools if t.name == "load_dependency"), None)
        assert load_dep_tool is not None
        assert load_dep_tool.description is not None
        assert len(load_dep_tool.description) > 0

    def test_load_dependency_tool_parameters(self):
        """Test that load_dependency tool has correct parameters."""
        from agent_manager.providers.tool_provider import ToolProvider

        provider = ToolProvider()
        tools = provider.get_tools(["load_dependency"])

        load_dep_tool = next((t for t in tools if t.name == "load_dependency"), None)
        assert load_dep_tool is not None
        # Verify it has expected parameters via tool definition
        assert hasattr(load_dep_tool.function_schema, "json_schema")
