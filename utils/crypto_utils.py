import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 32-byte key from password and salt using Argon2id."""
    kdf = Argon2id(
        salt=salt,
        length=32,
        iterations=2,      # time_cost
        lanes=2,           # parallelism
        memory_cost=2**16  # 64 MiB
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

def encrypt_with_password(data: bytes, password: str) -> bytes:
    """Encrypt data with password, return salt + ciphertext"""
    salt = os.urandom(16)
    key = derive_key(password, salt)
    fernet = Fernet(key)
    encrypted = fernet.encrypt(data)
    return salt + encrypted

def decrypt_with_password(blob: bytes, password: str) -> bytes:
    """Decrypt blob (salt + ciphertext) with password"""
    if len(blob) < 17:
        raise ValueError("No valid encrypted data found.")
    salt = blob[:16]
    ciphertext = blob[16:]
    key = derive_key(password, salt)
    fernet = Fernet(key)
    return fernet.decrypt(ciphertext)