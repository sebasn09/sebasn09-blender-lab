"""Experiment 002 - Compare fresh renders with the approved reference images.

The references are tracked in Git and were made from the approved renders, not by
this script. Fresh renders go to a temporary folder, so nothing is overwritten.

Run from the repository root:
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/regression_check.py
"""

import sys
import tempfile
from pathlib import Path

import numpy as np

# Blender does not add the script's own folder to the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import main as cube_scene  # noqa: E402
from comparison_sheet import load_pixels  # noqa: E402
from previews import PREVIEWS, render_scene  # noqa: E402

REFERENCE_DIR = Path(__file__).resolve().parent / "references"

# Reference name -> the configuration that must still produce that image.
CASES = {
    "preview-03": PREVIEWS["preview-03"],
    "cinematic-cube-preview": cube_scene.SceneConfig(),
}

MAX_MEAN_DIFFERENCE = 0.03
MAX_CHANGED_SHARE = 0.001
CHANGED_PIXEL = 4  # A pixel counts as changed above this difference (0-255).


def compare_images(name: str, rendered: Path) -> cube_scene.CheckResult:
    reference = load_pixels(REFERENCE_DIR / f"{name}.webp")[:, :, :3] * 255
    actual = load_pixels(rendered)[:, :, :3] * 255
    if actual.shape != reference.shape:
        return cube_scene.CheckResult(f"{name} reference", False, "size differs")
    difference = np.abs(actual - reference)
    mean = float(difference.mean())
    changed = float((difference.max(axis=2) > CHANGED_PIXEL).mean())
    return cube_scene.CheckResult(
        f"{name} reference",
        mean <= MAX_MEAN_DIFFERENCE and changed <= MAX_CHANGED_SHARE,
        f"mean difference {mean:.3f} (maximum {MAX_MEAN_DIFFERENCE}), "
        f"changed pixels {changed:.3%} (maximum {MAX_CHANGED_SHARE:.1%}), "
        f"largest {difference.max():.0f}",
    )


def main() -> None:
    results = []
    with tempfile.TemporaryDirectory() as folder:
        for name, config in CASES.items():
            print(f"\nRendering {name}")
            path = Path(folder) / f"{name}.png"
            render_scene(config, path)
            results.append(compare_images(name, path))
    print("\nVisual regression:")
    cube_scene.require_all_passed(results)


if __name__ == "__main__":
    main()
