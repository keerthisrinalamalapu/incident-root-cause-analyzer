package com.incident.analyzer.client;

import com.incident.analyzer.common.dto.IncidentAnalysisRequest;
import com.incident.analyzer.common.dto.IncidentAnalysisResponse;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;

/**
 * Feign client for Python Agent Service
 * Communicates with LangChain/LangGraph agent orchestration layer
 */
@FeignClient(
    name = "python-agent-service",
    url = "${python.agent.service.url:http://localhost:8000}"
)
public interface PythonAgentClient {

    /**
     * Trigger incident analysis
     */
    @PostMapping("/api/incidents/analyze")
    IncidentAnalysisResponse analyzeIncident(@RequestBody IncidentAnalysisRequest request);

    /**
     * Stream incident analysis updates
     */
    @PostMapping("/api/incidents/analyze/stream")
    Flux<IncidentAnalysisResponse> analyzeIncidentStream(@RequestBody IncidentAnalysisRequest request);

    /**
     * Get analysis status
     */
    @GetMapping("/api/incidents/{incidentId}/status")
    IncidentAnalysisResponse getAnalysisStatus(@PathVariable("incidentId") String incidentId);

    /**
     * Approve human-in-the-loop checkpoint
     */
    @PostMapping("/api/incidents/{incidentId}/approve")
    IncidentAnalysisResponse approveAnalysis(
            @PathVariable("incidentId") String incidentId,
            @RequestParam("approved") boolean approved
    );

    /**
     * Get analysis history
     */
    @GetMapping("/api/incidents/history")
    Flux<IncidentAnalysisResponse> getAnalysisHistory(
            @RequestParam(value = "service", required = false) String service,
            @RequestParam(value = "limit", defaultValue = "10") int limit
    );
}

// Made with Bob
