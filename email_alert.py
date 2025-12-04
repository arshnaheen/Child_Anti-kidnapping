import smtplib
from email.message import EmailMessage
from steganography import encode_message
from crypto_utils import encrypt_text
import base64
import cv2

SENDER_EMAIL = 'arshinaheen@gmail.com'
APP_PASSWORD = 'avevjsxbydxrhbol'
RECEIVER_EMAIL = 'arshi.cse.rymec@gmail.com'

DEFAULT_MESSAGE = "⚠️ Safety Notice: An unusual activity pattern was identified. Kindly check on the child as soon as possible."

def send_email_alert(frame=None, message_text=None):

    if message_text is None:
        message_text = DEFAULT_MESSAGE

    try:
        # Encrypt message
        encrypted = encrypt_text(message_text)
        encrypted_b64 = base64.b64encode(encrypted).decode()

        # Save suspicious frame as temporary image
        if frame is not None:
            alert_image_path = "suspicious_frame.png"
            cv2.imwrite(alert_image_path, frame)
        else:
            alert_image_path = "base_image.png"

        # Hide secret text INSIDE this suspicious frame
        secret_out = "secret_alert.png"
        encode_message(alert_image_path, encrypted_b64, secret_out)

        # Prepare email
        msg = EmailMessage()
        msg['Subject'] = '🚨 SECRET ALERT — Suspicious Movement'
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL
        msg.set_content("Suspicious movement detected. The secret encoded alert image is attached.")

        with open(secret_out, 'rb') as f:
            msg.add_attachment(f.read(), maintype='image', subtype='png', filename="alert.png")

        # Send
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(SENDER_EMAIL, APP_PASSWORD)
            smtp.send_message(msg)

        print("✅ Email sent with suspicious frame encoded secretly.")

    except Exception as e:
        print("❌ Failed to send email:", e)