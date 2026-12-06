import numpy as np
from PIL import Image


def load_image(path: str) -> np.ndarray:
    """Carrega uma imagem BMP como matriz RGB."""

    with Image.open(path) as image:
        if image.format != "BMP":
            raise ValueError("A imagem deve estar no formato BMP.")

        return np.array(image.convert("RGB"), dtype=np.uint8)


def save_image(matrix: np.ndarray, path: str) -> None:
    """Salva uma matriz RGB no formato BMP."""

    matrix = np.clip(matrix, 0, 255).astype(np.uint8)

    Image.fromarray(matrix).save(path, format="BMP")
