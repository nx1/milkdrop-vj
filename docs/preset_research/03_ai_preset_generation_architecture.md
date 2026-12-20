# Part 3: AI Preset Generation Architecture

**Date:** 2026-12-19 (revised after Stage 0 measurements)  
**Writing standard:** ISO 24495-1 (Plain Language)  
**Goal:** Replace open-loop one-shot `.milk` prompting with a Python-first closed-loop workflow backed by static linting, real audio test signals, GPU timing, and direct contact-sheet review.

---

## 1. Post-Mortem of the First Three Custom Presets

| Preset | Outcome | Verified Root Causes (`libprojectM 4.1.8` + Stage 0) |
| :--- | :--- | :--- |
| **`lorentz_attractor.milk`** | **Passed** (`pure_black_pct=67.93%`, GPU `0.451 ms`) | Pure `gmegabuf` ODE integration + `wavecode` rendering needed simple shaders and stayed sharp without audio. |
| **`hydrogen_atom_orbitals.milk`** | **Hazy background** (`pure_black_pct=0.00%`, GPU `0.956 ms`) | 1. `fGammaAdj=1.350` and `bDarken=1` are ignored when `PSVERSION_COMP > 0` (`FinalComposite.cpp:43`).<br>2. `GetBlur1(uv) * 0.75` + `1.0 - exp(-ret * 1.45)` + wide exponential tails lifted every background pixel above `RGB(0, 0, 0)`. |
| **`freq_percentile_32bpm.milk`** | **Failed frequency detection** (GPU `0.489 ms`) | 1. `milkdrop_editor.exe` never called `projectm_pcm_add_float()`.<br>2. **Measured in Stage 0 (`Loudness.cpp:49`):** `bass`, `mid`, and `treb` return `1.0000` in silence, not `0.0`. `above(bass + mid + treb, 0.01)` stayed true (`1.000`), so the fake-sine fallback never ran; the preset fed constant `1.0` into its percentile buffer.<br>3. Fixed `112`-frame ring assumed `60 FPS` rather than real elapsed time.<br>*(Note: `fWaveScale=0.000` is a latent trap for presets reading `value1`/`value2` per `CustomWaveform.cpp:110`, but it was not a root cause of Preset 3 because Preset 3 never read custom-wave audio.)* |

---

## 2. Comparison of Five AI Preset-Generation Approaches

| Approach | How It Works | Strengths | Weaknesses Alone | Status in Our Plan |
| :--- | :--- | :--- | :--- | :--- |
| **1. Open-loop LLM** | Ask an LLM to emit raw `.milk` text once. | Fast ideation. | Silent shader fallbacks, wrong EEL2 variable scopes, line-number gaps, uncalibrated audio. | Do not use open-loop. |
| **2. Fine-tuned small model** (`MilkDropLM-7b`) | Train a 7B model on historical `.milk` packs. | Knows legacy syntax offline. | Repeats legacy patterns and legacy bugs (`sampler_rand00`, `fWaveScale=0`). | Not planned. |
| **3. Structured DSL -> `.milk` compiler** | Author writes YAML/JSON/code blocks; compiler emits `.milk`. | Removes manual line numbering and format mistakes (exact error reduction unmeasured). | Adds tooling overhead before we know if a linter + templates suffice. | **Deferred** (optional later stage, not in Stage 3). |
| **4. Genetic / hybrid breeding** | Combine modules from existing favorites with LLM edits and verifier checks. | Explores unexpected hybrids. | Needs validated scoring first. | Optional later stage after scoring is proven. |
| **5. Closed-loop Python harness** | Author preset -> Static Linter -> `milkdrop_editor.py` Multi-Stimulus Verifier -> Contact Sheet + Metrics -> Bounded repair. | Catches format traps, proves audio reactivity with real PCM, measures GPU `ms`, lets us inspect frames directly. | `time`-driven presets are not bit-for-bit deterministic (`TimeKeeper.cpp:19`). | **Primary workflow (Python first).** |

---

## 3. Closed-Loop Python Verification Workflow

```text
[Brief + Canonical Register Map + Planned Building Blocks]
                         |
                         v
      (1) AUTHOR PRESET (.milk)
                         |
                         v
      (2) STATIC .MILK LINTER (tools/milk_lint.py — Stage 3)
          - Sequential numbering (1..N, zero gaps)
          - Leading backticks on warp_N / comp_N
          - Per-scope EEL2 variable check (no aspectx/y in wave/shape)
          - Flag unflipped wave/shape Y coordinates when combined with comp (Trap #13)
          - fWaveScale >= 1.0 when custom waves read value1/value2
          - Ban sampler_state, sampler_randXX, M_PI_2 misuse, num_inst > 250
                         |
                         v
      (3) PYTHON MULTI-STIMULUS VERIFIER (milkdrop_editor.py)
          Reset preset state between stimuli; warm up Loudness before reading:
            [A] Silence (0.0 PCM)           -> black floor, idle behavior
            [B] 4 Band Tones (100/700/2k/8k)-> band separation check
            [C] Sweep (50 Hz -> 8 kHz)      -> continuous frequency tracking
            [D] Kick Impulse (120 BPM)      -> onset punch (after warm-up)
            [E] Short real music clip       -> realistic broadband behavior
          + GL_READ_FRAMEBUFFER reset to FBO 0 before glReadPixels()
          + GL_TIME_ELAPSED GPU timing (VSync OFF)
          + Temporary copy sentinel check for silent shader fallback
                         |
                         v
      (4) EMPIRICAL METRICS + DIRECT CONTACT-SHEET INSPECTION
          - Hard checks: GL errors == 0, load callback OK, shader sentinel PASS
          - Distribution checks: pure_black_pct, coverage_pct, mean_luma, hue spread,
            audio-vs-silence delta, GPU ms — thresholds calibrated from the
            Stage 3 study of 351 favorites vs. 351 random reviewed presets
          - Direct visual inspection of the contact sheet (no separate VLM needed)
                         |
                         v
      (5) BOUNDED REPAIR (max 3 rounds) -> DESKTOP REVIEW
```

