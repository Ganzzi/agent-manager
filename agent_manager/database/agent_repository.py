"""Repository for agent CRUD operations."""

import json
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from agent_manager.database.postgres_manager import PostgresManager
from agent_manager.exceptions import (
    AgentNameAlreadyExistsException,
    AgentNotFoundException,
    DatabaseException,
)
from agent_manager.models.agent import Agent, AgentConfig

logger = logging.getLogger(__name__)


class AgentRepository:
    """Repository for agent database operations."""

    def __init__(self, db_manager: PostgresManager):
        """
        Initialize agent repository.

        Args:
            db_manager: PostgreSQL connection manager
        """
        self.db_manager = db_manager
        logger.debug("AgentRepository initialized")

    async def create(
        self,
        name: str,
        system_prompt: str,
        config: AgentConfig,
        org: str = "default",
        tools: Optional[List[str]] = None,
    ) -> UUID:
        """
        Create a new agent and return the created Agent object.

        Args:
            name: Agent name (unique per org)
            system_prompt: System prompt defining agent behavior
            config: Agent configuration (provider, model, settings, etc.)
            org: Organization identifier
            tools: List of tool names available to agent

        Returns:
            Agent object with ID, config, and metadata

        Raises:
            DatabaseException: If agent creation fails
        """
        try:
            query = """
                INSERT INTO agents (name, org, system_prompt, tools, config)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING id, org, name, system_prompt, tools, config, created_at, updated_at
            """
            config_json = config.model_dump()

            async with self.db_manager.connection() as conn:
                result = await conn.execute(
                    query,
                    [name, org, system_prompt, tools or [], config_json],
                )
                rows = result.result()
                if rows:
                    agent_row = rows[0]
                    logger.info(f"Created agent '{name}' in org '{org}' with ID {agent_row['id']}")
                    return self._row_to_agent(agent_row)
                else:
                    raise DatabaseException(f"Failed to create agent '{name}' in org '{org}'")
        except Exception as e:
            error_msg = str(e).lower()
            if "unique_agent_name_per_org" in error_msg or "unique constraint" in error_msg:
                logger.warning(f"Agent name '{name}' already exists in org '{org}'")
                raise AgentNameAlreadyExistsException(
                    f"Agent name '{name}' already exists in org '{org}'"
                ) from e
            logger.error(f"Failed to create agent '{name}' in org '{org}': {e}")
            raise DatabaseException(f"Agent creation failed: {e}") from e

    async def get(self, agent_id: UUID) -> Agent:
        """
        Get agent by ID.

        Args:
            agent_id: Agent UUID

        Returns:
            Agent model

        Raises:
            AgentNotFoundException: If agent not found
            DatabaseException: If query fails
        """
        try:
            query = """
                SELECT id, org, name, system_prompt, tools, config, created_at, updated_at
                FROM agents
                WHERE id = $1
            """
            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, [agent_id])
                rows = result.result()
                if not rows:
                    raise AgentNotFoundException(f"Agent {agent_id} not found")

                return self._row_to_agent(rows[0])
        except AgentNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Failed to get agent {agent_id}: {e}")
            raise DatabaseException(f"Failed to get agent: {e}") from e

    async def get_by_name(self, name: str, org: str = "default") -> Agent:
        """
        Get agent by name and org.

        Args:
            name: Agent name
            org: Organization identifier

        Returns:
            Agent model

        Raises:
            AgentNotFoundException: If agent not found
            DatabaseException: If query fails
        """
        try:
            query = """
                SELECT id, org, name, system_prompt, tools, config, created_at, updated_at
                FROM agents
                WHERE name = $1 AND org = $2
            """
            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, [name, org])
                rows = result.result()
                if not rows:
                    raise AgentNotFoundException(f"Agent '{name}' not found in org '{org}'")

                return self._row_to_agent(rows[0])
        except AgentNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Failed to get agent '{name}' in org '{org}': {e}")
            raise DatabaseException(f"Failed to get agent: {e}") from e

    async def list_all(
        self, org: str = "default", offset: int = 0, limit: int = 100
    ) -> List[Agent]:
        """
        List agents with pagination.

        Args:
            org: Organization identifier
            offset: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of agents

        Raises:
            DatabaseException: If query fails
        """
        try:
            query = """
                SELECT id, org, name, system_prompt, tools, config, created_at, updated_at
                FROM agents
                WHERE org = $1
                ORDER BY created_at DESC
                LIMIT $2 OFFSET $3
            """
            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, [org, limit, offset])
                rows = result.result()
                agents = [self._row_to_agent(row) for row in rows]
                logger.debug(
                    f"Listed {len(agents)} agents in org '{org}' (offset={offset}, limit={limit})"
                )
                return agents
        except Exception as e:
            logger.error(
                f"Failed to list agents in org '{org}' (offset={offset}, limit={limit}): {e}"
            )
            raise DatabaseException(f"Failed to list agents: {e}") from e

    async def list(self, org: str = "default", offset: int = 0, limit: int = 100) -> List[Agent]:
        """
        Alias for list_all. List agents with pagination.

        Args:
            org: Organization identifier
            offset: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of agents
        """
        return await self.list_all(org, offset, limit)

    async def update(self, agent_id: UUID, fields: Dict[str, Any], org: str = "default") -> Agent:
        """
        Update agent fields and return the updated agent.

        Args:
            agent_id: Agent UUID
            fields: Dictionary of field names and values to update
            org: Organization identifier (for validation)

        Returns:
            Updated Agent object

        Raises:
            DatabaseException: If update fails
            AgentNotFoundException: If agent not found
        """
        try:
            if not fields:
                logger.warning(f"Update called on agent {agent_id} with no fields")
                return await self.get(agent_id)

            # Build dynamic update query
            set_parts = []
            values: List[Any] = []
            param_count = 1

            allowed_fields = ["name", "system_prompt", "tools", "config"]
            for field, value in fields.items():
                if field in allowed_fields:
                    # Special handling for config - psqlpy expects dict for JSONB fields
                    if field == "config" and isinstance(value, AgentConfig):
                        value = value.model_dump()
                    elif field == "config" and isinstance(value, str):
                        # If it's a JSON string, parse it
                        try:
                            import json as json_module

                            value = json_module.loads(value)
                        except (ValueError, TypeError):
                            logger.warning(f"Failed to parse config JSON: {value}")
                            continue

                    set_parts.append(f"{field} = ${param_count}")
                    values.append(value)
                    param_count += 1
                else:
                    logger.warning(f"Ignoring invalid field '{field}' in update")

            if not set_parts:
                logger.warning(f"No valid fields to update for agent {agent_id}")
                return await self.get(agent_id)

            set_clause = ", ".join(set_parts)
            query = f"""
                UPDATE agents
                SET {set_clause}, updated_at = NOW()
                WHERE id = ${param_count}
            """
            values.append(agent_id)

            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, values)
                result_str = str(result.result())
                affected = "UPDATE 0" not in result_str and result.result() != 0
                if affected:
                    logger.info(f"Updated agent {agent_id} with fields: {list(fields.keys())}")
                else:
                    logger.warning(f"No rows affected when updating agent {agent_id}")

            # Return the updated agent
            return await self.get(agent_id)
        except AgentNotFoundException:
            raise
        except Exception as e:
            logger.error(
                f"Failed to update agent {agent_id} with fields {list(fields.keys())}: {e}"
            )
            raise DatabaseException(f"Agent update failed: {e}") from e

    async def delete(self, agent_id: UUID, org: str = "default") -> bool:
        """
        Delete agent.

        Args:
            agent_id: Agent UUID

        Returns:
            True if agent was deleted, False otherwise

        Raises:
            DatabaseException: If deletion fails
        """
        try:
            query = "DELETE FROM agents WHERE id = $1"
            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, [agent_id])
                result_str = str(result.result())
                deleted = "DELETE 0" not in result_str and result.result() != 0
                if deleted:
                    logger.info(f"Deleted agent {agent_id}")
                else:
                    logger.warning(f"No agent found with ID {agent_id} to delete")
                return deleted
        except Exception as e:
            logger.error(f"Failed to delete agent {agent_id}: {e}")
            raise DatabaseException(f"Agent deletion failed: {e}") from e

    def _row_to_agent(self, row: Dict[str, Any]) -> Agent:
        """
        Convert database row to Agent model.

        Args:
            row: Database row dict

        Returns:
            Agent model instance
        """
        # Parse config from JSONB
        config_data = row["config"]
        if isinstance(config_data, str):
            config_data = json.loads(config_data)

        return Agent(
            id=row["id"] if isinstance(row["id"], UUID) else UUID(row["id"]),
            org=row["org"],
            name=row["name"],
            system_prompt=row["system_prompt"],
            tools=row["tools"] or [],
            config=AgentConfig(**config_data),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
