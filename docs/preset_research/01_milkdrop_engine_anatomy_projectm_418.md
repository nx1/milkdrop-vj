# Part 1: MilkDrop Preset Engine Anatomy (`libprojectM 4.1.8`)

**Date:** 2026-12-19 (revised after Stage 0 measurements)  
**Source of truth:** Verified directly from the `libprojectM v4.1.8` C++ source tree at `C:\vcpkg\buildtrees\projectm\src\v4.1.8-9c1797eb3b.clean\src\libprojectM\`, `C:\dev\vj\vcpkg_installed\x64-windows\include\projectm-eval\projectm-eval.h`, and live Stage 0 hardware runs on NVIDIA Quadro RTX 3000 (`OpenGL 4.6.0`).

---

## 1. The Exact 9-Stage Frame Pipeline

A `.milk` preset is not one program. It is a **coordinated pipeline of up to 12 separate mini-programs** (10 CPU scripts + 2 GPU pixel shaders) that execute in a strict order every single frame (`MilkdropPreset.cpp:78-170`):

```text
AUDIO IN (576-sample circular PCM buffer @ 48 kHz)
   |--> 1024-pt FFT on 512 Hann-windowed samples --> spectrumLeft/Right[0..511] (absolute!)
   |--> Relative Loudness on bottom 256 bins     --> bass, mid, treb, *_att (normalized ~1.0!)
   v
[1] per_frame (CPU, EEL2 64-bit double, runs 1x/frame)
      Reads audio & state; writes q1..q32, reg00..reg99, gmegabuf[], zoom/rot/dx/dy/blur_min/max.
   v
[2] Motion Vectors (GPU, drawn onto PREVIOUS frame BEFORE warping if mv_a > 0)
   v
[3] per_pixel (CPU, EEL2, runs on 64x48 = 3,072 mesh vertices)
      Computes warped UV coordinates per vertex from x, y, rad, ang, q1..q32.
   v
[4] warp Shader (GPU, HLSL->GLSL 330, runs per pixel across CURRENT FBO)
      Samples PREVIOUS frame (sampler_main) using warped UVs + built-in noise/blur textures.
      Also outputs motion vector UV map to Color Attachment 1.
   v
[5] Blur Pyramid Update (GPU, up to 6 passes for blur1, blur2, blur3)
      Generated ONLY up to the highest GetBlurN() referenced by warp or comp!
      Applies [b1n..b1x] / [b2n..b2x] / [b3n..b3x] precision range remapping.
   v
[6] Custom Shapes 0..3 (GPU + CPU EEL2, runs num_inst times per enabled shape)
      3..100-sided polygons with inner/outer radial color gradients, border, additive or alpha blend,
      and optional live feedback texture (bTextured=1) or external image (shapecode_N_image).
   v
[7] Custom Waveforms 0..3 (GPU + CPU EEL2, runs up to 512 points per enabled wave)
      Draws lines or dots (1px or 4-pass thick). Can read raw PCM (bSpectrum=0) OR
      512 raw FFT spectrum bins (bSpectrum=1). Shares gmegabuf[] & reg00..99 with per_frame!
   v
[8] Default Waveform, Darken Center, Outer/Inner Borders (drawn onto CURRENT FBO)
   v
    ====> [FEEDBACK SPLIT POINT] <====
    CURRENT FBO (Steps 4 + 6 + 7 + 8) BECOMES NEXT FRAME'S `sampler_main` FOR `warp`!
   v
[9] comp Shader (GPU, HLSL->GLSL 330, runs per pixel, renders to OUTPUT FBO)
      Reads CURRENT FBO (sampler_main) + blur1..3 + 2D/3D noise + q1..q32 + rot_* matrices.
      Does NOT feed back into next frame's warp!
      (If PSVERSION_COMP == 0, runs legacy VideoEcho + bDarken/bBrighten/bSolarize/bInvert instead.)
