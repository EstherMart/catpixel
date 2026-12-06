def passo_de(delta: int) -> int:
    return 2 * delta + 1


def quantizar(e: int, delta: int, passo: int) -> int:
    """Erro e -> índice q (arredonda para o múltiplo de `passo` mais próximo)."""
    if e > 0:
        return (e + delta) // passo
    return -((delta - e) // passo)


def reconstruir(p: int, q: int, passo: int) -> int:
    """Inverso: p + q*passo, limitado à faixa válida de pixel [0, 255]."""
    v = p + q * passo
    return 0 if v < 0 else (255 if v > 255 else v)
