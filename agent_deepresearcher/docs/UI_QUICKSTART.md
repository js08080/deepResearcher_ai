# DeepResearcher UI - Getting Started Guide

## Quick Start: 3 Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Application
```bash
python start_deepresearcher.py
```

This will:
- ✅ Start FastAPI backend on `http://localhost:8000`
- ✅ Start Streamlit frontend on `http://localhost:8501`
- ✅ Open browser automatically

### 3. Start Researching
1. Open http://localhost:8501 in your browser
2. Enter a research query (e.g., "Latest advances in AI safety")
3. Select research depth and source limit
4. Click "🚀 Start Research"
5. Watch real-time progress as agents work
6. View comprehensive results when complete
7. Export as Markdown or JSON

---

## Application Overview

### 🏠 Home Page (Research Interface)
**What it does:**
- Accepts research queries
- Configures research parameters
- Starts background research

**Features:**
- Rich text input with example prompts
- Research depth selector (shallow/deep/comprehensive)
- Source limit configuration (5-100 sources)
- API URL configuration
- Error handling and validation

**How to use:**
```
1. Type your research question
   Example: "How are large language models trained?"

2. Select research depth:
   • Shallow: Quick 1-2 iteration scan
   • Deep: Thorough 3-5 iteration analysis
   • Comprehensive: Full 5+ iteration investigation

3. Set source limit (default: 20)

4. Click "🚀 Start Research"

5. System will:
   - Initialize research session
   - Route to results page
   - Begin multi-agent research
```

---

### 📊 Results Page (Progress & Reports)
**What it does:**
- Tracks research progress in real-time
- Displays findings as they're discovered
- Shows final comprehensive report

**Real-time Metrics:**
- 🤖 Current Agent: Which agent is working (Retriever, Analyzer, Insight, Reporter)
- 📈 Iteration: Current iteration (e.g., 1/3, 2/3, 3/3)
- 📍 Status: pending, in_progress, completed
- 📚 Sources Found: Count of discovered sources
- 💡 Findings: Count of key insights
- ⚠️ Contradictions: Count of conflicting claims

**Tabs when Complete:**

#### Summary Tab
- Executive summary (written by AI)
- Research metadata
- Methodology overview
- Generation timestamp

#### Findings Tab
- **Core Findings**: Key insights with confidence scores
- **Hypotheses**: Generated theories based on findings
- Color-coded cards for easy scanning

#### Contradictions Tab
- **Contradictory pairs**: Side-by-side claims
- **Source attribution**: Which source said what
- **Severity levels**: Low/Medium/High importance

#### Sources Tab
- **Source Quality Assessment**: Overall credibility metrics
- **Average Credibility Score**: 0.0-1.0 rating
- **Credibility Breakdown**: How many high/medium/low sources
- **Academic Papers**: From arXiv with credibility badges
- **News Articles**: Publication source and credibility
- **Web Sources**: Domain and credibility rating

#### Analysis Tab
- **Statistics**: Total findings, contradictions, sources
- **Credibility Distribution**: Pie chart of source quality
- **Research Quality Metrics**: Overall assessment

#### Export Tab
- **Download Markdown**: Professional report format
- **Download JSON**: Structured data format
- **Markdown Preview**: See what you're downloading

---

### 📜 History Page (Past Research)
**Status**: Coming Soon  
**Features (when ready):**
- Browse all past research sessions
- Filter by date, topic, or depth
- Compare reports side-by-side
- Bulk export historical data
- Search within past research

---

### 📈 Admin Dashboard
**What it does:**
- Shows system-wide statistics
- Tracks performance metrics
- Monitors LLM usage and costs

**Metrics Displayed:**
- **Total Sessions**: How many research projects completed
- **Completed Research**: Finished investigations
- **In Progress**: Currently running research
- **Average Duration**: Time per research project

**Agent Performance:**
- Per-agent execution counts
- Average execution time per agent
- Success rate per agent

**LLM Usage:**
- Total tokens consumed
- Input vs output tokens
- Estimated API costs
- Cost trends

---

### ⚙️ Settings Page
**What it does:**
- Configure application behavior
- Test API connection
- Set research defaults

**Configuration Options:**

