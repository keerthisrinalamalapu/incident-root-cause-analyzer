"""
API Routes
FastAPI routes for incident analysis endpoints
"""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from loguru import logger

from workflows.incident_analysis_graph import IncidentAnalysisWorkflow

# Create routers
health_router = APIRouter()
incident_router = APIRouter()

# Initialize workflow (will be done once at startup)
workflow: Optional[IncidentAnalysisWorkflow] = None


def get_workflow() -> IncidentAnalysisWorkflow:
    """Get or create workflow instance"""
    global workflow
    if workflow is None:
        workflow = IncidentAnalysisWorkflow()
    return workflow


# Request/Response Models
class TimeRange(BaseModel):
    """Time range for incident analysis"""
    start: str = Field(description="Start time in ISO format")
    end: str = Field(description="End time in ISO format")


class IncidentAnalysisRequest(BaseModel):
    """Request model for incident analysis"""
    incident_id: str = Field(description="Unique incident identifier")
    time_range: TimeRange = Field(description="Time range for analysis")
    services: List[str] = Field(description="List of affected services")
    severity: Optional[str] = Field(default="MEDIUM", description="Incident severity")
    description: Optional[str] = Field(default="", description="Incident description")
    enable_human_in_loop: bool = Field(default=True, description="Enable human approval checkpoint")


class IncidentAnalysisResponse(BaseModel):
    """Response model for incident analysis"""
    incident_id: str
    status: str
    log_analysis: Dict[str, Any]
    metric_correlation: Dict[str, Any]
    anomaly_detection: Dict[str, Any]
    summary: Dict[str, Any]
    requires_approval: bool
    current_step: str
    error: Optional[str] = None


class ApprovalRequest(BaseModel):
    """Request model for human approval"""
    approved: bool = Field(description="Whether the analysis is approved")
    comments: Optional[str] = Field(default="", description="Approval comments")


# Health Check Endpoints
@health_router.get("/status")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "incident-root-cause-analyzer-agent-service",
        "version": "1.0.0"
    }


@health_router.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    try:
        # Check if workflow is initialized
        wf = get_workflow()
        return {
            "status": "ready",
            "workflow_initialized": wf is not None
        }
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail="Service not ready")


# Incident Analysis Endpoints
@incident_router.post("/analyze", response_model=IncidentAnalysisResponse)
async def analyze_incident(request: IncidentAnalysisRequest):
    """
    Analyze an incident using multi-agent workflow
    
    This endpoint triggers the LangGraph workflow that orchestrates:
    1. Log Analyzer Agent
    2. Metric Correlator Agent
    3. Anomaly Detector Agent
    4. Human Approval (if needed)
    5. Summary Writer Agent
    """
    logger.info(f"Received incident analysis request: {request.incident_id}")
    
    try:
        wf = get_workflow()
        
        # Execute the workflow
        result = await wf.analyze_incident(
            incident_id=request.incident_id,
            time_range=request.time_range.dict(),
            services=request.services,
            enable_human_in_loop=request.enable_human_in_loop
        )
        
        return IncidentAnalysisResponse(
            incident_id=result["incident_id"],
            status="completed" if not result.get("requires_approval") else "pending_approval",
            log_analysis=result.get("log_analysis", {}),
            metric_correlation=result.get("metric_correlation", {}),
            anomaly_detection=result.get("anomaly_detection", {}),
            summary=result.get("summary", {}),
            requires_approval=result.get("requires_approval", False),
            current_step=result.get("current_step", ""),
            error=result.get("error")
        )
        
    except Exception as e:
        logger.error(f"Error analyzing incident {request.incident_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@incident_router.get("/{incident_id}/status")
async def get_incident_status(incident_id: str):
    """Get current status of incident analysis"""
    logger.info(f"Getting status for incident: {incident_id}")
    
    try:
        wf = get_workflow()
        state = await wf.get_state(incident_id)
        
        if not state:
            raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
        
        return {
            "incident_id": incident_id,
            "current_step": state.get("current_step", "unknown"),
            "requires_approval": state.get("requires_approval", False),
            "approved": state.get("approved", False),
            "error": state.get("error", "")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting status for incident {incident_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@incident_router.post("/{incident_id}/approve")
async def approve_incident(incident_id: str, approval: ApprovalRequest):
    """
    Approve or reject human-in-the-loop checkpoint
    
    This endpoint allows analysts to approve or reject the analysis
    when the confidence score is below the threshold.
    """
    logger.info(f"Processing approval for incident {incident_id}: {approval.approved}")
    
    try:
        wf = get_workflow()
        result = await wf.approve_checkpoint(incident_id, approval.approved)
        
        return {
            "incident_id": incident_id,
            "approved": approval.approved,
            "comments": approval.comments,
            "summary": result.get("summary", {})
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error processing approval for incident {incident_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@incident_router.get("/")
async def list_incidents():
    """List all incidents (placeholder)"""
    return {
        "message": "Incident listing not yet implemented",
        "incidents": []
    }

 
