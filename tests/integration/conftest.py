"""Integration test configuration and fixtures.

These fixtures start and manage Docker services for integration testing.
Services are started once per test session and reused across all tests.
"""

import asyncio
import logging
import os
import subprocess
import time
from pathlib import Path
from typing import AsyncGenerator

import pytest

from agent_manager.config import get_config
from agent_manager.database.postgres_manager import PostgresManager
from agent_manager import AgentManager

logger = logging.getLogger(__name__)

# Get project root
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent


@pytest.fixture(scope="session")
def docker_compose_path() -> Path:
    """Get path to docker-compose.yml"""
    return PROJECT_ROOT / "docker-compose.yml"


@pytest.fixture(scope="session")
def docker_services(docker_compose_path: Path) -> None:
    """Start Docker services for integration tests.
    
    This fixture:
    1. Starts all Docker containers via docker-compose up
    2. Waits for health checks to pass
    3. Yields control to tests
    4. Stops containers on cleanup
    
    Services started:
    - agent_manager_postgres (port 5433)
    - agent_mem_postgres (port 5432)
    - agent_mem_neo4j (port 7687)
    - agent_mem_ollama (port 11434)
    - context_bridge_postgres (port 5434)
    - doc_vault_postgres (port 5435)
    - doc_vault_minio (port 9000)
    """
    logger.info("Starting Docker services for integration testing...")
    
    try:
        # Check if docker-compose.yml exists
        if not docker_compose_path.exists():
            pytest.skip(f"docker-compose.yml not found at {docker_compose_path}")
        
        # Start services
        result = subprocess.run(
            ["docker-compose", "up", "-d"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        
        if result.returncode != 0:
            logger.error(f"Failed to start Docker services: {result.stderr}")
            pytest.skip(f"Docker Compose failed: {result.stderr}")
        
        logger.info("Docker services started, waiting for health checks...")
        
        # Wait for all services to be healthy
        _wait_for_services()
        
        logger.info("All Docker services healthy, starting tests...")
        
        yield
        
        # Cleanup
        logger.info("Stopping Docker services...")
        result = subprocess.run(
            ["docker-compose", "down"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        
        if result.returncode != 0:
            logger.warning(f"Failed to stop Docker services: {result.stderr}")
        else:
            logger.info("Docker services stopped")
            
    except subprocess.TimeoutExpired:
        logger.error("Docker Compose timeout")
        pytest.skip("Docker Compose timeout")


def _wait_for_services(max_attempts: int = 60, retry_delay: float = 1.0) -> None:
    """Wait for all Docker services to be healthy.
    
    Checks:
    1. Agent Manager PostgreSQL (port 5433)
    2. Agent Mem PostgreSQL (port 5432)
    3. Neo4j (port 7687)
    4. Ollama (port 11434)
    5. Context Bridge PostgreSQL (port 5434)
    6. Doc Vault PostgreSQL (port 5435)
    7. MinIO (port 9000)
    
    Args:
        max_attempts: Maximum number of attempts before giving up
        retry_delay: Delay between attempts in seconds
        
    Raises:
        TimeoutError: If services don't become healthy within max_attempts
    """
    import socket
    
    services = {
        "agent_manager_postgres": ("localhost", 5433),
        "agent_mem_postgres": ("localhost", 5432),
        "agent_mem_neo4j": ("localhost", 7687),
        "agent_mem_ollama": ("localhost", 11434),
        "context_bridge_postgres": ("localhost", 5434),
        "doc_vault_postgres": ("localhost", 5435),
        "doc_vault_minio": ("localhost", 9000),
    }
    
    for attempt in range(max_attempts):
        all_healthy = True
        
        for service_name, (host, port) in services.items():
            try:
                with socket.create_connection((host, port), timeout=2):
                    logger.debug(f"✓ {service_name} is healthy")
            except (socket.timeout, ConnectionRefusedError, OSError):
                logger.debug(f"✗ {service_name} not ready (attempt {attempt + 1}/{max_attempts})")
                all_healthy = False
                break
        
        if all_healthy:
            logger.info("✓ All Docker services are healthy")
            return
        
        time.sleep(retry_delay)
    
    raise TimeoutError(
        f"Docker services did not become healthy after {max_attempts} attempts"
    )


@pytest.fixture
async def postgres_manager() -> PostgresManager:
    """Create PostgreSQL connection manager for tests."""
    config = get_config()
    manager = PostgresManager(config)
    return manager


@pytest.fixture
async def agent_manager(docker_services, postgres_manager: PostgresManager) -> AsyncGenerator[AgentManager, None]:
    """Create AgentManager with all v0.2 services initialized.
    
    This manager:
    - Connects to real PostgreSQL instances
    - Initializes AgentMem with real Neo4j
    - Initializes ContextBridge with real Ollama
    - Initializes DocVaultSDK with real MinIO
    
    Yields:
        AgentManager instance ready for integration testing
    """
    logger.info("Initializing AgentManager with real services...")
    
    manager = AgentManager(postgres_manager)
    
    logger.info("AgentManager initialized:")
    logger.info(f"  - AgentMem: {manager._agent_mem}")
    logger.info(f"  - ContextBridge: {manager._context_bridge}")
    logger.info(f"  - DocVaultSDK: {manager._doc_vault}")
    
    yield manager
    
    # Cleanup (optional - services persist across tests)
    logger.debug("AgentManager test fixture teardown")


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# Markers for integration tests
def pytest_configure(config):
    """Register pytest markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test requiring Docker"
    )
    config.addinivalue_line(
        "markers", "agentmem: mark test as requiring AgentMem service"
    )
    config.addinivalue_line(
        "markers", "contextbridge: mark test as requiring ContextBridge service"
    )
    config.addinivalue_line(
        "markers", "docvault: mark test as requiring DocVault service"
    )
