# crypto/aead.py

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os
from typing import Tuple


def encrypt_message(
    key: bytes,
    plaintext: bytes,
    associated_data: bytes = b""
) -> Tuple[bytes, bytes]:
    """
    Encrypt message using AES-256-GCM

    Returns:
    - nonce
    - ciphertext (includes auth tag)
    """

    if len(key) != 32:
        raise ValueError("Key must be 256 bits (32 bytes)")

    nonce = os.urandom(12)  # 96-bit nonce (recommended for GCM)
    aesgcm = AESGCM(key)

    ciphertext = aesgcm.encrypt(nonce, plaintext, associated_data)

    return nonce, ciphertext


def decrypt_message(
    key: bytes,
    nonce: bytes,
    ciphertext: bytes,
    associated_data: bytes = b""
) -> bytes:
    """
    Decrypt message using AES-256-GCM
    """

    if len(key) != 32:
        raise ValueError("Key must be 256 bits (32 bytes)")

    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, associated_data)

    return plaintext
