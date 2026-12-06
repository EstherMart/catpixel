from compactador.io_utils.bitio import BitReader, BitWriter

def zigzag(e: int) -> int:
    return (e << 1) if e >= 0 else ((-e << 1) - 1)

def unzigzag(n: int) -> int:
    return (n >> 1) if (n & 1) == 0 else -((n + 1) >> 1)

def escolher_k(valores):
    return min(
        range(9),
        key=lambda k: sum(
            (n >> k) + 1 + k
            for n in valores
        )
    )

def rice_encode(w: BitWriter, n: int, k: int) -> None:
    m = 2 ** k
    q, resto = divmod(n, m)

    # Quociente em unário: q uns seguidos de zero.
    w.write_bits((1 << q) - 1, q)
    w.write_bits(0, 1)

    # Resto em binário, utilizando k bits.
    w.write_bits(resto, k)

def rice_decode(r: BitReader, k: int) -> int:
    q = 0

    while r.read_bit() == 1:
        q += 1

    resto = r.read_bits(k)

    return q * (2 ** k) + resto