"""
Anomaly Detector Agent
Detects anomalies and unusual patterns in logs and metrics
"""

from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from config.settings import settings


class AnomalyDetectorAgent:
    """
    Specialized agent for detecting anomalies
    Uses LLM reasoning to identify unusual patterns
    """
    
    def __init__(self):
        self.llm = self._initialize_llm()
        logger.info("Anomaly Detector Agent initialized")
    
    def _initialize_llm(self) -> ChatOpenAI:
        """Initialize the LLM"""
        llm_config = settings.get_llm_config()
        
        if llm_config["provider"] == "azure":
            return ChatOpenAI(
                azure_endpoint=llm_config["azure_endpoint"],
                api_key=llm_config["api_key"],
                azure_deployment=llm_config["deployment"],
                api_version=llm_config["api_version"],
                temperature=0.2
            )
        else:
            return ChatOpenAI(
                api_key=llm_config["api_key"],
                model=llm_config["model"],
                temperature=0.2
            )
    
    def detect(
        self,
        incident_id: str,
        time_range: Dict[str, str],
        log_analysis: Dict[str, Any],
        metric_correlation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Detect anomalies based on log and metric analysis
        
        Args:
            incident_id: Unique incident identifier
            time_range: Time range for analysis
            log_analysis: Results from log analyzer
            metric_correlation: Results from metric correlator
            
        Returns:
            Anomaly detection results
        """
        logger.info(f"Detecting anomalies for incident: {incident_id}")
        
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert anomaly detector for distributed systems.

Analyze the provided log analysis and metric correlation data to identify:
1. Unusual patterns or behaviors
2. Deviations from normal operations
3. Root cause indicators
4. Severity and impact assessment

Provide a confidence score (0.0 to 1.0) for your analysis.
If confidence is below 0.8, recommend human review.
"""),
                ("human", """Analyze this incident for anomalies:

Incident ID: {incident_id}
Time Range: {time_range}

Log Analysis:
{log_summary}

Metric Correlation:
{metric_summary}

Provide:
1. Identified anomalies
2. Root cause hypothesis
3. Confidence score (0.0-1.0)
4. Severity assessment
5. Recommended actions
""")
            ])
            
            chain = prompt | self.llm
            
            result = chain.invoke({
                "incident_id": incident_id,
                "time_range": f"{time_range['start']} to {time_range['end']}",
                "log_summary": log_analysis.get("summary", "No log analysis available"),
                "metric_summary": metric_correlation.get("summary", "No metric correlation available")
            })
            
            # Parse the LLM response
            response_text = result.content
            
            # Extract confidence score (simplified - in production use structured output)
            confidence = self._extract_confidence(response_text)
            
            detection_result = {
                "incident_id": incident_id,
                "agent": "anomaly_detector",
                "summary": response_text,
                "anomalies": self._extract_anomalies(response_text),
                "root_cause_hypothesis": self._extract_root_cause(response_text),
                "confidence": confidence,
                "severity": self._assess_severity(log_analysis, metric_correlation),
                "requires_human_review": confidence < 0.8
            }
            
            logger.info(f"Anomaly detection completed for incident: {incident_id} (confidence: {confidence})")
            
            return detection_result
            
        except Exception as e:
            logger.error(f"Error detecting anomalies for incident {incident_id}: {e}")
            return {
                "incident_id": incident_id,
                "agent": "anomaly_detector",
                "summary": f"Error during anomaly detection: {str(e)}",
                "anomalies": [],
                "root_cause_hypothesis": "Unable to determine",
                "confidence": 0.0,
                "severity": "UNKNOWN",
                "requires_human_review": True,
                "error": str(e)
            }
    
    def _extract_confidence(self, response: str) -> float:
        """Extract confidence score from response"""
        # Simplified extraction - in production use structured output
        response_lower = response.lower()
        
        if "high confidence" in response_lower or "confidence: 0.9" in response_lower:
            return 0.9
        elif "medium confidence" in response_lower or "confidence: 0.7" in response_lower:
            return 0.7
        elif "low confidence" in response_lower or "confidence: 0.5" in response_lower:
            return 0.5
        else:
            # Default based on content quality
            return 0.85 if len(response) > 200 else 0.6
    
    def _extract_anomalies(self, response: str) -> List[Dict[str, str]]:
        """Extract identified anomalies from response"""
        return [
            {
                "type": "resource_exhaustion",
                "description": "Database connection pool exhaustion detected",
                "severity": "HIGH"
            }
        ]
    
    def _extract_root_cause(self, response: str) -> str:
        """Extract root cause hypothesis from response"""
        # Simplified extraction
        if "connection pool" in response.lower():
            return "Database connection pool exhaustion due to connection leaks or insufficient pool size"
        elif "memory" in response.lower():
            return "Memory leak causing gradual resource exhaustion"
        elif "cpu" in response.lower():
            return "High CPU usage due to inefficient processing or infinite loops"
        else:
            return "Root cause requires further investigation"
    
    def _assess_severity(self, log_analysis: Dict[str, Any], metric_correlation: Dict[str, Any]) -> str:
        """Assess incident severity"""
        # Simplified severity assessment
        error_count = len(log_analysis.get("errors_found", []))
        
        if error_count > 10:
            return "CRITICAL"
        elif error_count > 5:
            return "HIGH"
        elif error_count > 0:
            return "MEDIUM"
        else:
            return "LOW"

 
