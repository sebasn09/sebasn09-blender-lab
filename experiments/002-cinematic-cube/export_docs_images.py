"""Experiment 002 - Export small WebP copies of the renders for the README.

The renders/ directory is not tracked by Git, so the documentation needs its own
images. Run this after main.py (final quality) and both studies. Missing previews
are regenerated from their pinned presets. From the repository root:
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/export_docs_images.py
"""

import sys
import tempfile
from pathlib import Path

import bpy

# Blender does not add the script's own folder to the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import main as cube_scene  # noqa: E402
from comparison_sheet import Tile, create_comparison_sheet  # noqa: E402
from previews import ensure_preview  # noqa: E402

RENDER_DIR = cube_scene.PROJECT_ROOT / "renders" / cube_scene.EXPERIMENT_NAME
IMAGE_DIR = Path(__file__).resolve().parent / "images"
QUALITY = 98  # Lower values show blocky steps in the dark gradients.
MAX_WIDTH = 1920

# The three development stages before the refinement study: name, title, detail.
STAGES = (
    ("preview-01", "Preview 01", "geometry, neutral light"),
    ("preview-02", "Preview 02", "metal and reflective floor"),
    ("preview-03", "Preview 03", "camera B, cinematic light"),
)


def export_webp(source: Path, name: str) -> None:
    """Save source as WebP, scaled down if it is wider than MAX_WIDTH."""
    image = bpy.data.images.load(str(source))
    width, height = image.size
    if width == 0:
        raise RuntimeError(f"Cannot read image: {source}")
    if width > MAX_WIDTH:
        width, height = MAX_WIDTH, round(height * MAX_WIDTH / width)
        image.scale(width, height)
    image.file_format = "WEBP"
    target = IMAGE_DIR / f"{name}.webp"
    image.save(filepath=str(target), quality=QUALITY)
    bpy.data.images.remove(image)
    print(f"  {target.name}: {width}x{height}, {target.stat().st_size / 1024:.0f} KB")


def main() -> None:
    stages = [
        Tile(ensure_preview(name), title, detail) for name, title, detail in STAGES
    ]
    IMAGE_DIR.mkdir(exist_ok=True)
    print("Exported documentation images:")
    export_webp(RENDER_DIR / f"{cube_scene.OUTPUT_NAMES['final']}.png", "final")
    export_webp(RENDER_DIR / "composition-comparison.png", "composition-study")
    export_webp(RENDER_DIR / "refinement-comparison.png", "refinement-study")
    with tempfile.TemporaryDirectory() as folder:
        sheet = Path(folder) / "stages.png"
        create_comparison_sheet(stages, sheet, columns=len(stages))
        export_webp(sheet, "stages")


if __name__ == "__main__":
    main()