```

### The Single Most Important Architectural Rule: The Feedback Split

Look at Step 8 -> Step 9 (`MilkdropPreset.cpp:149-167`):
- **`warp` + `shapes` + `waves` + `borders` live INSIDE the feedback loop.** Whatever they draw into the 8-bit RGB framebuffer (`GL_RGBA8`) persists into next frame's `warp` shader as `sampler_main`.
- **`comp` lives OUTSIDE the feedback loop.** Whatever `comp` draws goes straight to the audience screen (and `milkdrop-vj`'s mixer) and is **never read by next frame's `warp`**.

**Why this split matters (and its 8-bit limit):**
The `R`, `G`, and `B` channels of the `warp` buffer can store non-visible simulation data while `comp` renders the final image without polluting feedback. `Framebuffer.cpp:195` allocates the feedback textures as 8-bit `GL_RGBA` / `GL_UNSIGNED_BYTE` (`1/255 = 0.00392` per step). In Stage 0, a Gray-Scott GPU spike in `warp` was **observed** to freeze at `coverage=0.20%` between `1.0 s` (`847` frames) and `4.0 s` (`3,664` frames). However, a Stage 1 CPU control of the exact same rule (`64×64`, `400` steps) grew in both `float64` (`18.07%`) and `uint8` (`23.56%`), so the GPU freeze cause is not isolated to 8-bit rounding alone and requires a dedicated feasibility spike before promising PDE presets.

---

## 2. The CPU Virtual Machine (`projectm-eval` / EEL2)

Every `.milk` script block runs inside `projectm-eval` (a MilkDrop/NS-EEL2 compatible compiler/VM using **64-bit `double`** math).

### Memory & Communication Channels Across Scopes

| Storage | Capacity | Lifetime | Shared Across Scopes? | Reaches GPU Shaders? |
| :--- | :--- | :--- | :--- | :--- |
| **`q1` .. `q32`** | 32 doubles | Reset to `per_frame_init` values each frame, updated by `per_frame` | Written by `per_frame`; read-only copy in `per_pixel`, `shape`, `wave`, `warp`, `comp` | **Yes** (`_qa.._qh` float4 uniforms) |
| **`reg00` .. `reg99`** | 100 doubles | Persists across frames for the preset's lifetime | **Yes — read/write shared across ALL CPU contexts** (`per_frame`, `per_pixel`, `shape`, `wave`) | No (copy to `q1..q32` if shader needs it) |
| **`gmegabuf(idx)`** | Dynamically allocated blocks (1M+ doubles verified; Martin uses offsets `100,000+`) | Persists across frames for the preset's lifetime | **Yes — read/write shared across ALL CPU contexts** | No (draw via `wave`/`shape`, or summarize to `q1..q32`) |
| **`megabuf(idx)`** | Context-local dynamic blocks | Persists across frames inside that one context | No (private to its own context) | No |
| **`t1` .. `t8`** | 8 doubles per wave/shape | Saved after wave/shape `init`, updated in `wave_per_frame`, copied to `wave_per_point` | Wave/Shape private | No |
| **User variables** (e.g. `my_var`) | Unlimited per context | Persists across frames inside that context | Private to its own context | No |

### Exact Built-In Variable Whitelist per EEL2 Scope (Source-Verified)

AI models constantly hallucinate variables in the wrong scope (for example, `aspectx` inside `wave_per_point`, which silently evaluates to `0.0` and divides by zero!). Use this exact table:

| Scope | Source File | Built-In Read/Write Variables Available |
| :--- | :--- | :--- |
| **`per_frame_init` / `per_frame`** | `PerFrameContext.cpp:33-117` | `time`, `fps`, `frame`, `progress`, `bass`, `mid`, `treb`, `bass_att`, `mid_att`, `treb_att`, `q1..q32`, `zoom`, `zoomexp`, `rot`, `warp`, `cx`, `cy`, `dx`, `dy`, `sx`, `sy`, `decay`, `wave_a/r/g/b/x/y/mystery/mode`, `wave_usedots/thick/additive/brighten`, `ob_size/r/g/b/a`, `ib_size/r/g/b/a`, `mv_x/y/dx/dy/l/r/g/b/a`, `echo_zoom/alpha/orient`, `darken_center`, `gamma`, `wrap`, `invert`, `brighten`, `darken`, `solarize`, `meshx`, `meshy`, `pixelsx`, `pixelsy`, **`aspectx` (= `invAspectX`), `aspecty` (= `invAspectY`)**, `blur1_min..blur3_min`, `blur1_max..blur3_max`, `blur1_edge_darken` |
| **`per_pixel`** | `PerPixelContext.cpp:33-72` | `x`, `y`, `rad`, `ang`, `zoom`, `zoomexp`, `rot`, `warp`, `cx`, `cy`, `dx`, `dy`, `sx`, `sy`, `time`, `fps`, `frame`, `progress`, `bass/mid/treb` (+ `_att`), `q1..q32`, `meshx`, `meshy`, `pixelsx`, `pixelsy`, **`aspectx` (= `aspectX`), `aspecty` (= `aspectY`)** |
| **`shape_N_init` / `shape_N_per_frame`** | `ShapePerFrameContext.cpp:35-86` | `time`, `fps`, `frame`, `progress`, `q1..q32`, `t1..t8`, `bass/mid/treb` (+ `_att`), `x`, `y`, `rad`, `ang`, `tex_ang`, `tex_zoom`, `sides` (`3..100`), `textured`, **`instance` (`0..num_inst-1`), `num_inst`**, `additive`, `thick`, `r/g/b/a` (center), `r2/g2/b2/a2` (rim), `border_r/g/b/a`. *(NO `aspectx`/`aspecty`! Pass via `q` or `reg`.)* |
| **`wave_N_per_point`** | `WaveformPerPointContext.cpp:35-71` | `time`, `fps`, `frame`, `progress`, `q1..q32`, `t1..t8`, `bass/mid/treb` (+ `_att`), **`sample` (`0.0..1.0`), `value1` (Left), `value2` (Right)**, `x`, `y`, `r`, `g`, `b`, `a`. *(NO `aspectx`/`aspecty`! Pass via `q` or `reg`.)* |

**Key EEL2 control-flow & math functions available:**
- `if(cond, true_expr, false_expr)`, `loop(count, body)`, `while(exec2(body, cond))` (or `while(cond_with_side_effects)`), `exec2(a, b)`, `exec3(a, b, c)`
- `above(a,b)`, `below(a,b)`, `equal(a,b)`, `bnot(a)`, `band(a,b)`, `bor(a,b)`
- `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `atan2`, `sqrt`, `pow`, `exp`, `log`, `log10`, `abs`, `sign`, `int`, `min`, `max`, `sigmoid`, `rand(n)`

