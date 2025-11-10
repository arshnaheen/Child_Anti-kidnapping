# email_alert.py
import smtplib
from email.message import EmailMessage
from steganography import encode_message
from crypto_utils import encrypt_text   # or from crypto_utils if that’s your filename
import base64

SENDER_EMAIL = 'arshinaheen@gmail.com'
APP_PASSWORD = 'avevjsxbydxrhbol'
RECEIVER_EMAIL = 'arshi.cse.rymec@gmail.com'
BASE_IMAGE = 'base_image.png'
SECRET_IMAGE = 'secret_alert.png'

DEFAULT_MESSAGE = "⚠️ Suspicious movement detected with the child ,He or She is not safe ! Please check immediately."

def send_email_alert(message_text=None):
    if message_text is None:
        message_text = DEFAULT_MESSAGE
    try:
        # Encrypt the message first
        encrypted = encrypt_text(message_text)

        # Convert binary token → Base64 text (safe for steganography)
        encrypted_b64 = base64.b64encode(encrypted).decode()

        # Encode into image
        encode_message(BASE_IMAGE, encrypted_b64, SECRET_IMAGE)

        # Prepare and send email as before
        msg = EmailMessage()
        msg['Subject'] = '🚨 SECRET ALERT'
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL
        msg.set_content("A secret alert image is attached. Please decode with the authorized decoder.")

        with open(SECRET_IMAGE, 'rb') as f:
            msg.add_attachment(f.read(), maintype='image', subtype='png', filename=SECRET_IMAGE)

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(SENDER_EMAIL, APP_PASSWORD)
            smtp.send_message(msg)

        print("✅ Email sent with secret image.")

    except Exception as e:
        print("❌ Failed to send email:", e)