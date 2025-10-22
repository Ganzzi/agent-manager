"""
Agent provider module for building pydantic-ai Agent instances.
Combines model and tool providers to create configured agents.
"""

import logging
from typing import Optional, Any, Dict

from pydantic_ai import Agent

from agent_manager.core.deps_models import AgentDeps
from agent_manager.models.agent import AgentConfig
from agent_manager.providers.model_provider import ModelProvider
from agent_manager.providers.tool_provider import ToolProvider
from agent_manager.exceptions import AgentConfigException

logger = logging.getLogger(__name__)


class AgentProvider:
    """
    Provides configured Agent instances ready for execution.
    Integrates model and tool providers to build complete agents.
    """

    def __init__(
        self,
        model_provider: Optional[ModelProvider] = None,
        tool_provider: Optional[ToolProvider] = None,
    ):
        """
        Initialize the AgentProvider.

        Args:
            model_provider: Optional ModelProvider instance. Creates new if not provided.
            tool_provider: Optional ToolProvider instance. Creates new if not provided.
        """
        self.model_provider = model_provider or ModelProvider()
        self.tool_provider = tool_provider or ToolProvider()
        logger.debug("AgentProvider initialized")

    def build_agent(
        self,
        system_prompt: str,
        agent_config: AgentConfig,
        tools: list[str],
        **kwargs: Any,
    ) -> Agent[AgentDeps, Any]:
        """
        Build a configured Agent instance.

        Args:
            system_prompt: System prompt defining agent behavior
            agent_config: Agent configuration with provider and model settings
            tools: List of tool names to make available to the agent
            **kwargs: Additional arguments to pass to Agent constructor.
                     Can include 'model' to override the model from agent_config.

        Returns:
            Configured Agent instance

        Raises:
            AgentConfigException: If agent building fails
        """
        try:
            # Allow model to be overridden via kwargs (useful for testing)
            model = kwargs.pop("model", None) or self.model_provider.get_model(agent_config)
            logger.debug(f"Built model: {agent_config.provider}:{agent_config.model_name}")

            # Get tools from provider
            tool_instances = self.tool_provider.get_tools(tools) if tools else []
            logger.debug(f"Loaded {len(tool_instances)} tools: {tools}")

            # Build agent
            agent = Agent(
                model=model,
                deps_type=AgentDeps,
                model_settings=agent_config.settings,
                system_prompt=system_prompt,
                tools=tool_instances,
                **kwargs,
            )

            logger.info(
                f"Built agent with {agent_config.provider}:{agent_config.model_name}, "
                f"{len(tool_instances)} tools"
            )

            return agent

        except Exception as e:
            raise AgentConfigException(f"Failed to build agent: {e}") from e
