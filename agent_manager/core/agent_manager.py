"""Agent manager for dynamic agent lifecycle operations."""

import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic_ai.messages import ModelMessage

from agent_manager.database.postgres_manager import PostgresManager
from agent_manager.database.agent_repository import AgentRepository
from agent_manager.database.dependency_repository import DependencyRepository
from agent_manager.models.agent import Agent, AgentConfig
from agent_manager.providers.agent_provider import AgentProvider
from agent_manager.providers.model_provider import ModelProvider
from agent_manager.providers.tool_provider import ToolProvider
from agent_manager.core.deps_models import AgentDeps
from agent_manager.exceptions import AgentManagerException

# Import to register built-in tools
import agent_manager.tools  # noqa: F401

logger = logging.getLogger(__name__)


class AgentManager:
    """
    Core manager for AI agent lifecycle operations.

    Provides high-level API for creating, reading, updating, deleting,
    and running agents dynamically from database storage.
    """

    def __init__(
        self,
        db_manager: PostgresManager,
        model_provider: Optional[ModelProvider] = None,
        tool_provider: Optional[ToolProvider] = None,
    ):
        """
        Initialize agent manager.

        Args:
            db_manager: PostgreSQL connection manager
            model_provider: Optional custom model provider
            tool_provider: Optional custom tool provider
        """
        self.db_manager = db_manager
        self.agent_repository = AgentRepository(db_manager)
        self.dependency_repository = DependencyRepository(db_manager)

        # Initialize providers
        self.model_provider = model_provider or ModelProvider()
        self.tool_provider = tool_provider or ToolProvider()
        self.agent_provider = AgentProvider(self.model_provider, self.tool_provider)

        logger.debug("AgentManager initialized")

    async def create(
        self,
        name: str,
        system_prompt: str,
        provider: str,
        model_name: str,
        org: str = "default",
        tools: Optional[List[str]] = None,
        settings: Optional[Dict[str, Any]] = None,
        api_key_env_var: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> UUID:
        """
        Create a new agent and store in database.

        Args:
            name: Agent name (unique per org)
            system_prompt: System prompt defining agent behavior
            provider: LLM provider (openai, anthropic, google, xai)
            model_name: Model name within the provider
            org: Organization identifier
            tools: List of tool names available to agent
            settings: Model-specific settings (temperature, max_tokens, etc.)
            api_key_env_var: Environment variable name for API key
            base_url: Custom base URL for API

        Returns:
            UUID of created agent

        Example:
            ```python
            agent_id = await manager.create(
                name="assistant",
                system_prompt="You are a helpful AI assistant.",
                provider="openai",
                model_name="gpt-4",
                tools=["load_dependency"],
                settings={"temperature": 0.7},
                api_key_env_var="OPENAI_API_KEY",
            )
            ```
        """
        logger.info(f"Creating agent '{name}' in org '{org}'")

        # Build config
        config = AgentConfig(
            provider=provider,
            model_name=model_name,
            settings=settings,
            api_key_env_var=api_key_env_var,
            base_url=base_url,
        )

        # Create in database
        agent = await self.agent_repository.create(
            name=name,
            system_prompt=system_prompt,
            config=config,
            org=org,
            tools=tools,
        )

        logger.info(f"Created agent '{name}' with ID {agent.id}")
        return agent.id

    async def get(self, agent_id: UUID) -> Agent:
        """
        Get agent by ID.

        Args:
            agent_id: Agent UUID

        Returns:
            Agent model
        """
        return await self.agent_repository.get(agent_id)

    async def get_by_name(self, name: str, org: str = "default") -> Agent:
        """
        Get agent by name and org.

        Args:
            name: Agent name
            org: Organization identifier

        Returns:
            Agent model
        """
        return await self.agent_repository.get_by_name(name, org)

    async def list(self, org: str = "default", offset: int = 0, limit: int = 100) -> List[Agent]:
        """
        List agents with pagination.

        Args:
            org: Organization identifier
            offset: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of agents
        """
        return await self.agent_repository.list_all(org, offset, limit)

    async def update(self, agent_id: UUID, **fields: Any) -> bool:
        """
        Update agent fields.

        Args:
            agent_id: Agent UUID
            **fields: Field names and values to update
                     (name, system_prompt, tools, config)

        Returns:
            True if agent was updated, False otherwise

        Example:
            ```python
            await manager.update(
                agent_id=agent_id,
                system_prompt="You are a very helpful assistant.",
                settings={"temperature": 0.8},
            )
            ```
        """
        logger.info(f"Updating agent {agent_id}")

        # If settings are provided, we need to merge with existing config
        if "settings" in fields and "config" not in fields:
            agent = await self.agent_repository.get(agent_id)
            config = agent.config
            config.settings = fields.pop("settings")
            fields["config"] = config

        await self.agent_repository.update(agent_id, fields, org="default")
        return True

    async def delete(self, agent_id: UUID) -> bool:
        """
        Delete an agent.

        Args:
            agent_id: Agent UUID

        Returns:
            True if agent was deleted, False otherwise
        """
        logger.info(f"Deleting agent {agent_id}")
        return await self.agent_repository.delete(agent_id)

    async def run(
        self,
        agent_id: UUID,
        user_prompt: str,
        message_history: Optional[List[ModelMessage]] = None,
        output_type: Optional[type] = None,
    ) -> tuple[Any, List[ModelMessage]]:
        """
        Dynamically load and run an agent.

        This method:
        1. Loads agent configuration from database
        2. Builds a pydantic-ai Agent instance with proper model and tools
        3. Initializes v0.2 services if tools require them (memory, docs, etc.)
        4. Executes the agent with the user prompt
        5. Cleans up external services
        6. Returns the result and updated message history

        Args:
            agent_id: Agent UUID
            user_prompt: User prompt to send to agent
            message_history: Optional conversation history
            output_type: Optional output type for structured responses

        Returns:
            Tuple of (output, message_history)

        Example:
            ```python
            result, messages = await manager.run(
                agent_id=agent_id,
                user_prompt="Hello, how can you help me?",
            )
            print(result)
            ```
        """
        # v0.2 services (initialized conditionally)
        agent_mem = None
        context_bridge = None
        doc_vault = None

        try:
            # Load agent from database
            agent_model = await self.agent_repository.get(agent_id)
            logger.info(f"Running agent '{agent_model.name}' (ID: {agent_id})")

            # v0.2: Initialize external services if memory/documentation tools are used
            if self._requires_v02_services(agent_model.tools):
                logger.debug(f"Agent {agent_id} requires v0.2 services, initializing...")
                
                # Initialize memory service (agent-reminiscence)
                if "memory_get_active" in agent_model.tools or "memory_create" in agent_model.tools or "memory_search" in agent_model.tools:
                    try:
                        from agent_reminiscence import AgentMem
                        from agent_reminiscence.config import get_config
                        
                        agent_mem = AgentMem(config=get_config())
                        await agent_mem.initialize()
                        logger.debug(f"AgentMem initialized for agent {agent_id}")
                    except ImportError:
                        logger.warning("agent-reminiscence not installed, memory tools unavailable")
                    except Exception as e:
                        logger.error(f"Failed to initialize AgentMem: {e}")

                # Initialize documentation service (context-bridge)
                if "documentation_find" in agent_model.tools or "documentation_search" in agent_model.tools:
                    try:
                        from context_bridge import ContextBridge
                        
                        context_bridge = ContextBridge()
                        await context_bridge.initialize()
                        logger.debug(f"ContextBridge initialized for agent {agent_id}")
                    except ImportError:
                        logger.warning("context-bridge not installed, documentation tools unavailable")
                    except Exception as e:
                        logger.error(f"Failed to initialize ContextBridge: {e}")

                # Initialize document service (docvault-sdk)
                if "document_upload" in agent_model.tools or "document_download" in agent_model.tools or "document_delete" in agent_model.tools:
                    try:
                        from docvault_sdk import DocVaultSDK
                        
                        doc_vault = DocVaultSDK()
                        logger.debug(f"DocVaultSDK initialized for agent {agent_id}")
                    except ImportError:
                        logger.warning("docvault-sdk not installed, document tools unavailable")
                    except Exception as e:
                        logger.error(f"Failed to initialize DocVaultSDK: {e}")

            # Build pydantic-ai Agent instance
            agent = self.agent_provider.build_agent(
                system_prompt=agent_model.system_prompt,
                agent_config=agent_model.config,
                tools=agent_model.tools,
            )

            # Create dependencies with v0.2 services
            deps = AgentDeps(
                agent_id=agent_id,
                org=agent_model.org,
                _dependency_repository=self.dependency_repository,
                _agent_mem=agent_mem,
                _context_bridge=context_bridge,
                _doc_vault=doc_vault,
            )

            # Run agent
            if output_type:
                result = await agent.run(
                    user_prompt,
                    deps=deps,
                    output_type=output_type,
                    message_history=message_history,
                )
            else:
                result = await agent.run(
                    user_prompt,
                    deps=deps,
                    message_history=message_history,
                )

            # Extract output and messages
            output = result.data
            messages = result.all_messages()

            logger.info(
                f"Agent '{agent_model.name}' completed successfully "
                f"({len(messages)} messages exchanged)"
            )

            return output, messages

        except Exception as e:
            logger.error(f"Failed to run agent {agent_id}: {e}")
            raise AgentManagerException(f"Agent execution failed: {e}") from e

        finally:
            # v0.2: Cleanup external services
            if agent_mem:
                try:
                    if hasattr(agent_mem, 'close'):
                        await agent_mem.close()
                    logger.debug(f"AgentMem cleanup completed for agent {agent_id}")
                except Exception as e:
                    logger.error(f"Error cleaning up AgentMem: {e}")

            if context_bridge:
                try:
                    if hasattr(context_bridge, 'close'):
                        await context_bridge.close()
                    logger.debug(f"ContextBridge cleanup completed for agent {agent_id}")
                except Exception as e:
                    logger.error(f"Error cleaning up ContextBridge: {e}")

            if doc_vault:
                try:
                    if hasattr(doc_vault, 'close'):
                        await doc_vault.close()
                    logger.debug(f"DocVaultSDK cleanup completed for agent {agent_id}")
                except Exception as e:
                    logger.error(f"Error cleaning up DocVaultSDK: {e}")

    def _requires_v02_services(self, tools: List[str]) -> bool:
        """
        Check if agent requires v0.2 services based on tools.

        Args:
            tools: List of tool names available to agent

        Returns:
            True if any v0.2 tools are present
        """
        v02_tools = {
            "memory_get_active",
            "memory_create",
            "memory_update_sections",
            "memory_search",
            "documentation_find",
            "documentation_search",
            "document_upload",
            "document_download",
            "document_delete",
        }
        return any(tool in v02_tools for tool in tools)
