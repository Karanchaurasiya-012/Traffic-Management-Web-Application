from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI()

# --- CORS FIX (REACT KO ALLOW KARNE KE LIYE) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- FAST TEST API (No 15-minute delay) ---
@app.get("/process-video")
def process_video_endpoint():
    # Hum AI processing bypass kar rahe hain kyunki PC slow hai
    # Direct database test karenge
    detected_plate = "KA02MM9091" 
    
    police_status = None
    try:
        print(f"Checking DB for {detected_plate}...")
        police_url = f"http://localhost:8081/api/police/check/{detected_plate}"
        response = requests.get(police_url)
        police_status = response.json()
    except Exception as e:
        police_status = {"error": "Police DB (Port 8081) se connect nahi ho paya"}

    return {
        "status": "success",
        "detected_number": detected_plate,
        "confidence": 99.99,
        "police_record": police_status
    }