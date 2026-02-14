# DeepResearcher UI Implementation Guide

## Technology Choice: Streamlit ✅

### Why Streamlit Over Gradio?

| Feature | Streamlit | Gradio | Winner |
|---------|-----------|--------|--------|
| **Multi-page apps** | ✅ Full support | ❌ Limited | Streamlit |
| **Session state** | ✅ Excellent | ⚠️ Basic | Streamlit |
| **Real-time updates** | ✅ Auto-rerun | ⚠️ Manual polling | Streamlit |
| **Complex layouts** | ✅ Columns, tabs, expanders | ⚠️ Grid-based | Streamlit |
| **Data display** | ✅ Rich formatting | ⚠️ Simpler | Streamlit |
| **Custom styling** | ✅ CSS support | ⚠️ Limited | Streamlit |
| **Sidebar** | ✅ First-class | ❌ Not native | Streamlit |
| **Speed of development** | ✅ Rapid | ✅ Very rapid | Tie |
| **Production deployment** | ✅ Streamlit Cloud | ✅ HF Spaces | Tie |

**Verdict:** **Streamlit is ideal** for building complex research applications with multi-page navigation, state persistence, and real-time progress tracking.

---

## UI Application Structure

### Main Application: `ui_streamlit.py`

**Single-file modular architecture** with 5 main pages:

#### 1. Home Page (`page_home()`)
- Research query input form
- Research depth selector (shallow/deep/comprehensive)
- Source limit configuration
- API configuration sidebar
- Quick start examples

**Features:**
- Form validation
- Real-time API configuration
- Instant session initialization
- Auto-redirect to results

#### 2. Results Page (`page_results()`)
- Live research progress tracking
- Agent activity monitoring
- Finding count updates
- Session management controls
- Auto-refresh for in-progress research
- Detailed report display when complete

**Features:**
- Real-time status polling
- Agent name display
- Iteration tracking
- Metric cards for key statistics
- Automatic page refresh

#### 3. History Page (`page_history()`)
- Past research sessions list (future)
- Session filtering and search
- Report comparison view
- Export historical data

**Status:** Template ready for implementation

#### 4. Admin Dashboard (`page_admin()`)
- System-wide statistics
- Agent performance metrics
- LLM usage tracking
- Cost estimation
- Session analytics

**Metrics Displayed:**
- Total sessions
- Completed research count
- In-progress count
- Average duration
- Per-agent execution stats
- Token usage and costs

#### 5. Settings Page (`page_settings()`)
- API URL configuration
- Research parameter defaults
- Display preferences
- Connection testing
- About/Help section

**Configuration Options:**
- Min/max sources
- Max iterations
- Theme selection
- Results per page

---

## Report Display Components

### Tab 1: Summary (`render_summary_tab()`)
- Executive summary text
- Research metadata
- Methodology overview
- Generation timestamp

### Tab 2: Findings (`render_findings_tab()`)
- Core findings with confidence scores
- Hypothesis section (separate from findings)
- Finding cards with styling
- Confidence percentage display

### Tab 3: Contradictions (`render_contradictions_tab()`)
- Contradiction pairs with expanders
- Side-by-side claim comparison
- Source attribution
- Severity level indicators

### Tab 4: Sources (`render_sources_tab()`)
- Credibility breakdown statistics
- Average credibility score
- Academic papers (with links)
- News articles (with publication)
- Web sources (with domain info)
- Credibility badges (high/medium/low)

### Tab 5: Analysis (`render_analysis_tab()`)
- Finding statistics
- Source quality assessment
- Credibility distribution pie chart
- Theme extraction

### Tab 6: Export (`render_export_tab()`)
- Markdown download button
- JSON download button
- Report preview
- Filename customization

---

## Session Management

### Session State Variables
```python
st.session_state.api_url              # API endpoint (default: http://localhost:8000)
st.session_state.current_session_id   # Active session UUID
st.session_state.research_status      # Current progress object
st.session_state.research_report      # Completed report data
st.session_state.research_query       # Original query text
```

### Session Lifecycle
1. **Initialization**: User enters query and submits form
2. **API Call**: POST to `/api/research/start`
3. **Session Created**: API returns session_id
4. **Polling**: GET `/api/research/status/{session_id}` every 3 seconds
5. **Completion**: Poll returns status='completed'
6. **Report Retrieval**: GET `/api/research/report/{session_id}`
7. **Display**: Render tabs with report data

