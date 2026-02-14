# Deep Researcher - Multi-Agent AI Research System

An AI-powered research assistant that uses specialized agents to investigate topics across academic papers, news, and the web. The system integrates findings, detects contradictions, and generates structured research reports.

## Features

- **5 Specialized Agents**: Paper Researcher, News Analyst, Web Searcher, Synthesis Engine, Validation Agent
- **Multi-Source Retrieval**: arXiv, Semantic Scholar, NewsAPI, DuckDuckGo, local PDFs
- **RAG-Enhanced Search**: Vector embeddings + semantic search with source tracking
- **Contradiction Detection**: Identifies conflicting claims with source credibility analysis
- **Zero Infrastructure Cost**: File-based JSON storage (easily upgradeable to PostgreSQL)
- **FastAPI Service**: Async REST API with WebSocket support for streaming responses
- **Comprehensive Logging**: Structured JSON logging and execution traces

## Quick Start

### Prerequisites

- Python 3.10+
- Windows/macOS/Linux
- OpenRouter API key (free tier available at https://openrouter.ai)

### Installation

```bash
# Clone repository
cd agent_deepresearcher

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template and fill in API keys
copy .env.example .env
```

### Configuration

Edit `.env` with your API keys:

```bash
OPENROUTER_API_KEY=your_key_here
HUGGINGFACE_TOKEN=your_token_here
NEWSAPI_KEY=your_key_here
```

### Running the Service

```bash
# Development mode (auto-reload)
python -m uvicorn api.main:app --reload

# Production mode
python api/main.py
```

Service will start at `http://localhost:8000`

### API Examples

**Start research:**
```bash
curl -X POST "http://localhost:8000/api/research?query=quantum+computing&depth=deep"
```

**Check status:**
```bash
curl "http://localhost:8000/api/research/{session_id}/status"
```

**Get report:**
```bash
curl "http://localhost:8000/api/research/{session_id}/report"
```

**Check health:**
```bash
curl "http://localhost:8000/health"
```

**View stats:**
```bash
curl "http://localhost:8000/status"
```

## Project Structure

```
agent_deepresearcher/
├── src/
│   ├── core/              # Settings, types, LLM provider
│   ├── storage/           # JSON-based state persistence
│   ├── orchestration/     # Session & checkpoint management
│   ├── agents/            # Agent implementations (in progress)
│   ├── tools/             # Tool definitions & schemas
│   ├── rag/               # RAG & retrieval components
│   ├── analysis/          # Contradiction detection, synthesis
│   ├── reporting/         # Report generation & formatting
│   └── monitoring/        # Metrics collection
├── api/
│   ├── main.py           # FastAPI application
│   └── routes/           # API endpoint implementations
├── tests/                # Unit and integration tests
├── data/                 # Session state, checkpoints, metrics (auto-created)
├── .env.example          # Environment template
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Architecture

### Storage (Zero-Cost)

- **Checkpoints**: JSON files per agent step at `data/checkpoints/{session_id}/`
- **Sessions**: Active state at `data/sessions/{session_id}/state.json`
- **Metrics**: Daily summary at `data/metrics/metrics_{date}.json`

Storage abstraction layer allows swapping to PostgreSQL/SQLite without code changes.

### LLM Integration

- **Provider**: OpenRouter API (supports GPT-4, GPT-3.5, Claude)
- **Models**:
  - Report synthesis: GPT-4
  - Data retrieval: GPT-3.5-turbo (cost-effective)
  - Reasoning: Claude Sonnet
- **Features**: Automatic retries, token counting, cost tracking

### Data Sources

| Source | Tool | Rate Limit | API Key |
|--------|------|-----------|---------|
| arXiv | `search_arxiv` | 20/min | None |
| Semantic Scholar | `search_semantic_scholar` | 30/min | Optional |
| NewsAPI | `search_news` | 60/min | Required |
| DuckDuckGo | `web_search` | 50/min | None |
| PDF Files | `parse_pdf` | Local | N/A |

### Vector Database

- **Default**: Chroma (embedded, zero-cost)
- **Embedding Model**: `sentence-transformers/all-mpnet-base-v2` (768 dimensions)
- **Future**: Easily upgrade to Weaviate, Pinecone, or Milvus

## Development

### Running Tests

```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_storage.py -v

# With coverage
pytest tests/ --cov=src/
```

### Writing Storage Updates

All state changes use the abstraction layer:

```python
from src.orchestration.session_manager import SessionManager

manager = SessionManager()
session_id = await manager.create_session("research query")
state = await manager.get_session(session_id)
# Modify state...
await manager.update_session(session_id, state)
```

### Extending with New Tools

1. Add tool definition in `src/tools/definitions.py`
2. Implement tool executor in `src/tools/executors.py`
3. Connect to agent in `src/agents/base_agent.py`

## Monitoring

### Real-Time Metrics

```bash
curl http://localhost:8000/status
```

Returns: session stats, LLM token usage, daily metrics

### Historical Metrics

Daily metrics saved to `data/metrics/metrics_YYYY-MM-DD.json`:

```json
{
  "date": "2026-02-14",
  "total_queries": 42,
  "successful_queries": 40,
  "failed_queries": 2,
  "average_duration_sec": 185,
  "total_sources_retrieved": 284,
  "token_usage": {
    "input_tokens": 125000,
    "output_tokens": 48000
  },
  "estimated_cost_usd": 4.27
}
```

## Cost Tracking

The system tracks and estimates API costs:

- **OpenRouter**: Model-dependent pricing (view in `/status`)
- **Storage**: $0 (file-based)
- **Compute**: Your infrastructure cost

## Roadmap

### Phase 1-2 (Current)
- ✅ Project structure
- ✅ Storage abstraction
- ✅ FastAPI skeleton
- ✅ LLM integration
- ✅ Tool definitions

### Phase 3-4 (Next)
- [ ] Data source integrations (arXiv, NewsAPI, web)
- [ ] PDF parser
- [ ] Vector database setup

### Phase 5-7 (Research agents)
- [ ] Agent implementations
- [ ] LangGraph orchestration
- [ ] RAG pipeline
- [ ] Contradiction detection

### Phase 8+
- [ ] Advanced features
- [ ] Scale to production
- [ ] PostgreSQL upgrade path
- [ ] Multi-LLM support

## Troubleshooting

### "Max concurrent sessions reached"
- Increase `SESSION_MAX_CONCURRENT` in `.env`
- Delete old sessions: `DELETE /api/research/{session_id}`

### API Key errors
- Check `.env` has correct keys
- For OpenRouter, generate key at https://openrouter.ai/keys
- Ensure keys have proper permissions

### Slow PDF parsing
- PDFs with scans need OCR (slower)
- Use `extract_tables=false` for text-only extraction
- Consider pre-processing PDFs

## Contributing

1. Fork repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure tests pass
5. Submit pull request

## License

MIT License - see LICENSE file

## Support

- GitHub Issues: Bug reports and feature requests
- Discussions: Questions and ideas
- Email: support at deepresearcher.dev

## Citation

If you use Deep Researcher in research, please cite:

```bibtex
@software{deepresearcher2026,
  title={Deep Researcher: Multi-Agent AI Research System},
  author={Your Name},
  year={2026},
  url={https://github.com/yourusername/deepresearcher}
}
```
