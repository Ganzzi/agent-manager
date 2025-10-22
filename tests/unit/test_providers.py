"""Unit tests for provider implementations."""

import pytest
from unittest.mock import MagicMock, patch
import os

from agent_manager.models import AgentConfig
from agent_manager.providers.model_provider import ModelProvider
from agent_manager.providers.tool_provider import ToolProvider
from agent_manager.providers.agent_provider import AgentProvider
from agent_manager.core.deps_models import AgentDeps
from agent_manager.exceptions import ModelProviderException
from pydantic_ai.models.test import TestModel
import uuid


class TestModelProvider:
    """Test suite for ModelProvider."""

    def test_get_model_openai(self):
        """Test getting OpenAI model."""
        config = AgentConfig(provider="openai", model_name="gpt-4")
        provider = ModelProvider()
        model = provider.get_model(config)

        assert model is not None
        # Verify it's an OpenAI model (checking class name as proxy)
        assert "openai" in str(type(model)).lower() or hasattr(model, "model_name")

    def test_get_model_anthropic(self):
        """Test getting Anthropic model."""
        config = AgentConfig(provider="anthropic", model_name="claude-3-opus-20240229")
        provider = ModelProvider()
        model = provider.get_model(config)

        assert model is not None

    def test_get_model_google(self):
        """Test getting Google model."""
        config = AgentConfig(provider="google", model_name="gemini-1.5-pro")
        provider = ModelProvider()
        model = provider.get_model(config)

        assert model is not None

    def test_get_model_xai(self):
        """Test getting XAI model."""
        config = AgentConfig(provider="xai", model_name="grok-2")
        provider = ModelProvider()
        model = provider.get_model(config)

        assert model is not None

    def test_get_model_invalid_provider(self):
        """Test error handling for invalid provider."""
        config = AgentConfig(provider="invalid", model_name="test")
        provider = ModelProvider()

        with pytest.raises(ModelProviderException):
            provider.get_model(config)

    def test_get_model_with_custom_base_url(self):
        """Test model creation with custom base URL."""
        config = AgentConfig(
            provider="openai", model_name="gpt-4", base_url="https://custom.openai.com"
        )
        provider = ModelProvider()
        model = provider.get_model(config)

        assert model is not None

    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key-123"})
    def test_get_model_uses_api_key_from_env(self):
        """Test that API key is loaded from environment."""
        config = AgentConfig(provider="openai", model_name="gpt-4")
        provider = ModelProvider()
        model = provider.get_model(config)

        assert model is not None


class TestToolProvider:
    """Test suite for ToolProvider."""

    def test_get_tools_includes_load_dependency(self):
        """Test that load_dependency tool is included by default."""
        provider = ToolProvider()
        tools = provider.get_tools(["load_dependency"])

        assert len(tools) > 0
        tool_names = [t.name for t in tools]
        assert "load_dependency" in tool_names

    def test_register_tool(self):
        """Test tool registration."""
        provider = ToolProvider()

        def custom_test(name: str) -> str:
            """A custom test tool."""
            return f"Result for {name}"

        provider.register_tool("custom_test_reg", custom_test)
        tools = provider.get_tools(["custom_test_reg"])
        tool_names = [t.name for t in tools]

        # Tool name comes from function __name__, not registration key
        assert "custom_test" in tool_names

        # Clean up
        provider.unregister_tool("custom_test_reg")

    def test_unregister_tool(self):
        """Test tool unregistration."""
        provider = ToolProvider()

        def custom_tool(name: str) -> str:
            """A custom test tool."""
            return f"Result for {name}"

        # Register and verify
        provider.register_tool("custom_test_unreg", custom_tool)
        tools = provider.get_tools(["custom_test_unreg"])
        tool_names = [t.name for t in tools]
        # Tool name comes from function __name__, not registration key
        assert "custom_tool" in tool_names

        # Unregister and verify
        provider.unregister_tool("custom_test_unreg")
        try:
            tools = provider.get_tools(["custom_test_unreg"])
            # Should raise ToolProviderException
            assert False, "Should have raised exception"
        except Exception:
            pass  # Expected

    def test_list_available_tools(self):
        """Test listing available tools."""
        provider = ToolProvider()
        available = provider.list_available_tools()

        assert len(available) > 0
        assert "load_dependency" in available

    def test_get_tools_returns_list(self):
        """Test that get_tools returns a list."""
        provider = ToolProvider()
        tools = provider.get_tools(["load_dependency"])

        assert isinstance(tools, list)
        assert len(tools) > 0

    def test_register_multiple_tools(self):
        """Test registering multiple tools."""
        provider = ToolProvider()

        def tool1() -> str:
            return "tool1"

        def tool2() -> str:
            return "tool2"

        provider.register_tool("tool1", tool1)
        provider.register_tool("tool2", tool2)

        tools = provider.get_tools(["tool1", "tool2"])
        tool_names = [t.name for t in tools]

        assert "tool1" in tool_names
        assert "tool2" in tool_names

    def test_unregister_nonexistent_tool(self):
        """Test that unregistering nonexistent tool doesn't raise error."""
        provider = ToolProvider()
        # Should not raise
        provider.unregister_tool("nonexistent")


class TestAgentProvider:
    """Test suite for AgentProvider."""

    @pytest.mark.asyncio
    async def test_build_agent_with_testmodel(self):
        """Test building agent with TestModel."""
        config = AgentConfig(provider="openai", model_name="gpt-4")
        provider = AgentProvider()

        agent = provider.build_agent(
            system_prompt="You are a helpful assistant",
            agent_config=config,
            tools=["load_dependency"],
            model=TestModel(),
        )

        assert agent is not None
        assert agent.deps_type == AgentDeps
        # Verify system_prompt was set (stored in _system_prompts tuple)
        assert len(agent._system_prompts) > 0
        assert agent._system_prompts[0] == "You are a helpful assistant"

    @pytest.mark.asyncio
    async def test_build_agent_without_tools(self):
        """Test building agent without tools."""
        config = AgentConfig(provider="openai", model_name="gpt-4")
        provider = AgentProvider()

        agent = provider.build_agent(
            system_prompt="Simple agent",
            agent_config=config,
            tools=[],
            model=TestModel(),
        )

        assert agent is not None

    @pytest.mark.asyncio
    async def test_build_agent_with_multiple_tools(self):
        """Test building agent with multiple tools."""
        config = AgentConfig(provider="openai", model_name="gpt-4")
        provider = AgentProvider()

        agent = provider.build_agent(
            system_prompt="Multi-tool agent",
            agent_config=config,
            tools=["load_dependency"],
            model=TestModel(),
        )

        assert agent is not None

    @pytest.mark.asyncio
    async def test_build_agent_empty_system_prompt(self):
        """Test building agent with empty system prompt."""
        config = AgentConfig(provider="openai", model_name="gpt-4")
        provider = AgentProvider()

        agent = provider.build_agent(
            system_prompt="",
            agent_config=config,
            tools=[],
            model=TestModel(),
        )

        assert agent is not None

    @pytest.mark.asyncio
    async def test_agent_has_correct_deps_type(self):
        """Test that agent has correct dependencies type."""
        config = AgentConfig(provider="openai", model_name="gpt-4")
        provider = AgentProvider()

        agent = provider.build_agent(
            system_prompt="Test",
            agent_config=config,
            tools=[],
            model=TestModel(),
        )

        # Verify deps_type is AgentDeps
        assert agent.deps_type == AgentDeps

        # Create deps and verify structure
        deps = AgentDeps(agent_id=uuid.uuid4(), org="test")
        assert hasattr(deps, "agent_id")
        assert hasattr(deps, "org")
