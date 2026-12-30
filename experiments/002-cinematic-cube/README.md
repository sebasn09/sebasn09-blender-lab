# Experiment 002 — Cinematic Cube

![Final render: a floating black metal cube lit red from the left and cool white from the right](images/final.webp)

## Objective

Build, light, validate and render a complete cinematic scene using only Python.
The scene is generated from nothing: no manual modelling and no image textures.

## Artistic Direction

The scene follows the SebasN09 visual identity: a minimalist, premium technology
product photograph.

- Floating black metallic cube.
- Intense red light from the left, cool white light from the right.
- Subtle rim light and a dark front vertical edge.
- Dark reflective floor and background, with no visible horizon.
- No text, logos or compositor effects.

The look was developed in reviewed stages:

![Previews 01, 02 and 03 side by side](images/stages.webp)

## Environment

| Component | Version |
|---|---|
| Blender | 5.2.6 LTS |
| Python | 3.13.13 (embedded) |
| Render engine | Cycles |
| GPU | NVIDIA GeForce RTX 5060 (OptiX) |
| Operating System | Windows 11 |

## Execution

Run every command from the repository root.

Render the final image and save the scene:

```bash
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/main.py -- --quality final --save-blend
```

| Option | Effect |
|---|---|
| `--quality preview` | 960x540, up to 64 samples (default) |
| `--quality final` | 1920x1080, up to 128 samples |
| `--save-blend` | Also save the scene in `scenes/` |

Blender ignores everything after `--`, which leaves those options for the script.

Check that the saved scene reopens with the approved settings:

```bash
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/verify_blend.py
```

Repeat the two design studies:

```bash
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/composition_study.py
```

```bash
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/refinement_study.py
```

Compare the current code with the approved reference images:

```bash
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/regression_check.py
```

Export the images in this document. Run the final render and both studies first:

```bash
blender --background --python-exit-code 1 --python experiments/002-cinematic-cube/export_docs_images.py
```

