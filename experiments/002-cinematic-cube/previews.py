"""Pinned configurations of the approved previews, and how to regenerate them.

Every preview states its camera, materials and lighting in full. Changing the
defaults in main.py therefore cannot change what a preview looks like.
"""

from pathlib import Path

import main as cube_scene

RENDER_DIR = cube_scene.PROJECT_ROOT / "renders" / cube_scene.EXPERIMENT_NAME

# Preview 01 used plain matte greys. Equal roughness limits cancel the noise.
NEUTRAL_CUBE = cube_scene.MaterialConfig("Neutral_Cube", 0.5, 0.0, 0.6, 0.6, 1.0)
NEUTRAL_FLOOR = cube_scene.MaterialConfig("Neutral_Floor", 0.25, 0.0, 0.6, 0.6, 1.0)

PREVIEWS = {
    "preview-01": cube_scene.SceneConfig(
        cube=cube_scene.CubeConfig(material=NEUTRAL_CUBE),
        floor=cube_scene.FloorConfig(material=NEUTRAL_FLOOR),
        camera=cube_scene.CAMERA_PRESETS["a"],
        lighting=cube_scene.NEUTRAL_LIGHTING,
    ),
    "preview-02": cube_scene.SceneConfig(
        cube=cube_scene.CubeConfig(material=cube_scene.TEXTURED_METAL),
        floor=cube_scene.FloorConfig(material=cube_scene.DARK_FLOOR),
        camera=cube_scene.CAMERA_PRESETS["a"],
        lighting=cube_scene.NEUTRAL_LIGHTING,
    ),
    "preview-03": cube_scene.SceneConfig(
        cube=cube_scene.CubeConfig(material=cube_scene.TEXTURED_METAL),
        floor=cube_scene.FloorConfig(material=cube_scene.DARK_FLOOR),
        camera=cube_scene.CAMERA_PRESETS["b"],
        lighting=cube_scene.CINEMATIC_LIGHTING,
    ),
}


def render_scene(config: cube_scene.SceneConfig, path: Path) -> None:
    """Build, validate and render config at preview quality."""
    render_config = cube_scene.QUALITY_PRESETS["preview"]
    scene = cube_scene.reset_scene()
    cube_scene.build_scene(scene, config)
    backend, devices = cube_scene.configure_render(scene, render_config, path)
    print(f"  Render backend: {backend} ({devices})")
    cube_scene.require_all_passed(
        cube_scene.validate_scene(scene, config, render_config)
    )
    previous_mtime = path.stat().st_mtime_ns if path.exists() else None
    cube_scene.render_image(path)
    cube_scene.require_all_passed(
        [cube_scene.validate_image(path, render_config, previous_mtime)]
    )


def ensure_preview(name: str) -> Path:
    """Return the preview's path, rendering it only if the file is missing.

    An existing file is checked but never overwritten.
    """
    path = RENDER_DIR / f"{name}.png"
    if path.exists():
        print(f"Using existing {path.name}")
        cube_scene.require_all_passed([cube_scene.validate_image(
            path, cube_scene.QUALITY_PRESETS["preview"], previous_mtime=None
        )])
    else:
        print(f"{path.name} is missing, regenerating it from its pinned preset")
        render_scene(PREVIEWS[name], path)
    return path
