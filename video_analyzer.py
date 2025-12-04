from email_alert import send_email_alert
import cv2
import numpy as np
import time

# ---------------------------------------------------------------  
# ⚙️ Adjustable parameters  
# ---------------------------------------------------------------  
ALERT_COOLDOWN = 20             
MOTION_THRESHOLD = 25            
HUMAN_CONFIDENCE = 0.6           
MIN_ABNORMAL_FRAMES = 5          

# Human detector  
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# ---------------------------------------------------------------  
# Detect abnormal movement  
# ---------------------------------------------------------------  
def detect_abnormal_movement(prev_frame, curr_frame):
    diff = cv2.absdiff(prev_frame, curr_frame)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, MOTION_THRESHOLD, 255, cv2.THRESH_BINARY)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    total_area = sum(cv2.contourArea(c) for c in contours if cv2.contourArea(c) > 1000)

    return total_area > 12000  # fast / large motion → suspicious


# ---------------------------------------------------------------  
# 📹 Analyze Video File  
# ---------------------------------------------------------------  
def analyze_video(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return "Error: Could not open video file."

    ret, prev_frame = cap.read()
    if not ret:
        return "Error reading video."

    prev_frame = cv2.resize(prev_frame, (640, 360))
    abnormal_frames = 0
    alert_sent = False
    suspicious_frame = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.resize(frame, (640, 360))
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Detect people
        boxes, weights = hog.detectMultiScale(gray, winStride=(8, 8))

        # Is this an abnormal movement frame?
        abnormal = detect_abnormal_movement(prev_frame, frame)

        if len(boxes) > 0 and abnormal:
            abnormal_frames += 1
            suspicious_frame = frame.copy()  # ← SAVE THIS FRAME
        else:
            abnormal_frames = 0

        # Trigger alert
        if abnormal_frames >= MIN_ABNORMAL_FRAMES and not alert_sent:
            send_email_alert(suspicious_frame)  # ← SEND THIS FRAME
            alert_sent = True
            print("⚠️ Suspicious abnormal human movement detected — alert sent.")
            break

        prev_frame = frame.copy()

    cap.release()
    return "Suspicious movement detected and an email alert was sent." if alert_sent else "No suspicious activity detected."


# ---------------------------------------------------------------  
# 🟢 Live camera analyzer  
# ---------------------------------------------------------------  
def analyze_frame(frame):
    if not hasattr(analyze_frame, "prev_frame"):
        analyze_frame.prev_frame = None
        analyze_frame.last_alert_time = 0
        analyze_frame.abnormal_frames = 0

    resized = cv2.resize(frame, (640, 360))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    # Detect humans
    boxes, weights = hog.detectMultiScale(gray, winStride=(8, 8))

    abnormal = False
    if analyze_frame.prev_frame is not None:
        abnormal = detect_abnormal_movement(analyze_frame.prev_frame, resized)

    analyze_frame.prev_frame = resized.copy()

    if len(boxes) > 0 and abnormal:
        analyze_frame.abnormal_frames += 1
        suspicious_frame = resized.copy()
    else:
        analyze_frame.abnormal_frames = 0
        return "Normal"

    current_time = time.time()

    if (
        analyze_frame.abnormal_frames >= MIN_ABNORMAL_FRAMES
        and current_time - analyze_frame.last_alert_time > ALERT_COOLDOWN
    ):
        send_email_alert(suspicious_frame)  # ← SEND FRAME
        analyze_frame.last_alert_time = current_time
        print("⚠️ [LIVE] Abnormal human movement detected — alert sent.")
        return "Suspicious Movement Detected"

    return "Normal"