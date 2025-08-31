from hashlib import pbkdf2_hmac, sha256

def generate_master_key(password: str, salt: bytes = b'salt', iterations: int = 200_000) -> bytes:
    return pbkdf2_hmac('sha256', password.encode(), salt, iterations, dklen=32)

def split_keys(master: bytes) -> tuple[bytes, bytes]:
    enc_key = sha256(master + b'enc').digest()
    mac_key = sha256(master + b'mac').digest()
    return enc_key, mac_key
