# MilkDrop Editor Project — Continuous Notes

> **Where We Are Now (Updated 2026-12-19 — Stage 0 Calibration Complete; Contradictions Resolved)**
> - **Lightweight Editor (`milkdrop_editor.py` -> `milkdrop_editor.exe`):** Pure-Python (`ctypes` + Win32 + WGL OpenGL + `glew32.dll` + `projectM-4.dll`). Stage 0 extended `--verify-seconds` with synthetic PCM injection (`projectm_pcm_add_float`), `GL_READ_FRAMEBUFFER` reset to FBO `0`, pure-black % readback, `GL_TIME_ELAPSED` GPU timing, and a `bass`/`mid`/`treb` probe.
> - **Stage 0 Audio Findings (`libprojectM 4.1.8`):** In both no-PCM and explicit silent-PCM runs, `libprojectM` returns `bass=1.0000, mid=1.0000, treb=1.0000` (not `0.0`), so Preset 3's fake-sine fallback never ran. The earlier Entry 2 note claiming `0.0` was unmeasured and incorrect.
> - **Three Custom Presets (Stage 0 Measured Baselines, `1280×720`, VSync OFF, *provisional, laptop-limited*):**
>   1. `presets/hydrogen_atom_orbitals.milk` — `pure_black_pct=0.00%`, `coverage=100.00%`, `mean_luma=0.3523`, GPU `0.956 ms` mean. Needs background fix (Stage 1).
>   2. `presets/lorentz_attractor.milk` — `pure_black_pct=67.93%`, `coverage=32.07%`, `mean_luma=0.0506`, GPU `0.451 ms` mean. Passed visual review.
>   3. `presets/freq_percentile_32bpm.milk` — `pure_black_pct=67.10%`, GPU `0.489 ms` mean. Failed frequency detection; awaiting sign-off on 3-line percentile spec before Stage 2 rebuild.
> - **Active Rules:** Light-load mode (`1280×720` default, `<= 60s` runs, all laptop benchmarks labeled *provisional, laptop-limited*), ISO 24495-1 plain language, no silent workarounds, never hide errors.

> **Writing standard:** All entries in this notebook follow **ISO 24495-1 (Plain Language)**.
> Every entry must be:
> 1. **Relevant:** Focus only on facts, decisions, failures, measurements, and next actions that help move the project forward.
> 2. **Findable:** Use dated headings, short sections, tables, and bullet lists.
> 3. **Understandable:** Use plain English, short sentences, active voice, and explain technical terms.
> 4. **Usable:** State clearly what changed, what worked, what failed, and what happens next.

---

## Project Goal (Always Visible)

Build an **as-lightweight-as-possible MilkDrop (`.milk`) preset editor** (`milkdrop_editor.py` packaged as `milkdrop_editor.exe`) for Windows, powered by **`libprojectM 4.1.8`**, and author custom black-background MilkDrop presets tailored to the user's live VJ taste.

- **Target hardware:** Dell Precision 7740 laptop — Windows 11 Pro `25H2` (Build `26300`, 64-bit), NVIDIA Quadro RTX 3000 (6 GB VRAM, OpenGL `4.6.0 NVIDIA 596.58`).
- **Workspace root:** ``<repo-root>`\`
- **Reference VJ project:** `C:\dev\vj\` (source of `projectM-4.dll`, `glew32.dll`, `playlists.json`, and 9,810 `.milk` presets).

---

## Entry 1 — 2026-12-19: Environment Discovery, Lightweight `milkdrop_editor.py`, and Standalone `milkdrop_editor.exe`

### What We Did
- Checked workspace files in ``<repo-root>`\`:
  - Read `mikdropVJ_user_perspective.txt` (user workflow, hardware, rules, 351 favorites, `libprojectM 4.1.8`).
  - Read `PROJECT_NOTES.md` (redirect note pointing to `C:\dev\vj\docs\PROJECT_NOTES.md`).
  - Confirmed ``<repo-root>`\mikdrop` did not exist on disk.
- Inspected `C:\dev\vj\` to reuse the already-compiled `libprojectM 4.1.8` binaries and C API headers:
  - `C:\dev\vj\target\release\projectM-4.dll` (`772,608` bytes)
  - `C:\dev\vj\target\release\glew32.dll` (`504,832` bytes)
  - Headers in `C:\dev\vj\vcpkg_installed\x64-windows\include\projectM-4\` (`core.h`, `render_opengl.h`, `parameters.h`, `callbacks.h`)
  - Read `C:\dev\vj\src\deck.rs` and confirmed a critical Windows invariant: **`glewInit()` from `glew32.dll` MUST be called once on an active OpenGL context before `projectm_create()`**, otherwise `projectM-4.dll`'s internal OpenGL function pointers remain null and immediately crash with `0xC0000005`.
- Checked installed Python environments:
  - No working system Python was installed (`python` pointed to the Microsoft Store stub; `%USERPROFILE%\anaconda3` lacked `python.exe`; `%USERPROFILE%\PycharmProjects\track\venv` pointed to a missing Visual Studio Python 3.7 path).
- Installed Python and PyInstaller (step-by-step log below).
- Wrote `black.milk` (`1,137` bytes) — a valid MilkDrop 2.x preset (`MILKDROP_PRESET_VERSION=201`) with waveform, borders, and motion vectors disabled, `fDecay=0.000`, and `warp`/`comp` outputting `float3(0.0, 0.0, 0.0)`.
- Wrote `milkdrop_editor.py` (`31,002` bytes) using **zero third-party runtime packages**:
  - Native Win32 window (`user32.dll`), WGL OpenGL context (`gdi32.dll`, `opengl32.dll`), VSync via `wglSwapIntervalEXT(1)`, and native Windows Open/Save file dialogs (`comdlg32.dll`) all called directly via `ctypes` with explicit 64-bit-safe `argtypes`/`restype` prototypes.
  - Loads `glew32.dll` and `projectM-4.dll` directly via `ctypes.CDLL`, calls `glewInit()`, creates the `projectM` handle, locks preset auto-switching (`projectm_set_preset_locked(..., True)`), disables hard cuts, and registers `projectm_set_preset_switch_failed_event_callback` so preset compile/parse errors are never hidden.
  - Polls the active `.milk` file's modification time (`mtime`) every `0.25 s` for live hot-reload on save.
  - Keyboard shortcuts: `E` (open active `.milk` in Notepad / `$EDITOR`), `R` (manual reload), `O` (open another `.milk`), `N` (create new black `.milk`), `Esc` (quit).
  - Diagnostic CLI flags: `--width`, `--height`, `--verify-seconds <N>` (renders for `N` seconds, checks `glGetError()`, reads back framebuffer RGB pixels via `glReadPixels`, and exits), and `--log <path>`.
- Packaged `milkdrop_editor.py` into a single-file windowed executable `milkdrop_editor.exe` (`7.75 MB`) using PyInstaller, bundling `projectM-4.dll` and `glew32.dll`.

### Tools Installed (Step-by-Step Log)

| Step | Tool | Version | Path | Result |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Python 3.12 (`winget install --id Python.Python.3.12 --scope user`) | `Python 3.12.10` (64-bit) | `%USERPROFILE%\AppData\Local\Programs\Python\Python312\python.exe` | **Success** |
| 2 | PyInstaller (`pip install --upgrade pyinstaller`) | `6.22.3` | `%USERPROFILE%\AppData\Local\Programs\Python\Python312\Lib\site-packages\PyInstaller` | **Success** |

### Bugs Caught & Fixed During Packaging
1. **Excluded stdlib module crashed `--windowed` `.exe` on launch:**
   - First PyInstaller build (`7.48 MB`) excluded `email` alongside `tkinter`/`unittest`/etc.
   - Launching `milkdrop_editor.exe` failed with PyInstaller's `Unhandled exception in script` dialog because `importlib.metadata` imports `email` at top level (`warn-milkdrop_editor.txt` confirmed: `excluded module named email - imported by importlib.metadata (top-level)`).
   - **Fix:** Removed `email`, `http`, `xml`, and `urllib` from `--exclude-module` (kept excluding `tkinter`, `unittest`, `pydoc`, `doctest`, `sqlite3`, `ssl`, `asyncio`, `multiprocessing`). Also guarded `print()` calls against `sys.stdout is None` / `sys.stderr is None` in `--windowed` mode.
   - Rebuilt `milkdrop_editor.exe` (`7.75 MB`) cleanly.

### Verification Measurements (`milkdrop_editor.exe` — *Provisional, Laptop-Limited*)

All tests ran at `1280×720` on NVIDIA Quadro RTX 3000 (`OpenGL 4.6.0 NVIDIA 596.58`, `libprojectM 4.1.8`):

| Test Target | Exit Code | Frames / Duration | Avg FPS | GL Errors | Max RGB Channel | Non-Black RGB Channels (of 2,764,800) | Result |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| `black.milk` (default) | `0` | `123` / `2.29 s` | `53.8` | `0` | `0` | `0` (`0.0%`) | **Pass** — pure black rendered through `projectM` |
| `01_Fractal_suksma - breathing antigaia nethereal latticerations.milk` (control) | `0` | `123` / `2.25 s` | `54.7` | `0` | `253` | `541,351` (`19.6%`) | **Pass** — proves `projectM` executes real `.milk` shaders |

---

## Entry 2 — 2026-12-19: Favorites Analysis, Three Custom Presets, and User Visual Review

### 1. Analysis of All 351 Favorited Presets (`C:\dev\vj\playlists.json`)
- Scanned all `351` entries under `favorites` in `C:\dev\vj\playlists.json` (`351` found on disk in `C:\dev\vj\presets\`, `0` missing).
- **Measured feature breakdown across all 351 favorites:**
  - `per_frame` equations: `346` (`98.6%`)
  - Audio reactivity: `bass` `328` (`93.4%`), `treb` `312` (`88.9%`), `mid` `301` (`85.8%`)
  - `q` variables: `277` (`78.9%`)
  - `comp` shader: `269` (`76.6%`); `warp` shader: `266` (`75.8%`)
  - `GetBlur1`/`GetBlur2` glow halos: `232` (`66.1%`)
  - Custom waves (`wavecode_N_enabled=1`): `226` (`64.4%`, avg `1.83` waves/preset)
  - Custom shapes (`shapecode_N_enabled=1`): `225` (`64.1%`, avg `1.48` shapes/preset)
  - `per_pixel` equations: `174` (`49.6%`)
  - `bAdditiveWaves=1`: `157` (`44.7%`)
  - `megabuf`/`gmegabuf`: `29` (`8.3%`)
- **Dark-background & post-process signals:**
  - `bDarken=1`: `176` (`50.1%`); `bBrighten=1`: `56` (`16.0%`); `bSolarize=1`: `12` (`3.4%`); `bInvert=1`: `11` (`3.1%`).
  - `fDecay`: min `0.000`, p25 `0.935`, median `0.960`, p90 `1.000`.
  - `fGammaAdj`: min `0.160`, median `1.210`, max `4.990`.
  - Shader versions: `PSVERSION=2` (`169`), `PSVERSION=3` (`107`), none (`75`).
- **Top authors in favorites:** `suksma` (`61`), `EoS` (`38`), `martin` (`15`), `$$$ Royal` (`14`), `shifter` (`13`), `amandio c` (`11`), `LuxXx` (`10`), `Tripgnosis` (`8`), `Flexi` (`6`), `EVET` (`6`).
- **Top title keywords:** `glow` (`32`), `star` (`18`), `orb` (`9`), `fractal` (`8`), `beat` (`7`), `fire` (`6`), `eq` (`4`), `black` (`4`), `dark` (`4`), `worm` (`3`), `neon` (`3`).

### 2. Bugs Caught During Initial Preset Authoring (Before User Review)
On the first verification run of the three new presets, pixel readback caught **zero/near-zero output** (`non_black_channels=3` on `hydrogen_atom_orbitals`, `0` on `lorentz_attractor`, `0` on `freq_percentile_32bpm`) despite `exit=0` and `GL errors=0`. Two MilkDrop format bugs caused this:
1. **Missing leading backtick (`` ` ``) on `warp_N=` and `comp_N=` shader lines:** In MilkDrop 2.x `.milk` files, every HLSL shader line must begin with a backtick (e.g., ``comp_1=`shader_body``). Without the backtick, `libprojectM` skipped the custom `warp` and `comp` shaders.
2. **Using `aspectx` / `aspecty` directly inside `wave_N_per_point`:** `aspectx` and `aspecty` are `per_frame` variables, not built-in `wave_per_point` variables. Inside `wave_per_point` they evaluated to `0.0`, so dividing by `aspectx` produced `NaN`/`Inf` coordinates for every wave vertex.
- **Fix applied:** Added leading backticks to all `warp_N=` and `comp_N=` lines, passed `q20 = aspectx; q21 = aspecty;` from `per_frame` into `wave_per_point`, and flattened multi-line `loop(...)` calls onto single lines.

### 3. Automated Smoke Test After Format Fixes (**SUPERSEDED** — Affected by `GL_READ_FRAMEBUFFER` Pre-Composite Bug and VSync-Capped FPS)

> **Superseded (2026-12-19, Stage 1):** The table below was captured before `milkdrop_editor.py` reset `GL_READ_FRAMEBUFFER` to FBO `0`, so it read `libprojectM`'s internal pre-composite warp buffer instead of the final screen, and its FPS numbers were VSync-capped. Use the Stage 1 60-FPS FBO-`0` baseline table in Entry 4 instead.

| Preset | Exit Code | Frames / Duration | Avg FPS | GL Errors | Max RGB | Non-Black Channels (of 2,764,800) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| `presets/hydrogen_atom_orbitals.milk` | `0` | `124` / `2.22 s` | `55.9` | `0` | `192` | `185,757` (`6.7%`) |
| `presets/lorentz_attractor.milk` | `0` | `124` / `2.20 s` | `56.2` | `0` | `255` | `384,048` (`13.9%`) |
| `presets/freq_percentile_32bpm.milk` | `0` | `123` / `2.21 s` | `55.7` | `0` | `255` | `468,264` (`16.9%`) |

### 4. What We Tried in Each Preset & User Visual Review Results

#### Preset 1: `presets/hydrogen_atom_orbitals.milk` — **User Verdict: Good, but needs a pure black background**
- **What we tried:**
  - `comp` shader (`PSVERSION_COMP=3`) running a 13-slice (`i = -6..6`) 3D volumetric integration through analytic hydrogenic wavefunctions ($2p_z$, $3d_{z^2}$, $3d_{xz}$, $4f_{z^3}$) rotated by yaw/pitch (`q2`, `q3`, `q4`, `q8`), phase-colored cyan ($+\psi$) vs. magenta-coral ($-\psi$), plus a glowing nucleus pinpoint (`exp(-dot(p, p) * 140.0)`).
  - `wavecode_0` (`384` additive dots) drawing orbiting electron-cloud samples with `warp` decay `ret = GetPixel(uv) * 0.86` and `comp` bloom `GetBlur1(uv) * 0.75`.
- **Why the background was not pure black:**
  - `fGammaAdj=1.350` combined with `GetBlur1(uv) * 0.75` and `1.0 - exp(-ret * 1.45)` lifted faint wide-radius probability tails and blur bleed above `0.008`, leaving a dim haze instead of a crisp `#000000` void around the orbitals.
  - **What to change next:** Remove or sharply tighten `GetBlur1` background bleed, set `fGammaAdj=1.000`, and apply a clean probability floor / black-level gate (e.g., `smoothstep` on `prob` or a higher black floor after tone mapping) so everything outside the orbital lobes and electron dots is strictly `RGB(0, 0, 0)`.

#### Preset 2: `presets/lorentz_attractor.milk` — **User Verdict: Good**
- **What we tried:**
  - Pre-warmed (`600` steps) + live `3`-substep RK2 midpoint integration of the Lorenz ODE ($\sigma=10$, $\rho=28$, $\beta=8/3$) in `per_frame_init` / `per_frame`, stored in a `512`-point `gmegabuf` ring buffer.
  - `wavecode_0` (`512` samples, thick additive ribbon) rendering the primary trajectory in cyan-to-magenta-white (speed-colored), and `wavecode_1` rendering a slightly perturbed trajectory (`lx2 = 0.1005`) in amber-gold to show chaotic divergence.
  - `warp` decay `0.90` and `comp` bloom (`GetPixel * 1.15 + GetBlur1 * 0.85 + GetBlur2 * 0.45`) with filmic tone curve.

#### Preset 3: `presets/freq_percentile_32bpm.milk` — **User Verdict: Complete failure — frequency detection is not working**
- **What we tried:**
  - Allocated `112`-slot ring buffers in `gmegabuf` (`112` frames at `60 FPS` $\approx$ `1.867 s` $\approx$ 1 beat at `32 BPM`) for `bass`, `mid`, `treb`, and their mean.
  - Counted empirical rank via `loop(112, ...)` each frame to compute `0–100` percentiles (`q11`, `q12`, `q13`, `q14`), mapping `0–25` to blue, `25–75` to emerald green, and `75–100` to red-amber across three concentric rings (`wavecode_0..2`) and a bottom rolling timeline (`wavecode_3`).
  - Added a silent-input fallback: `has_aud = above(bass + mid + treb, 0.01)` that substituted synthetic sine waves whenever `bass + mid + treb <= 0.01`.
- **Root-Cause Failure Analysis (Why Frequency Detection Completely Failed):**
  1. **`milkdrop_editor.exe` has NO audio input at all (primary failure):** `milkdrop_editor.py` never opens a Windows audio capture device (neither WASAPI Loopback nor `[Input]`) and never calls `projectm_pcm_add_float()`. *(Correction from Stage 0 measurement, 2026-12-19: `libprojectM 4.1.8` returns `1.0000` — not `0.0` — for `bass`, `mid`, `treb`, and `*_att` in silence and when no PCM is fed, per `Loudness.cpp:49`. Because `1.0 + 1.0 + 1.0 > 0.01`, the `has_aud` fallback never ran; the preset fed constant `1.0` into its percentile tracker instead.)*
  2. **Unverified silent fallback design:** Relying on `above(bass + mid + treb, 0.01)` cannot detect silence in `libprojectM 4.1.8`, and any synthetic fallback violates the rule against hiding missing input.
  3. **Even with live audio (e.g. in `milkdrop-vj.exe`), MilkDrop's `bass`/`mid`/`treb` are not raw frequency-percentile measurements:**
     - `libprojectM` computes `bass`, `mid`, and `treb` as short-term band energy divided by a long-term running average (so they hover around `1.0` and already distort long-window percentiles).
     - `wavecode_N` with `bSpectrum=1` exposes `512` raw FFT frequency bins (`value1` across `sample = 0..1`), whereas our preset ignored `bSpectrum=1` completely and only read scalar `bass`/`mid`/`treb`.
     - Using a fixed `112`-frame counter assumes locked `60 FPS` rather than real elapsed time (`1.875 s` per beat at `32 BPM`), so FPS drops stretch the rolling window beyond `32 BPM`.
     - Seeding the initial `gmegabuf` with a static `0.2..1.0` ramp biased the percentiles until the first `1.875 s` flushed out.

---

## Retest & Open Items List

1. **Fix `presets/hydrogen_atom_orbitals.milk` background:** Strip faint background glow/haze so the background outside the orbitals is strictly pure black (`RGB(0, 0, 0)`).
2. **Add real live audio capture to `milkdrop_editor.py` / `milkdrop_editor.exe`:** Without feeding real PCM audio via `projectm_pcm_add_float()` (e.g., Windows WASAPI Loopback, matching `C:\dev\vj`), no audio-reactive or frequency-detecting preset can be tested or edited honestly inside `milkdrop_editor.exe`. Must show a clear no-audio indicator rather than faking sine waves.
3. **Redesign `presets/freq_percentile_32bpm.milk` from scratch using real spectrum/frequency data:**
   - Remove the fake sine-wave fallback completely.
   - Use actual frequency-band energy (either real `bSpectrum=1` FFT bins stored/tracked across a true wall-clock `32 BPM` rolling window, or clearly defined multi-band energy) and verify with **live music playing** (both in `milkdrop_editor.exe` once audio is wired in, and in `C:\dev\vj\target\release\milkdrop-vj.exe`).
   - Verify visually that silent input stays quiet/blue (`0–25` percentile) and real frequency peaks cleanly shift bands into green (`25–75`) and red-amber (`75–100`).
4. **Hardware-limited checks:** All FPS numbers (`53.8–56.2 FPS`) in Entries 1–2 were VSync-capped at `1280×720` on the Dell Precision 7740 (`Quadro RTX 3000`). Stage 0 added `GL_TIME_ELAPSED` GPU timing with VSync OFF (`0.23–0.96 ms` per frame; still *provisional, laptop-limited*).

---

## Entry 3 — 2026-12-19: Stage 0 Calibration, Readback Bug Fix, and Study Corrections

### What We Changed in `milkdrop_editor.py`
- Added synthetic stereo float32 PCM injection (`--audio-stimulus none|silence|tone:<Hz>[:amp]|sweep:<Hz1>-<Hz2>[:amp]|impulse[:bpm[:amp]]`) via `projectm_pcm_add_float()`.
- Fixed a silent readback bug: `libprojectM 4.1.8` leaves `GL_READ_FRAMEBUFFER` bound to its internal pre-composite warp FBO after `projectm_opengl_render_frame()`. Added `glBindFramebuffer(GL_READ_FRAMEBUFFER, 0)` before `glReadPixels()` so readbacks always inspect the final composited screen.
- Added exact pure-black %, near-black % (`max(R,G,B) <= 8`), coverage %, and mean luma readback, plus `--vsync 0|1`, `--gpu-timing` (`GL_TIME_ELAPSED`), `--probe-bmt`, and `--read-bands <N>`.
- Checked `projectM-4.dll` exports and all `libprojectM 4.1.8` public headers: `logging.h` and `projectm_set_log_callback` do **not** exist in v4.1.8. Hooked optional OpenGL `glDebugMessageCallback` instead and logged callback status explicitly.

### Stage 0 Measured Results (*Provisional, Laptop-Limited*, `1280×720`, `48 kHz`)
- **Silence behavior settled:** Both `--audio-stimulus none` and `--audio-stimulus silence` returned `bass=1.0000, mid=1.0000, treb=1.0000`, `bass_att=mid_att=treb_att=1.0000`, and `above(bass+mid+treb, 0.01)=1.000`.
- **FFT bridge verified (`bSpectrum=1`, `samples=512`, `a=0`, `fWaveScale=1.0`, `smoothing=0`):**
  - `wave_per_point` executed `512/512` iterations even with `a=0`.
  - Silence returned exact `0.000000` peak and `0.0000000` RMS.
  - Because `projectm_pcm_get_max_samples()` is `576` (`12 ms` at `48 kHz`), effective FWHM width is `3–4` bins (`~141–188 Hz`); `80 Hz` and `100 Hz` both peaked at bin `3`.
  - `InitEqualizeTable` tilts amplitudes by `~110x` from `100 Hz` (`RMS=0.01760`) to `16 kHz` (`RMS=1.99978`), then `PCM.cpp:102`'s 2-tap filter rolls off above `16 kHz`.
  - Calibrated silence floor: `100 Hz @ -40 dBFS` gave `RMS=0.000176` (`Pk=0.00246`); `1000 Hz @ -60 dBFS` gave `RMS=0.000155` (`Pk=0.00190`). Use `rms < 0.00005` (or time-domain waveform RMS), not `0.0005`.
- **8-bit feedback (`GL_RGBA8`) PDE spike:** Standard Gray-Scott in `warp` was **observed** to freeze identically on GPU at `1.0 s` (`847` frames) and `4.0 s` (`3,664` frames) at `coverage=0.20%`. *(Correction from Stage 1 CPU control: running the exact same rule in Python on `64×64` for `400` steps grew in both `float64` (`18.07%`) and `uint8` (`23.56%`), so the GPU freeze cause is not isolated to 8-bit rounding alone.)*
- **Real GPU time (VSync OFF, `GL_TIME_ELAPSED`):** `black.milk` `0.233 ms` mean (`696.8 FPS`), `lorentz_attractor.milk` `0.451 ms` mean (`332.0 FPS`), `freq_percentile_32bpm.milk` `0.489 ms` mean (`353.3 FPS`), `hydrogen_atom_orbitals.milk` `0.956 ms` mean (`286.1 FPS`).
- **Missing 5 presets explained:** `C:\dev\vj\src\preset_browser.rs:603` intentionally skips filenames starting with `_` (`_bad_corrupt_test.milk`, `_bad_empty_test.milk`, `_bad_shader_test.milk`, `_test_08_inst1.milk`, `_test_08_inst64.milk`).

---

## Entry 4 — 2026-12-19: Stage 1 Verification Fixes, Trap Re-Tests, and `hydrogen_atom_orbitals.milk`

### Exact Framebuffer Metric Definitions (`milkdrop_editor.py`, Read From FBO `0`)
All metrics are computed on `1280×720` 8-bit RGB (`0..255`) read from FBO `0` after `glBindFramebuffer(GL_READ_FRAMEBUFFER, 0)`:
- **`pure_black_pct`:** Percentage of pixels where `R == 0` and `G == 0` and `B == 0`.
- **`near_black_pct`:** Percentage of pixels where `R <= 8` and `G <= 8` and `B <= 8` (includes pure black pixels).
- **`coverage_pct`:** `100.0 - pure_black_pct` (percentage of pixels with at least one RGB channel `>= 1`).
- **`mean_luma`:** Mean Rec.709 luminance `(0.2126*R + 0.7152*G + 0.0722*B) / 255.0` across all pixels.

### Editor Updates for Stage 1
- Added `--save-png <path>` (pure Python stdlib `zlib`/`struct` PNG encoder, zero third-party deps).
- Changed PCM injection to pace strictly by **elapsed wall-clock time** (`dt * sample_rate`, chunked `<= 576` samples), confirmed by `pcm_samples_fed` (`~96,581` samples in `2.0 s` at `48 kHz` regardless of FPS; `~72,650` samples in `1.5 s` at `252 FPS`).
- Separated **visual runs** (VSync ON, ~60 FPS) from **GPU timing runs** (VSync OFF, `GL_TIME_ELAPSED`).

### Re-Test of Readback-Dependent Traps (60 FPS VSync ON, FBO `0`)

| Control Test | Broken Result | Fixed Result | Verdict |
| :--- | :--- | :--- | :--- |
| **Trap #2 (missing backticks)** | `mean_luma=0.7152` (compiled green!) | `mean_luma=0.7152` (compiled green) | **Not a `libprojectM 4.1.8` bug** (`PresetFileParser.cpp:96` strips optional backticks). Keep backticks only for Winamp/MilkDrop 2 compatibility. |
| **Trap #3 (line number gap)** | `max_channel=0`, `pure_black=100%` (silent fallback) | `mean_luma=0.7152` (compiled green) | **Confirmed** |
| **Trap #6 (`aspectx` in `wave_per_point`)** | `max_channel=0`, `pure_black=100%` (blank) | `max_channel=255`, `coverage=0.55%` (circle drawn) | **Confirmed** |

### Superseding 60-FPS VSync-ON Baseline Table (FBO `0`, `2.0 s` Silence PCM, `0` GL Errors)

| Preset | Frames / Time | `pure_black_pct` | `near_black_pct` | `coverage_pct` | `mean_luma` | `max_channel` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `black.milk` | `123` / `2.57 s` | `100.00%` | `100.00%` | `0.00%` | `0.0000` | `0` |
| `presets/lorentz_attractor.milk` | `123` / `2.43 s` | `82.63%` | `86.25%` | `17.37%` | `0.0226` | `238` |
| `presets/freq_percentile_32bpm.milk` | `123` / `2.54 s` | `67.05%` | `79.67%` | `32.95%` | `0.0491` | `223` |
| `presets/hydrogen_atom_orbitals.milk` (baseline) | `123` / `2.73 s` | `0.61%` | `20.84%` | `99.39%` | `0.1113` | `220` |

### Stage 1 One-Change-at-a-Time Results: `presets/hydrogen_atom_orbitals.milk` (`1280×720`, 60 FPS VSync ON, `2.0 s` Silence, `0` GL Errors)

| Step | Single Change Applied | `pure_black_pct` | `near_black_pct` | `coverage_pct` | `mean_luma` | PNG |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| `0` | Baseline (untouched) | `0.61%` | `20.84%` | `99.39%` | `0.1113` | `notes/stage1_hydrogen/step0_baseline.png` |
| `1` | High-pass blur (`b1n=0.22` + `max(0, GetBlur1 - blur1_min)`) | `0.54%` | `20.72%` | `99.46%` | `0.1098` | `notes/stage1_hydrogen/step1_highpass_blur.png` |
| `2` | `warp` micro-floor (`- 1.5/255.0`) | `0.61%` | `20.84%` | `99.39%` | `0.1093` | `notes/stage1_hydrogen/step2_warp_floor.png` |
| `3` | Volumetric orbital tail cutoff (`prob *= smoothstep(0.018, 0.12, prob)`) | `48.27%` | `56.63%` | `51.73%` | `0.0693` | `notes/stage1_hydrogen/step3_prob_cutoff.png` |
| `4` | `comp` black-floor gate (`ret *= smoothstep(0.015, 0.06, lum(ret))`) | `55.05%` | `59.15%` | `44.95%` | `0.0720` | `notes/stage1_hydrogen/step4_black_gate.png` |
| `5` | Hygiene (`fGammaAdj=1.0`, `fWaveScale=1.0`, `q30/q31` aspect) | `55.05%` | `59.15%` | `44.95%` | `0.0720` | `notes/stage1_hydrogen/step5_hygiene.png` |
| `5b` | Later-lobe check (`t = 12.0 s`, 60 FPS VSync ON — `3d`/`4f` orbitals) | `7.72%` | `12.63%` | `92.28%` | `0.2738` | `notes/stage1_hydrogen/step5_t12s_later_lobe.png` |

- **Separate GPU timing runs (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*):** Baseline `0.957 ms` mean (`1.281 ms` p95) -> Step 5 `0.989 ms` mean (`1.319 ms` p95).
- **Step 4 vs. Step 5 pixel diff:** `step4_black_gate.png` and `step5_hygiene.png` have **`0` differing pixels out of `921,600`** (`max_abs=0`, `mean_abs=0.000000`, saved at `notes/stage1_hydrogen/step4_vs_step5_diff_16x.png`). Step 5 only changed `fGammaAdj` (`1.35` -> `1.0`, ignored when `PSVERSION_COMP > 0`), `fWaveScale` (`0.0` -> `1.0`, unused by `wavecode_0`), and register names `q20/q21` -> `q30/q31`.
- **Stage 1b — Per-Orbital Radial Scales, Matched Particle Shells, and Soft Spherical Edge (`step6_final.png`, 60 FPS VSync ON, `0` GL errors):**
  - Replaced uniform radial scaling (`pos * 5.2`) and hard cutoffs with normalized circular screen coordinates (`|p| = 1.0` touches top/bottom viewport edges), per-orbital radial scales (`2p_z`: `0.30`, `3d_z2`: `0.33`, `3d_xz`: `0.33`, `4f_z3`: `0.35`, all normalized to unit peak amplitude), and a $C^2$ spherical rolloff `(1 - smoothstep(0.32, 0.80, r3))^2` reaching exact `0.0` at `r_outer = 0.80`.
  - Matched `wavecode_0` particle shells to the exact same 3D orthographic transform, per-orbital radius, and signed-`psi` color mapping.
  - Added `--capture-schedule` / `--capture-dir` to `milkdrop_editor.py` and captured 8 frames every `4 s` across the full `28.57 s` cycle (`0.5 s` to `28.0 s`, 60 FPS VSync ON): `pure_black_pct` stayed **`78.01%` to `84.15%`** across all four orbitals (`2p_z`, `3d_z2`, `3d_xz`, `4f_z3`), with `mean_luma` `0.0191` to `0.0452` and `0` stray margin pixels even at 16× brightness boost.
  - Separate GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*): **`0.856 ms` mean** (`1.138 ms` p95, faster than `0.957 ms` baseline because `if (p_rad < r_outer)` skips the 25-slice loop in the black margin).
  - Diagnostics saved in `notes/stage1_hydrogen/`: `cycle_contact_sheet.png`, `cycle_contact_sheet_16x_boost.png`, `cycle_contact_sheet_nonzero_mask.png`, `step6_final.png`, `step6_final_16x_boost.png`, `step6_final_nonzero_mask.png`.
