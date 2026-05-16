"""
Log Search Tool
Custom LangChain tool for searching and retrieving log data
"""

from typing import Optional, Type
from langchain.tools import BaseTool
from langchain_core.callbacks import CallbackManagerForToolRun
from pydantic import BaseModel, Field
from loguru import logger
import json
from datetime import datetime


class LogSearchInput(BaseModel):
    """Input schema for log search tool"""
    query: str = Field(description="Search query for logs (e.g., 'ERROR', 'exception', service name)")
    time_range: Optional[str] = Field(default=None, description="Time range in ISO format")
    service: Optional[str] = Field(default=None, description="Specific service to search")
    log_level: Optional[str] = Field(default=None, description="Log level filter (ERROR, WARN, INFO, DEBUG)")
    limit: int = Field(default=100, description="Maximum number of log entries to return")


class LogSearchTool(BaseTool):
    """
    Tool for searching application logs
    Integrates with log storage/retrieval system
    """
    
    name: str = "log_search"
    description: str = """Search application logs for errors, warnings, and patterns.
    Use this tool to find specific log entries based on:
    - Search query (keywords, error messages)
    - Time range
    - Service name
    - Log level
    
    Returns matching log entries with timestamps, services, and messages.
    """
    args_schema: Type[BaseModel] = LogSearchInput
    
    def _run(
        self,
        query: str,
        time_range: Optional[str] = None,
        service: Optional[str] = None,
        log_level: Optional[str] = None,
        limit: int = 100,
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        """Execute log search"""
        
        logger.info(f"Searching logs: query='{query}', service={service}, level={log_level}")
        
        try:
            # In production, this would query actual log storage (Elasticsearch, CloudWatch, etc.)
            # For demo, we'll return synthetic log data
            logs = self._search_logs(query, time_range, service, log_level, limit)
            
            # Format results
            result = {
                "total_found": len(logs),
                "query": query,
                "logs": logs[:limit]
            }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Error searching logs: {e}")
            return json.dumps({"error": str(e), "logs": []})
    
    def _search_logs(
        self,
        query: str,
        time_range: Optional[str],
        service: Optional[str],
        log_level: Optional[str],
        limit: int
    ) -> list:
        """
        Search logs from storage
        In production, integrate with actual log storage system
        """
        
        # Synthetic log data for demonstration
        synthetic_logs = [
            {
                "timestamp": "2024-01-15T10:30:45Z",
                "service": "api-service",
                "level": "ERROR",
                "message": "Database connection pool exhausted",
                "details": {
                    "pool_size": 50,
                    "active_connections": 50,
                    "waiting_requests": 25
                }
            },
            {
                "timestamp": "2024-01-15T10:30:46Z",
                "service": "api-service",
                "level": "ERROR",
                "message": "Failed to execute query: Connection timeout",
                "details": {
                    "query": "SELECT * FROM users",
                    "timeout_ms": 5000
                }
            },
            {
                "timestamp": "2024-01-15T10:30:50Z",
                "service": "database-service",
                "level": "WARN",
                "message": "High connection count detected",
                "details": {
                    "current_connections": 48,
                    "max_connections": 50
                }
            },
            {
                "timestamp": "2024-01-15T10:31:00Z",
                "service": "api-service",
                "level": "ERROR",
                "message": "HTTP 500 Internal Server Error",
                "details": {
                    "endpoint": "/api/users",
                    "method": "GET",
                    "error": "Database connection failed"
                }
            },
            {
                "timestamp": "2024-01-15T10:31:15Z",
                "service": "api-service",
                "level": "ERROR",
                "message": "Circuit breaker opened for database-service",
                "details": {
                    "failure_threshold": 5,
                    "failures": 5,
                    "state": "OPEN"
                }
            }
        ]
        
        # Filter logs based on criteria
        filtered_logs = synthetic_logs
        
        if service:
            filtered_logs = [log for log in filtered_logs if log["service"] == service]
        
        if log_level:
            filtered_logs = [log for log in filtered_logs if log["level"] == log_level]
        
        if query:
            query_lower = query.lower()
            filtered_logs = [
                log for log in filtered_logs
                if query_lower in log["message"].lower() or query_lower in log["service"].lower()
            ]
        
        return filtered_logs[:limit]
    
    async def _arun(
        self,
        query: str,
        time_range: Optional[str] = None,
        service: Optional[str] = None,
        log_level: Optional[str] = None,
        limit: int = 100,
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        """Async version of log search"""
        return self._run(query, time_range, service, log_level, limit, run_manager)

 