---

## 3. The GPU Shader Environment (`warp` & `comp`, HLSL -> GLSL 330)

`libprojectM 4.1.8` wraps your `shader_body { ... }` inside `PresetShaderHeaderGlsl330.inc`, strips `sampler_state` blocks, auto-declares any `sampler_*` or `texsize_*` names it detects in your code, and transpiles HLSL to GLSL 330 via `M4::HLSLParser` + `M4::GLSLGenerator` (`MilkdropShader.cpp:332-688`).

### Every Built-In Shader Uniform & Macro (Zero Declaration Needed)

- **Coordinates:** `uv` (`float2`, warped in `warp`, linear `0..1` in `comp`), `uv_orig` (`float2`, unwarped `0..1` in `warp`), `rad` (distance from center), `ang` (angle), `aspect` (`_c0`: `.xy` aspect multiplier, `.zw` inverse), `texsize` (`_c7`: `.xy` viewport width/height in pixels, `.zw` `1/width`, `1/height`), `mip_x`, `mip_y`, `mip_avg`.
- **Time & Randomness:** `time` (wrapped every 10,000 s), `fps`, `frame`, `progress`, `rand_frame` (`float4`, fresh random per frame), `rand_preset` (`float4`, fixed random per preset load).
- **Audio:** `bass`, `mid`, `treb`, `vol`, `bass_att`, `mid_att`, `treb_att`, `vol_att`.
- **CPU-to-GPU Bridge:** `q1`..`q32` (packed into `_qa`..`_qh`), `hue_shader` (`comp` only).
- **Free Procedural Oscillators (`0..1`):**
  - `roam_cos`, `roam_sin` (4 channels at speeds `~0.33, 1.29, 5.07, 20.05 rad/s`)
  - `slow_roam_cos`, `slow_roam_sin` (4 channels at speeds `~0.005, 0.0085, 0.0133, 0.0217 rad/s`)
