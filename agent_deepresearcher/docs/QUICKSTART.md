# Quick Start Guide

## 5-Minute Setup

### Step 1: Clone & Navigate
```bash
cd c:\Users\jeya_\Documents\AIMasterMind\DeepResearcher\agent_deepresearcher
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv .venv
.\.venv\Scripts\activate

# macOS/Linux
python -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure API Keys
```bash
# Copy example and edit with your keys
copy .env.example .env

# Edit .env with:
# OPENROUTER_API_KEY=your_key_from_openrouter.ai
# Other optional keys...
```

### Step 5: Run Service
```bash
python -m uvicorn api.main:app --reload
```

Visit: http://localhost:8000/docs (Swagger UI)

---

## First Research Query

### Using cURL
```bash
curl -X POST "http://localhost:8000/api/research?query=quantum+computing&depth=deep"
```

Response:
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "created",
  "query": "quantum computing"
}
```

### Check Status
```bash
curl "http://localhost:8000/api/research/550e8400-e29b-41d4-a716-446655440000/status"
```

### Get Results (When Complete)
```bash
curl "http://localhost:8000/api/research/550e8400-e29b-41d4-a716-446655440000/report" | jq .
```

---

## Common Commands

### Service Management
```bash
# Start development server (auto-reload)
python -m uvicorn api.main:app --reload

# Start production server
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000

# Check health
curl http://localhost:8000/health

# View stats
curl http://localhost:8000/status | python -m json.tool
```

### Testing
```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src/

# Run specific test
pytest tests/test_storage.py::TestJSONFileStore::test_save_and_load -v
```

### Development
```bash
# Format code
black src/ api/ tests/

# List all sessions
ls data/sessions/

# View session state
cat data/sessions/{session_id}/state.json | python -m json.tool

# Check metrics
cat data/metrics/metrics_2026-02-14.json | python -m json.tool

# View execution trace
cat data/checkpoints/{session_id}/0001.json | python -m json.tool
```

---

## Project Files Summary

| File/Folder | Purpose |
|-------------|---------|
| `api/main.py` | FastAPI service entry point |
| `src/core/settings.py` | Configuration & environment |
| `src/core/types.py` | Type definitions (ResearchState, etc.) |
| `src/storage/json_store.py` | File-based state persistence |
| `src/orchestration/session_manager.py` | Session lifecycle management |
| `src/orchestration/checkpoint_manager.py` | Execution step tracking |
| `src/core/llm_provider.py` | OpenRouter API integration |
| `src/tools/definitions.py` | Tool schemas & registry |
| `src/monitoring/metrics.py` | Metrics collection |
| `tests/test_storage.py` | Storage layer tests |
| `.env` | Environment variables (create from .env.example) |
| `requirements.txt` | Python dependencies |
| `README.md` | Project overview |
| `DEVELOPMENT.md` | Development guidelines |
| `API.md` | REST API reference |
| `ARCHITECTURE.md` | System design documentation |

---

## Key Concepts

### ResearchState
Central data structure containing:
- `query`: The research question
- `messages`: Conversation history with LLM
- `papers_found`: ArXiv papers retrieved
- `news_articles`: News sources found
- `web_sources`: Web search results
- `key_findings`: Synthesized insights
- `contradictions`: Conflicting claims found
- `execution_trace`: Log of agent actions

### Session Lifecycle
```
Create → In Progress → Complete → Expire (24h)
```
- Sessions stored as `data/sessions/{session_id}/state.json`
- In-memory cache for fast access
- Background cleanup deletes old sessions

### Tool Categories

**Retrieval:**
- `search_arxiv` - Academic papers
- `search_semantic_scholar` - With citations
- `search_news` - News articles
- `web_search` - General web

**Processing:**
- `parse_pdf` - Extract text from PDFs
- `search_vector_db` - Semantic search

**Analysis:**
- `detect_contradictions` - Find conflicts
- `verify_source` - Check credibility

### Agent Roles (Upcoming)
- **Paper Researcher** - Find academic sources
- **News Researcher** - Track current news
- **Web Researcher** - Search general web
- **Synthesis Agent** - Combine findings
- **Validation Agent** - Verify sources

---

## Environment Variables Reference

### Required
```
OPENROUTER_API_KEY=sk_live_...
```

### Optional (for additional sources)
```
NEWSAPI_KEY=...
SEMANTIC_SCHOLAR_API_KEY=...
HUGGINGFACE_TOKEN=...
```

### Service Settings
```
SERVICE_HOST=0.0.0.0              # Bind address
SERVICE_PORT=8000                 # Port number
ENVIRONMENT=development           # development|production
LOG_LEVEL=INFO                    # DEBUG|INFO|WARNING|ERROR
```

