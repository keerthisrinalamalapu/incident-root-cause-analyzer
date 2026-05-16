package com.incident.analyzer.service;

import com.incident.analyzer.common.dto.IncidentAnalysisRequest;
import com.incident.analyzer.common.dto.IncidentAnalysisResponse;
import com.incident.analyzer.client.PythonAgentClient;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.LocalDateTime;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Service for orchestrating incident analysis
 * Coordinates between Spring Boot services and Python agent service
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class IncidentAnalysisService {

    private final PythonAgentClient pythonAgentClient;
    private final Map<String, IncidentAnalysisResponse> analysisCache = new ConcurrentHashMap<>();

    /**
     * Analyze incident using AI agents
     */
    public IncidentAnalysisResponse analyzeIncident(IncidentAnalysisRequest request) {
        log.info("Starting incident analysis for: {}", request.getIncidentId());
        
        try {
            // Update status to in-progress
            IncidentAnalysisResponse inProgressResponse = IncidentAnalysisResponse.builder()
                    .incidentId(request.getIncidentId())
                    .status(IncidentAnalysisResponse.AnalysisStatus.IN_PROGRESS)
                    .analyzedAt(LocalDateTime.now())
                    .build();
            
            analysisCache.put(request.getIncidentId(), inProgressResponse);
            
            // Call Python agent service for analysis
            IncidentAnalysisResponse response = pythonAgentClient.analyzeIncident(request);
            
            // Cache the result
            analysisCache.put(request.getIncidentId(), response);
            
            log.info("Incident analysis completed for: {}", request.getIncidentId());
            
            return response;
            
        } catch (Exception e) {
            log.error("Error analyzing incident: {}", request.getIncidentId(), e);
            
            IncidentAnalysisResponse errorResponse = IncidentAnalysisResponse.builder()
                    .incidentId(request.getIncidentId())
                    .status(IncidentAnalysisResponse.AnalysisStatus.FAILED)
                    .summary("Analysis failed: " + e.getMessage())
                    .analyzedAt(LocalDateTime.now())
                    .build();
            
            analysisCache.put(request.getIncidentId(), errorResponse);
            
            return errorResponse;
        }
    }

    /**
     * Analyze incident with streaming updates
     */
    public Flux<IncidentAnalysisResponse> analyzeIncidentStream(IncidentAnalysisRequest request) {
        log.info("Starting streaming incident analysis for: {}", request.getIncidentId());
        
        return pythonAgentClient.analyzeIncidentStream(request)
                .doOnNext(response -> {
                    log.debug("Received streaming update for incident: {}", request.getIncidentId());
                    analysisCache.put(request.getIncidentId(), response);
                })
                .doOnComplete(() -> log.info("Streaming analysis completed for: {}", request.getIncidentId()))
                .doOnError(error -> log.error("Error in streaming analysis for: {}", request.getIncidentId(), error));
    }

    /**
     * Get analysis status
     */
    public IncidentAnalysisResponse getAnalysisStatus(String incidentId) {
        log.info("Fetching analysis status for: {}", incidentId);
        
        IncidentAnalysisResponse cachedResponse = analysisCache.get(incidentId);
        
        if (cachedResponse != null) {
            return cachedResponse;
        }
        
        // If not in cache, try to fetch from Python service
        try {
            return pythonAgentClient.getAnalysisStatus(incidentId);
        } catch (Exception e) {
            log.warn("Could not fetch status for incident: {}", incidentId, e);
            
            return IncidentAnalysisResponse.builder()
                    .incidentId(incidentId)
                    .status(IncidentAnalysisResponse.AnalysisStatus.PENDING)
                    .summary("No analysis found for this incident")
                    .build();
        }
    }

    /**
     * Approve or reject human-in-the-loop checkpoint
     */
    public IncidentAnalysisResponse approveAnalysis(String incidentId, boolean approved) {
        log.info("Processing approval for incident: {} - approved: {}", incidentId, approved);
        
        try {
            IncidentAnalysisResponse response = pythonAgentClient.approveAnalysis(incidentId, approved);
            analysisCache.put(incidentId, response);
            return response;
        } catch (Exception e) {
            log.error("Error processing approval for incident: {}", incidentId, e);
            throw new RuntimeException("Failed to process approval", e);
        }
    }

    /**
     * Get analysis history
     */
    public Flux<IncidentAnalysisResponse> getAnalysisHistory(String service, int limit) {
        log.info("Fetching analysis history - service: {}, limit: {}", service, limit);
        
        return pythonAgentClient.getAnalysisHistory(service, limit)
                .doOnComplete(() -> log.info("Analysis history fetch completed"));
    }
}

// Made with Bob
