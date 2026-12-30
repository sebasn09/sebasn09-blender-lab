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

## Future Benchmark Methodology

- Use a reproducible reference scene.
- Define a fixed output resolution.
- Perform a warm-up render.
- Execute at least five measured runs per configuration.
- Record individual rendering times.
- Calculate average and median rendering times.
- Monitor GPU utilization and VRAM consumption.
- Compare visual quality between configurations.
- Export benchmark results to CSV.