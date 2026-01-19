# qkd/qber.py

from typing import List


def compute_qber(alice_bits: List[int], bob_bits: List[int]) -> float:
    """
    Compute Quantum Bit Error Rate (QBER)
    """
    if len(alice_bits) != len(bob_bits):
        raise ValueError("Bit strings must have the same length")

    if len(alice_bits) == 0:
        raise ValueError("Cannot compute QBER on empty key")

    errors = sum(1 for a, b in zip(alice_bits, bob_bits) if a != b)
    qber = errors / len(alice_bits)

    return qber
