"""
PostgreSQL connection management using PSQLPy.

Provides connection pool management for the Agent Manager package.
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Optional

from psqlpy import Connection, ConnectionPool

from agent_manager.config import DatabaseConfig
from agent_manager.exceptions import DatabaseException

logger = logging.getLogger(__name__)


class PostgresManager:
    """
    PostgreSQL connection manager for Agent Manager.

    Manages connection pool lifecycle and provides connections
    for repository operations.
    """

    def __init__(self, config: DatabaseConfig):
        """
        Initialize PostgreSQL manager.

        Args:
            config: Database configuration object
        """
        self.config = config
        self._pool: Optional[ConnectionPool] = None
        self._initialized = False

        # Build DSN from config
        self.dsn = config.get_dsn()

        logger.info(
            f"PostgreSQL manager configured for {config.host}:{config.port}/{config.database}"
        )

    async def initialize(self) -> None:
        """Initialize the connection pool with retry logic."""
        if self._initialized:
            logger.warning("PostgreSQL manager already initialized")
            return

        max_retries = 5
        base_delay = 1.0  # seconds

        for attempt in range(max_retries):
            try:
                if self._pool is None:
                    self._pool = ConnectionPool(
                        dsn=self.dsn,
                        max_db_pool_size=self.config.max_pool_size,
                    )
                    self._initialized = True
                    logger.info(
                        f"PostgreSQL connection pool initialized "
                        f"(max_size={self.config.max_pool_size})"
                    )
                    return
            except Exception as e:
                if attempt == max_retries - 1:
                    logger.error(
                        f"Failed to initialize PostgreSQL connection pool "
                        f"after {max_retries} attempts: {e}"
                    )
                    raise DatabaseException(f"Failed to initialize database connection: {e}") from e

                # Exponential backoff
                delay = base_delay * (2**attempt)
                logger.warning(
                    f"Failed to initialize PostgreSQL connection pool "
                    f"(attempt {attempt + 1}/{max_retries}): {e}. "
                    f"Retrying in {delay:.1f}s..."
                )
                await asyncio.sleep(delay)

    async def health_check(self) -> bool:
        """Verify database connectivity and return health status."""
        if not self._initialized or not self._pool:
            logger.warning("PostgreSQL manager not initialized")
            return False

        try:
            async with self.connection() as conn:
                result = await conn.execute("SELECT 1 as health")
                rows = result.result()
                if rows and len(rows) > 0 and rows[0].get("health") == 1:
                    logger.debug("PostgreSQL health check passed")
                    return True
                else:
                    logger.error(f"PostgreSQL health check failed: unexpected result {rows}")
                    return False
        except Exception as e:
            logger.error(f"PostgreSQL health check failed: {e}")
            return False

    def log_pool_stats(self) -> None:
        """Log current connection pool statistics."""
        if not self._initialized or not self._pool:
            logger.warning("PostgreSQL manager not initialized - cannot log pool stats")
            return

        pool_status = "initialized" if self._initialized else "not initialized"
        logger.info(
            f"PostgreSQL connection pool status: {pool_status}, "
            f"max_size={self.config.max_pool_size}"
        )

    async def close(self) -> None:
        """Close the connection pool and clean up resources gracefully."""
        if not self._pool:
            logger.debug("PostgreSQL connection pool already closed")
            return

        try:
            self.log_pool_stats()
            self._pool.close()
            self._pool = None
            self._initialized = False
            logger.info("PostgreSQL connection pool closed gracefully")
        except Exception as e:
            logger.error(f"Error during PostgreSQL connection pool shutdown: {e}")
            self._pool = None
            self._initialized = False
            raise DatabaseException(f"Failed to close database connection: {e}") from e

    @asynccontextmanager
    async def connection(self) -> AsyncGenerator[Connection, None]:
        """
        Get a connection from the pool (context manager).

        Usage:
            async with manager.connection() as conn:
                result = await conn.execute("SELECT * FROM table")

        Yields:
            Connection from the pool

        Raises:
            DatabaseException: If manager not initialized or connection fails
        """
        if not self._initialized or not self._pool:
            raise DatabaseException("PostgreSQL manager not initialized. Call initialize() first.")

        conn: Connection = await self._pool.connection()
        try:
            yield conn
        finally:
            # Connection is automatically returned to pool when context exits
            pass

    async def execute(self, query: str, parameters: Optional[list[Any]] = None) -> Any:
        """
        Execute a query using a connection from the pool.

        Args:
            query: SQL query to execute
            parameters: Query parameters (optional)

        Returns:
            Query result

        Raises:
            DatabaseException: If execution fails
        """
        try:
            async with self.connection() as conn:
                return await conn.execute(query, parameters or [])
        except Exception as e:
            logger.error(f"Failed to execute query: {e}")
            raise DatabaseException(f"Query execution failed: {e}") from e

    async def execute_script(self, script: str) -> None:
        """
        Execute a SQL script containing multiple statements.

        Args:
            script: SQL script to execute

        Raises:
            DatabaseException: If execution fails
        """
        if not self._initialized or not self._pool:
            raise DatabaseException("PostgreSQL manager not initialized. Call initialize() first.")

        async with self.connection() as conn:
            try:
                # Parse statements properly
                statements = self._parse_sql_statements(script)

                # Execute each statement individually
                for statement in statements:
                    if statement.strip():
                        await conn.execute(statement)

                logger.debug(f"Executed {len(statements)} statements from script")

            except Exception as e:
                logger.error(f"Failed to execute script: {e}")
                raise DatabaseException(f"Script execution failed: {e}") from e

    def _parse_sql_statements(self, sql_content: str) -> list[str]:
        """
        Parse SQL content into individual statements, handling dollar-quoted strings.

        Args:
            sql_content: The full SQL content as a string

        Returns:
            List of individual SQL statements
        """
        statements = []
        current_statement = ""
        in_dollar_quote = False
        in_single_quotes = False
        in_double_quotes = False

        i = 0
        while i < len(sql_content):
            char = sql_content[i]
            next_char = sql_content[i + 1] if i + 1 < len(sql_content) else ""

            # Handle quotes (but not inside dollar quotes)
            if not in_dollar_quote:
                if char == "'" and not in_double_quotes:
                    in_single_quotes = not in_single_quotes
                elif char == '"' and not in_single_quotes:
                    in_double_quotes = not in_double_quotes
                elif (
                    char == "-"
                    and next_char == "-"
                    and not in_single_quotes
                    and not in_double_quotes
                ):
                    # Skip line comments
                    while i < len(sql_content) and sql_content[i] != "\n":
                        i += 1
                    continue
                elif (
                    char == "/"
                    and next_char == "*"
                    and not in_single_quotes
                    and not in_double_quotes
                ):
                    # Skip multiline comments
                    i += 2
                    while i < len(sql_content) - 1:
                        if sql_content[i] == "*" and sql_content[i + 1] == "/":
                            i += 2
                            break
                        i += 1
                    continue

            # Handle dollar quoting
            if char == "$" and next_char == "$" and not in_single_quotes and not in_double_quotes:
                in_dollar_quote = not in_dollar_quote
                current_statement += char + next_char
                i += 1  # Skip the second $
                i += 1
                continue

            # Handle statement termination
            if (
                char == ";"
                and not in_dollar_quote
                and not in_single_quotes
                and not in_double_quotes
            ):
                statements.append(current_statement + ";")
                current_statement = ""
            else:
                current_statement += char

            i += 1

        # Add any remaining statement
        if current_statement.strip():
            statements.append(current_statement)

        return statements

    async def __aenter__(self) -> "PostgresManager":
        """Async context manager entry."""
        await self.initialize()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()
