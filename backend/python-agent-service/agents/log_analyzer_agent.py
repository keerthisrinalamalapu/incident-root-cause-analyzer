"""
Log Analyzer Agent
Analyzes application logs to identify errors, warnings, and patterns
"""

from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from loguru import logger

from tools.log_search_tool import LogSearchTool
from config.settings import settings


class LogAnalyzerAgent:
    """
    Specialized agent for analyzing application logs
    Uses LangChain tools to search and analyze log data
    """
    
    def __init__(self):
        self.llm = self._initialize_llm()
        self.tools = [LogSearchTool()]
        self.agent_executor = self._create_agent()
        
        logger.info("Log Analyzer Agent initialized")
    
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
        """Create the log analyzer agent"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert log analyzer for distributed systems.
            
Your task is to analyze application logs to identify:
1. Critical errors and exceptions
2. Warning patterns that might indicate issues
3. Unusual log patterns or frequencies
4. Service-specific problems
5. Temporal patterns (when issues started/peaked)

Provide clear, actionable insights based on the log data.

Focus on:
- Error messages and stack traces
- Service health indicators
- Request/response patterns
- Database connection issues
- Memory or resource problems
"""),
            ("human", "{input}"),
        ])
        
        # Create a simple chain instead of AgentExecutor
        return prompt | self.llm
    
    def analyze(
        self,
        incident_id: str,
        time_range: Dict[str, str],
        services: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze logs for the given incident
        
        Args:
            incident_id: Unique incident identifier
            time_range: Time range for log analysis
            services: List of services to analyze
            
        Returns:
            Log analysis results
        """
        logger.info(f"Analyzing logs for incident: {incident_id}")
        
        try:
            # Construct the analysis query
            query = f"""Analyze logs for incident {incident_id}.
            
Time Range: {time_range['start']} to {time_range['end']}
Services: {', '.join(services)}

Please:
1. Search for ERROR and CRITICAL level logs in the time range
2. Identify the most frequent error messages
3. Look for patterns in stack traces
4. Identify which services are most affected
5. Determine the timeline of when errors started appearing
6. Summarize the key findings

Provide a structured analysis with:
- Error summary
- Affected services
- Timeline of events
- Key error messages
- Potential root causes based on logs
"""
            
            # Execute the agent chain
            result = self.agent_executor.invoke({"input": query})
            
            # Parse and structure the output
            output_text = result.content if hasattr(result, 'content') else str(result)
            analysis_result = {
                "incident_id": incident_id,
                "agent": "log_analyzer",
                "summary": output_text,
                "errors_found": self._extract_errors({"output": output_text}),
                "affected_services": services,
                "timeline": self._extract_timeline({"output": output_text}),
                "confidence": 0.85,
                "raw_output": output_text
            }
            
            logger.info(f"Log analysis completed for incident: {incident_id}")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing logs for incident {incident_id}: {e}")
            return {
                "incident_id": incident_id,
                "agent": "log_analyzer",
                "summary": f"Error during log analysis: {str(e)}",
                "errors_found": [],
                "affected_services": services,
                "timeline": [],
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _extract_errors(self, result: Dict[str, Any]) -> List[Dict[str, str]]:
        """Extract error information from agent output"""
        # This is a simplified extraction - in production, use more sophisticated parsing
        output = result.get("output", "")
        
        errors = []
        # Look for common error patterns in the output
        if "error" in output.lower() or "exception" in output.lower():
            errors.append({
                "type": "ERROR",
                "message": "Errors detected in logs",
                "count": 1
            })
        
        return errors
    
    def _extract_timeline(self, result: Dict[str, Any]) -> List[Dict[str, str]]:
        """Extract timeline information from agent output"""
        # Simplified timeline extraction
        return [
            {
                "timestamp": "analysis_time",
                "event": "Log analysis completed",
                "description": "Agent finished analyzing logs"
            }
        ]

 
