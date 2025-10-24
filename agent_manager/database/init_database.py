"""
Database initialization script for Agent Manager.

This            # Execute the entire schema as a script
            logger.info("Executing schema initialization...")
            await self.postgres_manager.execute_script(schema_sql)

            logger.info("Database schema initialized successfully!")
            return Truezes the database schema by executing the schema.sql file
against a PostgreSQL database using the PostgresManager.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Optional

# Import only the specific modules we need to avoid dependency issues
from agent_manager.config import Config
from agent_manager.database.postgres_manager import PostgresManager
from agent_manager.exceptions import DatabaseException

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class DatabaseInitializer:
    """Handles database schema initialization."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the database initializer.

        Args:
            config: Database configuration. If None, uses default config.
        """
        self.config = config or Config()
        self.postgres_manager = PostgresManager(self.config.database)

    async def initialize_schema(self, schema_path: Optional[Path] = None) -> bool:
        """
        Initialize the database schema.

        Args:
            schema_path: Path to the schema.sql file. If None, uses default path.

        Returns:
            True if initialization successful, False otherwise.
        """
        if schema_path is None:
            # Default path: agent_manager/database/schema/schema.sql
            schema_path = Path(__file__).parent / "schema" / "schema.sql"

        if not schema_path.exists():
            logger.error(f"Schema file not found: {schema_path}")
            return False

        try:
            # Read the schema file
            logger.info(f"Reading schema file: {schema_path}")
            with open(schema_path, "r", encoding="utf-8") as f:
                schema_sql = f.read()

            # Initialize the database manager
            logger.info("Initializing database connection...")
            await self.postgres_manager.initialize()

            # Execute the entire schema as a script
            logger.info("Executing schema initialization...")
            await self.postgres_manager.execute_script(schema_sql)

            logger.info("Database schema initialized successfully!")
            return True

        except FileNotFoundError:
            logger.error(f"Schema file not found: {schema_path}")
            return False
        except DatabaseException as e:
            logger.error(f"Database error during initialization: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during initialization: {e}")
            return False
        finally:
            # Clean up connection
            try:
                await self.postgres_manager.close()
            except Exception as e:
                logger.warning(f"Error closing database connection: {e}")

    def _parse_sql_statements(self, sql_content: str) -> list[str]:
        """
        Parse SQL content into individual statements.

        Properly handles comments and dollar-quoted strings.

        Args:
            sql_content: The full SQL content as a string

        Returns:
            List of individual SQL statements
        """
        statements = []
        current_statement = []
        in_multiline_comment = False
        in_dollar_quote = False

        lines = sql_content.split("\n")

        for line in lines:
            original_line = line
            line = line.strip()

            # Skip empty lines
            if not line:
                current_statement.append(original_line)
                continue

            # Handle multiline comments /* ... */
            if "/*" in line and not in_dollar_quote:
                in_multiline_comment = True
            if in_multiline_comment:
                if "*/" in line:
                    in_multiline_comment = False
                current_statement.append(original_line)
                continue

            # Skip single-line comments (but not inside dollar quotes)
            if line.startswith("--") and not in_dollar_quote:
                current_statement.append(original_line)
                continue

            # Handle dollar quoting
            if "$$" in line:
                if not in_dollar_quote:
                    in_dollar_quote = True
                else:
                    in_dollar_quote = False

            # Add line to current statement
            current_statement.append(original_line)

            # Check if this line ends a statement (ends with semicolon
            # and not in dollar quote or comment)
            if line.endswith(";") and not in_dollar_quote and not in_multiline_comment:
                statement = "\n".join(current_statement)
                if statement.strip() and not statement.strip().startswith("--"):
                    statements.append(statement)
                current_statement = []

        # Add any remaining statement
        if current_statement:
            statement = "\n".join(current_statement)
            if statement.strip() and not statement.strip().startswith("--"):
                statements.append(statement)

        return statements

    async def health_check(self) -> bool:
        """
        Perform a health check on the database connection.

        Returns:
            True if database is accessible, False otherwise.
        """
        try:
            await self.postgres_manager.initialize()
            is_healthy = await self.postgres_manager.health_check()
            await self.postgres_manager.close()
            return is_healthy
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False


async def main():
    """Main entry point for the database initialization script."""
    import argparse

    parser = argparse.ArgumentParser(description="Initialize Agent Manager database schema")
    parser.add_argument(
        "--schema-file",
        type=Path,
        help="Path to the schema.sql file (default: agent_manager/database/schema/schema.sql)",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Only perform health check, don't initialize schema",
    )

    args = parser.parse_args()

    initializer = DatabaseInitializer()

    if args.check_only:
        logger.info("Performing database health check...")
        is_healthy = await initializer.health_check()
        if is_healthy:
            logger.info("Database health check passed!")
            sys.exit(0)
        else:
            logger.error("Database health check failed!")
            sys.exit(1)

    # Initialize schema
    success = await initializer.initialize_schema(args.schema_file)

    if success:
        logger.info("Database initialization completed successfully!")
        sys.exit(0)
    else:
        logger.error("Database initialization failed!")
        sys.exit(1)


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
