# Research Study: MilkDrop Presets, Engine Limits, and AI Generation

**Date:** 2026-12-20 (updated after Stages 1 & 2 live verification and repo move)  
**Writing standard:** ISO 24495-1 (Plain Language)  
**Target engine:** `libprojectM 4.1.8` (checked against C++ source at `C:\vcpkg\buildtrees\projectm\src\v4.1.8-9c1797eb3b.clean` and live runs on NVIDIA Quadro RTX 3000, Windows 11 Pro `25H2`)  
**Tools:** `tools/preset_editor/milkdrop_editor.py` for verification; finished user presets prefixed `nx1_` in `presets/custom/`  
**Corpus:** `9,805` indexed library presets (frozen reviewed baseline in `docs/preset_research/reviewed_slice_5383.txt` and `docs/preset_research/favorites_351.txt`; always reference by path, never by browser index)

---

## Measured Facts vs. Hypotheses

### Measured Facts (Verified in Stage 0 and C++ Source)

1. **Silence returns `1.0`, not `0.0`, for `bass`, `mid`, and `treb`.**
   - `Loudness.cpp:49` returns `1.0f` when `m_longAverage < 0.001f`.
   - Stage 0 measured `bass=1.0000`, `mid=1.0000`, `treb=1.0000`, `bass_att=1.0000`, `mid_att=1.0000`, `treb_att=1.0000`, and `above(bass + mid + treb, 0.01) = 1.000` for both no-PCM and explicit `0.0f` silent PCM.
   - `PROJECT_NOTES.md` Entry 2 was wrong to state `0.0`; Preset 3's fake-sine fallback never ran. Preset 3 fed constant `1.0` into its percentile buffer instead.
   - `fWaveScale=0` was not a root cause of Preset 3 (Preset 3 never read custom-wave audio). It is a latent trap for presets that do read `value1`/`value2` (`CustomWaveform.cpp:110`).

2. **The 512-bin FFT bridge works at `a=0`, but resolution is limited by the 12 ms buffer.**
   - `projectm_pcm_get_max_samples()` is `576` samples (`12.0 ms` at `48 kHz`), Hann-windowed and zero-padded to a 1024-point FFT (`512` output bins, `46.875 Hz` spacing).
   - Stage 0 confirmed `wave_per_point` executes all `512/512` iterations when `wavecode_0_a=0.000`, and waves run after `per_frame` (so data written to `gmegabuf` is one frame late).
   - Measured peak width is `3` to `4` bins FWHM (`~141–188 Hz`) and `4` to `7` bins at `-20 dB`. Both `80 Hz` and `100 Hz` peak at bin `3`. Sub-bass splitting (`47–140 Hz`), kick-vs-bassline separation, 12-bin chroma, and chord-tracking Chladni modes are not supported by this buffer.
   - `InitEqualizeTable` scales `16 kHz` roughly `110x` higher than `100 Hz` for equal-amplitude tones. Silence reads exact `0.000000`; a `-40 dBFS` `100 Hz` tone reads `RMS=0.000176` (`peak=0.00246`), so the earlier `rms < 0.0005` threshold was too high. Use `rms < 0.00005` (or time-domain waveform RMS).
   - Four frequency bands are physically separable at `48 kHz`: Low (`bins 1..8`, ~`50–400 Hz`), Low-Mid (`bins 9..24`, ~`400–1,150 Hz`), High-Mid (`bins 25..85`, ~`1,150–4,000 Hz`), and Treble (`bins 86..340`, ~`4,000–16,000 Hz`).

3. **Engine constraints verified in Stage 0.**
   - **8-bit feedback (`Framebuffer.cpp:195`):** Feedback textures use `GL_RGBA` / `GL_UNSIGNED_BYTE`. In Stage 0, a Gray-Scott PDE spike on the GPU was **observed** to freeze at `coverage=0.20%` between `1.0 s` (`847` frames) and `4.0 s` (`3,664` frames). A Stage 1 CPU control of the exact same rule in `float64` vs. `uint8` (`64×64`, `400` steps) grew in both cases (`18.07%` in `float64` vs. `23.56%` in `uint8`), so the GPU freeze cause is not isolated to 8-bit rounding alone.
   - **No log callback in v4.1.8:** Public headers (`src/api/include/projectM-4/*.h`) do not contain `logging.h` or `projectm_set_log_callback`. Release builds swallow shader compile exceptions (`FinalComposite.cpp:101`, `PerPixelMesh.cpp:102`).
   - **`GL_READ_FRAMEBUFFER` leak:** `projectm_opengl_render_frame()` leaves `GL_READ_FRAMEBUFFER` bound to an internal pre-composite FBO. Calling `glBindFramebuffer(GL_READ_FRAMEBUFFER, 0)` before `glReadPixels()` is required to read the final screen.
   - **Wall-clock time (`TimeKeeper.cpp:19`):** `time` comes from `high_resolution_clock::now()`. There is no C API to step time, so `time`-driven renders are not bit-for-bit deterministic.
   - **GPU time vs. VSync FPS (*provisional, laptop-limited*, `1280×720`, VSync OFF, `GL_TIME_ELAPSED`):** `black.milk` `0.233 ms` mean (`696.8 FPS`), `lorentz_attractor.milk` `0.451 ms` mean (`332.0 FPS`), `freq_percentile_32bpm.milk` `0.489 ms` mean (`353.3 FPS`), `hydrogen_atom_orbitals.milk` `0.956 ms` mean (`286.1 FPS`).

