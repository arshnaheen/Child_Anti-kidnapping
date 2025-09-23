import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEY_FILE = "secret.key"

def generate_key():
    key = AESGCM.generate_key(bit_length=256)
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    return key

def load_key():
    if not os.path.exists(KEY_FILE):
        return generate_key()
    with open(KEY_FILE, "rb") as f:
        return f.read()

# 🔹 Encrypt text
def encrypt_text(plaintext: str) -> bytes:
    key = load_key()
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # unique random nonce
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return nonce + ciphertext  # prepend nonce for decryption

# 🔹 Decrypt text
def decrypt_text(ciphertext: bytes) -> str:
    key = load_key()
    aesgcm = AESGCM(key)
    nonce, ct = ciphertext[:12], ciphertext[12:]
    plaintext = aesgcm.decrypt(nonce, ct, None)
    return plaintext.decode()
