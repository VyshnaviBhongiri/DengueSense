package com.denguesense.dto;

import java.time.Instant;
import java.util.Map;

public record StatusResponse(
        String service,
        String status,
        String version,
        Instant timestamp,
        Map<String, Object> components
) {
}
