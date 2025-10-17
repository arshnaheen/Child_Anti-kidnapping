
from email_alert import send_email_alert
import cv2


def analyze_video(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Error: Could not open video file.")
        return "Error: Could not open video file."

    # Background subtractor for stable detection
    fgbg = cv2.createBackgroundSubtractorMOG2(history=100, varThreshold=50)
    
    movement_detected = False
    alert_sent = False
    consecutive_motion_frames = 0  # Counts how many frames had real movement

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        fgmask = fgbg.apply(frame)

        # Clean up the mask to remove small flickers
        fgmask = cv2.GaussianBlur(fgmask, (5, 5), 0)
        _, thresh = cv2.threshold(fgmask, 200, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        large_movement = False
        for contour in contours:
            if cv2.contourArea(contour) > 8000:
                large_movement = True
                break

        if large_movement:
            consecutive_motion_frames += 1
        else:
            consecutive_motion_frames = 0

        # Trigger alert only if movement persists for 10 consecutive frames
        if consecutive_motion_frames > 10:
            movement_detected = True
            if not alert_sent:
                # ✅ This will encode the secret message and send email
                send_email_alert()
                alert_sent = True
                print("⚠️ Suspicious movement detected and alert sent.")
            break  # stop analyzing further frames

    cap.release()

    if movement_detected:
        return "Suspicious movement detected and email alert sent."
    else:
        print("✅ No significant movement detected in the video.")
        return "No suspicious activity detected."