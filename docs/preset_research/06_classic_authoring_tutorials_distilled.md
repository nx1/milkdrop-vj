# Classic MilkDrop Authoring Tutorials — Reusable Guide for Future LLM Sessions

**Sources distilled:**
1. `tutorial_beginners.txt` — *Beginners Guide to MilkDrop Preset Writing* (Rovastar & Krash, contributors Unchained & Geiss, v1.6, 2002)
2. `tutorial_guiessworks.txt` — *MilkDrop 2 Preset Authoring Guide* (Ryan Geiss, official technical specification)

**Writing standard:** ISO 24495-1 (Plain Language).  
**Purpose:** Capture every durable engineering rule, shader technique, coordinate invariant, and quality-assurance check from the two classic tutorials, with explicit callouts where modern **`libprojectM 4.1.8`** or our project rules differ from 2002/DX9 MilkDrop.

---

## 1. Variable Pools, Persistence, and `q1`–`q32` / `t1`–`t8` Data Flow

Understanding scope rules prevents silent zero-value bugs and frame-to-frame state corruption:

- **Static menu variables reset every frame:** Built-in parameters (`zoom`, `rot`, `dx`, `dy`, `sx`, `sy`, `cx`, `cy`, `warp`, `decay`, `wave_r/g/b/x/y/a`, borders, motion vectors) reset to their header values at the start of every frame before `per_frame` runs.
- **User variables persist only inside their own pool:** MilkDrop maintains **three isolated variable pools** where user-defined variables persist across frames:
  1. `per_frame_init` + `per_frame`
  2. Each custom wave's `init` + `per_frame`
  3. Each custom shape's `init` + `per_frame`
  - You **cannot** read a user variable created in one pool from another pool.
  - Treat user variables inside `per_vertex` and custom wave `per_point` as **scratch only** (no dedicated init section).
- **Never shadow built-in names:** Avoid naming local variables `cx`, `cy`, `sx`, `sy`, `dx`, `dy`, `rot`, `zoom`, or `warp` in `per_frame` — writing to them silently alters the engine's mesh transform.
- **How `q1`–`q32` work ("sticky" init defaults):**
  - Values written to `q1..q32` in `per_frame_init` become the reset baseline at the start of every frame's `per_frame`.
  - Values written in `per_frame` flow downstream to `per_vertex`, custom shapes, custom waves (`per_frame` and `per_point`), and pixel shaders (`q1..q32` or packed `float4` uniforms `_qa`..`_qh`), then reset to the `per_frame_init` baseline on the next frame.
  - **Do not write to `q1..q32` inside `per_vertex`** unless you intentionally want values carrying from vertex to vertex.
  - **Writing to `q1..q32` inside custom wave/shape `init` goes nowhere** — initialize user variables or `t1..t8` there instead.
- **How `t1`–`t8` work:** Private bridge variables for each custom wave and custom shape (`init` → `per_frame` → wave `per_point`, carrying point-to-point inside `per_point` for recursive curves or running filters).

---

## 2. Performance & CPU/GPU Work-Split Rules

1. **Per-Vertex Maxim:** *"If a `per_vertex` equation does not use `{x, y, rad, ang}`, move it to `per_frame` and pass the result via `q1..q32`."*
2. **Per-Pixel Maxim:** *"Any calculation that produces the same value for every pixel (especially `sin()`, `cos()`, `pow()`, or matrix setup) belongs in `per_frame` → `q1..q32` (`_qa`..`_qh`), never inside `warp` or `comp`."*
3. **Low-frequency motion on CPU, high-frequency on GPU:** Put smooth screen-wide warps in `per_vertex` (runs on a coarse mesh); reserve `warp` pixel shaders for per-pixel detail.
4. **Pre-invert repeated divisions in EEL2:** Multiplication is much faster than division (`inv = 1 / val; ... * inv`), and writing `0.1 * sin(ang)` instead of `sin(ang) / 10` makes amplitude ranges immediately obvious.
5. **Respect texture cache locality (avoid massive zoom-outs):** Never tile or minify textures (especially `noise_mq` / `noise_hq`) at extreme UV frequencies — it thrashes the GPU texture cache.
   - Use **`noise_lq`** (`256×256`) or **`noise_lq_lite`** (`32×32`) for 1:1 pixel dithering.
   - Use **`noise_mq`** (`64×64` cubic) and **`noise_hq`** (`32×32` cubic) **only when zoomed in / magnified**.
