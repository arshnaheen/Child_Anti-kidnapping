
from flask import Flask, render_template, request
import os
from crypto_utils import encrypt_text_safe
from video_analyzer import analyze_video

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    analysis_result = None
    encrypted_alert = None

    if request.method == "POST":
        video_file = request.files.get("video")

        if video_file:
            video_path = os.path.join(UPLOAD_FOLDER, video_file.filename)
            video_file.save(video_path)

            # Analyze the uploaded video
            analysis_result = analyze_video(video_path)

            # Only encrypt alert if suspicious movement detected
            if "Suspicious" in analysis_result:
                alert_message = "⚠️ Alert: Suspicious movement detected in the uploaded video!"
                encrypted_alert = encrypt_text_safe(alert_message)

    return render_template(
        "index.html",
        analysis_result=analysis_result,
        encrypted_alert=encrypted_alert
    )

if __name__ == "__main__":
    app.run(debug=True)