### Auto-Refresh Mechanism
```python
if status.get('status') == 'in_progress':
    st.info("Research is in progress. Auto-refreshing in 3 seconds...")
    time.sleep(3)
    st.rerun()  # Automatically refresh page
```

---

## API Integration Points

### Required Endpoints

The Streamlit app expects these FastAPI endpoints (all already implemented):

1. **POST `/api/research/start`**
   - Input: `ResearchRequest` (query, depth, max_sources)
   - Output: `{"session_id": "uuid", "status": "pending"}`
   - Used: Homepage form submission

2. **GET `/api/research/status/{session_id}`**
   - Output: `ResearchStatusResponse`
   - Used: Real-time progress tracking
   - Polling interval: 3 seconds

3. **GET `/api/research/report/{session_id}`**
   - Output: Complete research report JSON
   - Used: Display findings, contradictions, sources
   - Called: When status=='completed'

4. **GET `/api/admin/stats`**
   - Output: `AdminStatsResponse`
   - Used: Admin dashboard metrics
   - Requires: Admin access (future)

5. **GET `/health`**
   - Output: `{"status": "healthy"}`
   - Used: Connection testing

---

## UI Styling & Customization

### Custom CSS
The app includes custom CSS for:
- **Finding cards** (.finding-card) - Light blue with left border
- **Contradiction cards** (.contradiction-card) - Red theme
- **Source cards** (.source-card) - Green theme
- **Credibility badges** (.credential-high/medium/low) - Color-coded

### Color Scheme
```
Primary: #667eea (Purple)
Secondary: #764ba2 (Dark Purple)
Success: #51cf66 (Green)
Warning: #ff6b6b (Red)
Background: #f0f4ff (Light blue)
```

### Responsive Design
- 2-column layouts on desktop
- Mobile-responsive columns
- Expanders for complex content
- Tabs to organize large datasets

---

## Running the Application

### Prerequisites
```bash
# Install dependencies
pip install -r requirements.txt

# Ensure FastAPI backend is running
python -m uvicorn api.main:app --reload --port 8000
```

### Start Streamlit
```bash
# From project root
streamlit run ui_streamlit.py

# Or with custom port
streamlit run ui_streamlit.py --server.port 8501

# Or with remote server URL for production
streamlit run ui_streamlit.py -- --api-url https://api.deepresearcher.com
```

### Default Configuration
- **Streamlit Port**: 8501
- **API URL**: http://localhost:8000
- **Auto-refresh**: Every 3 seconds (research in progress)
- **Session Timeout**: Browser refresh clears session

---

## Features Breakdown

### 1. Research Interface
✅ Text input with placeholder examples
✅ Depth selector (3 options)
✅ Source limit slider
✅ Form validation
✅ Error handling with user-friendly messages

### 2. Progress Tracking
✅ Real-time agent display
✅ Iteration counter
✅ Finding count
✅ Contradiction count
✅ Auto-refresh status
✅ Stop/Clear session buttons

### 3. Results Display
✅ Executive summary with formatting
✅ Key findings list with confidence
✅ Hypotheses section
✅ Contradiction pairs with severity
✅ Source list with links
✅ Credibility assessment
✅ Methodology overview

### 4. Report Management
✅ Multi-tab interface
✅ Markdown export
✅ JSON export
✅ Markdown preview
✅ Customizable filenames
✅ Session persistence (within browser session)

### 5. Admin Features
✅ System statistics
✅ Agent performance metrics
✅ LLM usage tracking
✅ Cost estimation
✅ Session analytics

### 6. Configuration
✅ Dynamic API URL configuration
✅ Test connection button
✅ Research parameter defaults
✅ Theme selection
✅ Display preferences

---

## UI/UX Highlights

### User-Friendly Features
1. **Smart Defaults**: Pre-filled examples in research query
2. **Visual Feedback**: Color-coded credibility badges
3. **Progress Indicators**: Agent names, iterations, finding counts
4. **Quick Actions**: One-click report export
5. **Helpful Tooltips**: Hover text on all settings
6. **Error Handling**: Clear error messages with recovery options
7. **Mobile Responsive**: Works on desktop and mobile
8. **Accessibility**: Semantic HTML, proper contrast ratios

### Navigation Ease
1. **Sidebar Navigation**: Quick page switching
2. **Back Button**: Natural browser back works
3. **Session Indicators**: Clear display of active session
4. **Quick Links**: Direct links to sources in report

