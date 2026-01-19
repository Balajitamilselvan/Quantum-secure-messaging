# app/bob_server.py

import socket

from app.handshake import send_msg, recv_msg
from app.cli_chat import send_secure_message, receive_secure_message

from crypto.key_manager import generate_pqc_shared_secret, derive_hybrid_key

from qkd.bb84 import alice_prepare_qubits
from qkd.channel import generate_bob_bases, measure_qubits
from qkd.sifting import sift_keys
from qkd.qber import compute_qber
from reconciliation.cascade import reconcile_keys
from privacy.hash_amplifier import privacy_amplification
from detection.decision_engine import decide_intrusion
from config import settings
from metrics.stats import metrics


def run_qkd():
    n = settings.DEFAULT_QUBIT_COUNT
    alice_bits, alice_bases = alice_prepare_qubits(n)
    bob_bases = generate_bob_bases(n)
    bob_bits = measure_qubits(
        alice_bits, 
        alice_bases, 
        bob_bases, 
        distance_km=settings.SIMULATION_DISTANCE_KM,
        attenuation_db=settings.ATTENUATION_DB_PER_KM
    )

    sifted_a, sifted_b, _ = sift_keys(
        alice_bits, alice_bases, bob_bits, bob_bases
    )

    qber = compute_qber(sifted_a, sifted_b)
    decision = decide_intrusion(qber)

    print("[Bob] QBER:", qber)
    print("[Bob] Security:", decision.status.value)

    metrics.log_session(
        qubit_count=n,
        sifted_len=len(sifted_a),
        final_key_length=0 if decision.status.value != "SAFE" else len(sifted_a) // 2, # approx
        qber=qber,
        status=decision.status.value
    )

    if decision.status.value != "SAFE":
        raise RuntimeError("Insecure channel")

    corrected, _ = reconcile_keys(sifted_a, sifted_b)
    return privacy_amplification(corrected)


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((settings.HOST, settings.PORT))
    server.listen(1)

    print("[Bob] Waiting for Alice...")
    conn, _ = server.accept()
    print("[Bob] Connected")

    # ---- HANDSHAKE ----
    send_msg(conn, b"HELLO")
    assert recv_msg(conn) == b"HELLO_ACK"

    send_msg(conn, b"QKD_READY")

    qkd_key = run_qkd()
    send_msg(conn, qkd_key)        # 🔑 SEND QKD KEY

    pqc_key = generate_pqc_shared_secret()
    send_msg(conn, pqc_key)

    assert recv_msg(conn) == b"PQC_ACK"

    session_key = derive_hybrid_key(qkd_key, pqc_key)

    print("[Bob] Secure channel established")

    # ---- SECURE CHAT ----
    while True:
        msg = receive_secure_message(conn, session_key)
        print("[Alice]:", msg)

        reply = input("[Bob]: ")
        send_secure_message(conn, session_key, reply)


if __name__ == "__main__":
    main()
