# Part 2: Beyond Existing Patterns — What Is Possible in MilkDrop

**Date:** 2026-12-19 (revised after Stage 0 measurements)  
**Writing standard:** ISO 24495-1 (Plain Language)  
**Goal:** Move beyond common MilkDrop tunnel clichés while respecting the hardware and engine limits measured in Stage 0 (`libprojectM 4.1.8`, `GL_RGBA8` feedback textures, 12 ms FFT buffer).

---

## 1. Favorites Data (Corrected for Reviewed Range `#0..#5382`)

An initial scan against all `9,805` indexed presets (`9,810` `.milk` files on disk minus `5` `_*.milk` test fixtures intentionally skipped by `C:\dev\vj\src\preset_browser.rs:603`) suffered from review-order bias: `345` of the `351` favorites fall inside indices `#0..#5382` (`5,383` reviewed presets, `6.41%` base rate), while indices `#5383..#9804` (`4,422` presets, including `Reaction`, `Waveform`, `Sparkle`, and `Supernova`) have not been browsed yet.

Restricting the comparison to the **reviewed slice (`#0..#5382`, `N = 5,383`, `345` favorites)** separates real signal from noise:

| Engine Feature | Favorites (`N=345`) | Expected at `6.41%` | Reviewed Pool (`N=5,383`) | Lift | Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`custom_wave` (`wavecode_N`)** | `221` (`64.1%`) | `192.7` | `3,007` | **1.15x** | Real positive signal (large N) |
| **`sampler_pw_` / `sampler_pc_`** | `71` (`20.6%`) | `56.9` | `888` | **1.25x** | Real positive signal (moderate N) |
| **`gmegabuf` / `megabuf`** | `27` (`7.8%`) | `17.9` | `279` | **1.51x** | Real positive signal (minority of favorites) |
| **`reg00..reg02`** | `6` (`1.7%`) | `1.3` | `21` | **4.46x** | Small count (6 presets); treat cautiously |
| **`eel_loop` (`loop(`)** | `13` (`3.8%`) | `12.0` | `187` | `1.08x` | Noise (near 1.0x inside reviewed slice) |
| **`shader_for_loop`** | `12` (`3.5%`) | `11.8` | `184` | `1.02x` | Noise |
| **`b1n` / `blur1_min`** | `286` (`82.9%`) | `290.4` | `4,531` | `0.98x` | Neutral (present in most presets) |
| **`warp_shader` / `comp_shader`** | `262` / `265` | `264.2` / `269.9` | `4,123` / `4,211` | `0.99x` / `0.98x` | Neutral |
| **`custom_shape`** | `218` (`63.2%`) | `240.9` | `3,759` | `0.90x` | Slightly below average |

### Per-Author Lifts Inside the Reviewed Slice (`#0..#5382`, Authors With `>= 5` Favorites)

| Author | Favorites | Reviewed Presets | Hit Rate | Lift | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `suksma` | `60` | `910` | `6.6%` | `1.03x` | Highest raw count due to volume; average hit rate |
| `(numbered / unattributed)` | `76` | `738` | `10.3%` | `1.61x` | Includes `26` numbered `Glowsticks Mirror` files |
| `eos` (`Eo.S.`) | `36` | `325` | `11.1%` | **1.73x** | `27` of `36` are in `Glowsticks` folders |
| `martin` | `16` | `169` | `9.5%` | **1.48x** | Stateful 3D / depth-buffer presets |
| `$$$ royal` | `14` | `120` | `11.7%` | **1.82x** | Mashups |
| `shifter` | `13` | `140` | `9.3%` | **1.45x** | Clean geometric/glow presets |
| `luxxx` | `10` | `151` | `6.6%` | `1.03x` | Average |
| `amandio c` | `10` | `194` | `5.2%` | `0.80x` | Below average |
| `tripgnosis` | `8` | `87` | `9.2%` | `1.43x` | Glowsticks / trails |
| `evet` | `6` | `55` | `10.9%` | **1.70x** | Small count |
| `flexi` | `6` | `167` | `3.6%` | `0.56x` | Below average |
| `rovastar + loadus + geiss` | `5` | `7` | `71.4%` | `11.14x` | Very small count (`7` presets) |

- **Author concentration in `Glowsticks` (`71/445`, `16.0%`, `2.49x` lift):** `53` of the `71` glowsticks favorites (`74.6%`) come from just `Eo.S.` (`27`) and numbered unattributed `Glowsticks Mirror` files (`26`).
- **Unmeasured visual hypotheses:** Claims that your favorites prefer pure `#000000` backgrounds, narrow hue spread, or no zoom tunnels are **hypotheses**, not measured facts. Stage 3 will render all `351` favorites against `351` random reviewed presets to measure pure-black %, coverage %, and hue spread directly.

---

## 2. Five Paradigms That Break Out of Existing MilkDrop Boxes

