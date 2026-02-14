"""
DeepResearcher Streamlit UI Application
Multi-page interface for conducting deep research across
ArXiv, news, papers, and web sources.
"""

import streamlit as st
import asyncio
import json
from datetime import datetime
from pathlib import Path
import requests
import time

# Page configuration
st.set_page_config(
    page_title="DeepResearcher",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding-top: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.1rem;
        font-weight: 600;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
    .finding-card {
        background-color: #f0f4ff;
        padding: 15px;
        border-left: 4px solid #667eea;
        border-radius: 5px;
        margin: 10px 0;
    }
    .contradiction-card {
        background-color: #fff3f0;
        padding: 15px;
        border-left: 4px solid #ff6b6b;
        border-radius: 5px;
        margin: 10px 0;
    }
    .source-card {
        background-color: #f0fff4;
        padding: 15px;
        border-left: 4px solid #51cf66;
        border-radius: 5px;
        margin: 10px 0;
    }
    .credential-high {
        background-color: #d3f9d8;
        color: #2b8a3e;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: 600;
    }
    .credential-medium {
        background-color: #fff3bf;
        color: #856c0a;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: 600;
    }
    .credential-low {
        background-color: #ffe0e0;
        color: #a61e1e;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "api_url" not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "research_status" not in st.session_state:
    st.session_state.research_status = None
if "research_report" not in st.session_state:
    st.session_state.research_report = None


# Sidebar configuration
def render_sidebar():
    """Render sidebar with settings and navigation."""
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Configuration
        with st.expander("API Settings", expanded=False):
            api_url = st.text_input(
                "API Base URL",
                value=st.session_state.api_url,
                help="Base URL for the DeepResearcher API"
            )
            if api_url != st.session_state.api_url:
                st.session_state.api_url = api_url
                st.success("API URL updated")
        
        # Current session info
        st.divider()
        st.subheader("📊 Session Info")
        if st.session_state.current_session_id:
            st.code(st.session_state.current_session_id, language="text")
            if st.button("Clear Session"):
                st.session_state.current_session_id = None
                st.session_state.research_report = None
                st.session_state.research_status = None
                st.rerun()
        else:
            st.info("No active session")
        
        # Research depth selection (saved in sidebar)
        st.divider()
        st.subheader("🎯 Research Parameters")
        research_depth = st.selectbox(
            "Research Depth",
            ["shallow", "deep", "comprehensive"],
            help="Shallow: Quick overview\nDeep: Thorough analysis\nComprehensive: Full investigation"
        )
        
        max_sources = st.slider(
            "Maximum Sources",
            min_value=5,
            max_value=100,
            value=20,
            step=5,
            help="Maximum number of sources to retrieve"
        )
        
        return research_depth, max_sources


# Page routes
def page_home():
    """Home/Research page."""
    st.title("🔬 DeepResearcher")
    st.write("""
    Conduct deep, multi-source research across academic papers, news articles, 
    and web sources. Our AI-powered agent system analyzes sources, identifies 
    contradictions, and synthesizes findings into comprehensive reports.
    """)
    
    research_depth, max_sources = render_sidebar()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📝 Start Your Research")
        
        with st.form("research_form"):
            query = st.text_area(
                "Research Query",
                placeholder="Enter a question or topic you want to research...",
                height=100,
                help="Examples:\n- What are the latest advances in quantum computing?\n- How is AI being used in healthcare?\n- What are the impacts of climate change on agriculture?"
            )
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Research Depth**")
                st.markdown(f"→ {research_depth.capitalize()}")
            with col_b:
                st.markdown("**Max Sources**")
                st.markdown(f"→ {max_sources}")
            
            submitted = st.form_submit_button(
                "🚀 Start Research",
                use_container_width=True,
                type="primary"
            )
        
        if submitted and query:
            with st.spinner("🔍 Initiating research..."):
                try:
                    # Start research via API
                    response = requests.post(
                        f"{st.session_state.api_url}/api/research/start",
                        json={
                            "query": query,
                            "depth": research_depth,
                            "max_sources": max_sources
                        },
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.current_session_id = result.get("session_id")
                        st.success("✅ Research started! Redirecting to results...")
                        st.session_state.research_query = query
                        time.sleep(1)
                        st.switch_page("pages/2_📊_Results.py")
                    else:
                        st.error(f"❌ Error: {response.status_code} - {response.text}")
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API. Is the server running?")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        elif submitted:
            st.warning("⚠️ Please enter a research query")
    
    with col2:
        st.subheader("✨ Features")
        features = [
            "🔎 Multi-source search",
            "🧠 AI analysis",
            "⚖️ Contradiction detection",
            "📊 Source verification",
            "📈 Synthesis engine",
            "📄 Report generation"
        ]
        for feature in features:
            st.markdown(f"- {feature}")


def page_results():
    """Results page."""
    st.title("📊 Research Results")
    
    research_depth, _ = render_sidebar()
    
    if not st.session_state.current_session_id:
        st.warning("⚠️ No active research session. Please start a new research from the home page.")
        return
    
    # Polling interval selection
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.info(f"📌 Session ID: `{st.session_state.current_session_id}`")
    with col2:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    with col3:
        if st.button("⏹️ Stop", use_container_width=True):
            st.session_state.current_session_id = None
            st.rerun()
    
    # Get status
    try:
        status_response = requests.get(
            f"{st.session_state.api_url}/api/research/status/{st.session_state.current_session_id}",
            timeout=5
        )
        
        if status_response.status_code == 200:
            status = status_response.json()
            
            # Progress display
            st.subheader("⏳ Progress")
            
            col_progress = st.columns([2, 1, 1])
            with col_progress[0]:
                st.markdown("**Current Agent**")
                st.markdown(f"→ **{status.get('current_agent', 'N/A')}**")
            with col_progress[1]:
                st.markdown("**Iteration**")
                st.markdown(f"→ **{status.get('current_iteration', 0)}/3**")
            with col_progress[2]:
                st.markdown("**Status**")
                status_text = status.get('status', 'pending')
                if status_text == 'in_progress':
                    st.markdown("→ 🔄 **In Progress**")
                elif status_text == 'completed':
                    st.markdown("→ ✅ **Completed**")
                else:
                    st.markdown(f"→ {status_text}")
            
            # Metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    "Sources Found",
                    status.get('sources_found', 0),
                    delta=None
                )
            with col2:
                st.metric(
                    "Findings",
                    status.get('findings_count', 0),
                    delta=None
                )
            with col3:
                st.metric(
                    "Contradictions",
                    status.get('contradictions_count', 0),
                    delta=None
                )
            
            # If completed, show report
            if status.get('status') == 'completed':
                st.divider()
                st.success("✅ Research completed!")
                
                # Get full report
                report_response = requests.get(
                    f"{st.session_state.api_url}/api/research/report/{st.session_state.current_session_id}",
                    timeout=5
                )
                
                if report_response.status_code == 200:
                    st.session_state.research_report = report_response.json()
                    render_report_tabs()
            else:
                # Auto-refresh for in-progress
                st.divider()
                st.info("Research is in progress. Auto-refreshing in 3 seconds...")
                time.sleep(3)
                st.rerun()
        else:
            st.error(f"Error getting status: {status_response.status_code}")
    
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API")
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")


def render_report_tabs():
    """Render detailed report with tabs."""
    if not st.session_state.research_report:
        return
    
    report = st.session_state.research_report
    
    tabs = st.tabs([
        "📋 Summary",
        "🔍 Findings",
        "⚠️ Contradictions",
        "📚 Sources",
        "📊 Analysis",
        "💾 Export"
    ])
    
    with tabs[0]:  # Summary
        render_summary_tab(report)
    
    with tabs[1]:  # Findings
        render_findings_tab(report)
    
    with tabs[2]:  # Contradictions
        render_contradictions_tab(report)
    
    with tabs[3]:  # Sources
        render_sources_tab(report)
    
    with tabs[4]:  # Analysis
        render_analysis_tab(report)
    
    with tabs[5]:  # Export
        render_export_tab(report)


def render_summary_tab(report):
    """Render executive summary tab."""
    st.subheader("📋 Executive Summary")
    
    metadata = report.get("metadata", {})
    st.write(f"**Title:** {metadata.get('title', 'N/A')}")
    st.write(f"**Generated:** {metadata.get('generated_at', 'N/A')}")
    st.write(f"**Research Depth:** {metadata.get('research_depth', 'N/A')}")
    
    st.divider()
    
    summary = report.get("executive_summary", "Summary not available")
    st.markdown(summary)
    
    st.divider()
    
    # Methodology
    st.subheader("📐 Methodology")
    methodology = report.get("methodology", {})
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Agents Used", len(methodology.get("agents_used", [])))
    with col2:
        st.metric("Iterations", methodology.get("iterations", 0))
    with col3:
        st.metric("Total Sources", methodology.get("total_sources", 0))


def render_findings_tab(report):
    """Render key findings tab."""
    st.subheader("🔍 Key Findings")
    
    findings = report.get("key_findings", [])
    
    if not findings:
        st.info("No findings available")
        return
    
    # Separate regular findings from hypotheses
    regular_findings = [f for f in findings if f.get("type") != "hypothesis"]
    hypotheses = [f for f in findings if f.get("type") == "hypothesis"]
    
    if regular_findings:
        st.markdown("### 💡 Core Findings")
        for i, finding in enumerate(regular_findings[:10], 1):
            confidence = finding.get("confidence", 0)
            confidence_pct = f"{confidence*100:.0f}%"
            
            st.markdown(f"""
            <div class='finding-card'>
                <b>{i}. {finding.get('finding', 'N/A')}</b>
                <br/>Confidence: <code>{confidence_pct}</code>
            </div>
            """, unsafe_allow_html=True)
    
    if hypotheses:
        st.markdown("### 🧪 Hypotheses")
        for i, hyp in enumerate(hypotheses[:5], 1):
            confidence = hyp.get("confidence", 0)
            confidence_pct = f"{confidence*100:.0f}%"
            
            st.markdown(f"""
            <div class='finding-card'>
                <b>{i}. {hyp.get('finding', 'N/A')}</b>
                <br/>Confidence: <code>{confidence_pct}</code>
            </div>
            """, unsafe_allow_html=True)


def render_contradictions_tab(report):
    """Render contradictions tab."""
    st.subheader("⚠️ Contradictions Found")
    
    contradictions = report.get("contradictions", [])
    
    if not contradictions:
        st.success("✅ No contradictions found!")
        return
    
    for i, contra in enumerate(contradictions, 1):
        with st.expander(f"**{i}. {contra.get('topic', 'Unknown Topic')}**", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Claim A**")
                st.markdown(f"> {contra.get('claim_a', 'N/A')}")
                st.caption(f"Source: {contra.get('source_a', 'Unknown')}")
            
            with col2:
                st.markdown("**Claim B**")
                st.markdown(f"> {contra.get('claim_b', 'N/A')}")
                st.caption(f"Source: {contra.get('source_b', 'Unknown')}")
            
            severity = contra.get('severity', 'medium').upper()
            if severity == 'HIGH':
                st.warning(f"⚠️ **Severity: {severity}**")
            elif severity == 'MEDIUM':
                st.info(f"ℹ️ **Severity: {severity}**")
            else:
                st.success(f"✓ **Severity: {severity}**")


def render_sources_tab(report):
    """Render sources with credibility."""
    st.subheader("📚 Verified Sources")
    
    # Source Analysis
    source_analysis = report.get("source_analysis", {})
    if source_analysis:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Sources", source_analysis.get("total_sources", 0))
        with col2:
            st.metric(
                "Avg Credibility",
                f"{source_analysis.get('average_credibility_score', 0):.2f}",
                help="0.0-1.0 scale"
            )
        
        # Credibility breakdown
        breakdown = source_analysis.get("credibility_breakdown", {})
        with col3:
            high_count = breakdown.get("high", 0)
            st.metric("High Credibility", high_count)
        with col4:
            med_count = breakdown.get("medium", 0)
            st.metric("Medium Credibility", med_count)
    
    st.divider()
    
    sources = report.get("sources", {})
    
    # Academic Papers
    if sources.get("papers"):
        st.markdown("### 📄 Academic Papers")
        for paper in sources["papers"][:10]:
            credibility = paper.get("credibility", "unknown").upper()
            credibility_class = f"credential-{credibility.lower()}"
            
            st.markdown(f"""
            <div class='source-card'>
                <b>{paper.get('title', 'No Title')}</b>
                <br/>
                Authors: {', '.join(paper.get('authors', [])[:3])}
                <br/>
                arXiv ID: <code>{paper.get('arxiv_id', 'N/A')}</code>
                <br/>
                Credibility: <span class='{credibility_class}'>{credibility}</span>
                Relevance: {paper.get('relevance', 'N/A')}
            </div>
            """, unsafe_allow_html=True)
            
            if paper.get("url"):
                st.markdown(f"[🔗 Access Paper]({paper['url']})")
    
    # News Articles
    if sources.get("news"):
        st.markdown("### 📰 News Articles")
        for article in sources["news"][:5]:
            credibility = article.get("credibility", "unknown").upper()
            credibility_class = f"credential-{credibility.lower()}"
            
            st.markdown(f"""
            <div class='source-card'>
                <b>{article.get('title', 'No Title')}</b>
                <br/>
                Source: {article.get('source', 'Unknown')}
                <br/>
                Credibility: <span class='{credibility_class}'>{credibility}</span>
            </div>
            """, unsafe_allow_html=True)
            
            if article.get("url"):
                st.markdown(f"[🔗 Read Article]({article['url']})")
    
    # Web Sources
    if sources.get("web"):
        st.markdown("### 🌐 Web Sources")
        for web in sources["web"][:5]:
            credibility = web.get("credibility", "unknown").upper()
            credibility_class = f"credential-{credibility.lower()}"
            
            st.markdown(f"""
            <div class='source-card'>
                <b>{web.get('title', 'No Title')}</b>
                <br/>
                Domain: {web.get('domain', 'Unknown')}
                <br/>
                Credibility: <span class='{credibility_class}'>{credibility}</span>
            </div>
            """, unsafe_allow_html=True)
            
            if web.get("url"):
                st.markdown(f"[🔗 Visit Website]({web['url']})")


def render_analysis_tab(report):
    """Render analysis and synthesis."""
    st.subheader("📊 Research Analysis")
    
    # Summary statistics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Findings", len(report.get("key_findings", [])))
    with col2:
        st.metric("Contradictions", len(report.get("contradictions", [])))
    with col3:
        sources = report.get("sources", {})
        total = (
            len(sources.get("papers", [])) +
            len(sources.get("news", [])) +
            len(sources.get("web", []))
        )
        st.metric("Sources Analyzed", total)
    
    st.divider()
    
    # Key themes (if available)
    if "source_analysis" in report:
        st.markdown("### 🎯 Source Quality Assessment")
        analysis = report["source_analysis"]
        
        st.write(f"""
        **Credibility Distribution:**
        - High Credibility Sources: {analysis.get('credibility_breakdown', {}).get('high', 0)}
        - Medium Credibility Sources: {analysis.get('credibility_breakdown', {}).get('medium', 0)}
        - Low Credibility Sources: {analysis.get('credibility_breakdown', {}).get('low', 0)}
        - Unverified Sources: {analysis.get('credibility_breakdown', {}).get('unknown', 0)}
        """)


def render_export_tab(report):
    """Render export options."""
    st.subheader("💾 Export Report")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📄 Markdown Export")
        markdown_content = generate_markdown_report(report)
        st.download_button(
            label="⬇️ Download as Markdown",
            data=markdown_content,
            file_name=f"research_{st.session_state.current_session_id[:8]}.md",
            mime="text/markdown",
            use_container_width=True
        )
    
    with col2:
        st.markdown("### 📊 JSON Export")
        json_content = json.dumps(report, indent=2)
        st.download_button(
            label="⬇️ Download as JSON",
            data=json_content,
            file_name=f"research_{st.session_state.current_session_id[:8]}.json",
            mime="application/json",
            use_container_width=True
        )
    
    # Preview
    st.divider()
    st.markdown("### 👁️ Markdown Preview")
    st.markdown(markdown_content[:1000] + "...")


def generate_markdown_report(report):
    """Generate Markdown report from report dict."""
    content = f"# {report.get('metadata', {}).get('title', 'Research Report')}\n\n"
    
    content += f"**Generated:** {report.get('metadata', {}).get('generated_at', 'N/A')}\n\n"
    
    content += "## Executive Summary\n\n"
    content += f"{report.get('executive_summary', 'Summary not available')}\n\n"
    
    content += "## Key Findings\n\n"
    for finding in report.get('key_findings', [])[:10]:
        confidence = finding.get('confidence', 0)
        content += f"- **{finding.get('finding', 'N/A')}** (Confidence: {confidence*100:.0f}%)\n"
    
    if report.get('contradictions'):
        content += "\n## Contradictions\n\n"
        for contra in report['contradictions']:
            content += f"### {contra.get('topic', 'Unknown')}\n"
            content += f"- **Claim A:** {contra.get('claim_a', 'N/A')}\n"
            content += f"- **Claim B:** {contra.get('claim_b', 'N/A')}\n\n"
    
    return content


def page_history():
    """History/Sessions page."""
    st.title("📜 Research History")
    
    render_sidebar()
    
    st.info("""
    🚀 **Coming Soon:** View all your past research sessions here.
    
    Features:
    - Browse previous research queries
    - Compare reports across different topics
    - Track the evolution of your research
    - Export historical data
    """)


def page_admin():
    """Admin/Statistics page."""
    st.title("📈 Admin Dashboard")
    
    render_sidebar()
    
    try:
        stats_response = requests.get(
            f"{st.session_state.api_url}/api/admin/stats",
            timeout=5
        )
        
        if stats_response.status_code == 200:
            stats = stats_response.json()
            
            # Overall metrics
            st.subheader("📊 System Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(
                    "Total Sessions",
                    stats.get("total_sessions", 0)
                )
            with col2:
                st.metric(
                    "Completed Research",
                    stats.get("completed_research", 0)
                )
            with col3:
                st.metric(
                    "In Progress",
                    stats.get("in_progress", 0)
                )
            with col4:
                st.metric(
                    "Average Duration",
                    f"{stats.get('avg_duration', 0):.1f}s"
                )
            
            st.divider()
            
            # Agent statistics
            if "agent_stats" in stats:
                st.subheader("🤖 Agent Performance")
                agent_stats = stats["agent_stats"]
                
                for agent_name, agent_data in agent_stats.items():
                    with st.expander(f"{agent_name} Agent", expanded=False):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Executions", agent_data.get("executions", 0))
                        with col2:
                            st.metric("Avg Time", f"{agent_data.get('avg_duration', 0):.2f}s")
                        with col3:
                            success_rate = agent_data.get("success_rate", 0)
                            st.metric("Success Rate", f"{success_rate*100:.1f}%")
            
            # LLM usage
            if "llm_stats" in stats:
                st.divider()
                st.subheader("🧠 LLM Usage")
                llm_stats = stats["llm_stats"]
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(
                        "Total Tokens",
                        f"{llm_stats.get('total_tokens', 0):,}"
                    )
                with col2:
                    st.metric(
                        "Input Tokens",
                        f"{llm_stats.get('input_tokens', 0):,}"
                    )
                with col3:
                    st.metric(
                        "Output Tokens",
                        f"{llm_stats.get('output_tokens', 0):,}"
                    )
                
                if "estimated_cost" in llm_stats:
                    st.metric(
                        "Estimated Cost",
                        f"${llm_stats.get('estimated_cost', 0):.2f}"
                    )
        else:
            st.error("Could not fetch statistics")
    
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API")
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")


def page_settings():
    """Settings/Configuration page."""
    st.title("⚙️ Settings")
    
    render_sidebar()
    
    st.subheader("🔧 Application Settings")
    
    # API Configuration
    with st.expander("API Configuration", expanded=True):
        new_api_url = st.text_input(
            "API Base URL",
            value=st.session_state.api_url,
            help="Default: http://localhost:8000"
        )
        
        if new_api_url != st.session_state.api_url:
            st.session_state.api_url = new_api_url
            st.success("✅ API URL updated")
        
        # Test connection
        if st.button("🧪 Test Connection"):
            try:
                response = requests.get(
                    f"{st.session_state.api_url}/health",
                    timeout=5
                )
                if response.status_code == 200:
                    st.success("✅ Connected to API successfully!")
                else:
                    st.error(f"❌ API returned status {response.status_code}")
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to API server")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # Research Settings
    with st.expander("Research Parameters", expanded=False):
        st.info("""
        Configure default research parameters:
        - Minimum sources to retrieve
        - Default research depth
        - Timeout settings
        """)
        
        min_sources = st.slider(
            "Minimum Sources",
            min_value=1,
            max_value=50,
            value=10
        )
        
        max_iterations = st.slider(
            "Maximum Iterations",
            min_value=1,
            max_value=10,
            value=3
        )
    
    # Display Settings
    with st.expander("Display Settings", expanded=False):
        theme = st.selectbox(
            "Theme",
            ["Light", "Dark", "Auto"],
            help="Color theme for the interface"
        )
        
        results_per_page = st.slider(
            "Results Per Page",
            min_value=5,
            max_value=50,
            value=10
        )
    
    st.divider()
    
    # About
    st.subheader("ℹ️ About")
    st.write("""
    **DeepResearcher v1.0**
    
    An AI-powered research assistant for conducting deep, multi-source investigations.
    
    **Features:**
    - Multi-agent research orchestration
    - Real-time progress tracking
    - Source credibility verification
    - Contradiction detection
    - Research synthesis and reporting
    
    **Supported Sources:**
    - arXiv (Academic papers)
    - NewsAPI (News articles)
    - DuckDuckGo (Web search)
    - Semantic Scholar (Research papers)
    
    **Technologies:**
    - FastAPI + Streamlit
    - LangChain + LangGraph
    - OpenRouter LLM API
    - Chroma Vector Database
    """)


# Main app navigation
def main():
    """Main app entry point."""
    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Home",
            "📊 Results",
            "📜 History",
            "📈 Admin",
            "⚙️ Settings"
        ]
    )
    
    if page == "🏠 Home":
        page_home()
    elif page == "📊 Results":
        page_results()
    elif page == "📜 History":
        page_history()
    elif page == "📈 Admin":
        page_admin()
    elif page == "⚙️ Settings":
        page_settings()


if __name__ == "__main__":
    main()
