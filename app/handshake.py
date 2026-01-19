# app/handshake.py

def send_msg(sock, data: bytes):
    length = len(data).to_bytes(4, "big")
    sock.sendall(length + data)


def recv_msg(sock) -> bytes:
    length_bytes = sock.recv(4)
    if not length_bytes:
        raise ConnectionError("Handshake connection closed")

    length = int.from_bytes(length_bytes, "big")
    data = b""

    while len(data) < length:
        chunk = sock.recv(length - len(data))
        if not chunk:
            raise ConnectionError("Handshake connection closed")
        data += chunk

    return data
