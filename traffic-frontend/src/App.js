import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import axios from 'axios';
import L from 'leaflet';
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

function App() {
  const position = [28.6139, 77.2090];
  const zoomLevel = 13;

  const [trafficData, setTrafficData] = useState(null);
  const [stolenAlert, setStolenAlert] = useState(null); // Alert State
  const isAnprRunning = useRef(false);

  useEffect(() => {
    
    // --- PART 1: Live Traffic Data ---
    const fetchTrafficData = async () => {
      try {
        const liveResponse = await axios.get('http://localhost:8080/get-traffic-data');
        setTrafficData(liveResponse.data);
        // Removed /get-history call to prevent 404 crash loops
      } catch (error) {
        console.error('Traffic Data Error:', error.message);
      }
    };

    // --- PART 2: Police ANPR Alert ---
    const fetchAnprData = async () => {
      if (isAnprRunning.current) return; 
      isAnprRunning.current = true; 
      
      try {
        const anprResponse = await axios.get('http://localhost:8001/process-video');
        
        if (anprResponse.data && anprResponse.data.police_record && anprResponse.data.police_record.reason) {
            console.log("Siren State SET ho rahi hai!");
            setStolenAlert(anprResponse.data); // Yahan state set hui
        } else {
            setStolenAlert(null); 
        }
      } catch (error) {
        console.error('ANPR Alert Error:', error.message);
      } finally {
        isAnprRunning.current = false; 
      }
    };

    fetchTrafficData();
    fetchAnprData(); 

    const trafficInterval = setInterval(fetchTrafficData, 5000); 
    const anprInterval = setInterval(fetchAnprData, 7000); 

    return () => {
        clearInterval(trafficInterval);
        clearInterval(anprInterval);
    };

  }, []);

  return (
    <div className="App">
      
      {/* --- DANGER ALERT BANNER --- */}
      {stolenAlert && (
          <div style={{ 
              backgroundColor: 'red', color: 'white', padding: '20px', 
              textAlign: 'center', fontSize: '24px', fontWeight: 'bold',
              textTransform: 'uppercase', borderBottom: '5px solid darkred'
          }}>
              🚨 URGENT POLICE ALERT 🚨 <br/>
              <span style={{ fontSize: '18px', fontWeight: 'normal' }}>
                Blacklisted Vehicle Detected: <b>{stolenAlert.detected_number}</b> <br/>
                Reason: <b>{stolenAlert.police_record.reason}</b>
              </span>
          </div>
      )}
      {/* --------------------------- */}

      <div style={{ height: '100vh' }}> 
         <MapContainer center={position} zoom={zoomLevel} style={{ height: '100%', width: '100%' }}>
            <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <Marker position={position}>
                <Popup>
                     <div style={{ textAlign: 'center' }}>
                        <h3>🚦 Smart Traffic Signal</h3>
                        {trafficData ? (
                          <div>
                            <div style={{
                              height: '50px', width: '50px', borderRadius: '50%', margin: '0 auto 10px auto',
                              backgroundColor: trafficData.density === 'High' ? 'red' : 'green',
                              border: '2px solid black',
                              boxShadow: '0 0 10px rgba(0,0,0,0.5)'
                            }}></div>
                            <p><strong>Status:</strong> {trafficData.density === 'High' ? 'STOP 🛑' : 'GO 🟢'}</p>
                            <p>Vehicle Count: {trafficData.vehicle_count}</p>
                          </div>
                        ) : 'System Starting...'}
                      </div>
                </Popup>
            </Marker>
         </MapContainer>
      </div>

    </div>
  );
}

export default App;