from qkd.bb84 import alice_prepare_qubits
from qkd.channel import generate_bob_bases, measure_qubits
from qkd.sifting import sift_keys
from reconciliation.cascade import reconcile_keys
from privacy.hash_amplifier import privacy_amplification

N = 1000

alice_bits, alice_bases = alice_prepare_qubits(N)
bob_bases = generate_bob_bases(N)
bob_bits = measure_qubits(alice_bits, alice_bases, bob_bases)

sifted_a, sifted_b, _ = sift_keys(
    alice_bits, alice_bases, bob_bits, bob_bases
)

corrected, _ = reconcile_keys(sifted_a, sifted_b)
final_key = privacy_amplification(corrected)

print("Raw qubits:         ", N)
print("After sifting:      ", len(sifted_a))
print("After reconciliation:", len(corrected))
print("Final key length:   ", len(final_key) * 8, "bits")
