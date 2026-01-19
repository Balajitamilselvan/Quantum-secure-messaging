# reconciliation/cascade.py

from typing import List, Tuple


def parity(bits: List[int]) -> int:
    """
    Compute parity (XOR of all bits)
    """
    return sum(bits) % 2


def reconcile_keys(
    alice_bits: List[int],
    bob_bits: List[int],
    block_size: int = 4
) -> Tuple[List[int], int]:
    """
    Simplified Cascade-style reconciliation.

    Returns:
    - corrected_bob_bits
    - leaked_bits (information revealed during reconciliation)
    """

    if len(alice_bits) != len(bob_bits):
        raise ValueError("Keys must be the same length")

    corrected = bob_bits.copy()
    leaked_bits = 0

    n = len(alice_bits)

    for start in range(0, n, block_size):
        end = min(start + block_size, n)

        alice_block = alice_bits[start:end]
        bob_block = corrected[start:end]

        # Public parity comparison
        leaked_bits += 1

        if parity(alice_block) != parity(bob_block):
            # Error exists in this block
            for i in range(start, end):
                leaked_bits += 1
                if corrected[i] != alice_bits[i]:
                    corrected[i] = alice_bits[i]
                    break

    return corrected, leaked_bits
