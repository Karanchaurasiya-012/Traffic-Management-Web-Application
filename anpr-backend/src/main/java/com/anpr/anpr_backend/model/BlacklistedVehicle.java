package com.anpr.anpr_backend.model;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;

@Entity
public class BlacklistedVehicle {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String numberPlate;
    private String reason; // Example: "Stolen", "Hit and Run"

    // Empty Constructor
    public BlacklistedVehicle() {}

    // Constructor
    public BlacklistedVehicle(String numberPlate, String reason) {
        this.numberPlate = numberPlate;
        this.reason = reason;
    }

    // Getters
    public Long getId() { return id; }
    public String getNumberPlate() { return numberPlate; }
    public String getReason() { return reason; }
}