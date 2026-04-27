package com.traffi.traffic_backend.model;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import java.time.LocalDateTime;

@Entity
public class TrafficData {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String roadId;
    private String density;
    private int vehicleCount;
    
    private LocalDateTime timestamp; 

    public TrafficData() {
    }

    public TrafficData(String roadId, String density, int vehicleCount) {
        this.roadId = roadId;
        this.density = density;
        this.vehicleCount = vehicleCount;
        this.timestamp = LocalDateTime.now();
    }

    public Long getId() { return id; }
    public String getRoadId() { return roadId; }
    public String getDensity() { return density; }
    public int getVehicleCount() { return vehicleCount; }
    public LocalDateTime getTimestamp() { return timestamp; }
}