6. **Minimize heavy shader ops inside loops:** `saturate()`, `*2/*4/*8`, `/2,/4,/8`, and multiply-add are essentially free. `sin()`, `cos()`, `atan2()`, `cross()`, and divergent `if` blocks are heavier — hoist invariant math out of loops and prefer algebraic blends over branches.
7. **Lazy blur passes (`Blur1`–`Blur3`):** `Blur1`, `Blur2`, and `Blur3` are only computed if sampled and used in final `ret`. `Blur2` builds on `Blur1`, and `Blur3` builds on `Blur2`, so `Blur1` is the cheapest and `Blur3` the most expensive.
8. **Dead code is stripped:** Setting `ret += tex2D(sampler_x, uv).xyz * 0;` optimizes away completely (the texture is neither sampled nor bound).

---

## 3. Coordinate Systems, Aspect Ratio, and Motion Craft

- **Y-Axis Direction Asymmetry (critical — matches our verified Trap #13):**
  - `per_vertex` (`x, y`) and rotation center (`cx, cy`): `y = 0` is **top**, `y = 1` is **bottom**.
  - `wave_y`, custom shape `y`, and custom wave `per_point` `y`: `y = 0` is **bottom**, `y = 1` is **top**.
- **Built-in `ang` Seam Artifact:** Vertex-interpolated `ang` wraps discontinuously (`0 ↔ 2π`) at 9 o'clock and distorts near the screen center. In shaders where exact polar angle matters, compute it from unwarped `uv`:
  ```hlsl
  float2 uv2 = (uv - 0.5) * aspect.xy;
  float better_ang = atan2(uv2.y, uv2.x);
  float better_rad = length(uv2);
  ```
- **Aspect-Ratio Hygiene (always verify `16:9`, `4:3`, and `1:1`):**
  - **Goal:** Fit the preset to the long axis and crop the short axis without stretching circles or warps.
  - **In EEL2 (`per_frame`/`per_vertex`):** Multiply offsets by `aspectx` / `aspecty` *(cross-check with our Trap #6 and Trap #13 rules in `01_milkdrop_engine_anatomy_projectm_418.md`)*.
  - **In shaders:** Multiply texture UVs AND **every UV warp delta** by `aspect.xy` (or `aspect.zw` to fit completely inside and tile the other axis). Forgetting `aspect.xy` on a warp delta squishes motion on widescreen monitors.
- **Sensible Motion Ranges & `dx`/`dy` Mastery:**
  - `zoom`: `0.9..1.1` (default `1.0`); `rot`: `-0.1..0.1` (default `0.0`); `dx`/`dy`: very sensitive (`~±0.01`).
  - `zoomexp > 1` zooms outer edges faster (forward depth rush); `zoomexp < 1` zooms center faster (spherical bulge).
  - **Master `dx` and `dy`:** All motion abstractions (`zoom`, `rot`, `warp`) are special cases of `dx`/`dy`. Stripping built-in motion and driving `dx`/`dy` directly from `{x, y, rad, ang}` gives exact mathematical control (e.g. `Cruzin'`: `du=(x-cx)*2; dv=(y-cy)*2; q=0.01*pow(du*du+dv*dv,1.5); dx=q*du; dy=q*dv;`).
  - **Avoid legacy `warp` parameter:** The fixed-function `warp` swirl easily overpowers intentional motion with generic swirling blocks.
  - **Motion Vectors as a visual debugger:** Temporarily turning on `mv_a = 1` overlays velocity arrows showing the exact flow field of your `per_vertex` equations.

---

## 4. High-Value Shader Craft Tricks (from `tutorial_guiessworks.txt`)

1. **Hybrid Decay for 8-Bit Feedback (`GL_RGBA8`, step `≈ 0.004`):**
   - Pure multiplicative decay (`ret *= 0.99`) stalls at dark grey because 8-bit quantization stops reducing low values.
   - Pure subtractive decay (`ret -= 0.004`) reaches exact black cleanly, sometimes too abruptly.
   - **Recommended hybrid:**
     ```hlsl
     ret = (ret - 0.002) * 0.99;
     ```
2. **Random Error-Diffusion Dithering (fights 8-bit banding & stalls):**
   - Tile `sampler_noise_lq` 1:1 to canvas pixels and shift by `rand_frame.xy` every frame so no static noise imprint builds up:
     ```hlsl
     float2 uv_noise = uv_orig * texsize.xy * texsize_noise_lq.zw + rand_frame.xy;
     float4 noiseVal = tex2D(sampler_noise_lq, uv_noise);
     ret += (noiseVal.xyz * 2.0 - 1.0) * 0.01;
     ```
3. **High-Precision Selective Glow (`blur1_min` / `blur1_max`):**
   - Raising `blur1_min` (e.g. `0.5`–`0.7`) in `per_frame` clips dark background pixels out of `Blur1` and packs only the bright highlights into the full 8-bit range (2×–3× precision). Subtract it back when adding glow:
     ```hlsl
     ret += (GetBlur1(uv) - blur1_min) * 2.0;
     ```
4. **Edge Detection & Organic "Skin Dots" Feedback:**
   - Crisp outline filter in `comp`: `ret = abs(tex2D(sampler_main, uv).xyz - GetBlur1(uv)) * 4.0;`
   - Applying a mild version inside `warp` breaks up flat white zones into organic leopard/fish-like spots and reaction-diffusion stripes.
5. **Auto Center Darkening (prevents white blowout at any moving zoom origin):**
   - Stationary zoom centers have `length(uv - uv_orig) ≈ 0`. Dampen them automatically in `warp`:
     ```hlsl
     ret *= 0.97 + 0.03 * saturate(length(uv - uv_orig) * 200.0);
     ```
6. **Soft Max / Screen Blend (seam-free layering for `[0..1]` colors):**
   - Replace discontinuous `max(a, b)` with smooth `a + b - a * b`.
7. **Fast Saturation Boost via `lum()`:**
   - `col = lerp(lum(col), col, 2.0);` (built-in `lum(a) = dot(a, float3(0.32, 0.49, 0.29))`).
8. **Underused Built-In 3D Noise Volumes & Smooth Animation Uniforms:**
   - **3D Volume Noise (`tex3D`):** `sampler_noisevol_lq` (`32×32×32`) and `sampler_noisevol_hq` (`8×8×8` cubic) give smooth 3D clouds, caustics, and organic turbulence without manual 3D hash loops.
   - **Sampler Filter/Wrap Prefixes:** `sampler_fw_*` (bilinear+wrap, default), `sampler_fc_*` (bilinear+clamp), `sampler_pw_*` (point+wrap), `sampler_pc_*` (point+clamp).
   - **Pre-built smooth oscillators & `float4x3` rotation matrices:** `slow_roam_cos/sin`, `roam_cos/sin`, `rot_s1..4` (static random per preset), `rot_d1..4`, `rot_f1..4`, `rot_vf1..4`, `rot_uf1..4`, `rot_rand1..4`. *(Warning: never feed raw `time` directly into dynamic rotations — large `time` values turn chaotic.)*
9. **Hardware Feedback Fractals via Textured Custom Shapes:**
   - Setting `textured = 1` on custom shapes (`num_inst` up to `1024`) maps the previous frame onto rotated/scaled polygons (`tex_zoom`, `tex_ang`), enabling real-time IFS fractals (`Geiss - Feedback` pattern).

---

## 5. Animation, Color, and Beat-Detection Idioms

- **Non-repeating organic color & motion cycling:** Combine two staggered sine waves with incommensurate multipliers (`0.60*sin(0.823*time) + 0.40*sin(0.916*time)`) and use different rates per R/G/B channel so colors never lock into greyscale.
- **Avoid `bMaximizeWaveColor=1` for dark palettes:** It scales RGB up until at least one channel equals `1.0`, making dark moody colors impossible.
- **Avoid `sin(progress)`:** `progress` speed varies with auto-change timers and freezes completely when preset lock is active.
- **Classic `_thresh` Exponential-Decay Beat Detector (`Shift` walkthrough):**
  ```eel
  bass_thresh = above(bass_att, bass_thresh) * 2
              + (1 - above(bass_att, bass_thresh)) * ((bass_thresh - 1.3) * 0.96 + 1.3);
  ```
  *(Branchless EEL2 idiom for peak-and-decay thresholding; in our presets, upgrade `* 0.96` to wall-clock `exp(-dt * k)` so decay speed is identical at 30, 60, and 144 FPS, and prefer our calibrated 4-band FFT + time-domain silence gate for frequency-selective visuals.)*

---

## 6. Classic Guide vs. Modern `libprojectM 4.1.8` & Project Rules (Watch-Outs)

Future LLM sessions should keep these exact differences in mind so outdated 2002/DX9 advice never causes regressions:

| Classic Tutorial Statement | Reality in `libprojectM 4.1.8` / Our Workflow |
| :--- | :--- |
| Raising `fGammaAdj` or enabling Video Echo slows FPS by ~50%. | Applies only to MilkDrop 1 fixed-function presets. Once `PSVERSION_COMP >= 2` is present, `comp` replaces fixed-function gamma and video echo completely. |
| `bass`, `mid`, `treb` reflect silence naturally; `decay` / `bass_thresh` use per-frame `* 0.96`. | In `libprojectM 4.1.8`, `bass`/`mid`/`treb` return **`1.0` in silence** (`Loudness.cpp:49`). Always use our flat time-domain silence gate (`bSpectrum=0`, `rms > 0.00005`) and wall-clock `dt` (`exp(-dt * k)`) so behavior matches across 30/60/144 FPS. |
| Presets start clean or fade via `fDecay`. | `libprojectM` preserves the **previous preset's framebuffer in `sampler_main`** on load. Pure analytical `comp` (`PSVERSION_WARP=0`, no `sampler_main` reads) guarantees zero ghosting; feedback presets that must start clean should clear `warp` for the first 2–3 frames. |
| `tutorial_guiessworks.txt` lists `sin(a) -> cos(a)` and `cos(a) -> sin(a)` (lines 1184–1186), and `exp`/`log` as base-2. | The `sin`/`cos` descriptions are a typo in the original guide. In HLSL→GLSL (`libprojectM`), `exp`/`log` are base-`e` (use `exp2`/`log2` or `pow(2.0, x)` if base-2 is needed). |
| `monitor = var;` with `N` key for debugging; disk textures in `winamp\plugins\milkdrop2\textures`. | `milkdrop_editor.py` runs headless verification without Winamp's `N` HUD; use our CSV/PNG readback and contact sheets instead. Keep presets self-contained (zero external disk textures required for `presets/custom/`). |
| Avoid Shader Model 3 because half of GPUs lack it (2007 advice). | Modern GPUs fully support `PSVERSION=3` (`PSVERSION_COMP=3`); our real budget is measured `GL_TIME_ELAPSED` ms at `1280×720` with VSync OFF (aim for `<= 4–5 ms` on laptop RTX 3000). |
