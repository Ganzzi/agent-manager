"""Agent manager for dynamic agent lifecycle operations."""

import logging
import os
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic_ai.messages import ModelMessage

# Import to register built-in tools
import agent_manager.tools  # noqa: F401
from agent_manager.core.deps_models import AgentDeps
from agent_manager.database.agent_repository import AgentRepository
from agent_manager.database.dependency_repository import DependencyRepository
from agent_manager.database.postgres_manager import PostgresManager
from agent_manager.exceptions import AgentManagerException
from agent_manager.models.agent import Agent, AgentConfig
from agent_manager.providers.agent_provider import AgentProvider
from agent_manager.providers.model_provider import ModelProvider
from agent_manager.providers.tool_provider import ToolProvider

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
        Initialize agent manager with v0.2 services.

        This initializes:
        1. Core database and repository managers
        2. Agent LLM and tool providers
        3. v0.2 external services (AgentMem, ContextBridge, DocVaultSDK)

        Args:
            db_manager: PostgreSQL connection manager
            model_provider: Optional custom model provider
            tool_provider: Optional custom tool provider

        Raises:
            AgentManagerException: If required v0.2 service initialization fails
        """
        self.db_manager = db_manager
        self.agent_repository = AgentRepository(db_manager)
        self.dependency_repository = DependencyRepository(db_manager)

        # Initialize providers
        self.model_provider = model_provider or ModelProvider()
        self.tool_provider = tool_provider or ToolProvider()
        self.agent_provider = AgentProvider(self.model_provider, self.tool_provider)

        # Initialize v0.2 services
        self._agent_mem = None
        self._context_bridge = None
        self._doc_vault = None

        self._initialize_v02_services()

        logger.debug("AgentManager initialized with v0.2 services")

    def _initialize_v02_services(self) -> None:
        """
        Initialize v0.2 external services based on environment configuration.

        Initializes:
        - AgentMem (agent-reminiscence) for memory management
        - ContextBridge for documentation search
        - DocVaultSDK for document management

        Logs warnings if packages are not installed, but does not fail.
        Raises AgentManagerException if initialization fails for installed packages.
        """
        # Initialize AgentMem (agent-reminiscence)
        if self._should_initialize_agent_mem():
            try:
                from agent_reminiscence import AgentMem
                from agent_reminiscence.config import Config

                logger.debug("Initializing AgentMem...")
                config = Config(
                    postgres_host=os.getenv("AGENT_MEM_POSTGRES_HOST", "localhost"),
                    postgres_port=int(os.getenv("AGENT_MEM_POSTGRES_PORT", "5432")),
                    postgres_user=os.getenv("AGENT_MEM_POSTGRES_USER", "postgres"),
                    postgres_password=os.getenv("AGENT_MEM_POSTGRES_PASSWORD", "postgres"),
                    postgres_db=os.getenv("AGENT_MEM_POSTGRES_DB", "agent_mem"),
                    neo4j_uri=os.getenv("AGENT_MEM_NEO4J_URI", "bolt://localhost:7687"),
                    neo4j_user=os.getenv("AGENT_MEM_NEO4J_USER", "neo4j"),
                    neo4j_password=os.getenv(
                        "AGENT_MEM_NEO4J_PASSWORD", "neo4j_password_change_me"
                    ),
                    neo4j_database=os.getenv("AGENT_MEM_NEO4J_DATABASE", "neo4j"),
                    ollama_base_url=os.getenv(
                        "AGENT_MEM_OLLAMA_BASE_URL", "http://localhost:11434"
                    ),
                    embedding_model=os.getenv("AGENT_MEM_EMBEDDING_MODEL", "nomic-embed-text"),
                    vector_dimension=int(os.getenv("AGENT_MEM_VECTOR_DIMENSION", "768")),
                    er_extractor_agent_model=os.getenv(
                        "AGENT_MEM_ER_EXTRACTOR_AGENT_MODEL", "google:gemini-2.5-flash"
                    ),
                    memorizer_agent_model=os.getenv(
                        "AGENT_MEM_MEMORIZER_AGENT_MODEL", "google:gemini-2.5-flash"
                    ),
                    memory_update_agent_model=os.getenv(
                        "AGENT_MEM_MEMORY_UPDATE_AGENT_MODEL", "google:gemini-2.5-flash"
                    ),
                    memory_retrieve_agent_model=os.getenv(
                        "AGENT_MEM_MEMORY_RETRIEVE_AGENT_MODEL", "google:gemini-2.5-flash"
                    ),
                    agent_temperature=float(os.getenv("AGENT_MEM_TEMPERATURE", "0.6")),
                    agent_retries=int(os.getenv("AGENT_MEM_RETRIES", "3")),
                    openai_api_key=os.getenv("OPENAI_API_KEY"),
                    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
                    google_api_key=os.getenv("GOOGLE_API_KEY"),
                    grok_api_key=os.getenv("XAI_API_KEY"),
                )
                self._agent_mem = AgentMem(config=config)
                logger.info("✓ AgentMem initialized successfully")
            except ImportError:
                logger.warning(
                    "agent-reminiscence package not installed. "
                    "Memory tools will not be available. "
                    "Install with: pip install agent-reminiscence"
                )
            except Exception as e:
                logger.error(f"Failed to initialize AgentMem: {e}")
                raise AgentManagerException(f"AgentMem initialization failed: {e}") from e

        # Initialize ContextBridge (context-bridge)
        if self._should_initialize_context_bridge():
            try:
                from context_bridge import ContextBridge
                from context_bridge.config import Config

                logger.debug("Initializing ContextBridge...")
                config = Config(
                    postgres_host=os.getenv("CONTEXT_BRIDGE_POSTGRES_HOST", "localhost"),
                    postgres_port=int(os.getenv("CONTEXT_BRIDGE_POSTGRES_PORT", "5432")),
                    postgres_user=os.getenv("CONTEXT_BRIDGE_POSTGRES_USER", "postgres"),
                    postgres_password=os.getenv("CONTEXT_BRIDGE_POSTGRES_PASSWORD", "postgres"),
                    postgres_db=os.getenv("CONTEXT_BRIDGE_POSTGRES_DB", "context_bridge"),
                    ollama_base_url=os.getenv(
                        "CONTEXT_BRIDGE_OLLAMA_BASE_URL", "http://localhost:11434"
                    ),
                    embedding_model=os.getenv(
                        "CONTEXT_BRIDGE_EMBEDDING_MODEL", "nomic-embed-text:latest"
                    ),
                    vector_dimension=int(os.getenv("CONTEXT_BRIDGE_VECTOR_DIMENSION", "768")),
                    similarity_threshold=float(
                        os.getenv("CONTEXT_BRIDGE_SIMILARITY_THRESHOLD", "0.7")
                    ),
                    bm25_weight=float(os.getenv("CONTEXT_BRIDGE_BM25_WEIGHT", "0.3")),
                    vector_weight=float(os.getenv("CONTEXT_BRIDGE_VECTOR_WEIGHT", "0.7")),
                    chunk_size=int(os.getenv("CONTEXT_BRIDGE_CHUNK_SIZE", "2000")),
                )
                self._context_bridge = ContextBridge(config=config)
                logger.info("✓ ContextBridge initialized successfully")
            except ImportError:
                logger.warning(
                    "context-bridge package not installed. "
                    "Documentation tools will not be available. "
                    "Install with: pip install context-bridge"
                )
            except Exception as e:
                logger.error(f"Failed to initialize ContextBridge: {e}")
                raise AgentManagerException(f"ContextBridge initialization failed: {e}") from e

        # Initialize DocVaultSDK (doc-vault)
        if self._should_initialize_doc_vault():
            try:
                from doc_vault import DocVaultSDK
                from doc_vault.config import Config

                logger.debug("Initializing DocVaultSDK...")
                config = Config(
                    postgres_host=os.getenv("DOC_VAULT_POSTGRES_HOST", "localhost"),
                    postgres_port=int(os.getenv("DOC_VAULT_POSTGRES_PORT", "5432")),
                    postgres_user=os.getenv("DOC_VAULT_POSTGRES_USER", "postgres"),
                    postgres_password=os.getenv("DOC_VAULT_POSTGRES_PASSWORD", "postgres"),
                    postgres_db=os.getenv("DOC_VAULT_POSTGRES_DB", "doc_vault"),
                    postgres_ssl=os.getenv("DOC_VAULT_POSTGRES_SSL", "disable"),
                    minio_endpoint=os.getenv("DOC_VAULT_MINIO_ENDPOINT", "localhost:9000"),
                    minio_access_key=os.getenv("DOC_VAULT_MINIO_ACCESS_KEY", "minioadmin"),
                    minio_secret_key=os.getenv("DOC_VAULT_MINIO_SECRET_KEY", "minioadmin"),
                    minio_secure=os.getenv("DOC_VAULT_MINIO_SECURE", "false").lower() == "true",
                    bucket_prefix=os.getenv("DOC_VAULT_BUCKET_PREFIX", "doc-vault"),
                )
                self._doc_vault = DocVaultSDK(config=config)
                logger.info("✓ DocVaultSDK initialized successfully")
            except ImportError:
                logger.warning(
                    "doc-vault package not installed. "
                    "Document tools will not be available. Install with: pip install doc-vault"
                )
            except Exception as e:
                logger.error(f"Failed to initialize DocVaultSDK: {e}")
                raise AgentManagerException(f"DocVaultSDK initialization failed: {e}") from e

    def _should_initialize_agent_mem(self) -> bool:
        """Check if AgentMem should be initialized based on environment."""
        # Initialize if explicitly enabled via environment variable
        return (
            os.getenv("AGENT_MEM_POSTGRES_HOST") is not None
            or os.getenv("AGENT_MEM_NEO4J_URI") is not None
        )

    def _should_initialize_context_bridge(self) -> bool:
        """Check if ContextBridge should be initialized based on environment."""
        # Initialize if explicitly enabled via environment variable
        return (
            os.getenv("CONTEXT_BRIDGE_POSTGRES_HOST") is not None
            or os.getenv("CONTEXT_BRIDGE_OLLAMA_BASE_URL") is not None
        )

    def _should_initialize_doc_vault(self) -> bool:
        """Check if DocVaultSDK should be initialized based on environment."""
        # Initialize if explicitly enabled via environment variable
        return (
            os.getenv("DOC_VAULT_POSTGRES_HOST") is not None
            or os.getenv("DOC_VAULT_MINIO_ENDPOINT") is not None
        )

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
        3. Uses pre-initialized v0.2 services (initialized at AgentManager creation)
        4. Executes the agent with the user prompt
        5. Returns the result and updated message history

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
        try:
            # Load agent from database
            agent_model = await self.agent_repository.get(agent_id)
            logger.info(f"Running agent '{agent_model.name}' (ID: {agent_id})")

            # Build pydantic-ai Agent instance
            agent = self.agent_provider.build_agent(
                system_prompt=agent_model.system_prompt,
                agent_config=agent_model.config,
                tools=agent_model.tools,
            )

            # Create dependencies with pre-initialized v0.2 services
            deps = AgentDeps(
                agent_id=agent_id,
                org=agent_model.org,
                _dependency_repository=self.dependency_repository,
                _agent_mem=self._agent_mem,
                _context_bridge=self._context_bridge,
                _doc_vault=self._doc_vault,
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