1. **API Configuration**
   - Base URL (default: http://localhost:8000)
   - Test connection button
   - Connection status indicator

2. **Research Parameters**
   - Minimum sources (default: 10)
   - Maximum iterations (default: 3)
   - Default research depth

3. **Display Settings**
   - Theme selection (Light/Dark/Auto)
   - Results per page (5-50)
   - Font size preferences (future)

4. **About Section**
   - Version info
   - Supported data sources
   - Technology stack
   - Feature list

---

## Detailed Workflow

### Step 1: Start Research
```
Home Page
  ↓
Enter Query: "Recent breakthroughs in quantum computing"
Select Depth: "Deep"
Set Sources: 30 max
  ↓
Click "Start Research"
  ↓
Session created (session_id returned)
  ↓
Auto-redirect to Results Page
```

### Step 2: Monitor Progress
```
Results Page - Auto-Refreshes Every 3 Seconds
  ↓
Status: "in_progress"
Current Agent: "Retriever"
Iteration: 1/3
Sources: 8/30
  ↓
(3 seconds pass, auto-refresh)
  ↓
Current Agent: "Analyzer"
Findings: 3
  ↓
(3 seconds pass, auto-refresh)
  ↓
Current Agent: "Insight"
Contradictions: 1
  ↓
(Continue until...)
  ↓
Status: "completed"
Current Agent: "Reporter"
```

### Step 3: View Results
```
Results Page - Complete
  ↓
Summary Tab: Read executive summary
  ↓
Findings Tab: Explore key insights
  ↓
Contradictions Tab: Review conflicting claims
  ↓
Sources Tab: Check credibility of sources
  ↓
Analysis Tab: View statistical breakdown
  ↓
Export Tab: Download report
```

### Step 4: Export & Share
```
Export Tab
  ↓
Option A: "Download as Markdown"
  - Professional report format
  - Perfect for sharing, writing, blogging
  - Includes all findings and sources
  ↓
Option B: "Download as JSON"
  - Structured data format
  - Perfect for API integration
  - Preserves all metadata
```

---

## Example Research Session

### Query: "AI Safety Current Research"

**Results:**

*Summary:*
> "Current AI safety research focuses on interpretability, alignment, and robustness. Leading institutions and researchers are investigating how to ensure large language models behave as intended and can be audited for potential harms..."

*Findings:*
1. Interpretability research is gaining funding (92% confidence)
2. Alignment with human values is critical focus (88% confidence)
3. Red-teaming has become standard practice (95% confidence)
4. Policy frameworks still underdeveloped (78% confidence)

*Contradictions:*
- **Timing of AGI**: DeepMind says 10-30 years, OpenAI says potentially sooner
- **Safety Priority**: Some argue safety should precede capability, others say parallel development

*Sources:*
- 12 arXiv papers (HIGH credibility)
- 5 news articles (MEDIUM credibility)
- 8 web articles (MEDIUM credibility)

*Export:*
- Click "Download as Markdown"
- File: `research_a4b2c3d4.md`
- Perfect for blog post or report

---

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Refresh page | F5 or Cmd+R |
| Open browser console | F12 |
| Clear cache | Cmd+Shift+Delete |
| Focus search | Cmd+K (Chrome) |
| Back | Alt+← |
| Forward | Alt+→ |

---

## Troubleshooting

### Issue: "Cannot connect to API"

**Solution:**
1. Check if backend is running on http://localhost:8000
2. Go to Settings page
3. Change API URL to correct server address
4. Click "Test Connection"
5. Should show "✅ Connected"

### Issue: "Research hangs at 'In Progress'"

**Solution:**
1. Check backend logs for errors
2. Try refreshing the page
3. Check if LLM API (OpenRouter) is accessible
4. Check API rate limits on OpenRouter account

### Issue: "Report not displayed after completion"

**Solution:**
1. Refresh page (browser F5)
2. Clear browser cache
3. Check if session ID is still valid (older than 1 hour?)
4. Try starting new research

### Issue: "Streamlit not starting"

**Solution:**
```bash
# Reinstall Streamlit
pip install --upgrade streamlit

# Clear cache
streamlit cache clear

# Try running again
streamlit run ui_streamlit.py
```

### Issue: "API error when starting research"

**Solution:**
1. Check backend logs
2. Verify query is 3-500 characters
3. Check internet connection
4. Verify OpenRouter API key is set
5. Check rate limits

---

## Advanced Features

### Custom API Configuration

**Remote API Server:**
```python
# Programmatic
import urllib.parse
params = urllib.parse.urlencode({"api_url": "https://api.example.com"})
# Visit: http://localhost:8501?{params}

# Or in Settings page
# API Configuration → Enter: https://api.example.com
# Click "Test Connection"
```

### Session Management

**View Current Session:**
- Session ID shown in sidebar
- Copy and save for later reference
- Used to access report via API

**Clear Session:**
- Click "Clear Session" in sidebar
- Starts fresh session
- Previous data preserved on server

### Bulk Operations

**Compare Multiple Researches** (Future):
```
Coming in v1.1:
- Select multiple past research sessions
- Side-by-side report comparison
- Identify trends across research
- Export comparative analysis
```

---

## Performance Tips

### Faster Research
1. **Narrow Scope**: More specific queries → faster results
2. **Shallow Depth**: Use "shallow" mode for quick overview
3. **Fewer Sources**: Set max sources to 15-20 instead of 100
4. **Fast Connection**: Wired internet faster than WiFi

### Better Results
1. **Clear Query**: Well-defined topics get better results
2. **Deep Research**: Use "deep" or "comprehensive" for thorough analysis
3. **High Source Limit**: 50+ sources for comprehensive coverage
4. **Key Terms**: Include specific keywords in query

### Optimal Settings
```
Quick Overview:
- Depth: "shallow"
- Max Sources: 10
- Time: ~10-15 seconds

Balanced Report:
- Depth: "deep"
- Max Sources: 20
- Time: ~20-30 seconds

Comprehensive Report:
- Depth: "comprehensive"
- Max Sources: 50
- Time: ~45-60 seconds
```

---

## API Integration

### Direct API Use (with curl)

```bash
# Start research
curl -X POST http://localhost:8000/api/research/start \
  -H "Content-Type: application/json" \
  -d '{
    "query": "AI safety research",
    "depth": "deep",
    "max_sources": 20
  }'

# Get status
curl http://localhost:8000/api/research/status/{session_id}

# Get report
curl http://localhost:8000/api/research/report/{session_id}
```

### Python Integration

```python
import requests

# Start research
response = requests.post(
    "http://localhost:8000/api/research/start",
    json={
        "query": "quantum computing advances",
        "depth": "comprehensive",
        "max_sources": 30
    }
)
session_id = response.json()["session_id"]

# Poll status
while True:
    status = requests.get(
        f"http://localhost:8000/api/research/status/{session_id}"
    ).json()
    
    if status["status"] == "completed":
        break
    time.sleep(3)

# Get report
report = requests.get(
    f"http://localhost:8000/api/research/report/{session_id}"
).json()
```

---

## Support & Help

### Getting Help
- 📖 Read: UI_IMPLEMENTATION_GUIDE.md (technical details)
- 💬 Check: FAQ section below
- 🐛 Report bugs: GitHub Issues
- 📧 Contact: support@deepresearcher.com

### FAQ

**Q: How long does research take?**  
A: 10-60 seconds depending on depth and sources. Complex queries may take longer.

**Q: Can I use my own LLM?**  
A: Not yet in v1.0. Planned for v1.2.

**Q: What if research fails?**  
A: Click "Stop" and start new research. Core errors are logged on backend.

**Q: Can I export to PDF?**  
A: Not in v1.0. Download Markdown then use Word/Google Docs to convert.

**Q: How many concurrent researches?**  
A: Limited by OpenRouter rate limit (usually 5-10 concurrent).

**Q: Are my searches private?**  
A: Data is stored locally. Not sent to third parties except LLM API.

---

## What's Next?

### Coming Soon
- 📜 History page (browse past research)
- 📊 Advanced analytics dashboard
- 🔗 Shareable research links
- 🔄 Batch research operations
- 📱 Mobile-optimized interface

### Feedback
Help us improve! Let us know:
- What features you need
- What's confusing
- What works well
- Feature ideas

---

**Version**: 1.0.0  
**Release Date**: February 14, 2026  
**Status**: Production Ready ✅

Enjoy your research! 🔬🚀
