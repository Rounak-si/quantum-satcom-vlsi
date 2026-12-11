"""Packet-order masks: the leftmost character acts on wire zero."""
from random import Random


def bits(word, length=None):
    if not isinstance(word, str) or not word or set(word) - {"0", "1"}:
        raise ValueError("expected a nonempty string of binary digits")
    if length is not None and len(word) != length:
        raise ValueError(f"expected {length} bits")
    return word


def mask_at(width, *positions):
    if width < 1 or any(i < 0 or i >= width for i in positions):
        raise ValueError("position outside packet")
    selected = set(positions)
    return "".join("1" if i in selected else "0" for i in range(width))


def burst(width, start, length):
    """Contiguous all-ones burst; general bursts can be supplied as masks."""
    if length < 1:
        raise ValueError("burst must contain at least one bit")
    return mask_at(width, *range(start, start + length))


def independent(width, probability, rng: Random):
    if width < 1 or not 0 <= probability <= 1:
        raise ValueError("invalid channel width or probability")
    return "".join("1" if rng.random() < probability else "0" for _ in range(width))


def apply_mask(circuit, wires, mask):
    for wire, digit in zip(wires, bits(mask, len(wires)), strict=True):
        if digit == "1":
            circuit.x(wire)
