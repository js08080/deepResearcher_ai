# API Reference

## Base URL
```
http://localhost:8000
```

## Health & Status Endpoints

### GET /health
Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "service": "Deep Researcher",
  "version": "0.1.0"
}
```

### GET /status
Get comprehensive service status and statistics

**Response:**
```json
{
  "service": "Deep Researcher",
  "status": "operational",
  "sessions": {
    "total_sessions": 5,
    "in_progress": 2,
    "completed": 3,
    "memory_cache_size": 2
  },
  "llm_usage": {
    "total_input_tokens": 125000,
    "total_output_tokens": 48000,
    "total_requests": 42,
    "total_errors": 1,
    "estimated_cost_usd": 4.27,
    "average_tokens_per_request": 2976.19
  },
  "daily_metrics": {
    "date": "2026-02-14",
    "total_queries": 42,
    "successful_queries": 40,
    "failed_queries": 2,
    "average_duration_sec": 185.32,
    "total_sources_retrieved": 284,
    "total_arxiv_papers": 125,
    "total_news_articles": 89,
    "total_web_sources": 70
  }
}
```

## Research Endpoints

### POST /api/research
Start a new research task

**Query Parameters:**
- `query` (string, required): Research question
  - Example: "quantum computing applications"
- `depth` (string, optional): Research depth
  - Options: "shallow" (default), "deep"
  - Default: "deep"
- `max_sources` (integer, optional): Maximum sources to retrieve
  - Default: 50
  - Range: 10-500

**Example:**
```bash
curl -X POST "http://localhost:8000/api/research?query=quantum+computing&depth=deep&max_sources=50"
```

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "created",
  "message": "Research session created",
  "query": "quantum computing applications",
  "depth": "deep"
}
```

**Error Response:**
```json
{
  "detail": "Max concurrent sessions (10) reached"
}
```
HTTP: 503 Service Unavailable

---

### GET /api/research/{session_id}/status
Get current status of research session

**Parameters:**
- `session_id` (path, required): Session UUID

**Example:**
```bash
curl "http://localhost:8000/api/research/550e8400-e29b-41d4-a716-446655440000/status"
```

**Response (In Progress):**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "query": "quantum computing applications",
  "status": "in_progress",
  "current_agent": "paper_researcher",
  "current_iteration": 3,
  "sources_found": 24,
  "contradictions_found": 2,
  "started_at": "2026-02-14T10:30:45.123456"
}
```

**Response (Completed):**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "query": "quantum computing applications",
  "status": "completed",
  "current_agent": "report_builder",
  "current_iteration": 7,
  "sources_found": 42,
  "contradictions_found": 3,
  "started_at": "2026-02-14T10:30:45.123456"
}
```

**Error Response:**
```json
{
  "detail": "Session not found"
}
```
HTTP: 404 Not Found

---

### GET /api/research/{session_id}/report
Get final research report

**Parameters:**
- `session_id` (path, required): Session UUID
- `format` (query, optional): Output format
  - Options: "json" (default), "pdf", "html", "markdown"
  - Default: "json"

**Example:**
```bash
curl "http://localhost:8000/api/research/550e8400-e29b-41d4-a716-446655440000/report?format=json"
```

**Response (JSON):**
```json
{
  "metadata": {
    "query": "quantum computing applications",
    "generated_at": "2026-02-14T11:15:30.123456",
    "duration_seconds": 2745,
    "sources_consulted": 42,
    "verification_status": "verified"
  },
  "executive_summary": "Quantum computing shows promise in cryptography, optimization, and drug discovery...",
  "key_findings": [
    {
      "finding": "Quantum computers can break current encryption within 10-15 years",
      "confidence": 0.92,
      "sources": [
        {
          "type": "paper",
          "title": "Quantum Threat Timeline",
          "authors": ["Author A", "Author B"],
          "url": "https://arxiv.org/abs/2024.12345",
          "citation": "Author et al. (2024)"
        }
      ]
    }
  ],
  "section_analysis": {
    "methodology": "Reviewed 42 sources including 25 peer-reviewed papers, 12 news articles, and 5 technical reports",
    "tools": "Combination of arXiv, Semantic Scholar, NewsAPI, and DuckDuckGo",
    "applications": "Cryptography, optimization, drug discovery, finance"
  },
  "contradictions_found": [
    {
      "topic": "Timeline for quantum advantage",
      "conflict": "Source A claims 5-10 years, Source B claims 15-20 years",
      "sources": [
        {
          "type": "paper",
          "title": "Near-term outlook",
          "authors": ["Source A Author"],
          "credibility": 0.88
        },
        {
          "type": "paper", 
          "title": "Long-term perspective",
          "authors": ["Source B Author"],
          "credibility": 0.82
        }
      ]
    }
  ],
  "references": [
    {
      "id": "arxiv_2024.12345",
      "type": "arxiv",
      "formatted": "Author et al. (2024). Title. arXiv:2024.12345",
      "url": "https://arxiv.org/abs/2024.12345",
      "authors": ["Author A", "Author B"],
      "year": 2024
    }
  ],
  "limitations": "Limited to English-language sources. Some recent preprints may not be peer-reviewed yet.",
  "next_research_directions": [
    "Investigate error correction advances",
    "Explore quantum computing hardware developments",
    "Analyze economic impact projections"
  ]
}
```

**Response (Not Ready):**
```json
{
  "status": "in_progress",
  "message": "Research still in progress",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```
HTTP: 202 Accepted

---

### DELETE /api/research/{session_id}
Delete research session and cleanup all associated data

**Parameters:**
- `session_id` (path, required): Session UUID

