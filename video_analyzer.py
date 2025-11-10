from email_alert import send_email_alert
import cv2
import numpy as np
import time

# ---------------------------------------------------------------
# ⚙️ Adjustable parameters
# ---------------------------------------------------------------
ALERT_COOLDOWN = 20              # seconds between alerts
MOTION_THRESHOLD = 25            # sensitivity for motion
MOVEMENT_SPEED_LIMIT = 15        # min speed change to call it suspicious
HUMAN_CONFIDENCE = 0.6           # minimum confidence for human detection
MIN_ABNORMAL_FRAMES = 5          # how many abnormal frames before alert

# Initialize HOG human detector
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# ---------------------------------------------------------------
# 📹 Helper: detect suspicious motion (abnormal movement)
# ---------------------------------------------------------------
def detect_abnormal_movement(prev_frame, curr_frame):
    """Returns True if there’s sudden abnormal movement between two frames."""
    diff = cv2.absdiff(prev_frame, curr_frame)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, MOTION_THRESHOLD, 255, cv2.THRESH_BINARY)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    abnormal = False
    total_area = 0

    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 1000:
            total_area += area

    if total_area > 4000:  # large, fast motion
        abnormal = True

    return abnormal


# ---------------------------------------------------------------
# 📹 Video File Analyzer
# ---------------------------------------------------------------
def analyze_video(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Error: Could not open video file.")
        return "Error: Could not open video file."

    movement_detected = False
    alert_sent = False
    abnormal_frames = 0

    ret, prev_frame = cap.read()
    if not ret:
        print("❌ Could not read first frame.")
        return "Error reading video."

    prev_frame = cv2.resize(prev_frame, (640, 360))

    print("🔍 Analyzing for suspicious (abnormal) human movement...")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.resize(frame, (640, 360))
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Detect humans
        boxes, weights = hog.detectMultiScale(gray, winStride=(8, 8))

        # Check for abnormal speed or motion difference
        abnormal = detect_abnormal_movement(prev_frame, frame)

        if len(boxes) > 0 and abnormal:
            abnormal_frames += 1
            for i, (x, y, w, h) in enumerate(boxes):
                if weights[i] > HUMAN_CONFIDENCE:
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
        else:
            abnormal_frames = 0

        if abnormal_frames >= MIN_ABNORMAL_FRAMES:
            movement_detected = True
            if not alert_sent:
                send_email_alert()
                alert_sent = True
                print("⚠️ Suspicious abnormal human movement detected — alert sent.")
            break

        prev_frame = frame.copy()

    cap.release()

    if movement_detected:
        return "Suspicious abnormal movement detected and email alert sent."
    else:
        print("✅ Normal movement — no suspicious activity.")
        return "No suspicious activity detected."


# ---------------------------------------------------------------
# 🟢 Real-Time Frame Analyzer (for live camera)
# ---------------------------------------------------------------
def analyze_frame(frame):
    """
    Detects suspicious live activity (only when a human is present and motion is abnormal).
    """
    if not hasattr(analyze_frame, "prev_frame"):
        analyze_frame.prev_frame = None
        analyze_frame.last_alert_time = 0
        analyze_frame.abnormal_frames = 0

    resized = cv2.resize(frame, (640, 360))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    # Detect people
    boxes, weights = hog.detectMultiScale(gray, winStride=(8, 8))

    abnormal = False
    if analyze_frame.prev_frame is not None:
        abnormal = detect_abnormal_movement(analyze_frame.prev_frame, resized)

    analyze_frame.prev_frame = resized.copy()

    # Only alert if human + abnormal motion
    if len(boxes) > 0 and abnormal:
        analyze_frame.abnormal_frames += 1
        for i, (x, y, w, h) in enumerate(boxes):
            if weights[i] > HUMAN_CONFIDENCE:
                cv2.rectangle(resized, (x, y), (x + w, y + h), (0, 0, 255), 2)
    else:
        analyze_frame.abnormal_frames = 0

    current_time = time.time()
    if (
        analyze_frame.abnormal_frames >= MIN_ABNORMAL_FRAMES
        and (current_time - analyze_frame.last_alert_time) > ALERT_COOLDOWN
    ):
        send_email_alert()
        analyze_frame.last_alert_time = current_time
        print("⚠️ [LIVE] Abnormal human movement detected — alert sent.")
        return "Suspicious Movement Detected"

    return "Normal"
