import random

from qkd.bb84 import alice_prepare_qubits
from qkd.channel import generate_bob_bases, measure_qubits
from qkd.sifting import sift_keys
from qkd.qber import compute_qber
from qkd.eve import eve_intercept_resend
from detection.decision_engine import decide_intrusion

EVE_RATES = [0.0, 0.1, 0.25, 0.5, 1.0]
N = 500
TRIALS = 100

for p in EVE_RATES:
    detections = 0

    for _ in range(TRIALS):
        alice_bits, alice_bases = alice_prepare_qubits(N)

        eve_bits = alice_bits.copy()
        eve_bases = alice_bases.copy()

        for i in range(N):
            if random.random() < p:
                ib, ibase = eve_intercept_resend(
                    [alice_bits[i]], [alice_bases[i]]
                )
                eve_bits[i] = ib[0]
                eve_bases[i] = ibase[0]

        bob_bases = generate_bob_bases(N)
        bob_bits = measure_qubits(eve_bits, eve_bases, bob_bases)

        a_sift, b_sift, _ = sift_keys(
            alice_bits, alice_bases, bob_bits, bob_bases
        )

        if len(a_sift) == 0:
            continue

        qber = compute_qber(a_sift, b_sift)
        decision = decide_intrusion(qber)

        if decision.status.value == "UNDER_ATTACK":
            detections += 1

    print(
        f"Eve rate {p:.2f} → Detection Probability "
        f"{detections / TRIALS:.2f}"
    )