- **24 Free Pre-Computed 3D Rotation+Translation Matrices (`float4x3`):**
  - `rot_s1..4` (static), `rot_d1..4` (slow), `rot_f1..4` (fast), `rot_vf1..4` (very fast), `rot_uf1..4` (ultra fast), `rot_rand1..4` (random every frame).
- **Helper Macros:** `M_PI`, `M_PI_2` (note: in MilkDrop `M_PI_2` is **`2*PI = 6.283185`**, NOT `PI/2`!), `M_INV_PI_2`, `GetPixel(uv)` / `GetMain(uv)`, `GetBlur1(uv)`, `GetBlur2(uv)`, `GetBlur3(uv)`, `lum(x)`, `tex2D`/`tex2d`, `tex3D`/`tex3d`.

### Guaranteed Built-In Textures & Sampler Modes (`TextureManager.cpp`, `MilkdropNoise.cpp`)

Every `sampler_<mode>_<name>` name supports 4 hardware filter/wrap prefixes:
- `fc_` = Linear filter + Clamp to edge
- `fw_` = Linear filter + Wrap (tile)
- `pc_` = Nearest (Point) filter + Clamp to edge *(critical for exact bit-packed state buffers!)*
- `pw_` = Nearest (Point) filter + Wrap (tile) *(critical for toroidal cellular automata!)*

These 6 procedural noise textures are **always preloaded in VRAM** with zero external files required:

| Sampler Name | Dimensions | Filter Characteristics | Best Creative Use |
| :--- | :--- | :--- | :--- |
| `sampler_noise_lq_lite` | `32×32` 2D RGBA | White noise | Ultra-fast dithering, coarse jitter |
| `sampler_noise_lq` | `256×256` 2D RGBA | White noise | Stochastic raymarching jitter, grain, rain/sparks |
| `sampler_noise_mq` | `256×256` 2D RGBA | Cubic-smoothed (`64×64` lattice) | Medium organic distortion, fluid turbulence |
| `sampler_noise_hq` | `256×256` 2D RGBA | Cubic-smoothed (`32×32` lattice) | Smooth clouds, caustics, organic terrain |
| `sampler_noisevol_lq` | **`32×32×32` 3D RGBA** | 3D white volume noise (`tex3D`) | High-frequency 3D sparkle/static |
| `sampler_noisevol_hq` | **`32×32×32` 3D RGBA** | Cubic-smoothed 3D (`8×8×8` lattice, `tex3D`) | **Free hardware 3D volumetric nebulae, plasma, curl noise, and marble!** |

*(Warning: Avoid `sampler_rand00..15` or named external images like `sampler_moss1` unless an external texture pack is configured—otherwise `libprojectM` logs an undeclared identifier or substitutes a 1×1 placeholder!)*

---

## 4. Exact Audio & FFT Internals (`PCM.cpp`, `MilkdropFFT.cpp`, `Loudness.cpp`) — Stage 0 Measured

1. **Input Buffer (`AudioConstants.hpp:8`, `PCM.cpp:20-34`):**
   - `projectm_pcm_get_max_samples()` is `576` samples per channel (`12.0 ms` at `48 kHz`). Incoming float PCM (`-1..+1`) is scaled by `128.0f`.
