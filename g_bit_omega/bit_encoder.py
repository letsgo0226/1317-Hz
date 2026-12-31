"""Explicit MSB-first byte-to-bit encoding, no delimiter or padding."""
def encode(data: bytes) -> str:
    if type(data) is not bytes: raise TypeError("bytes required")
    return "".join(format(b,"08b") for b in data)
