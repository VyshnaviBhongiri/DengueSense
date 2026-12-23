package com.denguesense.repository;

import com.denguesense.model.DengueEventEntity;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;

@Repository
public interface DengueEventRepository extends JpaRepository<DengueEventEntity, String> {

    Page<DengueEventEntity> findByRegionIgnoreCase(String region, Pageable pageable);

    Page<DengueEventEntity> findByEventDateBetween(LocalDate from, LocalDate to, Pageable pageable);

    Page<DengueEventEntity> findByRegionIgnoreCaseAndEventDateBetween(
            String region, LocalDate from, LocalDate to, Pageable pageable);

    @Query("SELECT DISTINCT e.region FROM DengueEventEntity e ORDER BY e.region")
    List<String> findDistinctRegions();

    @Query("SELECT COALESCE(SUM(e.cases), 0) FROM DengueEventEntity e")
    Long sumTotalCases();

    @Query("SELECT COALESCE(SUM(e.deaths), 0) FROM DengueEventEntity e")
    Long sumTotalDeaths();

    long countByRegionIgnoreCase(String region);
}
