from fastapi import FastAPI
import cv2
import pytesseract
import os
import re
import pandas as pd
import requests

app = FastAPI()

# --- CONFIGURATION ---
# Dhyan rakhein ki Tesseract aapke PC par is path par installed ho
TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

FRAME_SKIP = 5 # Speed badhane ke liye har 5th frame read karenge
MIN_PLATE_WIDTH = 80
ASPECT_RATIO_RANGE = (2.2, 5.5)

class AdvancedPlateDetector:
    def __init__(self):
        self.digit_map = {'S': '5', 'O': '0', 'T': '1', 'I': '1', 'B': '8', 'Z': '2', 'G': '6', 'A': '4', 'Q': '0', 'D': '0'}
        self.letter_map = {'5': 'S', '0': 'O', '1': 'I', '8': 'B', '2': 'Z', '4': 'A', '6': 'G'}
        self.plate_pattern = re.compile(r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$')
        self.states = r'(AN|AP|AR|AS|BR|CH|CG|DD|DL|GA|GJ|HR|HP|JK|JH|KA|KL|LA|LD|MP|MH|MN|ML|MZ|NL|OD|PY|PB|RJ|SK|TN|TS|TR|UP|UK|WB)'

    def clean_plate_image(self, roi):
        roi = cv2.resize(roi, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC)
        roi = cv2.bilateralFilter(roi, 9, 75, 75)
        thresh1 = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        thresh2 = cv2.adaptiveThreshold(roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        return [thresh1, thresh2]

    def get_ocr_with_confidence(self, img):
        try:
            data = pytesseract.image_to_data(img, config='--psm 7', output_type=pytesseract.Output.DATAFRAME)
            data = data[data.conf != -1]
            if data.empty: return "", 0
            text = "".join(data['text'].astype(str).tolist())
            avg_conf = data['conf'].mean()
            return text, avg_conf
        except:
            return "", 0

    def smart_fix(self, text):
        s = re.sub(r'[^A-Z0-9]', '', str(text).upper())
        match = re.search(self.states + r'[0-9A-Z]+', s)
        if not match: return None
        
        t = match.group(0)
        if len(t) < 7: return None
        
        chars = list(t)
        n = len(chars)

        for i in range(n):
            if i in [0, 1] or (i >= 4 and not chars[i].isdigit() and i < n-4): 
                if chars[i] in self.letter_map: chars[i] = self.letter_map[chars[i]]
            else: 
                if chars[i] in self.digit_map: chars[i] = self.digit_map[chars[i]]
        
        fixed = "".join(chars)
        if self.plate_pattern.match(fixed) or bool(re.match(r'^[A-Z]{2}[0-9]{2}[A-Z]{1}[0-9]{4}$', fixed)):
            return fixed
        return None

    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edged = cv2.Canny(gray, 50, 200)
        contours, _ = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

        frame_results = []
        for c in contours:
            x, y, w, h = cv2.boundingRect(c)
            aspect_ratio = w / float(h)
            
            if ASPECT_RATIO_RANGE[0] < aspect_ratio < ASPECT_RATIO_RANGE[1] and w > MIN_PLATE_WIDTH:
                roi = gray[y:y+h, x:x+w]
                variants = self.clean_plate_image(roi)
                
                best_text = None
                max_conf = -1
                
                for variant in variants:
                    raw_text, conf = self.get_ocr_with_confidence(variant)
                    fixed = self.smart_fix(raw_text)
                    if fixed and conf > max_conf:
                        max_conf = conf
                        best_text = fixed
                
                if best_text:
                    frame_results.append((best_text, max_conf))
        return frame_results


@app.get("/")
def home():
    return {"message": "Advanced ANPR Video Engine Running"}


# YEH HAI NAYI API JO VIDEO PROCESS KAREGI
@app.get("/process-video")
def process_video_endpoint(video_name: str = "my_video.mp4"):
    if not os.path.exists(video_name):
        return {"status": "error", "message": f"{video_name} file nahi mili!"}

    cap = cv2.VideoCapture(video_name)
    detector = AdvancedPlateDetector()
    final_results = {}
    frame_idx = 0
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        
        frame_idx += 1
        if frame_idx % FRAME_SKIP != 0: continue

        detections = detector.process_frame(frame)
        for plate, conf in detections:
            if plate not in final_results:
                final_results[plate] = []
            final_results[plate].append(conf)

    cap.release()

    if not final_results:
        return {"status": "failed", "message": "Koi clear number plate nahi mili video mein."}

    summary = []
    for plate, confs in final_results.items():
        avg_conf = sum(confs) / len(confs)
        frequency = len(confs)
        score = frequency * (avg_conf / 100.0)
        summary.append({'plate': plate, 'freq': frequency, 'conf': avg_conf, 'score': score})

   # ... (Upar ka code same rahega jahan summary sort ho rahi hai)
    summary = sorted(summary, key=lambda x: x['score'], reverse=True)
    best = summary[0]
    detected_plate = best['plate']

    # --- NAYA LOGIC: Police DB se Check Karna ---
    police_status = None
    try:
        # Spring Boot (Port 8081) ko API call
        police_url = f"http://localhost:8081/api/police/check/{detected_plate}"
        response = requests.get(police_url)
        police_status = response.json() # JSON data nikal liya
    except Exception as e:
        police_status = {"error": "Police DB (Port 8081) se connect nahi ho paya"}

    # Final Jawab bhejo
    return {
        "status": "success",
        "detected_number": detected_plate,
        "confidence": round(best['conf'], 2),
        "police_record": police_status # <-- Yahan DB ka result aayega
    }