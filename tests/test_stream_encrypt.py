import os
from user_encrypt_stream import encrypt_stream
from admin_decrypt_stream import decrypt_stream
from generate_keys import generate_rsa_keypair, serialize_private, serialize_public
import tempfile

def test_roundtrip(tmp_path):
    # create tiny test data
    data = b'hello world' * 1000
    infile = tmp_path / 'in.bin'
    infile.write_bytes(data)
    # generate keys
    priv, pub = generate_rsa_keypair(bits=2048)
    pub_pem = serialize_public(pub)
    priv_pem = serialize_private(priv, password=None)
    keydir = tmp_path / 'keys'
    keydir.mkdir()
    pubf = keydir / 'public.pem'
    privf = keydir / 'private.pem'
    pubf.write_bytes(pub_pem)
    privf.write_bytes(priv_pem)
    out_enc = str(infile) + '.enc'
    encrypt_stream(str(pubf), str(infile), out_enc, chunk_size=1024)
    # decrypt
    decrypt_out = out_enc + '.dec'
    decrypt_stream(str(privf), out_enc, out_enc + '.key', decrypt_out)
    assert open(decrypt_out, 'rb').read() == data
