"""Experiment 002 - Cinematic Cube: build, validate and render the final scene.

Run from the repository root:
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/main.py -- --quality final --save-blend
"""

import argparse
import math
import sys
import time
import zlib
from dataclasses import dataclass, field, replace
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT_NAME = "002-cinematic-cube"

# Output names per quality. Earlier previews use other names and are kept.
OUTPUT_NAMES = {"preview": "cinematic-cube-preview", "final": "cinematic-cube"}


# --- Configuration -----------------------------------------------------------
# Units are metres and degrees. Degrees are converted to radians where Blender
# needs them. World axes: +X is right in the image, +Y is away, +Z is up.


@dataclass(frozen=True)
class MaterialConfig:
    name: str
    brightness: float  # Grey base colour: 0 is black, 1 is white.
    metallic: float  # 0 is a non-metal, 1 is a pure metal.
    roughness_min: float  # 0 is a perfect mirror, 1 is fully matte.
    roughness_max: float
    noise_scale: float  # Higher values give smaller roughness patches.


# Approved in Preview 02. Previews 02 and 03 and both studies start from it.
TEXTURED_METAL = MaterialConfig(
    name="Black_Metal",
    brightness=0.15,
    metallic=1.0,
    roughness_min=0.34,
    roughness_max=0.42,
    noise_scale=3.0,
)

# Final material, refinement C: a narrower roughness range looks smoother.
SMOOTH_METAL = replace(TEXTURED_METAL, roughness_min=0.36, roughness_max=0.39)

DARK_FLOOR = MaterialConfig(
    name="Dark_Floor",
    brightness=0.015,
    metallic=0.0,
    roughness_min=0.12,
    roughness_max=0.15,
    noise_scale=0.8,
)


@dataclass(frozen=True)
class CubeConfig:
    size: float = 2.0
    location: tuple[float, float, float] = (0.0, 0.0, 2.1)
    rotation_deg: tuple[float, float, float] = (18.0, -12.0, 38.0)
    bevel_width: float = 0.06
    bevel_segments: int = 5
    min_floor_clearance: float = 0.2
    material: MaterialConfig = SMOOTH_METAL


@dataclass(frozen=True)
class FloorConfig:
    size: float = 200.0  # Large enough to keep its far edge out of the frame.
    height: float = 0.0
    material: MaterialConfig = DARK_FLOOR


@dataclass(frozen=True)
class CameraConfig:
    target: tuple[float, float, float] = (0.0, 0.0, 1.75)
    distance: float = 17.0
    azimuth_deg: float = -90.0  # -90 degrees places the camera on the -Y side.
    elevation_deg: float = 12.0
    focal_length_mm: float = 70.0


# Approved in Preview 02B. "b" is the default; all three stay available.
CAMERA_PRESETS = {
    "a": CameraConfig(),
    "b": CameraConfig(
        target=(0.0, 0.0, 1.2), distance=24.5, elevation_deg=10.0,
        focal_length_mm=85.0,
    ),
    "c": CameraConfig(
        target=(0.0, 0.0, 0.75), distance=29.0, elevation_deg=10.0,
        focal_length_mm=85.0,
    ),
}


@dataclass(frozen=True)
class LightConfig:
    name: str
    distance: float
    azimuth_deg: float
    elevation_deg: float
    power_watts: float
    size: float  # Side of the square panel. Larger panels give softer light.
    color: tuple[float, float, float] = (1.0, 1.0, 1.0)  # Linear RGB.


@dataclass(frozen=True)
class LightingConfig:
    lights: tuple[LightConfig, ...]
    ambient_strength: float
    ambient_color: tuple[float, float, float] = (1.0, 1.0, 1.0)


# Previews 01 and 02. Unequal power lets each cube face read separately.
NEUTRAL_LIGHTING = LightingConfig(
    lights=(
        LightConfig("Neutral_Left", 8.0, -140.0, 40.0, 900.0, 4.0),
        LightConfig("Neutral_Right", 8.0, -35.0, 30.0, 300.0, 4.0),
    ),
    ambient_strength=0.15,
)