2. **FFT Spectrum (`MilkdropFFT.cpp:37-202`, `PCM.cpp:93-109`):**
   - Applies a 2-tap moving-average low-pass filter (`0.5 * (x[i] + x[i-1])`), multiplies by a Hann window over the `576` samples, zero-pads to `1024` points, and outputs `512` magnitude bins (`spectrumLeft[0..511]`, `spectrumRight[0..511]`), scaled by `m_equalize[i] = -0.02 * ln((512 - i) / 512)`.
   - Because the time window is only `12.0 ms`, zero-padding interpolates bins to `46.875 Hz` spacing without increasing frequency resolution. The Hann window widens peaks further to a measured FWHM of `3` to `4` bins (`~141–188 Hz`) and `-20 dB` width of `4` to `7` bins (`~188–328 Hz`).
   - `m_equalize[0] = 0.0` (DC is always zero) and `m_equalize[i]` tilts high frequencies roughly `110x` higher than `100 Hz` before `PCM.cpp:102` rolls off above `16 kHz`.

### Stage 0 Measured Bin-to-Hz and Level Calibration Table (`48 kHz`, `fWaveScale=1.0`, `scaling=1.0`, `smoothing=0.0`, `a=0.0`)

| Stimulus (`amp`) | `wave_per_point` Calls | Peak Bin | Peak `value1` | 512-Bin RMS | FWHM (bins) | `-20 dB` Width (bins) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `silence` (`0.0f`) | `512` | `0` | `0.00000` | `0.000000` | `0` | `0` |
| `tone:50 Hz` (`1.0`) | `512` | `2` | `0.17428` | `0.01212` | `3` | `4` |
| `tone:80 Hz` (`1.0`) | `512` | `3` | `0.21832` | `0.01470` | `3` | `5` |
| `tone:100 Hz` (`1.0`) | `512` | `3` | `0.24556` | `0.01760` | `3` | `5` |
| `tone:150 Hz` (`1.0`) | `512` | `4` | `0.33076` | `0.02448` | `3` | `6` |
| `tone:200 Hz` (`1.0`) | `512` | `5` | `0.41744` | `0.03174` | `4` | `7` |
| `tone:300 Hz` (`1.0`) | `512` | `7` | `0.60272` | `0.04668` | `4` | `7` |
| `tone:440 Hz` (`1.0`) | `512` | `10` | `0.86108` | `0.06798` | `4` | `7` |
| `tone:1000 Hz` (`1.0`) | `512` | `21` | `1.89556` | `0.15498` | `4` | `7` |
| `tone:2000 Hz` (`1.0`) | `512` | `43` | `3.94496` | `0.31444` | `4` | `7` |
| `tone:4000 Hz` (`1.0`) | `512` | `85` | `> 4.0` | `0.64166` | `4` | `7` |
| `tone:8000 Hz` (`1.0`) | `512` | `171` | `> 4.0` | `1.27926` | `4` | `7` |
| `tone:12000 Hz` (`1.0`) | `512` | `256` | `> 4.0` | `1.78560` | `5` | `7` |
| `tone:16000 Hz` (`1.0`) | `512` | `341` | `> 4.0` | `1.99978` | `4` | `7` |
| `tone:20000 Hz` (`1.0`) | `512` | `427` | `> 4.0` | `1.68954` | `4` | `7` |
| `tone:1000 Hz` (`0.1`, `-20 dBFS`) | `512` | `21` | `0.18952` | `0.01550` | `4` | `7` |
| `tone:1000 Hz` (`0.01`, `-40 dBFS`) | `512` | `21` | `0.01896` | `0.00154` | `4` | `7` |
| `tone:1000 Hz` (`0.001`, `-60 dBFS`) | `512` | `21` | `0.00190` | `0.000155` | `4` | `7` |
| `tone:100 Hz` (`0.1`, `-20 dBFS`) | `512` | `3` | `0.02456` | `0.00176` | `3` | `5` |
| `tone:100 Hz` (`0.01`, `-40 dBFS`) | `512` | `3` | `0.00246` | `0.000176` | `3` | `5` |

