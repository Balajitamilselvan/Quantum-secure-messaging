# qkd/eve.py

import random
from typing import List, Tuple

BASES = ["+", "x"]


def eve_intercept_resend(
    alice_bits: List[int],
    alice_bases: List[str],
) -> Tuple[List[int], List[str]]:
    """
    Eve performs intercept-resend attack:
    - Intercepts Alice's qubits
    - Measures in random bases
    - Resends measured bits with Eve's bases
    """

    eve_bits = []
    eve_bases = []

    for bit, basis in zip(alice_bits, alice_bases):
        eve_basis = random.choice(BASES)

        # Eve measures
        if eve_basis == basis:
            measured_bit = bit
        else:
            measured_bit = random.randint(0, 1)

        eve_bits.append(measured_bit)
        eve_bases.append(eve_basis)

    return eve_bits, eve_bases
