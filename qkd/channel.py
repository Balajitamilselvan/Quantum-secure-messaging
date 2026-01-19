# qkd/channel.py

import random
from typing import List, Tuple

BASES = ["+", "x"]


def generate_bob_bases(n: int) -> List[str]:
    return [random.choice(BASES) for _ in range(n)]


def measure_qubits(
    bits: List[int],
    sender_bases: List[str],
    bob_bases: List[str],
    distance_km: float = 0.0,
    attenuation_db: float = 0.2
) -> List[int]:
    """
    Bob measures incoming qubits (from Alice or Eve).
    
    [NOISE MODELING NOTE]:
    This simulation uses a "Baseline Channel Model" focusing on:
    - Distance-based attenuation (Beer-Lambert law)
    - Random Dark Counts (Uniform distribution)
    
    Future "High-Fidelity" iterations will include time-dependent noise factors:
    - Thermal drift
    - Polarization Mode Dispersion (PMD)
    - Hardware imperfections (Source/Detector jitter)
    """

    if not (len(bits) == len(sender_bases) == len(bob_bases)):
        raise ValueError("Input lengths must match")

    bob_bits = []

    # Calculate transmission probability
    # loss (dB) = attenuation * distance
    # transmission = 10 ^ (-loss / 10)
    loss_db = attenuation_db * distance_km
    transmission_prob = 10 ** (-loss_db / 10)

    for bit, s_basis, b_basis in zip(bits, sender_bases, bob_bases):
        # Simulate photon loss
        if random.random() > transmission_prob:
            # Photon lost! Bob measures random noise (dark count) or nothing
            # For simplicity, we assume random noise bit (50/50) if lost/dark count
            # This effectively increases QBER
            bob_bits.append(random.randint(0, 1)) 
            continue

        if s_basis == b_basis:
            bob_bits.append(bit)
        else:
            bob_bits.append(random.randint(0, 1))

    return bob_bits