---

## 4. Handling Silent Shader Fallbacks Without False Positives

- Stage 0 confirmed that `libprojectM 4.1.8` does **not** export `logging.h` or `projectm_set_log_callback`. Release builds catch `ShaderException` silently (`FinalComposite.cpp:101`, `PerPixelMesh.cpp:102`) and fall back to passthrough.
- Comparing rendered output against raw passthrough (`GetPixel(uv)`) gives **false positives** on black frames and simple passthrough `comp` shaders.
- **Reliable method on stock `projectM-4.dll` (covers both `comp` and `warp`, and early `return` statements):**
  - **Testing `comp`:** In a temporary in-memory test copy, insert a 1-pixel corner sentinel at the **top** of `comp`'s `shader_body` (before any user code so early `return` statements cannot bypass it), e.g., wrapping the user body in `if (uv.x < 0.004 && uv.y < 0.004) { ret = float3(0.0, 1.0, 1.0); } else { <user body> }`. (In `libprojectM`'s preprocessor, `}` is replaced with `_return_value = float4(ret.xyz, 1.0); }`, so wrapping in `if/else` avoids inserting a `return` inside `PS` while guaranteeing any early `return` inside `<user body>` only affects non-corner pixels.) If the corner pixel does not read back `(0, 255, 255)` on FBO `0`, `comp` fell back to passthrough.
  - **Testing `warp`:** In a second temporary test copy, replace `comp` with passthrough `ret = GetPixel(uv);`, and wrap `warp`'s user body in `if (uv_orig.x < 0.004 && uv_orig.y < 0.004) { ret = float3(1.0, 0.0, 1.0); } else { <user body> }`. If the corner pixel on FBO `0` (checking both top-left and bottom-left to be immune to Y-flip) does not read back `(255, 0, 255)`, `warp` fell back to `PerPixelMesh`'s default untextured warp (`PerPixelMesh.cpp:102`).
  - *(For exact compiler error text during hard debugging, a separate local build of `libprojectM` with `-DMILKDROP_PRESET_DEBUG` remains an optional fallback.)*

---

## 5. Planned Building Blocks (Not Yet Built or Verified)

These reusable blocks are **planned** for Stage 2–3 and aligned to the single canonical register map in `00_milkdrop_ai_study_index.md` (`b1n = 0.22`, `q1..q8` audio, `q17..q24` 3D camera, `q30/q31` aspect):

1. **`BLOCK_FFT_4BAND` (Planned):** Uses `wavecode_3` (`bSpectrum=1`, `samples=512`, `a=0`, `fWaveScale=1.0`, `smoothing=0.0`) to write `gmegabuf[0..511]` plus time-domain `bSpectrum=0` RMS for flat-response silence gating (`q5`). Applies the **measured per-bin tilt compensation** from the Stage 0 sweep and sums the 4 separable bands into `q1..q4` (`bins 1..8`, `9..24`, `25..85`, `86..340`), broadband RMS `q6`, and spectral flux onset `q7` (1-frame latency noted).
2. **`BLOCK_BLACK_VOID_BLOOM` (Planned):** Uses `b1n=0.22; b1x=1.00; b2n=0.18; b2x=1.00; b1ed=0.0;`, `warp` micro-floor subtraction (`- 1.5/255.0`), high-pass `max(0.0, GetBlur1(uv) - blur1_min)`, and `smoothstep` black gate.
3. **`BLOCK_3D_CAMERA` (Planned):** Stores `cos/sin(yaw, pitch, roll)` and zoom/distance in `q17..q24`, forwards `q30 = aspectx; q31 = aspecty;` from `per_frame`, and enforces the Trap #13 coordinate mapping (`comp`: `(u, v)`; shapes: `x = u; y = 1.0 - v;`; waves: `x = 0.5 + (u - 0.5) / q30; y = 0.5 - (v - 0.5) / q31;`) so CPU waves/shapes and GPU `comp` shaders align cleanly at all aspect ratios.
4. **`BLOCK_CURL_NOISE_3D` (Planned):** Computes a finite-difference 2D curl velocity field from `tex3D(sampler_noisevol_hq, ...)`.
5. **`BLOCK_WALL_CLOCK_RING` (Planned):** Time-stamped sliding window in `gmegabuf[2048+]` decoupled from frame rate.
6. **`BLOCK_16BIT_DEPTH_PACK` (Deferred):** Deferred alongside Concept `#11` until precision and GPU-time data are measured.

---

## 6. Automated Scoring Validation Rule

Before any automated score is used to rank or filter AI presets, we will test it on the `351` favorites vs. `351` random reviewed presets (Stage 3). If a metric cannot separate favorites from random presets above chance, it will not be used as an automated gate.
