# Development Guide

## Environment Setup

### Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Structure

- `src/` - Core application code
  - `core/` - Configuration, types, LLM provider
  - `storage/` - State persistence layer
  - `orchestration/` - Workflow management
  - `agents/` - Agent implementations
  - `tools/` - Tool definitions
  - `rag/` - Retrieval-augmented generation
  - `analysis/` - Analysis and synthesis
  - `reporting/` - Report generation
  - `monitoring/` - Metrics & logging

- `api/` - FastAPI service
  - `main.py` - App initialization
  - `routes/` - Endpoint implementations

- `tests/` - Test suite
- `data/` - Runtime data (auto-created, .gitignore'd)

## Running Locally

### 1. Activate Virtual Environment

```bash
# Windows
.\.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 2. Setup Environment File

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Start Development Server

```bash
python -m uvicorn api.main:app --reload --log-level debug
```

The server runs at `http://localhost:8000` with auto-reload enabled.

## Code Style

### Formatting

```bash
# Format with Black
black src/ api/ tests/

# Check with Ruff
ruff check src/ api/ tests/
```

### Type Checking

```bash
# Check types with mypy
mypy src/ api/
```

## Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test

```bash
pytest tests/test_storage.py::test_json_store_save -v
```

### Coverage Report

```bash
pytest tests/ --cov=src/ --cov-report=html
# Open htmlcov/index.html
```

### Mocking

Use `responses` or `pytest-mock`:

```python
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_something(mocker):
    mock = AsyncMock(return_value={"result": "ok"})
    mocker.patch("module.function", mock)
    # Test...
```

## Adding New Features

### New Tool

1. Define schema in `src/tools/definitions.py`:

```python
NEW_TOOL = ToolDefinition(
    name="tool_name",
    description="What it does",
    parameters={
        "param1": {"type": "string", "description": "..."},
    },
    required_fields=["param1"],
    rate_limit_per_minute=30,
    timeout_seconds=20,
)
```

2. Implement executor in `src/tools/executors.py`:

```python
async def execute_tool_name(param1: str) -> Dict[str, Any]:
    """Execute tool."""
    # Implementation
    return result
```

3. Connect to agents in `src/agents/base_agent.py`

### New Agent

1. Create agent class in `src/agents/{agent_name}.py`:

```python
from src.core.types import ResearchState
from langchain_core.messages import BaseMessage

class MyAgent:
    def __init__(self, settings):
        self.settings = settings
    
    async def run(self, state: ResearchState) -> ResearchState:
        """Execute agent logic."""
        # Process state
        return state
```

2. Register in LangGraph in `src/orchestration/supervisor.py`

### New Endpoint

1. Create route in `api/routes/{route_name}.py`:

```python
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/new")

@router.get("/status")
async def get_status():
    """Endpoint description."""
    return {"status": "ok"}
```

2. Include in `api/main.py`:

```python
from api.routes.new_route import router as new_router
app.include_router(new_router)
```

## Debugging

### Enable Debug Logging

```bash
export LOG_LEVEL=DEBUG
python -m uvicorn api.main:app --log-level debug
```

### Print Execution Trace

```python
from src.orchestration.session_manager import SessionManager

manager = SessionManager()
state = await manager.get_session(session_id)
print("Execution trace:")
for step in state["execution_trace"]:
    print(f"  {step['timestamp']} - {step['agent_name']}: {step['action']}")
```

### Inspect Checkpoints

```bash
# List all checkpoints for session
ls data/checkpoints/{session_id}/

# View specific checkpoint
cat data/checkpoints/{session_id}/0001.json | python -m json.tool
```

## Performance

### Profiling

```bash
# CPU profiling with cProfile
python -m cProfile -s cumtime -m uvicorn api.main:app

# Memory profiling
pip install memory-profiler
python -m memory_profiler api/main.py
```

### Optimization Checklist

- [ ] Use connection pooling for HTTP requests
- [ ] Cache embedding computations
- [ ] Batch LLM requests when possible
- [ ] Implement request deduplication
- [ ] Monitor JSON file I/O operations

## Database Migration (Future)

When upgrading from JSON to SQLite/PostgreSQL:

1. Update `src/storage/` with new backend
2. Implement migration script in `scripts/migrate_storage.py`
3. Change import in `api/main.py`:

```python
# From:
from src.storage.json_store import JSONFileStore

# To:
from src.storage.postgres_store import PostgresStore
```

## Deployment

### Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t deepresearcher:latest .
docker run -p 8000:8000 \
  -e OPENROUTER_API_KEY=your_key \
  deepresearcher:latest
```

### Environment

```bash
# Production
ENVIRONMENT=production
LOG_LEVEL=INFO
SESSION_MAX_CONCURRENT=100

# Development (already in .env.example)
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

## Useful Commands

```bash
# Format code
black src/ api/ tests/ && ruff check src/ api/ tests/ --fix

# Run type checking
mypy src/ api/

# Full test suite with coverage
pytest tests/ --cov=src/ -v

# Generate API docs
# Available at http://localhost:8000/docs (auto-generated by FastAPI)

# Clean cache and temporary files
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete

# List all sessions
cat data/sessions/*/metadata.json | python -m json.tool
```

## Monitoring & Logs

### View Daily Metrics

```bash
cat data/metrics/metrics_2026-02-14.json | python -m json.tool
```

### Check Session State

```bash
cat data/sessions/{session_id}/state.json | python -m json.tool
```

### Follow Server Logs

```bash
tail -f logs/app.log
```
