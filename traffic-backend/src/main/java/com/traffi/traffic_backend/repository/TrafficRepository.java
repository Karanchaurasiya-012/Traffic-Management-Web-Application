package com.traffi.traffic_backend.repository;


import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.traffi.traffic_backend.model.TrafficData;

@Repository
public interface TrafficRepository extends JpaRepository<TrafficData, Long> {

}