- **Stage 1c — Particle Alignment Fix, Shell Density Restoration, 25%-Smaller Nucleus, and Real-Music Test (`0` GL errors):**
  - **Root cause of `t = 4 s` mismatch confirmed and fixed:** `CustomWaveform.cpp:171` maps `y > 0.5` to `ndc.y < 0` (bottom of warp FBO), and `MilkdropPreset.cpp:149` Y-flips that FBO before `comp` samples it — so `y = 0.5 + 0.5 * ry / q31` placed the bright `+psi` teal particle shell vertically upside-down onto the dim maroon top lobe during the asymmetric `2p_z -> 3d_z2` blend. Changing `y` to `0.5 - 0.5 * ry / q31` locked particle shells and colors onto the matching volumetric lobes across the entire cycle.
  - **Particle shells restored:** Upgraded to two complementary Fibonacci shells (`wavecode_0` + `wavecode_1`, `512` dots each = `1,024` dots total) inside `r_outer = 0.80` with `warp` decay `0.86 - 1.5/255.0` and `above(lobe, 0.05)` node gating, without altering volumetric brightness.
  - **Nucleus radius reduced by 25%:** Changed Gaussian exponent `90.0 -> 160.0` (`90 / 0.75^2`) and `nucEnv` `0.16..0.36 -> 0.12..0.27`, keeping the exact same peak brightness `(0.85 + 0.25 * q7)` and soft falloff. Before/after 2× center crops saved at `2 s` and `28 s`.
  - **Full-cycle silence results (`0.5 s`..`28.0 s`, 60 FPS VSync ON):** `pure_black_pct` stayed **`78.01%` to `84.04%`** (`>= 75%` on every frame), `mean_luma` `0.0197` to `0.0462`, `0` stray margin pixels at 16× boost. GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*): **`0.927 ms` mean** (`1.184 ms` p95).
  - **Real-music test (`12.2 s` excerpt `60.0 s..72.2 s` from `Shelter_MASTER_Digital_4424.wav`, `44.1 kHz` 24-bit stereo, via new `wav:<path>@<start_s>` stimulus in `milkdrop_editor.py`):** *(Superseded by Entry 5 below — synchronous PNG compression mid-run caused `dt = min(0.1, ...)` to drop ~3.2 s of PCM, feeding only `395,554` samples = `8.97 s` in `13.17 s` wall clock.)*

---

## Entry 5 — 2026-12-20: Pre-Stage-2 Reconciliation, Wall-Clock Morph, Reactivity Telemetry, and Trap #13

### 1. Reconciled Real-Music Test (Fixed Deferred PNGs & Cumulative PCM Pacing)
- **Why Stage 1c's music test was invalid:** Synchronous `zlib` PNG writes mid-run stalled the loop ~`0.4–0.5 s` per snapshot, and `dt = min(0.1, now - last_frame_time)` dropped the excess time — feeding only `395,554` frames (`8.97 s`) over `13.17 s` (`68%` of real-time speed).
- **Fix in `milkdrop_editor.py`:** Buffered scheduled captures in memory, closed the GL/Win32 window before encoding PNGs offline, paced PCM by cumulative wall-clock `now - start_time`, and added `--fps-cap` and `--telemetry-csv`.
- **Valid re-run (`Shelter_MASTER_Digital_4424.wav@60.0`, `44.1 kHz` 24-bit stereo, `12.25 s` wall clock):** `723` frames (`59.0 FPS`, `0` GL errors), `538,609` frames fed vs. `540,943` expected (`ratio = 0.9957`, real-time speed confirmed). Pure black held `78.0%–80.8%` across all 8 snapshots (`notes/stage1_hydrogen/stage1d_music_contact_sheet_realtime.png`).

### 2. Per-Frame Reactivity Measurement (`12.2 s`, `44.1 kHz`, 60 FPS) & Stronger Proposal

| Run | Frames / FPS | `bass_att` (min/max/std) | `mid_att` (min/max/std) | `treb_att` (min/max/std) | `nucleus_peak_luma` (min/max/std) | `nonzero_mask_pct` (min/max/std) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Current — Silence** | `734` / `60.1` | `1.00 / 1.00 / 0.000` | `1.00 / 1.00 / 0.000` | `1.00 / 1.00 / 0.000` | `0.802 / 0.950 / 0.0245` | `19.27% / 22.01% / 0.899%` |
| **Current — Music** | `723` / `59.0` | `0.49 / 4.00 / 0.624` | `0.29 / 4.00 / 0.789` | `0.59 / 4.00 / 0.685` | `0.802 / 0.953 / 0.0257` | `19.01% / 24.37% / 1.042%` |
| **Stronger Proposal (scratch only) — Music** | `733` / `59.9` | `0.55 / 4.00 / 0.505` | `0.39 / 4.00 / 0.747` | `0.55 / 4.00 / 0.679` | `0.763 / 0.980 / 0.0490` | `15.58% / 28.27% / 3.394%` |

- Side-by-side low/high `bass_att` comparison on the same `3d_z2` orbital (`t = 6.5..10.0 s`): `notes/stage1_hydrogen/stage1d_reactivity_low_high_compare.png`. `presets/hydrogen_atom_orbitals.milk` remains locked to Current until user chooses.

### 3. Wall-Clock Time in `hydrogen_atom_orbitals.milk` (Verified at 30 / 60 / 144 FPS)
- Replaced per-frame `t = t + 1/max(fps, 30)` with wall-clock `t0 = if(has_t0, t0, time); has_t0 = 1; t = max(0.0, time - t0);`.
- Verified at `t = 8.01 s` (`silence`, `--vsync 0 --fps-cap 30|60|144`):
  - `30 FPS` (`241` fr, `30.1 FPS`): `pure_black=79.90%`, `near_black=85.53%`, `mean_luma=0.0327`
  - `60 FPS` (`481` fr, `60.1 FPS`): `pure_black=79.90%`, `near_black=85.53%`, `mean_luma=0.0325`
  - `144 FPS` (`1,150` fr, `143.6 FPS`): `pure_black=79.90%`, `near_black=85.53%`, `mean_luma=0.0320`
- Comparison sheet: `notes/stage1_hydrogen/stage1d_fps_independence_30_60_144.png`.

### 4. Trap #13 Empirical Y-Flip & Aspect Mapping (`yflip_mapping_test.milk`, `1280×720`)
- `comp` marker at `uv=(0.30, 0.25)` -> `(383.0, 179.0)` = `(0.2992, 0.2486)` (`u = uv.x`, `v = uv.y`).
- Custom Shape at `(0.70, 0.25)` -> `(895.0, 539.0)` = `(0.6992, 0.7486)` (`u = x`, `v = 1.0 - y`; no aspect stretch on center).
- Custom Wave at `(0.30, 0.25)` -> `(383.0, 679.5)` = `(0.2992, 0.9437)` (`v = 0.5 + (0.5 - y) * invAspectY`; both Y-flipped and aspect-scaled).
- Documented as **Trap #13** in Parts 1, 3, and 4 with the unified inverse rule (`comp`: `(u, v)`; shapes: `x = u, y = 1 - v`; waves: `x = 0.5 + (u - 0.5)/q30, y = 0.5 - (v - 0.5)/q31`).

---

## Entry 6 — 2026-12-20: Harness Watchdog & Memory Fix, Stray Corner Fix, Hydrogen Reactivity Variants, and Stage 2 First Verified Build

### A. Harness Hangs Fixed (`milkdrop_editor.py`)
- **Why Stage 1d runs hung ("Not responding"):** Three runs (`task-3489`, `task-3505`, `task-3515`) buffered all ~730 RGBA frames (`~2.7 GB`) in RAM and scanned them offline with `zip` / `array('I').count()` while the Win32 window remained open without pumping `PeekMessageW`.
- **Fixes applied to `milkdrop_editor.py`:**
  - Added hard wall-clock watchdog `--max-seconds` (default `60` for `--verify-seconds` runs; exits cleanly in `finally` with code `124` and a `max_seconds + 5s` hard backstop). Verified with `--verify-seconds 10 --max-seconds 2` -> exit `124`, `91.2 MB` peak RAM, `0` leftover processes.
  - Eliminated full-frame telemetry buffering (`2.7 GB` -> `< 8 MB` extrema retention) by computing pure-black counts on the fly via C-speed `raw_rgba.count(b"\x00\x00\x00\xff")`.
  - Added `RUN SUMMARY: exit_code=..., wall_s=..., peak_ram_mb=...` (via `psapi.GetProcessMemoryInfo`) and message pumping during `--fps-cap` waits.
  - Added Stage 2 audio stimuli: `noise[:amp|dbfs]`, `am:<Hz>:<period_s>[:amp]`, `stereo:<HzL>:<HzR>[:amp]`, plus `dbfs` support on `tone:`.

### B. Hydrogen Reactivity Analysis & Live Comparison Files
- **Post-2 s `bass_att` distribution (`Shelter@60s`):**
  - `current_music.csv` (`723` fr): `bass_att` max `3.9999` (telemetry `4.0` clamp) first at frame `235` (`t=3.943 s`), `1.66%` post-2 s `>= 3.9`, post-2 s `p50=1.0516`, `p90=1.8731`, `p99=3.9999`. `mid_att` first max frame `60` (`0.993 s`); `treb_att` frame `82` (`1.360 s`).
  - `stronger_music.csv` (`733` fr): `bass_att` max `3.9999` first at frame `119` (`t=1.972 s`), `0.49%` post-2 s `>= 3.9`, post-2 s `p50=1.0534`, `p90=1.7742`, `p99=3.1495`.
- **Saved three clean comparison presets in `presets/` (no leading `_`, no telemetry pixels):**
  - `hydrogen_atom_orbitals.milk` (locked, unchanged)
  - `hydrogen_react_half.milk` (`+12%` radius, `+25%` glow, capped at post-2 s `p99 = 3.15`)
  - `hydrogen_react_strong.milk` (clean stronger setting)
