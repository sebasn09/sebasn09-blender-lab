# Experiment 001 — Hello Blender

## Objective

Validate Blender's embedded Python environment and verify
headless script execution through the command line.

## Environment

| Component | Version |
|---|---|
| Blender | 5.2.6 LTS |
| Python | 3.13.13 |
| Operating System | Windows 11 |
| Terminal | Git Bash |
| Architecture | AMD64 |

## Execution

Run from the repository root.

```bash
blender --background --python-exit-code 1 --python experiments/001-hello-blender/main.py
```

## Validation Results

| Test | Expected | Actual | Status |
|---|---|---|---|
| Python execution | Successful | Successful | PASS |
| bpy import | Successful | Successful | PASS |
| Background mode | True | True | PASS |
| Scene access | Available | Scene | PASS |
| Default objects | 3 | 3 | PASS |
| Mesh object | Cube | Cube | PASS |
| Light object | Light | Light | PASS |
| Camera object | Camera | Camera | PASS |

## Findings

- Blender includes an embedded Python interpreter.
- Python scripts can execute without opening the graphical interface.
- The bpy API provides access to scene objects and properties.
- The startup scene uses EEVEE by default on this installation.
- Future experiments will explicitly configure their render engines.

## Limitations

This experiment validates API access and script execution.
GPU rendering and image generation are outside its scope.

Results were verified manually.

## Status

Completed — December 30, 2026