# Preview 03. Seen from camera B, the side faces mirror directions near the
# floor, while their top edges mirror a point about 35 degrees up. Lights at
# 22-24 degrees sit between the two: edges shine, faces get a dim gradient.
# The rim light is behind the cube and grazes its top face.
COOL_WHITE = (0.72, 0.86, 1.0)
CINEMATIC_LIGHTING = LightingConfig(
    lights=(
        LightConfig("Key_Red", 6.5, 176.0, 22.0, 2200.0, 3.0, (1.0, 0.02, 0.015)),
        LightConfig("Fill_White", 6.5, -10.0, 24.0, 800.0, 3.0, COOL_WHITE),
        LightConfig("Rim_White", 8.0, 86.0, 32.0, 60.0, 2.5, COOL_WHITE),
    ),
    ambient_strength=0.015,
    ambient_color=COOL_WHITE,
)

# Final lighting, refinement C. A low light favours the floor's view of the
# white face: the reflection sees it from below, at a shallower mirror angle.
FINAL_LIGHTING = replace(
    CINEMATIC_LIGHTING,
    lights=CINEMATIC_LIGHTING.lights
    + (LightConfig("Accent_White", 8.0, -10.0, -10.0, 25.0, 1.2, COOL_WHITE),),
)


@dataclass(frozen=True)
class RenderConfig:
    width: int
    height: int
    samples: int  # Maximum; adaptive sampling may stop earlier.
    noise_threshold: float = 0.01  # Lower values keep sampling for longer.


@dataclass(frozen=True)
class SceneConfig:
    cube: CubeConfig = field(default_factory=CubeConfig)
    floor: FloorConfig = field(default_factory=FloorConfig)
    camera: CameraConfig = CAMERA_PRESETS["b"]
    lighting: LightingConfig = FINAL_LIGHTING


QUALITY_PRESETS = {
    "preview": RenderConfig(width=960, height=540, samples=64),
    "final": RenderConfig(width=1920, height=1080, samples=128),
}


# Exposure limits for the saved image, in 0-255 pixel values.
MAX_CHANNEL_VALUE = 252
MAX_CLIPPED_SHARE = 0.001
MIN_FACE_VALUE = 12


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    detail: str


# --- Mathematics -------------------------------------------------------------


def spherical_to_cartesian(
    target: Vector, distance: float, azimuth_deg: float, elevation_deg: float
) -> Vector:
    """Return the point at the given distance and angles around target."""
    azimuth = math.radians(azimuth_deg)
    elevation = math.radians(elevation_deg)
    offset = Vector((
        distance * math.cos(elevation) * math.cos(azimuth),
        distance * math.cos(elevation) * math.sin(azimuth),
        distance * math.sin(elevation),
    ))
    return target + offset


def aim_at(obj: bpy.types.Object, target: Vector) -> None:
    """Rotate obj so its local -Z axis points at target, with +Y as up.

    Blender cameras and area lights both face along their local -Z axis.
    """
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


# --- Scene construction ------------------------------------------------------


def reset_scene() -> bpy.types.Scene:
    """Load an empty factory scene, leaving the user's preferences alone."""
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    return bpy.context.scene


def create_procedural_material(config: MaterialConfig) -> bpy.types.Material:
    """Return a grey material whose roughness varies smoothly over the surface.

    Node chain: object position -> noise -> map to roughness range -> shader.
    """
    material = bpy.data.materials.new(config.name)
    nodes = material.node_tree.nodes
    links = material.node_tree.links

    shader = nodes["Principled BSDF"]
    grey = config.brightness
    shader.inputs["Base Color"].default_value = (grey, grey, grey, 1.0)
    shader.inputs["Metallic"].default_value = config.metallic

    # Object coordinates are in metres here and stay attached to the object.
    coordinates = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = config.noise_scale
    noise.inputs["Detail"].default_value = 4.0

    # Noise values cluster around 0.5, so stretch the middle of their range.
    roughness = nodes.new("ShaderNodeMapRange")
    roughness.inputs["From Min"].default_value = 0.3
    roughness.inputs["From Max"].default_value = 0.7
    roughness.inputs["To Min"].default_value = config.roughness_min
    roughness.inputs["To Max"].default_value = config.roughness_max

    links.new(coordinates.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], roughness.inputs["Value"])
    links.new(roughness.outputs["Result"], shader.inputs["Roughness"])

    # Node positions only matter when the .blend is opened in the GUI.
    for index, node in enumerate((coordinates, noise, roughness)):
        node.location = (-800 + index * 220, 0)
    return material


