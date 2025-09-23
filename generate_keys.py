# generate_keys.py (copied)
import argparse
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import os

def generate_rsa_keypair(bits=4096):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    public_key = private_key.public_key()
    return private_key, public_key

def serialize_private(private_key, password: bytes = None):
    enc = serialization.NoEncryption()
    if password:
        enc = serialization.BestAvailableEncryption(password)
    return private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=enc)

def serialize_public(public_key):
    return public_key.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate RSA keypair (admin).')
    parser.add_argument('--outdir', default='.', help='Output directory for keys')
    parser.add_argument('--bits', type=int, default=4096, help='RSA key size in bits')
    parser.add_argument('--password-protect', action='store_true', help='Protect private key with passphrase (asks interactively)')
    args = parser.parse_args()
    outdir = args.outdir
    os.makedirs(outdir, exist_ok=True)
    password = None
    if args.password_protect:
        import getpass
        pwd = getpass.getpass('Enter passphrase for private key: ')
        if pwd:
            password = pwd.encode('utf-8')
    priv, pub = generate_rsa_keypair(bits=args.bits)
    priv_pem = serialize_private(priv, password=password)
    pub_pem = serialize_public(pub)
    with open(os.path.join(outdir, 'private.pem'), 'wb') as f:
        f.write(priv_pem)
    with open(os.path.join(outdir, 'public.pem'), 'wb') as f:
        f.write(pub_pem)
    print(f'Keys written to {outdir}/private.pem and {outdir}/public.pem')
