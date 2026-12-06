import argparse
import os
import time
import numpy as np
from compactador.codec import compactar, descompactar
from compactador.io_utils.image_io import load_image, save_image

def psnr(a: np.ndarray, b: np.ndarray) -> float:
    mse = np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2)
    return float("inf") if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)


def _garantir_pasta(caminho: str) -> None:
    """Cria a pasta do arquivo de saída se ela ainda não existir."""
    pasta = os.path.dirname(caminho)
    if pasta:
        os.makedirs(pasta, exist_ok=True)


def cmd_compactar(args):
    imagem = load_image(args.entrada)
    dados = compactar(imagem, args.delta)
    _garantir_pasta(args.saida)
    with open(args.saida, "wb") as f:
        f.write(dados)
    original = os.path.getsize(args.entrada)
    print(f"{original} -> {len(dados)} bytes (razão {original / len(dados):.2f}:1)")


def cmd_descompactar(args):
    with open(args.entrada, "rb") as f:
        dados = f.read()
    _garantir_pasta(args.saida)
    save_image(descompactar(dados), args.saida)
    print(f"Imagem salva em {args.saida}")


def cmd_testar(args):
    """Compacta, descompacta e compara PIXEL A PIXEL com o original."""
    imagem = load_image(args.entrada)
    t0 = time.time()
    dados = compactar(imagem, args.delta)
    t1 = time.time()
    resultado = descompactar(dados)
    t2 = time.time()

    erro_max = int(np.abs(imagem.astype(int) - resultado.astype(int)).max())
    original = os.path.getsize(args.entrada)
    print(f"Tamanho original (BMP) : {original} bytes")
    print(f"Tamanho compactado     : {len(dados)} bytes")
    print(f"Razão de compressão    : {original / len(dados):.2f}:1")
    print(f"Erro máximo por canal  : {erro_max}  (limite teórico = delta = {args.delta})")
    print(f"PSNR                   : {psnr(imagem, resultado):.2f} dB")
    print(f"Idêntica ao original?  : {np.array_equal(imagem, resultado)}")
    print(f"Tempo compactar/descompactar: {t1 - t0:.1f}s / {t2 - t1:.1f}s")


def main():
    parser = argparse.ArgumentParser(description="Compactador de imagens BMP")
    sub = parser.add_subparsers(dest="comando", required=True)

    def comum(p):
        p.add_argument("--delta", type=int, default=0, help="erro máximo por pixel; 0 = sem perdas (padrão)")

    p = sub.add_parser("compactar"); p.add_argument("entrada"); p.add_argument("saida")
    comum(p); p.set_defaults(func=cmd_compactar)

    p = sub.add_parser("descompactar"); p.add_argument("entrada"); p.add_argument("saida")
    p.set_defaults(func=cmd_descompactar)

    p = sub.add_parser("testar"); p.add_argument("entrada")
    comum(p); p.set_defaults(func=cmd_testar)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()