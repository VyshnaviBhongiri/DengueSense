package com.denguesense.repository;

import com.denguesense.model.RegionalDailyAggregateEntity;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@Repository
public interface RegionalDailyAggregateRepository extends JpaRepository<RegionalDailyAggregateEntity, Long> {

    Optional<RegionalDailyAggregateEntity> findByRegionAndAggregateDate(String region, LocalDate date);

    Page<RegionalDailyAggregateEntity> findByRegionIgnoreCase(String region, Pageable pageable);

    Page<RegionalDailyAggregateEntity> findByAggregateDateBetween(
            LocalDate from, LocalDate to, Pageable pageable);

    Page<RegionalDailyAggregateEntity> findByRegionIgnoreCaseAndAggregateDateBetween(
            String region, LocalDate from, LocalDate to, Pageable pageable);

    @Query("SELECT a FROM RegionalDailyAggregateEntity a ORDER BY a.aggregateDate DESC, a.region")
    Page<RegionalDailyAggregateEntity> findAllOrdered(Pageable pageable);

    List<RegionalDailyAggregateEntity> findByAggregateDate(LocalDate date);
}
