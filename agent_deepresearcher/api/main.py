"""
Main FastAPI application.
Entry point for the Deep Researcher service.
"""

import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from src.core.settings import get_settings
from src.core.request_models import (
    ResearchRequest,
    ResearchResponse,
    ResearchStatusResponse,
    HealthResponse,
    StatusResponse,
    AdminSessionListResponse,
    AdminStatsResponse,
    AdminConfigResponse,
)
from src.orchestration.session_manager import SessionManager
from src.orchestration.checkpoint_manager import CheckpointManager
from src.orchestration.supervisor import ResearchSupervisor
from src.core.llm_provider import OpenRouterProvider
from src.monitoring.metrics import MetricsCollector

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# ==============================================================================
# Global Instances
# ==============================================================================

settings = get_settings()
session_manager = SessionManager()
checkpoint_manager = CheckpointManager()
llm_provider = OpenRouterProvider()
metrics_collector = MetricsCollector()
research_supervisor = ResearchSupervisor(llm_provider)

# ==============================================================================
# Lifespan Management
# ==============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage app startup and shutdown.
    - Initialize session manager background tasks
    - Cleanup on shutdown
    """
    # Startup
    logger.info("Starting Deep Researcher service...")
    await session_manager.initialize()
    logger.info("Service started successfully")

    yield  # App runs here

    # Shutdown
    logger.info("Shutting down service...")
    await session_manager.shutdown()
    logger.info("Service shutdown complete")


# ==============================================================================
# FastAPI App Creation
# ==============================================================================

app = FastAPI(
    title="Deep Researcher API",
    description="Multi-Agent AI Research System",
    version="0.1.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# Health Check Endpoints
# ==============================================================================


@app.get("/health")
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        service="Deep Researcher",
        version="0.1.0",
    )


@app.get("/status")
async def status() -> StatusResponse:
    """Get service status and statistics."""
    session_stats = await session_manager.get_session_stats()
    llm_stats = llm_provider.get_token_stats()
    daily_metrics = metrics_collector.get_daily_stats()

    return StatusResponse(
        service="Deep Researcher",
        status="operational",
        sessions=session_stats,
        llm_usage=llm_stats,
        daily_metrics=daily_metrics,
        configuration={
            "max_concurrent_sessions": settings.session_max_concurrent,
            "session_timeout_hours": settings.session_timeout_hours,
            "default_research_timeout_seconds": settings.default_research_timeout_seconds,
        },
    )


# ==============================================================================
# Research Endpoints
# ==============================================================================


async def _conduct_research(session_id: str) -> None:
    """
    Background task to conduct research for a session.
    
    Args:
        session_id: Session identifier
    """
    try:
        import time
        start_time = time.time()
        
        # Get current session state
        state = await session_manager.get_session(session_id)
        if not state:
            logger.error(f"Session {session_id} not found")
            return

        logger.info(f"Starting research for session {session_id}")

        # Run through supervisor orchestration
        final_state = await research_supervisor.conduct_research(session_id, state)

        # Update session with final state
        await session_manager.update_session(session_id, final_state)
        
        # Mark session as complete
        await session_manager.complete_session(session_id)

        duration = time.time() - start_time
        metrics_collector.record_query(duration, success=True)
        
        logger.info(
            f"Research completed for session {session_id} "
            f"({duration:.2f}s, {len(final_state['key_findings'])} findings)"
        )

    except Exception as e:
        logger.error(f"Research failed for session {session_id}: {e}", exc_info=True)
        state = await session_manager.get_session(session_id)
        if state:
            state["error_messages"].append(str(e))
            await session_manager.update_session(session_id, state)
        metrics_collector.record_query(0, success=False)


@app.post("/api/research")
async def start_research(
    request: ResearchRequest,
    background_tasks: BackgroundTasks
) -> ResearchResponse:
    """
    Start a new research task.

    Args:
        request: ResearchRequest with query, depth, max_sources
        background_tasks: FastAPI background tasks

    Returns:
        ResearchResponse with session_id and status

    Raises:
        HTTPException: If research cannot be started
    """
    try:
        # Create session
        session_id = await session_manager.create_session(
            query=request.query,
            research_depth=request.depth
        )

        # Start research in background
        background_tasks.add_task(_conduct_research, session_id)

        logger.info(
            f"Research started: session={session_id}, query={request.query}",
            extra={"session_id": session_id}
        )

        return ResearchResponse(
            session_id=session_id,
            status="started",
            message="Research session created and processing started",
            query=request.query,
            depth=request.depth,
        )

    except RuntimeError as e:
        logger.error(f"Cannot start research: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Error starting research: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/research/{session_id}/status")
async def get_research_status(session_id: str) -> ResearchStatusResponse:
    """Get status of research session."""
    state = await session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    findings_count = len(state.get("key_findings", []))
    contradictions_count = len(state.get("contradictions", []))
    return ResearchStatusResponse(
        session_id=session_id,
        query=state["query"],
        status="in_progress" if state["research_report"] is None else "completed",
        current_agent=state.get("current_agent"),
        current_iteration=state.get("current_iteration", 0),
        sources_found=len(state.get("papers_found", [])) + len(state.get("news_articles", [])),
        findings_count=findings_count,
        contradictions_count=contradictions_count,
        contradictions_found=contradictions_count,
        started_at=state["start_time"].isoformat() if state.get("start_time") else None,
    )


@app.get("/api/research/{session_id}/report")
async def get_research_report(session_id: str):
    """Get final research report."""
    state = await session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    if state["research_report"] is None:
        return {
            "status": "in_progress",
            "message": "Research still in progress",
            "session_id": session_id,
        }

    return state["research_report"]


# ------------------------------------------------------------------------------
# Compatibility endpoints (alias paths used by UI)
# These mirror older UI routes: /api/research/start, /api/research/status/{id},
# /api/research/report/{id} — kept for backward compatibility with Streamlit UI.
# ------------------------------------------------------------------------------


@app.post("/api/research/start")
async def start_research_compat(
    request: ResearchRequest,
    background_tasks: BackgroundTasks,
):
    """Compatibility wrapper for starting research (alias for /api/research).
    Keeps the Streamlit UI working which posts to `/api/research/start`.
    """
    return await start_research(request, background_tasks)


@app.get("/api/research/status/{session_id}")
async def get_research_status_compat(session_id: str):
    """Compatibility wrapper returning research status under the alternate path
    expected by the Streamlit UI: `/api/research/status/{session_id}`.
    """
    state = await session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session_id,
        "query": state["query"],
        "status": "in_progress" if state["research_report"] is None else "completed",
        "current_agent": state.get("current_agent"),
        "current_iteration": state.get("current_iteration", 0),
        "sources_found": len(state.get("papers_found", [])) + len(state.get("news_articles", [])),
        "findings_count": len(state.get("key_findings", [])),
        "contradictions_count": len(state.get("contradictions", [])),
        "contradictions_found": len(state.get("contradictions", [])),
        "started_at": state["start_time"].isoformat() if state.get("start_time") else None,
    }


@app.get("/api/research/report/{session_id}")
async def get_research_report_compat(session_id: str):
    """Compatibility wrapper for report retrieval at `/api/research/report/{session_id}`.
    """
    state = await session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    if state["research_report"] is None:
        return {
            "status": "in_progress",
            "message": "Research still in progress",
            "session_id": session_id,
        }

    return state["research_report"]


@app.delete("/api/research/{session_id}")
async def delete_research(session_id: str):
    """Delete research session and cleanup files."""
    await session_manager.delete_session(session_id)
    checkpoint_count = await checkpoint_manager.delete_session_checkpoints(session_id)

    return {
        "status": "deleted",
        "session_id": session_id,
        "message": "Research session and data deleted",
        "checkpoints_deleted": checkpoint_count,
    }


# ==============================================================================
# Admin Endpoints
# ==============================================================================


@app.get("/api/admin/sessions")
async def list_sessions() -> AdminSessionListResponse:
    """List all sessions."""
    session_ids = await session_manager.list_sessions()
    return AdminSessionListResponse(
        total=len(session_ids),
        sessions=session_ids,
    )


@app.get("/api/admin/stats")
async def admin_stats() -> AdminStatsResponse:
    """Get admin statistics."""
    all_metrics = metrics_collector.get_all_metrics()
    llm_stats = llm_provider.get_token_stats()
    session_stats = await session_manager.get_session_stats()

    return AdminStatsResponse(
        session_statistics=session_stats,
        llm_usage=llm_stats,
        all_daily_metrics=all_metrics,
        agent_statistics=[
            agent.stats
            for agent in research_supervisor.agents.values()
        ],
    )


@app.get("/api/admin/config")
async def admin_config() -> AdminConfigResponse:
    """Get service configuration (sanitized)."""
    return AdminConfigResponse(
        service_host=settings.service_host,
        service_port=settings.service_port,
        environment=settings.environment,
        max_concurrent_sessions=settings.session_max_concurrent,
        session_timeout_hours=settings.session_timeout_hours,
        default_research_timeout_seconds=settings.default_research_timeout_seconds,
        embedding_model=settings.embedding_model,
        embedding_dimension=settings.embedding_dimension,
        primary_model=settings.primary_model,
    )


# ==============================================================================
# Error Handlers
# ==============================================================================


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle unexpected errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )


# ==============================================================================
# Startup Event
# ==============================================================================


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info(f"Service running in {settings.environment} mode")
    logger.info(f"Data directory: {settings.data_dir}")
    logger.info(f"Embedding model: {settings.embedding_model}")
    logger.info(f"Initialized with superintendent: {len(research_supervisor.agents)} agents")


if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host=settings.service_host,
        port=settings.service_port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
    )


@app.get("/api/research/{session_id}/status")
async def get_research_status(session_id: str):
    """Get status of research session."""
    state = await session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session_id,
        "query": state["query"],
        "status": "in_progress" if state["research_report"] is None else "completed",
        "current_agent": state["current_agent"],
        "current_iteration": state["current_iteration"],
        "sources_found": len(state["papers_found"]) + len(state["news_articles"]),
        "contradictions_found": len(state["contradictions"]),
        "started_at": state["start_time"].isoformat() if state["start_time"] else None,
    }


@app.get("/api/research/{session_id}/report")
async def get_research_report(session_id: str):
    """Get final research report."""
    state = await session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")

    if state["research_report"] is None:
        return {
            "status": "in_progress",
            "message": "Research still in progress",
            "session_id": session_id,
        }

    return state["research_report"]


@app.delete("/api/research/{session_id}")
async def delete_research(session_id: str):
    """Delete research session and cleanup files."""
    await session_manager.delete_session(session_id)
    await checkpoint_manager.delete_session_checkpoints(session_id)

    return {
        "status": "deleted",
        "session_id": session_id,
        "message": "Research session and data deleted",
    }


# ==============================================================================
# Admin Endpoints
# ==============================================================================


@app.get("/api/admin/sessions")
async def list_sessions():
    """List all sessions."""
    session_ids = await session_manager.list_sessions()
    return {
        "total": len(session_ids),
        "sessions": session_ids,
    }


@app.get("/api/admin/stats")
async def admin_stats():
    """Get admin statistics."""
    all_metrics = metrics_collector.get_all_metrics()
    llm_stats = llm_provider.get_token_stats()
    session_stats = await session_manager.get_session_stats()

    return {
        "session_statistics": session_stats,
        "llm_usage": llm_stats,
        "all_daily_metrics": all_metrics,
    }


@app.get("/api/admin/config")
async def admin_config():
    """Get service configuration (sanitized)."""
    return {
        "service_host": settings.service_host,
        "service_port": settings.service_port,
        "environment": settings.environment,
        "max_concurrent_sessions": settings.session_max_concurrent,
        "session_timeout_hours": settings.session_timeout_hours,
        "default_research_timeout_seconds": settings.default_research_timeout_seconds,
        "embedding_model": settings.embedding_model,
        "embedding_dimension": settings.embedding_dimension,
        "primary_model": settings.primary_model,
    }


# ==============================================================================
# Error Handlers
# ==============================================================================


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle unexpected errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )


# ==============================================================================
# Startup Event
# ==============================================================================


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info(f"Service running in {settings.environment} mode")
    logger.info(f"Data directory: {settings.data_dir}")
    logger.info(f"Embedding model: {settings.embedding_model}")


if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host=settings.service_host,
        port=settings.service_port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
    )
