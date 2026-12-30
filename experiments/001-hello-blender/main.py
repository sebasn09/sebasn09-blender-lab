import bpy
import sys
import platform


def main():
    print("=" * 50)
    print("SebasN09 Blender Lab")
    print("Experiment 001 - Hello Blender")
    print("=" * 50)

    print(f"Blender version: {bpy.app.version_string}")
    print(f"Python version: {sys.version}")
    print(f"Operating system: {platform.system()}")
    print(f"Background mode: {bpy.app.background}")

    scene = bpy.context.scene

    print(f"Scene name: {scene.name}")
    print(f"Render engine: {scene.render.engine}")
    print(f"Total objects: {len(scene.objects)}")

    print("\nScene objects:")

    for obj in scene.objects:
        print(f"  - {obj.name} [{obj.type}]")

    print("\nHello SebasN09!")
    print("=" * 50)


if __name__ == "__main__":
    main()