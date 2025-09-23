# user_encrypt_stream.py
# Streaming encryption: read input in chunks, encrypt each chunk with AES-GCM using unique nonce derived
import argparse, os, secrets, struct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from utils import write_file_bytes, read_file_bytes

CHUNK_SIZE_DEFAULT = 4 * 1024 * 1024  # 4MB

def load_public_key(path):
    with open(path, 'rb') as f:
        return serialization.load_pem_public_key(f.read())

def encrypt_stream(public_key_path, infile, outfile, chunk_size=CHUNK_SIZE_DEFAULT):
    public_key = load_public_key(public_key_path)
    aes_key = secrets.token_bytes(32)
    aesgcm = AESGCM(aes_key)
    base_nonce = secrets.token_bytes(12)  # 12 bytes base
    counter = 0
    with open(infile, 'rb') as inf, open(outfile, 'wb') as outf:
        # write base_nonce first
        outf.write(base_nonce)
        while True:
            chunk = inf.read(chunk_size)
            if not chunk:
                break
            # nonce = base_nonce XOR counter in last 4 bytes
            counter_bytes = counter.to_bytes(4, 'big')
            nonce = base_nonce[:8] + counter_bytes
            ct = aesgcm.encrypt(nonce, chunk, None)
            outf.write(struct.pack('>I', len(ct)))
            outf.write(ct)
            counter += 1
    # encrypt AES key with admin public key
    encrypted_key = public_key.encrypt(
        aes_key,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )
    with open(outfile + '.key', 'wb') as kf:
        kf.write(encrypted_key)
    print(f'Wrote {outfile} and key {outfile}.key')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Stream-encrypt a large file for Admin.')
    parser.add_argument('--public-key', required=True)
    parser.add_argument('--in', dest='infile', required=True)
    parser.add_argument('--out', dest='outfile', required=True)
    parser.add_argument('--chunk-size', type=int, default=CHUNK_SIZE_DEFAULT, help='Chunk size in bytes (default 4MB)')
    args = parser.parse_args()
    encrypt_stream(args.public_key, args.infile, args.outfile, args.chunk_size)
