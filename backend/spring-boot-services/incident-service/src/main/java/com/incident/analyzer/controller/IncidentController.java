package com.incident.analyzer.controller;

import com.incident.analyzer.common.dto.IncidentAnalysisRequest;
import com.incident.analyzer.common.dto.IncidentAnalysisResponse;
import com.incident.analyzer.service.IncidentAnalysisService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;

/**
 * REST Controller for Incident Analysis
 * Provides endpoints for analyzing incidents using AI agents
 */
@RestController
@RequestMapping("/api/incidents")
@RequiredArgsConstructor
@Slf4j
@Tag(name = "Incident Analysis", description = "AI-powered incident root cause analysis endpoints")
public class IncidentController {

    private final IncidentAnalysisService analysisService;

    @PostMapping("/analyze")
    @Operation(summary = "Analyze incident", description = "Trigger AI-powered root cause analysis for an incident")
    public ResponseEntity<IncidentAnalysisResponse> analyzeIncident(
            @Valid @RequestBody IncidentAnalysisRequest request) {
        
        log.info("Received incident analysis request for incident: {}", request.getIncidentId());
        
        IncidentAnalysisResponse response = analysisService.analyzeIncident(request);
        
        return ResponseEntity.status(HttpStatus.OK).body(response);
    }

    @PostMapping("/analyze/stream")
    @Operation(summary = "Analyze incident with streaming", description = "Stream real-time analysis updates")
    public Flux<IncidentAnalysisResponse> analyzeIncidentStream(
            @Valid @RequestBody IncidentAnalysisRequest request) {
        
        log.info("Received streaming incident analysis request for incident: {}", request.getIncidentId());
        
        return analysisService.analyzeIncidentStream(request);
    }

    @GetMapping("/{incidentId}/status")
    @Operation(summary = "Get analysis status", description = "Get the current status of an incident analysis")
    public ResponseEntity<IncidentAnalysisResponse> getAnalysisStatus(
            @PathVariable String incidentId) {
        
        log.info("Fetching analysis status for incident: {}", incidentId);
        
        IncidentAnalysisResponse response = analysisService.getAnalysisStatus(incidentId);
        
        return ResponseEntity.ok(response);
    }

    @PostMapping("/{incidentId}/approve")
    @Operation(summary = "Approve analysis", description = "Approve human-in-the-loop checkpoint")
    public ResponseEntity<IncidentAnalysisResponse> approveAnalysis(
            @PathVariable String incidentId,
            @RequestParam(defaultValue = "true") boolean approved) {
        
        log.info("Received approval for incident: {} - approved: {}", incidentId, approved);
        
        IncidentAnalysisResponse response = analysisService.approveAnalysis(incidentId, approved);
        
        return ResponseEntity.ok(response);
    }

    @GetMapping("/history")
    @Operation(summary = "Get analysis history", description = "Retrieve historical incident analyses")
    public ResponseEntity<Flux<IncidentAnalysisResponse>> getAnalysisHistory(
            @RequestParam(required = false) String service,
            @RequestParam(defaultValue = "10") int limit) {
        
        log.info("Fetching analysis history - service: {}, limit: {}", service, limit);
        
        Flux<IncidentAnalysisResponse> history = analysisService.getAnalysisHistory(service, limit);
        
        return ResponseEntity.ok(history);
    }
}

// Made with Bob
