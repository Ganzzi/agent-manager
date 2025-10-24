"""Repository for dependency CRUD operations."""

import json
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from agent_manager.database.postgres_manager import PostgresManager
from agent_manager.exceptions import (
    DatabaseException,
    DependencyNameAlreadyExistsException,
    DependencyNotFoundException,
)
from agent_manager.models.dependency import Dependency, DependencyType

logger = logging.getLogger(__name__)


class DependencyRepository:
    """Repository for dependency database operations."""

    def __init__(self, db_manager: PostgresManager):
        """
        Initialize dependency repository.

        Args:
            db_manager: PostgreSQL connection manager
        """
        self.db_manager = db_manager
        logger.debug("DependencyRepository initialized")

    async def create(
        self,
        name: str,
        type: DependencyType,
        content: str,
        org: str = "default",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """
        Create a new dependency and return the created Dependency object.

        Args:
            name: Dependency name
            type: Dependency type
            content: Text content
            org: Organization identifier
            metadata: Additional metadata

        Returns:
            Dependency object with ID and metadata

        Raises:
            DatabaseException: If dependency creation fails
        """
        try:
            query = """
                INSERT INTO dependencies (name, org, type, content, metadata)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING id, org, name, type, content, metadata, created_at, updated_at
            """
            async with self.db_manager.connection() as conn:
                result = await conn.execute(
                    query,
                    [name, org, type, content, metadata or {}],
                )
                rows = result.result()
                if rows:
                    dep_row = rows[0]
                    logger.info(
                        f"Created dependency '{name}' ({type}) "
                        f"in org '{org}' with ID {dep_row['id']}"
                    )
                    return self._row_to_dependency(dep_row)
                else:
                    raise DatabaseException(
                        f"Failed to create dependency '{name}' ({type}) in org '{org}'"
                    )
        except Exception as e:
            error_msg = str(e).lower()
            if (
                "unique_dependency_name_type_per_org" in error_msg
                or "unique constraint" in error_msg
            ):
                logger.warning(f"Dependency '{name}' ({type}) already exists in org '{org}'")
                raise DependencyNameAlreadyExistsException(
                    f"Dependency '{name}' ({type}) already exists in org '{org}'"
                ) from e
            logger.error(f"Failed to create dependency '{name}' ({type}) in org '{org}': {e}")
            raise DatabaseException(f"Dependency creation failed: {e}") from e

    async def get(self, dependency_id: UUID) -> Dependency:
        """
        Get dependency by ID.

        Args:
            dependency_id: Dependency UUID

        Returns:
            Dependency model

        Raises:
            DependencyNotFoundException: If dependency not found
            DatabaseException: If query fails
        """
        try:
            query = """
                SELECT id, org, name, type, content, metadata, created_at, updated_at
                FROM dependencies
                WHERE id = $1
            """
            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, [dependency_id])
                rows = result.result()
                if not rows:
                    raise DependencyNotFoundException(f"Dependency {dependency_id} not found")

                return self._row_to_dependency(rows[0])
        except DependencyNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Failed to get dependency {dependency_id}: {e}")
            raise DatabaseException(f"Failed to get dependency: {e}") from e

    async def get_by_name_and_type(
        self, name: str, type: DependencyType, org: str = "default"
    ) -> Dependency:
        """
        Get dependency by name, type, and org.

        Args:
            name: Dependency name
            type: Dependency type
            org: Organization identifier

        Returns:
            Dependency model

        Raises:
            DependencyNotFoundException: If dependency not found
            DatabaseException: If query fails
        """
        try:
            query = """
                SELECT id, org, name, type, content, metadata, created_at, updated_at
                FROM dependencies
                WHERE name = $1 AND type = $2 AND org = $3
            """
            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, [name, type, org])
                rows = result.result()
                if not rows:
                    raise DependencyNotFoundException(
                        f"Dependency '{name}' ({type}) not found in org '{org}'"
                    )

                return self._row_to_dependency(rows[0])
        except DependencyNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Failed to get dependency '{name}' ({type}) in org '{org}': {e}")
            raise DatabaseException(f"Failed to get dependency: {e}") from e

    async def list_all(
        self,
        org: str = "default",
        type: Optional[DependencyType] = None,
        offset: int = 0,
        limit: int = 100,
    ) -> List[Dependency]:
        """
        List dependencies with pagination and optional type filter.

        Args:
            org: Organization identifier
            type: Optional dependency type filter
            offset: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of dependencies

        Raises:
            DatabaseException: If query fails
        """
        try:
            if type:
                query = """
                    SELECT id, org, name, type, content, metadata, created_at, updated_at
                    FROM dependencies
                    WHERE org = $1 AND type = $2
                    ORDER BY created_at DESC
                    LIMIT $3 OFFSET $4
                """
                params = [org, type, limit, offset]
            else:
                query = """
                    SELECT id, org, name, type, content, metadata, created_at, updated_at
                    FROM dependencies
                    WHERE org = $1
                    ORDER BY created_at DESC
                    LIMIT $2 OFFSET $3
                """
                params = [org, limit, offset]

            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, params)
                rows = result.result()
                dependencies = [self._row_to_dependency(row) for row in rows]
                logger.debug(
                    f"Listed {len(dependencies)} dependencies in org '{org}' "
                    f"(type={type}, offset={offset}, limit={limit})"
                )
                return dependencies
        except Exception as e:
            logger.error(
                f"Failed to list dependencies in org '{org}' "
                f"(type={type}, offset={offset}, limit={limit}): {e}"
            )
            raise DatabaseException(f"Failed to list dependencies: {e}") from e

    async def list(
        self,
        org: str = "default",
        type: Optional[DependencyType] = None,
        offset: int = 0,
        limit: int = 100,
    ) -> List[Dependency]:
        """
        Alias for list_all. List dependencies with pagination and optional type filter.

        Args:
            org: Organization identifier
            type: Optional dependency type filter
            offset: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of dependencies
        """
        return await self.list_all(org, type, offset, limit)

    async def update(
        self, dependency_id: UUID, fields: Dict[str, Any], org: str = "default"
    ) -> Dependency:
        """
        Update dependency fields and return the updated dependency.

        Args:
            dependency_id: Dependency UUID
            fields: Dictionary of field names and values to update
            org: Organization identifier (for validation)

        Returns:
            Updated Dependency object

        Raises:
            DatabaseException: If update fails
            DependencyNotFoundException: If dependency not found
        """
        try:
            if not fields:
                logger.warning(f"Update called on dependency {dependency_id} with no fields")
                return await self.get(dependency_id)

            # Build dynamic update query
            set_parts = []
            values: List[Any] = []
            param_count = 1

            allowed_fields = ["name", "type", "content", "metadata"]
            for field, value in fields.items():
                if field in allowed_fields:
                    # Special handling for metadata - psqlpy expects dict for JSONB fields
                    if field == "metadata" and isinstance(value, str):
                        # If it's a JSON string, parse it
                        try:
                            import json as json_module

                            value = json_module.loads(value)
                        except (ValueError, TypeError):
                            logger.warning(f"Failed to parse metadata JSON: {value}")
                            continue
                    elif field == "metadata" and not isinstance(value, dict):
                        # Ensure it's a dict
                        logger.warning(f"Invalid metadata type: {type(value)}, expected dict")
                        continue

                    set_parts.append(f"{field} = ${param_count}")
                    values.append(value)
                    param_count += 1
                else:
                    logger.warning(f"Ignoring invalid field '{field}' in update")

            if not set_parts:
                logger.warning(f"No valid fields to update for dependency {dependency_id}")
                return await self.get(dependency_id)

            set_clause = ", ".join(set_parts)
            query = f"""
                UPDATE dependencies
                SET {set_clause}, updated_at = NOW()
                WHERE id = ${param_count}
            """
            values.append(dependency_id)

            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, values)
                result_str = str(result.result())
                affected = "UPDATE 0" not in result_str and result.result() != 0
                if affected:
                    logger.info(
                        f"Updated dependency {dependency_id} with fields: {list(fields.keys())}"
                    )
                else:
                    logger.warning(f"No rows affected when updating dependency {dependency_id}")

            # Return the updated dependency
            return await self.get(dependency_id)
        except DependencyNotFoundException:
            raise
        except Exception as e:
            logger.error(
                f"Failed to update dependency {dependency_id} "
                f"with fields {list(fields.keys())}: {e}"
            )
            raise DatabaseException(f"Dependency update failed: {e}") from e

    async def delete(self, dependency_id: UUID, org: str = "default") -> bool:
        """
        Delete dependency.

        Args:
            dependency_id: Dependency UUID

        Returns:
            True if dependency was deleted, False otherwise

        Raises:
            DatabaseException: If deletion fails
        """
        try:
            query = "DELETE FROM dependencies WHERE id = $1"
            async with self.db_manager.connection() as conn:
                result = await conn.execute(query, [dependency_id])
                result_str = str(result.result())
                deleted = "DELETE 0" not in result_str and result.result() != 0
                if deleted:
                    logger.info(f"Deleted dependency {dependency_id}")
                else:
                    logger.warning(f"No dependency found with ID {dependency_id} to delete")
                return deleted
        except Exception as e:
            logger.error(f"Failed to delete dependency {dependency_id}: {e}")
            raise DatabaseException(f"Dependency deletion failed: {e}") from e

    def _row_to_dependency(self, row: Dict[str, Any]) -> Dependency:
        """
        Convert database row to Dependency model.

        Args:
            row: Database row dict

        Returns:
            Dependency model instance
        """
        # Parse metadata from JSONB
        metadata_data = row.get("metadata") or {}
        if isinstance(metadata_data, str):
            metadata_data = json.loads(metadata_data)

        return Dependency(
            id=row["id"] if isinstance(row["id"], UUID) else UUID(row["id"]),
            org=row["org"],
            name=row["name"],
            type=row["type"],
            content=row["content"],
            metadata=metadata_data,
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
