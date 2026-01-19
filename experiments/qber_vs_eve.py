import numpy as np
import random

from qkd.bb84 import alice_prepare_qubits
from qkd.channel import generate_bob_bases, measure_qubits
from qkd.sifting import sift_keys
from qkd.qber import compute_qber
from qkd.eve import eve_intercept_resend

EVE_RATES = [0.0, 0.1, 0.25, 0.5, 1.0]
N = 500
TRIALS = 50

results = {}

for p in EVE_RATES:
    qbers = []

    for _ in range(TRIALS):
        alice_bits, alice_bases = alice_prepare_qubits(N)

        # ---- PARTIAL EVE SIMULATION ----
        eve_bits = alice_bits.copy()
        eve_bases = alice_bases.copy()

        for i in range(N):
            if random.random() < p:
                # Eve intercepts only this qubit
                intercepted_bits, intercepted_bases = eve_intercept_resend(
                    [alice_bits[i]], [alice_bases[i]]
                )
                eve_bits[i] = intercepted_bits[0]
                eve_bases[i] = intercepted_bases[0]

        bob_bases = generate_bob_bases(N)
        bob_bits = measure_qubits(eve_bits, eve_bases, bob_bases)

        a_sift, b_sift, _ = sift_keys(
            alice_bits, alice_bases, bob_bits, bob_bases
        )

        if len(a_sift) > 0:
            qbers.append(compute_qber(a_sift, b_sift))

    results[p] = np.mean(qbers)

for p, q in results.items():
    print(f"Eve rate {p:.2f} → Avg QBER {q:.3f}")
