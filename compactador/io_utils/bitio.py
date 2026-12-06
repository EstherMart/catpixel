class BitWriter:
    def __init__(self):
        self._buf = bytearray()
        self._acc = 0      # bits ainda não gravados (no máximo 7 válidos após cada chamada)
        self._nbits = 0    # quantos bits válidos há no acumulador

    def write_bits(self, value: int, count: int) -> None:
        """Escreve os `count` bits menos significativos de `value` (MSB primeiro)."""
        if count == 0:
            return
        self._acc = (self._acc << count) | (value & ((1 << count) - 1))
        self._nbits += count
        while self._nbits >= 8:
            self._nbits -= 8
            self._buf.append((self._acc >> self._nbits) & 0xFF)
        self._acc &= (1 << self._nbits) - 1

    def getvalue(self) -> bytes:
        """Fecha o fluxo completando o último byte com zeros."""
        out = bytearray(self._buf)
        if self._nbits:
            out.append((self._acc << (8 - self._nbits)) & 0xFF)
        return bytes(out)


class BitReader:
    def __init__(self, data: bytes):
        self._data = data
        self._pos = 0  # posição em bits

    def read_bit(self) -> int:
        byte = self._data[self._pos >> 3]
        bit = (byte >> (7 - (self._pos & 7))) & 1
        self._pos += 1
        return bit

    def read_bits(self, count: int) -> int:
        value = 0
        for _ in range(count):
            value = (value << 1) | self.read_bit()
        return value
