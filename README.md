# SebasN09 Blender Lab

Explore. Create. Experiment.

![Experiment 002: a floating black metal cube with red and white lighting](experiments/002-cinematic-cube/images/final.webp)

A personal laboratory for learning procedural 3D graphics,
animation, rendering and automation using Blender and Python.

## Objectives

- Learn Blender through practical experiments.
- Generate 3D scenes programmatically using Python.
- Explore physically based rendering and materials.
- Automate rendering workflows.
- Implement validation and performance benchmarks.
- Integrate 3D content into external video production pipelines.

## Technology Stack

| Technology | Purpose |
|---|---|
| Blender 5.2.6 LTS | 3D creation and rendering |
| Python 3.13.13 | Embedded scripting |
| bpy | Blender Python API |
| Cycles | Path tracing |
| EEVEE | Real-time rendering |
| NVIDIA OptiX | GPU ray tracing acceleration |
| Git | Version control |

## Repository Structure

| Directory | Description |
|---|---|
| assets/ | Fonts, textures and 3D models |
| docs/ | Technical documentation |
| experiments/ | Independent learning experiments |
| renders/ | Generated images and animations |
| scenes/ | Blender project files |
| scripts/ | Automation utilities |
| src/ | Reusable Python modules |

## Getting Started

Verify the Blender installation.

```bash
blender --version
```

Run the first experiment, which checks the Python environment.

```bash
blender --background --python-exit-code 1 --python experiments/001-hello-blender/main.py
```

Render the cinematic cube. The image is saved in `renders/002-cinematic-cube/`.

```bash
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/main.py -- --quality final
```

## Experiments

| ID | Experiment | Status |
|---|---|---|
| 001 | [Hello Blender](experiments/001-hello-blender/) | Completed |
| 002 | [Cinematic Cube](experiments/002-cinematic-cube/) | Completed |
| 003 | 3D Logo | Planned |
| 004 | Planetary Systems | Planned |
| 005 | Particle Systems | Planned |
| 006 | Fluid Simulation | Planned |
| 007 | Blender and Remotion Integration | Planned |

## Documentation

- [Environment Setup](docs/environment-setup.md)
- [Render Benchmarks](docs/render-benchmarks.md)
- [Learning Log](docs/learning-log.md)

## Author

Sebastián Patiño

[GitHub](https://github.com/sebasn09)