package com.denguesense.dto;

public record MetricsResponse(
        long totalEvents,
        long totalCases,
        long totalDeaths,
        long totalAggregates,
        long distinctRegions
) {
}