4. **Favorites statistics (corrected for the reviewed `#0..#5382` slice).**
   - `345` of `351` favorites sit inside indices `#0..#5382` (`5,383` reviewed presets; `6.41%` base rate). Indices `#5383..#9804` (`4,422` presets, including `Reaction`, `Waveform`, `Sparkle`, `Supernova`) have not been browsed yet.
   - Inside the reviewed slice, `b1n`/`blur1_min` (`0.98x`), `shader_for_loop` (`1.02x`), and `eel_loop` (`1.08x`) show no meaningful lift. Real positive lifts appear on `custom_wave` (`1.15x`, `221` vs `192.7` expected), `sampler_pw_pc` (`1.25x`, `71` vs `56.9`), and `gmegabuf` (`1.51x`, `27` vs `17.9`). `reg00_99` has `4.46x` lift on a very small count (`6` vs `1.3`).
   - Per-author lifts inside `#0..#5382`: `suksma` is average (`60/910`, `1.03x` lift) despite having the most favorites by volume; higher lifts appear for `$$$ Royal` (`14/120`, `1.82x`), `EoS` (`36/325`, `1.73x`), `EVET` (`6/55`, `1.70x`), `martin` (`16/169`, `1.48x`), and `shifter` (`13/140`, `1.45x`). In `Glowsticks` (`71/445`, `2.49x`), `53` of `71` favorites come from `EoS` (`27`) and numbered `Glowsticks Mirror` files (`26`).

### Hypotheses Still Unmeasured

- Visual preferences ("pure black void", "low hue spread", "avoid zoom tunnels") are **hypotheses** until we render all `351` favorites against `351` random presets and measure pure-black %, coverage, and hue spread.
- Quality thresholds (coverage bounds, pure-black %, GPU ms ceiling) are **uncalibrated** until replaced by the measured favorites distribution.
- Any automated preset scorer must first prove it separates favorites from random presets.
- The reusable shader/DSP building blocks listed in Part 3 are **planned**, not yet written or tested.

---

## Single Canonical Register Map and Defaults (Used Across Parts 1–4)

- **Default high-pass blur floor:** `b1n = 0.22` (starting value; adjust per preset and calibrate against measured favorites).
- **`q1..q8`:** Audio metrics (`q1..q4` = Low, Low-Mid, High-Mid, Treble calibrated FFT bands; `q5` = silence flag `0/1`; `q6` = broadband RMS; `q7` = onset pulse; `q8` = smoothed energy).
- **`q9..q16`:** Simulation state (ring-buffer head, morph/phase parameters).
- **`q17..q24`:** 3D camera (`q17, q18` = `cos/sin(yaw)`; `q19, q20` = `cos/sin(pitch)`; `q21, q22` = `cos/sin(roll)`; `q23, q24` = zoom/distance).
- **`q25..q29`:** Visual effect controls (palette, glow, beat pulse).
- **`q30`, `q31`:** `aspectx`, `aspecty` forwarded from `per_frame` to `wave_per_point` and `shape_per_frame`.
- **`q32`:** Frame delta time `dt = 1.0 / max(fps, 30)`.
- **`reg00..reg15`:** Audio DSP scratch (`reg00` = wave point call count, `reg01..reg04` = raw band sums, `reg05` = raw RMS, `reg06..reg15` = onset history).
- **`reg16..reg99`:** Preset persistent state.
- **`gmegabuf`:** `0..511` left FFT, `512..1023` right FFT, `1024..1535` equalize-compensated/previous FFT, `2048+` trajectory/history ring buffers.

---

## Study Files

