package com.incident.analyzer.common.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.time.LocalDateTime;
import java.util.List;

/**
 * Request DTO for incident analysis
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class IncidentAnalysisRequest {
    
    @NotBlank(message = "Incident ID is required")
    private String incidentId;
    
    @NotNull(message = "Time range is required")
    private TimeRange timeRange;
    
    private List<String> services;
    
    private List<String> environments;
    
    private String severity;
    
    private String description;
    
    private boolean enableHumanInLoop;
    
    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class TimeRange {
        
        @NotNull(message = "Start time is required")
        @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss'Z'")
        private LocalDateTime start;
        
        @NotNull(message = "End time is required")
        @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss'Z'")
        private LocalDateTime end;
    }
}

// Made with Bob
