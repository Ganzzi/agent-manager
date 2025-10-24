"""Dependency manager for CRUD operations on dependencies."""

import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from agent_manager.database.dependency_repository import DependencyRepository
from agent_manager.database.postgres_manager import PostgresManager
from agent_manager.models.dependency import Dependency, DependencyType

logger = logging.getLogger(__name__)


class DependencyManager:
    """
    Manager for dependency lifecycle operations.

    Provides high-level API for creating, reading, updating, and deleting
    dependencies that agents can access.
    """

    def __init__(self, db_manager: PostgresManager):
        """
        Initialize dependency manager.

        Args:
            db_manager: PostgreSQL connection manager
        """
        self.db_manager = db_manager
        self.repository = DependencyRepository(db_manager)
        logger.debug("DependencyManager initialized")

    async def create(
        self,
        name: str,
        type: DependencyType,
        content: str,
        org: str = "default",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> UUID:
        """
        Create a new dependency.

        Args:
            name: Dependency name
            type: Dependency type (task, checklist, data, template, workflow)
            content: Text content of the dependency
            org: Organization identifier
            metadata: Additional metadata

        Returns:
            UUID of created dependency
        """
        logger.info(f"Creating dependency '{name}' ({type}) in org '{org}'")
        dependency = await self.repository.create(name, type, content, org, metadata)
        return dependency.id

    async def get(self, name: str, type: DependencyType, org: str = "default") -> Dependency:
        """
        Get dependency by name and type.

        Args:
            name: Dependency name
            type: Dependency type
            org: Organization identifier

        Returns:
            Dependency model
        """
        return await self.repository.get_by_name_and_type(name, type, org)

    async def get_by_id(self, dependency_id: UUID) -> Dependency:
        """
        Get dependency by ID.

        Args:
            dependency_id: Dependency UUID

        Returns:
            Dependency model
        """
        return await self.repository.get(dependency_id)

    async def list(
        self,
        org: str = "default",
        type: Optional[DependencyType] = None,
        offset: int = 0,
        limit: int = 100,
    ) -> List[Dependency]:
        """
        List dependencies with pagination and optional filtering.

        Args:
            org: Organization identifier
            type: Optional dependency type filter
            offset: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of dependencies
        """
        return await self.repository.list_all(org, type, offset, limit)

    async def update(self, dependency_id: UUID, **fields: Any) -> bool:
        """
        Update dependency fields.

        Args:
            dependency_id: Dependency UUID
            **fields: Field names and values to update
                     (name, type, content, metadata)

        Returns:
            True if dependency was updated, False otherwise
        """
        logger.info(f"Updating dependency {dependency_id}")
        await self.repository.update(dependency_id, fields, org="default")
        return True

    async def delete(self, dependency_id: UUID) -> bool:
        """
        Delete a dependency.

        Args:
            dependency_id: Dependency UUID

        Returns:
            True if dependency was deleted, False otherwise
        """
        logger.info(f"Deleting dependency {dependency_id}")
        return await self.repository.delete(dependency_id)
