import struct
import numpy as np

from compactador.io_utils.bitio import BitReader, BitWriter
from compactador.tecnicas.golomb_rice import (escolher_k, rice_decode, rice_encode, zigzag, unzigzag)
from compactador.tecnicas.predicao import previsao, vizinhos
from compactador.tecnicas.quantizacao import passo_de, quantizar, reconstruir


MAGIC = b"CPXI"
VERSAO = 2
# magic, versão, largura, altura, canais, delta, k
CABECALHO = struct.Struct("<4sBIIBBB")


def compactar(imagem: np.ndarray, delta: int = 0) -> bytes:
    if imagem.ndim != 3 or imagem.dtype != np.uint8:
        raise ValueError(
            "Esperava matriz (altura, largura, canais) uint8."
        )

    if not 0 <= delta <= 255:
        raise ValueError("delta deve estar entre 0 e 255.")

    altura, largura, canais = imagem.shape
    passo = passo_de(delta)

    valores = []

    for ch in range(canais):
        plano = imagem[:, :, ch].tolist()
        rec = [[0] * largura for _ in range(altura)]

        for y in range(altura):
            for x in range(largura):

                # 1. Predição
                a, b = vizinhos(rec, y, x)
                p = previsao(a, b)
                e = plano[y][x] - p

                # 2. Quantização
                q = quantizar(e, delta, passo)

                # Reconstrução em laço fechado
                rec[y][x] = reconstruir(p, q, passo)

                # Mapeamento para inteiros não negativos
                valores.append(zigzag(q))

    # Escolha do parâmetro fixo
    k = escolher_k(valores)

    # 3. Codificação Golomb-Rice
    w = BitWriter()

    for n in valores:
        rice_encode(w, n, k)

    cab = CABECALHO.pack(
        MAGIC, VERSAO, largura, altura,
        canais, delta, k
    )

    return cab + w.getvalue()


def descompactar(dados: bytes) -> np.ndarray:
    if len(dados) < CABECALHO.size:
        raise ValueError(
            "Arquivo pequeno demais para ser um .cpx válido."
        )

    magic, versao, largura, altura, canais, delta, k = (
        CABECALHO.unpack(dados[:CABECALHO.size])
    )

    if magic != MAGIC:
        raise ValueError("Assinatura incorreta.")

    if versao != VERSAO:
        raise ValueError(
            f"Versão {versao} do formato não suportada."
        )

    if not 0 <= k <= 8:
        raise ValueError("Parâmetro k inválido.")

    passo = passo_de(delta)
    r = BitReader(dados[CABECALHO.size:])

    saida = np.zeros(
        (altura, largura, canais),
        dtype=np.uint8
    )

    for ch in range(canais):
        rec = [[0] * largura for _ in range(altura)]

        for y in range(altura):
            for x in range(largura):

                # Decodificação Golomb-Rice
                n = rice_decode(r, k)

                # Mapeamento inverso
                q = unzigzag(n)

                # Predição
                a, b = vizinhos(rec, y, x)
                p = previsao(a, b)

                # Reconstrução
                rec[y][x] = reconstruir(p, q, passo)

        saida[:, :, ch] = np.array(rec, dtype=np.uint8)

    return saida
