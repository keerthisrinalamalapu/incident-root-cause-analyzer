"""
Metric Query Tool
Custom LangChain tool for querying system metrics
"""

from typing import Optional, Type
from langchain.tools import BaseTool
from langchain_core.callbacks import CallbackManagerForToolRun
from pydantic import BaseModel, Field
from loguru import logger
import json
from datetime import datetime


class MetricQueryInput(BaseModel):
    """Input schema for metric query tool"""
    metric_name: str = Field(description="Name of the metric (e.g., 'cpu_usage', 'memory_usage', 'db_connections')")
    time_range: Optional[str] = Field(default=None, description="Time range in ISO format")
    service: Optional[str] = Field(default=None, description="Specific service to query")
    aggregation: Optional[str] = Field(default="avg", description="Aggregation method (avg, max, min, sum)")


class MetricQueryTool(BaseTool):
    """
    Tool for querying system and application metrics
    Integrates with metrics storage/monitoring system
    """
    
    name: str = "metric_query"
    description: str = """Query system and application metrics.
    Use this tool to retrieve:
    - CPU usage
    - Memory usage
    - Database connection pool metrics
    - Request rates and response times
    - Error rates
    - Network metrics
    
    Returns metric data points with timestamps and values.
    """
    args_schema: Type[BaseModel] = MetricQueryInput
    
    def _run(
        self,
        metric_name: str,
        time_range: Optional[str] = None,
        service: Optional[str] = None,
        aggregation: str = "avg",
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        """Execute metric query"""
        
        logger.info(f"Querying metrics: metric='{metric_name}', service={service}, aggregation={aggregation}")
        
        try:
            # In production, this would query actual metrics storage (Prometheus, CloudWatch, etc.)
            # For demo, we'll return synthetic metric data
            metrics = self._query_metrics(metric_name, time_range, service, aggregation)
            
            # Format results
            result = {
                "metric_name": metric_name,
                "service": service,
                "aggregation": aggregation,
                "data_points": metrics
            }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Error querying metrics: {e}")
            return json.dumps({"error": str(e), "data_points": []})
    
    def _query_metrics(
        self,
        metric_name: str,
        time_range: Optional[str],
        service: Optional[str],
        aggregation: str
    ) -> list:
        """
        Query metrics from storage
        In production, integrate with actual metrics system
        """
        
        # Synthetic metric data for demonstration
        if metric_name == "cpu_usage":
            return [
                {"timestamp": "2024-01-15T10:30:00Z", "value": 45.2, "unit": "percent"},
                {"timestamp": "2024-01-15T10:31:00Z", "value": 52.8, "unit": "percent"},
                {"timestamp": "2024-01-15T10:32:00Z", "value": 68.5, "unit": "percent"},
                {"timestamp": "2024-01-15T10:33:00Z", "value": 75.3, "unit": "percent"},
                {"timestamp": "2024-01-15T10:34:00Z", "value": 82.1, "unit": "percent"}
            ]
        elif metric_name == "memory_usage":
            return [
                {"timestamp": "2024-01-15T10:30:00Z", "value": 2.1, "unit": "GB"},
                {"timestamp": "2024-01-15T10:31:00Z", "value": 2.3, "unit": "GB"},
                {"timestamp": "2024-01-15T10:32:00Z", "value": 2.5, "unit": "GB"},
                {"timestamp": "2024-01-15T10:33:00Z", "value": 2.8, "unit": "GB"},
                {"timestamp": "2024-01-15T10:34:00Z", "value": 3.1, "unit": "GB"}
            ]
        elif metric_name == "db_connections":
            return [
                {"timestamp": "2024-01-15T10:30:00Z", "value": 35, "unit": "connections", "pool_size": 50},
                {"timestamp": "2024-01-15T10:31:00Z", "value": 42, "unit": "connections", "pool_size": 50},
                {"timestamp": "2024-01-15T10:32:00Z", "value": 48, "unit": "connections", "pool_size": 50},
                {"timestamp": "2024-01-15T10:33:00Z", "value": 50, "unit": "connections", "pool_size": 50},
                {"timestamp": "2024-01-15T10:34:00Z", "value": 50, "unit": "connections", "pool_size": 50}
            ]
        elif metric_name == "request_rate":
            return [
                {"timestamp": "2024-01-15T10:30:00Z", "value": 120, "unit": "requests/sec"},
                {"timestamp": "2024-01-15T10:31:00Z", "value": 135, "unit": "requests/sec"},
                {"timestamp": "2024-01-15T10:32:00Z", "value": 150, "unit": "requests/sec"},
                {"timestamp": "2024-01-15T10:33:00Z", "value": 145, "unit": "requests/sec"},
                {"timestamp": "2024-01-15T10:34:00Z", "value": 95, "unit": "requests/sec"}
            ]
        elif metric_name == "response_time":
            return [
                {"timestamp": "2024-01-15T10:30:00Z", "value": 150, "unit": "ms"},
                {"timestamp": "2024-01-15T10:31:00Z", "value": 180, "unit": "ms"},
                {"timestamp": "2024-01-15T10:32:00Z", "value": 250, "unit": "ms"},
                {"timestamp": "2024-01-15T10:33:00Z", "value": 450, "unit": "ms"},
                {"timestamp": "2024-01-15T10:34:00Z", "value": 850, "unit": "ms"}
            ]
        elif metric_name == "error_rate":
            return [
                {"timestamp": "2024-01-15T10:30:00Z", "value": 0.5, "unit": "percent"},
                {"timestamp": "2024-01-15T10:31:00Z", "value": 1.2, "unit": "percent"},
                {"timestamp": "2024-01-15T10:32:00Z", "value": 3.5, "unit": "percent"},
                {"timestamp": "2024-01-15T10:33:00Z", "value": 8.2, "unit": "percent"},
                {"timestamp": "2024-01-15T10:34:00Z", "value": 15.7, "unit": "percent"}
            ]
        else:
            return []
    
    async def _arun(
        self,
        metric_name: str,
        time_range: Optional[str] = None,
        service: Optional[str] = None,
        aggregation: str = "avg",
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        """Async version of metric query"""
        return self._run(metric_name, time_range, service, aggregation, run_manager)

 
