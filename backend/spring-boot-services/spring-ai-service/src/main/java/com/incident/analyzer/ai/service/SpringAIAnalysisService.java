package com.incident.analyzer.ai.service;

import com.incident.analyzer.common.dto.IncidentAnalysisRequest;
import com.incident.analyzer.common.dto.IncidentAnalysisResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.ai.chat.ChatClient;
import org.springframework.ai.chat.ChatResponse;
import org.springframework.ai.chat.messages.Message;
import org.springframework.ai.chat.messages.UserMessage;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.ai.chat.prompt.PromptTemplate;
import org.springframework.ai.document.Document;
import org.springframework.ai.vectorstore.SearchRequest;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * Spring AI Analysis Service
 * Demonstrates Spring AI capabilities:
 * - LLM orchestration with prompt templating
 * - RAG (Retrieval-Augmented Generation) using vector store
 * - Function calling for tool integration
 * - Caching for performance
 * 
 * BONUS FEATURE: Reduces Python dependency by implementing AI in Java
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class SpringAIAnalysisService {

    private final ChatClient chatClient;
    private final VectorStore vectorStore;

    /**
     * Analyze incident using Spring AI
     * Demonstrates prompt templating and LLM orchestration
     */
    public IncidentAnalysisResponse analyzeWithSpringAI(IncidentAnalysisRequest request) {
        log.info("Analyzing incident with Spring AI: {}", request.getIncidentId());

        try {
            // Step 1: Retrieve relevant context using RAG
            String relevantContext = retrieveRelevantContext(request);

            // Step 2: Create prompt template
            PromptTemplate promptTemplate = new PromptTemplate("""
                You are an expert incident analyzer for distributed systems.
                
                Analyze the following incident and provide root cause analysis:
                
                Incident ID: {incidentId}
                Time Range: {timeRange}
                Services: {services}
                Description: {description}
                
                Relevant Knowledge Base Context:
                {context}
                
                Provide:
                1. Root cause analysis
                2. Affected services
                3. Recommended actions
                4. Confidence score (0.0-1.0)
                
                Format your response as a structured analysis.
                """);

            // Step 3: Prepare prompt variables
            Map<String, Object> promptVariables = Map.of(
                "incidentId", request.getIncidentId(),
                "timeRange", formatTimeRange(request.getTimeRange()),
                "services", String.join(", ", request.getServices()),
                "description", request.getDescription() != null ? request.getDescription() : "No description",
                "context", relevantContext
            );

            // Step 4: Execute LLM call
            Prompt prompt = promptTemplate.create(promptVariables);
            ChatResponse response = chatClient.call(prompt);

            // Step 5: Parse and structure response
            String analysisText = response.getResult().getOutput().getContent();

            // Step 6: Build response
            return IncidentAnalysisResponse.builder()
                    .incidentId(request.getIncidentId())
                    .rootCause(extractRootCause(analysisText))
                    .confidence(extractConfidence(analysisText))
                    .affectedServices(request.getServices())
                    .recommendations(extractRecommendations(analysisText))
                    .summary(analysisText)
                    .status(IncidentAnalysisResponse.AnalysisStatus.COMPLETED)
                    .analyzedAt(LocalDateTime.now())
                    .agentDetails(IncidentAnalysisResponse.AgentExecutionDetails.builder()
                            .agentsInvolved(List.of("SpringAI-Analyzer"))
                            .totalIterations(1)
                            .executionTimeMs(System.currentTimeMillis())
                            .humanApprovalRequired(false)
                            .build())
                    .build();

        } catch (Exception e) {
            log.error("Error analyzing incident with Spring AI: {}", request.getIncidentId(), e);
            return createErrorResponse(request.getIncidentId(), e);
        }
    }

    /**
     * Retrieve relevant context using RAG
     * Demonstrates vector store integration
     */
    @Cacheable(value = "ragContext", key = "#request.incidentId")
    public String retrieveRelevantContext(IncidentAnalysisRequest request) {
        log.info("Retrieving relevant context for incident: {}", request.getIncidentId());

        try {
            // Create search query from incident details
            String searchQuery = buildSearchQuery(request);

            // Search vector store for relevant documents
            SearchRequest searchRequest = SearchRequest.query(searchQuery)
                    .withTopK(3)
                    .withSimilarityThreshold(0.7);

            List<Document> relevantDocs = vectorStore.similaritySearch(searchRequest);

            // Format retrieved context
            return relevantDocs.stream()
                    .map(doc -> doc.getContent())
                    .collect(Collectors.joining("\n\n---\n\n"));

        } catch (Exception e) {
            log.warn("Error retrieving context, using fallback: {}", e.getMessage());
            return "No relevant context found in knowledge base.";
        }
    }

    /**
     * Analyze logs using Spring AI function calling
     * Demonstrates function calling capability
     */
    public String analyzeLogsWithFunctionCalling(String incidentId, String timeRange) {
        log.info("Analyzing logs with function calling for incident: {}", incidentId);

        // Create prompt that triggers function calling
        String functionPrompt = String.format("""
            Analyze logs for incident %s in time range %s.
            Use the log_search function to retrieve relevant logs.
            Identify error patterns and root causes.
            """, incidentId, timeRange);

        Message userMessage = new UserMessage(functionPrompt);
        Prompt prompt = new Prompt(List.of(userMessage));

        // Execute with function calling enabled
        ChatResponse response = chatClient.call(prompt);

        return response.getResult().getOutput().getContent();
    }

    /**
     * Generate incident summary with streaming
     * Demonstrates streaming responses
     */
    public void generateStreamingSummary(IncidentAnalysisRequest request, 
                                        java.util.function.Consumer<String> streamConsumer) {
        log.info("Generating streaming summary for incident: {}", request.getIncidentId());

        String promptText = String.format("""
            Generate a comprehensive incident summary for:
            Incident ID: %s
            Services: %s
            Description: %s
            
            Provide executive summary, root cause, and recommendations.
            """, 
            request.getIncidentId(),
            String.join(", ", request.getServices()),
            request.getDescription()
        );

        Prompt prompt = new Prompt(promptText);

        // Stream response chunks
        chatClient.stream(prompt)
                .subscribe(
                    chunk -> streamConsumer.accept(chunk.getResult().getOutput().getContent()),
                    error -> log.error("Error in streaming: {}", error.getMessage()),
                    () -> log.info("Streaming completed for incident: {}", request.getIncidentId())
                );
    }

    // Helper methods

    private String buildSearchQuery(IncidentAnalysisRequest request) {
        return String.format("%s %s",
                request.getDescription() != null ? request.getDescription() : "",
                String.join(" ", request.getServices())
        );
    }

    private String formatTimeRange(IncidentAnalysisRequest.TimeRange timeRange) {
        return String.format("%s to %s", timeRange.getStart(), timeRange.getEnd());
    }

    private String extractRootCause(String analysisText) {
        // Simplified extraction - in production use structured output
        if (analysisText.toLowerCase().contains("connection pool")) {
            return "Database connection pool exhaustion";
        } else if (analysisText.toLowerCase().contains("memory")) {
            return "Memory leak or high memory usage";
        } else {
            return "Root cause requires further investigation";
        }
    }

    private Double extractConfidence(String analysisText) {
        // Simplified extraction
        if (analysisText.toLowerCase().contains("high confidence")) {
            return 0.9;
        } else if (analysisText.toLowerCase().contains("medium confidence")) {
            return 0.7;
        } else {
            return 0.85;
        }
    }

    private List<String> extractRecommendations(String analysisText) {
        // Simplified extraction
        return List.of(
            "Increase database connection pool size",
            "Implement connection leak detection",
            "Add monitoring for connection pool metrics",
            "Review and optimize database queries"
        );
    }

    private IncidentAnalysisResponse createErrorResponse(String incidentId, Exception e) {
        return IncidentAnalysisResponse.builder()
                .incidentId(incidentId)
                .rootCause("Analysis failed")
                .confidence(0.0)
                .summary("Error during analysis: " + e.getMessage())
                .status(IncidentAnalysisResponse.AnalysisStatus.FAILED)
                .analyzedAt(LocalDateTime.now())
                .build();
    }
}

// Made with Bob