### Session Settings
```
SESSION_MAX_CONCURRENT=10         # Max sessions in memory
SESSION_TIMEOUT_HOURS=24          # Auto-delete after
SESSION_CLEANUP_INTERVAL_HOURS=6  # Cleanup frequency
```

### Research Settings
```
DEFAULT_RESEARCH_TIMEOUT_SECONDS=600  # Max time per research
DEFAULT_MAX_SOURCES=50                # Max papers/articles to retrieve
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'src'"
```bash
# Ensure you're in the project root:
cd agent_deepresearcher

# Verify venv is activated
# Windows: check for (.venv) in prompt
# macOS/Linux: check which python

# Reinstall:
pip install -e .
```

### "API Key 401 errors"
```bash
# Check .env has correct key
cat .env | grep OPENROUTER_API_KEY

# Get new key from https://openrouter.ai/keys
# Use fine-grained token (bound to specific models)
```

### "Max concurrent sessions reached"
```bash
# List active sessions
ls data/sessions/

# Delete old session
curl -X DELETE "http://localhost:8000/api/research/{session_id}"

# Or increase limit in .env
SESSION_MAX_CONCURRENT=20
```

### "Port 8000 already in use"
```bash
# Use different port
python -m uvicorn api.main:app --port 8001

# Or find and kill process
netstat -ano | findstr :8000
taskkill /PID {pid} /F
```

### "PDF parsing is slow"
```bash
# PDFs with scans need OCR (slow)
# Try text-only extraction:
# Use parse_pdf with extract_tables=false

# Or use different parser in tool definition
```

### Tests failing
```bash
# Ensure pytest-asyncio is installed
pip install pytest-asyncio

# Run with debug output
pytest tests/ -v -s

# Check for lingering processes
ps aux | grep python
```

---

## Next Steps

### Immediate (Ready Now)
1. Install dependencies: `pip install -r requirements.txt`
2. Configure `.env` with API keys
3. Start service: `python -m uvicorn api.main:app --reload`
4. Test endpoints at http://localhost:8000/docs

### Short-term (Next Phase)
1. Implement agent classes in `src/agents/`
2. Create tool executors in `src/tools/`
3. Wire up LangGraph orchestration
4. Test data source integrations

### Medium-term (Data Sources)
1. Implement arXiv integration
2. Add Semantic Scholar support
3. Connect NewsAPI
4. Setup web search with DuckDuckGo
5. PDF parser integration

### Long-term (Production Ready)
1. Full LangGraph implementation
2. Contradiction detection
3. Report generation
4. PostgreSQL migration
5. Production deployment

---

## Resources

### Documentation
- **README.md** - Project overview & features
- **DEVELOPMENT.md** - Development guidelines
- **API.md** - REST API reference with examples
- **ARCHITECTURE.md** - System design & component details

### External Links
- [OpenRouter](https://openrouter.ai) - LLM API provider
- [LangChain](https://python.langchain.com) - Agent framework
- [LangGraph](https://langchain-ai.github.io/langgraph) - Orchestration
- [FastAPI](https://fastapi.tiangolo.com) - Web framework
- [Chroma](https://www.trychroma.com) - Vector database
- [arXiv](https://arxiv.org/api) - Academic papers
- [NewsAPI](https://newsapi.org) - News aggregation

### Running Locally
```bash
# Format & lint
black . && ruff check . --fix

# Type check
mypy src/ api/

# Full test with coverage
pytest tests/ --cov=src/ -v

# Profile performance
python -m cProfile -s cumtime -m uvicorn api.main:app
```

---

## Support & Contributing

### Found a Bug?
1. Check existing issues
2. Create minimal reproduction
3. Submit issue with:
   - Error message
   - Steps to reproduce
   - Python version
   - OS/environment

### Want to Contribute?
1. Fork repository
2. Create feature branch
3. Add tests for new functionality
4. Follow code style (Black, Ruff)
5. Submit pull request

### Questions?
- GitHub Discussions
- Check DEVELOPMENT.md
- Review ARCHITECTURE.md for design decisions

---

## Glossary

- **Session**: Active research task with unique ID
- **State**: Complete research data (findings, sources, etc.)
- **Checkpoint**: Single agent execution step (saved to disk)
- **Agent**: Specialized AI component (e.g., paper researcher)
- **Tool**: Function agents can call (e.g., arXiv search)
- **Orchestration**: LangGraph routing between agents
- **RAG**: Retrieval-Augmented Generation (use external sources to enhance responses)
- **Vector DB**: Chroma - in-memory embeddings for semantic search
- **Contradiction**: Conflicting claims between sources
