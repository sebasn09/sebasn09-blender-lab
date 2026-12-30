"""Experiment 002 - Preview 02B: compare three camera compositions.

The scene is built once with main.py. Only the camera is replaced per variant.
The study keeps the material and neutral lighting it was approved with.

Run from the repository root:
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/composition_study.py
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

# Blender does not add the script's own folder to the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import main as cube_scene  # noqa: E402
from comparison_sheet import Tile, create_comparison_sheet  # noqa: E402

OUTPUT_DIR = cube_scene.PROJECT_ROOT / "renders" / cube_scene.EXPERIMENT_NAME


@dataclass(frozen=True)
class Variant:
    key: str
    title: str
    camera: cube_scene.CameraConfig
    min_reflection: float  # Required visible share of the reflection, 0 to 1.


# B and C share lens and elevation, so distance and target explain the change.
VARIANTS = (
    Variant("a", "A - Original", cube_scene.CAMERA_PRESETS["a"], 0.0),
    Variant("b", "B - Balanced", cube_scene.CAMERA_PRESETS["b"], 0.25),
    Variant("c", "C - Wider cinematic", cube_scene.CAMERA_PRESETS["c"], 0.60),
)


# --- Camera and composition checks -------------------------------------------


def replace_camera(
    scene: bpy.types.Scene, config: cube_scene.CameraConfig
) -> bpy.types.Object:
    """Swap the scene camera, leaving every other object untouched."""
    if scene.camera is not None:
        # Removing the camera data also removes the object that uses it.
        bpy.data.cameras.remove(scene.camera.data)
    camera = cube_scene.create_camera(scene, config)
    bpy.context.view_layer.update()
    return camera


def measure_cube_height(scene: bpy.types.Scene) -> float:
    """Return the cube's height as a share of the frame height."""
    vertices = cube_scene.get_world_vertices(scene.objects["Cube"])
    heights = [world_to_camera_view(scene, scene.camera, v).y for v in vertices]
    return max(heights) - min(heights)


def measure_reflection(scene: bpy.types.Scene) -> float:
    """Return the share (0 to 1) of the reflection's height inside the frame.

    A flat mirror shows a copy of the object at the same distance below it.
    """
    floor_z = scene.objects["Floor"].matrix_world.translation.z
    heights = []
    for vertex in cube_scene.get_world_vertices(scene.objects["Cube"]):
        mirrored = Vector((vertex.x, vertex.y, 2 * floor_z - vertex.z))
        heights.append(world_to_camera_view(scene, scene.camera, mirrored).y)
    bottom, top = min(heights), max(heights)
    visible = max(0.0, min(top, 1.0) - max(bottom, 0.0))
    return visible / (top - bottom)


def validate_composition(
    scene: bpy.types.Scene, variant: Variant
) -> list[cube_scene.CheckResult]:
    reflection = measure_reflection(scene)
    return [
        cube_scene.CheckResult(
            "Reflection visible",
            reflection >= variant.min_reflection,
            f"{reflection:.0%} (minimum {variant.min_reflection:.0%})",
        ),
    ]


# --- Study -------------------------------------------------------------------


def render_variant(
    scene: bpy.types.Scene,
    variant: Variant,
    base: cube_scene.SceneConfig,
    render_config: cube_scene.RenderConfig,
) -> Path:
    """Validate and render one variant. Return the image path."""
    path = OUTPUT_DIR / f"composition-{variant.key}.png"
    camera = replace_camera(scene, variant.camera)
    scene.render.filepath = str(path)

    settings = variant.camera
    x, y, z = camera.location
    print(f"\n{variant.title}")
    print(f"  Position: ({x:.2f}, {y:.2f}, {z:.2f})  Target: {settings.target}")
    print(
        f"  Distance: {settings.distance} m  Azimuth: {settings.azimuth_deg}  "
        f"Elevation: {settings.elevation_deg}  Lens: {settings.focal_length_mm} mm"
    )
    print(f"  Cube height: {measure_cube_height(scene):.0%} of the frame")

    config = replace(base, camera=settings)
    checks = cube_scene.validate_scene(scene, config, render_config)
    cube_scene.require_all_passed(checks + validate_composition(scene, variant))

    previous_mtime = path.stat().st_mtime_ns if path.exists() else None
    elapsed = cube_scene.render_image(path)
    cube_scene.require_all_passed(
        [cube_scene.validate_image(path, render_config, previous_mtime)]
    )
    print(f"  Render time: {elapsed:.2f} s")
    return path


def describe_camera(camera: cube_scene.CameraConfig) -> str:
    return (
        f"{camera.distance:g} m  |  {camera.focal_length_mm:g} mm  |  "
        f"elevation {camera.elevation_deg:g} deg  |  "
        f"target Z {camera.target[2]:g} m"
    )


def main() -> None:
    base = cube_scene.SceneConfig(
        cube=cube_scene.CubeConfig(material=cube_scene.TEXTURED_METAL),
        lighting=cube_scene.NEUTRAL_LIGHTING,
    )
    render_config = cube_scene.QUALITY_PRESETS["preview"]
    scene = cube_scene.reset_scene()
    cube_scene.build_scene(scene, base)
    backend, devices = cube_scene.configure_render(scene, render_config, OUTPUT_DIR)
    print(f"Composition study, {backend} ({devices})")

    # The first render also loads the GPU kernels, so discard one before timing.
    bpy.ops.render.render()

    tiles = []
    for variant in VARIANTS:
        path = render_variant(scene, variant, base, render_config)
        tiles.append(Tile(path, variant.title, describe_camera(variant.camera)))
    sheet_path = OUTPUT_DIR / "composition-comparison.png"
    create_comparison_sheet(tiles, sheet_path, columns=len(tiles))
    print(f"\nSaved comparison: {sheet_path}")


if __name__ == "__main__":
    main()
