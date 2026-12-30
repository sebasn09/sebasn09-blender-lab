# Learning Log

A chronological record of concepts, experiments,
technical challenges and discoveries.

## 2026-12-30 — Day 001

### Topics

- Blender interface fundamentals.
- Rendering engines.
- CUDA and OptiX.
- GPU acceleration.
- Sampling and denoising.
- Environment variables.
- Headless execution.
- Blender Python API.
- Git repository initialization.

### Achievements

- Installed Blender 5.2.6 LTS.
- Configured NVIDIA OptiX.
- Rendered the default cube using Cycles.
- Configured Blender in the Windows user PATH.
- Verified PowerShell and Git Bash integration.
- Executed the first Python script inside Blender.
- Inspected scene objects programmatically.

### Challenges

- Blender executable unavailable through PATH.
- PowerShell multiline paste behavior.
- Bash history expansion caused by an exclamation mark.
- Accidental configuration of 1285 samples instead of 128.

### Key Takeaways

- Blender includes an embedded Python interpreter.
- Rendering quality and performance depend on sampling.
- Scene settings can differ between Blender instances.
- The bpy API enables programmatic scene manipulation.
- Shell quoting rules affect command execution.

### Next Steps

- Generate a complete scene using Python.
- Create procedural materials.
- Configure cinematic lighting.
- Position a camera programmatically.
- Export the first automated render.

## 2026-12-30 — Experiment 002: Cinematic Cube

### Topics

- World coordinates, Euler rotations and radians.
- Spherical coordinates and camera targeting.
- Dataclasses, function parameters and return values.
- Principled BSDF, procedural noise and shader nodes.
- Key, fill and rim lighting.
- Mirror directions and specular reflections.
- Factorial design for artistic decisions.
- Scene, image and regression validation.

### Achievements

- Generated a complete cinematic scene using only Python.
- Rendered the first automated 1920x1080 image with OptiX.
- Compared three camera compositions and approved one.
- Tested two refinements with a 2x2 factorial design.
- Saved the scene as a `.blend` file and verified it after reopening.
- Proved that most checks can fail by introducing faults on purpose.

### Challenges

- **GPU detection.** The script reported OptiX while Cycles rendered on the CPU.
  The preferences list remembers GPUs that are no longer available. Checking
  `has_active_device()` fixed it.
- **Hidden reflection.** The floor was reflective, but the first camera framed the
  cube so tightly that its reflection was outside the image.
- **Black metal lighting.** Early lights made the cube look painted. Calculating
  mirror directions showed where the lights should go.
- **Changing defaults.** Making the final look the default could have altered both
  studies. Named presets now keep each study on its original settings.
- **Fresh clone.** The refinement study needed an image that Git does not track. It
  now regenerates its baseline, and tracked references detect visual changes.

### Key Takeaways

- Metallic surfaces show only what they reflect.
- A reported setting must be confirmed by measuring real behaviour.
- A check is only trustworthy after it has been seen to fail.
- Changing one factor at a time shows what each change contributes.
- A regenerated baseline is not an independent reference.
- Saved user preferences can hide problems; `--factory-startup` helps reveal them.

### Next Steps

- Run a controlled render benchmark using the final scene.
- Explore camera animation with the three saved camera presets.
- Start Experiment 003: 3D Logo.
