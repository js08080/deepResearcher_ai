# Architecture & Design Documentation

## System Overview

Deep Researcher is a multi-agent AI system that orchestrates specialized agents to investigate research topics across multiple data sources. The architecture emphasizes modularity, zero infrastructure cost, and easy upgradability.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI REST Service                        │
│              (http://localhost:8000)                            │
│  /api/research, /api/admin, /health, /status                   │
└──────────────────────┬──────────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
┌───────▼────────────┐     ┌─────────▼──────────┐
│  Session Manager   │     │ Checkpoint Manager │
│ (In-Memory Cache   │     │ (JSON Files)       │
│  + File Sync)      │     └────────────────────┘
└────────┬───────────┘
         │
    ┌────▼─────────────────────────────┐
    │    State Storage Layer           │
    │  (JSONFileStore - abstraction)   │
    │  /data/sessions/                 │
    │  /data/checkpoints/              │
    │  /data/metrics/                  │
    └────┬──────────────────────────────┘
         │
    ┌────▼──────────────────────────┐
    │    LangGraph Orchestrator      │
    │  (Supervisor Pattern)          │
    │  Routes to agents              │
    └────┬───────────┬───────────┬───┴─────────┐
         │           │           │             │
    ┌────▼───┐  ┌───▼────┐  ┌──▼────┐  ┌────▼──┐
    │ Paper  │  │  News  │  │  Web  │  │Synth- │
    │Research│  │Research│  │Search │  │esis   │
    │ Agent  │  │ Agent  │  │ Agent │  │Agent  │
    └────────┘  └────────┘  └───────┘  └───────┘
         │           │           │             │
    ┌────┴───────────┴───────────┴─────────────┘
    │
    │         ┌──────────────────────┐
    │         │  LLM Provider Layer  │
    │         │  (OpenRouter)        │
    │         │  Token Counting      │
    │         │  Retry Logic         │
    │         └──────────────────────┘
    │                  │
    │    ┌─────────────┼─────────────┐
    │    │             │             │
    │  ┌─▼──┐      ┌──▼──┐      ┌───▼──┐
    │  │GPT │      │Claude│      │Other │
    │  │ 4  │      │Sonnet│      │Models│
    │  └────┘      └──────┘      └──────┘
    │
    ├─────────────┬───────────┬──────────┬──────────────┐
    │             │           │          │              │
┌───▼──┐  ┌──────▼──┐  ┌────▼──┐  ┌───▼────┐  ┌─────▼──┐
│arXiv │  │Semantic │  │NewsAPI│  │DuckDuck│  │Local   │
│ API  │  │Scholar  │  │       │  │Go      │  │PDFs    │
└──────┘  └─────────┘  └───────┘  └────────┘  └────────┘
    │             │           │          │              │
    └─────────────┴───────────┴──────────┴──────────────┘
                       │
            ┌──────────▼──────────┐
            │  Vector DB (Chroma) │
            │  Embeddings (HF)    │
            │  /data/chroma_db/   │
            └─────────────────────┘
                       │
            ┌──────────▼──────────┐
            │   Report Generator  │
            │  JSON, PDF, HTML    │
            │  Markdown output    │
            └─────────────────────┘
```

## Component Details

### 1. FastAPI Service Layer

**File:** `api/main.py`

Responsibilities:
- HTTP request handling
- Session lifecycle management
- Request validation
- Error handling
- CORS & security headers
- Health checks & monitoring

Key endpoints:
- `POST /api/research` - Start new research
- `GET /api/research/{id}/status` - Check progress
- `GET /api/research/{id}/report` - Get results
- `DELETE /api/research/{id}` - Cleanup
- `GET /status` - Service metrics
- `GET /admin/*` - Admin functions

Lifespan management:
- Startup: Initialize session manager background tasks
- Shutdown: Flush all sessions, cancel cleanup tasks

### 2. Session Manager

**File:** `src/orchestration/session_manager.py`

Manages research session lifecycle:

```
Create → In-Memory Cache → File Sync → Expire
         (for speed)      (for durability)
```

Features:
- **In-memory cache**: Dict of {session_id: ResearchState}
- **Lock mechanism**: Prevents race conditions
- **Automatic cleanup**: Background task deletes sessions >24h old
- **Concurrent limit**: Max 10 sessions (configurable)
- **Graceful shutdown**: Flushes all state to disk

Methods:
- `create_session(query, depth)` → session_id
- `get_session(session_id)` → ResearchState
- `update_session(session_id, state)` → None
- `delete_session(session_id)` → None
- `list_sessions(status?)` → [session_ids]
- `_cleanup_loop()` → background task

### 3. Storage Abstraction Layer

**Files:**
- `src/storage/base.py` - Protocol definition
- `src/storage/json_store.py` - JSON implementation
- `src/storage/sqlite_store.py` - Stub for future

Architecture allows swapping implementations without code changes:

```python
# Current (MVP)
store = JSONFileStore(base_dir="./data")

# After scaling (future, no code changes needed elsewhere)
store = SQLiteStore(connection_string="postgresql://...")
```

**JSONFileStore Details:**

Storage structure:
```
data/
├── sessions/
│   ├── {session_id1}/
│   │   └── state.json                    # Current session state
│   └── {session_id2}/
├── checkpoints/
│   ├── {session_id1}/
│   │   ├── 0001.json                     # Step 1
│   │   ├── 0002.json                     # Step 2
│   │   └── ...
│   └── {session_id2}/
├── metrics/
│   ├── metrics_2026-02-14.json
│   └── metrics_2026-02-13.json
└── chroma_db/                            # Vector database
    └── ... (Chroma internals)
```

Atomic writes:
- Write to temp file first
- Rename to final location (atomic operation)
- Prevents partial writes on crashes

Cleanup logic:
- Runs every 6 hours (configurable)
- Deletes files older than 24 hours
- Removes empty parent directories
- Logs operations for debugging

### 4. LLM Provider Layer

**File:** `src/core/llm_provider.py`

Handles all OpenRouter API interactions:

**OpenRouterProvider class:**
- Automatic retries with exponential backoff (2-60 sec)
- Token counting for cost estimation
- Model fallback chain: GPT-4 → Claude → GPT-3.5
- Cost tracking per request

Features:
- `query()` - Sync query with retries
- `stream_query()` - Streaming responses
- `count_tokens()` - Estimate token usage
- `get_token_stats()` - Usage summary
- Error resilience: Handles 429, timeouts, network errors

Retry strategy:
```python
@retry(
    wait=wait_exponential(multiplier=1, min=2, max=60),
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type((httpx.HTTPError,)),
)
```

### 5. Tool Definitions & Registry

**File:** `src/tools/definitions.py`

Tool ecosystem:

| Tool | Purpose | Rate Limit | Timeout |
|------|---------|-----------|---------|
| `search_arxiv` | Academic papers | 20/min | 30s |
| `search_semantic_scholar` | Papers + citations | 30/min | 30s |
| `search_news` | News articles | 60/min | 15s |
| `web_search` | DuckDuckGo | 50/min | 20s |
| `parse_pdf` | PDF extraction | 30/min | 60s |
| `search_vector_db` | Semantic search | 100/min | 10s |
| `detect_contradictions` | Find conflicts | 20/min | 30s |
| `verify_source` | Check credibility | 100/min | 15s |

Each tool definition:
- Strict JSON Schema validation
- Rate limiting parameters
- Timeout specifications
- Required vs optional fields

Tool registry allows:
- Dynamic tool availability
- Per-agent tool assignment
- Easy addition of new tools

### 6. Agent Architecture (Upcoming)

Will implement 5 specialized agents:

**Paper Research Agent**
- Uses: arXiv, Semantic Scholar, PDF parser
- Outputs: Structured paper summaries
- Focus: Academic rigor, citations

**News Research Agent**
- Uses: NewsAPI, web search
- Outputs: News timelines
- Focus: Source credibility, dates

**Web Research Agent**
- Uses: DuckDuckGo, page scraper
- Outputs: Web summaries
- Focus: Domain authority

**Synthesis Agent**
- Uses: Vector DB, contradiction detector
- Outputs: Integrated findings
- Focus: Consensus building

**Validation Agent**
- Uses: Citation verifier, fact checker
- Outputs: Verification report
- Focus: Quality assurance

### 7. LangGraph Orchestrator (Upcoming)

Supervisor pattern orchestrates agents:

```
User Query
    ↓
┌────────────────────────────────┐
│  Supervisor Agent              │
│  - Route to appropriate agent  │
│  - Check dependencies          │
│  - Manage context/memory       │
└────┬─────────────────────────┬─┘
     │                         │
     ├─→ Paper Agent ──→ Vector DB ──→ Synthesis
     ├─→ News Agent ──────────┘
     └─→ Web Agent ───────────┘
            ↓
        Validation Agent
            ↓
        Report Builder
            ↓
        Final Report
```

### 8. Vector Database (Upcoming)

**Chroma (embedded, zero-cost MVP)**

Alternatives for scaling:
- Weaviate: Self-hosted, hybrid search
- Pinecone: Serverless, managed
- Milvus: Distributed, open source

Configuration:
- Model: `sentence-transformers/all-mpnet-base-v2`
- Dimension: 768
- Similarity: Cosine distance
- Threshold: >0.7 for retrieval

### 9. Metrics & Monitoring

**File:** `src/monitoring/metrics.py`

Daily metrics stored as JSON:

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

Available via: `GET /api/admin/stats`

## Data Flow

### Research Execution Flow

```
1. User submits query
   POST /api/research?query=X&depth=deep

2. SessionManager creates session
   - Generates session_id (UUID)
   - Creates ResearchState
   - Stores to disk (data/sessions/{id}/state.json)
   - Caches in memory

3. LangGraph Orchestrator starts
   - Supervisor routes to agents
   - Each agent calls tools
   - Each step saved to checkpoint

4. Agents execute
   Paper Agent:
   - search_arxiv(query)
   - search_semantic_scholar(query)
   - parse_pdf(urls)
   
   News Agent:
   - search_news(query)
   - web_search(query)
   
   Web Agent:
   - web_search(query)

5. Synthesis Agent
   - Vector DB search for context
   - Aggregate findings
   - Detect contradictions

6. Validation Agent
   - Verify sources
   - Check URLs
   - Score credibility

7. Report Builder
   - Format results
   - Generate JSON/PDF/HTML
   - Save to session state

8. Return to client
   GET /api/research/{id}/report
```

### State Propagation

```
┌─────────────────────────────────────────┐
│  ResearchState (in FastAPI memory)      │
│  {                                      │
│    query, messages, papers_found,       │
│    news_articles, key_findings,         │
│    contradictions, execution_trace      │
│  }                                      │
└────────────┬──────────────────────────┘
             │ (on each agent step)
    ┌────────▼──────────┐
    │ Save to disk      │
    │ data/sessions/    │
    │ {id}/state.json   │
    └───────────────────┘
```

State updates happen:
- After each agent completes
- On contradiction detection
- Before report generation
- On errors (for recovery)

## Error Handling Strategy

### Retry Logic (Tenacity)

```python
@retry(
    wait=wait_exponential(multiplier=1, min=2, max=60),
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type((APIError, TimeoutError))
)
```

Applied to: All external API calls

### Circuit Breaker (Future)

When API fails 5× in a row:
1. Open circuit (stop trying)
2. Wait 60 seconds
3. Half-open: Try 1 request
4. If succeeds: Reset

### Graceful Degradation

```
If arXiv fails:
  Skip paper research → Continue with news & web

If NewsAPI fails:
  Skip news research → Continue with paper & web

If web search fails:
  Use only papers & news → Mark as incomplete

If LLM fails:
  Queue request → Retry later → Timeout after 10min
```

## Concurrency Model

### Session-Level Concurrency

```
Max 10 concurrent sessions (in-memory limit)
├─ Session 1: Parallel agent execution (LangGraph handles)
├─ Session 2: Independent graph traversal
├─ Session 3: Own state, own LLM calls
└─ ...
```

### Agent-Level Concurrency (Within Session)

LangGraph handles parallel execution:
```
Supervisor routes to:
├─ Paper Agent (current)
├─ Meanwhile: Can fetch more data
└─ When ready: Synthesis Agent processes
```

### API Call Concurrency

```
Session A: Calls arXiv → Wait 3 sec → Next call
Session B: Calls NewsAPI → No wait (different API)
Session C: Calls OpenRouter → Async HTTP (no wait)
```

## Scalability Path

### MVP (Current)
- JSON file storage
- 10 concurrent sessions
- In-memory cache

### v0.2 (Next)
- Add SQLite support (stub exists)
- Increase to 100 concurrent
- Redis for session cache

### v1.0 (Production)
- PostgreSQL for state
- Redis for caching
- Distributed agents
- Kubernetes deployment
- Multi-region support

### Zero-to-Production Migration

```python
# No code changes needed in agents/api except:

# OLD (api/main.py)
store = JSONFileStore("./data")

# NEW (api/main.py)  
store = PostgresStore(url="postgresql://...")

# Rest of code unchanged ✓
```

## Security Considerations

**Current (Development):**
- No authentication required
- Open CORS
- No rate limiting
- Logs to console

**Production Ready (Future):**
- [ ] API key authentication
- [ ] Request signing
- [ ] Rate limiting per IP
- [ ] HTTPS enforcement
- [ ] Audit logging
- [ ] PII redaction in logs
- [ ] Input validation/sanitization
- [ ] Output filtering

## Testing Strategy

### Unit Tests
- Storage operations
- Session lifecycle
- LLM provider retry logic
- Tool definitions

### Integration Tests
- Full session creation → completion
- Multi-agent orchestration
- Error recovery
- State persistence

### Load Tests (Future)
- Max concurrent sessions
- API call throughput
- Memory usage under load
- Vector DB performance

## Monitoring & Observability

### Metrics Collected
- Request count & latency
- LLM token usage & cost
- API error rates
- Session success/failure
- Data source statistics

### Logging
- Structured JSON logs
- Execution traces per session
- Checkpoint history
- Error details with stack traces

### Health Checks
- Service: `/health`
- Detailed: `/status`
- Admin: `/api/admin/stats`

### Data for Analysis
- Daily metrics: `data/metrics/metrics_DATE.json`
- Session history: `data/sessions/*/state.json`
- Execution trace: `data/checkpoints/*/STEP.json`