### Performance
1. **Lazy Loading**: Tabs only render when clicked
2. **Streaming Results**: No page freeze during API calls
3. **Efficient Rendering**: Only updates changed elements
4. **Caching**: Streamlit automatically caches API responses

---

## Extensibility

### Adding New Pages
```python
def page_new_feature():
    st.title("🆕 New Feature")
    # Page content
    render_sidebar()  # Optional

# In main():
elif page == "🆕 New":
    page_new_feature()
```

### Custom Components
```python
def render_custom_card(title, content, icon="📌"):
    st.markdown(f"""
    <div class='custom-card'>
        {icon} <b>{title}</b>
        <br/>{content}
    </div>
    """, unsafe_allow_html=True)
```

### Adding Report Tabs
```python
# In render_report_tabs():
with tabs[6]:  # New tab
    render_new_tab(report)

# Then create:
def render_new_tab(report):
    st.subheader("New Feature")
    # Implementation
```

---

## Deployment Options

### Local Development
```bash
streamlit run ui_streamlit.py
# Visit: http://localhost:8501
```

### Streamlit Cloud (Free)
```bash
# Push repo to GitHub
# Go to share.streamlit.io
# Deploy with 1 click
```

### Docker Deployment
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "ui_streamlit.py"]
```

### Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name research.example.com;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Testing the UI

### Test Scenarios

1. **Home Page Flow**
   - Enter valid query
   - Select research depth
   - Click "Start Research"
   - Verify redirect to results page

2. **Results Page Flow**
   - Check initial status ("In Progress")
   - Verify auto-refresh every 3 seconds
   - Wait for completion
   - Check report display

3. **Report Tabs**
   - Summary: Check executive summary displays
   - Findings: Verify confidence scores show
   - Contradictions: Check severity levels
   - Sources: Verify credibility badges
   - Analysis: Check statistics calculate
   - Export: Download Markdown and JSON

4. **Admin Dashboard**
   - Test API connection
   - Verify stats load correctly
   - Check agent metrics display

5. **Settings**
   - Change API URL
   - Test connection
   - Verify persistence

---

## Documentation Structure

### For Users
- Getting started guide
- Feature overview
- Tips and tricks
- FAQ

### For Developers
- Architecture overview (this document)
- API integration guide
- Component reference
- Extension examples

### For DevOps
- Deployment guide
- Configuration options
- Monitoring setup
- Troubleshooting

---

## Troubleshooting

### Common Issues

**"Cannot connect to API"**
- Verify FastAPI server is running on `http://localhost:8000`
- Check firewall settings
- Update API URL in settings

**"Session not found"**
- Session may have expired (older than 1 hour)
- Browser cache issue: Clear cookies
- Refresh the page

**"Report not displaying"**
- Check if research completed (status=='completed')
- Verify API endpoint `/api/research/report/{session_id}` works
- Check browser console for errors

**"Streamlit not starting"**
- Verify Python 3.9+ installed
- Check all dependencies in requirements.txt
- Run: `pip install --upgrade streamlit`

---

## Future Enhancements

### Planned Features
1. **Session History**
   - Browse previous research
   - Compare reports
   - Export history

2. **Advanced Filtering**
   - Filter sources by credibility
   - Filter findings by type
   - Group findings by theme

3. **Collaboration**
   - Share sessions via link
   - Collaborative research
   - Comments on findings

4. **Visualizations**
   - Source credibility chart
   - Finding distribution
   - Contradiction severity graph
   - Timeline of research progress

5. **Integrations**
   - Slack notifications
   - Email export
   - Calendar integration
   - Knowledge base sync

6. **Settings Profiles**
   - Save favorite configurations
   - Quick-switch between profiles
   - Team settings management

---

## Performance Metrics

### Expected Performance
- **Page Load**: <1 second
- **Research Start**: <2 seconds
- **Status Update**: <1 second
- **Report Render**: <3 seconds
- **Export**: <2 seconds

### Optimization Tips
1. Run FastAPI server on same machine for local development
2. Use Redis for session caching
3. Cache LLM responses
4. Minimize Streamlit reruns with `@st.cache_data`

---

## Support & Contact

For issues or feature requests:
- 📧 Email: support@deepresearcher.com
- 🐛 GitHub Issues: github.com/deepresearcher/issues
- 💬 Discord Community: discord.gg/deepresearcher

---

**Version**: 1.0.0  
**Last Updated**: February 14, 2026  
**Status**: Production Ready ✅
