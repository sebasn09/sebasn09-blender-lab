"""Build labelled comparison sheets from rendered images.

Shared by the study scripts of this experiment. Uses only Blender's own modules.
"""

from dataclasses import dataclass
from pathlib import Path

import blf
import bpy
import imbuf
import numpy as np


@dataclass(frozen=True)
class Tile:
    path: Path
    title: str
    detail: str


@dataclass(frozen=True)
class SheetConfig:
    margin: int = 24
    label_height: int = 130
    title_size: int = 46
    detail_size: int = 32
    background: float = 0.09


def load_pixels(path: Path) -> np.ndarray:
    """Return image pixels as (rows, columns, RGBA), bottom row first."""
    image = bpy.data.images.load(str(path))
    width, height = image.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(height, width, 4)


def save_pixels(pixels: np.ndarray, path: Path) -> None:
    height, width = pixels.shape[:2]
    image = bpy.data.images.new("Comparison", width, height)
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)


def create_comparison_sheet(
    tiles: list[Tile], output: Path, columns: int, config: SheetConfig = SheetConfig()
) -> None:
    """Arrange equally sized images in a grid, with a label under each one."""
    images = [load_pixels(tile.path) for tile in tiles]
    height, width = images[0].shape[:2]
    margin = config.margin
    cell_width = width + margin
    cell_height = height + config.label_height + margin
    rows = -(-len(tiles) // columns)  # Division rounded up.

    sheet = np.full(
        (rows * cell_height + margin, columns * cell_width + margin, 4),
        config.background,
        dtype=np.float32,
    )
    sheet[:, :, 3] = 1.0

    # Image rows count from the bottom, so the first grid row is the highest.
    origins = [
        (margin + (i % columns) * cell_width,
         margin + (rows - 1 - i // columns) * cell_height)
        for i in range(len(tiles))
    ]
    for image, (left, bottom) in zip(images, origins):
        start = bottom + config.label_height
        sheet[start:start + height, left:left + width] = image
    save_pixels(sheet, output)

    # blf is Blender's text module; here it draws into the saved image.
    buffer = imbuf.load(str(output))
    font = 0  # Blender's built-in font.
    with blf.bind_imbuf(font, buffer):
        for tile, (left, bottom) in zip(tiles, origins):
            for text, size, y, grey in (
                (tile.title, config.title_size, bottom + 72, 1.0),
                (tile.detail, config.detail_size, bottom + 18, 0.75),
            ):
                blf.size(font, size)
                blf.color(font, grey, grey, grey, 1.0)
                blf.position(font, left, y, 0)
                blf.draw_buffer(font, text)
    imbuf.write(buffer, filepath=str(output))
