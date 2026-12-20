# Part 4: Approved Build Order and Immediate Fixes

**Date:** 2026-12-19 (revised after user review and Stage 0 measurements)  
**Writing standard:** ISO 24495-1 (Plain Language)  
**Rules:** Runs of `60 s` or less, `1280×720` default, Release / VSync-OFF GPU timing labeled *provisional, laptop-limited*, do not touch `C:\dev\vj\` without asking, stop and report after each stage.

---

## Stage 0 — Python Calibration Harness and Verification (Completed)

Extended ``tools/preset_editor/milkdrop_editor.py`` (`--verify-seconds`) with:
- Synthetic stereo float PCM injection (`none`, `silence`, `tone:<Hz>[:amp]`, `sweep:<Hz1>-<Hz2>[:amp]`, `impulse[:bpm[:amp]]`) via `projectm_pcm_add_float()`.
- `GL_READ_FRAMEBUFFER` reset to `0` before `glReadPixels()` (fixed pre-composite FBO readback leak in `libprojectM 4.1.8`).
- Pure-black %, near-black % (`<= 8`), coverage %, and mean luma readback.
- Optional VSync OFF (`--vsync 0`) and OpenGL `GL_TIME_ELAPSED` GPU timer queries (`--gpu-timing`).
- Built-in `--probe-bmt` (`bass`/`mid`/`treb` + `_att` readout) and `--read-bands <N>` diagnostic decoder with a Blue-channel shader-compile sentinel.
- Runtime check for `projectm_set_log_callback` (confirmed absent in `libprojectM 4.1.8` headers/DLL) plus optional `glDebugMessageCallback`.

---

## Stage 1 — `presets/custom/nx1_hydrogen_atom_orbitals*.milk` (Live-Verified & Approved)

- **Visual runs separated from GPU timing runs:** Visual metrics (`pure_black_pct`, `near_black_pct`, `coverage_pct`, `mean_luma`) and PNG captures are taken at **60 FPS (VSync ON)** with wall-clock-paced PCM injection. VSync OFF is used only for `GL_TIME_ELAPSED` GPU timing.
- **No fixed `% black` target:** The user judges cleanliness directly from the saved per-step PNGs in `notes/stage1_hydrogen/`.
- **Measured step-by-step progression (`1280×720`, VSync ON ~60 FPS, `2.0 s` silence PCM, `0` GL errors on all runs):**
  - `step0_baseline.png`: `pure_black=0.61%`, `near_black=20.84%`, `coverage=99.39%`, `mean_luma=0.1113` (GPU VSync OFF: `0.957 ms` mean, *provisional, laptop-limited*).
  - `step1_highpass_blur.png` (`b1n=0.22` + `max(0, GetBlur1 - blur1_min)`): `pure_black=0.54%`, `mean_luma=0.1098`.
  - `step2_warp_floor.png` (`warp` `- 1.5/255.0`): `pure_black=0.61%`, `mean_luma=0.1093`.
  - `step3_prob_cutoff.png` (`prob *= smoothstep(0.018, 0.12, prob)`): `pure_black=48.27%`, `mean_luma=0.0693`.
  - `step4_black_gate.png` (`comp` `ret *= smoothstep(0.015, 0.06, lum(ret))`): `pure_black=55.05%`, `mean_luma=0.0720`.
  - `step5_hygiene.png` (`fGammaAdj=1.0`, `fWaveScale=1.0`, `q30/q31` aspect): `pure_black=55.05%`, `mean_luma=0.0720` (`0` differing pixels vs. `step4_black_gate.png`).
  - `step6_final.png` & `cycle_contact_sheet.png` (Stage 1b: per-orbital radial scales, matched particle shells, $C^2$ soft spherical rolloff reaching exact `0.0` at `r_outer = 0.80`): full `28.57 s` cycle (every `4 s`) holds `78.0%–84.2%` pure black (`0.856 ms` mean GPU, *provisional, laptop-limited*).
  - `stage1c_cycle_contact_sheet.png` & `stage1c_music_contact_sheet.png` (Stage 1c: fixed particle Y-flip at `4 s`, restored 1,024-dot dual shells, reduced nucleus radius by 25%).
  - **Stage 1d–1f final live-verified trio (`presets/custom/`):** `nx1_hydrogen_atom_orbitals.milk` (Calm, wall-clock morph), `nx1_hydrogen_atom_orbitals_pulse.milk` (`+12%` radius / `+25%` glow, capped at `3.15`), and `nx1_hydrogen_atom_orbitals_surge.milk` (Surge v2, boost-scaled outer rim taper removing the circular halo; live-verified smooth and accepted).

---

## Stage 2 — `nx1_freq_percentile_32bpm.milk` (Live-Verified; `mid` Default Kept, Awaiting Promotion OK)

### Approved Spec (With User Edits)
1. **Percentile of what:** Tilt-compensated raw FFT band energy (`wavecode_3` with `bSpectrum=1`, `fWaveScale=1.0`, `smoothing=0`, `a=0`), using the **measured per-bin gain** from the Stage 0 sweep (not the `InitEqualizeTable` formula alone), summed across 4 separable bands at `48 kHz`: Low (`bins 1..8`, ~`50–400 Hz`), Low-Mid (`bins 9..24`, ~`400–1,150 Hz`), High-Mid (`bins 25..85`, ~`1,150–4,000 Hz`), and Treble (`bins 86..340`, ~`4,000–16,000 Hz`).
2. **Window and current value:** A sliding wall-clock window of `1.875 s` (`38` slots, each slot storing the `50 ms` mean of per-frame values). The current value is the `100 ms` mean of per-frame values, compared against the previous `38` slots (excluding itself).
3. **Silence gating and warm-up:** Silence is gated on **time-domain `bSpectrum=0` RMS** (flat frequency response, calibrated in Stage 2 against `-90 dBFS` and `-70 dBFS` white noise plus a quiet `8 kHz` tone). Silent slots stay out of the window; show idle blue until the window is at least half full (`>= 19` of `38` slots).
4. **Per band (rank, not level):** For each band independently, the percentile (`0–100%`) is the fraction of active slots in that band's previous `38`-slot window whose energy is strictly less than the current `100 ms` mean (`0–25%` blue, `25–75%` green, `75–100%` red-amber). **This shows relative change, not loudness; steady music gives roughly 25% blue, 50% green, and 25% red.**

- **Stage 2 test stimuli to add to `milkdrop_editor.py` and run (reset preset between stimuli; warm up `Loudness` where relevant):**
  - `silence`, `-90 dBFS` and `-70 dBFS` white noise, and a quiet `8 kHz` tone (silence-gate calibration).
  - Pure tones in each of the 4 bands (`100 Hz`, `700 Hz`, `2,000 Hz`, `8,000 Hz`) and `sweep:50-8000`.
  - A tone amplitude-modulated at a `1.875 s` period (expect a smooth `0 -> 100%` sweep).
  - Steady white noise (expect roughly uniform percentiles: ~25% blue, 50% green, 25% red).
  - A stereo signal with `L != R` (also needed for Concept `#6 Stereo Lissajous Laser Cage`).
  - A short real music clip.

