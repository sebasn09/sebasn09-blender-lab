"""Experiment 002 - Reopen the saved .blend and check it kept the final scene.

Run from the repository root:
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/verify_blend.py
"""

import sys
from pathlib import Path

import bpy

# Blender does not add the script's own folder to the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import main as cube_scene  # noqa: E402

BLEND_PATH = (
    cube_scene.PROJECT_ROOT / "scenes" / f"{cube_scene.OUTPUT_NAMES['final']}.blend"
)


def main() -> None:
    # load_ui=False keeps the window layout out of it; only scene data matters.
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH), load_ui=False)
    scene = bpy.context.scene
    print(f"Reopened: {BLEND_PATH} ({BLEND_PATH.stat().st_size / 1024:.0f} KB)")

    results = cube_scene.validate_scene(
        scene, cube_scene.SceneConfig(), cube_scene.QUALITY_PRESETS["final"]
    )
    # "//" means relative to the .blend. Blender on Windows shows backslashes
    # after loading, although the file itself stores forward slashes.
    results.append(cube_scene.CheckResult(
        "Relative output path",
        scene.render.filepath.startswith("//"),
        scene.render.filepath,
    ))
    # The GPU backend is a user preference, so the file only stores CPU or GPU.
    results.append(cube_scene.CheckResult(
        "Compute device", scene.cycles.device == "GPU", scene.cycles.device
    ))
    cube_scene.require_all_passed(results)


if __name__ == "__main__":
    main()
