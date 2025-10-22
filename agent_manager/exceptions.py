"""Custom exceptions for Agent Manager."""


class AgentManagerException(Exception):
    """Base exception for all Agent Manager errors."""

    pass


class AgentNotFoundException(AgentManagerException):
    """Raised when an agent is not found in the database."""

    pass


class DependencyNotFoundException(AgentManagerException):
    """Raised when a dependency is not found in the database."""

    def __init__(self, message: str = None, **kwargs):
        """Initialize with optional message and keyword arguments."""
        if message is None:
            # Build message from kwargs if not provided
            if "name" in kwargs and "dep_type" in kwargs:
                message = f"Dependency '{kwargs['name']}' of type '{kwargs['dep_type']}' not found"
            else:
                message = "Dependency not found"
        super().__init__(message)


class ModelProviderException(AgentManagerException):
    """Raised when there's an error with model provider."""

    pass


class ToolProviderException(AgentManagerException):
    """Raised when there's an error with tool provider."""

    pass


class DatabaseException(AgentManagerException):
    """Raised when there's a database operation error."""

    pass


class AgentConfigException(AgentManagerException):
    """Raised when agent configuration is invalid."""

    pass


class AgentNameAlreadyExistsException(AgentManagerException):
    """Raised when trying to create an agent with a name that already exists in the org."""

    pass


class DependencyNameAlreadyExistsException(AgentManagerException):
    """Raised when trying to create a dependency with a name that already exists in the org."""

    pass
