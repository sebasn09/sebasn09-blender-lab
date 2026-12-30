# Environment Setup

## Development Environment

| Component | Specification |
|---|---|
| Operating System | Windows 11 |
| CPU | AMD Ryzen 7 3800X |
| CPU Cores | 8 cores / 16 threads |
| GPU | NVIDIA GeForce RTX 5060 |
| VRAM | 8 GB |
| RAM | 32 GB |
| Editor | Visual Studio Code |
| Terminal | Git Bash |
| Blender | 5.2.6 LTS |
| Embedded Python | 3.13.13 |

## Blender Installation

Download Blender from the official website.

https://www.blender.org/download/

Installation directory used during development.

```text
C:\Program Files\Blender Foundation\Blender 5.2
```

## PATH Configuration

Add the Blender installation directory to the Windows
user PATH environment variable.

Restart the terminal and verify the installation.

```bash
which blender
blender --version
```

## GPU Configuration

Navigate to Edit > Preferences > System.

| Setting | Value |
|---|---|
| Cycles Render Devices | OptiX |
| NVIDIA GeForce RTX 5060 | Enabled |
| AMD Ryzen 7 3800X | Disabled |
| Display Backend | OpenGL |

## Initial Rendering Configuration

| Setting | Viewport | Render |
|---|---|---|
| Max Samples | 32 | 128 |
| Noise Threshold | 0.1 | 0.01 |
| Min Samples | 0 | 0 |
| Denoise | Enabled | Enabled |

Target render engine: Cycles.

Target compute device: GPU Compute.

These settings are initial development targets and may
change depending on scene complexity.

## Python Integration

Blender provides its own Python interpreter and API.

Verify API access from Git Bash.

```bash
blender --background --python-expr 'import bpy; print(bpy.app.version_string)'
```

## Headless Execution

Python scripts can be executed without launching the GUI.

```bash
blender --background --python-exit-code 1 --python path/to/script.py
```

The Python exit code option allows automation workflows
to detect unhandled script exceptions.