# app/alice_client.py

import socket

from app.handshake import send_msg, recv_msg
from app.cli_chat import send_secure_message, receive_secure_message
from config import settings

from crypto.key_manager import derive_hybrid_key

from qkd.bb84 import alice_prepare_qubits
from qkd.channel import generate_bob_bases, measure_qubits
from qkd.sifting import sift_keys
from qkd.qber import compute_qber
from reconciliation.cascade import reconcile_keys
from privacy.hash_amplifier import privacy_amplification
from detection.decision_engine import decide_intrusion


def run_qkd():
    alice_bits, alice_bases = alice_prepare_qubits(300)
    bob_bases = generate_bob_bases(300)
    bob_bits = measure_qubits(alice_bits, alice_bases, bob_bases)

    sifted_a, sifted_b, _ = sift_keys(
        alice_bits, alice_bases, bob_bits, bob_bases
    )

    qber = compute_qber(sifted_a, sifted_b)
    decision = decide_intrusion(qber)

    print("[Alice] QBER:", qber)
    print("[Alice] Security:", decision.status.value)

    if decision.status.value != "SAFE":
        raise RuntimeError("Insecure channel")

    corrected, _ = reconcile_keys(sifted_a, sifted_b)
    return privacy_amplification(corrected)


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((settings.HOST, settings.PORT))

    # ---- HANDSHAKE ----
    assert recv_msg(sock) == b"HELLO"
    send_msg(sock, b"HELLO_ACK")

    assert recv_msg(sock) == b"QKD_READY"

    qkd_key = recv_msg(sock)       # 🔑 RECEIVE QKD KEY

    pqc_key = recv_msg(sock)
    send_msg(sock, b"PQC_ACK")

    session_key = derive_hybrid_key(qkd_key, pqc_key)

    print("[Alice] Secure channel established")

    # ---- SECURE CHAT ----
    while True:
        msg = input("[Alice]: ")
        send_secure_message(sock, session_key, msg)

        reply = receive_secure_message(sock, session_key)
        print("[Bob]:", reply)


if __name__ == "__main__":
    main()
