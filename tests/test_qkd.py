import unittest
from qkd.bb84 import alice_prepare_qubits
from qkd.channel import generate_bob_bases, measure_qubits
from qkd.sifting import sift_keys
from qkd.qber import compute_qber

class TestQKD(unittest.TestCase):

    def test_bb84_flow(self):
        n = 100
        alice_bits, alice_bases = alice_prepare_qubits(n)
        
        self.assertEqual(len(alice_bits), n)
        self.assertEqual(len(alice_bases), n)
        
        bob_bases = generate_bob_bases(n)
        bob_bits = measure_qubits(alice_bits, alice_bases, bob_bases, distance_km=0)
        
        self.assertEqual(len(bob_bits), n)
        
        sifted_a, sifted_b, _ = sift_keys(alice_bits, alice_bases, bob_bits, bob_bases)
        
        # Sifted keys should be identical with 0 distance (no noise/eve)
        # Note: In our simulation with attenuation=0, there is no noise unless 'eve' is added manually
        # implementation of measure_qubits adds noise if distance > 0
        
        self.assertEqual(sifted_a, sifted_b)
        
        qber = compute_qber(sifted_a, sifted_b)
        self.assertEqual(qber, 0.0)

    def test_attenuation(self):
        # High distance should probably cause packet loss -> higher effective noise if we assumed lost=random
        # Actually our implementation: lost photon = random bit. 
        # So QBER should be approx 0.5 for lost photons.
        
        n = 1000
        alice_bits, alice_bases = alice_prepare_qubits(n)
        bob_bases = alice_bases.copy() # Match bases perfectly to isolate attenuation effect
        
        # very long distance -> almost all lost -> random bits
        bob_bits = measure_qubits(alice_bits, alice_bases, bob_bases, distance_km=1000, attenuation_db=10) # Huge attenuation
        
        sifted_a, sifted_b, _ = sift_keys(alice_bits, alice_bases, bob_bits, bob_bases)
        
        qber = compute_qber(sifted_a, sifted_b)
        # Should be close to 0.5
        self.assertTrue(0.4 < qber < 0.6, f"QBER {qber} should be around 0.5 for high loss")

if __name__ == '__main__':
    unittest.main()
