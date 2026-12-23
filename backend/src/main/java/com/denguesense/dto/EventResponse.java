package com.denguesense.dto;

import com.denguesense.model.DengueEventEntity;

import java.time.Instant;
import java.time.LocalDate;

public record EventResponse(
        String eventId,
        LocalDate eventDate,
        String region,
        Integer cases,
        Integer deaths,
        String source,
        Instant ingestionTimestamp,
        Instant processingTimestamp
) {
    public static EventResponse from(DengueEventEntity entity) {
        return new EventResponse(
                entity.getEventId(),
                entity.getEventDate(),
                entity.getRegion(),
                entity.getCases(),
                entity.getDeaths(),
                entity.getSource(),
                entity.getIngestionTimestamp(),
                entity.getProcessingTimestamp()
        );
    }
}
