import random
from typing import List, Tuple

BASES = ["+", "x"]

def generate_bits(n: int) -> List[int]:
    if n <= 0:
        raise ValueError("Number of bits must be positive")
    return [random.randint(0, 1) for _ in range(n)]

def generate_bases(n: int) -> List[str]:
    if n <= 0:
        raise ValueError("Number of bases must be positive")
    return [random.choice(BASES) for _ in range(n)]

def alice_prepare_qubits(n: int) -> Tuple[List[int], List[str]]:
    bits = generate_bits(n)
    bases = generate_bases(n)
    return bits, bases

def eve_intercept_resend(bits, bases, attack_prob=0.5):
    eve_bits = []
    eve_bases = []

    for b, base in zip(bits, bases):
        if random.random() < attack_prob:
            eve_base = random.choice(["+", "x"])
            eve_bases.append(eve_base)
            eve_bits.append(b if eve_base == base else random.randint(0,1))
        else:
            eve_bases.append(base)
            eve_bits.append(b)

    return eve_bits, eve_bases