def create_cube(config: CubeConfig) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=config.size, location=config.location)
    cube = bpy.context.object
    cube.name = "Cube"
    cube.rotation_euler = [math.radians(angle) for angle in config.rotation_deg]

    # A modifier keeps the original eight vertices editable (non-destructive).
    bevel = cube.modifiers.new("Bevel", "BEVEL")
    bevel.width = config.bevel_width
    bevel.segments = config.bevel_segments
    bevel.harden_normals = True  # Keeps large faces flat under smooth shading.
    cube.data.shade_smooth()

    cube.data.materials.append(create_procedural_material(config.material))
    return cube


def create_floor(config: FloorConfig) -> bpy.types.Object:
    bpy.ops.mesh.primitive_plane_add(
        size=config.size, location=(0.0, 0.0, config.height)
    )
    floor = bpy.context.object
    floor.name = "Floor"
    floor.data.materials.append(create_procedural_material(config.material))
    return floor


def create_camera(
    scene: bpy.types.Scene, config: CameraConfig
) -> bpy.types.Object:
    data = bpy.data.cameras.new("Camera")
    data.lens = config.focal_length_mm
    camera = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(camera)

    target = Vector(config.target)
    camera.location = spherical_to_cartesian(
        target, config.distance, config.azimuth_deg, config.elevation_deg
    )
    aim_at(camera, target)
    scene.camera = camera
    return camera


def create_lighting(
    scene: bpy.types.Scene, lighting: LightingConfig, target: Vector
) -> None:
    """Create area lights aimed at target, plus uniform ambient light."""
    for config in lighting.lights:
        data = bpy.data.lights.new(config.name, "AREA")
        data.energy = config.power_watts
        data.size = config.size
        data.color = config.color
        light = bpy.data.objects.new(config.name, data)
        scene.collection.objects.link(light)
        light.location = spherical_to_cartesian(
            target, config.distance, config.azimuth_deg, config.elevation_deg
        )
        aim_at(light, target)
        # Hide the panel itself; its light and reflections stay visible.
        light.visible_camera = False

    world = bpy.data.worlds.new("World")
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (*lighting.ambient_color, 1.0)
    background.inputs["Strength"].default_value = lighting.ambient_strength
    scene.world = world


def build_scene(scene: bpy.types.Scene, config: SceneConfig) -> None:
    create_cube(config.cube)
    create_floor(config.floor)
    create_camera(scene, config.camera)
    create_lighting(scene, config.lighting, Vector(config.cube.location))


# --- Render configuration ----------------------------------------------------


def select_backend(scene: bpy.types.Scene) -> tuple[str, str]:
    """Select OptiX, then CUDA, then CPU. Return (backend, device names)."""
    preferences = bpy.context.preferences.addons["cycles"].preferences

    for backend in ("OPTIX", "CUDA"):
        try:
            preferences.compute_device_type = backend
        except TypeError:  # This Blender build does not offer the backend.
            continue
        preferences.refresh_devices()
        for device in preferences.devices:
            device.use = device.type == backend
        # preferences.devices also lists remembered GPUs that are now missing.
        # has_active_device() asks Cycles which hardware is available right now.
        if preferences.has_active_device():
            scene.cycles.device = "GPU"
            names = [d.name for d in preferences.devices if d.use]
            return backend, ", ".join(names)
        print(f"WARNING: no active {backend} device, trying the next backend")

    preferences.compute_device_type = "NONE"
    scene.cycles.device = "CPU"
    return "CPU", "System processor"


def configure_render(
    scene: bpy.types.Scene, config: RenderConfig, output_path: Path
) -> tuple[str, str]:
    scene.render.engine = "CYCLES"
    scene.cycles.samples = config.samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = config.noise_threshold
    scene.cycles.use_denoising = True
    scene.render.resolution_x = config.width
    scene.render.resolution_y = config.height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(output_path)
    return select_backend(scene)


# --- Validation --------------------------------------------------------------


def get_world_vertices(obj: bpy.types.Object) -> list[Vector]:
    """Return final vertex positions, including modifiers, in world space."""
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    vertices = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    evaluated.to_mesh_clear()
    return vertices


