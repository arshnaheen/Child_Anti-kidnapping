# decode_alert.py
import os
import sys
import base64
from steganography import decode_message
from crypto_utils import decrypt_text_safe  # make sure this exists in your crypto_utils.py

def prompt_for_path():
    # Prompt until valid file path is provided or user quits
    while True:
        path = input("Enter path to stego image (or 'q' to quit): ").strip()
        if path.lower() in ('q', 'quit', 'exit'):
            print("Exiting.")
            sys.exit(0)
        if os.path.exists(path) and os.path.isfile(path):
            return path
        print("File not found. Please enter a valid path (example: static/images/secret_alert.png).")

def base64_fix_and_decode(s: str):
    # remove whitespace/newlines and fix missing padding
    s_clean = ''.join(s.split())
    missing_padding = (-len(s_clean)) % 4
    if missing_padding:
        s_clean += '=' * missing_padding
    try:
        return base64.b64decode(s_clean)
    except Exception as e:
        raise ValueError(f"Base64 decode failed: {e}")

def main():
    stego_path = prompt_for_path()
    print(f"Reading hidden message from: {stego_path}")
    try:
        hidden = decode_message(stego_path)
    except Exception as e:
        print("❌ Failed to decode message from image:", e)
        sys.exit(1)

    # Debug: show repr of first part (avoid giant output)
    print("DEBUG: raw hidden_message repr (start):", repr(hidden[:200]) + ("..." if len(hidden) > 200 else ""))

    # If it already looks like printable Base64 (A-Za-z0-9+/=), proceed; else still try to fix
    try:
        decoded_bytes = base64_fix_and_decode(hidden)
    except Exception as e:
        print("❌ Base64 decoding failed after padding-fix attempt:", e)
        sys.exit(1)

    # Now decrypt using your crypto util. This function should return str.
    try:
        # If you have decrypt_text_safe that accepts a Base64 string, use it:
        # decrypted = decrypt_text_safe(hidden)
        # If decrypt_text_safe expects the Base64 string, use the line above instead.
        # Here we assume decrypt_text_safe accepts the Base64 text string:
        # (If your decrypt_text_safe expects bytes, call fernet.decrypt(decoded_bytes) instead.)
        decrypted = decrypt_text_safe(hidden)
        # If you used the bytes route replace above with:
        # from crypto_utils import fernet
        # decrypted = fernet.decrypt(decoded_bytes).decode()
        print("\n✅ Decrypted alert message:\n")
        print(decrypted)
    except Exception as e:
        # Fallback: try decrypting from decoded_bytes via fernet if available
        print("❌ Decryption using decrypt_text_safe failed:", e)
        try:
            # optional fallback if your crypto_utils provides 'fernet'
            from crypto_utils import fernet
            try:
                fallback = fernet.decrypt(decoded_bytes).decode()
                print("\n✅ Decrypted (fallback) message:\n")
                print(fallback)
                return
            except Exception as e2:
                print("Fallback decrypt (fernet.decrypt) also failed:", e2)
        except Exception:
            print("Fallback not available (no fernet object in crypto_utils).")
        sys.exit(1)

if __name__ == "__main__":
    main()