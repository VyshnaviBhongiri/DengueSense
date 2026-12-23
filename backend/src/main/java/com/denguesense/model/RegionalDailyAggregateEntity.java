package com.denguesense.model;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

@Entity
@Table(name = "regional_daily_aggregates")
public class RegionalDailyAggregateEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "region", length = 100, nullable = false)
    private String region;

    @Column(name = "aggregate_date", nullable = false)
    private LocalDate aggregateDate;

    @Column(name = "total_cases", nullable = false)
    private Integer totalCases;

    @Column(name = "total_deaths", nullable = false)
    private Integer totalDeaths;

    @Column(name = "event_count", nullable = false)
    private Integer eventCount;

    @Column(name = "avg_cases", precision = 10, scale = 2)
    private BigDecimal avgCases;

    @Column(name = "max_cases")
    private Integer maxCases;

    @Column(name = "processing_window_start")
    private Instant processingWindowStart;

    @Column(name = "processing_window_end")
    private Instant processingWindowEnd;

    @Column(name = "last_updated_at", nullable = false)
    private Instant lastUpdatedAt;

    public RegionalDailyAggregateEntity() {
    }

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getRegion() {
        return region;
    }

    public void setRegion(String region) {
        this.region = region;
    }

    public LocalDate getAggregateDate() {
        return aggregateDate;
    }

    public void setAggregateDate(LocalDate aggregateDate) {
        this.aggregateDate = aggregateDate;
    }

    public Integer getTotalCases() {
        return totalCases;
    }

    public void setTotalCases(Integer totalCases) {
        this.totalCases = totalCases;
    }

    public Integer getTotalDeaths() {
        return totalDeaths;
    }

    public void setTotalDeaths(Integer totalDeaths) {
        this.totalDeaths = totalDeaths;
    }

    public Integer getEventCount() {
        return eventCount;
    }

    public void setEventCount(Integer eventCount) {
        this.eventCount = eventCount;
    }

    public BigDecimal getAvgCases() {
        return avgCases;
    }

    public void setAvgCases(BigDecimal avgCases) {
        this.avgCases = avgCases;
    }

    public Integer getMaxCases() {
        return maxCases;
    }

    public void setMaxCases(Integer maxCases) {
        this.maxCases = maxCases;
    }

    public Instant getProcessingWindowStart() {
        return processingWindowStart;
    }

    public void setProcessingWindowStart(Instant processingWindowStart) {
        this.processingWindowStart = processingWindowStart;
    }

    public Instant getProcessingWindowEnd() {
        return processingWindowEnd;
    }

    public void setProcessingWindowEnd(Instant processingWindowEnd) {
        this.processingWindowEnd = processingWindowEnd;
    }

    public Instant getLastUpdatedAt() {
        return lastUpdatedAt;
    }

    public void setLastUpdatedAt(Instant lastUpdatedAt) {
        this.lastUpdatedAt = lastUpdatedAt;
    }
}