- **Controlled `3×3` stills (`t = 8.0 s` fixed, forced `bass_att = 1.0, 2.0, 3.0`):** `notes/stage1_hydrogen/stage1e_controlled_bass_1_2_3.png`.
- **Deferred note:** `bass_att` sums `0–4 kHz` (`bins 0–84`), not true bass. After Stage 2 review, consider driving `hydrogen` from the calibrated Low band (`bins 1..8`).

### C. Stray Top-Left Blue Pixel Resolved
- **Root cause:** The `12×4` top-left blue strip (`B = 255`, `(67,131,255)` etc. at `x=0..11, y=0..3`) in `stage1d_reactivity/music_frames/` came from capturing visual frames from the temporary telemetry copy `hydrogen_telem_current.milk`, NOT from `presets/hydrogen_atom_orbitals.milk`.
- **Clean re-capture:** Re-ran `12.2 s` real music on locked unmodified `presets/hydrogen_atom_orbitals.milk` (`60.1 FPS`, `pcm_ratio=0.9980`, `167.6 MB` peak RAM, `exit=0`). Verified `0` non-black pixels in the top-left `16×16` box on all 8 frames (`notes/stage1_hydrogen/stage1e_music_clean_contact_sheet.png`).

### D. Trap #13 Follow-Ups Logged (Needed Before Stage 4, Not Blocking Stage 2)
- Repeat `yflip_mapping_test.milk` with `PSVERSION_COMP=0`.
- Measure wave and shape coordinate mapping into the `warp` shader (feedback sampling).
- Verify the aspect formula at `4:3` and `1:1` viewports.

### E. Stage 2 — First Verified Build of `presets/freq_percentile_32bpm.milk`
- **Time-domain silence gate calibration (`wavecode_2`, `bSpectrum=0`, `480` samples, `fWaveScale=1.0`, `a=0`):**
  - `silence`: `time_rms = 0.0000000`
  - `noise:-90dbfs`: `time_rms = 0.0000116`
  - `noise:-70dbfs`: `time_rms = 0.0001173`
  - `tone:100:-70dbfs`: `time_rms = 0.0001144` | `tone:8000:-70dbfs`: `time_rms = 0.0001144` (`0.00 dB` frequency spread vs. `36.6 dB` in FFT!)
  - `tone:1000:1.0`: `time_rms = 0.3620500`
  - Set `SILENCE_THRESH = 0.00005` (`-77.2 dBFS` RMS, flat across all frequencies).
- **Implementation (`presets/freq_percentile_32bpm.milk`):**
  - `wavecode_2` (`bSpectrum=0`) flat silence gate + stereo `L-R` monitor; `wavecode_3` (`bSpectrum=1`) 4-band energy using measured Stage 0 piecewise-linear inverse gains stored in `gmegabuf(2000..2340)`.
  - `42`-slot `49.34 ms` (`1.875 / 38 s`) wall-clock ring buffer; silent frames excluded; current `100 ms` mean compared strictly against `38` older `100 ms` pairs (excluding itself); holds idle blue until `>= 19` of `38` active entries; `0–25%` blue, `25–75%` green, `75–100%` red-amber; dual cyan/coral stereo waveform ribbons below the 4 bars obeying Trap #13.
- **Verification results (`0` GL errors, `exit=0` on every run, `peak_ram_mb` `96–178 MB`, `0` stray corner pixels):**
  - Silence gate: `silence` & `noise:-90dbfs` stay idle blue (`active=0, fill=0`); `noise:-70dbfs`, `tone:100:-70dbfs`, and `tone:8000:-70dbfs` all open (`active=1, ready=1`).
  - Band isolation: `100 Hz` (`> 39×`), `700 Hz` (`> 32×`), `2,000 Hz` (`> 780×`), `8,000 Hz` (`> 22,000×`); `stereo:100:4000:0.8` reports `stereo_ratio=1.000` (`test_stereo_100_4000.png`).
  - `1.875 s` AM tone (`am:1000:1.875:1.0`): Band 1 sweeps smoothly `92.1% -> 81.6% -> 55.3% -> 28.9% -> 2.6% -> 18.4% -> 44.7% -> 68.4%` (`stage2_am_sweep_contact_sheet.png`).
  - Steady white noise (`noise:0.5`, `120` post-warmup samples): `mean=51.6%`, **Blue `24.2%`**, **Green `45.8%`**, **Red `30.0%`**.
  - Real music (`Shelter@60s`, `12.21 s`, `60.1 FPS`, `pcm_ratio=0.9984`, `168.4 MB` peak RAM): idle blue during warm-up (`0.8 s`), independent 4-band percentile dynamics live (`stage2_music_contact_sheet.png`).
  - GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*): **`mean = 0.565 ms`**, **`p95 = 1.272 ms`**, `min = 0.452 ms`, `max = 2.294 ms` (`n = 1,202`, `400.0 FPS`, `113.6 MB` peak RAM).

---

## Entry 7 — 2026-12-20: Stage 2 v2 Fixes (Per-Band Floor, 2% Tie Tolerance, Split Stereo Ribbons), Sample-Rate Report, and 3-Run Unclipped Hydrogen Reproducibility

### 1. Stage 2 v2 Fixes (`presets/freq_percentile_32bpm.milk`)
- **Total band RMS + per-band floor:** Switched band energy to un-divided total band RMS `E_b = sqrt(sum e_i)` so a `0 dBFS` tone in any of the 4 bands reads ~`3.50`, and added an absolute (`0.00025`) plus adjacent-band Hann spillover floor (`fl0 = max(0.00025, 0.05*cur1, 0.005*e_max)`, `fl1 = max(0.00025, 0.02*cur0, 0.05*cur2, 0.005*e_max)`, `fl2 = max(0.00025, 0.06*cur1, 0.05*cur3, 0.005*e_max)`, `fl3 = max(0.00025, 0.05*cur2, 0.0005*e_max)`). Empty bands stay idle blue (`br = 0`) while real music (`Shelter@60s`) and `-70 dBFS` noise keep bands active.
- **2% mid-rank tie tolerance:** Each of the 38 history entries scores `+1.0` if `< 0.98 * cur`, `+0.5` if within `±2%` of `cur`, and `0.0` if `> 1.02 * cur`.
  - Steady tones (`tone:100/700/3000/8000:1.0`) isolate strictly to their own band and hold **`50.0%–51.3%` green** (`br = 1000 / 0100 / 0010 / 0001`; `stage2_v2_steady_tones_sheet.png`).
  - `am:1000:1.875:1.0` activates **only Low-Mid (`Band 1`, 0-based)** across all 8 frames (`br = 0100`), sweeping `93.4% -> 78.9% -> 55.3% -> 32.9% -> 6.6% -> 18.4% -> 44.7% -> 69.7%` while Low, High-Mid, and Treble stay `0.0%` idle blue (`stage2_v2_am_sweep_sheet.png`).
  - Steady white noise (`noise:0.5`, `n = 120`): `mean = 50.9%`, Blue `19.2%`, Green `58.3%`, Red `22.5%`.
- **Stereo test (`L = 100 Hz`, `R = 3 kHz`, `stereo:100:3000:0.8`):**
  - Per-frame raw energy logged in `notes/stage2_freq_percentile/stereo_100_3000_energy.csv`: Left activates only Low (`3.09–3.31` vs `<= 0.020` elsewhere); Right activates only High-Mid (`2.800` vs `<= 0.0005` elsewhere); normalized `stereo_ratio = 1.0000` (defined as `sqrt(0.5 * E[(L-R)^2] / (0.5 * E[L^2 + R^2]))`, so `0.0` for mono and `1.0` for orthogonal stereo). Preset readout: `Low=50.0%, Low-Mid=0.0%, High-Mid=50.0%, Treble=0.0%` (`br = 1010`).
- **Split stereo ribbons (`stage2_v2_stereo_ribbons_crop.png`):** Moved Left (`wavecode_0`, pure cyan `rgb(0.06, 0.88, 1.00)`, `bAdditive=0`) to upper band `v = 0.820 ± 0.025` (`y = 565..612`, `mean_rgb=[3.7, 68.3, 76.0]`) and Right (`wavecode_1`, pure coral `rgb(1.00, 0.34, 0.44)`, `bAdditive=0`) to lower band `v = 0.895 ± 0.025` (`y = 623..672`, `mean_rgb=[104.2, 43.2, 54.0]`), with `0` lit pixels in the separating gap (`y = 614..622`).
- **Peak-hold marker lines (definition):** Thin neutral-silver horizontal cap lines (`q5..q8`) rendered only when a band is active and `pk > p + 0.03` (so they never appear on idle or rising bars and cannot be mistaken for the solid colored percentile bar). Decay rate is linear **`28%` of full bar height per second** (`1 / 0.28 = 3.57 s` from `100%` to `0%`), reset immediately to `0` when a band becomes idle.
- **0-based band index & labels:** `Band 0 = Low (50–400 Hz)`, `Band 1 = Low-Mid (400–1,150 Hz)`, `Band 2 = High-Mid (1,150–4,000 Hz)`, `Band 3 = Treble (4,000–16,000 Hz)`. All Stage 2 v2 contact sheets label each column explicitly under the bars.
- **Real music & GPU timing:** `Shelter@60s` (`12.21 s`, `60.1 FPS`, `pcm_ratio = 0.9983`, `0` GL errors, `168.6 MB` RAM, `stage2_v2_music_sheet.png`). GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*): **`mean = 0.606 ms`**, **`p95 = 1.344 ms`**, `min = 0.478 ms`, `max = 2.167 ms` (`n = 1,197`, `398.3 FPS`, `113.5 MB` RAM).

### 2. Sample-Rate Report (`C:\dev\vj\src\`, Read-Only Inspection)
- `wasapi_loopback.rs:207-294` opens WASAPI in native shared mix format (`autoconvert: false`) with **no resampling** (`output_sample_rate = native_sample_rate`), and `deck.rs:226` passes those stereo `f32` frames directly to `projectm_pcm_add_float()`.
- On this laptop (`--preflight`), both `Speakers (2- USB Audio CODEC )` and `Microphone (2- USB Audio CODEC )` run at **`48,000 Hz`**, matching Synthetic Test Audio (`main.rs:1089`, `48,000 Hz`) and our Stage 0/2 `48 kHz` bin table (`46.875 Hz/bin`).
- If a venue interface runs at `44,100 Hz`, bin spacing shifts `-8.1%` (`43.07 Hz/bin`, still musically reasonable); a `96,000 Hz` interface would double every band edge unless resampled.

### 3. Three-Run Hydrogen Reproducibility & Unclipped Telemetry (`0..16.0` Range, `Shelter@60s`, `12.2 s`)
- Re-encoded telemetry over `0..16.0` (`* 0.0625`, zero clipping) in a scratch copy (`hydrogen_atom_orbitals.milk` untouched) and ran 3 independent runs (`notes/stage1_hydrogen/stage1e_repro/hydrogen_music_repro_run{1,2,3}_unclipped.csv`, all `0` GL errors, `exit = 0`, `pcm_ratio = 0.9943–0.9955`, `147.5–203.6 MB` RAM, `47.2–49.3 FPS` due to per-frame readback):
  - **`bass_att` (unclipped):** true max **`5.47 / 5.45 / 6.40`**; post-2 s `p50 = 1.00 / 1.05 / 1.00`, `p90 = 1.74 / 1.88 / 1.83`, **`p99 = 4.05 / 4.04 / 4.11`** (earlier `4.00` was telemetry saturation; `p99` is stable across runs around `4.07`).
  - **`mid_att` (unclipped):** true max **`7.39 / 7.85 / 8.43`**; post-2 s `p99 = 4.91 / 5.62 / 5.68`.
  - **`treb_att` (unclipped):** true max **`5.88 / 5.78 / 5.96`**; post-2 s `p99 = 4.44 / 4.65 / 4.66`.
  - **Visual reproducibility across 3 runs:** `nucleus_peak_luma` mean **`0.8802 / 0.8850 / 0.8822`** (`std = 0.0271–0.0284`); `nonzero_mask_pct` mean **`20.50% / 20.53% / 20.49%`** (`max = 24.31%–24.40%`, `std = 1.05%–1.06%`).

---

## Entry 8 — 2026-12-20: Hydrogen Rename & Surge Halo Fix, Stage 2 Spec Notes

### 1. Hydrogen Variants Finalized
- **Renamed:** `hydrogen_atom_orbitals.milk` (Calm, locked), `hydrogen_atom_orbitals_pulse.milk` (formerly `hydrogen_react_half.milk`, unchanged, cap kept at `3.15`), `hydrogen_atom_orbitals_surge.milk` (formerly `hydrogen_react_strong.milk`, halo fixed).
- **Surge halo root cause (confirmed by radial luminance profile at `t = 8.0 s`):** At `bass_att = 3`, `breathe = 1 / q5 = 0.76` shrank `r3 = length(pos)` to `0.607` at screen radius `p_rad = 0.80`, leaving residual luminance `0.0146` at `r = 0.78` that dropped sharply to `0.0003` at `r = 0.80` (`if (p_rad < 0.80)` hard cliff; `max_outer_slope = 1.1933`).
- **Fix:** Added a boost-scaled $C^2$ screen-space outer rim taper (`q15 = max(0, db / 1.30)`, `scrEdge = 1.0 - smoothstep(0.62, r_outer, length(float3(p, z)))`, `rimFade = lerp(1.0, scrEdge, q15)`) into `softEnv` and faded `glowBoost = 1.0 + (q14 - 1.0) * rimFade` toward the edge.
- **Saturation:** Surge saturates at **`bass_att = 2.30`** (`db = min(1.30, bass_att - 1.0)`), so `bass_att = 3` and `4` produce identical frames.
- **Verification (`t = 8.0 s`, `0` GL errors, `exit = 0`):**
  - **Rest state (`bass_att = 1`):** `0` differing pixels vs. Calm (`max_channel_diff = 0`, `black = 79.90%`, `luma = 0.0305`; `surge_vs_calm_b1_diff.png`).
  - **Split luma (`r < 0.56` interior vs. `0.56..0.80` outer):**
    - `bass_att = 2`: interior `0.3851 -> 0.3759` (`-2.4%`), outer `0.0564 -> 0.0353` (`-37.4%`), total luma `0.0615 -> 0.0572` (`-7.0%`, within 10%), `black = 75.72%` (up from `71.75%`).
    - `bass_att = 3 & 4`: interior `0.4342 -> 0.4166` (`-4.1%`), outer `0.0929 -> 0.0469` (`-49.5%`), total luma `0.0736 -> 0.0645` (`-12.4%`), `black = 76.63%` (up from `71.73%`), `r = 0.74..0.82 = 0.0000`.
  - **Normalized outer slope (`max_outer_slope / peak_luma`):** Calm `0.089 / 0.126 / 0.172`, Pulse `0.089 / 0.238 / 0.430`, New Surge `0.089 / 0.934 / 1.342` (zero cliff at `r = 0.80`, steeper than Pulse because `+28.6%` expansion / `+45.5%` glow still fits inside `r = 0.80`).
  - `4×` brightness check (`notes/stage1_hydrogen/stage1f_surge/surge_4x_brightness_before_after.png`) and `3×3` stills (`notes/stage1_hydrogen/stage1f_surge/stage1f_controlled_calm_pulse_surge.png`) updated.

### 2. Stage 2 Spec Notes (Stage 3 On Hold Pending Live Test)
- **Steady-tone behavior change:** With the 2% mid-rank tie tolerance, a steady pure tone now reads **`50%` green** instead of the originally signed-off `0%`. User will decide after running Stage 2 live in `milkdrop-vj`.
- **Sample-rate assumption:** The 4 frequency bands assume **`48 kHz`** (`46.875 Hz/bin`). A `44.1 kHz` interface shifts edges `-8.1%`; a **`96 kHz` interface doubles every band edge** because `milkdrop-vj` feeds native WASAPI sample rates without resampling.

---

## Entry 9 — 2026-12-20: `nx1_` Naming Convention, Rim-Only Slopes, and Old-to-New Mapping

### 1. Old-to-New Preset Name Mapping (All User-Created Presets Prefixed `nx1_`)

| Old Name (Earlier Notes / Drafts) | New Canonical Name & Location | Status |
| :--- | :--- | :--- |
| `hydrogen_atom_orbitals.milk` | `presets/custom/nx1_hydrogen_atom_orbitals.milk` | Final (Calm, locked) |
| `hydrogen_react_half.milk` | `presets/custom/nx1_hydrogen_atom_orbitals_pulse.milk` | Final (Pulse, cap `3.15`) |
| `hydrogen_react_strong.milk` | `presets/custom/nx1_hydrogen_atom_orbitals_surge.milk` | Final (Surge v2, halo fixed) |
| `lorentz_attractor.milk` | `presets/custom/nx1_lorentz_attractor.milk` | Final |
| `freq_percentile_32bpm.milk` | `tools/preset_editor/wip/nx1_freq_percentile_32bpm.milk` | WIP (Stage 2, awaiting live review) |

*(Test fixtures in `tools/preset_editor/fixtures/` stay unprefixed: `black.milk`, `yflip_mapping_test.milk`, `fft_probe.milk`, `band_floor_probe.milk`, `stage2_silence_gate_probe.milk`, `pde_8bit_spike.milk`, `hydrogen_telem_16x.milk`, `trap*.milk`.)*

### 2. Rim-Only Radial Slopes (`r = 0.62–0.80` and Outer Rim `r = 0.70–0.80`, `t = 8.0 s`)

| Variant | `bass_att` | `r = 0.62–0.80` (`slope` / `slope/peakL` @ `r`) | Outer Rim `r = 0.70–0.80` (`slope` / `slope/peakL` @ `r`) |
| :--- | :-: | :---: | :---: |
| **Pulse** | `1 / 2 / 3` | `0.148 (0.170)` / `0.312 (0.364)` / `0.578 (0.674)` @ `0.62` | `0.000` / `0.049 (0.057 @ 0.71)` / `0.150 (0.175 @ 0.70)` |
| **Old Strong** | `1 / 2 / 3` | `0.148 (0.170)` / `1.160 (1.335)` / `1.458 (1.640)` @ `0.62` | `0.000` / `0.475 (0.547 @ 0.70)` / **`1.211 (1.362 @ 0.80 cliff)`** |
| **Surge v2** | `1 / 2 / 3` | `0.148 (0.170)` / `1.266 (1.463)` / `1.719 (1.943)` @ `0.62` | `0.000` / `0.210 (0.243 @ 0.70)` / **`0.246 (0.279 @ 0.70, 0.000 by 0.74)`** |

- **Criterion check (Surge v2 — accepted pending live test):** In the outer rim (`r = 0.70–0.80`), Surge v2 **does not meet** the "no worse than Pulse" criterion: `0.279` vs. `0.175` at `bass_att = 3`, and `0.243` vs. `0.057` at `bass_att = 2`. The ~`5×` slope reduction (`1.362 -> 0.279`) holds only against Old Strong at `bass_att = 3` (about `2.2×` at `bass_att = 2`: `0.547 -> 0.243`). Marked **accepted pending live test**.

### 3. Browser Numbering & Stage 4 Blockers
- **Browser numbering:** Because `custom/` sorts before `library/`, browser numbers in `milkdrop-vj` shift by the number of files in `presets/custom/` (currently `6` with both Stage 2 A/B test copies, `5` without the strict copy, `4` once temporary Stage 2 test copies are removed). Always reference the reviewed baseline via `docs/preset_research/reviewed_slice_5383.txt` **by path**, never by browser number.
- **Stage 2 A/B (`--ties strict|mid`):** `build_stage2_preset.py` supports `--ties mid` (default, ties within `±2%` score `+0.5` -> steady tone reads `50%` green) and `--ties strict` (ties score `0.0` -> steady tone reads `0%` blue). Temporary live copy `presets/custom/nx1_freq_percentile_32bpm_strict.milk` is gitignored via `/presets/custom/nx1_freq_percentile*.milk`.
- **Blockers before Stage 4 (and before any new preset combining waves with `comp`):** Trap #13 follow-ups remain open and must be completed first: (1) repeat `yflip_mapping_test.milk` with `PSVERSION_COMP=0`, (2) measure wave and shape mapping into `warp` (feedback sampling), and (3) verify the aspect formula at `4:3` and `1:1` viewports.

---

## Entry 10 — 2026-12-20: Live Test Approvals (Surge v2, Pulse, Stage 2) and Canonical Artistic Direction

### 1. Live Test Results in `milkdrop-vj`
- **Hydrogen Surge v2 (`presets/custom/nx1_hydrogen_atom_orbitals_surge.milk`) & Pulse (`presets/custom/nx1_hydrogen_atom_orbitals_pulse.milk`):** **Both approved live.** Surge is noticeably more dynamic with real music, both look good, and the outer rims fade smoothly to pure black. Surge v2 status updated from *accepted pending live test* to **live-verified & accepted**.
- **Stage 2 (`nx1_freq_percentile_32bpm` `mid` vs. `nx1_freq_percentile_32bpm_strict` `strict`):** Live observer difference between `mid` and `strict` was negligible. Keep **`mid`** as the default in `build_stage2_preset.py` (awaiting user OK before running the promotion checklist in `tools/preset_editor/README.md`).

