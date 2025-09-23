from flask import Flask, render_template, request
from crypto_utils import encrypt_text, decrypt_text

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    encrypted_text = None
    decrypted_text = None
    original_text = None

    if request.method == "POST":
        if "encrypt" in request.form:  # User clicked Encrypt
            original_text = request.form.get("message")
            if original_text:
                encrypted_text = encrypt_text(original_text)
        elif "decrypt" in request.form:  # User clicked Decrypt
            encrypted_input = request.form.get("encrypted_message")
            if encrypted_input:
                # Convert string back to bytes (safe way)
                try:
                    encrypted_bytes = eval(encrypted_input)  # ⚠️ simple demo only
                    decrypted_text = decrypt_text(encrypted_bytes)
                except Exception as e:
                    decrypted_text = f"Error: {str(e)}"

    return render_template(
        "index.html",
        encrypted_text=encrypted_text,
        decrypted_text=decrypted_text,
        original_text=original_text
    )

if __name__ == "__main__":
    app.run(debug=True)