### Paradigm A: The Feedback Buffer (`warp`) as a 3-Channel GPU Compute Buffer (Subject to `GL_RGBA8` Precision Limits)
Because `comp` never writes back to `warp`, the `warp` buffer's `R`, `G`, and `B` channels can store non-visible simulation state. `Framebuffer.cpp:195` uses 8-bit `GL_RGBA8` textures (`1/255 = 0.00392` step size). In Stage 0, a Gray-Scott GPU spike was **observed** to freeze at `coverage=0.20%`; a Stage 1 CPU control (`float64` vs. `uint8`, `64×64`, `400` steps) grew in both modes (`18.07%` vs. `23.56%`), so the GPU freeze cause is not yet isolated.

1. **Reaction-Diffusion (`Gray-Scott` / `Belousov-Zhabotinsky`) — Needs Feasibility Spike:**
   - Needs a dedicated GPU spike isolating why the Stage 0 shader froze (e.g., `uv_orig` Y-flip or step scaling) before promising it.
2. **2D Wave Equation & Standing-Wave Patterns — Needs 8-Bit Feasibility Spike:**
   - Storing $u(t)$ in `R` and $u(t-1)$ in `G` faces the same 8-bit quantization floor as Gray-Scott. Test in a short throwaway spike before promising it. Also note that `libprojectM`'s 12 ms FFT buffer cannot track musical chords, so any excitation should follow broad band energy rather than chord notes.
3. **Curl-Noise Fluid Advection (Low Precision Risk):**
   - Sample the built-in 3D volume texture `tex3D(sampler_noisevol_hq, float3(uv*scale, time*speed))` and take its finite-difference curl $(\partial \psi/\partial y, -\partial \psi/\partial x)$ for an incompressible velocity field that advects `wavecode` filaments in `warp`.
4. **Temporal 16-Bit Depth-Reprojected 3D Raymarching — Deferred Until Precision/GPU-Time Data Exist:**
   - Packing 16-bit depth into `G + B` (`PutDist`/`GetDist` with `sampler_pc_main`) is demonstrated in `martin - mandelbox explorer`, but step counts and GPU render time on our RTX 3000 have not been measured yet. Do not assume 100-step quality or 60 FPS without `GL_TIME_ELAPSED` measurement.
5. **Discrete 2D Cellular Automata (Naturally 8-Bit Safe):**
   - `sampler_pw_main` (nearest-neighbor wrap) supports exact discrete integer/binary states (Conway's Life, Brian's Brain, Rule 110) without sub-LSB rounding issues.

### Paradigm B: Analytical & Volumetric Raymarching Directly in `comp`
With `PSVERSION_COMP=3`, `comp` can evaluate analytical raymarchers or fields directly, subject to `GL_TIME_ELAPSED` GPU timing checks (no assumed step-count or FPS guarantees):
- **Non-Euclidean & Hyperbolic Tilings:** Poincaré disk / Klein model / Möbius circle inversions modulated by broad audio energy.
- **Schwarzschild Gravitational Lensing (Deferred Until GPU-Time Data Exist):** Bend camera rays around a Schwarzschild black hole (`d\mathbf{k}/ds \propto -1.5 M / r^5`) with an accretion disk textured by `tex3D(sampler_noisevol_hq)`.
- **Optical Interference & Moiré Lattices:** Sum 4 coherent point-wave sources driven by the 4 separable FFT bands in `q1..q4`.
- **SDF Boolean Geometry:** Smooth-min (`smin`) surfaces, Gyroid minimal surfaces (`dot(sin(p), cos(p.yzx))`), and wireframe contours.

