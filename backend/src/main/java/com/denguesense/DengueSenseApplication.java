package com.denguesense;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * DengueSense Backend – Spring Boot entry point.
 *
 * This service exposes REST APIs over the processed dengue surveillance data
 * stored in PostgreSQL. It does not perform stream processing itself;
 * that responsibility belongs to the Spark Structured Streaming job.
 */
@SpringBootApplication
public class DengueSenseApplication {

    public static void main(String[] args) {
        SpringApplication.run(DengueSenseApplication.class, args);
    }
}