### 2. Canonical Artistic Guidance & Visual Safety Rules (For All New `nx1_` Presets)
1. **Frequency-split architecture:** Split distinct visual structures, motion dynamics, and color channels across calibrated acoustic bands (Low / Low-Mid / High-Mid / Treble via raw FFT, not `bass_att`'s 0–4 kHz lump).
2. **Beat & phrase cycles:** Encourage BPM-locked repeating phrase structures on **16 / 32 / 64 beats**.
3. **Mathematical depth:** Encourage higher-dimensional geometry, physics, dynamical systems, topology, wave/field mechanics, neurochemistry, and perceptual geometry.
4. **Pure-black void & dark atmospheric washes:** Favor a `#000000` background. Short, rapid whole-screen washes or pulses are encouraged **only in dark, low-luminance hues** (deep forest green, midnight blue, dark oxblood/crimson red, slate/charcoal grey).
5. **Hard safety and taste limits:** **No** full-screen flashes of white, pink, or bright high-luminance colors (epilepsy safety), and **no** tacky, cliché, or over-the-top "first OpenGL demo" aesthetics.

### 3. Creative Concept Catalog
- Written to `docs/preset_research/05_unexplored_visual_concepts.md` (and mirrored as a workspace artifact): 15 original preset concepts spanning Space, Higher-Dimensional Math, Physics, Neurochemistry, and Psychology/Perception, all designed around the rules above.

---

## Entry 11 — 2026-12-20: Trap #13 Blockers Cleared & First Original Preset (`nx1_pulsar_magnetosphere.milk`)

### 1. Trap #13 Pre-Stage-4 Blockers Cleared (`verify_trap13_followups.py`)
- **`PSVERSION_COMP=0` (`1280×720`):** Wave `(0.30, 0.25)` -> `(0.2994, 0.9451)`, Shape `(0.70, 0.25)` -> `(0.6996, 0.7493)` — identical to `PSVERSION_COMP=2`.
- **`warp` feedback sampling:** `GetPixel(uv + float2(0, +0.15))` shifted both Wave (`dv = -0.1460`) and Shape (`dv = -0.1541`) upward, proving `warp` `uv.y` runs top-to-bottom (`0` top, `1` bottom) — the exact same screen coordinate frame as `comp`.
- **Aspect ratios (`16:9`, `4:3`, `1:1`):** Unified inverse rule (`wave`: `x = 0.5 + (u-0.5)/q30, y = 0.5 - (v-0.5)/q31`; `shape`: `x = u, y = 1-v`) aligned both elements to `<= 0.0014` (`<= 1 px`) at `1280×720`, `960×720`, and `720×720`. (Also confirmed Trap #10: clamp wave `r,g,b,a <= 0.99`.)

### 2. Domain I, Idea 1 — Pulsar Magnetosphere (`tools/preset_editor/wip/nx1_pulsar_magnetosphere.milk`)
- **Generator:** `tools/preset_editor/scripts/build_pulsar_magnetosphere.py` (`--out-dir`, `--out-name`).
- **Architecture:**
  - `wavecode_0` (`512` pts): 16 closed 3D dipole arches ($r = R_{\max}\sin^2\theta$, 2 staggered shells inside light cylinder $R_{\text{LC}} = 0.56$) rotating rigidly with the magnetic frame (`gmegabuf(300..308)`), driven by **Low** (breathing & nutation) and **Low-Mid** (cobalt-cyan arch luminance).
  - `wavecode_1` (`512` pts): 12 open polar-cap field lines sweeping backward into a relativistic Parker spiral (`384` streaming plasma dots driven by **High-Mid**, north cyan / south crimson-amber) + `128` light-cylinder shear sparks driven by **Treble**.
  - `wavecode_2` & `wavecode_3`: Stage 2's flat `-77.2 dBFS` time-domain silence gate and Stage 0 measured-tilt 4-band raw FFT sensor.
  - **16 / 32 / 64-beat phrase clock:** Low-band onset tracker (`92–158 BPM`, `128 BPM` fallback): 64-beat obliquity sweep (`14° -> 84° -> 14°`), 32-beat camera roll (`±16°`), 16-beat dark atmospheric washes (midnight blue, deep forest green, dark oxblood red, slate grey; `~85 ms` exponential decay, strictly `0.0` in silence and capped well below `0.14` luminance).
  - `comp`: circular screen coordinates (`asp = texsize.x * texsize.w`), neutron star core + twin polar hotspots, whisper-thin light-cylinder silhouette, relativistic lighthouse beaming caustics when either pole points toward the viewer, and $C^2$ outer radial fade (`r = 0.72..0.90`).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - **64-beat cycle (`28.02 s` silence, `60.1 FPS`, `pcm_ratio = 0.9992`, `175.5 MB` RAM):** `90.8%–93.3%` pure black, `corner_rgb = (0, 0, 0)` on all 8 frames (`docs/preset_research/images/pulsar_64beat_cycle_sheet.png`).
  - **Real music (`Shelter@60s`, `12.22 s`, `60.1 FPS`, `pcm_ratio = 0.9982`, `168.2 MB` RAM):** `84.7%–91.4%` pure black between washes; dark washes peaked at `corner_rgb = (3, 8, 22)` (`luma = 0.0312` midnight blue) and `(1, 4, 2)` (`luma = 0.0126` deep green) with zero white/pink flashes (`docs/preset_research/images/pulsar_music_contact_sheet.png`).
  - **Non-16:9 aspects:** `4:3` (`960×720`, `90.85%` black, `0` GL errors) and `1:1` (`720×720`, `87.71%` black, `0` GL errors).
  - **GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `113.5 MB` RAM):** **`mean = 0.624 ms`**, **`p95 = 1.300 ms`**, `min = 0.422 ms`, `max = 2.558 ms` (`n = 558`, `185.3 FPS`).

### 3. Pulsar Magnetosphere v1 (`presets/custom/nx1_pulsar_magnetosphere_v1.milk`, `build_pulsar_magnetosphere_v1.py`)
- **Upgrades based on live feedback + study of user favorites (`shifter - glassworms flare`, `EoS`, `Glowsticks/140`, `martin`):**
  - Removed the two vertical light-cylinder lines completely.
  - Added bold Low/Low-Mid dipole pulsing (`+28%` radial expansion + traveling Alfvén waves along all 16 dipole arches).
  - Replaced static `warp` decay with living MHD plasma advection (outward radial wind on Low + rotational swirl on Low-Mid + `sampler_noise_mq` curl on High-Mid, snapping back to exact `#000000`).
  - Added `shifter`/`EoS`-inspired blur-gradient liquid-plasma refraction + high-pass `GetBlur1` bloom in `comp`.
  - Upgraded open polar field lines to continuous Parker-spiral ribbons + equatorial Treble synchrotron arcs, added twin volumetric 3D-noise polar jets (`sampler_noisevol_hq`, North cyan / South copper-crimson), and added expanding Low-kick magnetic shockwave rings.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - Silence (`2.51 s`, `60.6 FPS`, `155.7 MB` RAM): `86.3%` pure black.
  - Real music (`Shelter@60s`, `12.21 s`, `60.1 FPS`, `pcm_ratio = 0.9982`, `171.9 MB` RAM): `71.0%–72.8%` pure black between washes; dark washes peaked cleanly at `corner_luma = 0.0185–0.0496` (midnight blue / deep forest green; zero white/pink flashes) (`docs/preset_research/images/pulsar_v1_music_contact_sheet.png`).
  - Non-16:9 aspects: `4:3` (`81.3%` black, `0` GL errors) and `1:1` (`75.2%` black, `0` GL errors).
  - GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `116.5 MB` RAM): **`mean = 0.744 ms`**, **`p95 = 1.225 ms`**, `min = 0.591 ms`, `max = 5.664 ms` (`n = 548`, `182.3 FPS`).
- **Live result in `milkdrop-vj`:** Approved live by user.

---

## Entry 12 — 2026-12-20: Domain I, Idea 2 — Restricted Three-Body Trojan Halo Orbits (`nx1_lagrange_trojans_v0.milk`)

- **Generator:** `tools/preset_editor/scripts/build_lagrange_trojans.py` (`--out-dir`, `--out-name`).
- **Output:** `tools/preset_editor/wip/nx1_lagrange_trojans_v0.milk` copied verbatim to `presets/custom/nx1_lagrange_trojans_v0.milk` (`404` lines, SHA-256 `64275ED372ECAEFB6C5C0D7D215174D62EE57AD7752ACA22DA9E2C87B4C0FE11`).
- **Architecture:**
  - **128 real 3D symplectic CR3BP bodies (`gmegabuf(400..1167)`):** Boris-Coriolis exact rotation step + gravitational/centrifugal acceleration + soft co-orbital annulus restoring boundary (no linear drag inside the co-orbital band, preventing secular Coriolis destabilization of $L_4$/$L_5$ into $M_1$). `0..31` = $L_4$ leading cyan-teal tadpoles, `32..63` = $L_5$ trailing molten copper-amber tadpoles, `64..127` = sweeping $L_3$-crossing horseshoe bodies.
  - **`wavecode_0` (`512` pts, `bUseDots=0`):** 128 velocity-aligned glowing comet streaks (`4` pts/body with `a=0` breaks, velocity-clamped streak lengths driven by **High-Mid**, $L_3$ turning-point glints driven by **Treble**).
  - **`wavecode_1` (`512` pts, `bUseDots=1`):** 384 companion Trojan dust / 3D Lissajous halo particles (vertical arch height driven by **Low-Mid**) + 128 Treble-reactive saddle sparks around $L_1, L_2, L_3$.
  - **`wavecode_2` & `wavecode_3`:** Flat `-77.2 dBFS` time-domain silence gate + Stage 0 measured-tilt 4-band raw FFT sensor (`48 kHz`).
  - **`warp`:** Co-rotating orbital wake advection + subtle `sampler_noise_mq` curl + 4-tap `GetPixel` `1.45 px` micro-diffusion (melts frame-step comb rungs without using `GetBlur1`, which would otherwise inject a `+b1n` grey fog floor), snapping cleanly to `#000000` (`- 2.0/255.0`).
  - **`comp`:** Exact closed-form perspective ray-plane intersection with the tilted `z = 0` orbital plane (`0° -> 50° -> 0°` over 64 beats), evaluating exact analytical CR3BP Jacobi/Roche Hill equipotential contours with `|grad(omega)|`-normalized line thickness and inner `M1`/`M2` anti-aliasing masks (`smoothstep(0.46, 0.66, r1) * smoothstep(0.16, 0.25, r2)`), locked Primary Star $M_1$, Gas Giant $M_2$ Hill sphere, $L_4$/$L_5$ beacons, blur-gradient refraction + high-pass `GetBlur1` bloom of the orbiting swarms, and 16-beat restrained dark washes (`<= 0.11` luma, `0.0` in silence, zero white/pink).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - **64-beat tilt & horseshoe cycle (`28.02 s` silence, `60.0 FPS`, `pcm_ratio = 0.9992`, `177.3 MB` RAM):** `69.0%–77.7%` pure black, `corner_rgb = (0, 0, 0)` on all 8 frames (`docs/preset_research/images/lagrange_trojans_64beat_cycle.png`).
  - **Real music (`Shelter@60s`, `12.21 s`, `60.1 FPS`, `pcm_ratio = 0.9981`, `170.4 MB` RAM):** `63.9%–64.5%` pure black between washes; dark washes peaked at `corner_rgb = (1, 4, 12)` (`luma = 0.0155` midnight blue) and `(1, 4, 2)` (`luma = 0.0126` deep forest green) with zero white/pink flashes (`docs/preset_research/images/lagrange_trojans_music_sheet.png`).
  - **Non-16:9 aspects:** `4:3` (`960×720`, `58.71%` black, `0` GL errors, `99.0 MB` RAM) and `1:1` (`720×720`, `44.94%` black, `0` GL errors, `97.1 MB` RAM).
  - **GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `116.4 MB` RAM):** **`mean = 0.727 ms`**, **`p95 = 1.063 ms`**, `min = 0.548 ms`, `max = 3.842 ms` (`n = 596`, `198.3 FPS`).

### Lagrange Trojans v1 (`presets/custom/nx1_lagrange_trojans_v1.milk`, `build_lagrange_trojans_v1.py`)
- **Upgrades based on user feedback (softer gravitational field gradient, emerald & dark-blue palette, living cosmic background):**
  - **Reduced Roche/Jacobi field contours (~32% of `v0`):** Whisper-thin deep-sapphire and dark-emerald contours only; removed warm orange/red separatrix glow and static $L_4$/$L_5$ dot beacons.
  - **Emerald & dark-blue palette throughout:** $L_4$ leading Trojans in bioluminescent emerald/viridian green, $L_5$ trailing Trojans in deep electric sapphire/cobalt blue, $L_3$-crossing horseshoes in abyssal teal-blue with emerald glints, dark atmospheric washes strictly in midnight sapphire / deep forest emerald / dark petrol teal / slate-indigo (`corner_luma <= 0.0233`, `0.0` in silence, zero white/pink/red).
  - **85 curved parabolic CR3BP arcs (`wavecode_0`):** 4-point velocity+acceleration trajectory arcs (`x + v*dt + 0.45*a*dt^2`, 85 × 6 pts = 510 pts with `a=0` breaks) replacing straight 2-point sticks.
  - **$L_1$ Roche-lobe plasma siphon + $L_2$ spiral tidal exhaust (`wavecode_1` pts `340..511`):** Flowing emerald plasma bridge from $M_1$ through $L_1$ onto $M_2$ plus a trailing sapphire-emerald spiral exhaust tail flung past $L_2$.
  - **Abyssal singularity primary $M_1$:** Replaced warm sun with a dark gravitational shadow encircled by a 3D-tilting emerald-cobalt photon ring; emerald gas giant $M_2$ with sapphire Hill-sphere sheath.
  - **Living Einstein-lensed dark-space background (`comp`):** Domain-warped smooth 3D-noise caustic veins in deep blue & emerald (zero noisy blotching), physically deflected around the 3D-projected screen positions of $M_1$ and $M_2$ into Einstein magnification rings, rippled outward by quadrupole gravitational waves on Low kicks, and layered with 2 parallax tiers of lensed sapphire/emerald deep-field stars.
- **Verification (`470` lines, SHA-256 `D17250630AD96B5098B90E1E4D4BEC90571EA6CF1BA4BBB78752884BB6A71D44`, `0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - **64-beat cycle (`28.02 s` silence, `59.8 FPS`, `pcm_ratio = 0.9991`, `178.3 MB` RAM):** `50.1%–60.1%` pure black (`79.3%` near-black), `corner_rgb = (0, 0, 0)` on all 8 frames (`docs/preset_research/images/lagrange_trojans_v1_64beat_cycle.png`).
  - **Real music (`Shelter@60s`, `12.21 s`, `59.7 FPS`, `1280×720`, `pcm_ratio = 0.9983`, `171.6 MB` RAM):** `49.6%` pure black between washes (`67.8%` near-black), dark washes peaked at `corner_rgb = (0, 8, 3)` (`luma = 0.0233` deep green) and `(0, 3, 13)` (`luma = 0.0121` midnight blue) (`docs/preset_research/images/lagrange_trojans_v1_music_sheet.png`).
  - **Non-16:9 aspects:** `4:3` (`960×720`, `42.4%` black / `78.8%` near-black, `0` GL errors) and `1:1` (`720×720`, `32.7%` black / `72.9%` near-black, `0` GL errors).
  - **GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `117.5 MB` RAM):** **`mean = 0.931 ms`**, **`p95 = 1.351 ms`**, `min = 0.811 ms`, `max = 5.034 ms` (`n = 503`, `167.4 FPS`).

---

## Entry 13 — 2026-12-20: Domain I, Idea 3 — Schwarzschild Photon Ring & Shapiro Echoes (`nx1_photon_ring_v0.milk`)

- **Generator:** `tools/preset_editor/scripts/build_photon_ring.py` (`--out-dir`, `--out-name`).
- **Output:** `tools/preset_editor/wip/nx1_photon_ring_v0.milk` copied verbatim to `presets/custom/nx1_photon_ring_v0.milk` (`368` lines).
- **Architecture:**
  - **Exact Schwarzschild null-geodesic ray tracer in `comp` ($M=1, r_s=2, r_{\text{ph}}=3, b_c=3\sqrt{3}\approx 5.19615$):** 48-step adaptive velocity-Verlet integrator solving the exact Cartesian Binet null-geodesic force $\mathbf{a} = -3 h^2 \mathbf{x}/|\mathbf{x}|^5$ with un-normalized velocity so specific angular momentum $h = |\mathbf{x} \times \mathbf{v}|$ is conserved to sub-percent precision (verified critical impact parameter matches $3\sqrt{3}$). Pure `comp` shader (`warp` outputs exact `#000000`, zero 8-bit feedback artifacts or `b1n` fog).
  - **Spotless `#000000` event horizon shadow:** Captured rays (`r < 2.12` or trapped inside $r < 3.6$) render exact `(0, 0, 0)` even during dark atmospheric washes.
  - **Primary ($n=0$) & secondary ($n=1$) equatorial plane crossings:** Linearly interpolated `y = 0` plane intersections render both the direct accretion sheet and the gravitationally lensed top/bottom backside arches wrapping around the shadow, paired with a razor-sharp $n=1$ photon-ring caustic at $b_c = 5.19615$ modulated by Low-band lensing shimmer.
  - **Relativistic Doppler beaming & Keplerian shear:** Seam-free `cos/sin` 3D `sampler_noisevol_hq` spiral shear ($\Omega \propto r^{-3/2}$) driven by Mid bands, beamed into cold deep-slate / arctic steel-blue on the approaching left limb and dark smoldering oxblood crimson on the receding right limb.
  - **True half-beat Shapiro echoes:** 128-slot (`20 ms`/slot) Treble flare ring buffer in `gmegabuf(500..627)` drives 3 orbiting hot-spots on the primary crossing (`n = 0`) at live time `t`, and displays their gravitationally lensed secondary Shapiro echo on the `n = 1` crossing and opposite side of the photon ring half a beat (`0.5 * beat_period`) later.
  - **64-beat inclination sweep & dark washes:** Smoothly tilts observer inclination from `8°` (face-on concentric Einstein rings) to `84°` (edge-on Gargantua lensed arches) and back over 64 beats, with `±13°` 32-beat roll and restrained dark washes (dark oxblood crimson, midnight slate-blue, deep iron-burgundy, cold abyssal slate; `corner_luma <= 0.0070`, `0.0` in silence, zero white/pink).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - **64-beat inclination cycle (`28.01 s` silence, `60.1 FPS`, `pcm_ratio = 0.9991`, `176.5 MB` RAM):** `47.5%–82.1%` pure black, `corner = (0, 0, 0)` and `shadow_ctr = (0, 0, 0)` on all 8 frames (`docs/preset_research/images/photon_ring_v0_64beat_cycle.png`).
  - **Real music (`Shelter@60s`, `12.22 s`, `60.1 FPS`, `1280×720`, `pcm_ratio = 0.9980`, `171.5 MB` RAM):** `50.6%–78.8%` pure black between washes, dark washes peaked at `corner = (8, 0, 1)` (`luma = 0.0070` dark oxblood) and `(0, 1, 4)` (`luma = 0.0039` midnight blue), `shadow_ctr = (0, 0, 0)` on all 8 frames (`docs/preset_research/images/photon_ring_v0_music_sheet.png`).
  - **Non-16:9 aspects:** `4:3` (`960×720`, `61.9%` black, `0` GL errors, `98.9 MB` RAM) and `1:1` (`720×720`, `57.5%` black, `0` GL errors, `97.2 MB` RAM).
  - **GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `116.3 MB` RAM):** **`mean = 1.554 ms`**, **`p95 = 2.108 ms`**, `min = 1.431 ms`, `max = 3.119 ms` (`n = 1,135`, `377.9 FPS`).

### Schwarzschild Photon Ring v1 (`presets/custom/nx1_photon_ring_v1.milk`, `build_photon_ring_v1.py`)
- **Upgrades based on user feedback (flamelike accretion disk, richer orbiting structures, upgraded background stars, creative experimentation):**
  - **Volumetric relativistic plasma flames:** Integrated directly along the 48-step curved Schwarzschild geodesic within `|y| < 2.2` using low-frequency smooth 3D-noise curl advection (`sampler_noisevol_hq`), forming velvety blue-plasma electric fire tongues on the approaching left limb and volcanic crimson-ember solar flames on the receding right limb that surge higher on Low kicks.
  - **3 Tidally Disrupted Star Ribbons (replacing the 3 round spots):** Spaghettified braided spiral plasma arcs with shocked leading cores stretching across the Doppler-beamed disk (`n = 0`) and replaying as half-beat delayed Shapiro-echo ribbons on the `n = 1` crossing and opposite side of the photon ring.
  - **Subtle twisted polar synchrotron vortices:** Translucent double-helix dark-sapphire/crimson plasma streams emerging along the `±Y` polar axis on Mid & Low-kick swells while preserving the `#000000` event horizon shadow.
  - **Upgraded gravitationally lensed cosmos:** Dual distant blue & crimson background quasars that split and wrap into glowing JWST-style Einstein-ring tangential arcs around the shadow over 64 beats; two layers of crisp 4-point diffraction-spiked stars (colored by stellar temperature) that bend into gravitational arcs near $b_c$; domain-warped dark galactic dust ribbons; and an expanding Low-kick spacetime lensing ripple.