---

## Stage 3 — Static Linter and Favorites Empirical Baseline (Python)

1. **Static `.milk` linter (`tools/milk_lint.py`):**
   - Checks sequential line numbering (`1..N`), leading backticks on shader lines, scope-valid EEL2 variables (`aspectx`/`aspecty` forbidden in `wave_per_point`/`shape_per_frame`), Trap #13 Y-flip/aspect conventions when combining waves or shapes with `comp`, `fWaveScale=0` with custom waves, `M_PI_2`, `sampler_state`/`sampler_randXX`, and `shapecode num_inst > 250`.
   - Uses the canonical `q`/`reg`/`gmegabuf` map and `b1n = 0.22` default.
   - Note: A DSL-to-`.milk` compiler is **not** part of Stage 3; it is deferred until we see whether the linter + planned building blocks are sufficient.
2. **Favorites vs. random baseline measurement (batched within light-load limits):**
   - Render all `351` favorites and `351` random non-favorites (from the reviewed `#0..#5382` slice to avoid unreviewed-folder bias) in short `<= 60 s` Python batches using `milkdrop_editor.py`.
   - Measure `pure_black_pct`, `coverage_pct`, `mean_luma`, hue spread, and GPU `ms` (`GL_TIME_ELAPSED`, VSync OFF).
   - Replace all uncalibrated threshold hypotheses with the measured favorites distribution.
   - Test whether any automated score actually separates the `351` favorites from the `351` random presets before trusting it.
