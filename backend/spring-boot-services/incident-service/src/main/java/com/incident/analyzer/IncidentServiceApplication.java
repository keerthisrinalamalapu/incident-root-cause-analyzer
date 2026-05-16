package com.incident.analyzer;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

/**
 * Main Incident Service Application
 * Orchestrates incident analysis by coordinating with Python agent service
 */
@SpringBootApplication
@EnableFeignClients
public class IncidentServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(IncidentServiceApplication.class, args);
    }
}

// Made with Bob