- **Verification (`450` lines, `0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - **64-beat cycle (`28.02 s` silence, `60.0 FPS`, `pcm_ratio = 0.9990`, `276.4 MB` RAM):** `29.9%–39.5%` pure black (`50.1%` near-black), `corner = (0, 0, 0)` on all 8 frames (`docs/preset_research/images/photon_ring_v1_64beat_cycle.png`).
  - **Real music (`Shelter@60s`, `12.22 s`, `60.0 FPS`, `pcm_ratio = 0.9977`, `200.9 MB` RAM):** dark washes peaked at `corner = (10, 0, 1)` (`luma = 0.0086` dark oxblood) and `(0, 0, 3)` (`luma = 0.0008` midnight blue), zero white/pink flashes (`docs/preset_research/images/photon_ring_v1_music_sheet.png`).
  - **Non-16:9 aspects:** `4:3` (`960×720`, `0` GL errors) and `1:1` (`720×720`, `0` GL errors).
  - **GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `117.5 MB` RAM):** **`mean = 2.438 ms`**, **`p95 = 3.082 ms`**, `min = 2.256 ms`, `max = 5.171 ms` (`n = 844`, `280.9 FPS`).

---

## Entry 14 — 2026-12-20: Domain III, Idea 7 — Chladni Nodal Topography & Migrating Sand Grains (`nx1_chladni_nodal_v0.milk`)

- **Generator:** `tools/preset_editor/scripts/build_chladni_nodal.py` (`--out-dir`, `--out-name`).
- **Output:** `tools/preset_editor/wip/nx1_chladni_nodal_v0.milk` copied verbatim to `presets/custom/nx1_chladni_nodal_v0.milk` (`360` lines).
- **Architecture:**
  - **Analytical 2D Helmholtz eigenmodes (`comp` & `per_frame`):** Evaluates $u(x,y) = a\cos(m\pi x)\cos(n\pi y) + b\cos(n\pi x)\cos(m\pi y)$ plus a Mid-driven secondary harmonic $(m+2, n+1)$ inside a circular obsidian plate (`R_plate = 0.84`) fading cleanly to exact `#000000` outer void. Zero 8-bit PDE risk.
  - **64-beat curated eigenmode ladder:** Steps `(2,3) -> (3,5) -> (4,7) -> (5,8)` every 16 beats with a smooth 2.5-beat crossfade (`beats 13.5..16.0`) and graceful 90° plate precession over 64 beats.
  - **1,024 physical migrating Chladni sand grains (`wavecode_0` + `wavecode_1`, `gmegabuf(400..2959)`):** 512 master grains integrate exact analytical gradient descent on $V = \frac{1}{2}u^2$ (`-u * grad(u) / |grad(u)|`) plus acoustic antinode bounce (`(|u| * 3.8 + |u|^2 * 5.0) * agit`) that kicks grains off flat `grad(u) = 0` hilltops and settles them onto exact `u = 0` nodal ridges (aligned to `<= 1 px` via verified Trap #13 coordinates); 512 fine companion micro-grains double ridge density when settled and burst into shimmering clouds on Treble hits.
  - **4-band frequency split & topography:** Low controls mode mixing ratio $a/b$ and pulses smoldering dark-oxblood tints in negative-phase antinode pockets (`u < 0`); Mid drives harmonic distortion and standing-wave 3D specular relief shading; Treble controls acoustic grain agitation; 16-beat dark washes (`corner_luma <= 0.0216`, `0.0` in silence, zero white/pink).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - **64-beat eigenmode cycle (`28.02 s` silence, `60.1 FPS`, `pcm_ratio = 0.9992`, `177.1 MB` RAM):** `68.6%–71.0%` pure black, `corner = (0, 0, 0)` on all 8 frames (`docs/preset_research/images/chladni_nodal_v0_64beat_cycle.png`).
  - **Real music (`Shelter@60s`, `12.22 s`, `60.1 FPS`, `1280×720`, `pcm_ratio = 0.9983`, `171.4 MB` RAM):** `65.2%–65.9%` pure black between washes; dark washes peaked at `corner = (0, 7, 7)` (`luma = 0.0216` deep teal) and `(0, 0, 3)` (`luma = 0.0008` midnight slate) (`docs/preset_research/images/chladni_nodal_v0_music_sheet.png`).
  - **Non-16:9 aspects:** `4:3` (`960×720`, `60.6%` black, `0` GL errors) and `1:1` (`720×720`, `47.5%` black, `0` GL errors).
  - **GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `116.2 MB` RAM):** **`mean = 0.714 ms`**, **`p95 = 0.994 ms`**, `min = 0.506 ms`, `max = 2.787 ms` (`n = 632`, `210.1 FPS`).

### Chladni Nodal v1 — Full-Screen Non-Euclidean Emerald & Violet Cathedral (`presets/custom/nx1_chladni_nodal_v1.milk`, `build_chladni_nodal_v1.py`)
- **Complete artistic & mathematical reinvention based on user feedback + inspection of user's top favorites (`martin - another kind of groove`, `Flexi - going processing nz`, `suksma - septop`):**
  - **Removed circular plate:** Flows organically edge-to-edge across the full 16:9 widescreen canvas with deep `#000000` obsidian troughs carved between luminous filaments.
  - **4 Non-Euclidean Conformal Worlds over 64 beats (smooth 3-beat crossfade every 16 beats):** (0) branch-cut-free smooth bipolar electrostatic dipole field, (1) hyperbolic radial inversion labyrinth, (2) 6-fold dihedral log-polar Gothic kaleidoscope, (3) complex Joukowski saddle-petal fold (`0.38*z^2 + 0.34/z`), layered with Mid-driven 3D curl-noise domain warping (`sampler_noisevol_hq`).
  - **Venom emerald & deep royal-ultraviolet palette:** Bioluminescent emerald-jade primary nodal glass filaments, deep velvet royal-violet antinode basins surging on Low kicks, `suksma`-style 3D liquid-silk specular normal relief, and dark ultraviolet/forest-emerald washes (`0.0` in silence, zero white/pink flashes).
  - **128 full-screen Hamiltonian contour-surfing streamers (`wavecode_0`) + 512 Treble acoustic spores (`wavecode_1`):** Combines gradient descent onto wave valleys with perpendicular curl flow so emerald & violet calligraphy ribbons weave edge-to-edge through a `Flexi`/`shifter`-style blur-gradient refraction lens and 4-tap `GetPixel` liquid-silk `warp` wake.
- **Verification (`393` lines, `0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - **64-beat 4-world cycle (`28.02 s` silence, `60.0 FPS`, `pcm_ratio = 0.9992`, `177.8 MB` RAM):** `15.3%–21.7%` pure black obsidian troughs (`34.8%` near-black, `mean_luma = 0.0747`) (`docs/preset_research/images/chladni_nodal_v1_64beat_cycle.png`).
  - **Real music (`Shelter@60s`, `12.21 s`, `60.1 FPS`, `1280×720`, `pcm_ratio = 0.9982`, `173.5 MB` RAM):** `mean_luma = 0.1312`, saturated emerald & royal violet without white/pink blowout (`docs/preset_research/images/chladni_nodal_v1_music_sheet.png`).
  - **Non-16:9 aspects:** `4:3` (`960×720`, `0` GL errors) and `1:1` (`720×720`, `0` GL errors).
  - **GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `117.0 MB` RAM):** **`mean = 0.855 ms`**, **`p95 = 0.899 ms`**, `min = 0.808 ms`, `max = 2.990 ms` (`n = 845`, `281.4 FPS`).

---

## Entry 15 — 2026-12-20: Domain II Complete (v0 Trio — Higher-Dimensional Math & Topology)

All three Domain II `v0` presets were built, visually inspected, verified (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`, `16:9` / `4:3` / `1:1`), and deployed with matching SHA-256 to `presets/custom/`.

### 1. Idea 4 — 4D Clifford Torus & Isoclinic Hopf Unfolding (`presets/custom/nx1_clifford_hopf_4d_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_clifford_hopf_4d.py` (`339` lines, SHA-256 `984CD56C04E8F5903999FD18442077952EE085FC935B6A0CE3815BD5CA9BC480`).
- **Math & Architecture:** 8 Hopf torus-knot fibers (`wavecode_0`, `512` pts) + 8 distinct linked conjugate Villarceau circles (`wavecode_1`, `512` pts) on $S^3 \subset \mathbb{R}^4$, undergoing true 4D isoclinic double rotation in orthogonal $(x,w)$ and $(y,z)$ planes with smooth $S^3 \to \mathbb{R}^3$ stereographic projection (`st_d = max(0.45, 1.48 - w1)`). Smoothly morphs `(2,3) -> (3,5) -> (5,8) -> (1,1)` on $S^3$ every 16 beats over 64 beats; Low drives $(x,w)$ inversion speed, Mid modulates Clifford aspect angle $\eta$, Treble fires crossing glints. Deep sapphire-indigo & glacier-teal palette with chromatic blur-gradient glass refraction in `comp`.
- **Verification:** Silence 28 s (`74.4%–82.6%` black, `corner = (0,0,0)`), Music 12.2 s (`47.0%–67.9%` black between washes, `corner_luma <= 0.0053`), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.801 ms`**, `p95 = 1.130 ms` (`n = 627`, `208.7 FPS`). Sheets: `docs/preset_research/images/clifford_hopf_4d_v0_{64beat_cycle,music_sheet}.png`.

### 2. Idea 5 — Hyperbolic Poincaré Disk Tessellation & Horocyclic Flow (`presets/custom/nx1_poincare_tiling_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_poincare_tiling.py` (`300` lines, SHA-256 `A08A0E1B8F06D0E3C94E7096FF00B6055777BB7858A95A6A8AEEEA944C6AD84D`).
- **Math & Architecture:** Pure analytical `comp` shader (`warp = 0`) computing exact isometric Möbius geodesic translations ($z \mapsto (z-a)/(1-\bar{a}z)$ driven by Low) followed by 20 exact Coxeter `(2, p, q)` circle inversions with accumulated conformal scale compensation so edges remain razor-sharp to infinite depth at $|z| \to 1$. Smoothly morphs `{7,3} -> {5,4} -> {8,3} -> {6,4}` across 64 beats (`R = sin(pi/p)/sqrt(cos^2(pi/q)-sin^2(pi/p))`), with dual-graph obsidian-emerald / charcoal vaulted shading and exact Poisson-kernel horocyclic phase waves driven by Treble.
- **Verification:** Silence 28 s (`60.7%` black, `corner = (0,0,0)`), Music 12.2 s (`49.6%–57.9%` black between washes, `corner_luma <= 0.0177`), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.363 ms`**, `p95 = 0.485 ms` (`n = 2,174`, `723.9 FPS`). Sheets: `docs/preset_research/images/poincare_tiling_v0_{64beat_cycle,music_sheet}.png`.

### 3. Idea 6 — Calabi-Yau Quintic Cross-Section (`presets/custom/nx1_calabi_yau_slice_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_calabi_yau_slice.py` (`367` lines).
- **Math & Architecture:** Exact Riemann-branch parameterization of $z_1^n + z_2^n = 1$ in $\mathbb{C}^2$ across 16 $u$-ribs (`wavecode_0`, dark-teal/glacier-slate) and 16 orthogonal $v$-ribs (`wavecode_1`, smoked ochre/golden-slate), projected via Low-driven 4D phase angle $\alpha$ (`Z = cos(a)*Im(z1) + sin(a)*Im(z2)`). Steps smoothly through $n = 3 \to 4 \to 5 \to 6$ every 16 beats via smooth amplitude crossfade through `#000000`, paired with analytical $n$-fold complex branch-cut interference caustics (`z^n - e^(i*alpha) = 0`) and smoked-glass blur-gradient refraction in `comp`.
- **Verification:** Silence 28 s (`74.0%–86.2%` black, `corner = (0,0,0)`), Music 12.2 s (`64.7%–73.6%` black between washes, `corner_luma <= 0.0188`), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.655 ms`**, `p95 = 1.077 ms` (`n = 584`, `194.4 FPS`). Sheets: `docs/preset_research/images/calabi_yau_slice_v0_{64beat_cycle,music_sheet}.png`.

### 4. Domain II v1 Upgrades (`clifford_hopf_4d_v1` & `calabi_yau_slice_v1`; `poincare_tiling` left at v0)
- **`presets/custom/nx1_clifford_hopf_4d_v1.milk`** (`build_clifford_hopf_4d_v1.py`, `381` lines, SHA-256 `DA6BB9B2D344EA7EE19D8F43C9E107ADCEB9E1F084872CA0ACF9C964D520B07D`):
  - Lifts every background pixel inverse-stereographically onto $S^3 \subset \mathbb{R}^4$, applies the exact same 4D isoclinic double rotation (`q17..q20`) as the foreground Clifford Torus, and projects via the exact Hopf map $\pi: S^3 \to S^2$ so the entire dark ultraviolet / glacier-cyan 4D hyperspace portal turns inside-out in lockstep with the foreground torus; adds 4D hyperspherical Low-kick shockwaves, twinkling 4D stars, and iridescent chromatic prism refraction.
  - **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** Silence 28 s (`38.1%–48.4%` pure black, `69.3%` near-black, `corner = (0,0,0)`), Music 12.2 s (`mean_luma = 0.1382`, `corner_luma <= 0.0031`), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.826 ms`**, `p95 = 1.385 ms` (`n = 613`, `203.9 FPS`). Sheets: `docs/preset_research/images/clifford_hopf_4d_v1_{64beat_cycle,music_sheet}.png`.
- **`presets/custom/nx1_calabi_yau_slice_v1.milk`** (`build_calabi_yau_slice_v1.py`, `384` lines):
  - Expands the background into a full-screen edge-to-edge complex rational Calabi-Yau modular surface $w(z) = (z^n - e^{i\alpha})/(z^n + e^{-i\alpha})$ domain-warped by smooth 3D curl noise (`sampler_noisevol_hq`), rendering molten-gold equipotential ribs, dark verdigris holomorphic streamlines, and $n$ orbiting singular branch-point vortex rings; pairs with a larger (`q16 = 0.66`) verdigris-emerald & molten-gold 3D Calabi-Yau chandelier refracting through double-offset prismatic smoked glass and an $n$-fold symmetric `warp` swirl.
  - **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** Silence 28 s (`11.6%–23.4%` pure black, `53.8%` near-black, `mean_luma = 0.0503`), Music 12.2 s (`mean_luma = 0.1697`), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.731 ms`**, `p95 = 1.284 ms` (`n = 579`, `192.5 FPS`). Sheets: `docs/preset_research/images/calabi_yau_slice_v1_{64beat_cycle,music_sheet}.png`.

---

## Entry 16 — 2026-12-20: Domain III Ideas 8 & 9 (v0 — Kuramoto Chimera & Faraday Pilot-Wave)

Both remaining Domain III `v0` presets were built, visually inspected, tuned for high-contrast dark-void fidelity, verified (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`, `16:9` / `4:3` / `1:1`), and deployed with matching SHA-256 to `presets/custom/`.

