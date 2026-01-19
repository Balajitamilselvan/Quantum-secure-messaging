# qkd/sifting.py

from typing import List, Tuple


def sift_keys(
    alice_bits: List[int],
    alice_bases: List[str],
    bob_bits: List[int],
    bob_bases: List[str],
) -> Tuple[List[int], List[int], List[int]]:
    """
    Perform BB84 sifting:
    Keep bits where Alice's and Bob's bases match.

    Returns:
    - sifted_alice_bits
    - sifted_bob_bits
    - matching_indices
    """

    if not (
        len(alice_bits)
        == len(alice_bases)
        == len(bob_bits)
        == len(bob_bases)
    ):
        raise ValueError("All input lists must have the same length")

    sifted_alice = []
    sifted_bob = []
    matching_indices = []

    for i, (a_bit, a_basis, b_bit, b_basis) in enumerate(
        zip(alice_bits, alice_bases, bob_bits, bob_bases)
    ):
        if a_basis == b_basis:
            sifted_alice.append(a_bit)
            sifted_bob.append(b_bit)
            matching_indices.append(i)

    return sifted_alice, sifted_bob, matching_indices