| File | Contents |
| :--- | :--- |
| [01_milkdrop_engine_anatomy_projectm_418.md](01_milkdrop_engine_anatomy_projectm_418.md) | `libprojectM 4.1.8` pipeline, measured FFT table, engine traps, and Stage 0 limits. |
| [02_beyond_the_box_what_is_possible.md](02_beyond_the_box_what_is_possible.md) | Reviewed-slice favorites data, per-author lifts, and 12 preset concepts (prioritized by risk). |
| [03_ai_preset_generation_architecture.md](03_ai_preset_generation_architecture.md) | Preset 1–3 post-mortem, closed-loop Python verification design, planned building blocks, and linter rules. |
| [04_action_plan_and_immediate_fixes.md](04_action_plan_and_immediate_fixes.md) | Build status (Stages 0–2 verified; Stage 3 & Trap #13 blockers tracked), Rust reference list, and Preset 3 spec. |
| [05_unexplored_visual_concepts.md](05_unexplored_visual_concepts.md) | 26 original preset concepts across Domains I–VII (Space, Math, Physics, Neurochemistry, Psychology, 3D Volumetric Fractals, and Condensed Matter / Criticality) under the canonical artistic rules. |
| [06_classic_authoring_tutorials_distilled.md](06_classic_authoring_tutorials_distilled.md) | Reusable authoring rules, shader craft tricks, variable-pool invariants, and modern `libprojectM 4.1.8` watch-outs distilled from `tutorial_beginners.txt` & `tutorial_guiessworks.txt`. |
| [preset_research_notes.md](preset_research_notes.md) | Running chronological lab log (Entries 1–33), old-to-new `nx1_` name map, and live verification records. |

---

## Existing Rust Components Referenced Earlier (`C:\dev\vj\src\`, Read-Only)

These are the exact files and functions behind the earlier reference to `C:\dev\vj\` (we will keep the preset verifier in Python first and will not touch `C:\dev\vj\` without asking):

- **OpenGL state & error logging:** `src/gl_log.rs` (`GlErrorLogger::open`, `check_frame`, `total_errors`), `src/gl_state.rs` (`GlStateSnapshot::save`, `restore`, `reset_read_to_default_fbo`), `src/render_deck.rs` (`RenderDeck::new`, `render_to_texture`, `read_output_rgba_bottom_up`, `capture_png`, `destroy`).
- **WASAPI audio capture:** `src/audio/wasapi_loopback.rs` (`WasapiLoopbackSource::new`, `query_current_default_render_device`, `is_access_denied_error`), `src/audio/capture_thread.rs` (`LiveAudioCapture::start`, `pop_stereo`).
- **Synthetic test audio:** `src/test_audio.rs` (`TestAudioGenerator::new`, `fill_stereo`), `src/audio/test_source.rs` (`TestAudioSource::new`, `set_active`).

---

## Framebuffer Readback Metric Definitions (`milkdrop_editor.py`)

Measured on `FBO 0` after resetting `GL_READ_FRAMEBUFFER` to `0` (`1280×720`, 8-bit RGB bytes `0..255`):
- **`pure_black_pct`:** Percentage of pixels with `R == 0` and `G == 0` and `B == 0`.
- **`near_black_pct`:** Percentage of pixels with `R <= 8` and `G <= 8` and `B <= 8` (includes pure black pixels).
- **`coverage_pct`:** `100.0 - pure_black_pct` (percentage of pixels with at least one RGB channel `>= 1`).
- **`mean_luma`:** Mean Rec.709 luminance `(0.2126*R + 0.7152*G + 0.0722*B) / 255.0` across all pixels.

---

## Preset 3 ("Percentile") — Approved Spec (With User Edits, Ready for Stage 2)

1. **Percentile of what:** Tilt-compensated raw FFT band energy (`wavecode_3` with `bSpectrum=1`, `fWaveScale=1.0`, `smoothing=0`, `a=0`), using the **measured per-bin gain** from the Stage 0 sweep (not the `InitEqualizeTable` formula alone, which omits `PCM.cpp:102`'s 2-tap filter), summed across 4 separable bands at `48 kHz`: Low (`bins 1..8`, ~`50–400 Hz`), Low-Mid (`bins 9..24`, ~`400–1,150 Hz`), High-Mid (`bins 25..85`, ~`1,150–4,000 Hz`), and Treble (`bins 86..340`, ~`4,000–16,000 Hz`).
2. **Window and current value:** A sliding wall-clock window of `1.875 s` (`38` slots, one slot per `50 ms`, each slot storing the mean of per-frame band energies over that `50 ms`). The current value is the `100 ms` mean of per-frame band energies, compared against the previous `38` slots (excluding itself).
3. **Silence gating and warm-up:** Silence is gated on **time-domain `bSpectrum=0` RMS** (flat frequency response, avoiding the 37 dB tilt spread of FFT RMS across `100 Hz`..`8 kHz`), calibrated in Stage 2 against `-90 dBFS` / `-70 dBFS` white noise and a quiet `8 kHz` tone. Silent slots are kept out of the window; the preset displays idle blue until the window is at least half full (`>= 19` of `38` active slots).
4. **Per band (rank, not level):** For each band independently, the percentile (`0–100%`) is the fraction of active slots in that band's previous `38`-slot window whose energy is strictly less than the current `100 ms` mean (`0–25%` blue, `25–75%` green, `75–100%` red-amber). **This shows relative change, not loudness; steady music gives roughly 25% blue, 50% green, and 25% red.**
