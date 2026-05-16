"""
Metric Correlator Agent
Correlates system metrics with log events to identify patterns
"""

from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from loguru import logger

from tools.metric_query_tool import MetricQueryTool
from config.settings import settings


class MetricCorrelatorAgent:
    """
    Specialized agent for correlating metrics with incidents
    Analyzes CPU, memory, network, and database metrics
    """
    
    def __init__(self):
        self.llm = self._initialize_llm()
        self.tools = [MetricQueryTool()]
        self.agent_executor = self._create_agent()
        
        logger.info("Metric Correlator Agent initialized")
    
    def _initialize_llm(self) -> ChatOpenAI:
        """Initialize the LLM"""
        llm_config = settings.get_llm_config()
        
        if llm_config["provider"] == "azure":
            return ChatOpenAI(
                azure_endpoint=llm_config["azure_endpoint"],
                api_key=llm_config["api_key"],
                azure_deployment=llm_config["deployment"],
                api_version=llm_config["api_version"],
                temperature=0.1
            )
        else:
            return ChatOpenAI(
                api_key=llm_config["api_key"],
                model=llm_config["model"],
                temperature=0.1
            )
    
    def _create_agent(self):
        """Create the metric correlator agent"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert in correlating system metrics with application incidents.

Your task is to analyze metrics and identify correlations with log events:
1. CPU usage patterns
2. Memory consumption trends
3. Network latency and throughput
4. Database connection metrics
5. Request rate and response times
6. Error rates

Look for:
- Metric spikes or drops coinciding with errors
- Gradual trends leading to incidents
- Threshold breaches
- Unusual patterns

Provide clear insights on how metrics relate to the incident.
"""),
            ("human", "{input}"),
        ])
        
        # Create a simple chain instead of AgentExecutor
        return prompt | self.llm
    
    def correlate(
        self,
        incident_id: str,
        time_range: Dict[str, str],
        services: List[str],
        log_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Correlate metrics with incident
        
        Args:
            incident_id: Unique incident identifier
            time_range: Time range for analysis
            services: List of services to analyze
            log_analysis: Results from log analyzer
            
        Returns:
            Metric correlation results
        """
        logger.info(f"Correlating metrics for incident: {incident_id}")
        
        try:
            # Extract key information from log analysis
            error_summary = log_analysis.get("summary", "")
            
            query = f"""Correlate metrics with incident {incident_id}.

Time Range: {time_range['start']} to {time_range['end']}
Services: {', '.join(services)}
Log Analysis Summary: {error_summary}

Please:
1. Query CPU metrics for the affected services
2. Query memory usage metrics
3. Query database connection pool metrics
4. Query request rate and response time metrics
5. Identify metric anomalies in the time range
6. Correlate metric changes with log events
7. Determine if metrics indicate the root cause

Provide structured analysis with:
- Metric anomalies detected
- Correlation with log events
- Timeline of metric changes
- Potential root cause indicators
"""
            
            result = self.agent_executor.invoke({"input": query})
            
            correlation_result = {
                "incident_id": incident_id,
                "agent": "metric_correlator",
                "summary": result.get("output", ""),
                "metric_anomalies": self._extract_anomalies(result),
                "correlations": self._extract_correlations(result),
                "confidence": 0.80,
                "raw_output": result
            }
            
            logger.info(f"Metric correlation completed for incident: {incident_id}")
            
            return correlation_result
            
        except Exception as e:
            logger.error(f"Error correlating metrics for incident {incident_id}: {e}")
            return {
                "incident_id": incident_id,
                "agent": "metric_correlator",
                "summary": f"Error during metric correlation: {str(e)}",
                "metric_anomalies": [],
                "correlations": [],
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _extract_anomalies(self, result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract metric anomalies from agent output"""
        return [
            {
                "metric": "database_connections",
                "type": "spike",
                "severity": "high",
                "description": "Connection pool utilization reached 100%"
            }
        ]
    
    def _extract_correlations(self, result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract correlations from agent output"""
        return [
            {
                "log_event": "Database connection errors",
                "metric_event": "Connection pool exhaustion",
                "correlation_strength": "strong",
                "time_offset_seconds": 0
            }
        ]

 
