def previsao(a: int, b: int) -> int:
    """Calcula a média dos vizinhos reconstruídos."""
    return (a + b + 1) // 2 # +1 implementa o arredondamento de impates para cima


def vizinhos(rec, y, x):
    """Retorna os vizinhos reconstruídos do pixel atual."""

    if y == 0 and x == 0:
        return 128, 128

    if y == 0:
        a = rec[0][x - 1]
        return a, a

    if x == 0:
        b = rec[y - 1][0]
        return b, b

    return rec[y][x - 1], rec[y - 1][x]
