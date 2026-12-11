"""Systematic code definitions. Each row lists data wires controlling one check bit."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Code:
    name: str
    width: int
    rows: tuple

    @property
    def checks(self):
        return len(self.rows)

    @property
    def length(self):
        return self.width + self.checks


def parity(width):
    if width < 1:
        raise ValueError("positive data width required")
    return Code("parity", width, (tuple(range(width)),))


CRC3 = Code("crc3", 4, ((0, 1, 2), (1, 2, 3), (0, 1, 3)))
HAMMING = Code("hamming74", 4, ((0, 1, 3), (0, 2, 3), (1, 2, 3)))
GRID = Code("grid2x2", 4, ((0, 1), (2, 3), (0, 2), (1, 3)))
