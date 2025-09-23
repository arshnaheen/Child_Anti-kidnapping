# admin_decrypt_stream.py
import argparse, struct, getpass
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from utils import read_file_bytes, write_file_bytes

def load_private_key(path, password=None):
    with open(path, 'rb') as f:
        return serialization.load_pem_private_key(f.read(), password=password)

def decrypt_stream(private_key_path, encfile, keyfile, outfile, passphrase=None):
    priv = load_private_key(private_key_path, password=passphrase)
    encrypted_key = read_file_bytes(keyfile)
    aes_key = priv.decrypt(
        encrypted_key,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )
    aesgcm = AESGCM(aes_key)
    with open(encfile, 'rb') as inf, open(outfile, 'wb') as outf:
        base_nonce = inf.read(12)
        counter = 0
        while True:
            len_bytes = inf.read(4)
            if not len_bytes:
                break
            (n,) = struct.unpack('>I', len_bytes)
            ct = inf.read(n)
            nonce = base_nonce[:8] + counter.to_bytes(4, 'big')
            pt = aesgcm.decrypt(nonce, ct, None)
            outf.write(pt)
            counter += 1
    print(f'Decrypted to {outfile}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Admin decrypt streaming encrypted file.')
    parser.add_argument('--private-key', required=True)
    parser.add_argument('--enc', required=True)
    parser.add_argument('--keyfile', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--ask-pass', action='store_true')
    args = parser.parse_args()
    pwd = None
    if args.ask_pass:
        p = getpass.getpass('Enter passphrase: ')
        if p:
            pwd = p.encode('utf-8')
    decrypt_stream(args.private_key, args.enc, args.keyfile, args.out, passphrase=pwd)
