"""
LangGraph Multi-Agent Workflow for Incident Root Cause Analysis
Implements stateful agent orchestration with conditional edges and human-in-the-loop
"""

from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, AIMessage
from loguru import logger

from agents.log_analyzer_agent import LogAnalyzerAgent
from agents.metric_correlator_agent import MetricCorrelatorAgent
from agents.anomaly_detector_agent import AnomalyDetectorAgent
from agents.summary_writer_agent import SummaryWriterAgent


class IncidentAnalysisState(TypedDict):
    """State for incident analysis workflow"""
    incident_id: str
    time_range: Dict[str, str]
    services: List[str]
    
    # Agent outputs
    log_analysis: Dict[str, Any]
    metric_correlation: Dict[str, Any]
    anomaly_detection: Dict[str, Any]
    summary: Dict[str, Any]
    
    # Workflow control
    current_step: str
    requires_approval: bool
    approved: bool
    error: str
    
    # Messages for agent communication
    messages: List[Any]


class IncidentAnalysisWorkflow:
    """
    Multi-agent workflow for incident root cause analysis
    Uses LangGraph for stateful orchestration with conditional routing
    """
    
    def __init__(self):
        self.log_analyzer = LogAnalyzerAgent()
        self.metric_correlator = MetricCorrelatorAgent()
        self.anomaly_detector = AnomalyDetectorAgent()
        self.summary_writer = SummaryWriterAgent()
        
        # Create the workflow graph
        self.workflow = self._create_workflow()
        
        # Memory saver for checkpoints (human-in-the-loop)
        self.memory = MemorySaver()
        
        # Compile the graph with checkpointer
        self.app = self.workflow.compile(checkpointer=self.memory)
        
        logger.info("Incident Analysis Workflow initialized")
    
    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow"""
        
        workflow = StateGraph(IncidentAnalysisState)
        
        # Add nodes for each agent
        workflow.add_node("log_analyzer", self._log_analyzer_node)
        workflow.add_node("metric_correlator", self._metric_correlator_node)
        workflow.add_node("anomaly_detector", self._anomaly_detector_node)
        workflow.add_node("human_approval", self._human_approval_node)
        workflow.add_node("summary_writer", self._summary_writer_node)
        
        # Define the workflow edges
        workflow.set_entry_point("log_analyzer")
        
        # Log analyzer -> Metric correlator
        workflow.add_edge("log_analyzer", "metric_correlator")
        
        # Metric correlator -> Anomaly detector
        workflow.add_edge("metric_correlator", "anomaly_detector")
        
        # Anomaly detector -> Conditional routing
        workflow.add_conditional_edges(
            "anomaly_detector",
            self._should_require_approval,
            {
                "human_approval": "human_approval",
                "summary_writer": "summary_writer"
            }
        )
        
        # Human approval -> Summary writer
        workflow.add_edge("human_approval", "summary_writer")
        
        # Summary writer -> END
        workflow.add_edge("summary_writer", END)
        
        return workflow
    
    def _log_analyzer_node(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Log Analyzer Agent Node"""
        logger.info(f"Executing Log Analyzer for incident: {state['incident_id']}")
        
        try:
            log_analysis = self.log_analyzer.analyze(
                incident_id=state["incident_id"],
                time_range=state["time_range"],
                services=state["services"]
            )
            
            state["log_analysis"] = log_analysis
            state["current_step"] = "log_analyzer"
            state["messages"].append(
                AIMessage(content=f"Log analysis completed: {log_analysis.get('summary', '')}")
            )
            
            logger.info("Log analysis completed successfully")
            
        except Exception as e:
            logger.error(f"Error in log analyzer: {e}")
            state["error"] = str(e)
        
        return state
    
    def _metric_correlator_node(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Metric Correlator Agent Node"""
        logger.info(f"Executing Metric Correlator for incident: {state['incident_id']}")
        
        try:
            metric_correlation = self.metric_correlator.correlate(
                incident_id=state["incident_id"],
                time_range=state["time_range"],
                services=state["services"],
                log_analysis=state.get("log_analysis", {})
            )
            
            state["metric_correlation"] = metric_correlation
            state["current_step"] = "metric_correlator"
            state["messages"].append(
                AIMessage(content=f"Metric correlation completed: {metric_correlation.get('summary', '')}")
            )
            
            logger.info("Metric correlation completed successfully")
            
        except Exception as e:
            logger.error(f"Error in metric correlator: {e}")
            state["error"] = str(e)
        
        return state
    
    def _anomaly_detector_node(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Anomaly Detector Agent Node"""
        logger.info(f"Executing Anomaly Detector for incident: {state['incident_id']}")
        
        try:
            anomaly_detection = self.anomaly_detector.detect(
                incident_id=state["incident_id"],
                time_range=state["time_range"],
                log_analysis=state.get("log_analysis", {}),
                metric_correlation=state.get("metric_correlation", {})
            )
            
            state["anomaly_detection"] = anomaly_detection
            state["current_step"] = "anomaly_detector"
            
            # Determine if human approval is required based on confidence
            confidence = anomaly_detection.get("confidence", 1.0)
            state["requires_approval"] = confidence < 0.8
            
            state["messages"].append(
                AIMessage(content=f"Anomaly detection completed: {anomaly_detection.get('summary', '')}")
            )
            
            logger.info(f"Anomaly detection completed - requires approval: {state['requires_approval']}")
            
        except Exception as e:
            logger.error(f"Error in anomaly detector: {e}")
            state["error"] = str(e)
        
        return state
    
    def _should_require_approval(self, state: IncidentAnalysisState) -> str:
        """Conditional routing: check if human approval is required"""
        if state.get("requires_approval", False):
            logger.info("Human approval required - routing to approval node")
            return "human_approval"
        else:
            logger.info("No approval required - routing to summary writer")
            return "summary_writer"
    
    def _human_approval_node(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Human-in-the-Loop Approval Node"""
        logger.info(f"Waiting for human approval for incident: {state['incident_id']}")
        
        state["current_step"] = "human_approval"
        state["messages"].append(
            HumanMessage(content="Human approval required. Please review the analysis.")
        )
        
        # This node will pause execution until approval is provided
        # The checkpoint will be saved here
        
        return state
    
    def _summary_writer_node(self, state: IncidentAnalysisState) -> IncidentAnalysisState:
        """Summary Writer Agent Node"""
        logger.info(f"Executing Summary Writer for incident: {state['incident_id']}")
        
        try:
            summary = self.summary_writer.write_summary(
                incident_id=state["incident_id"],
                log_analysis=state.get("log_analysis", {}),
                metric_correlation=state.get("metric_correlation", {}),
                anomaly_detection=state.get("anomaly_detection", {})
            )
            
            state["summary"] = summary
            state["current_step"] = "summary_writer"
            state["messages"].append(
                AIMessage(content=f"Summary generated: {summary.get('summary', '')}")
            )
            
            logger.info("Summary generation completed successfully")
            
        except Exception as e:
            logger.error(f"Error in summary writer: {e}")
            state["error"] = str(e)
        
        return state
    
    async def analyze_incident(
        self,
        incident_id: str,
        time_range: Dict[str, str],
        services: List[str],
        enable_human_in_loop: bool = True
    ) -> Dict[str, Any]:
        """
        Execute the incident analysis workflow
        
        Args:
            incident_id: Unique incident identifier
            time_range: Time range for analysis
            services: List of affected services
            enable_human_in_loop: Enable human approval checkpoint
            
        Returns:
            Analysis results
        """
        logger.info(f"Starting incident analysis workflow for: {incident_id}")
        
        # Initialize state
        initial_state = IncidentAnalysisState(
            incident_id=incident_id,
            time_range=time_range,
            services=services,
            log_analysis={},
            metric_correlation={},
            anomaly_detection={},
            summary={},
            current_step="start",
            requires_approval=enable_human_in_loop,
            approved=False,
            error="",
            messages=[]
        )
        
        # Execute the workflow
        config = {"configurable": {"thread_id": incident_id}}
        
        try:
            final_state = await self.app.ainvoke(initial_state, config)
            
            logger.info(f"Workflow completed for incident: {incident_id}")
            
            return {
                "incident_id": incident_id,
                "log_analysis": final_state.get("log_analysis", {}),
                "metric_correlation": final_state.get("metric_correlation", {}),
                "anomaly_detection": final_state.get("anomaly_detection", {}),
                "summary": final_state.get("summary", {}),
                "requires_approval": final_state.get("requires_approval", False),
                "current_step": final_state.get("current_step", ""),
                "error": final_state.get("error", "")
            }
            
        except Exception as e:
            logger.error(f"Error executing workflow for incident {incident_id}: {e}")
            raise
    
    async def get_state(self, incident_id: str) -> Dict[str, Any]:
        """Get current state of workflow"""
        config = {"configurable": {"thread_id": incident_id}}
        state = await self.app.aget_state(config)
        return state.values if state else {}
    
    async def approve_checkpoint(self, incident_id: str, approved: bool) -> Dict[str, Any]:
        """Approve or reject human-in-the-loop checkpoint"""
        logger.info(f"Processing approval for incident {incident_id}: {approved}")
        
        config = {"configurable": {"thread_id": incident_id}}
        
        # Update state with approval
        current_state = await self.app.aget_state(config)
        if current_state:
            current_state.values["approved"] = approved
            
            # Continue execution from checkpoint
            final_state = await self.app.ainvoke(current_state.values, config)
            
            return {
                "incident_id": incident_id,
                "approved": approved,
                "summary": final_state.get("summary", {})
            }
        
        raise ValueError(f"No checkpoint found for incident: {incident_id}")

 
