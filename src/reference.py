"""Independent classical oracles using population count, polynomial division or positions."""
from .channel_model import bits


def crc_remainder(value):
    divisor = 0b1011
    while value.bit_length() >= divisor.bit_length():
        value ^= divisor << (value.bit_length() - divisor.bit_length())
    return value


def syndrome(name, packet):
    bits(packet)
    data = packet[:4]
    if name == "parity":
        return str(packet.count("1") % 2)
    if name == "crc3":
        bits(packet, 7)
        return format(crc_remainder(int(packet, 2)), "03b")
    if name == "hamming74":
        bits(packet, 7)
        columns = (3, 5, 6, 7, 1, 2, 4)
        address = 0
        for digit, column in zip(packet, columns, strict=True):
            if digit == "1":
                address ^= column
        return format(address, "03b")[::-1]
    if name != "grid2x2":
        raise ValueError("unknown code")
    bits(packet, 8)
    groups = [data[:2], data[2:], data[::2], data[1::2]]
    return "".join(str((group + check).count("1") % 2)
                   for group, check in zip(groups, packet[4:], strict=True))


def encode(name, data):
    bits(data)
    widths = {"parity": 1, "crc3": 3, "hamming74": 3, "grid2x2": 4}
    zeros = "0" * widths[name]
    return data + syndrome(name, data + zeros)


def expected(name, data, mask):
    tx = encode(name, data)
    rx = "".join(str(int(a != b)) for a, b in zip(tx, bits(mask, len(tx)), strict=True))
    return tx, rx, syndrome(name, rx)
