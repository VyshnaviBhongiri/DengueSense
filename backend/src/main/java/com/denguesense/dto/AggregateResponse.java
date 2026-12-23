package com.denguesense.dto;

import com.denguesense.model.RegionalDailyAggregateEntity;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

public record AggregateResponse(
        Long id,
        String region,
        LocalDate aggregateDate,
        Integer totalCases,
        Integer totalDeaths,
        Integer eventCount,
        BigDecimal avgCases,
        Integer maxCases,
        Instant lastUpdatedAt
) {
    public static AggregateResponse from(RegionalDailyAggregateEntity entity) {
        return new AggregateResponse(
                entity.getId(),
                entity.getRegion(),
                entity.getAggregateDate(),
                entity.getTotalCases(),
                entity.getTotalDeaths(),
                entity.getEventCount(),
                entity.getAvgCases(),
                entity.getMaxCases(),
                entity.getLastUpdatedAt()
        );
    }
}
