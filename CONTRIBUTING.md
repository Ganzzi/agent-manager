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

### 5. Configure Environment

Create a `.env` file for testing:

```bash
TEST_POSTGRES_HOST=localhost
TEST_POSTGRES_PORT=5432
TEST_POSTGRES_USER=postgres
TEST_POSTGRES_PASSWORD=postgres
TEST_POSTGRES_DB=agent_manager_test

# Add API keys for integration tests (optional)
OPENAI_API_KEY=sk-xxx
```

## Development Workflow

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=agent_manager --cov-report=html

# Run specific test file
pytest tests/unit/test_agent_manager.py

# Run with verbose output
pytest -v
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
