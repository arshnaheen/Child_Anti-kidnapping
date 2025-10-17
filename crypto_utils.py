
from cryptography.fernet import Fernet
import os

KEY_FILE = "secret.key"

def load_key():
    """Load or generate a secret key for encryption."""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            key = f.read()
        try:
            Fernet(key)
        except:
            key = Fernet.generate_key()
            with open(KEY_FILE, "wb") as f:
                f.write(key)
    else:
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    return key

fernet = Fernet(load_key())

def encrypt_text(message: str):
    """Encrypt a text message."""
    token = fernet.encrypt(message.encode())
    return token
import base64

def encrypt_text_safe(message: str):
    """
    Encrypts a text message and makes it safe for steganography (Base64 encoded).
    """
    token = fernet.encrypt(message.encode())     # Encrypt (binary output)
    safe_text = base64.b64encode(token).decode() # Convert to readable text
    return safe_text

import base64

def decrypt_text_safe(encoded_text: str):
    """
    Decodes Base64 string and decrypts. This version auto-fixes Base64 padding (robust).
    """
    # Clean whitespace/newlines just in case
    s = ''.join(encoded_text.split())

    # Fix padding if needed
    missing_padding = (-len(s)) % 4
    if missing_padding:
        s += '=' * missing_padding

    token = base64.b64decode(s)
    decrypted = fernet.decrypt(token).decode()
    return decrypted