from fastapi import FastAPI
from ultralytics import YOLO
import cv2
import math

app = FastAPI()

model = YOLO("yolov8n.pt") 

VEHICLE_CLASS_IDS = [2, 3, 5, 7]

VIDEO_FILE_PATH = "traffic_video.mp4"

def get_density(vehicle_count):
    if vehicle_count < 10:
        return "Low"
    elif vehicle_count < 30:
        return "Medium"
    else:
        return "High"

@app.get("/analyze_traffic")
def analyze_traffic_data():

    cap = cv2.VideoCapture(VIDEO_FILE_PATH)

    success, frame = cap.read()

    if not success:
        cap.release()
        return {"error": "Video frame nahi padh paaye."}

    results = model(frame, stream=True)

    vehicle_count = 0

    for r in results:
        boxes = r.boxes
        for box in boxes:
            cls_id = int(box.cls[0])

            if cls_id in VEHICLE_CLASS_IDS:
                vehicle_count += 1

    cap.release()

    density = get_density(vehicle_count)

    real_data = {
        "road_id": "road_001", 
        "density": density,
        "vehicle_count": vehicle_count
    }

    return real_data

@app.get("/")
def read_root():
    return {"Hello": "Asli AI Backend taiyaar hai!"}