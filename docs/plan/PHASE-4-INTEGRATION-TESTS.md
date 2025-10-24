# v0.2 Phase 4: Integration Testing Plan

## Overview

Phase 4 focuses on validating all v0.2 tools and services work correctly with real external dependencies (Docker containers). This phase bridges unit testing (mocked services) to production deployment.

## Goals

1. **Validate Service Integration**: Ensure all v0.2 services work with real dependencies
2. **End-to-End Testing**: Test complete agent workflows with real services
3. **Error Handling**: Verify graceful degradation and error recovery
4. **Performance**: Measure real-world performance with Docker services
5. **Documentation**: Create example scripts demonstrating all features

## Architecture

```
Agent Manager
├─ AgentMem (Real Neo4j + Ollama + PostgreSQL)
├─ ContextBridge (Real Ollama + PostgreSQL)
└─ DocVaultSDK (Real MinIO + PostgreSQL)
     │
     └─ Docker Services
        ├─ PostgreSQL instances (3x)
        ├─ Neo4j
        ├─ Ollama
        └─ MinIO
```

## Phase 4 Implementation Plan

### Task 1: Integration Test Structure

Create test framework for integration testing:

```
tests/
├─ integration/                          # NEW
│  ├─ __init__.py
│  ├─ conftest.py                        # Docker/service fixtures
│  ├─ test_agent_mem_integration.py      # AgentMem + Neo4j tests
│  ├─ test_context_bridge_integration.py # ContextBridge + Ollama tests
│  ├─ test_doc_vault_integration.py      # DocVault + MinIO tests
│  └─ test_agent_execution.py            # End-to-end agent tests
```

**Fixtures needed**:
- `docker_services` - Start/stop Docker containers
- `agent_mem_client` - Real AgentMem instance
- `context_bridge_client` - Real ContextBridge instance
- `doc_vault_client` - Real DocVaultSDK instance
- `agent_manager` - Real AgentManager with all services

### Task 2: Docker Service Management

Create fixtures for Docker service lifecycle:

```python
@pytest.fixture(scope="session")
def docker_services():
    """Start/stop Docker services for test session"""
    # Start docker-compose
    subprocess.run(["docker-compose", "up", "-d"], check=True)
    
    # Wait for health checks
    wait_for_services()
    
    yield
    
    # Cleanup
    subprocess.run(["docker-compose", "down"], check=True)

@pytest.fixture
def agent_manager(docker_services):
    """Create AgentManager with real services"""
    db_manager = PostgresManager(config)
    manager = AgentManager(db_manager)
    return manager
```

### Task 3: Agent Mem Integration Tests

Test memory management with real Neo4j:

```python
async def test_memory_create_and_retrieve(agent_manager):
    """Test creating and retrieving memories with real Neo4j"""
    # Create memory via memory_create tool
    # Verify it's stored in Neo4j
    # Retrieve via memory_get_active tool
    # Validate structure

async def test_memory_search_with_embeddings(agent_manager):
    """Test memory search with real Ollama embeddings"""
    # Create multiple memories
    # Search with Ollama embeddings
    # Verify relevance ranking
    # Validate semantic search

async def test_memory_consolidation(agent_manager):
    """Test memory consolidation trigger"""
    # Create many memory updates
    # Trigger consolidation
    # Verify promotion to longterm
    # Validate Neo4j relationships

async def test_memory_multi_tenancy(agent_manager):
    """Test memory isolation between organizations"""
    # Create memory for org1
    # Create memory for org2
    # Verify isolation
    # Test search only returns org-specific results
```

### Task 4: Context Bridge Integration Tests

Test documentation search with real Ollama:

```python
async def test_documentation_crawl_and_index(agent_manager):
    """Test crawling documentation and storing embeddings"""
    # Crawl sample documentation
    # Verify storage in PostgreSQL
    # Verify embeddings in Ollama
    # Test retrieval

async def test_documentation_search_hybrid(agent_manager):
    """Test hybrid search (BM25 + vector)"""
    # Index test documents
    # Search with hybrid approach
    # Verify ranking quality
    # Validate BM25 + vector weights

async def test_documentation_long_form(agent_manager):
    """Test searching long-form documentation"""
    # Index large documentation
    # Test chunking and overlap
    # Verify search relevance
    # Measure performance
```

### Task 5: Doc Vault Integration Tests

Test document management with real MinIO:

```python
async def test_document_upload_and_retrieve(agent_manager):
    """Test uploading and retrieving documents from MinIO"""
    # Upload test document
    # Verify in MinIO
    # Retrieve and validate
    # Test versioning

async def test_document_metadata(agent_manager):
    """Test document metadata storage and retrieval"""
    # Upload with metadata
    # Query by metadata
    # Verify PostgreSQL storage
    # Test access control

async def test_document_lifecycle(agent_manager):
    """Test full document lifecycle"""
    # Create → Upload → Retrieve → Update → Delete
    # Verify state transitions
    # Test cleanup
    # Validate error handling
```

