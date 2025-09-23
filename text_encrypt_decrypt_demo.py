# text_encrypt_decrypt_demo.py
from crypto_utils import encrypt_text, decrypt_text

def main():
    print("===== Text Encryption & Decryption Demo =====")
    
    # Ask user for input
    msg = input("Enter the text you want to encrypt: ")

    # Encrypt
    encrypted = encrypt_text(msg)
    print("\n🔒 Encrypted (gibberish bytes):")
    print(encrypted)
    print("Type:", type(encrypted))

    # Decrypt
    decrypted = decrypt_text(encrypted)
    print("\n🔓 Decrypted (readable text):")
    print(decrypted)
    print("Type:", type(decrypted))

    # Check if it matches original
    if decrypted == msg:
        print("\n✅ Decryption successful, text matches original!")
    else:
        print("\n❌ Decryption failed!")

if __name__ == "__main__":
    main()