3. **Contact sheet output:**
   - Render a compact multi-stimulus PNG contact sheet (`Silence | Warmed Kick | Low Tone | High Tone | Music Clip`) for direct visual inspection (no separate external VLM required).

---

## Stage 4 — First Showcase Presets (Low-Risk First) and 8-Bit PDE Spike

0. **Trap #13 pre-Stage-4 blockers — CLEARED (`tools/preset_editor/scripts/verify_trap13_followups.py`):**
   - `PSVERSION_COMP=0` confirmed identical Y-flip/aspect behavior (`Wave (0.2994, 0.9451)`, `Shape (0.6996, 0.7493)`).
   - `warp` `GetPixel(uv + (0, +0.15))` shifts both wave (`dv = -0.146`) and shape (`dv = -0.154`) upward -> `warp` `uv.y` runs top-to-bottom identically to `comp`.
   - Unified inverse rule verified to `<= 1 px` (`<= 0.0014`) across `16:9` (`1280×720`), `4:3` (`960×720`), and `1:1` (`720×720`).
   - *(First Domain I preset built & verified in `wip/`: `tools/preset_editor/wip/nx1_pulsar_magnetosphere.milk` via `build_pulsar_magnetosphere.py`.)*

1. **Low-risk showcase pack (wave + `gmegabuf` architecture, like `lorentz_attractor.milk`):**
   - `#6` Stereo Lissajous Laser Cage (left/right stereo phase scope)
   - `#3` Hopf Fibration Loom
   - `#9` Aizawa / Thomas Strange Flock
2. **Optional PDE feasibility spike (`#1` 2D Standing-Wave Plate or `#4` Abyssal Gray-Scott Coral):**
   - Stage 0 observed a GPU freeze on Gray-Scott, while a Stage 1 CPU control (`float64` vs. `uint8`) showed `uint8` did not freeze (`23.56%` coverage at 400 steps). Isolate why the GPU shader froze before committing to `#1` or `#4`.
3. **Deferred until precision and GPU-time data exist:**
   - `#2` Schwarzschild Gravitational Lensing (renamed from Kerr)
   - `#11` SDF Raymarching / 16-bit Z-buffer
   - DSL-to-`.milk` compiler
   - Rust verifier in `C:\dev\vj\` (only revisit if Python proves too slow; do not modify `C:\dev\vj\` without asking).

---

## Exact Rust Components in `C:\dev\vj\src\` (Reference Only, Untouched)

- `src/gl_log.rs`: `GlErrorLogger::open`, `check_frame`, `total_errors`
- `src/gl_state.rs`: `GlStateSnapshot::save`, `restore`, `reset_read_to_default_fbo`
- `src/render_deck.rs`: `RenderDeck::new`, `render_to_texture`, `read_output_rgba_bottom_up`, `capture_png`, `destroy`
- `src/audio/wasapi_loopback.rs`: `WasapiLoopbackSource::new`, `query_current_default_render_device`, `is_access_denied_error`
- `src/audio/capture_thread.rs`: `LiveAudioCapture::start`, `pop_stereo`
- `src/test_audio.rs`: `TestAudioGenerator::new`, `fill_stereo`
- `src/audio/test_source.rs`: `TestAudioSource::new`, `set_active`
