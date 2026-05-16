"""
Summary Writer Agent
Generates human-readable incident summaries with recommendations
"""

from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from config.settings import settings
from rag.vector_store import VectorStoreManager


class SummaryWriterAgent:
    """
    Specialized agent for writing incident summaries
    Uses RAG to include relevant runbook recommendations
    """
    
    def __init__(self):
        self.llm = self._initialize_llm()
        self.vector_store: VectorStoreManager = None
        logger.info("Summary Writer Agent initialized")
    
    def _initialize_llm(self) -> ChatOpenAI:
        """Initialize the LLM"""
        llm_config = settings.get_llm_config()
        
        if llm_config["provider"] == "azure":
            return ChatOpenAI(
                azure_endpoint=llm_config["azure_endpoint"],
                api_key=llm_config["api_key"],
                azure_deployment=llm_config["deployment"],
                api_version=llm_config["api_version"],
                temperature=0.3
            )
        else:
            return ChatOpenAI(
                api_key=llm_config["api_key"],
                model=llm_config["model"],
                temperature=0.3
            )
    
    def set_vector_store(self, vector_store: VectorStoreManager):
        """Set vector store for RAG"""
        self.vector_store = vector_store
    
    async def write_summary(
        self,
        incident_id: str,
        log_analysis: Dict[str, Any],
        metric_correlation: Dict[str, Any],
        anomaly_detection: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate incident summary with recommendations
        
        Args:
            incident_id: Unique incident identifier
            log_analysis: Results from log analyzer
            metric_correlation: Results from metric correlator
            anomaly_detection: Results from anomaly detector
            
        Returns:
            Summary with recommendations
        """
        logger.info(f"Writing summary for incident: {incident_id}")
        
        try:
            # Get relevant context from knowledge base
            context = ""
            if self.vector_store:
                root_cause = anomaly_detection.get("root_cause_hypothesis", "")
                error_messages = [e.get("message", "") for e in log_analysis.get("errors_found", [])]
                context = await self.vector_store.get_relevant_context(
                    incident_description=root_cause,
                    error_messages=error_messages,
                    k=3
                )
            
            # Create prompt with all analysis results
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert technical writer specializing in incident reports.
                
Your task is to create a clear, actionable incident summary that includes:
1. Executive Summary (2-3 sentences)
2. Root Cause Analysis
3. Impact Assessment
4. Timeline of Events
5. Recommended Actions
6. Prevention Measures

Use the provided analysis data and knowledge base context to create a comprehensive report.
Be specific, technical, and actionable. Focus on what happened, why it happened, and how to prevent it.
"""),
                ("human", """Create an incident summary report:

Incident ID: {incident_id}

Log Analysis:
{log_summary}

Metric Correlation:
{metric_summary}

Anomaly Detection:
{anomaly_summary}

Relevant Knowledge Base Context:
{context}

Generate a comprehensive incident summary with clear recommendations.""")
            ])
            
            chain = prompt | self.llm
            
            result = await chain.ainvoke({
                "incident_id": incident_id,
                "log_summary": log_analysis.get("summary", "No log analysis available"),
                "metric_summary": metric_correlation.get("summary", "No metric correlation available"),
                "anomaly_summary": anomaly_detection.get("summary", "No anomaly detection available"),
                "context": context if context else "No relevant context found"
            })
            
            summary_text = result.content
            
            # Structure the summary
            summary_result = {
                "incident_id": incident_id,
                "agent": "summary_writer",
                "summary": summary_text,
                "executive_summary": self._extract_executive_summary(summary_text),
                "root_cause": anomaly_detection.get("root_cause_hypothesis", "Unknown"),
                "severity": anomaly_detection.get("severity", "MEDIUM"),
                "confidence": anomaly_detection.get("confidence", 0.85),
                "affected_services": log_analysis.get("affected_services", []),
                "recommendations": self._extract_recommendations(summary_text),
                "timeline": self._build_timeline(log_analysis, metric_correlation),
                "prevention_measures": self._extract_prevention_measures(summary_text)
            }
            
            logger.info(f"Summary generation completed for incident: {incident_id}")
            
            return summary_result
            
        except Exception as e:
            logger.error(f"Error writing summary for incident {incident_id}: {e}")
            return {
                "incident_id": incident_id,
                "agent": "summary_writer",
                "summary": f"Error generating summary: {str(e)}",
                "executive_summary": "Summary generation failed",
                "root_cause": "Unknown",
                "severity": "UNKNOWN",
                "confidence": 0.0,
                "affected_services": [],
                "recommendations": [],
                "timeline": [],
                "prevention_measures": [],
                "error": str(e)
            }
    
    def _extract_executive_summary(self, summary: str) -> str:
        """Extract executive summary from full summary"""
        # Simplified extraction - look for first paragraph or first few sentences
        lines = summary.split('\n')
        for i, line in enumerate(lines):
            if line.strip() and not line.startswith('#'):
                # Get first substantial paragraph
                return line.strip()
        return "Incident analysis completed"
    
    def _extract_recommendations(self, summary: str) -> List[str]:
        """Extract recommendations from summary"""
        recommendations = []
        
        # Look for common recommendation patterns
        lines = summary.split('\n')
        in_recommendations = False
        
        for line in lines:
            line_lower = line.lower()
            if 'recommendation' in line_lower or 'action' in line_lower:
                in_recommendations = True
                continue
            
            if in_recommendations and line.strip():
                if line.strip().startswith(('-', '•', '*', '1.', '2.', '3.')):
                    recommendations.append(line.strip().lstrip('-•*123456789. '))
        
        # Default recommendations if none found
        if not recommendations:
            recommendations = [
                "Increase database connection pool size",
                "Implement connection leak detection",
                "Add monitoring for connection pool metrics",
                "Review and optimize long-running queries"
            ]
        
        return recommendations[:5]  # Limit to top 5
    
    def _extract_prevention_measures(self, summary: str) -> List[str]:
        """Extract prevention measures from summary"""
        measures = []
        
        lines = summary.split('\n')
        in_prevention = False
        
        for line in lines:
            line_lower = line.lower()
            if 'prevention' in line_lower or 'prevent' in line_lower:
                in_prevention = True
                continue
            
            if in_prevention and line.strip():
                if line.strip().startswith(('-', '•', '*', '1.', '2.', '3.')):
                    measures.append(line.strip().lstrip('-•*123456789. '))
        
        # Default measures if none found
        if not measures:
            measures = [
                "Implement automated connection pool monitoring",
                "Set up alerts for connection pool utilization > 80%",
                "Regular code reviews for resource management",
                "Load testing to identify capacity limits"
            ]
        
        return measures[:5]  # Limit to top 5
    
    def _build_timeline(
        self,
        log_analysis: Dict[str, Any],
        metric_correlation: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """Build incident timeline from analysis results"""
        timeline = []
        
        # Add log events
        for event in log_analysis.get("timeline", []):
            timeline.append(event)
        
        # Add metric events
        for anomaly in metric_correlation.get("metric_anomalies", []):
            timeline.append({
                "timestamp": "analysis_time",
                "event": f"Metric anomaly: {anomaly.get('metric', 'unknown')}",
                "description": anomaly.get('description', '')
            })
        
        # Sort by timestamp (simplified)
        return timeline

 
