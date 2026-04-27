package com.traffi.traffic_backend.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import com.traffi.traffic_backend.model.TrafficData;
import com.traffi.traffic_backend.repository.TrafficRepository;

import java.util.Map;

@RestController
public class TestController {

    @Autowired
    private RestTemplate restTemplate;

    @Autowired
    private TrafficRepository trafficRepository;

    @GetMapping("/get-traffic-data")
    public Object getTrafficDataFromPython() {
        
        String pythonApiUrl = "http://localhost:8000/analyze_traffic";
        
        Map<String, Object> response = restTemplate.getForObject(pythonApiUrl, Map.class);
        
        if (response != null) {
            String roadId = (String) response.get("road_id");
            String density = (String) response.get("density");
            int vehicleCount = Integer.parseInt(response.get("vehicle_count").toString());

            TrafficData newData = new TrafficData(roadId, density, vehicleCount);

            trafficRepository.save(newData);
            
            System.out.println("Data Saved to MySQL: Count = " + vehicleCount);
        }

        return response;
    }
}