*Key conclusions from this table:*
- `80 Hz` and `100 Hz` both peak at bin `3`; `50 Hz` peaks at bin `2`. You cannot separate sub-bass (`47–140 Hz`) from basslines or extract 12-bin musical chroma/chords from this 12 ms window.
- Four separable bands at `48 kHz`: **Low** (`bins 1..8`, ~`50–400 Hz`), **Low-Mid** (`bins 9..24`, ~`400–1,150 Hz`), **High-Mid** (`bins 25..85`, ~`1,150–4,000 Hz`), **Treble** (`bins 86..340`, ~`4,000–16,000 Hz`).
- Because `InitEqualizeTable` tilts FFT gain across frequency (~37 dB spread between `100 Hz` and `8 kHz`), an FFT RMS threshold (`rms < 0.00005`) opens at roughly `-51 dBFS` at `100 Hz`, `-70 dBFS` at `1 kHz`, and `-88 dBFS` at `8 kHz`. Gate silence on **time-domain `bSpectrum=0` RMS** (flat frequency response) instead, and use the **measured per-bin gain** from the sweep (which includes `PCM.cpp:102`'s 2-tap filter) rather than the `InitEqualizeTable` formula alone.
- `wave_per_point` is confirmed to execute `512/512` times when `a=0`. Because custom waves run after `per_frame` (`MilkdropPreset.cpp:93, 135`), data written into `gmegabuf` is read by `per_frame` on the **next frame** (one frame late).

3. **Why `bass`, `mid`, `treb` Are Not Raw Frequency Measurements (`Loudness.cpp:29-51`):**
   - `bass` sums bins `0..84` (`0–3.98 kHz`), `mid` sums bins `85..169` (`3.98–7.97 kHz`), `treb` sums bins `170..255` (`7.97–11.95 kHz`). Bins `256..511` are unused.
   - Each band divides current energy by a multi-second long average (`rate = 0.992` at 30 FPS), so steady tones settle back near `1.0` (Stage 0 measured `bass=1.0422` after 2.0 s of a steady 100 Hz tone). Short 1–1.5 s test stimuli distort `bass`/`mid`/`treb` unless warmed up and reset between stimuli.
   - **Silence behavior (`Loudness.cpp:49`):** When `m_longAverage < 0.001f`, `libprojectM` returns **`1.0f`**, not `0.0f`. Stage 0 measured `bass=mid=treb=1.0000` in both no-PCM and silent-PCM runs.
4. **How `wavecode_N` Exposes Raw Audio (`CustomWaveform.cpp:103-158`):**
   - With `wavecode_N_bSpectrum=1`, `samples=512`, `smoothing=0.0`, `value1` and `value2` are absolute Left/Right FFT magnitudes (`0.0` in silence).
   - **Multiplier trap (`CustomWaveform.cpp:110`):** `mult = wavecode_N_scaling * fWaveScale * (bSpectrum ? 0.15 : 0.004)`. Setting `fWaveScale=0.000` zeroes `value1` and `value2` for all custom waves. Keep `fWaveScale=1.000` and hide the default wave with `fWaveAlpha=0.000`.

---

## 5. Additional Engine Limits Verified in Stage 0

- **No logging callback in `libprojectM 4.1.8`:** None of the 10 public headers in `src/api/include/projectM-4/` (`audio.h`, `callbacks.h`, `core.h`, `debug.h`, `memory.h`, `parameters.h`, `projectM.h`, `render_opengl.h`, `touch.h`, `types.h`) export `logging.h` or `projectm_set_log_callback`. Shader compile errors only print to `std::cerr` if compiled with `#ifdef MILKDROP_PRESET_DEBUG`.
- **`GL_READ_FRAMEBUFFER` leak (`ProjectM.cpp:170`, `MilkdropPreset.cpp:153`):** `ProjectM::RenderFrame()` unbinds `GL_DRAW_FRAMEBUFFER` to `0`, but leaves `GL_READ_FRAMEBUFFER` bound to the internal pre-composite warp FBO. Always call `glBindFramebuffer(GL_READ_FRAMEBUFFER, 0)` before `glReadPixels()`.
- **Non-deterministic wall-clock time (`TimeKeeper.cpp:19`):** `TimeKeeper::UpdateTimers()` reads `std::chrono::high_resolution_clock::now()`. `projectm_set_fps()` only updates the `fps` preset variable (`parameters.h:183`). There is no C API to step `time`, so `time`-dependent presets are not bit-for-bit deterministic across runs.
- **VSync FPS vs. GPU time:** FPS with VSync ON reflects monitor refresh, not GPU cost. Use `wglSwapIntervalEXT(0)` plus OpenGL `GL_TIME_ELAPSED` timer queries to measure GPU milliseconds.

---

## 6. The 13 Silent Traps That Break AI-Generated `.milk` Presets

Every trap below is verified from `libprojectM 4.1.8` source code or Stage 0 runs:

| # | Trap | What Happens | Verified Fix / Rule |
| :-: | :--- | :--- | :--- |
| 1 | **Silent shader compile fallback** (`FinalComposite.cpp:101`, `PerPixelMesh.cpp:102`) | Invalid HLSL in `warp` or `comp` is caught silently in release builds and replaced by passthrough (`ret = GetPixel(uv)`) with `exit=0` and `GL errors=0`. | Lint HLSL before rendering; test `comp` and `warp` separately via a temporary test copy with a top-of-`shader_body` corner-pixel sentinel (handles early `return` statements; see Part 3). |
| 2 | **Missing leading backtick `` ` ``** on `warp_N=` / `comp_N=` | Re-tested in Stage 1 on FBO `0`: `libprojectM 4.1.8` compiles both with and without backticks (`PresetFileParser.cpp:96` strips them optionally). Winamp/MilkDrop 2 requires them. | Prefix every `warp_N=` and `comp_N=` line with a single backtick `` ` `` for MilkDrop 2 compatibility (not a `libprojectM 4.1.8` crash). |
| 3 | **Gaps in line numbering** (`PresetFileParser.cpp:85-91`) | Confirmed in Stage 1 re-test: skipping `comp_3` silently truncates every line after the gap and causes silent fallback to black. | Auto-number all code blocks sequentially `1..N` via a formatter, never by hand. |
| 4 | **`fWaveScale=0.000`** (`CustomWaveform.cpp:110`) | Zeroes out `value1` and `value2` for all 4 custom waveforms. | Always set `fWaveScale=1.000` and hide the built-in wave with `fWaveAlpha=0.000`. |
| 5 | **Assuming `bass == 0` in silence** (`Loudness.cpp:49`) | `bass`, `mid`, `treb` return `1.0` in silence. Checks like `above(bass+mid+treb, 0.01)` stay permanently true. | Gate silence on time-domain `bSpectrum=0` waveform RMS (flat frequency response; calibrated in Stage 2). |
| 6 | **Using `aspectx`/`aspecty` in `wave_per_point` or `shape_per_frame`** | Confirmed in Stage 1 re-test: undefined variable evaluates to `0.0`; dividing by it produces a blank screen (`max_channel=0`). | Always forward `q30 = aspectx; q31 = aspecty;` in `per_frame` (canonical register map). |
| 7 | **Relying on `bDarken`, `fGammaAdj`, `bInvert`, or `fDecay` when custom shaders exist** (`FinalComposite.cpp:43-87`) | Ignored whenever `PSVERSION_COMP > 0` (`fDecay` is ignored when `PSVERSION_WARP > 0`). | Implement decay inside `warp` and tone-mapping/black-floor inside `comp`. |
| 8 | **`GetBlur1/2/3` haze on black backgrounds** (`BlurTexture.cpp:125`) | Wide blur bleed plus `1 - exp(-ret)` lifts dark voids into grey haze. | Start with `b1n=0.22; b1x=1.0;` (canonical default) and add `max(0.0, GetBlur1(uv) - blur1_min)` in `comp`, plus a black-floor `smoothstep`. |
| 9 | **`M_PI_2` macro confusion** (`PresetShaderHeaderGlsl330.inc:2`) | In MilkDrop, `M_PI_2` is `2*PI` (`6.283185`), not `PI/2`. | Never use `M_PI_2` for `PI/2`; write explicit `1.5707963` or `6.2831853`. |
| 10 | **Color wrap-around (`color_modulo`) in waves/shapes** (`CustomShape.cpp:165`) | Setting `r = 1.1` wraps modulo `1.0` back to `0.1` instead of clamping to `1.0`. | Always wrap wave/shape `r, g, b, a` in `min(1.0, max(0.0, ...))`. |
| 11 | **HLSL `sampler_state { ... }` blocks or `sampler_randXX`** (`MilkdropShader.cpp:618`) | Breaks `hlslparser` or substitutes a 1×1 placeholder when no external texture folder exists. | Never write `sampler_state` blocks; only use built-in samplers (`sampler_main`, `sampler_blur1..3`, `sampler_noise_*`, `sampler_noisevol_*`). |
| 12 | **Heavy `num_inst` CPU draw loops** (`CustomShape.cpp:133`) | `shapecode_N_num_inst > 500` runs thousands of CPU EEL2 evaluations and GL draw calls per frame. | Keep total enabled `num_inst <= 100` (Light) or `<= 250` (Medium); measure GPU time with `GL_TIME_ELAPSED`. |
| 13 | **Wave & Shape Y-Flip (+ Wave Aspect Scaling) vs. `comp`** (`MilkdropPreset.cpp:149`, `CustomWaveform.cpp:170-171`) | `MilkdropPreset.cpp:149` Y-flips the warp+shapes+waves FBO before `comp` reads `sampler_main`. In addition, `CustomWaveform` scales `(x, y)` around `0.5` by `(invAspectX, invAspectY)`, whereas `CustomShape` does not scale `(x, y)` center. Uncorrected waves/shapes render upside-down (and waves vertically stretched at 16:9) relative to `comp`. | Use one exact conversion rule to hit target `comp` screen coordinate `(u, v)` (where `v = 0` is top, `v = 1` is bottom):<br>• **`comp` shader:** sample at `(u, v)`.<br>• **Custom Shapes (`shape_N_per_frame`):** `x = u; y = 1.0 - v;` (Y-flipped, no aspect division on center).<br>• **Custom Waves (`wave_N_per_point`, with `q30 = aspectx = invAspectX`, `q31 = aspecty = invAspectY`):** `x = 0.5 + (u - 0.5) / q30; y = 0.5 - (v - 0.5) / q31;`. |

### Trap #13 Empirical Verification (`yflip_mapping_test.milk`, `1280×720`, `invAspectX = 1.0`, `invAspectY = 1.7778`)

| Element | Preset Input | Measured PNG `(px, py)` (`py=0` top) | Measured Screen `(u, v)` | Formula Check |
| :--- | :--- | :---: | :---: | :--- |
| `comp` green marker | `uv = (0.30, 0.25)` | `(383.0, 179.0)` | `(0.2992, 0.2486)` | `u = uv.x`, `v = uv.y` |
| Custom Shape (blue) | `x = 0.70, y = 0.25` | `(895.0, 539.0)` | `(0.6992, 0.7486)` | `u = x`, `v = 1.0 - y` (`0.7500`) |
| Custom Wave (red) | `x = 0.30, y = 0.25` | `(383.0, 679.5)` | `(0.2992, 0.9437)` | `v = 0.5 + (0.5 - 0.25) * 1.7778 = 0.9444` |
| **`PSVERSION_COMP=0`** (`verify_trap13_followups.py`) | Wave `(0.30, 0.25)`, Shape `(0.70, 0.25)` | Wave `(383.3, 680.5)`, Shape `(895.5, 539.5)` | Wave `(0.2994, 0.9451)`, Shape `(0.6996, 0.7493)` | Identical Y-flip & aspect scaling with no `comp` shader |
| **`warp` feedback** (`GetPixel(uv + (0, +0.15))`) | Shifted copy -> Green | Wave `dv = -0.1460`, Shape `dv = -0.1541` | Both shift **upward** by `0.15` | `warp` `uv.y` runs top-to-bottom (`0` top, `1` bottom), matching `comp` |
| **Unified rule (`16:9` / `4:3` / `1:1`)** | Target Wave `(0.25, 0.20)`, Shape `(0.75, 0.20)` | `1280×720`, `960×720`, `720×720` | Max err `0.0014` (`<= 1 px`) on all 3 | Confirmed across `16:9`, `4:3`, and `1:1` (clamp wave `r,g,b,a <= 0.99`) |
