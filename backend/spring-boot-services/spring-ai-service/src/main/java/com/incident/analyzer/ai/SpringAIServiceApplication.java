package com.incident.analyzer.ai;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cache.annotation.EnableCaching;

/**
 * Spring AI Service Application
 * Provides LLM orchestration, RAG, and function calling using Spring AI
 * Bonus feature: Reduces Python dependency by implementing AI features in Java
 */
@SpringBootApplication
@EnableCaching
public class SpringAIServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(SpringAIServiceApplication.class, args);
    }
}

// Made with Bob
