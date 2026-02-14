# Getting Started Checklist

## ✅ Implementation Complete - Phase 1-2 (MVP Foundation)

Use this checklist to verify setup and next steps.

---

## Pre-Flight Checks

### Environment Setup
- [ ] Python 3.10+ installed
  - Verify: `python --version`
- [ ] Git installed
- [ ] In project directory: `agent_deepresearcher`
- [ ] Virtual environment created: `.venv` directory exists

### API Keys Ready
- [ ] OpenRouter API key obtained from https://openrouter.ai/keys
- [ ] (Optional) NewsAPI key from https://newsapi.org
- [ ] (Optional) Semantic Scholar API key

---

## Installation Steps

### 1. Create Virtual Environment
```bash
# Windows
python -m venv .venv
.\.venv\Scripts\activate

# macOS/Linux
python -m venv .venv
source .venv/bin/activate
```
- [ ] Virtual environment activated (check for `(.venv)` in prompt)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
- [ ] Installation completes without errors
- [ ] Verify: `pip list | grep fastapi` shows fastapi

### 3. Configure Environment
```bash
# Copy template
copy .env.example .env

# Edit .env file with your API keys
# At minimum: OPENROUTER_API_KEY
```
- [ ] `.env` file created
- [ ] `OPENROUTER_API_KEY` filled in with your key
- [ ] Other keys filled in (optional but helpful)

### 4. Verify Installation
```bash
# Quick import test
python -c "from src.core.settings import get_settings; print('✓ Setup OK')"
```
- [ ] No import errors
- [ ] Settings load successfully

---

## Run Service

### Start Development Server
```bash
python -m uvicorn api.main:app --reload
```
- [ ] Server starts without errors
- [ ] Message: "Uvicorn running on http://127.0.0.1:8000"

### Verify Service Health
```bash
# In another terminal:
curl http://localhost:8000/health
```
- [ ] Returns: `{"status":"healthy",...}`

### View API Documentation
- [ ] Open http://localhost:8000/docs in browser
- [ ] Swagger UI loads with all endpoints visible
- [ ] Can see: research, admin, health endpoints

---

## Run Tests

### Execute Test Suite
```bash
pytest tests/ -v
```
- [ ] All tests pass
- [ ] Storage tests: 10+ passing
- [ ] Session tests: 5+ passing

### View Coverage
```bash
pytest tests/ --cov=src/ -v
```
- [ ] Coverage >80% for core modules
- [ ] No critical missing coverage

---

## Try Your First Query

### Option 1: Using cURL
```bash
curl -X POST "http://localhost:8000/api/research?query=quantum+computing&depth=deep"
```
- [ ] Returns JSON with `session_id`
- [ ] Status shown as "created"

### Option 2: Using Python
```python
import requests
response = requests.post("http://localhost:8000/api/research", 
                        params={"query": "quantum computing"})
print(response.json())
```
- [ ] Same result as cURL

### Option 3: Using Swagger UI
- [ ] Navigate to http://localhost:8000/docs
- [ ] Find "POST /api/research" endpoint
- [ ] Click "Try it out"
- [ ] Enter query parameter
- [ ] Click "Execute"

### First Query Success
- [ ] Session ID received
- [ ] Status is "created"
- [ ] Can view at http://localhost:8000/status

---

## Explore Data Files

### Check Session Storage
```bash
# List all sessions
dir data\sessions\

# View session state
cat data\sessions\{session_id}\state.json | python -m json.tool
```
- [ ] `data/sessions/` directory created
- [ ] JSON files readable

### Check Metrics
```bash
# View today's metrics
cat data\metrics\metrics_YYYY-MM-DD.json | python -m json.tool
```
- [ ] Metrics file created
- [ ] Daily statistics captured

### Check Chroma Database
```bash
# Verify directory exists
dir data\chroma_db\
```
- [ ] `data/chroma_db/` directory created
- [ ] Ready for vector embeddings (Phase 5)

---

## Configuration Review

### Verify Settings Loaded
```bash
curl http://localhost:8000/api/admin/config
```
- [ ] Returns configuration JSON
- [ ] Embedding model shows correct
- [ ] Session limits match .env
- [ ] LLM models configured

### Check Service Stats
```bash
curl http://localhost:8000/status
```
- [ ] Returns detailed status
- [ ] Token usage shows 0 (not yet used)
- [ ] Session count shows attempts

---

## Documentation Review

### Quick Start
- [ ] Read QUICKSTART.md (5 min read)
- [ ] Understand 5-minute setup flow
- [ ] Know key commands

### API Reference
- [ ] Review API.md
- [ ] Understand endpoint formats
- [ ] See example requests/responses

### Architecture
- [ ] Review ARCHITECTURE.md section 1-3
- [ ] Understand storage abstraction
- [ ] Know session lifecycle

### Development
- [ ] Review DEVELOPMENT.md
- [ ] Know how to add new tools
- [ ] Understand testing strategy

---

## Project Structure Understanding

