# CONTRIBUTING.md

# Contributing to Agent Manager

Thank you for your interest in contributing to Agent Manager! This document provides guidelines and instructions for contributing.

## Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/agent-manager.git
cd agent-manager
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install in development mode with all extras
pip install -e ".[dev,all]"
```

### 4. Set Up Database

```bash
# Create test database
createdb agent_manager_test

# Run schema
psql -U postgres -d agent_manager_test -f sql/schema.sql
```

### 4b. Set Up v0.2 Services (Optional - for integration testing)

v0.2 introduces built-in tools that require additional services. These are optional for basic development but required for integration tests.

#### Start All v0.2 Services

```bash
# Start all services (Neo4j, Ollama, MinIO, PostgreSQL instances)
docker-compose up -d

# Verify services are running
docker-compose ps

# View logs
docker-compose logs -f
```

#### Services Configuration

The docker-compose stack includes:

- **PostgreSQL instances** (3 total):
  - Port 5433: Agent Manager main database
  - Port 5432: Agent Mem database
  - Port 5434: Context Bridge database
  - Port 5435: Doc Vault database

- **Neo4j Graph Database**:
  - Port 7687: Bolt protocol
  - Port 7474: HTTP UI (http://localhost:7474)
  - User: neo4j
  - Password: neo4j_password_change_me

- **Ollama**:
  - Port 11434: API endpoint
  - Download default embedding model: `ollama pull nomic-embed-text`

- **MinIO**:
  - Port 9000: S3 API
  - Port 9001: Web Console (http://localhost:9001)
  - Username: minioadmin
  - Password: minioadmin

#### Stop Services

```bash
# Stop all services (keeps volumes)
docker-compose down

# Remove all services and volumes (clean start)
docker-compose down -v
```

### 5. Configure Environment

Create a `.env` file for testing:

```bash
# v0.1 Configuration
TEST_POSTGRES_HOST=localhost
TEST_POSTGRES_PORT=5432
TEST_POSTGRES_USER=postgres
TEST_POSTGRES_PASSWORD=postgres
TEST_POSTGRES_DB=agent_manager_test

# v0.2 Services (auto-configured if docker-compose running)
AGENT_MEM_POSTGRES_HOST=localhost
AGENT_MEM_POSTGRES_PORT=5432
AGENT_MEM_NEO4J_URI=bolt://localhost:7687
AGENT_MEM_OLLAMA_BASE_URL=http://localhost:11434

CONTEXT_BRIDGE_POSTGRES_HOST=localhost
CONTEXT_BRIDGE_POSTGRES_PORT=5434
CONTEXT_BRIDGE_OLLAMA_BASE_URL=http://localhost:11434

DOC_VAULT_POSTGRES_HOST=localhost
DOC_VAULT_POSTGRES_PORT=5435
DOC_VAULT_MINIO_ENDPOINT=localhost:9000

# Add API keys for integration tests (optional)
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
GOOGLE_API_KEY=xxx
XAI_API_KEY=xxx
```

## Development Workflow

### Running Tests

```bash
# Run all tests (unit only, v0.2 services optional)
pytest

# Run with coverage
pytest --cov=agent_manager --cov-report=html

# Run specific test file
pytest tests/unit/test_agent_manager.py

# Run with verbose output
pytest -v

# Run integration tests (requires docker-compose running)
pytest tests/integration/ -v

# Run only unit tests (skip integration)
pytest tests/unit/ -v

# Run tests for specific module
pytest tests/integration/tools/test_agent_mem_integration.py -v
```

### Code Quality

```bash
# Format code
black agent_manager/ tests/

# Lint code
ruff check agent_manager/ tests/

# Type check
mypy agent_manager/
```

### Before Committing

1. Run tests: `pytest`
2. Format code: `black .`
3. Lint code: `ruff check .`
4. Type check: `mypy agent_manager/`

## Contribution Guidelines

### Reporting Issues

- Use GitHub Issues
- Provide clear description
- Include steps to reproduce
- Add relevant logs/errors

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Add tests for new features
5. Ensure all tests pass
6. Update documentation
7. Commit with clear messages
8. Push to your fork
9. Create a Pull Request

### Commit Messages

Use clear, descriptive commit messages:

```
feat: add support for custom tools
fix: resolve database connection timeout
docs: update quick start guide
test: add tests for dependency manager
```

### Code Style

- Follow PEP 8
- Use type hints
- Write docstrings (Google style)
- Keep functions focused and small
- Add comments for complex logic

### Testing

- Write unit tests for new features
- Maintain >90% coverage
- Use meaningful test names
- Test edge cases
- Use fixtures appropriately

## Project Structure

```
agent-manager/
├── agent_manager/         # Main package
│   ├── core/             # Core managers
│   ├── database/         # Database layer
│   ├── providers/        # Model/tool providers
│   ├── models/           # Data models
│   ├── tools/            # Built-in tools
│   └── utils/            # Utilities
├── tests/                # Test suite
├── examples/             # Example scripts
├── docs/                 # Documentation
└── sql/                  # Database schema
```

## Release Process

1. Update version in `pyproject.toml`
2. Update CHANGELOG.md
3. Run full test suite
4. Create release tag
5. Build and publish to PyPI

## Questions?

Feel free to:
- Open an issue
- Start a discussion
- Reach out to maintainers

Thank you for contributing! 🎉