All of these work in a new clone. Missing previews are regenerated when needed, as
explained in [Baseline and Reference](#baseline-and-reference).

### Outputs

| File | Content | Tracked by Git |
|---|---|---|
| `renders/002-cinematic-cube/cinematic-cube.png` | Final render | No |
| `scenes/cinematic-cube.blend` | Final scene, ready to open in Blender | Yes |
| `experiments/002-cinematic-cube/images/` | Small copies for this document | Yes |
| `experiments/002-cinematic-cube/references/` | Lossless approved images for regression checks | Yes |

## Architecture

| File | Responsibility |
|---|---|
| `main.py` | Configuration, scene, render settings, validation and rendering |
| `composition_study.py` | Compares three cameras |
| `refinement_study.py` | Compares two refinements and their combination |
| `previews.py` | Pinned preview configurations, regenerated when missing |
| `comparison_sheet.py` | Builds labelled image grids for both studies |
| `verify_blend.py` | Reopens the saved scene and validates it |
| `regression_check.py` | Compares fresh renders with the approved references |
| `export_docs_images.py` | Creates the images in this document |

Design decisions:

- **Dataclasses hold every setting.** `frozen=True` prevents accidental changes
  while the script runs.
- **Approved looks are named presets**, such as `CAMERA_PRESETS`,
  `NEUTRAL_LIGHTING`, `CINEMATIC_LIGHTING` and `FINAL_LIGHTING`. Each study states
  the presets it needs, so changing the defaults cannot alter its results.
- **`src/` is still empty.** Code is only shared inside this experiment so far.

### Execution Flow

```mermaid
flowchart TD
    A["parse_args"] --> B["reset_scene"]
    B --> C["build_scene"]
    C --> C1["create_cube"] --> C2["create_floor"] --> C3["create_camera"] --> C4["create_lighting"]
    C4 --> D["configure_render"]
    D --> E{"select_backend"}
    E -->|"OptiX active"| F["print_report"]
    E -->|"else CUDA active"| F
    E -->|"else CPU"| F
    F --> G["validate_scene"]
    G -->|"any FAIL"| X["RuntimeError, exit 1"]
    G -->|"all PASS"| H{"Save .blend?"}
    H -->|"yes"| I["save_blend"] --> J["render_image"]
    H -->|"no"| J
    J --> K["validate_image"]
    K -->|"FAIL"| X
    K -->|"PASS"| L["validate_exposure"]
    L -->|"FAIL"| X
    L -->|"PASS"| M["Report time and path, exit 0"]
```

Validation runs before rendering, so a broken scene fails in seconds.

## Materials

Both materials are created by `create_procedural_material` with different settings.

```mermaid
flowchart LR
    CFG["MaterialConfig"] -.->|"brightness, metallic"| BSDF
    CFG -.->|"noise_scale"| N
    CFG -.->|"roughness_min and max"| MR
    TC["Texture Coordinate"] -->|"Object to Vector"| N["Noise Texture"]
    N -->|"Fac to Value"| MR["Map Range"]
    MR -->|"Result to Roughness"| BSDF["Principled BSDF"]
    BSDF -->|"BSDF to Surface"| OUT["Material Output"]
```

Solid arrows are shader node links. Dotted arrows are values set from Python.

| Setting | Black_Metal (cube) | Dark_Floor |
|---|---:|---:|
| Base colour brightness | 0.15 | 0.015 |
| Metallic | 1.0 | 0.0 |
| Roughness | 0.36–0.39 | 0.12–0.15 |
| Noise scale | 3.0 | 0.8 |

### How the PBR Properties Work

- **Principled BSDF** is one physically based shader for most materials. A BSDF
  describes how a surface scatters light.
- **Base Color** is the colour of scattered light on a non-metal. On a metal it
  sets the strength and tint of reflections. At 0.05 the cube lost its detail; at
  0.15 it still looks black but its faces stay readable.
- **Metallic** at 1 removes scattered light, so the cube shows only what it reflects.
- **Roughness** controls how much reflections blur. The cube is satin; the floor is
  glossier.
- **Procedural noise** varies the roughness smoothly without an image texture. A
  wide range looked blotchy on the cube and like rippling water on the floor.

## Camera

### Positioning Mathematics

World axes: +X is right in the image, +Y points away from the camera, +Z is up.

The camera is described by a target `T`, a distance `d`, an azimuth `θ` and an
elevation `φ`, then converted from spherical to Cartesian coordinates:

```math
P = T + d \begin{pmatrix} \cos\varphi \cos\theta \\ \cos\varphi \sin\theta \\ \sin\varphi \end{pmatrix}
```

For the final camera, `T = (0, 0, 1.2)`, `d = 24.5`, `θ = -90°` and `φ = 10°`:

```text
x = 24.5 · cos(10°) · cos(-90°)       =   0.00
y = 24.5 · cos(10°) · sin(-90°)       = -24.13
z = 24.5 · sin(10°) + 1.2             =   5.45
```

`aim_at` then calculates the direction `T - P` and rotates the camera so its local
-Z axis, the direction a Blender camera looks, follows it.

The width of the scene in view at the target is `36 mm · d / f`, where 36 mm is the
sensor width and `f` the focal length.

### Composition Study

![Compositions A, B and C side by side](images/composition-study.webp)

| | A: Original | B: Balanced (approved) | C: Wider |
|---|---:|---:|---:|
| Distance | 17 m | 24.5 m | 29 m |
| Elevation | 12° | 10° | 10° |
| Focal length | 70 mm | 85 mm | 85 mm |
| Target height | 1.75 m | 1.2 m | 0.75 m |
| Cube height in frame | 64% | 53% | 44% |
| Reflection height in frame | 0% | 40% | 83% |

A flat mirror shows a copy of the object at the same distance below it. The cube's
lowest point is 0.69 m above the floor, so its reflection starts 0.69 m below. In
composition A that is just outside the frame. B shows part of the reflection while
the cube remains the main subject.

## Lighting

| Light | Role | Position (m) | Panel | Power | Colour |
|---|---|---|---:|---:|---|
| Key_Red | Key: sets the mood | (-6.01, 0.42, 4.53) | 3.0 m | 2200 W | Red |
| Fill_White | Fill: reveals the right face | (5.85, -1.03, 4.74) | 3.0 m | 800 W | Cool white |
| Rim_White | Rim: outlines the back edges | (0.47, 6.77, 6.34) | 2.5 m | 60 W | Cool white |
| Accent_White | Strengthens the white floor reflection | (7.76, -1.37, 0.71) | 1.2 m | 25 W | Cool white |
| Ambient | Keeps shadows from pure black | Everywhere | – | Strength 0.015 | Cool white |

```text
TOP VIEW (not to scale)                +Y, away from camera
                                        ^
               [Rim_White]              |
                0.5, 6.8                +---> +X
                    |
                    v
[Key_Red] ------> [CUBE] <------ [Fill_White]    [Accent_White]
-6.0, 0.4          0, 0            5.9, -1.0       7.8, -1.4
                    ^
                    |
                [CAMERA B]
                 0, -24.1

HEIGHTS: Rim 6.3 | Camera 5.5 | Fill 4.7 | Key 4.5 | Cube 2.1 | Accent 0.7 | Floor 0
```

**Lighting metal means choosing what it reflects.** The mirror direction of each
visible surface was calculated from the camera direction `I` and the normal `N`:

```math
R = I - 2 (I \cdot N) N
```

The side faces mirror directions near the floor, while their top edges mirror a
point about 35° up. Lights near the floor made the cube look painted red and grey.
At 22–24° the edges shine and the faces receive only a dim gradient.

## Refinement Study

![Preview 03 and refinements A, B and C in a 2x2 grid](images/refinement-study.webp)

The study is a **2x2 factorial design**: two factors with two levels each, and all
four combinations rendered.

| | Roughness 0.34–0.42 | Roughness 0.36–0.39 |
|---|---|---|
| **No accent light** | Preview 03 (baseline) | B: Smoother surface |
| **25 W accent light** | A: White reflection | **C: Combined (approved)** |

This shows the effect of each factor alone, and whether they interact. The
interaction is `C - A - B + baseline`; near zero means the effects simply add up.

Mean pixel brightness (0–255):

| Area | Baseline | A | B | C | Interaction |
|---|---:|---:|---:|---:|---:|
| White reflection | 30.7 | +16.0 | -0.5 | +16.1 | +0.6 |
| Right face | 35.6 | +7.0 | -0.6 | +6.4 | 0.0 |
| Left face | 23.6 | 0.0 | -0.6 | -0.5 | 0.0 |
| Top face | 52.8 | 0.0 | -0.5 | -0.5 | 0.0 |
| Background | 14.6 | 0.0 | 0.0 | 0.0 | 0.0 |

Brightness variation on the left face fell from 2.90 to 2.29 with the smoother
surface (B) and to 2.30 in C. Part of the remainder is the lighting gradient.

The factors are independent in practice, so C combines both benefits. Each
combination was rendered once. Repeated renders differ by at most 1/255, so these
are measurements of this scene, not statistical estimates.

### Baseline and Reference

Preview 03 is used in two ways that must not be confused:

| | Study baseline | Regression reference |
|---|---|---|
| File | `renders/002-cinematic-cube/preview-03.png` | `references/preview-03.webp` |
| Made by | The current code | The code that was approved |
| Tracked by Git | No | Yes |
| If missing | Regenerated automatically | Error: it must not be recreated by the code it checks |
| Answers | What does each refinement change? | Does the code still produce the approved image? |

**The baseline makes a fair comparison.** It and the variants come from the same
code, so any difference is caused by the refinement. If it is missing,
`refinement_study.py` renders it from the pinned `PREVIEWS["preview-03"]` preset in
`previews.py`. That preset names its camera, materials and lights explicitly, so it
does not depend on the defaults in `main.py`. An existing file is checked but never
overwritten.

**The reference detects drift.** If a code change altered both the baseline and the
variants, the study would still look consistent, because both sides moved together.
Only an image made before the change can reveal it.

```mermaid
flowchart LR
    P["Pinned preset"] --> R["Current code"]
    R --> B["Regenerated baseline"]
    R --> V["Variants A, B, C"]
    B --> S{"Refinement study"}
    V --> S
    A["Approved render"] -->|"lossless copy"| REF["Tracked reference"]
    R --> F["Fresh render"]
    F --> C{"Regression check"}
    REF --> C
```

The references are lossless WebP copies of the approved images: Preview 03, and
refinement C for the final scene at preview size. Replace them only when a new look
is approved on purpose. They are small enough to track, so `renders/` stays
excluded from Git.

`regression_check.py` allows a mean difference of 0.03 and 0.1% changed pixels
(more than 4 out of 255). OptiX, CUDA and CPU renders all measured 0.000.

## Validation

Every check measures the built scene or the saved file and prints PASS or FAIL.
Any FAIL raises an exception, and `--python-exit-code 1` turns it into exit code 1.

| Check | Final result | Status |
|---|---|---|
| Scene objects | Exactly the 7 expected | PASS |
| Cube and floor materials | Values read back from the nodes | PASS |
| Bevel | 216 evaluated vertices | PASS |
| Lights | Power, colour and height of all four | PASS |
| Ambient light | Strength 0.015 | PASS |
| Floor clearance | 0.686 m (minimum 0.200 m) | PASS |
| Camera placement and lens | (0.00, -24.13, 5.45), 85 mm | PASS |
| Camera aim | 0.0000° off target | PASS |
| Cube in frame | x 0.37–0.64, y 0.38–0.91 | PASS |
| No horizon | View reaches 73 m, floor edge at 100 m | PASS |
| Render settings | Cycles, 1920x1080, up to 128 samples, adaptive, denoised | PASS |
| Image file | 1920x1080, all PNG checksums valid | PASS |
| Highlights | 0.04% of pixels clipped (maximum 0.10%) | PASS |
| Face detail | All three faces above the minimum brightness | PASS |

**Floor clearance** uses the final bevelled vertices, converted to world space. The
lowest vertex height minus the floor height must be at least 0.2 m. Checking only
the cube's centre would miss its tilted corners.

### Regression Results

| Test | Result |
|---|---|
| `verify_blend.py` on the saved scene | 17 of 17 checks passed |
| Render from the reopened `.blend` | Matches the final image within 1/255 |
| Final render with `--factory-startup` | Matches the final image within 1/255 |
| `composition_study.py` | All images match the originals within 1/255 |
| `refinement_study.py` | All images match the originals within 1/255 |
| `regression_check.py` with OptiX, CUDA and CPU | Both references match within 2/255 |
| Complete workflow in a simulated fresh clone | Passed, including regenerated previews |
| Experiment 001 | Passed, with and without `--factory-startup` |

### Negative Testing

Each fault was introduced on purpose in a temporary copy, to prove that the checks
can fail.

| Fault | Result |
|---|---|
| Cube too low | Floor clearance FAIL, exit 1 |
| Camera too close | Cube in frame FAIL, exit 1 |
| Camera too low | No horizon FAIL, exit 1 |
| Light below the floor | Light FAIL, exit 1 |
| Noise disconnected from roughness | Material FAIL, exit 1 |
| Key light at ten times its power | Highlights FAIL, exit 1 |
| White lights almost off | Face detail FAIL, exit 1 |
| Truncated PNG, or one changed byte | Detected as damaged |
| `.blend` differs from the configuration | Material or camera FAIL, exit 1 |
| Missing `.blend` | Cannot read file, exit 1 |
| Damaged existing baseline image | Output image FAIL, exit 1; file left as it was |
| Key light power raised by 5% | Regression check FAIL, exit 1 |
| Accent light raised from 25 W to 30 W | Regression check FAIL, exit 1 |
| Bevel width changed from 0.060 m to 0.065 m | Regression check FAIL, exit 1 |
| Invalid `--quality` value | Usage message, exit 2 |

### Backend Fallback

The order is OptiX, CUDA, CPU. The backend in use is always reported.

| Situation | Result |
|---|---|
| Normal | OptiX |
| OptiX not offered | CUDA |
| GPU hidden with `CUDA_VISIBLE_DEVICES=-1` | Two warnings, then CPU |

**GPU detection issue.** The first version looked for a GPU in the Cycles
preferences list. That list also remembers devices that are no longer available.
With the GPU hidden, the script reported OptiX while Cycles silently rendered on
the CPU. Two measurements exposed it: GPU utilisation peaked at 6% instead of 90%,
and the render took 8.48 s instead of 2.39 s. The script now calls
`has_active_device()`, which asks Cycles for the hardware available at that moment.

## Performance Observations

The final render took 9.06 s with OptiX. A previous identical run took 8.48 s.
These are individual observations, not a benchmark. See
[Render Benchmarks](../../docs/render-benchmarks.md).

## Known Limitations

- **Tested on one machine.** Other GPUs, drivers and operating systems were not tried.
- **Fallback was simulated**, by hiding the GPU or changing the backend list.
- **The highlight check only catches severe problems.** AgX compresses bright
  values, so ten times the key light power clipped just 0.13% of the pixels.
- **Refinement measurements use fixed image areas** that are only valid for camera B.
- **The references come from one machine.** A different Blender version may need new
  tolerances or newly approved references.
- **The regression check runs at preview size**, not at the final 1920x1080.
- **Regression and negative tests were run by hand**, not by an automated suite.
- **A HIP warning appears at startup.** It refers to AMD GPUs and is harmless here.

## Lessons Learned

- Metal shows its surroundings, so light placement matters more than light power.
- Calculating mirror directions is faster than moving lights by trial and error.
- A reflective floor is only visible if the camera frames the reflection.
- A reported setting is not proof. Measure what the hardware is actually doing.
- A check is only trustworthy after it has been seen to fail.
- Changing one factor at a time makes artistic decisions easier to explain.
- Named presets protect earlier results when the defaults change.
- Code cannot verify itself: a regression check needs an independent reference.
- Older tutorials may not apply: `scene.node_tree` no longer exists in Blender 5.2.

## Status

Completed — December 30, 2026
