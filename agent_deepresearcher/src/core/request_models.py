"""
API Request and Response models with Pydantic validation.
Ensures type safety and input validation for all endpoints.
"""

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class ResearchRequest(BaseModel):
    """Request model for starting research."""

    query: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Research question or topic"
    )
    depth: str = Field(
        default="deep",
        description="Research depth level"
    )
    max_sources: int = Field(
        default=50,
        ge=1,
        le=500,
        description="Maximum number of sources to retrieve"
    )

    @field_validator('query')
    @classmethod
    def validate_query_safety(cls, v: str) -> str:
        """Validate query doesn't contain dangerous patterns."""
        dangerous_patterns = ['drop', 'delete', 'insert', '--', '/*', '*/']
        v_lower = v.lower()
        
        for pattern in dangerous_patterns:
            if pattern in v_lower:
                raise ValueError(
                    f'Query contains suspicious pattern: {pattern}'
                )
        
        return v

    @field_validator('depth')
    @classmethod
    def validate_depth(cls, v: str) -> str:
        """Validate depth is one of allowed values."""
        allowed = ['shallow', 'deep', 'comprehensive']
        if v not in allowed:
            raise ValueError(f'depth must be one of: {", ".join(allowed)}')
        return v


class ResearchResponse(BaseModel):
    """Response model for research start."""

    session_id: str
    status: str
    message: str
    query: str
    depth: str


class ResearchStatusResponse(BaseModel):
    """Response model for research status check."""

    session_id: str
    query: str
    status: str
    current_agent: str
    current_iteration: int
    sources_found: int
    findings_count: int
    contradictions_count: int
    contradictions_found: int
    started_at: Optional[str]


class FindingModel(BaseModel):
    """Model for individual research finding."""

    finding: str
    sources: List[str] = []
    confidence: float = Field(ge=0, le=1)
    type: Optional[str] = "finding"


class ContradictionModel(BaseModel):
    """Model for identified contradiction."""

    topic: str
    claim_a: str
    source_a: str
    claim_b: str
    source_b: str
    severity: Optional[str] = "medium"


class SourceModel(BaseModel):
    """Model for research source."""

    title: str
    url: str
    source_type: str  # arxiv, news, web
    credibility: float = Field(default=0.5, ge=0, le=1)
    retrieved_at: str


class ResearchReportResponse(BaseModel):
    """Response model for complete research report."""

    session_id: str
    status: str
    query: str
    title: str
    generated_at: str
    research_depth: str
    sources: dict
    key_findings: List[FindingModel]
    contradictions: List[ContradictionModel]
    methodology: dict


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    detail: Optional[str] = None
    session_id: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    service: str
    version: str


class StatusResponse(BaseModel):
    """Service status response."""

    service: str
    status: str
    sessions: dict
    llm_usage: dict
    daily_metrics: dict
    configuration: dict


class AdminSessionListResponse(BaseModel):
    """Admin response listing all sessions."""

    total: int
    sessions: List[str]


class AgentStats(BaseModel):
    """Statistics for a single agent."""

    name: str
    execution_count: int
    total_duration_seconds: float
    average_duration_seconds: float


class AdminStatsResponse(BaseModel):
    """Admin statistics response."""

    session_statistics: dict
    llm_usage: dict
    all_daily_metrics: dict
    agent_statistics: Optional[List[AgentStats]] = None


class AdminConfigResponse(BaseModel):
    """Admin configuration response (sanitized)."""

    service_host: str
    service_port: int
    environment: str
    max_concurrent_sessions: int
    session_timeout_hours: int
    default_research_timeout_seconds: int
    embedding_model: str
    embedding_dimension: int
    primary_model: str
