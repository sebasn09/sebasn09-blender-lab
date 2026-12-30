# Render Benchmarks

## Objective

Measure rendering performance and evaluate the impact
of different rendering configurations.

## Reference Hardware

- AMD Ryzen 7 3800X
- NVIDIA GeForce RTX 5060 8 GB
- 32 GB RAM
- Windows 11
- Blender 5.2.6 LTS

## Preliminary Observations

Date: 2026-12-30

Scene: Default Blender Cube

Configured engine: Cycles

Configured device: GPU Compute / OptiX

| Test | Max Samples | Render Time | Reported Memory |
|---|---:|---:|---:|
| B001 | 1285 | 14.26 s | 515 MB |
| B002 | 128 | ~0.87 s estimated | 515 MB |

## Observations

- Lowering the sample limit reduced the observed rendering time.
- The second render was still running when captured.
- The reported memory value is not a dedicated VRAM measurement.
- GPU utilization was not independently monitored.

## Limitations

These preliminary observations are insufficient for a
controlled performance comparison.

Shader compilation, initialization and caching may affect
rendering times.

## Experiment 002 — Individual Observations

Date: 2026-12-30

Scene: [Cinematic Cube](../experiments/002-cinematic-cube/)

**These are single measurements, not controlled benchmarks.** They were noted
during development, without repeated runs or control of background activity. They
show the order of magnitude and must not be used to compare small differences.

Times cover the full Blender render call, including scene preparation, denoising
and saving the image. The GPU is the RTX 5060, using OptiX.

| Image | Resolution | Max Samples | Warm-Up Render | Observed Time |
|---|---|---:|---|---:|
| Preview 01 | 960x540 | 64 | No | 2.46 s |
| Preview 02 | 960x540 | 64 | No | 2.35 s |
| Preview 03 | 960x540 | 64 | No | 2.41 s |
| Refinement A | 960x540 | 64 | Yes | 2.32 s |
| Refinement B | 960x540 | 64 | Yes | 2.14 s |
| Refinement C | 960x540 | 64 | Yes | 2.12 s |
| Final, first run | 1920x1080 | 128 | No | 8.48 s |
| Final, second run | 1920x1080 | 128 | No | 9.06 s |

The two final runs used the same render settings and still differ by about 7%. This
is why a single measurement cannot support a precise comparison.

Adaptive sampling was enabled, so the sample count is a maximum. The number of
samples actually used was not recorded.

### GPU Detection Issue

Rendering time helped reveal a bug in the backend selection. With the GPU hidden,
the script still reported OptiX. Preview 01 was rendered once in each condition:

| Condition | Reported Backend | Peak GPU Utilization | Observed Time |
|---|---|---:|---:|
| GPU available | OptiX | 90% | 2.39 s |
| GPU hidden | OptiX (incorrect) | 6% | 8.48 s |

Cycles was rendering on the CPU. The script had read the saved preferences list,
which remembers GPUs that are no longer available. It now calls
`has_active_device()`, which checks the current hardware, and reports the CPU
correctly.

A benchmark must confirm the active device by measurement, not only by reading the
configured one.

## Future Benchmark Methodology

- Use a reproducible reference scene.
- Define a fixed output resolution.
- Confirm the active render device before measuring.
- Perform a warm-up render.
- Execute at least five measured runs per configuration.
- Record individual rendering times.
- Calculate average and median rendering times.
- Monitor GPU utilization and VRAM consumption.
- Compare visual quality between configurations.
- Export benchmark results to CSV.