def check_material(obj: bpy.types.Object, config: MaterialConfig) -> CheckResult:
    """Check that obj uses the configured, noise-driven material."""
    material = obj.active_material
    if material is None or material.name != config.name:
        found = material.name if material else "no material"
        return CheckResult(f"{obj.name} material", False, f"found {found}")
    inputs = material.node_tree.nodes["Principled BSDF"].inputs
    if not inputs["Roughness"].is_linked:
        return CheckResult(f"{obj.name} material", False, "roughness has no noise")
    # Read the values back from the nodes instead of trusting the configuration.
    mapping = inputs["Roughness"].links[0].from_node.inputs
    actual = (
        inputs["Base Color"].default_value[0],
        inputs["Metallic"].default_value,
        mapping["To Min"].default_value,
        mapping["To Max"].default_value,
    )
    expected = (
        config.brightness, config.metallic, config.roughness_min, config.roughness_max
    )
    return CheckResult(
        f"{obj.name} material",
        all(math.isclose(a, e, abs_tol=1e-6) for a, e in zip(actual, expected)),
        f"{material.name}, brightness {actual[0]:.3f}, metallic {actual[1]:.1f}, "
        f"roughness {actual[2]:.2f}-{actual[3]:.2f}",
    )


def check_no_horizon(scene: bpy.types.Scene) -> CheckResult:
    """Check that rays through the top corners of the frame hit the floor."""
    camera = scene.camera
    floor = scene.objects["Floor"]
    origin = camera.matrix_world.translation
    half_size = floor.dimensions.x / 2
    corners = [c for c in camera.data.view_frame(scene=scene) if c.y > 0]

    farthest = 0.0
    for corner in corners:
        ray = camera.matrix_world.to_quaternion() @ corner
        if ray.z >= 0:
            return CheckResult("No horizon", False, "frame shows the sky")
        steps = (floor.matrix_world.translation.z - origin.z) / ray.z
        hit = origin + ray * steps
        farthest = max(farthest, abs(hit.x), abs(hit.y))
    return CheckResult(
        "No horizon",
        farthest <= half_size,
        f"view reaches {farthest:.0f} m, floor edge at {half_size:.0f} m",
    )


def check_light(
    light: bpy.types.Object, config: LightConfig, floor_height: float
) -> CheckResult:
    """Check a light's settings and that its whole panel is above the floor."""
    half = light.data.size / 2
    corners = [
        light.matrix_world @ Vector((x, y, 0.0))
        for x in (-half, half) for y in (-half, half)
    ]
    lowest = min(corner.z for corner in corners) - floor_height
    settings_match = math.isclose(
        light.data.energy, config.power_watts, rel_tol=1e-5
    ) and all(
        math.isclose(actual, expected, abs_tol=1e-5)
        for actual, expected in zip(light.data.color, config.color)
    )
    return CheckResult(
        f"{config.name} light",
        settings_match and lowest > 0,
        f"{light.data.energy:.0f} W, {light.data.size:.1f} m panel, "
        f"lowest corner {lowest:.2f} m above floor",
    )


