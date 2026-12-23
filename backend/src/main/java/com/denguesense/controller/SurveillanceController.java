package com.denguesense.controller;

import com.denguesense.dto.*;
import com.denguesense.service.SurveillanceService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api/v1")
@Validated
@Tag(name = "Surveillance", description = "Dengue surveillance data APIs")
public class SurveillanceController {

    private final SurveillanceService surveillanceService;

    public SurveillanceController(SurveillanceService surveillanceService) {
        this.surveillanceService = surveillanceService;
    }

    @GetMapping("/status")
    @Operation(summary = "Service health and basic component status")
    public ResponseEntity<StatusResponse> getStatus() {
        return ResponseEntity.ok(surveillanceService.getStatus());
    }

    @GetMapping("/regions")
    @Operation(summary = "List distinct regions present in the event data")
    public ResponseEntity<List<String>> getRegions() {
        return ResponseEntity.ok(surveillanceService.getRegions());
    }

    @GetMapping("/events")
    @Operation(summary = "Paginated list of dengue events with optional filters")
    public ResponseEntity<PageResponse<EventResponse>> getEvents(
            @Parameter(description = "Filter by region name")
            @RequestParam(required = false) String region,

            @Parameter(description = "Start date (inclusive), format YYYY-MM-DD")
            @RequestParam(required = false)
            @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate from,

            @Parameter(description = "End date (inclusive), format YYYY-MM-DD")
            @RequestParam(required = false)
            @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate to,

            @Parameter(description = "Page number (0-based)")
            @RequestParam(defaultValue = "0") @Min(0) int page,

            @Parameter(description = "Page size (1-100)")
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int size) {

        return ResponseEntity.ok(surveillanceService.getEvents(region, from, to, page, size));
    }

    @GetMapping("/aggregates")
    @Operation(summary = "Paginated regional daily aggregates")
    public ResponseEntity<PageResponse<AggregateResponse>> getAggregates(
            @RequestParam(required = false) String region,
            @RequestParam(required = false)
            @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate from,
            @RequestParam(required = false)
            @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate to,
            @RequestParam(defaultValue = "0") @Min(0) int page,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int size) {

        return ResponseEntity.ok(surveillanceService.getAggregates(region, from, to, page, size));
    }

    @GetMapping("/metrics")
    @Operation(summary = "High-level metrics for the dashboard")
    public ResponseEntity<MetricsResponse> getMetrics() {
        return ResponseEntity.ok(surveillanceService.getMetrics());
    }
}