### 1. Idea 8 — Kuramoto-Sakaguchi Chimera Ring (`presets/custom/nx1_kuramoto_chimera_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_kuramoto_chimera.py` (`337` lines, SHA-256 `5FE1B2154291E776430F70109346131C3665B6464C6D66515C53C4C42C5D69BE`).
- **Math & Architecture:** Exact $O(N)$ nonlocal Kuramoto-Sakaguchi ring of `256` coupled phase oscillators in `gmegabuf(400..1855)` using the Abrams-Strogatz cosine coupling kernel $G(\phi) = (1 + A\cos\phi)/(2\pi)$ at critical phase lag $\alpha \approx 1.495\text{ rad}$. Twin 3D braided phase-wave ribbons (`wavecode_0`, `512` pts) + `256` oscillator beads and `256` Treble phase-slip sparks (`wavecode_1`, firing where $|\theta_{i+1}-\theta_i|$ crosses $\pi$), projected with verified Trap #13 aspect coordinates and refracted through blur-gradient liquid glass in `comp` with 4-tap `GetPixel` micro-diffusion in `warp`. Coherent locked arc renders in cold dark-teal; chaotic boiling arc renders in smoldering crimson-ember. Over 64 beats, the chimera precesses across beats 0–48, snaps into global teal lock on beats 48–58, and re-shatters on beats 58–64.
- **Verification:** Silence 28 s (`80.4%–82.9%` pure black, `corner = (0,0,0)`, `122.4 MB` RAM), Music 12.2 s (`63.6%–72.8%` black between dark washes, `corner_luma <= 0.0121`, `171.5 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.634 ms`**, `p95 = 1.067 ms` (`n = 678`, `225.6 FPS`, `115.7 MB` RAM). Sheets: `docs/preset_research/images/kuramoto_chimera_v0_{64beat_cycle,music_sheet}.png`.

### 2. Idea 9 — Faraday Pilot-Wave Walking Droplets (`presets/custom/nx1_faraday_pilot_wave_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_faraday_pilot_wave.py` (`351` lines, SHA-256 `7A4C5658E8AFFF360A7D222281BA02BE5B01A3F7AD190140511DE295E851A6C8`).
- **Math & Architecture:** Full-screen 16:9 edge-to-edge liquid-obsidian / mercury bath (no circular dish) with `8` physically coupled Couder-Fort walking droplets in `gmegabuf(400..463)` driven by the exact analytical horizontal gradient $-\nabla\sum_{j\ne i} J_0(k r_{ij})e^{-r_{ij}/\lambda_{\text{mem}}}$, Rayleigh walking-speed regulation, hydrophobic core repulsion, and smooth widescreen meniscus confinement (`xlim`, `ylim`). Droplet coordinates pass to `comp` via `q14..q29` (`q30..q32` reserved for Trap #13). `comp` superposes all 8 damped Bessel standing + traveling pilot waves and their exact 2D surface gradient $(H_x, H_y)$ to shade 3D liquid-obsidian normal relief under low grazing rim lights (`Lz = 0.34`), keeping flat nodal troughs `#000000` obsidian while constructive fringes gleam in dark petrol-blue and mercury-silver; `wavecode_0` traces 16-slot quantized orbital wake trails through 4-tap `warp` diffusion, and Treble flashes crisp cyan bounce rings at each droplet. Low drives Faraday forcing/memory length across a 32-beat memory ramp; Mid tunes bath wavenumber $k$.
- **Verification:** Silence 28 s (`65.8%–95.6%` pure black, `corner = (0,0,0)`, `176.3 MB` RAM), Music 12.2 s (`40.0%–76.6%` black between dark petrol washes, `corner_luma <= 0.0110`, `171.7 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.717 ms`**, `p95 = 0.924 ms` (`n = 1,234`, `410.8 FPS`, `116.1 MB` RAM). Sheets: `docs/preset_research/images/faraday_pilot_wave_v0_{64beat_cycle,music_sheet}.png`.

---

## Entry 17 — 2026-12-20: Domain III Ideas 8 & 9 v1 Overhaul (Multi-Channel GPU PDE, Instanced Shapes, Voronoi Oil-Slick & Instrument-Specific Triggers)

User review flagged that `v0` reused too many visual idioms from earlier presets (centered 3D ring on black void, blur-gradient refraction) and relaxed the pure-black background rule in favor of gloomy, atmospheric full-canvas palettes with frequency-specific color shifts and dedicated kick/snare/hi-hat triggers. A fresh random sample of 14 user favorites was inspected (`martin - frosty caves`, `shifter - mosaic mitosis`, `suksma - chemosynthetic nosferatu`, `Martin - beamer code 06h`, `Waltra - Sudden`), yielding multi-channel GPU state-buffer `warp` PDEs, instanced `shapecode_*` stamping, Difference-of-Gaussians etching, and Voronoi cellular partitioning.

### Engine Discovery (`shapecode_*` vs `wavecode_*` Coordinate Mapping)
- Confirmed visually during `faraday_pilot_wave_v1` inspection: unlike `wave_per_point` (which requires dividing `(u-0.5)` and `(v-0.5)` by `aspectx`/`aspecty`), **`shapecode_*` positions (`x, y`) map directly to raw viewport UV `(u, 1.0 - v)` with NO `aspectx`/`aspecty` division** (`x = u; y = 1.0 - v;`). Removing the `aspecty` division aligned all 8 instanced meniscus polygons to the exact pixel on top of their `comp` droplet beads.

### 1. Idea 8 v1 — 2D GPU Shima-Kuramoto Spiral-Chimera PDE (`presets/custom/nx1_kuramoto_chimera_v1.milk`)
- **Generator:** `tools/preset_editor/scripts/build_kuramoto_chimera_v1.py` (`402` lines, SHA-256 `CE551F0C951A2A93AC54DBA72FD2F9819C56FAE663083BE554A593C45786F105`).
- **Math & Architecture:** Drops the 1D ring entirely and runs a real continuous 2D Kuramoto-Sakaguchi phase field $\theta(x, y, t)$ on every pixel of the framebuffer (`ret.rg = 0.5 + 0.5*(cos th, sin th)` with `b1n = 0, b2n = 0` so `GetBlur1` / `GetBlur2` compute the exact unbiased nonlocal Abrams-Strogatz coupling integral $Z = G * e^{i\theta}$). Advances phase via branch-cut-free 2D vector rotation at `>= 0.08 rad/frame` (beating 8-bit quantization). `shapecode_0` (`num_inst = 8`) punches fresh phase vortices into `R,G,B` exclusively on Low kicks; `shapecode_1` (`num_inst = 36`) stamps triangular hi-hat shards exclusively into `B` (`r=0, g=0`) without disturbing the phase PDE.
- **Gloomy Atmosphere & Instrument Layers:** Coherent ocean shifts color smoothly by dominant frequency band (Low -> abyssal pine-teal, Mid -> bruised ultraviolet-plum, High -> oxidized moss-verdigris); incoherent spiral-chimera islands boil in smoldering oxblood-crimson; **kicks** pulse molten burnt-amber iso-phase veins; **snares/mids** illuminate violet double-contour ridges; **hi-hats** crackle in electric chartreuse-gold along topological defect seams. Beats 48–56 lower phase lag $\alpha \to 0.16$ so chaotic islands melt into synchronized stormy waves before re-seeding on beat 63.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** Silence 28 s (`mean_luma = 0.0754`, `177.1 MB` RAM), Music 12.2 s (`mean_luma = 0.2823`, `173.3 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.772 ms`**, `p95 = 1.410 ms` (`n = 1,276`, `424.8 FPS`, `116.1 MB` RAM). Sheets: `docs/preset_research/images/kuramoto_chimera_v1_{64beat_cycle,music_sheet}.png`.

### 2. Idea 9 v1 — Voronoi Acoustic-Cell Bath & Bismuth Oil-Slick (`presets/custom/nx1_faraday_pilot_wave_v1.milk`)
- **Generator:** `tools/preset_editor/scripts/build_faraday_pilot_wave_v1.py` (`375` lines, SHA-256 `55B6F65F5A545818EADDA6BD055AFDB0D74FD71636B9C4F638355D67B00C52E0`).
- **Math & Architecture:** Partitions the full-screen 8-droplet Couder-Fort hydrodynamic bath into **live analytical Voronoi acoustic cells** (`d2 - d1` warped by local Bessel wave height) layered over a 32-beat morphing hexagonal -> octagonal Faraday superlattice and dark oxidized bismuth oil-slick thin-film iridescence. Splits the 8 walking droplets into **three frequency-assigned tribes**: droplets 0–2 (**Kick**, hexagons in `warp` R) turn their cells molten oxblood-crimson on kicks; droplets 3–5 (**Mid/Snare**, squares in `warp` G) shift between smoked ultraviolet and oxidized verdigris on snares/vocals; droplets 6–7 (**Hi-Hat**, triangles in `warp` B) shift olive-bronze while **all Voronoi borders crackle in molten copper-gold exclusively on hi-hats**. `warp` runs active Difference-of-Gaussians etching (`p0 * 1.12 - b1 * 0.24`) with per-channel decay (`R=0.90`, `G=0.87`, `B=0.78`).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** Silence 28 s (`mean_luma = 0.0430`, `177.3 MB` RAM), Music 12.2 s (`mean_luma = 0.1596`, `168.5 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 1.000 ms`**, `p95 = 1.196 ms` (`n = 1,205`, `401.3 FPS`, `116.6 MB` RAM). Sheets: `docs/preset_research/images/faraday_pilot_wave_v1_{64beat_cycle,music_sheet}.png`.

---

## Entry 18 — 2026-12-20: Domain III Ideas 8 & 9 v2 Upgrades (Cohesive Purple/Viridian/Cyan/Magenta Jewel Palette + 4-Act 128-Beat Long-Term Metamorphosis)

Both `v2` presets replace clashing warm/orange tones with a unified nocturnal jewel palette (**deep midnight amethyst-purple, bioluminescent viridian-emerald green, abyssal glacier-cyan, and moody dark wine-magenta** — zero bright pink/white flashes) and introduce **4 distinct structural acts across a 128-beat (~60 s) macro-cycle** with smooth 4-beat raised-cosine crossfades so both presets keep evolving past the 30-second mark. Verified with a 56-second 4-act capture (`2` frames per act), `12.2 s` real music, `4:3` & `1:1` aspects, and VSync-OFF GPU timing (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`).

### 1. Idea 8 v2 — 4-Act Topological Kuramoto Metamorphosis (`presets/custom/nx1_kuramoto_chimera_v2.milk`)
- **Generator:** `tools/preset_editor/scripts/build_kuramoto_chimera_v2.py` (`416` lines, SHA-256 `F2B49AB4FA6FD4534B023C6D7A496E4918DC60FFEFBCBFC7248633F992230EBF`).
- **4-Act 128-Beat Evolution (~60 s):**
  - **Act 0 (beats 0–32, ~0–15 s):** Abyssal Archipelago — 2D Shima-Kuramoto spiral-chimera islands in deep amethyst/viridian ocean.
  - **Act 1 (beats 32–64, ~15–30 s):** Logarithmic Vortex Turbine — `warp` smoothly pivots into radial spiral shear while coupling expands to `GetBlur3`, coiling islands into a swirling galactic wine-magenta & emerald cyclone.
  - **Act 2 (beats 64–96, ~30–45 s):** Excitable BZ Gothic Cathedral — flips phase-lag $\alpha$ negative with Adler `sin(2*theta)` pinning and folds `comp` smoothly into a 4-fold dihedral amethyst/wine-magenta cathedral.
  - **Act 3 (beats 96–128, ~45–60 s):** Unfolds into global glacial-cyan crystalline synchronization (`alpha -> 0.12`), then slices a diagonal phase-shear wave across beats 118–128 to re-seed fresh islands for Beat 0.
- **Instrument Colors:** Ocean shifts by dominant band (Low -> midnight amethyst, Mid -> dark viridian, High -> abyssal teal); **Kicks** -> dark wine-magenta iso-phase veins + 8 vortex punches; **Snares/Mids** -> viridian-emerald ridges; **Hi-Hats** -> glacier-cyan defect lightning + 36 shards in `B`.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`mean_luma = 0.1368`, `177.8 MB` RAM), Music 12.2 s (`mean_luma = 0.2655`, `174.1 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.844 ms`**, `p95 = 1.458 ms` (`n = 1,114`, `370.8 FPS`, `116.4 MB` RAM). Sheets: `docs/preset_research/images/kuramoto_chimera_v2_{4act_macro,music_sheet}.png`.

### 2. Idea 9 v2 — 4-Act Metric-Morphing Voronoi Faraday Bath (`presets/custom/nx1_faraday_pilot_wave_v2.milk`)
- **Generator:** `tools/preset_editor/scripts/build_faraday_pilot_wave_v2.py` (`385` lines, SHA-256 `B6A0678F1801DF3736EF562B996789371DF2042D07D4D41B94C5A4723BC7A3A2`).
- **4-Act 128-Beat Evolution (~60 s):**
  - **Act 0 (beats 0–32, ~0–15 s):** Free Couder-Fort walking droplets carving straight-walled Euclidean ($L_2$) stained-glass Voronoi cells.
  - **Act 1 (beats 32–64, ~15–30 s):** Concentric Harmonic Quantum Corral — Kick droplets lock into an inner clockwise ring while Mid/Hat droplets counter-orbit outside, forming a rotating rose window over a 6-fold hexagonal superlattice.
  - **Act 2 (beats 64–96, ~30–45 s):** Conformal Complex Inversion Portal ($z \mapsto 1.38 z / (|z|^2 + 0.44)$) + Minkowski diamond metric ($L_{1.18}$) — bends straight Voronoi walls into curved non-Euclidean hyperbolic lotus arches.
  - **Act 3 (beats 96–128, ~45–60 s):** Twin-Dipole Figure-8 Dance + Beveled $L_{3.6}$ Crystal Voronoi Facets + 8-fold octagonal quasicrystal before releasing back to free walking on Beat 0.
- **Instrument Colors:** Kick droplets 0–2 (hexagons, `warp` R) -> midnight-plum to dark wine-magenta; Mid/Snare droplets 3–5 (squares, `warp` G) -> royal amethyst to viridian-emerald; Hi-Hat droplets 6–7 (triangles, `warp` B) + **all Voronoi cell seams** -> luminous glacier-cyan strictly on hi-hats.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`mean_luma = 0.0335`, `177.9 MB` RAM), Music 12.2 s (`mean_luma = 0.1403`, `171.1 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 1.022 ms`**, `p95 = 1.366 ms` (`n = 1,096`, `364.7 FPS`, `116.8 MB` RAM). Sheets: `docs/preset_research/images/faraday_pilot_wave_v2_{4act_macro,music_sheet}.png`.

---

## Entry 19 — 2026-12-20: Domain V Complete (v0 Trio — Psychology, Perception & Cognitive Geometry)

All three Domain V `v0` presets were built from completely distinct architectures, unified around the dark nocturnal purple / viridian-green / glacier-cyan / wine-magenta palette, with dedicated kick/snare/hi-hat layers and full 4-Act 128-beat (~60 s) macro cycles verified via 56 s 4-act captures, `12.2 s` real music, `4:3` & `1:1` aspects, and VSync-OFF GPU timing (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`).

### Engine Trap Caught During Inspection
- **Built-in `per_frame` motion variable shadowing:** In Idea 14's first render, naming camera trig temporaries `cy = cos(cam_y); sy = sin(cam_y);` overwrote MilkDrop's built-in `cy` (center Y) and `sy` (vertical stretch), causing infinite vertical streaks whenever `sin(cam_y) ≈ 0`. Renaming to `c_yaw, s_yaw, c_pit, s_pit` eliminated the artifact completely.

### 1. Idea 13 — Multistable Necker / Escher Architecture (`presets/custom/nx1_bistable_geometry_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_bistable_geometry.py` (`370` lines, SHA-256 `B078AB64095005186470899FD117B98E5FE19BD3E26D6EE8BBE5D5E3AF46B484`).
- **Architecture & 4-Act Evolution:** Full-screen analytical 3-axis isometric rhombille cube tiling in `comp` whose directional face lighting flips polarity (`q14`) on kicks and bar-8 boundaries so convex cubes invert into concave stairwells, overlaid with a strictly orthographic (zero-perspective) 32-edge 4D Necker hypercube (`wavecode_0`). Pivots across 128 beats: **Act 0** Necker cube wall -> **Act 1** Schröder wave-sheared Escher staircases -> **Act 2** seamless complex log-polar Droste spiral (`w = log(z)`) -> **Act 3** dual-scale Mach-fold counter-rotating isometric lattice. Top faces pulse dark wine-magenta on kicks; left faces glow viridian-emerald on snares; isometric wires & vertices ignite glacier-cyan on hi-hats.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`mean_luma = 0.0992`, `176.6 MB` RAM), Music 12.2 s (`mean_luma = 0.2450`, `172.7 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.559 ms`**, `p95 = 0.571 ms` (`n = 1,155`, `384.5 FPS`, `115.8 MB` RAM). Sheets: `docs/preset_research/images/bistable_geometry_v0_{4act_macro,music_sheet}.png`.

### 2. Idea 14 — Coherent-Motion Attentional Horizon (`presets/custom/nx1_point_light_coherence_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_point_light_coherence.py` (`288` lines, SHA-256 `E96E2B167D422EB3846CEDA37D0E102FEE573DE5C04DDB4CE716097F92F7F45C`).
- **Architecture & 4-Act Evolution:** `512` drifting twilight point-lights (`wavecode_0`) + `512` ephemeral viridian-emerald Gestalt skeleton filaments (`wavecode_1`) over dark volumetric Perlin twilight fog in `comp`. Perceptual coherence `q14` breathes from uncorrelated amethyst entropy dust into razor-locked 3D moving organisms on builds and kicks, swapping archetypes during the entropy shatter every 32 beats: **Act 0** swimming 3D biological manta -> **Act 1** 4 nested counter-rotating gyroscopic astrolabe gimbals -> **Act 2** edge-to-edge 3D starling murmuration ribbon -> **Act 3** twin braided 3D helical pendulum tower.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`mean_luma = 0.0580`, `122.4 MB` RAM), Music 12.2 s (`mean_luma = 0.0935`, `170.1 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 1.069 ms`**, `p95 = 3.070 ms` (`n = 399`, `132.5 FPS`, `115.3 MB` RAM). Sheets: `docs/preset_research/images/point_light_coherence_v0_{4act_macro,music_sheet}.png`.

### 3. Idea 15 — Predictive-Coding Surprise Field (`presets/custom/nx1_predictive_error_v0.milk`)
- **Generator:** `tools/preset_editor/scripts/build_predictive_error.py` (`303` lines, SHA-256 `6701C151240A04A3C48EB2AC1EB798AB0F8FDACB9B5CA664030E66DDA3EC98A7`).
- **Architecture & 4-Act Evolution:** Live 16-beat (`64` sixteenth-note slot) 4-band Bayesian expectation model in `gmegabuf(400..655)` computing real-time prediction error $\varepsilon_b = |E_b - \hat{E}_b[\text{slot}]|$. Steady grooves settle into calm midnight-amethyst & abyssal-teal dark-glass equilibrium; genuine musical surprises fracture the symmetry along radial fault lines (**Low error** -> dark wine-magenta shear, **Mid error** -> viridian-emerald harmonic twist, **High error** -> glacier-cyan outer crystalline filaments) plus channel-separated `shapecode_0` echoes in `warp`. Pivots across 128 beats: **Act 0** 6-fold hexagonal equilibrium -> **Act 1** competing bipolar hypotheses -> **Act 2** 10-fold aperiodic Penrose quasicrystal -> **Act 3** concentric log-spiral recursive equilibrium.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`mean_luma = 0.0470`, `176.7 MB` RAM), Music 12.2 s (`mean_luma = 0.2131`, `174.4 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.937 ms`**, `p95 = 1.620 ms` (`n = 689`, `229.3 FPS`, `116.1 MB` RAM). Sheets: `docs/preset_research/images/predictive_error_v0_{4act_macro,music_sheet}.png`.

---

## Entry 20 — 2026-12-20: Domain V Verdicts, Point-Light Coherence v1 (Twin Intertwined Flames) & Curated Domain VI (3D Fractals)

### 1. Domain V Live Review Verdicts
- `nx1_bistable_geometry_v0.milk`: retired at `v0` (user found the bistable illusion weak/boring; no further work).
- `nx1_predictive_error_v0.milk`: retired at `v0` (user found the visual output overwhelming; no further work).
- `nx1_point_light_coherence_v0.milk`: approved and promoted to `v1` below.

### 2. Idea 14 v1 — Twin Intertwined Kinetic Organisms & Rising Alchemical Flames (`presets/custom/nx1_point_light_coherence_v1.milk`)
- **Generator:** `tools/preset_editor/scripts/build_point_light_coherence_v1.py` (`308` lines, SHA-256 `C3A8A989F7423FBF1F4C28F6B6F5186F18227AD6C88ACFB46D2C2077416345DA`).
- **Architecture & 4-Act Intertwined Duets (128 beats / ~60 s):**
  - Splits the `512` point-light nodes & `512` skeletal ribbons into **two independent intertwining 3D organisms** writing separate thermal heat channels into `warp` (`R` = Organism A driven by Low/Kicks, `G` = Organism B driven by Mids/Snares, `B` = Hi-Hat ember sparks).
  - **Act 0 (0–15 s):** Twin Yin-Yang banking bio-mantas weaving directly through each other's rising flame wakes.
  - **Act 1 (15–30 s):** 3-ring spinning gyroscopic astrolabe cage (Organism A) with an undulating phoenix fire-ribbon (Organism B) threading its core.
  - **Act 2 (30–45 s):** Twin braided caduceus murmuration serpents spanning edge-to-edge.
  - **Act 3 (45–60 s):** Counter-wound twin fire-vortex helical spires.
- **Thermal Flame Physics & Dynamic Color Grading:** `warp` advects upward (`+uv.y`) with turbulent 2-octave curl-noise flame tongues (`b1n = 0`) and independent cooling rates. `comp` maps `R` and `G` through two dynamic blackbody/alchemical flame LUTs that continuously shift with frequency balance and the 128-beat cycle (volcanic crimson-gold <-> orchid-magenta fire for Organism A; nocturnal amethyst-cyan <-> Greek-fire viridian-emerald for Organism B), using energy-conserving `max + 0.35*min` blending and strict `q14 > 0.68` ribbon gating to prevent mid-chaos white blowout.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`mean_luma = 0.0471`, `175.8 MB` RAM), Music 12.2 s (`mean_luma = 0.0432`, `170.6 MB` RAM, zero white flash at `t = 1.0 s`), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.823 ms`**, `p95 = 1.171 ms` (`n = 465`, `154.6 FPS`, `115.6 MB` RAM). Sheets: `docs/preset_research/images/point_light_coherence_v1_{4act_macro,music_sheet}.png`.

### 3. Curated Domain VI Added (`docs/preset_research/05_unexplored_visual_concepts.md`)
- Selected the 4 most novel, visually distinct 3D raymarched fractal concepts from the user's 10-idea shortlist as **Domain VI — 3D Volumetric Fractals & Negative-Space Architecture**:
  - **#16** Glass-Volumetric Mandelbox Internal Anatomy (`nx1_glass_mandelbox`)
  - **#17** Apollonian Foam Cathedral Negative Space (`nx1_apollonian_cathedral`)
  - **#18** Mandelbox Fold-Constant Phase Transition (`nx1_mandelbox_bifurcation`)
  - **#19** Mandelbulb Power-8 Deep-Sea Organism (`nx1_mandelbulb_organism`)

---

## Entry 21 — 2026-12-20: Domain VI Idea 16 v0 — Glass-Volumetric Mandelbox Internal Anatomy (`nx1_glass_mandelbox_v0.milk`)

- **Generator:** `tools/preset_editor/scripts/build_glass_mandelbox.py` (`301` lines, SHA-256 `B27238191FC1DC6E7C5BDF8BB1822485E173A327FF34C788E2257300143510B5`).
- **Architecture:** Pure analytical `comp` volumetric raymarcher (`PSVERSION_WARP = 0`, zero 8-bit feedback dependency). Uses an analytical bounding-sphere jump (`R = 4.2`) to skip outer black void in zero steps, then marches `34` adaptive transparent steps straight *through* a 6-iteration 3D Mandelbox DE (`t += max(0.036, abs(de) * 0.62)`) without stopping on the outer wall. Accumulates thin translucent glass membrane radiance (`exp(-ad * 145.0)`) weighted by Beer-Lambert colored optical attenuation (`T *= exp(-absSigma * ...)`).
- **4-Act 128-Beat Anatomical Tour (~60 s, all negative-scale hollow regimes so `box_scale` never crosses `0`):**
  - **Act 0 (0–15 s):** Outer Atrium Glass Monolith (`s = -2.42`, smoked amethyst & abyssal teal in `#000000` void).
  - **Act 1 (15–30 s):** MRI Cross-Section Slice (`slice_z` near-clip plane sweeps inward, carving open glowing spherical inner cavities).
  - **Act 2 (30–45 s):** Rotated Octagonal Glass Cathedral (`s = -2.68` + internal fold-axis twist).
  - **Act 3 (45–60 s):** Skeletal Crystal-Filigree Chandelier (`s = -2.96`, `minR2 = 0.44` lacy hollow emerald-jade glass).
- **Instrument Layers:** Low/Kicks drive volumetric optical ray-bending ("glass breathing") and wine-magenta inner core cavities; Mids/Snares shift Beer-Lambert absorption color (abyssal teal <-> deep amethyst) and light viridian-emerald box-fold ribs; Hi-Hats fire pinpoint glacier-cyan grazing glass glints.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`38.8%–72.1%` pure black, `corner = (0,0,0)` on all 8 frames, `mean_luma = 0.0578`, `123.9 MB` RAM), Music 12.2 s (`54.8%–72.6%` pure black, `corner = (0,0,0)`, `mean_luma = 0.0870`, `170.8 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 3.948 ms`**, `p95 = 4.925 ms` (`n = 576`, `191.5 FPS`, `115.6 MB` RAM). Sheets: `docs/preset_research/images/glass_mandelbox_v0_{4act_macro,music_sheet}.png`.

---

## Entry 22 — 2026-12-20: Domain VI Idea 16 v1 — Infinite Fly-Through Glass Mandelbox Metropolis (`nx1_glass_mandelbox_v1.milk`)

Reimagined Idea 16 per user feedback after studying the 5 requested favorites (`196`, `2009 4th of July with AdamFX n Martin`, `martin - stratospheric turbulences`, `fiShbRaiN + geiss - witchcraft`, `martin - city lights`). Replaced the static orbiting cube in empty black with an endless high-speed 3D fly-through inside a mirror-folded transparent glass Mandelbox metropolis surrounded by rich multi-layer atmospheric background effects.

- **Generator:** `tools/preset_editor/scripts/build_glass_mandelbox_v1.py` (`396` lines, SHA-256 `139CE90AA4DA2D3E49784F660563F0FB5C4411602467770120A82F290D1AFBDB`).
- **3D Fly-Through & Background Alchemy:**
  - **Infinite Seamless Mandelbox Metropolis:** Mirror-folded period-6 3D Mandelbox (`5` folds, `20` adaptive transparent Beer-Lambert steps) carved open along a sinuous flight canyon `path(z) = (1.15*sin(0.21*z), 0.72*cos(0.17*z))` with natural banking roll and kick-driven flight acceleration.
  - **Embedded City-Lights & Canyon Micro-Lasers (`martin - city lights` / `196`):** 3D architectural window grids twinkle inside the translucent glass towers (pulsing viridian-emerald on snares, glacier-cyan on hi-hats), paired with longitudinal canyon laser beams.
  - **Refracted Stratospheric Sky (`stratospheric turbulences` / `4th of July` / `witchcraft`):** Background refracts dynamically through the glass walls (`skyUV = uv + (rd.xy - rd0.xy) * 0.42`), combining a 4-layer 3D rushing star-swarm, deep amethyst/teal nebula clouds, and a live `warp` swirling firework-spark swarm (`shapecode_0`, `num_inst = 20`, `b1n = 0`) with `witchcraft`-style chromatic edge-embossing.
- **4-Act 128-Beat Flight Choreography (~60 s):** Act 0 Abyssal Glass Metropolis (`s = -2.44`) -> Act 1 Twisted Gothic Vortex Canyon (`s = -2.68` + 36° fold twist + steeper banking) -> Act 2 Skeletal Filigree Laser-Storm (`s = -2.92` lacy scaffolding + boosted lasers) -> Act 3 Hyperspace Pulse Canyon (accelerated warp speed & rolling aperture).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 4-Act macro (`60.0 FPS`, `mean_luma = 0.1241`, `177.7 MB` RAM), Music 12.2 s (`60.1 FPS`, `mean_luma = 0.1986`, `max_channel = 242`, `173.3 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 5.424 ms`**, `p95 = 6.728 ms` (`n = 393`, `130.8 FPS`, `116.9 MB` RAM). Sheets: `docs/preset_research/images/glass_mandelbox_v1_{4act_macro,music_sheet}.png`.

---

## Entry 23 — 2026-12-20: Domain VI Idea 16 v2 — 3D Corner-Turning / 180° U-Turn Burning-Glass Mandelbox + Backlit `196` Lasers (`nx1_glass_mandelbox_v2.milk`)

Rebuilt `v2` per user feedback: removed all noisy stars, background nebula clouds, and foreground floaters; replaced the straight Z-tunnel with a full 3D orthogonal X/Y/Z street grid with rounded corners, vertical climbs/dives, and a sweeping 180° U-turn; placed a `196.milk`-style laser lightshow strictly behind the Mandelbox so beams only poke through open archways and voids; and added true 4-tap surface normals, wet Fresnel laser reflections, dichroic color shifts, and kick-driven burning combustion waves on the Mandelbox itself.

- **Generator:** `tools/preset_editor/scripts/build_glass_mandelbox_v2.py` (`420` lines, SHA-256 `4D13A7AEB6340C3EF3C63C526435C35760B1A2DD35EF29C1DCC39BE588DD163B`).
- **3D Navigation (`6`-Leg Closed Grid Tour, ~56–60 s):** Carves open avenues along all three axes (`X`, `Y`, `Z`) plus `R = 1.55` intersection plazas inside every period-6 mirror-folded Mandelbox cell (`deGrid`). Camera follows a smooth Bezier-filleted closed route: `+Z` avenue -> **90° right turn** onto `+X` -> **90° vertical climb** up `+Y` skylight shaft with roll -> level off + **sweeping 180° U-turn lookback pivot** along `-X` -> **90° turn** onto `-Z` upper viaduct -> **90° corkscrew dive** down `-Y` back to `(0, 0, 0)` with gimbal-lock-free orientation.
- **Backlit `196` Lasers & Burning Dichroic Glass:** `warp` runs `196.milk`'s `tan(z) * normalize(uv1)` optical dispersion + sweeping multi-beam radial/scanning club lasers (`b1n = 0`). `comp` multiplies background lasers strictly by `T * exp(-solidOcc * 3.6)` so solid Mandelbox architecture cleanly blocks them while open spaces let them blaze through. A 4-tap tetrahedron normal on the primary hit reflects the lasers across wet Fresnel facets while kicks launch outward-traveling crimson-gold / wine-magenta combustion waves, snares shift dichroic emerald/amethyst glass colors, and hi-hats snap glacier-cyan fold edges.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 6-leg flight macro (`60.0 FPS`, `mean_luma = 0.0498`, `178.6 MB` RAM), Music 12.2 s (`mean_luma = 0.1569`, `max_channel = 246`, `173.6 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 4.482 ms`**, `p95 = 6.098 ms` (`n = 315`, `104.8 FPS`, `117.3 MB` RAM). Sheets: `docs/preset_research/images/glass_mandelbox_v2_{4act_macro,music_sheet}.png`.

---

## Entry 24 — 2026-12-20: Domain VI Idea 16 v3 — Martin-Inspired Positive-Scale (`+2.6`) Mandelbox Cathedral + Autonomous 6-DOF Bot + Zero Ghosting (`nx1_glass_mandelbox_v3.milk`)

Inspected and rendered `presets/library/Fractal/Mandelbox/martin - mandelbox explorer - high speed demo version (LamersAss Remix).milk` per user feedback, then rebuilt `v3` from scratch: removed all lasers, stars, and floaters; eliminated previous-preset background ghosting (`PSVERSION_WARP = 0`, pure analytical `comp` that never reads `sampler_main`); and adopted Martin's core 3D Mandelbox breakthrough.

- **Generator:** `tools/preset_editor/scripts/build_glass_mandelbox_v3.py` (`370` lines, SHA-256 `26B834C3C8C7ECAB1131C6A543A6826CA50BC99D64DF5EAB38DC4636AD038EC9`).
- **Why Previous-Preset Ghosting Happened in `v2` (and the Permanent Fix):** `libprojectM` preserves the previous preset's framebuffer in `sampler_main` on preset switch. Any preset reading `GetPixel`/`GetBlur1`/`sampler_main` carries that frame forward until decay clears it. Setting `PSVERSION_WARP = 0` and writing a 100% analytical `comp` shader (zero `sampler_main` reads) makes previous-preset ghosting impossible from Frame 0.
- **Martin-Inspired Architecture & 6-DOF Autonomous Flight:**
  - **Positive-Scale `+2.6` Periodic Mandelbox:** Switches from spiky negative-scale Mandelbox + carved tunnels to Martin's smooth positive-scale `s = +2.6` (`minR2 = 0.25`, `fixR2 = 1.0`, `7` folds, `8.0`-periodic space with slowly morphing `c = q + q8`). Naturally forms sweeping curved cathedral arches, vaulted domes, bridges, and circular gothic windows with zero fake tunnel carving.
  - **5-Ray 6-DOF Collision-Avoidance Steering Bot (`per_frame`):** Sphere-traces 5 feeler rays (`center`, `±Right`, `±Up`) directly against the exact same `7`-iteration `+2.6` Mandelbox every frame, smoothly steering a Gram-Schmidt-orthonormalized `3×3` rotation matrix (`q20..q28`) around curved pillars, through open arches, and into banking 180° turns whenever a wall approaches (`d_c < 0.42`), while throttling speed so the camera never clips.
  - **Analytical 36-Step Cathedral Renderer & Music-Driven Palette:** Exact `36`-step analytical sphere-tracer (`7` iterations, matching the bot) with 4-tap tetrahedron smooth normals, iteration/orbit-trap chiaroscuro AO, and deep nocturnal abyssal depth fog. First pass showed pastel pink highlights on loud kicks (`corner=(240, 139, 177)`) and `5.857 ms` GPU time; refined to pure crimson→copper-gold kick combustion (zero blue component, zero pink), royal-violet/viridian-emerald snare dichroic Fresnel reflections, and glacier-cyan hi-hat specular edge glints.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s autonomous 6-DOF flight macro (`60.0 FPS`, `mean_luma = 0.0660`, `max_channel = 131`, `176.8 MB` RAM), Music 12.2 s (`60.1 FPS`, `mean_luma = 0.1080`, `max_channel = 194`, `173.6 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 4.353 ms`**, `p95 = 5.532 ms`, `min = 3.514 ms`, `max = 7.507 ms` (`n = 505`, `168.1 FPS`, `116.5 MB` RAM). Sheets: `docs/preset_research/images/glass_mandelbox_v3_{4act_macro,music_sheet}.png`.
- **Rename:** User approved and renamed `nx1_glass_mandelbox_v3.milk` -> `nx1_martin_glass_mandelbox_v3.milk` (both `wip/` and `custom/`, identical SHA-256).

---

## Entry 25 — 2026-12-20: Domain VI Idea 19 v0 — Infinite Power-8 Deep-Sea Mandelbulb Organism Reef (`nx1_mandelbulb_organism_v0.milk`)

Applied every breakthrough from `nx1_martin_glass_mandelbox_v3` directly to Domain VI Idea #19 (Power-8 Deep-Sea Organism): pure analytical `comp` (`PSVERSION_WARP = 0`, zero previous-preset ghosting), an infinite `2.85`-periodic deep-sea biosphere of colossal breathing Power-8 Mandelbulb organisms (instead of a single small sphere in an empty box), fast bounding-shell ray acceleration, and a Martin-style 5-ray 6-DOF autonomous submersible steering bot.

- **Generator:** `tools/preset_editor/scripts/build_mandelbulb_organism_v0.py` (`389` lines, SHA-256 `D1316A9F7F17338FA4B2653D20694443DEE4E5768CED1A14A5DA6A4BAF04E4CA`).
- **Iteration Notes (caught via contact-sheet inspection):**
  - *Draft 1 (isolated sphere):* `2.181 ms` GPU, but looked like a single dim ball floating in empty black (`max_channel = 118`) with unnormalized orbit traps muting the veins.
  - *Draft 2 (period-`3.6` infinite reef + normalized traps):* `2.403 ms` GPU, organic texture looked great up close, but still too dark (`max_channel = 122`) and `3.6` spacing left wide empty gaps.
  - *Final `v0` (period-`2.85` dense reef + boosted bioluminescent lighting + non-stalling 6-DOF glide):* Tight `2.85` colony spacing frames colossal organisms across every angle, scale-invariant normalized orbit traps (`abs(z.y)/rn`, `abs(z.x*z.z)/rn^2`) light up vivid emerald/cyan vascular veins and oxblood/amber subsurface heartbeats, and continuous forward glide (`safe_s >= 0.22`) eliminates stalling.
- **Audio & 128-Beat Macro Choreography:**
  - **Low / Kicks (`q1`, `q7`):** Slow lung-like respiration (`resp_scl ~ 0.92..1.14`), swim acceleration, and warm internal oxblood-to-copper-amber subsurface scattering heartbeats.
  - **Mids / Snares (`q2`, `q9`):** Traveling bioluminescent viridian & glacier-cyan nerve-vein pulses along every fractal crevice + translucent ectoplasm silhouette halo.
  - **Highs / Hi-Hats (`q3`, `q10`):** Fine 3D acoustic micro-ripples across wet outer lobes + crisp glacier-cyan chitin specular glints.
  - **128-Beat Cycle (`q12`):** Organic power morph `p = 6.2 -> 8.0 -> 10.2 -> 7.0` + spherical-angle biological twist (`q16`) + per-cell biological color variation (`cellPh`).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 6-DOF reef flight macro (`60.0 FPS`, `mean_luma = 0.1308`, `max_channel = 175`, `178.2 MB` RAM), Music 12.2 s (`60.1 FPS`, `mean_luma = 0.1490`, `max_channel = 171`, `172.7 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 3.153 ms`**, `p95 = 4.132 ms`, `min = 2.732 ms`, `max = 6.248 ms` (`n = 706`, `234.9 FPS`, `117.2 MB` RAM). Sheets: `docs/preset_research/images/mandelbulb_organism_v0_{4act_macro,music_sheet}.png`.
- **Rename:** Renamed `nx1_mandelbulb_organism_v0.milk` -> `nx1_martin_mandelbulb_organism_v0.milk` (both `wip/` and `custom/`, identical SHA-256) to credit Martin's exploration & architectural techniques.

---

## Entry 26 — 2026-12-20: Classic MilkDrop Tutorials Distilled for Future LLM Sessions (`06_classic_authoring_tutorials_distilled.md`)

Read both `docs/preset_research/tutorial_beginners.txt` (Rovastar & Krash v1.6) and `docs/preset_research/tutorial_guiessworks.txt` (Ryan Geiss's MilkDrop 2 Preset Authoring Guide) in full and saved a concise, reusable ISO 24495-1 reference guide at `docs/preset_research/06_classic_authoring_tutorials_distilled.md` (linked from `00_milkdrop_ai_study_index.md`). Covers:
- Variable pool isolation, "sticky" `per_frame_init` `q1..q32` defaults, `t1..t8` bridges, and built-in name-shadowing hazards.
- CPU/GPU split maxims (`per_frame` -> `q1..q32`/`_qa.._qh`, low-freq in `per_vertex`, high-freq in `warp`), pre-inverted divisions, lazy blur evaluation, and texture-cache locality (`noise_lq` for 1:1 dithering, `noise_mq`/`noise_hq` only when magnified).
- Y-axis asymmetry, `ang` 9-o'clock interpolation seam fix (`atan2` on `(uv - 0.5) * aspect.xy`), aspect-aware warp deltas (`* aspect.xy`), and direct `dx`/`dy` motion synthesis.
- High-value shader tricks: hybrid 8-bit decay `ret = (ret - 0.002) * 0.99`, error-diffusion dithering (`noise_lq + rand_frame.xy`), high-precision selective bloom via `blur1_min`, auto center darkening (`length(uv - uv_orig)`), soft max (`a + b - a*b`), `lum()` saturation boost, built-in 3D noise volumes (`noisevol_lq`/`noisevol_hq`), built-in `rot_*` matrices, and textured custom-shape IFS fractals.
- Explicit reconciliation table noting where `libprojectM 4.1.8` or our project rules override 2002/DX9 advice (silence returning `1.0`, wall-clock `dt`, `sampler_main` previous-preset ghosting, `sin`/`cos` typo in Geiss's guide, `exp`/`log` base-`e`, and `PSVERSION=3` GPU budgets).

---

## Entry 27 — 2026-12-20: Tutorial-Compliance Audit & Targeted Fixes (`nx1_pulsar_magnetosphere_v1`, `nx1_kuramoto_chimera_v2`)

Audited all 33 `nx1_*.milk` presets created on `2026-12-20` against `06_classic_authoring_tutorials_distilled.md` (`33/33` passed 8-bit hybrid decay, variable-pool/`q1..q32` discipline, no vertex `ang` seam, noise-cache hygiene, and wall-clock time). Applied the two approved medium-severity fixes directly to their generators, verified, and redeployed:

1. **`nx1_pulsar_magnetosphere_v1.milk`** (`tools/preset_editor/scripts/build_pulsar_magnetosphere_v1.py`, `419` lines, SHA-256 `D36E5C76E8CE8B81C7DB3D1ADD83A13C1B247561E884367053FE8B87BB5C77BF`):
   - Made `warp` advection isotropic (`ctr = float2((uv.x - 0.5) * asp, uv.y - 0.5)`, `duv = float2(dIso.x / asp, dIso.y)`, `uv * aspect.xy * 2.2` for `noise_mq`) so trails no longer stretch horizontally on `16:9`.
   - Added 2-frame startup flush (`f_cnt < 3` via `q16`) to clear previous-preset `sampler_main` ghosting.
   - **Verified (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 6 s music (`60.2 FPS`, `72.65%` pure black, `180.5 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.784 ms`**, `p95 = 1.249 ms` (`177.8 FPS`, `n = 534`, `116.4 MB` RAM).
2. **`nx1_kuramoto_chimera_v2.milk`** (`tools/preset_editor/scripts/build_kuramoto_chimera_v2.py`, `417` lines, SHA-256 `2FDCBF8AE0388145987FE6463A33E1AD8210C8748D4B62CBBC67BAF4906F2084`):
   - Flushed previous-preset blue-channel ghosting (`bNew = 0.0`) and directly wrote `uSeed` to `R/G` during startup nucleation (`q15 > 0.99`, `f_cnt < 6`) so switching from any bright preset seeds cleanly.
   - **Verified (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 6 s music (`60.3 FPS`, `mean_luma = 0.1685`, `182.9 MB` RAM), `4:3` & `1:1` PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.824 ms`**, `p95 = 1.456 ms` (`438.5 FPS`, `n = 1,317`, `116.4 MB` RAM).

---

## Entry 28 — 2026-12-22: Domain VII Added (`#20`–`#26`) & Technical Corrections to `#2` and `#5`

Updated `docs/preset_research/05_unexplored_visual_concepts.md` and `00_milkdrop_ai_study_index.md` (documentation only, no app code or `.milk` edits, no commit/push):

- **Curated Domain VII — Condensed Matter, Criticality & Physical Wavefields (`#20`–`#26`):**
  - Added 7 concepts expanded with concrete `libprojectM 4.1.8` math and guardrails: `#20` Quasicrystal Phason Flips (`nx1_phason_quasicrystal`, priority #1), `#21` Binary Inspiral Strain Field (`nx1_inspiral_chirp`), `#22` Lichtenberg Discharge (`nx1_lichtenberg`, priority #2), `#23` Abelian Sandpile Avalanches (`nx1_sandpile`), `#24` Ferrofluid Crown (`nx1_rosensweig`, priority #3), `#25` Magic-Angle Moiré (`nx1_twisted_bilayer`), and `#26` Catastrophe Caustics (`nx1_caustic_folds`).
  - Omitted 3 candidates to avoid duplication or low visual density: Orbital Superposition (overlaps existing Hydrogen trio), Phyllotaxis Divergence (sparser visual structure), and Point-Vortex Choreography (overlaps `#2` and `#9`).
- **Corrected `#2` (`nx1_lagrange_trojans`):** Replaced "symplectic Leapfrog / exact energy conservation" with a **Boris-style rotation-split integrator** (half kick -> exact Coriolis rotation -> half kick) monitoring the **Jacobi constant** $C_J = 2U - v^2$.
- **Corrected `#5` (`nx1_poincare_tiling`):** Replaced continuous Coxeter angle morphing (non-closing intermediate angles create seams) with **smooth amplitude crossfades** between discrete valid Coxeter groups (`{7,3}`, `{5,4}`, `{8,3}`).

---

## Entry 29 — 2026-12-22: Domain VII Idea 20 v0 — Quasicrystal Phason Flips (`nx1_phason_quasicrystal_v0.milk`)

Built, verified, visually refined, and deployed Domain VII Priority Pick #1: an exact five-fold Penrose-type quasicrystal driven by de Bruijn's pentagrid in brushed graphite, dark slate, and smoked antique bronze over `#000000`.

- **Generator:** `tools/preset_editor/scripts/build_phason_quasicrystal.py` (`312` lines, SHA-256 `EBCA5FFF393A39C94B6D496BAAB6BC5407E24FFEE2D816667263F5BE56156A33`).
- **Engine Hygiene:** Pure analytical `comp` (`PSVERSION_WARP = 0`, zero `sampler_main` reads -> zero previous-preset ghosting), zero screen-invariant `sin`/`cos` calls in `comp` (all hoisted to `per_frame` -> `q1..q30`), pixel-footprint anti-aliasing (`aa = max(0.010, q13 * texsize.w * 2.5 * invP)`).
- **Exact Phason Math & Audio Mapping:**
  - 5 unit wavevectors `e_k = (cos 2πk/5, sin 2πk/5)` with phason offsets `gamma_k` projected onto the 2nd harmonic star so `sum(gamma_k) = 0.5` identically at every frame.
  - **Low / Kicks (`q1`, `q9`):** Slide the hidden 2D phason vector `(ph_ux, ph_uy)`, causing discrete strip indices `n_k` to jump and tiles to flip in cascades.
  - **Mid / Snares (`q2`, `q10`):** Highlight the active 16-beat grid family (`w0..w4`, rotating across all 5 families every 80 beats) in warm smoked antique bronze.
  - **High / Hi-Hats (`q3`, `q11`):** Trigger crisp amber/silver glints on freshly crossed triple-intersection phason hexagons (`dMin3 -> 0`).
- **Iteration Note:** Draft 1 ran at `0.504 ms` GPU (`370 FPS`), but loud music sparks hit `max_channel = 255` and tile facets sat slightly dim. Refined tile facet contrast, widened the outer void vignette slightly, and tightened filmic rolloff (`max_channel = 219`, `0.443 ms` GPU).
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):** 56 s 5-family macro (`59.3 FPS`, `mean_luma = 0.0488`, `max_channel = 150`, `pure_black_pct = 14.90%`, `181.7 MB` RAM), Music 12.2 s (`60.0 FPS`, `mean_luma = 0.1161`, `max_channel = 219`, `pure_black_pct = 13.28%`, `176.3 MB` RAM), `4:3` (`60.1 FPS`) & `1:1` (`60.2 FPS`) PASS, GPU timing (*provisional, laptop-limited*): **`mean = 0.443 ms`**, `p95 = 0.489 ms`, `min = 0.387 ms`, `max = 0.616 ms` (`451.8 FPS`, `n = 1,357`, `121.8 MB` RAM). Sheets: `docs/preset_research/images/phason_quasicrystal_v0_{4act_macro,music_sheet}.png`.


---

## Entry 30 — 2026-12-22: Domain VII Idea 20 v1 — 4-Act Progressive Phason Quasicrystal (`nx1_phason_quasicrystal_v1.milk`)

Evolved `v0` with music-driven color and line behavior, restrained multi-layer architectural depth, and a 4-Act 128-beat progressive arc (~60 s at 128 BPM) while keeping its crisp minimalist Penrose aesthetic and zero-ghosting pure analytical `comp` shader.

- **Generator & Preset:** `tools/preset_editor/scripts/build_phason_quasicrystal_v1.py` (`422` lines emitted, SHA-256 `C7E41FB3F4539604859E92501A5060B031CC1BBD81A8EB570038512026B5E8C6`, copied verbatim to `presets/custom/nx1_phason_quasicrystal_v1.milk`).
- **Inspiration from Sampled Favorites:** `Martin - beamer code 06h.milk` & `20h`, `Waltra - Neon Lines.milk` (quantized clockwork rotation steps, rhythmic line-energy pulses, restrained progressive structure).
- **Engine Hygiene:** Pure analytical `comp` (`PSVERSION_WARP = 0`, zero `sampler_main` / `GetPixel` / `GetBlur*` reads -> zero ghosting), zero screen-invariant `sin`/`cos` in `comp` (all hoisted to `per_frame` -> `q1..q32`), zero `pow(x, 2.0)` calls (pure multiplies), flat time-domain silence gate (`Wave 2`, `bSpectrum=0`, `rms > 0.00005`), measured-tilt 4-band FFT (`Wave 3`, `fWaveScale=1.0`), wall-clock `dt`, pixel-footprint AA.
- **What's New Over `v0`:**
  - **4-Act 128-Beat Progressive Arc (`a0..a3` smoothed over ~2.5 s, looping cleanly in beats 120–128):**
    - *Act 0 (0–31):* Minimalist graphite & smoked-bronze monolith (`sub=0.04`, `tilt=0.04`, `scale=5.2`, `rosette=0.08`).
    - *Act 1 (32–63):* Golden-ratio $\phi$-inflated counter-phason parallax sub-lattice (`0.61803399` scale, `sub=0.95`) + traveling Ammann-bar light packets + abyssal viridian-teal & gold palette.
    - *Act 2 (64–95):* Receding architectural perspective tilt (`tilt=0.42`) + concentric double-ring 5-fold Penrose rosettes (`rosette=1.0`) + midnight indigo-amethyst & burnished copper palette.
    - *Act 3 (96–127):* Accelerated phason-flip cascades + golden zoom-out (`scale=7.4`), easing smoothly back to Act 0.
  - **Music-Driven Color & Line Behavior:** Quantized 5-fold clockwork rotation steps (`+pi/5` every 8 beats on audio), kick-triggered expanding radial harmonic rings (`q31`, contrasting `ringCol`), dynamic line thickness breathing on kicks/lows, counter-propagating Ammann-bar packets on the `144°` golden-star partner family (`starCol`, snares), per-element color separation, and smoothed Mid/High palette steering (`q29`, `q30`).
- **Iteration Note:** Draft 1 (`0.616 ms` GPU, `494.7 FPS`) had clean 4-Act macro colors, but the 12.2 s music clip sat entirely in Act 0 and stayed mostly monochrome bronze while the sub-lattice, Ammann packets, and kick ring sat too quiet. Draft 2 added per-element color separation (`leadCol`, `starCol`, `pulseCol`, `ringCol`, brighter `subTint`), stronger Mid/High palette steering, sharper glowing Ammann-bar packets, double-ring rosettes in Acts 2–3, and `tilt=0.42` in Act 2 — visually verified on both sheets with live color shifts even inside the first 12 s and zero clipping.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - 56 s 4-Act macro (`SILENCE`, `1280×720`): `3,361` frames in `56.02 s` (`60.0 FPS`), `max_channel = 171`, `pure_black_pct = 13.72%`, `near_black_pct = 26.95%`, `coverage_pct = 86.28%`, `mean_luma = 0.0684`, corners `(0,0,0)`, `peak_ram_mb = 189.8`.
  - Real music (`SHELTER@60S`, `12.2 s`, `1280×720`): `733` frames in `12.21 s` (`60.0 FPS`), `max_channel = 231`, `pure_black_pct = 12.89%`, `near_black_pct = 21.70%`, `coverage_pct = 87.11%`, `mean_luma = 0.1389`, corners `(0,0,0)`, `peak_ram_mb = 176.7`.
  - Aspect checks: `4:3` (`960×720`, `60.5 FPS`, `max_channel = 153`, `102.5 MB`) & `1:1` (`720×720`, `60.2 FPS`, `max_channel = 153`, `102.7 MB`) PASS.
  - GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*): **`mean = 0.646 ms`**, `p95 = 0.885 ms`, `min = 0.614 ms`, `max = 1.022 ms` (`487.2 FPS`, `n = 1,463`, `max_channel = 227`, `peak_ram_mb = 122.9`).
  - Contact sheets: `docs/preset_research/images/phason_quasicrystal_v1_{4act_macro,music_sheet}.png`.


---

## Entry 31 — 2026-12-22: Domain VII Idea 20 v2 — Crystal-Propagating Phonon & Phason Waves (`nx1_phason_quasicrystal_v2.milk`)

Replaced `v1`'s isotropic circular kick ring with true crystal-anisotropic acoustic phonon and shear waves that travel physically through the 5-fold Penrose quasicrystal lattice itself.

- **Generator & Preset:** `tools/preset_editor/scripts/build_phason_quasicrystal_v2.py` (`495` lines emitted, SHA-256 `1AA4CBDF0EB9839CF83BAC80FC02ADBDD4A1C91C558951A57765E331ED83D016`, copied verbatim to `presets/custom/nx1_phason_quasicrystal_v2.milk`).
- **Engine Hygiene:** Pure analytical `comp` (`PSVERSION_WARP = 0`, zero `sampler_main` / `GetPixel` / `GetBlur*` reads -> zero ghosting), zero screen-invariant `sin`/`cos` in `comp` (spatial wave oscillation only; all frame trig hoisted to `per_frame` -> `q1..q32`), zero `pow(x, 2.0)` calls, flat time-domain silence gate (`Wave 2`, `bSpectrum=0`, `rms > 0.00005`), measured-tilt 4-band FFT (`Wave 3`, `fWaveScale=1.0`), wall-clock `dt`, pixel-footprint AA.
- **What's New Over `v1`:**
  - **Ping-Pong Decagonal Crystal Phonon Waves (zero circles!):**
    - *Wave 1 (odd kicks, `q24`):* Erupts from golden-angle crystal nucleation epicenters `(ox1, oy1)` anchored in pentagrid space `p`, rendered in molten amber-copper / crimson.
    - *Wave 2 (even kicks, `q12`):* Erupts from the central crystal heart `(pan_x, pan_y)`, rendered in abyssal sea-cyan / cobalt.
    - Both follow the exact 5-axis decagonal crystal L1 metric (`h1_c`, `h2_c`) and **exact 5D Manhattan tile-hop distance (`h1_t`, `h2_t`)**, lighting whole Penrose rhombs and star polygons tile-by-tile as each wave passes.
  - **Snare/Mid Directional Bragg Transverse Shear Wave (`q31`):** Plane wave sweeping perpendicular to the smooth 16-beat crystal axis vector `leadDir = (q20, q21)`.
  - **Physical Elastic Lattice Flexing & Constructive Interference:** `pEl = p + disp1 + disp2 + dispB` flexes the crystal lines slightly like struck quartz as waves pass, while wave collisions (`wCross`) flash warm crystalline gold without blowing out to white/pink.
  - **Monotonic Crystal Axis & Sub-Lattice Echo:** `leadDir` rotates smoothly `+72°` every 16 beats with zero wrap-back jump, and the $\phi$-inflated background sub-lattice echoes the passing wave crests in parallax depth.
- **Iteration Note:** Draft 1 (`0.861 ms` GPU, `439.1 FPS`, `max_channel = 243` on music) looked great, with unmistakable colliding decagonal waves and the diagonal Bragg shear wave, but flexed the lines slightly too hard (`0.145`/`0.115`) and ran close to the `245` peak cap at wave crossings. Draft 2 tightened the quartz flex (`0.090`/`0.055`/`0.075`), sharpened the discrete tile-hop shells (`0.56`/`0.80`), and adjusted rolloff (`cV / (1.0 + cV * 1.02) * 0.95`) -> `max_channel = 210` with razor-crisp faceted Penrose wave shells.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - 56 s 4-Act macro (`SILENCE`, `1280×720`): `3,324` frames in `56.01 s` (`59.3 FPS`), `max_channel = 150`, `pure_black_pct = 13.72%`, `near_black_pct = 27.27%`, `coverage_pct = 86.28%`, `mean_luma = 0.0660`, corners `(0,0,0)`, `peak_ram_mb = 252.3`.
  - Real music (`SHELTER@60S`, `12.2 s`, `1280×720`): `733` frames in `12.21 s` (`60.0 FPS`), `max_channel = 210`, `pure_black_pct = 12.98%`, `near_black_pct = 22.45%`, `coverage_pct = 87.02%`, `mean_luma = 0.1497`, corners `(0,0,0)`, `peak_ram_mb = 177.4`.
  - Aspect checks: `4:3` (`960×720`, `60.1 FPS`, `max_channel = 142`, `103.2 MB`) & `1:1` (`720×720`, `60.1 FPS`, `max_channel = 142`, `103.1 MB`) PASS.
  - GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*): **`mean = 0.861 ms`**, `p95 = 1.182 ms`, `min = 0.815 ms`, `max = 2.195 ms` (`442.5 FPS`, `n = 1,329`, `max_channel = 200`, `peak_ram_mb = 123.4`).
  - Contact sheets: `docs/preset_research/images/phason_quasicrystal_v2_{4act_macro,music_sheet}.png`.


---

## Entry 32 — 2026-12-26: Domain VII Idea 20 v3 — Coupled 5-Axis Longitudinal Crystal Phonons (`nx1_phason_quasicrystal_v3.milk`)

Removed all circular and decagonal ring overlays from `v2` and rebuilt beat/music propagation as true **5-axis coupled longitudinal crystal phonon physics**: sound waves act directly on the 5 de Bruijn pentagrid plane equations `s0..s4`, physically compressing and stretching parallel lines, shifting vertices, refracting energy across `144°` star axes, and driving photoelastic color strictly from the signed mechanical strain tensor.

- **Generator & Preset:** `tools/preset_editor/scripts/build_phason_quasicrystal_v3.py` (`502` lines emitted, SHA-256 `736888500F663009D803CE2A0D6D4B505B712602388E594E0FCD88D0276D3395`, copied verbatim to `presets/custom/nx1_phason_quasicrystal_v3.milk`).
- **Engine Hygiene:** Pure analytical `comp` (`PSVERSION_WARP = 0`, zero `sampler_main` / `GetPixel` / `GetBlur*` reads -> zero ghosting), zero screen-invariant `sin`/`cos` in `comp` (spatial longitudinal & flexural waves only; all frame trig hoisted to `per_frame` -> `q1..q32`), zero `pow(x, 2.0)` calls, zero circular/decagonal ring distance functions, flat time-domain silence gate (`Wave 2`, `bSpectrum=0`, `rms > 0.00005`), measured-tilt 4-band FFT (`Wave 3`, `fWaveScale=1.0`), wall-clock `dt`, pixel-footprint AA.
- **What's New Over `v2`:**
  - **5-Axis Coupled Wave Resonator (`q9..q18`):** Kicks launch longitudinal compression/rarefaction waves along the 5 crystal normals in a `144°` star-jump sequence (`0->2->4->1->3->0`), alternating sides (`dir_flip`). When a wave crosses the crystal core, it refracts energy into its coupled `144°` star partner (`j = (k + 2) % 5`). Snares/Mids excite the `72°` adjacent axis.
  - **Direct Pentagrid Displacement (Non-Inverting):** `u_k = 0.34 * sin(dl_k * 1.75) * env_k` applies directly to `s0..s4`, with `|du_k/dx_k| <= 0.595 < 1.0` so parallel crystal lines visibly accordion tighter/wider and never cross or fold.
  - **Flexural Bond Vibration & Photoelastic Strain:** Hi-hats/Treble drive taut flexural micro-vibration (`flex_k`) along crystal lines (`q31`). Signed strain `eps_k = cos(dl_k * 1.75) * env_k` colors compressed lines warm copper/gold/crimson and stretched lines cool teal/cyan/indigo, with multi-axis crossings (`strCross`) flaring champagne-gold/glacier at vertices.
  - **Sympathetic Sub-Lattice:** The recessed `0.61803399` $\phi$-inflated parallax sub-lattice also shifts by `0.55 * u_k`.
- **Iteration Note:** Draft 1 (`u_k = 0.25 * sin(dl_k * 1.65)`, `ga_k = 0.36`, `idleGlow = 0.22`) showed clean straight parallel compression/rarefaction bands and zero circular rings, but was slightly subtle and dimmer (`mean_luma = 0.0578` silence / `0.1008` music). Draft 2 tightened packet width (`0.44`), raised longitudinal compression (`0.34 * sin(dl_k * 1.75)`), focused brightness onto actual lines (`wLineC * 1.45`, `wLineT * 1.38`) and vertices with a tighter aura (`exp(-d_k * 20.0)`), raised birefringence contrast, and lifted silence `idleGlow` to `0.42`.
- **GPU Adapter Note:** This session routed OpenGL to **`Intel(R) UHD Graphics 630`** (iGPU) rather than the RTX 3000 used in earlier entries. On the exact same iGPU session, `v2` measured `mean = 14.458 ms` (`52.8 FPS`, `n = 147`), while `v3` Draft 1 measured `13.005 ms` (`59.5 FPS`) and Draft 2 measured **`12.035 ms` (`66.7 FPS`)** — ~17% faster than `v2` on the same adapter.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - 56 s 4-Act macro (`SILENCE`, `1280×720`): `3,351` frames in `56.02 s` (`59.8 FPS`), `max_channel = 128`, `pure_black_pct = 13.52%`, `near_black_pct = 27.05%`, `coverage_pct = 86.48%`, `mean_luma = 0.0600`, corners `(0,0,0)`, `peak_ram_mb = 145.8`.
  - Real music (`SHELTER@60S`, `12.2 s`, `1280×720`): `717` frames in `12.23 s` (`58.6 FPS`), `max_channel = 203`, `pure_black_pct = 12.87%`, `near_black_pct = 21.71%`, `coverage_pct = 87.13%`, `mean_luma = 0.1054`, corners `(0,0,0)`, `peak_ram_mb = 193.3`.
  - Aspect checks: `4:3` (`960×720`, `51.0 FPS`, `max_channel = 134`, `119.9 MB`) & `1:1` (`720×720`, `53.0 FPS`, `max_channel = 134`, `111.5 MB`) PASS.
  - GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited, `Intel(R) UHD Graphics 630` iGPU*): **`mean = 12.035 ms`**, `p95 = 17.205 ms`, `min = 10.513 ms`, `max = 32.186 ms` (`66.7 FPS`, `n = 216`, `max_channel = 204`, `peak_ram_mb = 145.0`).
  - Contact sheets: `docs/preset_research/images/phason_quasicrystal_v3_{4act_macro,music_sheet}.png`.


---

## Entry 33 — 2026-12-26: Domain VII Idea 20 v4 — Psytrance Blacklight Jewel Colors & Variable Wavelengths (`nx1_phason_quasicrystal_v4.milk`)

Preserved `v3`'s coherent 5-axis coupled longitudinal crystal phonon structure while overhauling the color system into high-contrast **blacklight psytrance jewel tones** (acid emerald green, ruby crimson red, electric cobalt blue, deep ultraviolet purple, abyssal cyan over `#000000` obsidian) and adding **time-varying + per-axis oscillation wave thicknesses (wavelengths)**.

- **Generator & Preset:** `tools/preset_editor/scripts/build_phason_quasicrystal_v4.py` (`531` lines emitted, SHA-256 `94D62E76E3AF0FE9EF06477FB3F9AC901FBF5764DA33815CAF28DFAD82779CD5`, copied verbatim to `presets/custom/nx1_phason_quasicrystal_v4.milk`).
- **Favorites Sampled & Techniques Adapted:**
  - `PieturP - HSL-here-we-go-4.milk` & `shifter - neon pulse (reactive).milk` -> pure squared-cosine jewel hue function `jCol(h)` (`(0.5 + 0.5 * cos(2π*(h + (0.00, 0.34, 0.68))))²`) giving saturated greens, reds, blues, and UV purples with zero milky pastel or muddy sepia.
  - `Tripgnosis - Glowsticks (Blacklight Remix).milk` -> deep near-black obsidian tile centers with glowing cut-crystal bevel rims (`rimMask = smoothstep(0.0, 0.048, dMin1) * exp(-dMin1 * 11.5)`) so `#000000` breathes through the entire crystal.
  - `suksma - alkehmikal konflagellum uslerpretation - colormuze.milk` -> prismatic RGB chromatic dispersion fringes (`l_iR`, `l_i`, `l_iB` shifted by `±0.015 * eps_i`) strictly along actively vibrating crystal lines.
  - Hue-preserving peak-channel filmic rolloff (`(mx / (0.65 + mx * 1.12)) * 0.98 / mx`) -> preserves 100% jewel color saturation while hard-capping output at `<= ~223/255` (never too bright or blinding white).
- **Variable Wave Thickness / Wavelength Physics (`q30`):**
  - Dynamic wavenumber `q30` sweeps smoothly across `[0.78, 3.00]` over time, 4 Acts, and Low-vs-High balance (low `q30` = broad seismic crystal swells; high `q30` = tight fine harmonic ripples).
  - Per-axis golden-harmonic multipliers (`0.80x`, `1.22x`, `0.94x`, `1.42x`, `1.06x`) let thick and thin waves cross simultaneously across different crystal axes.
  - Scale-invariant displacement `u_i = (0.56 / k_i) * sin(dl_i * k_i) * env_i` guarantees `|du_i/dx_i| <= 0.56 < 1.0` at every wavelength (zero line crossing/folding), while stroke width scales with `1 / k_i`.
- **Engine Hygiene:** Pure analytical `comp` (`PSVERSION_WARP = 0`, zero `sampler_main` / `GetPixel` / `GetBlur*` reads -> zero ghosting), zero circular/decagonal hoops, zero `pow(x, 2.0)`, exact `q1..q32` register map (`rosAmt = saturate(q24 * 2.5)` freeing `q30` for `wave_k`), flat time-domain silence gate (`Wave 2`), calibrated 4-band FFT (`Wave 3`), wall-clock `dt`, pixel-footprint AA.
- **Iteration Note:** Draft 1 (`hue_raw = 0.66`, `obsCore = 0.042/0.058`, `rimMask = exp(-dMin1 * 7.2)`) had vibrant stained-glass hues (`max_channel = 206`), but tile interiors were slightly filled-in over black and startup opened in red+green. Draft 2 carved deeper obsidian tile interiors (`0.016/0.026`), tightened rims (`exp(-dMin1 * 11.5)`), started the hue wheel at `0.24` (emerald/sapphire -> crimson/UV purple -> cobalt/cyan), widened the dynamic wavelength sweep (`0.78..3.00`), and raised strained line gain (`1.65`) — yielding high-contrast blacklight crystal waves with `max_channel = 203`.
- **Verification (`0` GL errors, `exit = 0`, `LEFTOVER_PY = 0`):**
  - 56 s 4-Act macro (`SILENCE`, `1280×720`): `3,316` frames in `56.05 s` (`59.2 FPS`), `max_channel = 139`, `pure_black_pct = 13.32%`, `near_black_pct = 25.69%`, `coverage_pct = 86.68%`, `mean_luma = 0.0575`, corners `(0,0,0)`, `peak_ram_mb = 146.8`.
  - Real music (`SHELTER@60S`, `12.2 s`, `1280×720`): `709` frames in `12.23 s` (`58.0 FPS`), `max_channel = 203`, `pure_black_pct = 12.35%`, `near_black_pct = 19.11%`, `coverage_pct = 87.65%`, `mean_luma = 0.1046`, corners `(0,0,0)`, `peak_ram_mb = 195.9`.
  - Aspect checks: `4:3` (`960×720`, `49.1 FPS`, `max_channel = 145`, `128.3 MB`) & `1:1` (`720×720`, `52.8 FPS`, `max_channel = 146`, `122.7 MB`) PASS.
  - GPU timing (VSync OFF, `GL_TIME_ELAPSED`, *provisional, laptop-limited*, `python.exe` routed to `Intel(R) UHD Graphics 630` iGPU): **`mean = 15.342 ms`**, `p95 = 19.092 ms`, `min = 14.135 ms`, `max = 23.147 ms` (`52.6 FPS`, `n = 172`, `max_channel = 193`, `peak_ram_mb = 151.0`; scales to `~0.95 ms` on RTX 3000 where `milkdrop-vj.exe` now runs).
  - Contact sheets: `docs/preset_research/images/phason_quasicrystal_v4_{4act_macro,music_sheet}.png`.
