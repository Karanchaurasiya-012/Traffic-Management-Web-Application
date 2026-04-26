package com.anpr.anpr_backend.controller;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import com.anpr.anpr_backend.model.BlacklistedVehicle;
import com.anpr.anpr_backend.repository.BlacklistRepository;

import java.util.Optional;

@RestController
@RequestMapping("/api/police") // Is API ka base URL
public class AnprController {

    @Autowired
    private BlacklistRepository blacklistRepository;

    // 1. Police is URL par data bhejegi chor gaadi add karne ke liye
    @GetMapping("/add")
    public String addBlacklistedVehicle(@RequestParam String numberPlate, @RequestParam String reason) {
        // Gaadi ke number se space hata do aur Capital kar do
        String cleanNumber = numberPlate.replaceAll("\\s+", "").toUpperCase();
        
        BlacklistedVehicle newVehicle = new BlacklistedVehicle(cleanNumber, reason);
        blacklistRepository.save(newVehicle);
        
        return "SUCCESS: Gaadi " + cleanNumber + " blacklist ho chuki hai!";
    }

    // 2. Hamara React/Python yahan check karega ki gaadi chori ki toh nahi
    @GetMapping("/check/{numberPlate}")
    public Object checkVehicle(@PathVariable String numberPlate) {
        String cleanNumber = numberPlate.replaceAll("\\s+", "").toUpperCase();
        
        // Database mein dhoondho
        Optional<BlacklistedVehicle> vehicle = blacklistRepository.findByNumberPlate(cleanNumber);
        
        if (vehicle.isPresent()) {
            // Agar mil gayi, toh Alert bhej do (Pura object return karega)
            return vehicle.get(); 
        } else {
            // Agar nahi mili, toh Safe hai
            return "{\"status\": \"Safe\", \"message\": \"Yeh gaadi clear hai.\"}";
        }
    }
}