def validate_scene(
    scene: bpy.types.Scene, config: SceneConfig, render_config: RenderConfig
) -> list[CheckResult]:
    """Measure the built scene and return one result per check."""
    # Blender updates world matrices lazily, so refresh them before measuring.
    bpy.context.view_layer.update()

    expected = {"Cube", "Floor", "Camera"} | {li.name for li in config.lighting.lights}
    actual = {obj.name for obj in scene.objects}
    results = [CheckResult(
        "Scene objects", actual == expected, ", ".join(sorted(actual))
    )]
    if actual != expected:
        return results  # The remaining checks need these objects.

    results.append(check_material(scene.objects["Cube"], config.cube.material))
    results.append(check_material(scene.objects["Floor"], config.floor.material))

    vertices = get_world_vertices(scene.objects["Cube"])
    results.append(CheckResult(
        "Bevel applied", len(vertices) > 8, f"{len(vertices)} evaluated vertices"
    ))

    floor_height = scene.objects["Floor"].matrix_world.translation.z
    for light_config in config.lighting.lights:
        light = scene.objects[light_config.name]
        results.append(check_light(light, light_config, floor_height))

    clearance = min(vertex.z for vertex in vertices) - floor_height
    minimum = config.cube.min_floor_clearance
    results.append(CheckResult(
        "Floor clearance",
        clearance >= minimum,
        f"{clearance:.3f} m (minimum {minimum:.3f} m)",
    ))

    background = scene.world.node_tree.nodes["Background"].inputs
    ambient = background["Strength"].default_value
    results.append(CheckResult(
        "Ambient light",
        math.isclose(ambient, config.lighting.ambient_strength, abs_tol=1e-6),
        f"strength {ambient:.3f}",
    ))

    camera = scene.objects["Camera"]
    position = camera.matrix_world.translation
    planned = spherical_to_cartesian(
        Vector(config.camera.target), config.camera.distance,
        config.camera.azimuth_deg, config.camera.elevation_deg,
    )
    results.append(CheckResult(
        "Camera placement",
        (position - planned).length < 0.001
        and math.isclose(camera.data.lens, config.camera.focal_length_mm),
        f"({position.x:.2f}, {position.y:.2f}, {position.z:.2f}), "
        f"{camera.data.lens:.0f} mm",
    ))
    forward = camera.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))
    direction = Vector(config.camera.target) - camera.matrix_world.translation
    error_deg = math.degrees(forward.angle(direction))
    results.append(CheckResult(
        "Camera aim", error_deg < 0.1, f"{error_deg:.4f} degrees off target"
    ))

    # Frame coordinates run from 0 to 1; z is the depth in front of the camera.
    projected = [world_to_camera_view(scene, camera, v) for v in vertices]
    in_frame = all(0 <= p.x <= 1 and 0 <= p.y <= 1 and p.z > 0 for p in projected)
    results.append(CheckResult(
        "Cube in frame",
        in_frame,
        f"x {min(p.x for p in projected):.2f}-{max(p.x for p in projected):.2f}, "
        f"y {min(p.y for p in projected):.2f}-{max(p.y for p in projected):.2f}",
    ))

    results.append(check_no_horizon(scene))

    size = (scene.render.resolution_x, scene.render.resolution_y)
    cycles = scene.cycles
    results.append(CheckResult(
        "Render settings",
        scene.render.engine == "CYCLES"
        and size == (render_config.width, render_config.height)
        and cycles.samples == render_config.samples
        and cycles.use_adaptive_sampling
        and cycles.use_denoising,
        f"{scene.render.engine}, {size[0]}x{size[1]}, "
        f"up to {cycles.samples} samples, adaptive and denoised",
    ))
    return results


def require_all_passed(results: list[CheckResult]) -> None:
    """Print every result, then raise an error if any check failed."""
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        print(f"  [{status}] {result.name}: {result.detail}")
    failed = [result.name for result in results if not result.passed]
    if failed:
        raise RuntimeError(f"Validation failed: {', '.join(failed)}")


# --- Output ------------------------------------------------------------------


def render_image(output_path: Path) -> float:
    """Render to output_path and return the elapsed seconds."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    return time.perf_counter() - start


def is_intact_png(path: Path) -> bool:
    """Check the PNG signature, every chunk's checksum and the end marker."""
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return False
    position = 8
    while position + 12 <= len(data):
        # Each chunk is: 4-byte length, 4-byte type, content, 4-byte checksum.
        end = position + 8 + int.from_bytes(data[position:position + 4], "big")
        checksum = int.from_bytes(data[end:end + 4], "big")
        if zlib.crc32(data[position + 4:end]) != checksum:
            return False
        if data[position + 4:position + 8] == b"IEND":
            return True
        position = end + 4
    return False


def validate_image(
    path: Path, config: RenderConfig, previous_mtime: int | None
) -> CheckResult:
    """Check that this run wrote a readable image of the right size."""
    if not path.exists() or path.stat().st_mtime_ns == previous_mtime:
        return CheckResult("Output image", False, f"not written: {path}")
    if not is_intact_png(path):
        return CheckResult("Output image", False, f"damaged file: {path}")
    image = bpy.data.images.load(str(path))
    size = tuple(image.size)
    bpy.data.images.remove(image)
    return CheckResult(
        "Output image",
        size == (config.width, config.height),
        f"{size[0]}x{size[1]}, {path.stat().st_size / 1024:.0f} KB, intact",
    )