**Example:**
```bash
curl -X DELETE "http://localhost:8000/api/research/550e8400-e29b-41d4-a716-446655440000"
```

**Response:**
```json
{
  "status": "deleted",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Research session and data deleted"
}
```

---

## Admin Endpoints

### GET /api/admin/sessions
List all sessions

**Response:**
```json
{
  "total": 5,
  "sessions": [
    "550e8400-e29b-41d4-a716-446655440000",
    "660e8400-e29b-41d4-a716-446655440001",
    "770e8400-e29b-41d4-a716-446655440002"
  ]
}
```

---

### GET /api/admin/stats
Get comprehensive admin statistics

**Response:**
```json
{
  "session_statistics": {
    "total_sessions": 5,
    "in_progress": 2,
    "completed": 3,
    "memory_cache_size": 2
  },
  "llm_usage": {
    "total_input_tokens": 125000,
    "total_output_tokens": 48000,
    "total_requests": 42,
    "total_errors": 1,
    "estimated_cost_usd": 4.27
  },
  "all_daily_metrics": {
    "2026-02-14": {
      "date": "2026-02-14",
      "total_queries": 42,
      "successful_queries": 40,
      "failed_queries": 2,
      "average_duration_sec": 185.32,
      "total_sources_retrieved": 284
    },
    "2026-02-13": {
      "date": "2026-02-13",
      "total_queries": 35,
      "successful_queries": 34,
      "failed_queries": 1,
      "average_duration_sec": 178.45,
      "total_sources_retrieved": 251
    }
  }
}
```

---

### GET /api/admin/config
Get service configuration (non-sensitive)

**Response:**
```json
{
  "service_host": "0.0.0.0",
  "service_port": 8000,
  "environment": "development",
  "max_concurrent_sessions": 10,
  "session_timeout_hours": 24,
  "default_research_timeout_seconds": 600,
  "embedding_model": "sentence-transformers/all-mpnet-base-v2",
  "embedding_dimension": 768,
  "primary_model": "openai/gpt-4"
}
```

---

## Error Codes

| Status | Code | Message | Solution |
|--------|------|---------|----------|
| 400 | Bad Request | Invalid parameter format | Check query parameters and body |
| 404 | Not Found | Session not found | Verify session_id is correct |
| 503 | Service Unavailable | Max concurrent sessions reached | Delete old sessions or wait |
| 500 | Internal Error | Unexpected error | Check logs, retry later |

---

## Rate Limiting

Not enforced at API level (all endpoints unlimited), but individual data sources have limits:

| Source | Limit | Endpoint |
|--------|-------|----------|
| arXiv | 20 requests/min | `search_arxiv` |
| Semantic Scholar | 30 requests/min | `search_semantic_scholar` |
| NewsAPI | 60 requests/min | `search_news` |
| DuckDuckGo | 50 requests/min | `web_search` |

---

## WebSocket (Future)

Stream real-time research updates:

```websocket
WS /api/research/{session_id}/stream
```

Messages:
```json
{
  "type": "agent_start",
  "agent": "paper_researcher",
  "timestamp": "2026-02-14T10:30:45.123456"
}

{
  "type": "tool_call",
  "tool": "search_arxiv",
  "args": {"query": "quantum computing"}
}

{
  "type": "finding",
  "count": 5,
  "source_type": "arxiv"
}

{
  "type": "complete",
  "status": "success"
}
```

---

## Examples

### Python

```python
import requests
import time

BASE_URL = "http://localhost:8000"

# Start research
response = requests.post(
    f"{BASE_URL}/api/research",
    params={
        "query": "machine learning applications",
        "depth": "deep"
    }
)
session_id = response.json()["session_id"]
print(f"Started research: {session_id}")

# Poll status
while True:
    status = requests.get(f"{BASE_URL}/api/research/{session_id}/status").json()
    print(f"Status: {status['status']}")
    if status['status'] == 'completed':
        break
    time.sleep(5)

# Get report
report = requests.get(f"{BASE_URL}/api/research/{session_id}/report").json()
print(f"\nReport Summary: {report['executive_summary'][:200]}")
print(f"Sources: {len(report['references'])}")
print(f"Contradictions found: {len(report['contradictions_found'])}")
```

### JavaScript/Node.js

```javascript
const BASE_URL = 'http://localhost:8000';

async function startResearch(query) {
  const response = await fetch(`${BASE_URL}/api/research`, {
    method: 'POST',
    body: new URLSearchParams({
      query: query,
      depth: 'deep'
    })
  });
  return response.json();
}

async function pollStatus(sessionId) {
  while (true) {
    const response = await fetch(`${BASE_URL}/api/research/${sessionId}/status`);
    const status = await response.json();
    console.log(`Status: ${status.status}`);
    
    if (status.status === 'completed') {
      break;
    }
    await new Promise(r => setTimeout(r, 5000));
  }
}

async function getReport(sessionId) {
  const response = await fetch(`${BASE_URL}/api/research/${sessionId}/report`);
  return response.json();
}

// Usage
const result = await startResearch('artificial intelligence');
await pollStatus(result.session_id);
const report = await getReport(result.session_id);
console.log(report);
```

### cURL

```bash
# Start research
SESSION_ID=$(curl -s -X POST "http://localhost:8000/api/research?query=blockchain&depth=deep" \
  | jq -r '.session_id')

# Check status in loop
while true; do
  STATUS=$(curl -s "http://localhost:8000/api/research/$SESSION_ID/status" | jq -r '.status')
  echo "Status: $STATUS"
  if [ "$STATUS" = "completed" ]; then
    break
  fi
  sleep 5
done

# Get final report
curl -s "http://localhost:8000/api/research/$SESSION_ID/report" | jq '.executive_summary'
```
