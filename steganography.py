
# steganography.py
from PIL import Image

DELIMITER = chr(30)  # end-of-message marker (non-printable but safe)

def encode_message(image_path, message, output_path="secret_alert.png"):
    """
    Encodes `message` into image at image_path and writes output_path (PNG).
    Uses LSB on R,G,B channels in order.
    """
    img = Image.open(image_path)
    img = img.convert("RGB")
    width, height = img.size
    max_capacity = width * height * 3 // 8  # in bytes

    full_message = message + DELIMITER
    if len(full_message) > max_capacity:
        raise ValueError(f"Message too long for image. Capacity {max_capacity} bytes, need {len(full_message)}.")

    # build bit string
    bits = ''.join(format(ord(c), '08b') for c in full_message)
    pixels = list(img.getdata())
    new_pixels = []
    bit_idx = 0
    for px in pixels:
        r, g, b = px
        if bit_idx < len(bits):
            r = (r & ~1) | int(bits[bit_idx]); bit_idx += 1
        if bit_idx < len(bits):
            g = (g & ~1) | int(bits[bit_idx]); bit_idx += 1
        if bit_idx < len(bits):
            b = (b & ~1) | int(bits[bit_idx]); bit_idx += 1
        new_pixels.append((r, g, b))
    # append remaining pixels unchanged
    if len(new_pixels) < len(pixels):
        new_pixels.extend(pixels[len(new_pixels):])

    out = Image.new(img.mode, img.size)
    out.putdata(new_pixels)
    out.save(output_path, "PNG")
    print(f"✅ Encoded message into {output_path} (capacity {max_capacity} bytes).")


def decode_message(image_path):
    """
    Reads hidden message from image_path (written by encode_message).
    Returns the decoded string (without delimiter).
    """
    img = Image.open(image_path)
    img = img.convert("RGB")
    pixels = list(img.getdata())
    bits = []
    for r, g, b in pixels:
        bits.append(str(r & 1))
        bits.append(str(g & 1))
        bits.append(str(b & 1))

    # group into bytes
    bytes_list = [''.join(bits[i:i+8]) for i in range(0, len(bits), 8)]
    chars = []
    for byte in bytes_list:
        try:
            ch = chr(int(byte, 2))
        except ValueError:
            break
        chars.append(ch)
        if ch == DELIMITER:
            break
    message = ''.join(chars).rstrip(DELIMITER)
    return message