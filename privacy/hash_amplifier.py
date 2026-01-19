# privacy/hash_amplifier.py

import hashlib
from typing import List


def bits_to_bytes(bits: List[int]) -> bytes:
    """
    Convert list of bits to bytes
    """
    bit_string = ''.join(str(bit) for bit in bits)
    return int(bit_string, 2).to_bytes((len(bit_string) + 7) // 8, byteorder='big')


def privacy_amplification(
    reconciled_bits: List[int],
    output_bits: int = 256
) -> bytes:
    """
    Perform privacy amplification using SHA-256 hashing

    Returns:
    - final secret key (bytes)
    """

    if len(reconciled_bits) == 0:
        raise ValueError("Reconciled key cannot be empty")

    if output_bits != 256:
        raise ValueError("Only 256-bit output supported in this implementation")

    key_material = bits_to_bytes(reconciled_bits)
    final_key = hashlib.sha256(key_material).digest()

    return final_key
