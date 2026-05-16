package com.incident.analyzer.common.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

/**
 * Response DTO for incident analysis
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class IncidentAnalysisResponse {
    
    private String incidentId;
    
    private String rootCause;
    
    private Double confidence;
    
    private List<String> affectedServices;
    
    private List<TimelineEvent> timeline;
    
    private List<String> recommendations;
    
    private String summary;
    
    private Map<String, Object> metadata;
    
    private AnalysisStatus status;
    
    @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss'Z'")
    private LocalDateTime analyzedAt;
    
    private AgentExecutionDetails agentDetails;
    
    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class TimelineEvent {
        
        @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss'Z'")
        private LocalDateTime timestamp;
        
        private String service;
        
        private String eventType;
        
        private String description;
        
        private String severity;
        
        private Map<String, Object> details;
    }
    
    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class AgentExecutionDetails {
        
        private List<String> agentsInvolved;
        
        private Integer totalIterations;
        
        private Long executionTimeMs;
        
        private Map<String, Object> agentOutputs;
        
        private boolean humanApprovalRequired;
    }
    
    public enum AnalysisStatus {
        PENDING,
        IN_PROGRESS,
        COMPLETED,
        FAILED,
        AWAITING_APPROVAL
    }
}

// Made with Bob