### Paradigm C: `gmegabuf` + `reg00..99` + `4×512` Waves (Lowest-Risk Architecture)
This is the same architecture behind `lorentz_attractor.milk`, which passed desktop review at `0.451 ms` mean GPU time (`provisional, laptop-limited`):
- **Calibrated 4-Band FFT Bridge (`wavecode_3`):**
  - Dedicate `wavecode_3` (`bSpectrum=1`, `samples=512`, `a=0`, `fWaveScale=1.0`, `smoothing=0.0`) to write all `512` raw FFT bins into `gmegabuf[0..511]` (confirmed in Stage 0 to execute `512/512` points even when `a=0`; results arrive in `per_frame` one frame late).
  - Compensate for frequency tilt using the **measured per-bin gain** from the Stage 0 sweep (not the `InitEqualizeTable` formula alone, which omits `PCM.cpp:102`'s 2-tap filter).
  - Use **4 physically separable bands** at `48 kHz` (given the measured `3–4` bin / `~141–188 Hz` FWHM of the 12 ms buffer): Low (`bins 1..8`, ~`50–400 Hz`), Low-Mid (`bins 9..24`, ~`400–1,150 Hz`), High-Mid (`bins 25..85`, ~`1,150–4,000 Hz`), and Treble (`bins 86..340`, ~`4,000–16,000 Hz`).
  - Gate silence on **time-domain `bSpectrum=0` RMS** (flat frequency response, avoiding the 37 dB tilt spread of FFT RMS), plus half-wave spectral flux onsets and wall-clock `time` ring buffers.
  - *Out of scope for this 12 ms buffer:* `47–140 Hz` sub-band isolation, kick-vs-bassline separation, and 12-bin musical chroma/chord detection.
- **3D Particle, Attractor, and Topological Engines:**
  - Strange attractors (Lorenz, Aizawa, Thomas, Chen) with dual trajectories.
  - 3D Lissajous curves, Hopf fibration fibers ($S^3 \to S^2$), magnetic dipole field lines, and 4D tesseract projections.

### Paradigm D: Pure `#000000` Black-Void VJ Engineering (Hypothesis to Validate Against Favorites)
For dual-deck mixing in `milkdrop-vj` (`Mix`, `Additive`, `Multiply`, `Difference`, `Luma Key`), a non-black background haze reduces `Additive` contrast and affects `Luma Key`:
1. Use `PSVERSION_COMP >= 2` so legacy post-filters do not run.
2. Start with high-pass hardware blur `b1n=0.22; b1x=1.00; b2n=0.18; b2x=1.00; b1ed=0.0;` and add `max(0.0, GetBlur1(uv) - blur1_min)` in `comp`.
3. Subtract a micro-floor in `warp`: `ret = max(0.0, ret * decay - (1.5 / 255.0));` so 8-bit rounding does not leave `1/255` ghost pixels.
4. Apply a soft-knee black gate in `comp`: `ret *= smoothstep(0.015, 0.06, lum(ret));`.
5. Target coverage percentages (Hero vs. Bed) will be calibrated from the Stage 3 favorites measurement rather than fixed upfront.

### Paradigm E: Procedural Telemetry and Oscilloscope Cyber-Optics
Using `wavecode` (`bSpectrum=0`) to plot true Left-vs-Right stereo `(value1, value2)` phase portraits, vector grids, and crisp minimal radar rings provides clean contrast alongside organic presets.

---

## 3. Twelve Original Preset Concepts (Prioritized by Technical Risk)

| # | Concept Name | Priority / Risk | Engine Architecture | Notes & Constraints |
| :-: | :--- | :--- | :--- | :--- |
| 6 | **Stereo Lissajous Laser Cage** | **First wave (Low risk)** | `wavecode_0..1` plotting `(value1, value2)` L/R phase space + curl trails + `comp` bloom | Wave/`gmegabuf` architecture like `lorentz_attractor.milk`; dark in silence. |
| 3 | **Hopf Fibration Loom** | **First wave (Low risk)** | `per_frame` + `gmegabuf` projecting linked 4D $S^3 \to S^2$ circles via `wavecode_0..2` + `b1n=0.22` bloom | Wave/`gmegabuf` architecture; broad band energy + flux drive rotation and clusters. |
| 9 | **Aizawa / Thomas Strange Flock** | **First wave (Low risk)** | `gmegabuf` 3D chaotic attractor across `wavecode_0..2` (`bUseDots=1`) + `comp` bloom | Wave/`gmegabuf` architecture; low GPU cost expected (`< 1 ms` hypothesis). |
| 12 | **32-BPM Spectral Percentile Dial (v2)** | **Stage 2 (After spec sign-off)** | `wavecode_3` (`bSpectrum=1`) + wall-clock `1.875 s` ring buffer + 4 calibrated bands | Rebuilds `freq_percentile_32bpm.milk` with honest silence gating. |
| 4 | **Abyssal Gray-Scott Coral** | **Feasibility spike first** | `warp` reaction-diffusion + `comp` shading | Stage 0 observed GPU freeze (CPU `uint8` control did not freeze); isolate cause in spike first. |
| 1 | **2D Standing-Wave Plate** | **Feasibility spike first** | `warp` 2D wave PDE driven by 4 broad FFT bands (not chords) | Needs 8-bit precision spike before committing. |
| 5 | **4-Band Spectral Terrain** | **Medium risk** | `wavecode_3` -> `gmegabuf` scrolling history + `wavecode_0..2` wireframe horizon | Uses 4 calibrated bands, not 12-band harmonic coloring. |
| 7 | **Poincaré Hyperbolic Cathedral** | **Medium risk** | `comp` iterative Möbius circle-inversion + `wavecode` accents | Measure `GL_TIME_ELAPSED` at `1280×720`. |
| 8 | **Magnetic Ferrofluid Spikes** | **Medium risk** | `warp` heightfield + `comp` normal-lit metallic shading | Driven by spectral flux onsets. |
| 10 | **Holographic Wave Interference** | **Medium risk** | `comp` coherent sum of 4 point-wave emitters driven by the 4 calibrated FFT bands | Clean dark troughs; test in `Difference` blend mode. |
| 2 | **Schwarzschild Event Horizon** | **Deferred** | `comp` Schwarzschild ray-bending (`d\mathbf{k}/ds \propto -1.5 M / r^5`) + `sampler_noisevol_hq` disk | Renamed from Kerr; deferred until GPU-time budget data exist. |
| 11 | **Temporal Gyroid Megastructure** | **Deferred** | `warp` 16-bit depth-packed (`PutDist`/`GetDist`) raymarcher + `comp` scanlines | Deferred until 16-bit precision and GPU-time data exist. |
