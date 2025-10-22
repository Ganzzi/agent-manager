"""
Model provider module for mapping model names to pydantic-ai model instances.
Supports OpenAI, Anthropic, Google, and XAI providers.
"""

import os
import logging
from typing import Dict, Type, Optional
from dotenv import load_dotenv

from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.providers.anthropic import AnthropicProvider
from pydantic_ai.providers.grok import GrokProvider
from pydantic_ai.providers.google import GoogleProvider

from agent_manager.models.agent import AgentConfig
from agent_manager.exceptions import ModelProviderException

load_dotenv()
logger = logging.getLogger(__name__)

# Mapping of providers to their model classes
PROVIDER_MODEL_CLASS_MAPPING: Dict[str, Type[Model]] = {
    "openai": OpenAIChatModel,
    "anthropic": AnthropicModel,
    "google": GoogleModel,
    "xai": OpenAIChatModel,  # XAI uses OpenAI-compatible API
}

# Mapping of providers to their provider classes
PROVIDER_CLASS_MAPPING = {
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "google": GoogleProvider,
    "xai": GrokProvider,
}


class ModelProvider:
    """
    Provides model instances based on agent configuration.
    Maps agent configs to their respective LLM providers and models.
    """

    def __init__(self) -> None:
        """Initialize the ModelProvider."""
        logger.debug("ModelProvider initialized")

    def get_model(self, agent_config: AgentConfig) -> Model:
        """
        Get a model instance based on the agent configuration.

        Args:
            agent_config: Agent configuration with provider and model details

        Returns:
            An instance of the requested model

        Raises:
            ModelProviderException: If provider is not supported or configuration is invalid
        """
        provider_name = agent_config.provider
        model_name = agent_config.model_name

        logger.debug(f"Getting model for provider '{provider_name}', model '{model_name}'")

        # Get model class
        model_class = PROVIDER_MODEL_CLASS_MAPPING.get(provider_name)
        if not model_class:
            raise ModelProviderException(
                f"Provider '{provider_name}' is not supported. "
                f"Supported providers: {list(PROVIDER_MODEL_CLASS_MAPPING.keys())}"
            )

        # Get API key
        api_key: Optional[str] = None
        if agent_config.api_key_env_var:
            api_key = os.getenv(agent_config.api_key_env_var)
            if not api_key:
                logger.warning(
                    f"API key environment variable '{agent_config.api_key_env_var}' is not set"
                )

        # Get base URL
        base_url = agent_config.base_url

        # Get provider class
        provider_class = PROVIDER_CLASS_MAPPING.get(provider_name)

        try:
            # Create provider with API key and optional base URL
            if api_key and provider_class:
                if base_url:
                    provider = provider_class(api_key=api_key, base_url=base_url)
                    logger.debug(
                        f"Created provider '{provider_name}' with custom base_url: {base_url}"
                    )
                else:
                    provider = provider_class(api_key=api_key)
                    logger.debug(f"Created provider '{provider_name}' with API key")

                return model_class(model_name, provider=provider)
            else:
                # Use default provider (will use environment variables)
                logger.debug(f"Creating model '{model_name}' with default provider settings")
                return model_class(model_name)

        except Exception as e:
            raise ModelProviderException(
                f"Failed to create model '{model_name}' for provider '{provider_name}': {e}"
            ) from e
