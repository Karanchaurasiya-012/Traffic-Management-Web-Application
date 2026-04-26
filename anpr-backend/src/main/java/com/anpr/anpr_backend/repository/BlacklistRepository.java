package com.anpr.anpr_backend.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.anpr.anpr_backend.model.BlacklistedVehicle;

import java.util.Optional;

@Repository
public interface BlacklistRepository extends JpaRepository<BlacklistedVehicle, Long> {
    
    // Yeh custom function hai!
    // Spring Boot apne aap samajh jayega ki number plate se database mein gaadi dhoondhni hai
    Optional<BlacklistedVehicle> findByNumberPlate(String numberPlate);
}
