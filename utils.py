import base64

def b64encode(data: bytes) -> str:
    return base64.b64encode(data).decode('ascii')

def b64decode(s: str) -> bytes:
    return base64.b64decode(s.encode('ascii'))

def read_file_bytes(path: str) -> bytes:
    with open(path, 'rb') as f:
        return f.read()

def write_file_bytes(path: str, data: bytes):
    with open(path, 'wb') as f:
        f.write(data)
