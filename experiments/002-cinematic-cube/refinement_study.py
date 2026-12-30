"""Experiment 002 - Preview 03 refinements: white reflection and surface.

Each variant changes only what its entry in VARIANTS states. Preview 03 is the
baseline. If its image is missing, it is regenerated from its pinned preset; an
existing image is never overwritten.

Run from the repository root:
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/refinement_study.py
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

import bpy
import numpy as np

# Blender does not add the script's own folder to the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import main as cube_scene  # noqa: E402
from comparison_sheet import Tile, create_comparison_sheet, load_pixels  # noqa: E402
from previews import PREVIEWS, ensure_preview  # noqa: E402

OUTPUT_DIR = cube_scene.PROJECT_ROOT / "renders" / cube_scene.EXPERIMENT_NAME
BASELINE_NAME = "preview-03"
BASELINE_PATH = OUTPUT_DIR / f"{BASELINE_NAME}.png"
BASELINE = PREVIEWS[BASELINE_NAME]


# --- Refinements -------------------------------------------------------------


def add_accent_light(config: cube_scene.SceneConfig) -> cube_scene.SceneConfig:
    return replace(config, lighting=cube_scene.FINAL_LIGHTING)


def smooth_surface(config: cube_scene.SceneConfig) -> cube_scene.SceneConfig:
    return replace(
        config, cube=replace(config.cube, material=cube_scene.SMOOTH_METAL)
    )


@dataclass(frozen=True)
class Variant:
    key: str
    title: str
    detail: str
    config: cube_scene.SceneConfig
    boosts_reflection: bool
    smooths_surface: bool


VARIANTS = (
    Variant(
        "a", "A - White reflection", "added 25 W low accent light",
        add_accent_light(BASELINE), True, False,
    ),
    Variant(
        "b", "B - Smoother surface", "cube roughness 0.36-0.39",
        smooth_surface(BASELINE), False, True,
    ),
    Variant(
        "c", "C - Combined", "accent light and roughness 0.36-0.39",
        smooth_surface(add_accent_light(BASELINE)), True, True,
    ),
)


# --- Comparison with the baseline --------------------------------------------

# Image areas for camera B, as (left, bottom, right, top) shares of the frame.
AREAS = {
    "Left face": (0.385, 0.52, 0.465, 0.68),
    "Right face": (0.515, 0.52, 0.600, 0.68),
    "Top face": (0.475, 0.76, 0.535, 0.84),
    "Red reflection": (0.390, 0.02, 0.465, 0.09),
    "White reflection": (0.505, 0.02, 0.610, 0.09),
    "Front edge": (0.4860, 0.48, 0.4875, 0.60),
    "Background": (0.050, 0.85, 0.300, 0.97),
}

# Limits in 0-255 pixel values.
MIN_REFLECTION_GAIN = 8.0
MAX_FACE_CHANGE = 8.0
MAX_BACKGROUND_CHANGE = 2.0
MAX_FRONT_EDGE = 20.0


def measure_areas(path: Path) -> dict[str, tuple[np.ndarray, float]]:
    """Return the mean RGB and the brightness variation of every area."""
    pixels = load_pixels(path)[:, :, :3] * 255
    height, width = pixels.shape[:2]
    measured = {}
    for name, (left, bottom, right, top) in AREAS.items():
        area = pixels[
            int(bottom * height):int(top * height),
            int(left * width):int(right * width),
        ]
        measured[name] = (area.mean(axis=(0, 1)), float(area.mean(axis=2).std()))
    return measured


def compare_with_baseline(
    path: Path, variant: Variant
) -> list[cube_scene.CheckResult]:
    """Check that the variant changed what it should, and little else."""
    before, after = measure_areas(BASELINE_PATH), measure_areas(path)
    print("  Mean RGB, baseline -> variant:")
    for name in AREAS:
        old, new = (
            ", ".join(f"{value:.0f}" for value in measured[name][0])
            for measured in (before, after)
        )
        print(f"    {name}: ({old}) -> ({new})")

    def change(name: str) -> float:
        return float(after[name][0].mean() - before[name][0].mean())

    faces = ("Left face", "Right face", "Top face")
    largest = max((change(name) for name in faces), key=abs)
    edge = float(after["Front edge"][0].mean())
    red = float(after["Red reflection"][0].max())
    white = float(after["White reflection"][0].max())
    results = [
        cube_scene.CheckResult(
            "Cube exposure kept", abs(largest) <= MAX_FACE_CHANGE,
            f"largest face change {largest:+.1f} (limit {MAX_FACE_CHANGE:.0f})",
        ),
        cube_scene.CheckResult(
            "Front edge dark", edge <= MAX_FRONT_EDGE,
            f"mean {edge:.1f} (maximum {MAX_FRONT_EDGE:.0f})",
        ),
        cube_scene.CheckResult(
            "Background kept", abs(change("Background")) <= MAX_BACKGROUND_CHANGE,
            f"change {change('Background'):+.1f} (limit {MAX_BACKGROUND_CHANGE:.0f})",
        ),
        cube_scene.CheckResult(
            "Red dominant", red > white,
            f"red reflection {red:.0f}, white reflection {white:.0f}",
        ),
    ]
    if variant.boosts_reflection:
        gain = change("White reflection")
        results.append(cube_scene.CheckResult(
            "White reflection stronger", gain >= MIN_REFLECTION_GAIN,
            f"{gain:+.1f} (minimum {MIN_REFLECTION_GAIN:+.0f})",
        ))
    if variant.smooths_surface:
        old, new = before["Left face"][1], after["Left face"][1]
        results.append(cube_scene.CheckResult(
            "Surface smoother", new < old,
            f"left face variation {old:.2f} -> {new:.2f}",
        ))
    return results


# --- Study -------------------------------------------------------------------


def render_variant(
    variant: Variant, render_config: cube_scene.RenderConfig
) -> Path:
    """Build, validate and render one variant. Return the image path."""
    print(f"\n{variant.title}: {variant.detail}")
    path = OUTPUT_DIR / f"refinement-{variant.key}.png"
    scene = cube_scene.reset_scene()
    cube_scene.build_scene(scene, variant.config)
    backend, devices = cube_scene.configure_render(scene, render_config, path)
    print(f"  Render backend: {backend} ({devices})")
    cube_scene.require_all_passed(
        cube_scene.validate_scene(scene, variant.config, render_config)
    )

    previous_mtime = path.stat().st_mtime_ns if path.exists() else None
    elapsed = cube_scene.render_image(path)
    print(f"  Render time: {elapsed:.2f} s")
    cube_scene.require_all_passed(
        [cube_scene.validate_image(path, render_config, previous_mtime)]
    )
    cube_scene.require_all_passed(
        cube_scene.validate_exposure(scene, path)
        + compare_with_baseline(path, variant)
    )
    return path


def main() -> None:
    ensure_preview(BASELINE_NAME)
    render_config = cube_scene.QUALITY_PRESETS["preview"]

    # The first render also loads the GPU kernels, so discard one before timing.
    scene = cube_scene.reset_scene()
    cube_scene.build_scene(scene, BASELINE)
    cube_scene.configure_render(scene, render_config, OUTPUT_DIR)
    bpy.ops.render.render()

    tiles = [Tile(BASELINE_PATH, "Original - Preview 03", "approved baseline")]
    for variant in VARIANTS:
        path = render_variant(variant, render_config)
        tiles.append(Tile(path, variant.title, variant.detail))

    sheet_path = OUTPUT_DIR / "refinement-comparison.png"
    create_comparison_sheet(tiles, sheet_path, columns=2)
    print(f"\nSaved comparison: {sheet_path}")


if __name__ == "__main__":
    main()