def get_visible_face_centers(scene: bpy.types.Scene) -> dict[str, Vector]:
    """Return the frame position of each cube face that points at the camera."""
    cube, camera = scene.objects["Cube"], scene.camera
    rotation = cube.matrix_world.to_quaternion()
    centers = []
    for polygon in cube.data.polygons:
        center = cube.matrix_world @ polygon.center
        normal = rotation @ polygon.normal
        if normal.dot(camera.matrix_world.translation - center) > 0:
            centers.append(world_to_camera_view(scene, camera, center))
    # Name faces by where they appear: highest is top, then left and right.
    top, *sides = sorted(centers, key=lambda p: p.y, reverse=True)
    left, right = sorted(sides, key=lambda p: p.x)
    return {"Top": top, "Left": left, "Right": right}


def validate_exposure(scene: bpy.types.Scene, path: Path) -> list[CheckResult]:
    """Check the saved image for blown highlights and lost shadow detail.

    Values are the final 0-255 pixel values, after colour management.
    """
    image = bpy.data.images.load(str(path))
    width, height = image.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    rgb = pixels.reshape(height, width, 4)[:, :, :3] * 255

    clipped = float((rgb.max(axis=2) >= MAX_CHANNEL_VALUE).mean())
    results = [CheckResult(
        "Highlights",
        clipped <= MAX_CLIPPED_SHARE,
        f"{clipped:.2%} of pixels clipped (maximum {MAX_CLIPPED_SHARE:.2%})",
    )]
    radius = height // 27  # A patch well inside each face at any resolution.
    for name, position in get_visible_face_centers(scene).items():
        x, y = int(position.x * width), int(position.y * height)
        patch = rgb[y - radius:y + radius, x - radius:x + radius]
        red, green, blue = patch.mean(axis=(0, 1))
        brightest = max(red, green, blue)
        results.append(CheckResult(
            f"{name} face detail",
            bool(brightest >= MIN_FACE_VALUE),
            f"mean RGB ({red:.0f}, {green:.0f}, {blue:.0f}), "
            f"minimum {MIN_FACE_VALUE}",
        ))
    return results


def save_blend(scene: bpy.types.Scene, path: Path) -> None:
    """Save the scene with a relative output path, so it works on any machine."""
    path.parent.mkdir(parents=True, exist_ok=True)
    output_path = scene.render.filepath
    relative_path = bpy.path.relpath(output_path, start=str(path.parent))
    scene.render.filepath = relative_path.replace("\\", "/")
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    scene.render.filepath = output_path
    print(f"Saved scene: {path}")


def print_report(scene: bpy.types.Scene, backend: str, devices: str) -> None:
    print(f"Blender version: {bpy.app.version_string}")
    print(f"Render backend: {backend} ({devices})")
    print("Scene objects:")
    for obj in scene.objects:
        x, y, z = obj.location
        rx, ry, rz = (math.degrees(angle) for angle in obj.rotation_euler)
        print(
            f"  - {obj.name} [{obj.type}] position ({x:.2f}, {y:.2f}, {z:.2f}) "
            f"rotation ({rx:.1f}, {ry:.1f}, {rz:.1f}) degrees"
        )


def parse_args() -> argparse.Namespace:
    """Parse only the arguments after '--'; Blender owns the ones before it."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog=EXPERIMENT_NAME)
    parser.add_argument("--quality", choices=QUALITY_PRESETS, default="preview")
    parser.add_argument(
        "--save-blend", action="store_true", help="also save the scene in scenes/"
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    config = SceneConfig()
    render_config = QUALITY_PRESETS[args.quality]
    name = OUTPUT_NAMES[args.quality]
    output_path = PROJECT_ROOT / "renders" / EXPERIMENT_NAME / f"{name}.png"

    print("=" * 50)
    print(f"Experiment 002 - Cinematic Cube ({args.quality})")
    print("=" * 50)

    scene = reset_scene()
    build_scene(scene, config)
    backend, devices = configure_render(scene, render_config, output_path)

    print_report(scene, backend, devices)
    print("Scene validation:")
    require_all_passed(validate_scene(scene, config, render_config))

    if args.save_blend:
        save_blend(scene, PROJECT_ROOT / "scenes" / f"{name}.blend")

    previous_mtime = output_path.stat().st_mtime_ns if output_path.exists() else None
    elapsed = render_image(output_path)
    print("Output validation:")
    require_all_passed([validate_image(output_path, render_config, previous_mtime)])
    require_all_passed(validate_exposure(scene, output_path))
    print(f"Render time: {elapsed:.2f} s")
    print(f"Saved image: {output_path}")


if __name__ == "__main__":
    main()