### Core Application
- [ ] Can find main app: `api/main.py`
- [ ] Understand settings: `src/core/settings.py`
- [ ] Know session manager: `src/orchestration/session_manager.py`
- [ ] Can locate tool definitions: `src/tools/definitions.py`

### Storage
- [ ] Know JSON store: `src/storage/json_store.py`
- [ ] Understand protocol: `src/storage/base.py`
- [ ] See SQLite stub: `src/storage/sqlite_store.py`

### Data Directories
- [ ] Sessions: `data/sessions/{id}/state.json`
- [ ] Checkpoints: `data/checkpoints/{id}/*.json`
- [ ] Metrics: `data/metrics/metrics_DATE.json`
- [ ] Vector DB: `data/chroma_db/` (future)

---

## Troubleshooting Verification

### Import Errors
```bash
# If getting ModuleNotFoundError:
python -c "import sys; print(sys.path)"
# Should include project root

# Fix:
cd agent_deepresearcher
pip install -e .
```
- [ ] Can import from `src`

### Port Conflicts
```bash
# If port 8000 in use:
python -m uvicorn api.main:app --port 8001
```
- [ ] Server starts on alternate port

### Missing Dependencies
```bash
# If any import fails:
pip install -r requirements.txt --upgrade
```
- [ ] All packages install cleanly

---

## Performance Verification

### Response Times
```bash
curl -w "Time: %{time_total}s\n" http://localhost:8000/health
```
- [ ] Health check <100ms
- [ ] Status endpoint <200ms

### File Operations
```bash
# Check data directory size
du -sh data\
```
- [ ] Initial setup <10MB
- [ ] Single session <1MB

### Memory Usage
```bash
# While running, check task manager
# or: tasklist | find python
```
- [ ] Service uses <500MB RAM
- [ ] Stable memory usage (no leaks)

---

## Next Steps Ready

### When to Move to Phase 3
- [ ] All tests passing
- [ ] Service running stable
- [ ] API responding correctly
- [ ] Documentation understood

### Phase 3 Preparation
- [ ] Note which data sources needed
- [ ] Identify optional API keys
- [ ] Understand tool execution flow
- [ ] Review agent architecture

---

## Development Environment

### IDE Setup
- [ ] VS Code with Python extension
- [ ] Installed extensions:
  - [ ] Python
  - [ ] Pylance
  - [ ] Pytest
- [ ] Linter configured (Ruff)
- [ ] Formatter configured (Black)

### Pre-Commit Checks
```bash
# Before committing:
black . && ruff check . --fix && pytest tests/
```
- [ ] All checks pass
- [ ] Code formatted consistently

### Git Setup
```bash
git init
git add .
git commit -m "Initial MVP foundation"
```
- [ ] Repository initialized
- [ ] Changes committed
- [ ] .gitignore prevents data/ and logs/ commits

---

## Knowledge Base

### Key Concepts Understood
- [ ] Session: Research task with UUID
- [ ] State: Complete research data
- [ ] Checkpoint: Single agent step
- [ ] Storage abstraction: Swappable backends
- [ ] Tool: Function agents can call
- [ ] Orchestration: LangGraph routing (upcoming)

### Architecture Layers
- [ ] API Service (FastAPI)
- [ ] Session Manager (lifecycle)
- [ ] State Storage (abstraction)
- [ ] LLM Provider (OpenRouter)
- [ ] Tools (definitions & schemas)
- [ ] Monitoring (metrics)

### Data Flow
- [ ] Request → Session creation
- [ ] Session → In-memory cache
- [ ] Cache → File persistence
- [ ] Agents → Tool execution
- [ ] Tools → State updates

---

## Ready for Development?

### Final Checklist
- [ ] Environment variables configured
- [ ] All tests passing
- [ ] API serving requests
- [ ] Documentation read and understood
- [ ] Project structure explored
- [ ] Data directories verified
- [ ] Ready to implement Phase 3

### If Everything Checks Out
```
✅ You're ready to start Phase 3!
   (Data Source Integrations)
```

---

## Quick Reference Commands

### Service
```bash
# Start
python -m uvicorn api.main:app --reload

# Health check
curl http://localhost:8000/health

# View stats
curl http://localhost:8000/status
```

### Testing
```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src/

# Specific test
pytest tests/test_storage.py::TestJSONFileStore -v
```

### Code Quality
```bash
# Format
black src/ api/ tests/

# Lint
ruff check src/ api/ tests/ --fix

# Type check
mypy src/ api/
```

### Inspection
```bash
# List sessions
ls data/sessions/

# View session state
cat data/sessions/{id}/state.json | python -m json.tool

# View metrics
cat data/metrics/metrics_2026-02-14.json | python -m json.tool
```

---

## Support

If stuck at any point:
1. Check **QUICKSTART.md** for setup help
2. Review **DEVELOPMENT.md** for troubleshooting
3. See **API.md** for endpoint questions
4. Read **ARCHITECTURE.md** for design questions

Good luck! 🚀
