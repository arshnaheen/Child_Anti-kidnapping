import os
import cv2
import time
from flask import Flask, render_template, Response, request
from crypto_utils import encrypt_text_safe
from video_analyzer import analyze_video, analyze_frame  # both functions

app = Flask(__name__)

# Folder setup
UPLOAD_FOLDER = "static/uploads"
ALERT_FOLDER = "static/alerts"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(ALERT_FOLDER, exist_ok=True)

# --- Replace with your actual IP Webcam video URL ---
IP_CAMERA_URL = "http://192.168.1.109:8080/video"  # Back camera stream

# Initialize IP camera
camera = cv2.VideoCapture(IP_CAMERA_URL)


def generate_frames():
    last_alert_time = 0
    alert_cooldown = 10  # seconds
    movement_detected = False

    while True:
        success, frame = camera.read()
        if not success:
            break

        # Resize for smoother streaming
        frame = cv2.resize(frame, (640, 360))

        # --- Motion detection ---
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (7, 7), 0)

        if not hasattr(generate_frames, "prev_frame"):
            generate_frames.prev_frame = blur
            continue

        diff = cv2.absdiff(generate_frames.prev_frame, blur)
        _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        thresh = cv2.dilate(thresh, None, iterations=3)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        motion_found = False
        for contour in contours:
            if cv2.contourArea(contour) > 12000:  # Adjust if too sensitive
                (x, y, w, h) = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                motion_found = True

        generate_frames.prev_frame = blur

        # --- Suspicious activity detection ---
        if motion_found:
            result = analyze_frame(frame)
            if "Suspicious" in result:
                if not movement_detected:
                    movement_detected = True
                    last_alert_time = time.time()

                    # Alert text overlay
                    cv2.putText(frame, "⚠️ Suspicious Movement Detected!", (20, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

                    # Save alert frame
                    alert_img_path = os.path.join(ALERT_FOLDER, f"alert_{int(time.time())}.jpg")
                    cv2.imwrite(alert_img_path, frame)

                    # Encrypt and print alert
                    alert_message = "⚠️ Suspicious movement detected in live camera!"
                    encrypted_alert = encrypt_text_safe(alert_message)
                    print("Encrypted live alert:", encrypted_alert)
        else:
            movement_detected = False

        # Stream frame to web page
        ret, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")


@app.route("/", methods=["GET", "POST"])
def index():
    """
    Home route: handles both manual video upload analysis and live camera stream
    """
    analysis_result = None
    encrypted_alert = None

    if request.method == "POST":
        video_file = request.files.get("video")
        if video_file:
            video_path = os.path.join(UPLOAD_FOLDER, video_file.filename)
            video_file.save(video_path)

            # Analyze uploaded video
            analysis_result = analyze_video(video_path)

            # Encrypt alert if suspicious movement detected
            if "Suspicious" in str(analysis_result):
                alert_message = "⚠️ Alert: Suspicious movement detected in uploaded video!"
                encrypted_alert = encrypt_text_safe(alert_message)

    return render_template("index.html",
                           analysis_result=analysis_result,
                           encrypted_alert=encrypted_alert)


@app.route("/video_feed")
def video_feed():
    """Stream live camera feed with detection"""
    return Response(generate_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")


if __name__ == "__main__":
    app.run(debug=True)
