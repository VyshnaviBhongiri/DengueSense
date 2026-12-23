package com.denguesense.service;

import com.denguesense.dto.*;
import com.denguesense.model.DengueEventEntity;
import com.denguesense.model.RegionalDailyAggregateEntity;
import com.denguesense.repository.DengueEventRepository;
import com.denguesense.repository.RegionalDailyAggregateRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.LocalDate;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
@Transactional(readOnly = true)
public class SurveillanceService {

    private static final Logger log = LoggerFactory.getLogger(SurveillanceService.class);

    private final DengueEventRepository eventRepository;
    private final RegionalDailyAggregateRepository aggregateRepository;

    public SurveillanceService(
            DengueEventRepository eventRepository,
            RegionalDailyAggregateRepository aggregateRepository) {
        this.eventRepository = eventRepository;
        this.aggregateRepository = aggregateRepository;
    }

    public StatusResponse getStatus() {
        Map<String, Object> components = new HashMap<>();
        try {
            long eventCount = eventRepository.count();
            components.put("database", "UP");
            components.put("eventCount", eventCount);
        } catch (Exception e) {
            log.error("Database health check failed", e);
            components.put("database", "DOWN");
            components.put("error", e.getMessage());
        }

        return new StatusResponse(
                "denguesense-backend",
                "UP",
                "0.1.0-SNAPSHOT",
                Instant.now(),
                components
        );
    }

    public List<String> getRegions() {
        return eventRepository.findDistinctRegions();
    }

    public PageResponse<EventResponse> getEvents(
            String region,
            LocalDate from,
            LocalDate to,
            int page,
            int size) {

        Pageable pageable = PageRequest.of(
                Math.max(page, 0),
                Math.min(Math.max(size, 1), 100),
                Sort.by(Sort.Direction.DESC, "eventDate", "ingestionTimestamp")
        );

        Page<DengueEventEntity> result;

        boolean hasRegion = region != null && !region.isBlank();
        boolean hasDateRange = from != null && to != null;

        if (hasRegion && hasDateRange) {
            result = eventRepository.findByRegionIgnoreCaseAndEventDateBetween(region.trim(), from, to, pageable);
        } else if (hasRegion) {
            result = eventRepository.findByRegionIgnoreCase(region.trim(), pageable);
        } else if (hasDateRange) {
            result = eventRepository.findByEventDateBetween(from, to, pageable);
        } else {
            result = eventRepository.findAll(pageable);
        }

        Page<EventResponse> mapped = result.map(EventResponse::from);
        return PageResponse.from(mapped);
    }

    public PageResponse<AggregateResponse> getAggregates(
            String region,
            LocalDate from,
            LocalDate to,
            int page,
            int size) {

        Pageable pageable = PageRequest.of(
                Math.max(page, 0),
                Math.min(Math.max(size, 1), 100),
                Sort.by(Sort.Direction.DESC, "aggregateDate", "region")
        );

        Page<RegionalDailyAggregateEntity> result;

        boolean hasRegion = region != null && !region.isBlank();
        boolean hasDateRange = from != null && to != null;

        if (hasRegion && hasDateRange) {
            result = aggregateRepository.findByRegionIgnoreCaseAndAggregateDateBetween(
                    region.trim(), from, to, pageable);
        } else if (hasRegion) {
            result = aggregateRepository.findByRegionIgnoreCase(region.trim(), pageable);
        } else if (hasDateRange) {
            result = aggregateRepository.findByAggregateDateBetween(from, to, pageable);
        } else {
            result = aggregateRepository.findAllOrdered(pageable);
        }

        return PageResponse.from(result.map(AggregateResponse::from));
    }

    public MetricsResponse getMetrics() {
        long totalEvents = eventRepository.count();
        long totalCases = eventRepository.sumTotalCases() != null ? eventRepository.sumTotalCases() : 0L;
        long totalDeaths = eventRepository.sumTotalDeaths() != null ? eventRepository.sumTotalDeaths() : 0L;
        long totalAggregates = aggregateRepository.count();
        long distinctRegions = eventRepository.findDistinctRegions().size();

        return new MetricsResponse(totalEvents, totalCases, totalDeaths, totalAggregates, distinctRegions);
    }
}
