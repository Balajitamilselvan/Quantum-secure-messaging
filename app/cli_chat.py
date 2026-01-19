# app/cli_chat.py

import struct
from crypto.aead import encrypt_message, decrypt_message


def send_secure_message(sock, key: bytes, message: str):
    nonce, ciphertext = encrypt_message(
        key,
        message.encode(),
        b"QSM-CLI"
    )

    payload = nonce + ciphertext
    sock.sendall(struct.pack("!I", len(payload)) + payload)


def recv_exact(sock, n: int) -> bytes:
    data = b""
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Connection closed")
        data += chunk
    return data


def receive_secure_message(sock, key: bytes) -> str:
    length = struct.unpack("!I", recv_exact(sock, 4))[0]
    payload = recv_exact(sock, length)

    nonce = payload[:12]
    ciphertext = payload[12:]

    plaintext = decrypt_message(
        key,
        nonce,
        ciphertext,
        b"QSM-CLI"
    )
    return plaintext.decode()
