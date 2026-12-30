# SebasN09 Blender Lab

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Blender](https://img.shields.io/badge/Blender-E87D0D?style=flat&logo=blender&logoColor=white)
![NVIDIA](https://img.shields.io/badge/NVIDIA-76B900?style=flat&logo=nvidia&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=flat&logo=git&logoColor=white)

![Blender 5.2.6 LTS](https://img.shields.io/badge/Blender-5.2.6_LTS-E87D0D?style=flat)
![Python 3.13.13 (embedded)](https://img.shields.io/badge/Python-3.13.13_%28embedded%29-3776AB?style=flat)
![Renderer: Cycles](https://img.shields.io/badge/Renderer-Cycles-E87D0D?style=flat)
![GPU backend: OptiX](https://img.shields.io/badge/GPU_backend-OptiX-76B900?style=flat)

Explore. Create. Experiment.

A personal laboratory for learning procedural 3D graphics,
animation, rendering and automation using Blender and Python.

![Experiment 002: a floating black metal cube with red and white lighting](experiments/002-cinematic-cube/images/final.webp)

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