### Task 6: Agent Execution Integration Tests

Test complete agent workflows:

```python
async def test_agent_with_memory_tools(agent_manager):
    """Test agent execution with memory tools"""
    # Create agent with memory tools
    # Execute user prompt
    # Verify memory operations called
    # Validate results

async def test_agent_with_doc_tools(agent_manager):
    """Test agent execution with document tools"""
    # Create agent with doc tools
    # Upload documents via agent
    # Search documents via agent
    # Validate end-to-end flow

async def test_agent_error_recovery(agent_manager):
    """Test agent handles service failures gracefully"""
    # Stop Neo4j
    # Attempt memory operation
    # Verify graceful error handling
    # Restart and verify recovery
    # Test resilience
```

### Task 7: Performance Testing

Measure real-world performance:

```python
async def test_memory_search_performance(agent_manager, benchmark):
    """Benchmark memory search with Ollama"""
    # Create N memories
    # Benchmark search speed
    # Validate < 500ms for typical queries
    # Measure throughput

async def test_document_upload_performance(agent_manager, benchmark):
    """Benchmark document upload to MinIO"""
    # Create test documents (various sizes)
    # Benchmark upload speed
    # Validate < 1s for typical documents
    # Test large file handling

async def test_agent_execution_performance(agent_manager, benchmark):
    """Benchmark full agent execution"""
    # Execute agent with all tools
    # Measure end-to-end time
    # Profile service calls
    # Identify bottlenecks
```

## Implementation Checklist

### Step 1: Setup Docker Testing
- [ ] Create `tests/integration/conftest.py`
- [ ] Add Docker service fixtures
- [ ] Add health check utilities
- [ ] Add cleanup handlers

### Step 2: Memory Testing
- [ ] Create `tests/integration/test_agent_mem_integration.py`
- [ ] Implement create/retrieve tests
- [ ] Implement search tests
- [ ] Implement consolidation tests
- [ ] Run and validate

### Step 3: Documentation Testing
- [ ] Create `tests/integration/test_context_bridge_integration.py`
- [ ] Implement crawl/index tests
- [ ] Implement search tests
- [ ] Run and validate

### Step 4: Document Testing
- [ ] Create `tests/integration/test_doc_vault_integration.py`
- [ ] Implement upload/retrieve tests
- [ ] Implement lifecycle tests
- [ ] Run and validate

### Step 5: Agent Testing
- [ ] Create `tests/integration/test_agent_execution.py`
- [ ] Implement workflow tests
- [ ] Implement error handling tests
- [ ] Implement multi-service tests
- [ ] Run and validate

### Step 6: Performance Testing
- [ ] Add performance benchmarks
- [ ] Measure baseline metrics
- [ ] Document performance profiles
- [ ] Identify optimization opportunities

## Success Criteria

- ✅ All integration tests pass with real services
- ✅ Service error handling validated
- ✅ Performance meets expectations (< 1s typical operations)
- ✅ Memory/CPU usage reasonable
- ✅ Multi-tenancy isolation verified
- ✅ Error recovery working
- ✅ Example scripts working
- ✅ Documentation complete

## Timeline

**Estimated Duration**: 1-2 hours

1. Setup (15 min) - Create test structure
2. Memory tests (20 min) - Integration with Neo4j
3. Documentation tests (20 min) - Integration with Ollama
4. Document tests (20 min) - Integration with MinIO
5. Agent tests (15 min) - End-to-end workflows
6. Performance (10 min) - Benchmarking
7. Documentation (10 min) - Example scripts

## Dependencies

- Docker and docker-compose running
- All services healthy (verified by health checks)
- pytest-asyncio for async test support
- pytest-benchmark for performance testing

## Git Strategy

**Commits planned**:
1. `test: Add integration test structure and fixtures`
2. `test: Add Agent Mem integration tests`
3. `test: Add Context Bridge integration tests`
4. `test: Add Doc Vault integration tests`
5. `test: Add agent execution integration tests`
6. `test: Add performance benchmarks`

## Notes

- **Docker services**: Must be running before tests
- **Database state**: Clear between test runs for isolation
- **Async**: All integration tests are async
- **Fixtures**: Session-scoped for Docker, function-scoped for tests
- **Cleanup**: Proper teardown to prevent resource leaks

## Next After Phase 4

Once Phase 4 is complete:
- Phase 5: Example scripts and documentation
- Phase 6: Code quality and release prep
- Tag v0.2.0 release
