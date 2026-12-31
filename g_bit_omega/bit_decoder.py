def decode(bits: str) -> bytes:
    if type(bits) is not str or set(bits)-{"0","1"} or len(bits)%8:
        raise ValueError("expected whole bytes of strict binary digits")
    return bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
