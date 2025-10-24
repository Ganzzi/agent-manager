"""
Built-in tool for loading dependencies.
Allows agents to access stored dependencies by name and type.
"""

import logging

from pydantic_ai import ModelRetry, RunContext

from agent_manager.core.deps_models import AgentDeps
from agent_manager.database.dependency_repository import DependencyRepository
from agent_manager.exceptions import DependencyNotFoundException
from agent_manager.models.dependency import DependencyType

logger = logging.getLogger(__name__)


async def load_dependency(
    ctx: RunContext[AgentDeps],
    name: str,
    type: DependencyType,
) -> str:
    """
    Load a dependency by name and type from the database.

    This tool allows agents to access stored dependencies such as tasks,
    checklists, data files, templates, and workflows.

    Args:
        ctx: Run context containing agent dependencies
        name: The name of the dependency to load
        type: The type of dependency (task, checklist, data, template, workflow)

    Returns:
        str: The content of the dependency

    Raises:
        ModelRetry: If the dependency is not found or access fails.
            The model will receive an error message and can try again with
            different parameters.

    Example:
        Agent can call this tool like:
        "Load the user-guide dependency of type data"
    """
    try:
        # Get org from agent dependencies
        org = ctx.deps.org
        agent_id = ctx.deps.agent_id

        logger.debug(f"Agent {agent_id} loading dependency '{name}' ({type}) from org '{org}'")

        # Get dependency repository from context
        # Note: This requires the repository to be passed in deps or available globally
        # For now, we'll need to make it available through the context
        if not hasattr(ctx.deps, "_dependency_repository"):
            raise ModelRetry(
                "Dependency loading is not available. "
                "Please ensure the agent is properly configured."
            )

        repository: DependencyRepository = ctx.deps._dependency_repository  # type: ignore

        # Load dependency
        dependency = await repository.get_by_name_and_type(name, type, org)

        logger.info(f"Agent {agent_id} successfully loaded dependency '{name}' ({type})")

        # Return content
        return dependency.content

    except DependencyNotFoundException as e:
        error_msg = (
            f"Dependency '{name}' of type '{type}' was not found. "
            f"Please verify the name and type are correct, "
            f"or ask the user to provide the information another way."
        )
        logger.warning(
            f"Agent {ctx.deps.agent_id} failed to load dependency " f"'{name}' ({type}): {e}"
        )
        raise ModelRetry(error_msg) from e

    except Exception as e:
        error_msg = (
            f"Failed to load dependency '{name}' of type '{type}': {str(e)}. "
            f"Please try again or inform the user about this issue."
        )
        logger.error(
            f"Agent {ctx.deps.agent_id} encountered error loading dependency '{name}' ({type}): {e}"
        )
        raise ModelRetry(error_msg) from e
