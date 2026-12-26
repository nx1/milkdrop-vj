# MilkDrop VJ Project: Research and Concept Plan (Revised)

> [!NOTE]
> **About this document:** We wrote this document using **ISO 24495-1 (Plain Language)**. Every claim about external projects and libraries was verified directly against GitHub repositories, source files, and `crates.io` on **2026-11-22**.

---

## 1. Quick Summary (Decisions Locked In)

You are building a live **Video DJ (VJ)** program for Windows based on **MilkDrop**. You want to play visuals live like an instrument—similar to DJing in **Traktor** with a keyboard and mouse—and later add **USB MIDI controllers**.

| Decision Area | Locked-In Choice | Why We Chose It |
| :--- | :--- | :--- |
| **Language** | **Rust** *(fallback: C++ only if `libprojectM` on Windows blocks us)* | Delivers smooth 60 FPS visuals without garbage-collection pauses and packages into a clean native Windows app. We heavily comment every file and explain each module in plain English. |
| **Build Approach** | **Build from scratch**, borrowing proven patterns from `OpenDrop-VJ` | Keeps the codebase small, focused on your Traktor workflow, and 100% understandable—without broadcast bloat (Twitch, Kick, NDI SDK, cloud server). |
| **Visual Engine** | **`libprojectM` 4.x** (via `vcpkg` + `bindgen`) | Open-source (LGPL-2.1), actively maintained, supports multiple independent instances, and reads thousands of `.milk` presets. |
| **First Audio Input** | **WASAPI Loopback** (swappable `AudioSource` module) | Captures music playing on your laptop first; Line-In and USB audio interfaces plug into the exact same module later. |
| **Target Hardware** | **Dell Precision 7740 (NVIDIA Quadro RTX 3000)** | 6 GB VRAM, OpenGL 4.6, DirectX 12, and 4K/60 Hz outputs—with a specific BIOS/GPU routing setup documented in Section 8. |

---

## 2. Verified Research: Existing Projects and Crates

We checked every repository directly on GitHub and verified Rust packages on `crates.io` on **2026-11-22**.

### 2.1 `projectM` (`libprojectM` 4.x)

- **Repository:** [github.com/projectM-visualizer/projectm](https://github.com/projectM-visualizer/projectm) (4,594 stars, 62 open issues, last pushed 2026-11-20).
- **License:** **LGPL-2.1**. Because we link `projectM-4.dll` dynamically on Windows, our own application code can use any license (such as MIT), as long as we credit `projectM` and allow users to swap the DLL.
- **How Rust connects to it:** Do **not** rely on the `projectm` (`v3.1.2`) or `projectm-sys` (`v1.2.2`) crates from `projectm-rs`—they were last published to `crates.io` in December 2024. Instead, we will generate fresh C bindings directly from `projectM-4/projectM.h` using Rust's `bindgen` and `vcpkg`, which is proven to work on Windows.

#### Can Multiple Independent `libprojectM` 4.x Instances Run in One Process?

**Yes—with strict OpenGL context rules.** We verified this against `projectM`'s C headers ([`render_opengl.h`](https://github.com/projectM-visualizer/projectm/blob/master/src/api/include/projectM-4/render_opengl.h)) and working multi-deck Rust code ([`OpenDrop-VJ/engine/src/deck.rs`](https://github.com/kushiemoon-dev/OpenDrop-VJ/blob/main/engine/src/deck.rs) and [`gl_state.rs`](https://github.com/kushiemoon-dev/OpenDrop-VJ/blob/main/engine/src/gl_state.rs)).

- **Why this is tricky:** `libprojectM` does not own an OpenGL context. Every time we call `projectm_create()` or `projectm_opengl_render_frame()`, it runs on whichever OpenGL context is currently active on that thread. It also leaves OpenGL state modified after rendering (for example, `READ_FRAMEBUFFER_BINDING` can remain pointed at one of `projectM`'s internal buffers).
- **Two valid ways to run Deck A and Deck B:**
  1. **Per-deck shared OpenGL contexts (VERIFIED on `libprojectM 4.1.8` + Quadro RTX 3000):** Each deck gets its own OpenGL 3.3 Core context that shares textures with the main window context, plus an off-screen WGL pbuffer surface. Before calling Deck A or Deck B, we switch to that deck's context, save GL state, render with `projectm_opengl_render_frame()`, copy the pbuffer to a shared texture, insert an OpenGL fence sync (`glFenceSync` + `glFlush`), and restore GL state. Before sampling a deck's shared texture in the main or projector context, we issue a GPU-only `glWaitSync` (OpenGL 3.3 Core Spec, Chapter 5 / Section 5.3) and delete the sync object—guaranteeing cross-context ordering with zero CPU stall. Verified with `0` OpenGL errors across `8,596 frames`, crisp `1920×1080` side-by-side PNG captures, and zero visual bleed. *(Windows-specific lessons verified: host app must call `glewInit()` once before `projectm_create()`, and WGL pbuffer configs must pass `.compatible_with_native_window(raw_window_handle)`.)*
  2. **Single OpenGL context with `projectm_opengl_render_frame_fbo` (Fallback only — not needed):** As of **2026-11-22**, `projectm_opengl_render_frame_fbo()` exists **only on `projectM`'s `master` development branch** and is **not** in any officially released version (`v4.1.8` is the latest stable release). Since Pattern 1 is now verified cleanly, we stay on official `v4.1.8`.
- **Spike Hardware Findings (Dell Precision 7740 / Quadro RTX 3000 — *all performance, latency, and thermal numbers below are provisional, laptop-limited*):**
  - **10-minute synthetic-audio active stability soak (`1920×1080 × 2`, `59` preset switches, `34,587 frames`):** **`0` OpenGL errors**, **zero memory leak** (`WorkingSet` flat at `116.7 MiB` from minute 1.5 to minute 10.0; VRAM flat at `~1.2 GiB / 6 GiB`), and **zero GPU thermal clock throttling** (boosted cleanly to `1,395 MHz` at `80°C` GPU peak). *(The 10-minute live-audio WASAPI soak was approved as **deferred**, not failed; see Section 12.)*
  - **VSync timing behavior:** With VSync enabled, NVIDIA's driver waits for the previous frame's VSync at the *start* of the next frame's first OpenGL call rather than inside `swap_buffers()`. Accurate per-deck GPU render timing requires a diagnostic `--measure-gpu` mode (using `glFinish()`) or asynchronous `GL_TIME_ELAPSED` timer queries—never `glFinish()` in the normal live render loop.
  - **Heavy-preset & thermal findings (`--measure-gpu`, controlled Runs 3A/3C/3D/3E on Best Performance):** Standard presets (`01`–`06`, `09_Drawing`, `10_Dancer`) take `2–9 ms` per deck and hold a locked **`60.0 FPS`** at `1080p × 2`. Controlled runs proved that `08_Reaction`'s slowdown is caused by **`shapecode_*_num_inst`** (`3,584` instances = `22.84 ms` / `38.6 FPS`; `256` instances = `5.32 ms` / `60.0 FPS`; `4` instances = `2.64 ms` / `60.0 FPS` at `1080p`), while dropping resolution to `1280×720` saved only `0.49 ms` (`22.35 ms` / `40.0 FPS`). Split timing proved the `num_inst` cost is **roughly 50/50 CPU submission (`10.25 ms`) and GPU execution (`12.11 ms`)**—not purely CPU-bound. Sustained heavy load reached `~80°C` GPU and `90–91°C` on unidentified sensor `temp0` (fans `3,700 RPM`). **Development default on this laptop:** `1280×720` per deck, `<= 60s` test runs, Balanced power mode ok. **Milestone 2 requirements:** live FPS warning, blank-deck async downscaled warning, selectable deck resolution (`1280×720` / `1920×1080`), and a calibrated `.milk` complexity badge summing `shapecode_*_num_inst` for `enabled=1` shapes (`Light <= 100`, `Medium 101–500`, `Heavy > 500`, labeled as an estimate of CPU/draw cost).
  - **Bad-preset behavior verified:** Missing files and 0-byte empty files fire `on_preset_switch_failed` and keep the previous working preset visible; a broken `shader_body` does **not** fire the callback and silently renders a black deck (`0.0/255` luma) without crashing while the other deck stays at `60 FPS`. **Milestone 2 requirement:** Add a blank/black-deck warning indicator using a tiny downscaled asynchronous PBO readback (~2×/sec) so broken presets are spotted off-air without stalling the render loop.

---

### 2.2 `MilkDrop 3` Verification

- **Repository:** [github.com/milkdrop2077/MilkDrop3](https://github.com/milkdrop2077/MilkDrop3) (1,569 stars, 89 open issues, last pushed 2026-09-27).
- **Verified licensing and "PRO tier" details:**
  - The root repository has **no top-level LICENSE file**. Inside [`code/LICENSE.txt`](https://github.com/milkdrop2077/MilkDrop3/blob/main/code/LICENSE.txt), the C++ code carries Maxim Volskiy's **BSD 3-Clause License (2018)** inherited from BeatDrop.
  - The repository [`README.md`](https://github.com/milkdrop2077/MilkDrop3/blob/main/README.md) explicitly notes: *"A few shaders are not open-source and will only work with MilkDrop3"* and links to Patreon and BuyMeACoffee.
  - The official site ([milkdrop3.com](https://www.milkdrop3.com/)) states that the free edition is for **personal, non-remunerated use**, while a paid **PRO** license is required for commercial/remunerated use and live events (and unlocks MIDI, Spout, watermark removal, and extra presets).
- **Verdict:** Great for creative inspiration (such as its `.milk2` blending ideas), but its DirectX 9 standalone codebase and mixed licensing make it the wrong base for our custom app.

---

### 2.3 `OpenDrop-VJ` Inspection (Scratch vs. Fork Evidence)

We inspected [github.com/kushiemoon-dev/OpenDrop-VJ](https://github.com/kushiemoon-dev/OpenDrop-VJ) directly on GitHub:

- **Activity:** **23 stars**, **2 open issues**, **last pushed 2026-11-20** (actively maintained).
- **License:** **MIT License** ([`LICENSE`](https://github.com/kushiemoon-dev/OpenDrop-VJ/blob/main/LICENSE)). Its optional Ableton Link feature (`link`) pulls in GPL-2.0-or-later code (`rusty_link`), so the author keeps it **off by default**.
- **Verified features (confirmed in source files):**
  - **4 decks on `libprojectM`:** Yes (`engine/src/deck.rs`, `engine/src/compositor.rs`).
  - **MIDI, OSC, Ableton Link:** Yes (`io/src/midi/`, `io/src/osc.rs`, `io/src/osc_out.rs`, `io/src/link.rs`).
  - **Spout and NDI:** Yes (`io/src/spout.rs`, `io/src/spout_in.rs`, `io/src/ndi/`).
- **Code cleanliness and scope:**
  - The Rust code is **clean, modular, and well-commented** across five workspace crates (`core`, `engine`, `audio`, `io`, `app`).
  - However, it is a **large broadcast/streaming suite**, not a minimal Traktor-style instrument. It includes Twitch IRC chat, Kick chat WebSockets, OBS WebSocket control, a cloud preset server, phone WebSocket remote control, `ffmpeg` video clip playback, and a **mandatory build-time dependency on the external NewTek NDI SDK** (`grafton-ndi` runs `bindgen` during every build).
  - Its audio crate uses `cpal` rather than a dedicated per-deck Visual EQ and manual beat-shaping pipeline.

#### Recommendation: Build From Scratch, Borrow Proven Patterns

**Build our own app from scratch.** Forking `OpenDrop-VJ` would force you to install the NDI SDK and navigate dozens of unrelated streaming modules just to understand your own codebase. Instead, because `OpenDrop-VJ` is MIT-licensed, we can study and borrow three specific engineering lessons it already proved on Windows:
1. Binding `libprojectM 4.x` via **`vcpkg` + `bindgen`** instead of outdated wrapper crates.
2. Saving and restoring OpenGL state tightly around `projectm_opengl_render_frame()`.
3. Keeping UI (`egui`/`eframe`), core mixer state, audio, and rendering cleanly separated into small crates/modules.

---

### 2.4 Rust Crate Audit (`crates.io` Verified 2026-11-22)

| Crate | Version | Last Updated | Downloads | Status & Role in Our App |
| :--- | :--- | :--- | :--- | :--- |
| **[`wasapi`](https://crates.io/crates/wasapi)** | `0.27.0` | 2026-11-06 | 569,185 | **Actively maintained (IN USE).** Primary crate for low-latency Windows WASAPI Loopback capture. |
| **[`cpal`](https://crates.io/crates/cpal)** | `0.18.2` | 2026-08-16 | 30,172,684 | **Actively maintained.** Optional fallback for Line-In / USB audio interface capture in Milestone 4 (`wasapi` also supports `Direction::Capture`). |
| **[`egui`](https://crates.io/crates/egui) / `egui-winit`** | `0.37.0` | 2026-10-15 | 25,954,989+ | **Actively maintained (IN USE — `features = ["default_fonts"]`).** Paired with our own zero-reallocation batched `glBufferSubData` OpenGL 3.3 Core renderer (`src/egui_renderer.rs`) instead of `egui_glow`, avoiding an NVIDIA `596.58` WGL shared-context memory leak (`+3.2 MiB / 5s`) triggered by `egui_glow`'s per-mesh `glBufferData(STREAM_DRAW)` calls. |
| **[`glow`](https://crates.io/crates/glow)** | `0.17.0` | 2026 | 60,957,030 | **Actively maintained (IN USE).** Thin OpenGL bindings for FBOs, `GL_TIME_ELAPSED` timer rings, `glFenceSync`/`glWaitSync`, our `EguiGlRenderer`, and GPU mixer/FX shaders. |
| **[`midir`](https://crates.io/crates/midir)** | `0.11.1` | 2026-10-10 | 1,230,394 | **Actively maintained.** Cross-platform USB MIDI input for Milestone 4. |
| **[`spout2-rs`](https://crates.io/crates/spout2-rs)** | `0.1.1` | 2026-06-19 | 4,112 | **Young / cautious use.** BSD-2-Clause, no linked source repo on `crates.io`, only 2 releases (`0.1.0`, `0.1.1`), though used in `OpenDrop-VJ`. Keep isolated behind a trait in Milestone 4; fall back to direct C++ Spout2 SDK bindings if needed. |

#### How OpenGL-to-Spout2 Works on Windows

Spout2 shares textures across Windows programs natively as **DirectX 11 shared textures (`ID3D11Texture2D`)**. Because `libprojectM` renders with **OpenGL**, there are two ways to send frames to Spout2:

1. **Zero-Copy GPU Interop (`WGL_NV_DX_interop` / `WGL_NV_DX_interop2`):** Maps our OpenGL texture directly to a DirectX 11 shared texture inside GPU memory—no CPU copy. Your NVIDIA Quadro RTX 3000 supports this natively. **Requirement:** Both our app and the receiving app (such as OBS or Resolume) must run on the **same GPU** (the Quadro RTX 3000), or Windows interop will fail.
2. **CPU Readback Fallback:** Reads pixels from OpenGL into RAM on a dedicated background thread and pushes them to Spout's DirectX 11 sender (this is what `OpenDrop-VJ` does in `io/src/spout.rs` via `spout2-rs` with `features = ["dx"]`). It avoids GPU interop failures at the cost of extra memory bandwidth and ~1 frame of latency.

We will defer Spout2 to **Milestone 4**, keep it behind a swappable `VideoOutput` trait, and prefer zero-copy interop with CPU readback as a fallback.

---

## 3. System Architecture (Swappable Modules)

```mermaid
flowchart LR
    subgraph AudioLayer["Audio Layer (Swappable AudioSource Trait)"]
        Loopback["WASAPI Loopback (Milestone 1)"]
        LineIn["Line-In / USB Interface (Later)"]
    end

    AudioLayer --> Splitter["Read-Only PCM Copy (Never Alters Speaker Audio)"]
    Splitter --> EQA["Deck A Visual EQ + Manual Beat Synth"]
    Splitter --> EQB["Deck B Visual EQ + Manual Beat Synth"]

    EQA --> DeckA["Deck A (libprojectM 4.x)"]
    EQB --> DeckB["Deck B (libprojectM 4.x)"]

    DeckA --> FXA["Deck A GPU FX Shader"]
    DeckB --> FXB["Deck B GPU FX Shader"]

    FXA --> Mixer["GPU Crossfader and Blend Modes"]
    FXB --> Mixer
    Mixer --> MasterFX["Master FX + Strobe + Blackout"]

    MasterFX --> OutWin["Fullscreen Projector Window"]
    MasterFX --> SpoutOut["Spout2 Output (Milestone 4)"]

    subgraph ControlLayer["Unified Control Bus (mappings.json)"]
        KB["Keyboard + Mouse (Milestone 1)"]
        MIDI["USB MIDI + MIDI Learn (Milestone 4)"]
    end

    ControlLayer --> EQA
    ControlLayer --> EQB
    ControlLayer --> DeckA
    ControlLayer --> DeckB
    ControlLayer --> Mixer
    ControlLayer --> MasterFX
```

### Swappable Audio Design and Monitoring Behavior

The audio capture module exposes one simple Rust trait (`AudioSource`) with device listing (`list_devices()`), device selection (`select_device(id)`), and stereo `f32` PCM delivery into a lock-free ring buffer:
- **Milestone 1 backend:** `WasapiLoopbackSource` (using the `wasapi` crate in event-driven loopback mode).
- **Later backend:** `LineInSource` (using `wasapi` capture mode or `cpal`) for an external DJ mixer or USB audio interface.
- Because the rest of the program only reads PCM frames from the ring buffer, switching inputs requires zero changes to `libprojectM`, Visual EQ, or the UI.

#### How WASAPI Loopback Behaves With Different DJ Setups

WASAPI loopback captures **one Windows playback (output) endpoint that you choose**—not just the system default. Our `AudioSource` UI lets you list every active Windows audio output and pick the one you want:

| Setup | What WASAPI Loopback Sees | How Our App Handles It |
| :--- | :--- | :--- |
| **Laptop speakers or single headphone jack** | Captures whatever plays on that output device. | Pick that device in our audio menu (defaults to Windows default output). |
| **USB DJ interface (Master + Headphone Cue in WASAPI Shared Mode)** | Windows exposes separate playback endpoints (or channels) for Master Out and Cue Headphones. | Select the **Master Out** endpoint in our app so headphone cueing does not trigger visuals. |
| **USB DJ interface in Exclusive ASIO Mode** | ASIO bypasses the Windows audio mixer, so WASAPI loopback receives **silence**. | Switch `AudioSource` to the **Line-In / USB Capture** backend and route a cable from the mixer's Booth/Rec Out (or use a virtual loopback driver). |
| **External hardware DJ mixer** | Audio never passes through Windows playback. | Switch `AudioSource` to the **Line-In / USB Capture** backend and plug the mixer's Rec/Booth Out into the laptop's audio input. |

---

## 4. Technical Design: Visual EQ and Manual Beat Injection

You asked how these two features work under the hood since `libprojectM` only accepts PCM audio. You were right to check: in [`projectM-4/audio.h`](https://github.com/projectM-visualizer/projectm/blob/master/src/api/include/projectM-4/audio.h), the only audio inputs are raw PCM sample functions (`projectm_pcm_add_float`, `projectm_pcm_add_int16`, `projectm_pcm_add_uint8`). There is **no direct "beat trigger" flag**.

### 4.1 Visual EQ (Does Not Affect What the Audience Hears)

- **Audience audio is untouched:** WASAPI Loopback only *copies* the audio playing on Windows. Our program never outputs sound back to your speakers or headphones.
- **How it works per deck:** Before sending PCM audio to Deck A or Deck B, our app runs a lightweight 3-band filter on that deck's private copy of the audio:
  - **Bass band:** `< 250 Hz`
  - **Mid band:** `250 Hz – 2,500 Hz`
  - **Treble band:** `> 2,500 Hz`
- Each band is multiplied by its Visual EQ gain (`0.0` to `2.0`, or `0.0` when Killed) and summed back into a modified PCM buffer passed to `projectm_pcm_add_float()`.
- **Effect on visuals:** Killing Bass on Deck A calms bass-driven zooming/throbbing on Deck A while keeping high-frequency wave motion active—and the crowd still hears full bass from the music.

### 4.2 Manual Beat Injection (Synthesized PCM Pulse + Limits)

- **How `libprojectM` measures beats (source verified):** In [`src/libprojectM/Audio/Loudness.cpp`](https://github.com/projectM-visualizer/projectm/blob/master/src/libprojectM/Audio/Loudness.cpp) and [`Loudness.hpp`](https://github.com/projectM-visualizer/projectm/blob/master/src/libprojectM/Audio/Loudness.hpp), `libprojectM` sums the lower half of the FFT spectrum into three equal slices (`Bass`, `Middles`, `Treble`). On every frame, `Loudness::UpdateBandAverage()` updates two exponential moving averages adjusted to frame rate:
  - A **short-term average** (`m_average`, decay `0.2` rising / `0.5` falling at 30 FPS).
  - A **long-term average** (`m_longAverage`, decay `0.9` for the first 50 frames, then `0.992` at 30 FPS).
  - Presets receive relative loudness as `m_current / m_longAverage` (`bass`, `mid`, `treb`) and `m_average / m_longAverage` (`bass_att`, `mid_att`, `treb_att`), centered near `1.0` (`< 0.7` quiet, `> 1.3` loud).
- **How Manual Beat works:** Pressing **Manual Beat (`Spacebar`)** mixes a short synthetic audio pulse (a damped 70 Hz low-frequency sine burst lasting ~45 ms) into the PCM buffer fed to `libprojectM`.
- **Honest technical limits:**
  1. **Long-term average adaptation:** Because relative bass is `m_current / m_longAverage`, mashing `Spacebar` rapidly raises `m_longAverage` and makes repeated pulses feel weaker until `m_longAverage` decays back down.
  2. **Preset dependency:** Some `.milk` presets react only to treble or ignore audio completely. Those presets will barely move from a bass-only PCM pulse.
  3. **Delay:** A synthesized PCM pulse takes 1–2 frames (~17–33 ms) to appear on screen.
- **Practical upgrade:** We will let the Manual Beat button optionally fire a tiny **Master Zoom-Punch** in our GPU shader at the exact same moment as the PCM pulse. That way, even audio-insensitive presets deliver a crisp visual hit when you tap `Spacebar`.

---

## 5. Control System: Conflict-Free Keyboard Layout and `mappings.json`

### 5.1 Revised Default Keyboard Layout (Zero Conflicts)

Every shortcut below is **100% remappable** through `mappings.json`. Shortcuts pause automatically whenever a text box (such as Preset Search) has focus.

| Control Group | Keys | Behavior | Notes |
| :--- | :--- | :--- | :--- |
| **Deck A Hot-Presets** | `1`, `2`, `3`, `4` | Load preset slot into Deck A | Smooth transition by default; `Shift` + key = hard cut. |
| **Deck B Hot-Presets** | `5`, `6`, `7`, `8` | Load preset slot into Deck B | Smooth transition by default; `Shift` + key = hard cut. |
| **Deck A Visual EQ Kills** | `Q` / `W` / `E` | Toggle Bass / Mid / Treble kill | Matches left-hand deck side. |
| **Deck B Visual EQ Kills** | `I` / `O` / `P` | Toggle Bass / Mid / Treble kill | Symmetric right-hand deck side. |
| **Crossfader Cuts & Nudge** | `[` / `\` / `]` and `←` / `→` | Cut A / Center / Cut B; nudge `±0.05` left/right | Keeps `A`/`S`/`D` free from accidental hits near `Q`/`W`/`E`. Paused while typing in search. |
| **Blend Mode Cycle** | `M` | Cycle Crossfade / Additive / Multiply / Difference / Luma Key | Live in Milestone 2 (`2A-3`). |
| **Browser & Deck Load** | `/`, `Esc`, `↑`/`↓`, `Enter`, `A`, `B` | `/` focus search; `Esc` exit search; `↑`/`↓` select row; `Enter` load off-air deck; `A`/`B` target deck | `Shift` + load = hard cut (`smooth=false`). `Ctrl` + `A`/`B` = force load onto on-air deck. Live in `2A-3`/`2A-4`. |
| **Momentary Master FX** | `Z` / `X` / `C` / `V` | Hold for Strobe / Invert / Kaleidoscope / Freeze | Releases immediately when you lift the key (Milestone 3). |
| **Manual Beat Pulse** | `Spacebar` | Fires one synthetic beat pulse (+ optional zoom punch) | Separate from Tap Tempo (Milestone 3). |
| **Tap Tempo** | `T` | Averages last 4 taps to set BPM | Drives synced strobe rate and timed auto-fades; never fires a beat pulse (Milestone 3). |
| **Emergency Blackout** | `Backspace` | Smoothly fades Master output to black (`0.4 s`, toggle) | Safe panic button for live shows. **Brought forward into Milestone 2 (`2A-2`/`2A-3`).** |

### 5.2 Control Bus and `mappings.json` Schema

Every visual parameter has a stable dot-separated name (for example `mixer.crossfader`, `deck_a.eq.bass_kill`, `master.fx.strobe`) and uses normalized values from `0.0` to `1.0`. Both keyboard input and future USB MIDI input read the exact same `mappings.json` file:

```json
{
  "schema_version": 1,
  "keyboard": [
    {
      "key": "Space",
      "modifiers": [],
      "target": "audio.manual_beat",
      "mode": "trigger",
      "value": 1.0
    },
    {
      "key": "T",
      "modifiers": [],
      "target": "clock.tap_tempo",
      "mode": "trigger",
      "value": 1.0
    },
    {
      "key": "Q",
      "modifiers": [],
      "target": "deck_a.eq.bass_kill",
      "mode": "toggle"
    },
    {
      "key": "I",
      "modifiers": [],
      "target": "deck_b.eq.bass_kill",
      "mode": "toggle"
    },
    {
      "key": "Z",
      "modifiers": [],
      "target": "master.fx.strobe",
      "mode": "momentary",
      "value": 1.0
    },
    {
      "key": "BracketLeft",
      "modifiers": [],
      "target": "mixer.crossfader",
      "mode": "set",
      "value": 0.0
    },
    {
      "key": "ArrowRight",
      "modifiers": [],
      "target": "mixer.crossfader",
      "mode": "nudge",
      "step": 0.05
    }
  ],
  "midi": [
    {
      "device": "*",
      "channel": 1,
      "kind": "cc",
      "number": 1,
      "target": "mixer.crossfader",
      "mode": "continuous",
      "min": 0.0,
      "max": 1.0
    },
    {
      "device": "*",
      "channel": 1,
      "kind": "note",
      "number": 36,
      "target": "master.fx.strobe",
      "mode": "momentary",
      "value": 1.0
    }
  ]
}
```

**Supported `mode` values:**
- `trigger`: Fires a one-shot action on press.
- `toggle`: Flips between `0.0` and `1.0` on each press.
- `momentary`: Sets `value` while held, returns to `0.0` on release.
- `set`: Jumps directly to `value`.
- `nudge`: Adds `step` (positive or negative), clamped to `0.0..=1.0`.
- `continuous` *(MIDI CC)*: Maps incoming MIDI `0..=127` smoothly onto `min..=max`.

---

## 6. Preset Licensing (For Public Performances)

We checked `projectM`'s official preset repositories, including [`presets-cream-of-the-crop`](https://github.com/projectM-visualizer/presets-cream-of-the-crop/blob/master/LICENSE.md) (9,795 curated `.milk` presets by ISOSCELES):

- **What the official `LICENSE.md` says:** Most classic MilkDrop presets were posted freely on Winamp forums over the past 20+ years without a formal license file. Strictly speaking, each original author still holds copyright unless they stated otherwise. The `projectM` team treats them as effectively public domain for visualization playback and removes any preset if an author requests it.
- **What this means for you:**
  - **Live club / local DJ gigs:** Widely used across the VJ community (projectM, NestDrop, MilkDrop). Do **not** resell the preset pack itself.
  - **Paid commercial broadcasts or strict client contracts:** Maintain a separate folder (for example `presets/licensed/`) containing only presets you wrote yourself or presets with an explicit MIT / CC0 license. Our preset browser will let you filter by folder/tag so you can switch cleanly to a verified-license set anytime.

---

## 7. Latency Targets (Audio-to-Visual and Control-to-Visual)

Live visuals feel "locked to the music" when total delay stays under **~50 milliseconds (ms)**. Anything above **70 ms** starts to feel sluggish on fast drum hits.

| Stage | Target Budget | Notes |
| :--- | :--- | :--- |
| WASAPI Loopback audio capture | **10–15 ms** | Event-driven shared mode (Windows default period is ~10 ms). |
| Visual EQ + Beat Synth + Ring Buffer | **< 1 ms** | Runs in plain `f32` math on the audio thread; no memory allocations. |
| `libprojectM` + GPU Mixer + FX (60 FPS) | **16.7 ms** | 1 render frame. Both decks share the Quadro RTX 3000. |
| Display scanout / VSync | **8–16.7 ms** | Depends on projector refresh rate (60 Hz = 16.7 ms). |
| **Total Audio-to-Visual Target** | **35–50 ms** | **Hard ceiling: 70 ms.** |
| **Keyboard / Mouse-to-Visual Target** | **< 33 ms** | Response visible within 2 frames at 60 FPS. |

**Milestone 1 measurement status (provisional, laptop-limited):**
- **Measured inside the app (Stage B Run #2, Balanced power):** Internal `audio_age` averaged **`23.12 ms`** (`22.0–22.3 ms` steady at 60 FPS; worst `168.60 ms` during a brief 28 FPS dip). `audio_age` starts from **WASAPI packet arrival** (minus packet duration) to `projectm_pcm_add_float()`—it does **not** start from original sound production.
- **Assumed / not yet directly measured:** GPU render (`~5–8 ms`), VSync scanout (`~8–16.7 ms`), upstream media-player/Windows mixer buffering, and monitor/projector pixel response. Adding the measured `22–23 ms` to assumed render + VSync gives an **estimated `~35–48 ms`** (not yet verified end-to-end; full retest on better hardware is listed in Section 12).

---

## 8. Display and Multi-Monitor Handling (Dell Precision 7740)

The **Dell Precision 7740** has both an **Intel integrated GPU (iGPU)** and an **NVIDIA Quadro RTX 3000 discrete GPU (dGPU)**. On dual-GPU Windows laptops, an OpenGL app can accidentally run on the Intel iGPU or copy rendered frames across GPUs to reach an external display.

### What Is Verified vs. Unverified for the Precision 7740

- **Verified:** Official Dell Precision 7740 documentation ([Dell Precision 7740 Documentation](https://www.dell.com/support/home/en-us/product-support/product/precision-17-7740-laptop/docs)) lists a BIOS setting under **Video → Switchable Graphics** (Enable / Disable) to control hybrid graphics (NVIDIA Optimus).
- **UNVERIFIED (marked for live hardware testing later):**
  1. Whether the Precision 7740 BIOS includes a separate *"Discrete Graphics Controller Direct Output Mode"* toggle (that exact option is documented on newer models such as the Precision 7550/7750, and could not be verified in the Precision 7740 manual).
  2. Exactly which GPU physically drives the HDMI 2.0, Mini DisplayPort 1.4, and Thunderbolt 3 ports on the Precision 7740 when Switchable Graphics is enabled.
- **Current Plan (No BIOS Changes Needed Now):** Do **not** change any BIOS settings yet. Once we build Milestone 1, our app will print the active OpenGL `GL_RENDERER` string (so we can confirm whether Windows picked the Quadro RTX 3000 or Intel iGPU) and we will test external display lag directly on real hardware. If Windows picks the Intel iGPU, the first fix is simply assigning our `.exe` to **High Performance (NVIDIA Quadro RTX 3000)** in Windows Graphics Settings.

### App-Side Multi-Monitor Design

- **Startup GPU Verification:** Our app will log and display the active `GL_RENDERER` string in the status bar (for example `NVIDIA Quadro RTX 3000`) and show a clear warning banner if it detects `Intel` graphics.
- **Two Windows:**
  - **Window 1 (Control Console):** Stays on your laptop screen with Deck A preview, Deck B preview, Master preview, crossfader/mixer, preset browser, and status bar.
  - **Window 2 (Projector Output):** Borderless fullscreen window placed on whichever external monitor you select, with a one-click monitor picker and an internal render resolution toggle (for example render at `1280×720` or `1920×1080` even if plugged into a `4K` TV so frame rates stay smooth).
  - **Two-Window Swap Interval Rule (VSync):** In a single-threaded multi-window OpenGL loop, enabling VSync (`SwapInterval::Wait(1)`) on *both* windows can serialize two VSync waits per frame and halve FPS to `30 FPS`. Therefore, only **one** window waits on VSync at a time:
    - **Single-window mode (no projector open):** Control Console uses `SwapInterval::Wait(1)`.
    - **Dual-window mode (projector open):** Projector Output uses `SwapInterval::Wait(1)` (so the audience display stays tear-free and locked to projector refresh) while the Control Console switches to `SwapInterval::DontWait` (it still runs at the projector's pace with zero double-VSync penalty).
    - **Known trade-off (different monitor refresh rates):** Because the single-threaded loop paces itself to the Projector Output's VSync, the Control Console runs at the **projector's refresh rate** (for example, 60 Hz even if the laptop panel is 120 Hz, or 30 Hz if a TV negotiates 4K/30 Hz). Always check that the external display is set to 60 Hz in Windows Display Settings.

---

## 9. Risk Register

| Risk | Likelihood | Impact | Mitigation |
| :--- | :--- | :--- | :--- |
| **1. Multi-instance `libprojectM` OpenGL state conflicts** | Medium | High | Test two `libprojectM 4.1.8` instances using **Pattern 1** (per-deck shared OpenGL contexts + full GL state save/restore) as the **first task in Milestone 1**. Only revisit an unreleased `master` overlay port (`projectm_opengl_render_frame_fbo`) if Pattern 1 shows unfixable bleed or state bugs. |
| **2. Windows `libprojectM` build friction (`vcpkg` + `bindgen`)** | Medium | High | Use the proven `vcpkg` `x64-windows` dynamic triplet + `bindgen` pattern. If it becomes a major blocker, reconsider C++ as agreed. |
| **3. Precision 7740 Intel iGPU routing / Optimus stutter** | Medium | Medium | Print `GL_RENDERER` on startup, warn if Intel is active, set Windows High-Performance GPU rule, and test external monitor lag directly before considering BIOS changes. |
| **4. Broken or ultra-heavy `.milk` preset freezes live output** | High | High | Wrap preset loads cleanly, show load errors without crashing, monitor FPS, and let the user mark/hide bad presets. |
| **5. WASAPI Loopback stops sending packets during silence** | High | Medium | Known Windows behavior! When no loopback packets arrive, feed zeroed silence buffers (+ any manual beat pulses) so visuals stay alive at 60 FPS between songs. |
| **6. `spout2-rs` crate goes unmaintained (`v0.1.1`)** | Medium | Low | Keep Spout in Milestone 4 behind a clean `VideoOutput` trait; replace with direct C++ Spout2 SDK bindings if needed. |
| **7. Rust learning curve slows iteration** | Medium | Medium | Keep architecture simple (no complex async runtime needed in core/UI), comment every file thoroughly, and document every module in plain English. |
| **8. Preset-load & shader-compile stall (off-air load stalls on-air deck)** | High | Medium | **Plain fact (verified in `ProjectM.cpp` lines 56–67):** Because rendering is single-threaded and `projectm_load_preset_file()` parses files and compiles OpenGL shaders synchronously on the calling thread, **loading a preset on the off-air deck also briefly stalls the on-air deck** (`~7–25 ms` on warm NVIDIA shader cache, longer on a true cold compile). **Measurement in Milestone 2:** Normal runs will automatically log the frame containing each preset load plus the next two frames for both decks so real stall impact is visible without a separate stress test. **Options:** (1) Accept small warm-cache hitches as minor; (2) cue/preload new presets on the off-air deck during a quiet musical moment or breakdown; (3) flag slow-loading presets in the browser; (4) only if hitches prove visibly distracting live, evaluate moving each deck's shared OpenGL context onto its own worker thread in a later milestone. |

---

## 10. Updated Four-Milestone Roadmap & Scope Agreement

### Feature-to-Milestone Scope Table

| Feature (from Sections 3–8) | Milestone | Notes |
| :--- | :---: | :--- |
| Dual `libprojectM 4.1.8` OpenGL engine + `AudioSource` + WASAPI Loopback + lock-free ring buffer | **Milestone 1 (Complete)** | Accepted complete (`10-min` live-audio soak **deferred** to Section 12). |
| **Control Bus (`0.0..=1.0`) + `mappings.json` + remappable keyboard shortcuts** | **Milestone 2 (`2A-1`, `2A-3`)** | Built **first** before UI widgets so `egui`, keyboard, and future MIDI share one bus from day one. |
| Dark-venue `egui` console, Deck A/B/Master previews, FPS display, blank-deck async warning, `glFenceSync`/`glWaitSync` | **Milestone 2 (`2A-1`)** | Plus preset-load + next-2-frames logging in normal runs. |
| GPU Mixer (Crossfader, 5 Blend Modes: Crossfade, Additive, Multiply, Difference, Luma Key, + **Emergency Blackout `Backspace`**) | **Milestone 2 (`2A-2`)** | Driven through the Control Bus. Smooth `0.4 s` fade-to-black panic button brought forward into `2A-2`. |
| Preset Browser (background scan + disk cache, search, calibrated complexity badge, Deck A/B load + Load Safety guard) | **Milestone 2 (`2A-4`)** | Tested with a few hundred presets (gitignored). |
| Top Bar (audio device dropdown w/ non-blocking restart, Live/Test switch, runtime resolution toggle) | **Milestone 2 (`2A-5`)** | Default `1280×720` during dev; 5-toggle test now, 20-toggle on Section 12 list. |
| Borderless Fullscreen Projector Output Window (2nd monitor + swap-interval rule) | **Milestone 2 (`2B`)** | 30–60s test on a real external monitor. |
| **Per-deck 3-band Visual EQ & Kill switches (`Q`/`W`/`E`, `I`/`O`/`P`)** | **Milestone 3 (`3A` — Complete)** | Linkwitz-Riley `LR2` crossover on private PCM copy. |
| **Manual Beat Pulse (`Spacebar`) & Tap Tempo (`T`)** | **Milestone 3 (`3B` — Complete)** | Damped `70 Hz` pulse + phase-locked Auto-Pulse + slider double-click fix. |
| **Two GPU Effect Racks (Hue, Kaleidoscope, Invert, Strobe, Freeze, Beat Zoom) + Traktor `A`/`B`/`M` Routing** | **Milestone 3 (`3C` / `3C+` — Complete)** | 3-pass `GpuMixer` with live Cue-deck FX previews and per-target Freeze FBOs. |
| **Hot-Preset Banks (`1`–`8`)** | **Milestone 3 (`3D` — Complete)** | Persisted in `hot_banks.json` with Load Safety (`Ctrl`/`Shift` modifiers). |
| **Playlist Scenes (Matched Deck A + Deck B Pairs)** | **Backlog (Design Pending Approval)** | Save known-good preset pairs (+ optional blend/FX) in `playlists.json`. |
| **Stage 6: Redo FX Component (`6A` Standalone GUI Prototype → `6B` Full Integration)** | **Active Design (Pending Clarifications)** | Remove Strobe, Freeze, Beat Zoom-Punch, and Kaleidoscope; rotary-knob FX UI (`fx_gui_preview` first), upgraded FX1 Color & Light, new FX2 Optics & Trails (Section 19). |
| **Audio Input Devices (Line-In / USB audio interface in existing dropdown + Gain / Clip)** | **Milestone 4 (`4A` — Next)** | Lists both Capture (`Input`) and Loopback (`Output (loopback)`) devices. |
| **USB MIDI (`midir`) + MIDI Learn + Soft Takeover (Novation Launch Control XL)** | **Milestone 4 (`4B` — Next)** | Console probe tool first; LED feedback as a separate follow-up sub-stage. |
| **Video Output (`VideoOutput` trait: Spout2 / Syphon / NDI for Resolume) & macOS Port** | **Later Milestone (Research Only)** | Deferred until Windows audio-input + MIDI milestones are complete. |

### Milestone Details

1. **Milestone 1 — Dual-Instance Spike + WASAPI Live Audio (COMPLETE)**
   - Proved two independent `libprojectM 4.1.8` instances on the Quadro RTX 3000 using **Pattern 1** (`0` GL errors, flat memory in 10-minute synthetic soak).
   - Built the swappable `AudioSource` trait, `WasapiLoopbackSource`, `TestAudioSource`, and lock-free SPSC ring buffer feeding live music to both decks.
   - *Deferred (not failed):* 10-minute live-audio soak (see Section 12).
2. **Milestone 2 — Control Bus, Dual-Deck Traktor Console & Projector Output (6 Sub-Stages)**
   - **`2A-1`:** `egui` dark-venue window with Deck A & Deck B previews, FPS display, blank-deck async warning, `glFenceSync`/`glWaitSync`, preset-load + next-2-frame logging, and the **Control Bus (`0.0..=1.0`) + `mappings.json`** (no mixer yet).
   - **`2A-2`:** GPU mixer, Master preview, crossfader (with double-click center), 5 blend modes (Crossfade, Additive, Multiply, Difference, Luma Key), and **Emergency Blackout (`Backspace`, `0.4 s` fade to black)**—all wired through the Control Bus.
   - **`2A-3`:** Remappable keyboard mapping through the Control Bus (keyboard-first controls, remappable from the start).
   - **`2A-4`:** Preset browser (background scanner + disk cache, search, calibrated complexity badge, load to Deck A or Deck B).
   - **`2A-5`:** Top bar (audio device dropdown with unplug-safe non-blocking restart, Live/Test source switch, runtime resolution toggle).
   - **`2B`:** Borderless fullscreen Projector Output window on a second monitor.
3. **Milestone 3 — Human-in-the-Loop Performance Controls (COMPLETE)**
   - Built per-deck 3-band Linkwitz-Riley Visual EQ + Kill switches (`3A`), Manual Beat Pulse (`Space`) + Tap Tempo (`T`) + Auto-Pulse (`3B`), two GPU Effect Racks with Traktor-style `A`/`B`/`M` routing (`3C`/`3C+`), and Hot-Preset Banks `1`–`8` (`3D`).
4. **Milestone 4 — Audio Inputs & Hardware MIDI Control (NEXT)**
   - **`4A`:** Add Windows audio input (Capture) devices alongside Output (Loopback) devices in the existing Top Bar dropdown, plus Control Bus input gain and clip indicator.
   - **`4B`:** Add USB MIDI (`midir`) with a console probe tool first (identifying the exact Novation Launch Control XL model and message map), MIDI Learn writing to `mappings.json`, non-motorized Soft Takeover (pickup) with UI indicator, and hot-plug/unplug safety. Optional LED feedback follows in a separate sub-stage.
5. **Later Milestone — Video Output (Resolume) & macOS Port (PLANNED)**
   - Add a swappable `VideoOutput` trait (Spout2 on Windows, Syphon on macOS, optional NDI) for Resolume integration, and port the engine/audio/OpenGL layers to macOS.

---

## 11. Windows Paths and Toolchain Install Plan

### Chosen Directory Layout
- **Code repository:** `C:\dev\vj\` (short path, outside OneDrive).
- **`vcpkg` root (`VCPKG_ROOT`):** `C:\vcpkg` (short path, outside OneDrive).
- **Continuous notes:** Kept locally in `PROJECT_NOTES.md` alongside the developer workspace.

### Exact Install Order, Commands, and Admin/Restart Notices

Our current terminal is running as a **standard user (`IsAdmin: False`)**. Steps marked **Admin (UAC)** will trigger a Windows User Account Control prompt when run:

| Order | Tool | Exact Command | Admin (UAC) / Restart? |
| :---: | :--- | :--- | :--- |
| **1** | **Git for Windows** (`2.56.1`) | `winget install -e --id Git.Git --scope user --accept-package-agreements --accept-source-agreements` | **No admin** if `--scope user` (or **Admin UAC** if machine-wide). No restart. |
| **2** | **Visual Studio 2022 Build Tools** (`17.14.45` + C++ workload) | `winget install -e --id Microsoft.VisualStudio.2022.BuildTools --accept-package-agreements --accept-source-agreements --override "--passive --wait --norestart --add Microsoft.VisualStudio.Workload.VCTools;includeRecommended"` | **Requires Admin (UAC).** May flag a **pending restart** (we pass `--norestart` so it will not reboot automatically). |
| **3** | **CMake** (`4.4.4`) | `winget install -e --id Kitware.CMake --accept-package-agreements --accept-source-agreements` | **Requires Admin (UAC).** No restart. |
| **4** | **LLVM / Clang** (`23.1.6`) + `LIBCLANG_PATH` | `winget install -e --id LLVM.LLVM --accept-package-agreements --accept-source-agreements` (then set user env `LIBCLANG_PATH=C:\Program Files\LLVM\bin`) | **Requires Admin (UAC).** No restart. |
| **5** | **Rust (`rustup`)** (`1.29.3`, `stable-x86_64-pc-windows-msvc`) | `winget install -e --id Rustlang.Rustup --accept-package-agreements --accept-source-agreements` (then verify/ensure `stable-x86_64-pc-windows-msvc`) | **No admin needed** (user profile). No restart. |
| **6** | **`vcpkg`** + `VCPKG_ROOT` | `git clone https://github.com/microsoft/vcpkg C:\vcpkg` → `C:\vcpkg\bootstrap-vcpkg.bat` → set user env `VCPKG_ROOT=C:\vcpkg` | **No admin needed** (`C:\` allows Authenticated Users to create folders). No restart. |

---

## 12. Light-Load Development Rules and Retest on Better Hardware

### Light-Load Rules (Active on the Dell Precision 7740)
- Keep test runs to **60 seconds or less**, apart from functional checks that need longer.
- **No** soak tests, **no** 120-second heavy-preset runs, and **no** repeated max-load runs on this laptop.
- Plugged in + **Balanced** power mode is fine for functional testing. Use **`1280×720` per deck** by default while developing.
- Label any performance, latency, or thermal number from this laptop **"provisional, laptop-limited"**.

### Retest on Better Hardware
Re-run the following tests once stronger hardware is available:
1. **10-minute live-audio soak** with real music and preset switching across both decks.
2. **Heavy-preset timings (Runs 3A and 3C to 3E)** at `1920×1080`.
3. **Audio-to-visual latency**, with measured parts (`audio_age` from WASAPI packet arrival, GPU render time) and assumed/unmeasured parts (upstream player buffer, VSync, display lag) listed separately.
4. **Thermals and GPU clock behavior** over a long run (including named CPU sensor identification).
5. **Projector output:** which GPU drives the external display, lag, and VSync behavior.
6. **Full preset library scan time** across the full `presets-cream-of-the-crop` library (~9,795 presets).
7. **Resolution toggle stress test — DONE (provisional, laptop-limited):** 24 consecutive live `720p ↔ 1080p` toggles verified in `logs/stage_2a5.log` with `0` GL errors and flat `124.5 MiB` working set.
8. **1-hour+ live soak with full Milestone 3 pipeline:** Visual EQ, FX1/FX2 routed across Deck A/B/Master, Projector open, and periodic preset switching.
9. **`1920×1080` timings with both FX racks active and Projector open.**
10. **Projector lag measurement:** Side-by-side `240 fps` high-speed camera test (or photodiode) measuring glass-to-glass frames between Control Console and external Projector on an instant visual flash (`Invert [X]` / `Strobe [Z]`).
11. **Non-NVIDIA GPU test (AMD / Intel):** Verify shared WGL pbuffers, fence sync, `GL_TIME_ELAPSED`, and `EguiGlRenderer` on non-NVIDIA drivers.
12. **USB Audio CODEC live-signal input level & mono-to-stereo check (Stage `4A` open item):** Re-run `[Input] Microphone (2- USB Audio CODEC )` with a real live audio source (phone/mixer at ~20–30% volume) to verify whether the jack is mic-level or line-level and confirm stereo L/R visuals react evenly.

*(Append additional items here as later milestones uncover hardware-limited checks.)*

---

## 13. Milestone 2 Wireframe and UI Specification (Approved)

### 13.1 Window Sizing, `egui` Points, and Exact Vertical Sums

All UI measurements use **`egui` logical points (`pt`)**, which Windows display scaling converts to physical pixels automatically (`1.0×` at 100%, `1.25×` at 125%, `1.5×` at 150%). Do **not** confuse window size (`pt`) with internal deck render resolution (`1280×720 px` or `1920×1080 px`).

- **Design window size:** **`1920×1080 pt`** (100% scaling on a 1080p screen).
- **Minimum window size (nothing clipped):** **`1280×720 pt`** (also fits a 1080p laptop screen at 150% Windows scaling).
- **Responsive sizing rule:** Preview size follows the **available stage height** (keeping exact `16:9` aspect ratio, capped by column width), and the **Preset Browser** expands to take all remaining vertical height:
  - `stage_h = (window_h * 0.40).clamp(306.0, 432.0)`
  - Non-preview chrome inside each of the 3 stage columns = **`126 pt`** (`30 pt` header + `26 pt` info/blend row + `54 pt` controls/slider rows + `16 pt` internal padding/gaps).
  - `preview_h = (stage_h - 126.0).min(col_inner_w * 9.0 / 16.0)` and `preview_w = preview_h * 16.0 / 9.0`.

| Vertical Region | At `1280×720 pt` (Minimum) | At `1920×1080 pt` (Design) | Notes |
| :--- | :---: | :---: | :--- |
| **Top Bar** | `56 pt` | `56 pt` | Fixed height; single row (`~1,010 pt` content fits easily in `1,280 pt`). |
| **Visual Stage** (chrome `126 pt` + 16:9 preview) | `306 pt` *(preview `320×180 pt`)* | `432 pt` *(preview `544×306 pt`)* | All 3 previews (`3 × 320 = 960 pt` or `3 × 544 = 1,632 pt`) fit inside width with padding. |
| **Preset Browser** *(fills remaining height)* | `322 pt` *(7 rows visible)* | `556 pt` *(14 rows visible)* | `42 pt` filter bar + `28 pt` header + scrollable `34 pt` rows. *(Typing banner takes `30 pt` from list scroll area when active.)* |
| **Bottom Status Strip** | `28 pt` | `28 pt` | Fixed height. |
| **Panel borders / margins** | `8 pt` | `8 pt` | Exact spacing allowance. |
| **TOTAL HEIGHT** | **`720 pt` (100.0%)** | **`1080 pt` (100.0%)** | **Zero overflow, zero clipped controls.** |

### 13.2 Approved Text Wireframe

```text
+=======================================================================================================+
| TOP BAR (56 pt fixed)                                                                                 |
| [Live WASAPI v] [Speakers (USB CODEC) v] [||||--- -12dB] [ LIVE ] | [Res:720p v] [Proj:OFF] [Keys]   |
|   (2A-5)          (2A-5)                  (Live Meter)  (16pt Bold)|  (2A-5)      (2B)      (2A-3)    |
|                                                          [RTX 3000]  [ 60.0 FPS ]                     |
+=======================================================================================================+
| VISUAL STAGE (306 pt at 720p min / 432 pt at 1080p design — 3 equal columns, 16:9 previews by height) |
|                                                                                                       |
| +-------------------------------+  +-------------------------------+  +-----------------------------+ |
| | DECK A  [ON-AIR]    [ 2.1 ms] |  | MASTER OUTPUT       [LIVE]    |  | DECK B   [CUE]    [ 2.3 ms] | |
| | +--------------------+ [100%] |  | +---------------------------+ |  | [  0%] +------------------+ | |
| | | 16:9 Live Preview  |   ||   |  | |     16:9 Mixed Output     | |  |   ||   | 16:9 Live Preview| | |
| | | (288x162..501x282) |  [==]  |  | |   (Exact Projector View)  | |  |   ||   |(288x162..501x282)| | |
| | +--------------------+   A    |  | +---------------------------+ |  |  [==] B+------------------+ | |
| | 02_Geometric... [LIGHT 78]    |  | Blend [M]: [Mix     v] A100 B0|  | 06_Waveform... [LIGHT  1]   | |
| | [< Prev] [Next >] [Smooth1.5s]|  | [Solo A [] [Both \] [Solo B]]|  | [< Prev] [Next >][Smooth1.5s| |
| | EQ: B[Q]-- M[W]-- T[E]-- [0dB]|  | [     BLACKOUT   (Bksp)     ] |  | EQ: B[I]-- M[O]-- T[P]-[0dB]| |
| | [1]..  [2]..  [3]..  [4]..    |  | [BEAT] [TAP] [---BPM] [AUTO]  |  | [5]..  [6]..  [7]..  [8]..  | |
| +-------------------------------+  +-------------------------------+  +-----------------------------+ |
+=======================================================================================================+
| [CONDITIONAL 30 pt AMBER BANNER — ONLY WHILE SEARCH BOX HAS FOCUS:]                                   |
| >>>  KEYS PAUSED — TYPING IN SEARCH  (Press Esc to resume live keys; Enter exits search first)  <<<   |
+=======================================================================================================+
| PRESET BROWSER (Fills remaining height: 322 pt at 720p / 556 pt at 1080p — 34 pt rows)                |
| +---------------------------------------------------------------------------------------------------+ |
| | Search [/]: [____________________________]  Weight: [All][Light][Med][Heavy]  Folder: [All v]     | |
| | (2A-4 greyed in 2A-1..3)                                           320 presets (cached)           | |
| +---------------------------------------------------------------------------------------------------+ |
| | Preset Name                                | Folder    | Est. Load       | Actions                | |
| |--------------------------------------------+-----------+-----------------+------------------------| |
| | > 02_Geometric - underwater cathedral      | Geometric | [LIGHT]    78   | [Load A]   [Load B]    | |
| |   04_Particles - Mashup 287                | Particles | [MEDIUM]  353   | [Load A]   [Load B]    | |
| |   06_Waveform - Flow with the Go           | Waveform  | [LIGHT]     1   | [Load A]   [Load B]    | |
| |   08_Reaction - the green machine 2        | Reaction  | [HEAVY]  3584   | [Load A]   [Load B]    | |
| +---------------------------------------------------------------------------------------------------+ |
+=======================================================================================================+
| STATUS STRIP (28 pt fixed)                                                                            |
| Audio: 48 kHz | Last load: 06_Waveform (9.4 ms) | GL Errors: 0 | Keys: ACTIVE (/ Search)              |
+=======================================================================================================+
```

### 13.3 Thresholds, Rules, and Verified Behavior

1. **Audio Status in Top Bar:** Shown in large bold text right beside the peak meter:
   - **`LIVE`** (green) when WASAPI loopback packets arrive (or **`TEST`** in cyan for Synthetic Test audio).
   - **`SILENCE`** (amber) when `0 pkt/s` arrive (music paused).
   - **`DEVICE LOST`** (bold high-contrast white-on-red) when Windows invalidates/unplugs the audio device.
2. **Global FPS + Per-Deck Render Time (`ms`):**
   - Rendering is single-threaded, so FPS is one global number: **Green** `>= 55.0 FPS`, **Yellow** `45.0–54.9 FPS`, **Red** `< 45.0 FPS`.
   - Each deck shows its rolling average render time (`cpu_submit_ms` in normal live mode): **Normal** `< 6.0 ms`, **Yellow (`SLOW`)** `6.0–9.9 ms`, **Red (`OVER BUDGET`)** `>= 10.0 ms` (provisional, laptop-limited, based on sharing a `16.67 ms` 60 Hz frame budget between two decks + mixer/UI).
3. **`ON-AIR` / `MIXED` / `CUE` Labels (Updated in Stage `4B-2b` for Independent Deck Levels):**
   - From `a = deck_a.level ∈ [0.0, 1.0]` and `b = deck_b.level ∈ [0.0, 1.0]` (`CUE_LEVEL_THRESHOLD = 0.05`):
     - **`CUE`:** own level `<= 0.05` (off-air / black, safe to load in one click/press).
     - **`ON-AIR`:** own level `> 0.05` and other deck `<= 0.05` (sole visible deck, protected).
     - **`MIXED`:** both deck levels `> 0.05` (both decks visible in Master, both protected).
   - When both levels are `<= 0.05` and Emergency Blackout is OFF, the Master header shows an amber **`DARK`** pill.
   - Double-clicking a vertical level fader **always sets it to `100%`** (never `0%`).
4. **Blank-Deck Warning:**
   - Blit `output_texture` to a `32×18` FBO and read back asynchronously via PBO every **`500 ms`** (`2×/sec`, zero stall).
   - Compute Rec. 709 average luma `Y = 0.2126 R + 0.7152 G + 0.0722 B` (`0..=255`).
   - Trigger `[! BLANK DECK]` only when `avg_luma < 3.0` continuously for **`>= 2.0 seconds`** (`4` consecutive samples), so brief fades-to-black do not false-trigger while broken `shader_body` presets (`0.0/255`) are caught reliably.
5. **Load Safety & Last-Load Stall Highlight:**
   - Any deck with `level > 0.05` (`ON-AIR` or `MIXED`) is **protected**.
   - `Enter` loads the selected browser row into the `CUE` deck (`level <= 0.05`). If both decks are `CUE`, it loads into Deck A deterministically. If both decks are live (`MIXED`), `Enter` refuses and shows an inline notice instead of overwriting a live deck.
   - Clicking `[Load A]`, `[Load B]`, `[< Prev]`/`[Next >]`, or a filled Hot-Bank pad on a protected deck arms a **`[CONFIRM?]`** state for `3.0 seconds`; a second click executes the load. Keyboard force override: `Ctrl + A` / `Ctrl + B` / `Ctrl + 1..8`; MIDI force override: hold `Device` + Hot-Bank pad.
   - In the Status Strip, `Last load` turns **yellow** if load time `>= 16.7 ms` (`> 1` frame) and **red** if `>= 33.3 ms` (`>= 2` frames).
6. **Preset Behavior Verified in `libprojectM 4.1.8` Source:**
   - Verified in `libprojectM 4.1.8` source (`src/libprojectM/ProjectM.cpp` lines 108–125 and `ProjectM.hpp` lines 195–208): `libprojectM` never switches presets automatically (it only notifies a callback if registered). In `Deck::new()` we additionally call `projectm_set_preset_locked(handle, true)` and `projectm_set_hard_cut_enabled(handle, false)`, and never register a preset-switch-requested callback. **Only user actions can change a preset.**
   - **Default transition:** **`Smooth (1.5 s)`** (`smooth_transition = true`, `soft_cut_duration = 1.5`), shown in each deck bar (`[Smooth 1.5s]` / `[Hard Cut]`). Smooth avoids harsh flashes on live decks while completing quickly on cue decks; holding **`Shift`** on any load triggers a hard cut (`smooth_transition = false`).
7. **Five GPU Blend Modes (`4B-2b`, where `a = deck_a.level ∈ [0, 1]`, `b = deck_b.level ∈ [0, 1]`, `hi = max(a, b)`, `if (hi <= 1e-5) return vec3(0.0)`, `base = (A * a + B * b) / max(a + b, 1e-5)`, `overlap = clamp(min(a, b) / max(hi, 1e-5), 0.0, 1.0)`):**
   - **`Mix` (Index 0, Default — renamed from `Crossfade`):** `base * hi` — pure `A` at `(1, 0)`, pure `B` at `(0, 1)`, `0.5*A + 0.5*B` at `(1, 1)`, smooth fade to black as both drop to `0`.
   - **`Additive` (Index 1):** `clamp(A * a + B * b, 0.0, 1.0)` — glowing light addition.
   - **`Multiply` (Index 2):** `mix(base, A * B, overlap) * hi` — darker color-filter overlap reaching `A * B` at `(1, 1)`.
   - **`Difference` (Index 3):** `mix(base, abs(A - B), overlap) * hi` — high-contrast inverted overlap reaching `abs(A - B)` at `(1, 1)`.
   - **`Luma Key` (Index 4):** `effective_mask = mix(1.0, smoothstep(0.08, 0.35, luma(B)), smoothstep(0.0, 0.20, a)) * b; return mix(A * a, B, effective_mask);` — bright elements of Deck B key solidly (`100%`) over Deck A at `(1, 1)` while dark areas of B stay transparent, and as `a → 0`, the key relaxes smoothly to `1.0` so `(0, 1)` is pure un-clipped `B` and `(0, b)` fades linearly from black.
8. **Stage Placeholders:** Controls arriving in later milestones stay hidden or clearly tagged until implemented.
9. **Default Live Performance Keys (`mappings.json` schema v2):** `[` (Solo A), `\` (Both Full), `]` (Solo B), `R`/`F` (Deck A Level Up/Down), `U`/`J` (Deck B Level Up/Down), `M` (Blend Mode), `Backspace` (Blackout), `/` (Search), `Esc`, `↑`/`↓` (Browse), `Enter`, `A`/`B` (+ `Shift`/`Ctrl`), `Q`/`W`/`E` & `I`/`O`/`P` (EQ Kills), `Space` (Beat Pulse), `T` (Tap Tempo), `Z`/`X`/`C`/`V` (Momentary FX), `1`–`8` (Hot Banks).

---

## 14. Scenes (Matched Deck A + Deck B Pairs) — Approved Design (Updated for Deck Levels)

### 14.1 Data Model & Storage (`playlists.json`)
- **Single source of truth:** One top-level `#[serde(default)] scenes: Vec<SceneEntry>` array inside `playlists.json` (backward-compatible with existing files; no duplicated two-place storage). Optional `playlist_names: Vec<String>` tags on each `SceneEntry` let a scene appear when filtering by a playlist without duplicating the scene object.
- **Fields stored in `SceneEntry`:**
  - Required: `name`, `deck_a_rel_path`, `deck_b_rel_path`, cached `deck_a_name`, cached `deck_b_name`.
  - Optional (all default **`OFF` / `None`** when saving; user ticks per scene):
    - `blend_mode: Option<u8>` (`0..=4`)
    - `deck_levels: Option<[f32; 2]>` (one checkbox *"Include Deck Levels (A & B)"*, default **`OFF`**; when applied at Commit, both levels glide smoothly over `1.5 s` — touching either level fader via mouse, keyboard, or MIDI cancels the glide immediately!)
    - `fx1_route: Option<FxRouteSaved>`, `fx2_route: Option<FxRouteSaved>`

### 14.2 Complete Safe-Recall State Table
Deck states use the **exact same level rules** as `DeckAirState::from_levels` (`CUE_LEVEL_THRESHOLD = 0.05`):
- **`CUE`:** own level `<= 0.05` · **`ON-AIR`:** own level `> 0.05` & other `<= 0.05` · **`MIXED`:** both `> 0.05`
- **Blackout ON:** `blackout_alpha >= 0.99` (audience screen is pure black). **Blackout OFF:** `blackout_alpha < 0.99`.
- **Audience-visible changes rule:** Optional `blend_mode`, smooth `deck_levels` glide, and `fx1_route`/`fx2_route` are **never** applied in the immediate step unless Blackout is full (`>= 0.99`). They apply only at the **Commit** step.

| Deck A | Deck B | Blackout | Loads Immediately | Queued (Pending Scene Banner) |
| :--- | :--- | :---: | :--- | :--- |
| `CUE` (`<= 0.05`) | `CUE` (`<= 0.05`) | OFF | **Deck A + Deck B** presets | Nothing if no optional items ticked; otherwise optional Blend / Deck Levels / FX routes *(prevents fading a dark screen bright without Commit)* |
| `ON-AIR` (`> 0.05`) | `CUE` (`<= 0.05`) | OFF | **Deck B** preset only | **Deck A** preset + any optional Blend / smooth Deck Levels / FX routes |
| `CUE` (`<= 0.05`) | `ON-AIR` (`> 0.05`) | OFF | **Deck A** preset only | **Deck B** preset + any optional Blend / smooth Deck Levels / FX routes |
| `MIXED` (`> 0.05`) | `MIXED` (`> 0.05`) | OFF | **Nothing** | **Deck A + Deck B** presets + any optional Blend / smooth Deck Levels / FX routes |
| Any state | Any state | **ON (`>= 0.99`)** | **Both decks** + optional Blend / Deck Levels / FX routes | Nothing |

### 14.3 Commit-Time Re-Check, Pending Banner, & UI Rules
- **Pending Banner behavior (Stay Armed Until Commit or Cancel — NO silent timeout, ZERO layout shift at `1280×720 pt`):**
  - A silent timeout mid-set risks dropping a queued deck unexpectedly. The pending state stays armed until you explicitly click **`[Commit]`**, press **`Ctrl+Enter`**, or cancel (`Esc` / `×`).
  - **Zero height shift at `1280×720 pt`:** Render the pending banner as a floating overlay strip (or inside the existing Browser toolbar area) showing which deck(s) are queued (`Pending Scene "Warm Glow": Deck A queued — [Commit] [Cancel]`), so the `1280×720 pt` layout height never changes.
- **Commit click = Load Safety confirmation (no second confirm):** Because the pending strip already shows the scene name and queued deck(s), clicking **`[Commit]`** (or pressing `Ctrl+Enter`) **is** your explicit confirmation — no second `[CONFIRM?]` click needed. At commit time, we still re-check `DeckAirState` (and re-verify both `.milk` files exist on disk): if the queued deck is now `CUE`, it loads directly; if still `ON-AIR`/`MIXED`, Commit executes the confirmed load cleanly.
- **Cancellation & replacement rules:**
  - Manually loading any preset into a queued deck, or triggering another Scene, immediately cancels or replaces the pending part and shows a clear toast naming what was cancelled (e.g., `Cancelled pending Scene "Warm Glow" (Deck A loaded manually)`).
  - **Deck-levels glide override:** If a Scene includes optional `deck_levels`, both levels glide smoothly over `1.5 s`. If you touch/move either level fader (mouse, keyboard, or MIDI) during the glide, **your move wins immediately and the glide cancels**.
  - **Fading Blackout safety:** While Emergency Blackout is still fading (`0.0 < blackout_alpha < 0.99`), treat Blackout as **OFF** and queue normally.
  - **File-existence checks:** Verify both Deck A and Deck B `.milk` files exist on disk at **Save**, at **Queue**, and at **Commit** (show a clear toast naming any missing file rather than half-loading silently).
- **Clear row labeling & `Enter` safety:** Every Scene row in the Preset Browser displays a bold cyan **`SCENE`** badge (vs. normal preset rows), so pressing `Enter` never surprises the operator.
- **Modal hotkey pause:** The **Save Scene** dialog pauses all live performance hotkeys (matching `Keys` and `Playlists` modals), and closes on `Esc`.

---

## 15. Milestone 4 Detailed Plan (Stages `4A` & `4B`)

### 15.1 Stage `4A` — Audio Input Devices (Line-In / USB Interfaces)
- **Windows 11 25H2 Microphone Privacy Check (Verified on This Machine 2026-11-24):**
  - **Documented by Microsoft:** Classic Win32 desktop apps capturing audio via microphone/input APIs are gated by **Settings → Privacy & security → Microphone → Let desktop apps access your microphone** ([Turn on app permissions for your microphone in Windows](https://support.microsoft.com/en-us/windows/turn-on-app-permissions-for-your-microphone-in-windows-94991183-f69d-b4cf-4679-c98ca45f577a)).
  - **Verified on Windows 11 25H2 (`logs/audio_stage_a.log`):** Toggling *"Let desktop apps access your microphone"* OFF causes Windows to immediately return **`E_ACCESSDENIED` (`0x80070005`)** when opening a Capture (`[Input]`) device, and our `[MIC-PRIVACY]` message fires cleanly. The silent zero-buffer case did not occur on this build (though we keep the Input-only 2-second bit-zero fallback in place for other drivers). Output Loopback devices never trigger this warning.
- **Absolute vs. Relative Audio Level in `libprojectM 4.1.8` (Verified in Local Source):**
  - `Loudness.cpp` lines 49–50 (`bass`, `mid`, `treb`, `vol`): computes `m_current / m_longAverage` (relative ratio around `1.0`), **except** when `|m_longAverage| < 0.001f`, where output locks to flat `1.0f` (very quiet line-in stops reacting!).
  - `PCM.cpp` lines 23–26 & `CustomWaveform.cpp` lines 103–110 (`waveformLeft/Right`, `spectrumLeft/Right`): uses **raw absolute PCM amplitude** (`128.0f * sample`).
  - **UI decision:** Because beat/band reactivity adapts over ~2–5 s while waveforms/spectrum and quiet line-ins respond to absolute level, place **`Trim` (`audio.input_gain`, `-24 dB` to `+24 dB`, default `0 dB` at `0.5`)** as a **compact Top Bar trim slider** rather than a large main-panel fader.
- **Two-Stage Clipping Detection:**
  - **`CLIP` (Red, pre-gain raw samples):** Latches for `1.5 s` if raw captured samples hit `>= 0.99` (`-0.1 dBFS`) **before** digital trim gain — warns that the hardware interface input is overloading (digital trim cannot fix hardware clipping).
  - **`OVER` (Amber, post-gain samples):** Latches for `1.5 s` if trimmed samples exceed `>= 0.99` **after** digital trim gain — tells you to turn down the software trim slider.
- **60-Second Hardware Test Plan (USB Audio CODEC Mic vs. Line Level):**
  1. Plug your audio source (phone headphone out at ~30% volume, or DJ mixer Booth/Rec out turned down low) into the **`2- USB Audio CODEC`** input jack.
  2. Run `.\target\release\audio_test.exe` (extended in `4A` to list Inputs + Outputs) for `<= 60 s` and select **`[Input] Microphone (2- USB Audio CODEC )`**.
  3. Watch raw Peak dBFS: if a normal `-10 dBV` consumer line signal immediately pegs `-0.1 dBFS` (`CLIP`) at low volume, the jack is **mic-level** (requires turning Windows Input Level down in *Settings → System → Sound → Input* or using an inline `-20 dB` attenuator / line-level interface). If it sits cleanly around `-18` to `-6 dBFS`, it handles **line-level** directly.

### 15.2 Stage `4B` — USB MIDI (`midir 0.11.1`) & Novation Launch Control XL
- **Windows MIDI Backend & Port Sharing (Verified against `Boddlnagg/midir`):**
  - Default `midir 0.11.1` on Windows uses **WinMM** (`winmm`), which is **single-client / exclusive** on most classic MIDI 1.0 drivers: if another app (Novation Components in Chrome/Edge, Ableton, or Resolume) already holds the port open, opening fails with a busy/allocated error (`MIDIERR_ALLOCATED` / `MMSYSERR_ALLOCATED`).
  - `midir` also offers an optional **`winrt`** feature (`features = ["winrt"]`), which uses the Windows Runtime multi-client MIDI API (allows sharing class-compliant USB MIDI devices between apps on Windows 10/11).
  - **Plan:** Test `midir 0.11.1` in `4B-1` (`midi_test.exe`) and verify whether `winrt` works cleanly with your Launch Control XL; if any port open fails because another app holds it, display a clear Top Bar toast/status: **`MIDI port busy — close Novation Components or other MIDI apps`**.
- **Threading, Load Safety, Soft Takeover, & MIDI Learn:**
  - **Thread rule:** The `midir` callback thread NEVER touches OpenGL. It pushes parsed events into a lock-free/bounded `mpsc` channel drained once per frame on the main thread, coalescing duplicate CC updates per `(channel, cc)` so knob floods never lag the UI.
  - **Load Safety on MIDI:** Every MIDI load trigger goes through the **exact same `DeckAirState` Load Safety** as the keyboard. Without a modifier, pressing a Hot-Bank pad for an `ON-AIR`/`MIXED` deck is blocked with a clear toast. Holding the **`Device`** side button + pressing a Hot-Bank pad performs a **Force Load On-Air (using the normal smooth transition)**. Hard Cut stays keyboard-only (`Shift`) for now.
  - **Channel + Number Keying & Last-Seen Channel Display:** Every MIDI binding in `mappings.json` is keyed by **`(channel, kind, number)`**. The UI displays the **last-seen MIDI channel** (e.g., `MIDI: Ch 9`) so accidentally switching templates on the Launch Control XL is immediately obvious.
  - **Soft Takeover (Pickup):** Catches a physical control when **either** (a) it comes within deadband (`<= 0.03`) of the on-screen value **or** (b) its movement crosses from one side of the on-screen value to the other (`(prev - target) * (curr - target) <= 0.0`), so fast fader throws never skip past the catch point!
  - **MIDI Learn:** Explicit toggle mode inside the `Keys / MIDI` modal, pauses all live hotkeys, exits cleanly on `Esc`, and warns immediately if a physical `(channel, kind, number)` is already bound to another target.
- **Template Recommendation:** Use **Factory Template 1** (default out-of-the-box hardware template, zero setup required in Novation Components; no SysEx needed for `4B-1`/`4B-2` input). We ship a separate default mapping profile (`novation_launch_control_xl.json`) that MIDI Learn can freely override.
- **Launch Control XL Hardware Probe Verified (`logs/midi_probe.log`, 2026-11-24):**
  - **Exact Ports (Windows WinMM):** Input: `Launch Control XL` (plus `MIDIIN2 (Launch Control XL)`); Output: `Launch Control XL` (plus `MIDIOUT2 (Launch Control XL)`).
  - **Confirmed SysEx Protocol:** Pressing Factory Template 1 emitted `F0 00 20 29 02 11 77 08 F7` (`02 11` = Launch Control XL MK1/MK2 protocol, `77` = template notification, `08` = Factory Template 1).
  - **Confirmed Control Map (observed on `Ch 1` / User Template 1; exact same CC & Note numbers):**
    - **Knob Row 1 (Send A, 1–8):** `CC 13–20`
    - **Knob Row 2 (Send B, 1–8):** `CC 29–36`
    - **Knob Row 3 (Pan/Dev, 1–8):** `CC 49–56`
    - **8 Faders (1–8, bottom `0` → top `127`):** `CC 77–84`
    - **Track Focus Pads (Row 1, 1–8):** `Note 41–44, 57–60` (`NoteOn 127` / `NoteOff 0`)
    - **Track Control Pads (Row 2, 1–8):** `Note 73–76, 89–92` (`NoteOn 127` / `NoteOff 0`)
    - **Side Buttons (Device / Mute / Solo / Record Arm):** `Note 105, 106, 107, 108` (`NoteOn 127` / `NoteOff 0`)
    - **4 Arrows (Send Up/Down, Track Left/Right):** `CC 104, 105, 106, 107` (`127` press / `0` release)
  - **Still unverified until `4B-3`:** LED velocity color bytes & LED index table (not tested in listen-only `4B-1`), and `midir` `winrt` port-sharing behavior.

#### Verified Novation Launch Control XL MK2 Default Layout (`Ch 1`, User Template #1 — Updated `4B-2b`)
*(Strict rule: Faders & Knobs = continuous values only; Buttons = toggles & triggers only; Symmetric 8 Faders: Cols 1–3 Deck A EQ, Col 4 Deck A Level, Col 5 Deck B Level, Cols 6–8 mirrored Deck B EQ; Knob Row 2 reserved for future per-deck RGB gain from Issue `#1`; Knob Row 3 spare; backlog includes optional Master Level knob.)*

| Row / Control | Col 1 | Col 2 | Col 3 | Col 4 | Col 5 | Col 6 | Col 7 | Col 8 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Knob Row 1 (Send A — FX1 & Master)** *(CC 13–20)* | **FX1 Hue** | **FX1 Kaleidoscope** | *(Spare)* | **Input Trim Gain** | **Beat Pulse Strength** | *(Spare)* | *(Spare)* | *(Spare)* |
| **Knob Row 2 (Send B — Reserved)** *(CC 29–36)* | *(Reserved: Deck A R — `#1`)* | *(Reserved: Deck A G — `#1`)* | *(Reserved: Deck A B — `#1`)* | *(Spare)* | *(Spare)* | *(Reserved: Deck B R — `#1`)* | *(Reserved: Deck B G — `#1`)* | *(Reserved: Deck B B — `#1`)* |
| **Knob Row 3 (Pan/Dev — Spare)** *(CC 49–56)* | *(Spare)* | *(Spare)* | *(Spare)* | *(Spare)* | *(Spare)* | *(Spare)* | *(Spare)* | *(Spare)* |
| **8 Long Faders** *(CC 77–84)* | **Deck A Bass EQ** | **Deck A Mid EQ** | **Deck A Treble EQ** | **Deck A Level** *(0% black → 100% full)* | **Deck B Level** *(0% black → 100% full)* | **Deck B Treble EQ** | **Deck B Mid EQ** | **Deck B Bass EQ** |
| **Button Row 1 (Track Focus — Hot Banks)** *(Notes 41–44, 57–60)* | **Deck A Bank 1** | **Deck A Bank 2** | **Deck A Bank 3** | **Deck A Bank 4** | **Deck B Bank 1** | **Deck B Bank 2** | **Deck B Bank 3** | **Deck B Bank 4** |
| **Button Row 2 (Track Control — Kills & FX)** *(Notes 73–76, 89–92)* | **Deck A Bass Kill** | **Deck A Mid Kill** | **Deck A Treble Kill** | **FX2 Strobe (Hold)** | **FX2 Freeze (Hold)** | **Deck B Treble Kill** | **Deck B Mid Kill** | **Deck B Bass Kill** |

**Right-Side Buttons & Arrows** *(CC 104–107 & Notes 105–108, verified by `4B-1` probe)*:
- **Device:** **Modifier** — hold **`Device` + Hot-Bank Pad** to **Force Load On-Air** (using the normal smooth transition). Hard Cut remains keyboard-only (`Shift`) for now.
- **Mute:** **Emergency Blackout (Toggle)** *(clearly reflected by the red `BLACKOUT` badge on-screen)*
- **Solo:** **Tap Tempo (Trigger)**
- **Record Arm:** **Manual Beat Pulse (Trigger)**
- **Track Up / Down:** **Preset Browser Previous / Next row**
- **Track Left / Right:** **Cycle Blend Mode** / **FX1 Invert (Hold)**

---

## 16. Later Milestone Research: Video Output (Resolume) & macOS Platform Audit

### 16.1 Verified Crate & Source Citations (Checked 2026-11-24)
- **`glutin` macOS CGL pbuffer & surfaceless:**
  - **Verified:** [`glutin/src/api/cgl/surface.rs` lines 35–41](https://github.com/rust-windowing/glutin/blob/master/glutin/src/api/cgl/surface.rs#L35-L41) — `create_pbuffer_surface()` unconditionally returns `Err(ErrorKind::NotSupported("pbuffers are not supported with CGL").into())`.
  - **Verified:** [`glutin/src/api/cgl/context.rs`](https://github.com/rust-windowing/glutin/blob/master/glutin/src/api/cgl/context.rs) — `make_current_surfaceless()` calls `self.raw.makeCurrentContext()` inside `autoreleasepool`.
- **Spout2 (`spout2-rs`) & `OpenDrop-VJ`:**
  - **Verified (`crates.io`):** [`spout2-rs`](https://crates.io/crates/spout2-rs) has **`2` releases** (`0.1.0`, `0.1.1`), license **`BSD-2-Clause`**, and **no repository URL** listed on `crates.io`.
  - **Verified (`OpenDrop-VJ`):** [`io/src/spout.rs`](https://github.com/kushiemoon-dev/OpenDrop-VJ/blob/main/io/src/spout.rs) doc comment states: *"The app already reads each texture back to RGBA bytes for NDI; those same bytes are what a Spout sender takes, so no graphics interop with the render contexts is needed."* (Confirmed CPU-readback path.)
  - **Unverified (to probe later):** Zero-copy `WGL_NV_DX_interop2` Spout2 support has **not** yet been queried at runtime on this Quadro RTX 3000 laptop.
- **Syphon Rust Crates (`crates.io` verified 2026-11-24):**
  - [`syphon-wgpu`](https://crates.io/crates/syphon-wgpu) `0.4.3` (MIT, [BlueJayLouche/syphon-rs](https://github.com/BlueJayLouche/syphon-rs))
  - [`syphon-core`](https://crates.io/crates/syphon-core) `0.4.0` (MIT, [BlueJayLouche/syphon-rs](https://github.com/BlueJayLouche/syphon-rs))
  - [`syphon-rs`](https://crates.io/crates/syphon-rs) `0.2.0` (`MIT AND BSD-3-Clause`, [raycaster-io/syphon-rs](https://github.com/raycaster-io/syphon-rs))
  - **Unverified:** Whether any of these expose `SyphonOpenGLServer` (needed for OpenGL `libprojectM` textures without Metal copy) vs. Metal/`wgpu` only.

### 16.2 Windows-to-macOS Platform Audit Table

| Component | Current Windows Implementation | macOS Requirement | Verification Status |
| :--- | :--- | :--- | :---: |
| **Offscreen Deck Surfaces (`src/render_deck.rs`)** | `glutin` WGL pbuffer (`ConfigSurfaceTypes::PBUFFER` + `.compatible_with_native_window`) | `glutin` CGL returns `NotSupported` for pbuffers (`surface.rs#L35-L41`). Needs `projectm_opengl_render_frame_fbo()` (`libprojectM 4.2` / `master`) on a surfaceless/shared context, OR hidden `winit` windows on `v4.1.8`. | **Verified** (`glutin` source & `projectM` `4.1.8` headers) |
| **OpenGL Version & Loader (`src/deck.rs`, `build.rs`)** | OpenGL 3.3 Core + `glew32.dll` + `glewInit()` | macOS caps deprecated OpenGL at 4.1 Core (supports our 3.3 Core shaders + `glFenceSync` + `GL_TIME_ELAPSED`); links system `OpenGL.framework` (no `glew32`). | **Verified** (Apple OpenGL 4.1 spec; runtime test on Mac **Unverified**) |
| **Audio Capture (`src/audio/`)** | `wasapi 0.27.0` (Windows COM) | Hardware inputs via `cpal 0.18.2` (CoreAudio). No-driver system loopback requires `ScreenCaptureKit` (macOS 13+, needs Screen Recording permission) or CoreAudio Process Taps (macOS 14.2+), or BlackHole virtual device. | **Verified** (Apple API docs / `cpal` crate; runtime test **Unverified**) |
| **Video Sharing to Resolume** | Projector window now; Spout2 (`WGL_NV_DX_interop2` or CPU fallback) later | `SyphonOpenGLServer` (`Syphon.framework` / `IOSurface`) for zero-copy OpenGL → Resolume. | `spout2-rs` & `OpenDrop-VJ` **Verified**; `WGL_NV_DX_interop2` on RTX 3000 & Syphon GL crate support **Unverified** |
| **Memory Sampler (`src/metrics.rs`)** | `#[cfg(target_os = "windows")]` `K32GetProcessMemoryInfo` | Add `#[cfg(not(target_os = "windows"))]` stub returning `None` (or `mach_task_info` later). | **Verified** (in our `src/metrics.rs`) |
| **Build Script (`build.rs`)** | Hardcoded `vcpkg_installed/x64-windows` + DLL copy | Gate Windows vcpkg/DLL copy behind `#[cfg(target_os = "windows")]`; use macOS Homebrew/vcpkg dylib paths. | **Verified** (in our `build.rs`) |
| **UK ISO Keyboard (`src/main.rs`)** | `KeyCode::IntlBackslash` → `"Backslash"` | Verify macOS ISO `§`/`±` vs `\` keycode mapping on real Mac hardware. | **Unverified** (needs Mac keyboard test) |

---

## 17. Minimal Fullscreen Preset Browser / Triage Mode (Stage `4F` — Built)

### 17.1 Goal
Provide a fast, ultra-lightweight, single-deck **fullscreen preset audition mode** designed specifically for flipping through thousands of downloaded `.milk` presets (for example, `presets-cream-of-the-crop`) and starring favorites into `playlists.json` with zero visual clutter and zero Load Safety confirmation friction.

### 17.2 Approved Specification
- **Two Entry Points:**
  1. **Standalone CLI (`milkdrop-vj.exe --browse`):** Dedicated single-deck path (`src/browse.rs`) that never allocates Deck B, the 6-FBO mixer, Visual EQ, MIDI worker, or Projector window.
  2. **In-App Top Bar `Browse` button:** Switches the Console window to borderless fullscreen, pauses Deck B and the 6-FBO mixer (rendering Deck A's direct output texture only), and returns cleanly to the Console on `Esc`.
- **Fullscreen Visual & Minimal Top-Right HUD (`draw_browse_mode_ui` in `src/ui.rs`):**
  - Active preset fills the screen in borderless fullscreen with the mouse cursor kept visible.
  - Compact semi-transparent pill in the **top-right corner** showing the active preset name, clear Favorite badge (gold **`* FAV`** vs muted **`NOT FAV`**), position counter (`42 / 9803`), and key reminder.
- **Browse Keys (No Confirmations):**
  - **`→` / `←`:** Next / Previous non-hidden preset immediately (hard cut, wraps cleanly, auto-skips unloadable presets).
  - **`F`:** Toggle Favorite immediately and save atomically to shared `playlists.json`.
  - **`G` (or click the `pos / total` counter) / `--start-at <N>`:** Jump directly to any 1-based preset number (type digits + `Enter`; `Esc` cancels only the jump box).
  - **`Esc`:** Exit Browse Mode cleanly (never overwrites `session.json`).

---

## 18. Stage 5 — Console Mixer Polish, Drag-to-Deck, & Browser Thumbnails (Approved Plan)

Three focused UI/workflow upgrades designed to make live performance faster and closer to a Traktor mixer, while preserving all `AGENTS.md` invariants (`0` GL errors, `1280×720 pt` minimum layout, `60 FPS` non-blocking loop, no automatic GPU stress across 9,805 presets).

### 18.1 Stage 5A — Traktor-Style Vertical Channel Strip (Rotary EQ Knobs + Opacity Fader)
- **Visual Reference:** Traktor mixer channel strip (`HI` → `MID` → `LO` circular rotary knobs stacked vertically directly above the vertical Deck Level/Opacity fader, inboard on each deck).
- **Knob Geometry & Arc:**
  - `12 o'clock` (`0°`) = `0 dB` / `1.0x` unity (`0.5` normalized on `ControlBus`).
  - `~7 o'clock` (`-135°`) = minimum (`0.0` normalized / full cut).
  - `~5 o'clock` (`+135°`) = maximum (`1.0` normalized / `2.0x` boost).
  - Total sweep: `270°`. Draws a bipolar cyan (Deck A) or amber (Deck B) arc from `12 o'clock` to the current value (empty arc at `12 o'clock`), plus a crisp pointer line on the knob cap.
  - Small circular **Kill LED button** beside each knob label (`HI ●`, `MID ●`, `LO ●`) — glows red when killed (synced with `Q`/`W`/`E`, `I`/`O`/`P`, and Launch Control XL kills). **No separate `0dB` reset button** — double-click any knob to reset to `12 o'clock`.
  - **Soft Takeover (Pickup) support:** When MIDI pickup is armed on an EQ knob, draws an amber marker dot/ring showing the physical MIDI position.
- **Mouse Interaction (Vertical Drag + Double-Click):**
  - Click and **drag up** increases the value; click and **drag down** decreases it (`Shift+Drag` for fine tuning).
  - **Double-click** resets the knob to `12 o'clock` (`0.5` / `1.0x` unity).
- **Layout Fit (`1280×720 pt` to `1920×1080 pt`):**
  - Removes the old horizontal `EQ:` slider bar below each deck preview.
  - Places the full-height vertical channel strip (`64 pt` wide: `HI`, `MID`, `LO` knobs + Traktor-style vertical Level Fader with tick marks & horizontal white-stripe cap) along the inboard edge of Deck A (right side) and Deck B (left side).

### 18.2 Stage 5B — Mouse Drag-and-Drop Presets onto Decks
- **Gesture:** Click-and-drag any preset row in the Preset Browser (`>= 6 pt` drag threshold so normal clicks still select rows cleanly) and drop onto the **Deck A** or **Deck B** card.
- **Visual Feedback:** Floating dark drag pill near the cursor (`Preset name`) + bright highlighted drop borders on Deck A (cyan) and Deck B (amber).
- **Direct Deliberate Drop (Approved):** No Load Safety confirmation block on drag-and-drop — dragging a preset onto a specific deck card is treated as an intentional action and loads immediately (respecting that deck's Smooth/Cut mode; `Shift` = Hard Cut).

### 18.3 Stage 5C — Browser Preset Preview Thumbnails (Non-Blocking Disk Cache)
- **Safe Architecture (Cached `160×90` Thumbnails in gitignored `thumbnails/`):**
  1. **Explicit Generator (`--generate-thumbs`, defaults to Favorites only):** Runs a dedicated tiny `160×90` single-deck pass feeding ~25 frames of `TestAudioGenerator` per preset, skipping unloadable presets cleanly, and saving tiny compressed thumbnails into gitignored `thumbnails/`. Defaults to **Favorites only** (fast ~15–25 s for 320 Favorites; optional `--all` flag if ever wanted).
  2. **Zero-Cost Passive Capture:** While auditioning in `--browse` (or loading onto Deck A/B), once a preset has rendered for `~1.5 s` and has no cached thumbnail yet, grab one async `160×90` PBO snapshot and save it off-thread to `thumbnails/`.
  3. **Compact Lazy Browser Display:** Keep browser rows as compact as possible (**`34 pt` rows with `48×27` 16:9 thumbnails**), loaded off-thread only for visible rows via a bounded LRU GPU texture cache (`<= 256` textures, `< 16 MiB` VRAM, `0` GL errors), with a larger `256×144` hover preview tooltip.

---

## 19. Stage 6 — FX Component Redesign (`6A` Approved, `6B` Built)

Replaces the Stage `3C` FX bar and shader effects with a symmetric rotary-knob FX console built in two phases (`6A` standalone GUI preview → `6B` full integration into `milkdrop-vj`).

### 19.1 Final Approved Specification
- **Removed cleanly (zero dead code left behind):**
  - **Strobe** (`master.fx.strobe`), **Freeze** (`master.fx.freeze`, freeing its 3 full-res FBOs for Feedback Trails), **Beat Zoom-Punch** (`master.fx.zoom_punch`), and **Kaleidoscope** (`master.fx.kaleidoscope`).
  - **No Audio/Beat link toggle** on the FX units for now (100% manual live control).
- **Independent Simultaneous Routing (`A`, `B`, and `M`):**
  - Per user sign-off on Stage `6A`, **`A`**, **`B`**, and **`M`** are independently toggleable on both `FX1` and `FX2` — clicking `A` or `B` does **not** disable `M`, and clicking `M` does **not** disable `A` or `B` (all 8 combinations supported, with zero schema changes to `playlists.json` Scenes).
  - Hard startup safety preserved (`session.json` always forces all active FX OFF / neutral and Blackout OFF on startup; Emergency Blackout always wins as the final shader stage).
- **Rotary Knobs Everywhere:**
  - All 6 continuous FX parameters use circular rotary knobs matching the Stage `5A` EQ knobs (vertical drag up/down, `Shift` = fine, double-click to reset, `nx1` monochrome styling, MIDI Soft Takeover pickup ring + physical dot), with **`315°` wide sweep** (`6:45` to `5:15`) on standard knobs and **full continuous `360°` wrapping spin** (no hard stop) on **Hue**.
  - Compact single-line numeric readout sits directly underneath the knobs inside the `78 pt` FX panel.
- **FX1 — Color & Light (Cyan `#00E5FF` accent):**
  1. **`HUE` (`0°–359°`, full `360°` wrap):** Chroma-preserving HSV hue rotation (eliminates RGB clipping muddiness from the old `rotate_hue()`).
  2. **`COL` (`0%–100%`, `315°`):** Blacklight duotone colorize anchored on `HUE`, keeping `#000000` shadows pure black.
  3. **`VIB` (`-100%..+100%`, `315°` bipolar, `0.5` neutral):** Left desaturates cleanly toward dark monochrome; right boosts vibrance and crushes murky grey backgrounds toward `#000000`.
  4. **`INV [X]` + `BLK ON/OFF`:** When **`BLK ON`** (default), uses a smooth dark-void gate so `#000000` backgrounds stay black while visible structures invert cleanly; **`BLK OFF`** = classic full negative (`1 - rgb`).
- **FX2 — Optics & Trails (Amber `#FFC400` accent, symmetric 3-knob + 1-button layout):**
  1. **`TRL` (`0%–100%`, `315°`):** Feedback Trails reusing the 3 freed Freeze FBOs (`trail_a`, `trail_b`, `trail_master`, zero extra VRAM), with gentle zoom drift and safe hybrid decay to exact `#000000` (clamped below white so it never blows out).
  2. **`RGB` (`0%–100%`, `315°`):** Radial chromatic aberration outward from screen center.
  3. **`EDG` (`0%–100%`, `315°`):** Blacklight Edge Detection — glowing color contours over pure `#000000` (5-tap pass in the same fragment shader, zero extra FBOs).
  4. **`HIT [Z]` + `MODE HLD/LAT`:** Dark-safe Glitch Slice + Prism Burst (animated horizontal scan-slice displacement + crisp RGB prism burst, zero white flashes). `MODE HLD` (default) = momentary while held; `MODE LAT` = click to latch.

### 19.2 Two-Phase Build Record
1. **Stage `6A` — Standalone FX GUI Prototype (`src/bin/fx_gui_preview.rs`, Approved):**
   - Lightweight standalone `egui` binary reusing `src/egui_renderer.rs` (zero new `Cargo.toml` dependencies). User approved the visual design and knob behavior and requested keeping simultaneous `A`/`B`/`M` routing toggles.
2. **Stage `6B` — Full Engine, UI & MIDI Integration (Built, awaiting live desktop review):**
   - Implemented the new FX1/FX2 GLSL shader passes and FBO trail blits in `src/mixer.rs` (300/300 `--verify-blend-gpu` dry identity checks passed, `max_err=0.00196`, `0` GL errors).
   - Updated `ControlBus`, independent `toggle_fx_route`, safe `mappings.json` `v2 → v3` migration (with mandatory timestamped backup `mappings.json.bak-<YYYYMMDD-HHMMSS>`), Launch Control XL MK2 defaults (`CC 13–15` FX1, `CC 29–31` FX2, `Note 76` Hit, `Note 89` BLK toggle, `40` MIDI bindings), and `src/midi/lcxl_leds.rs` Row 1/2/Pad LED feedback.
   - Integrated the `78 pt` symmetric rotary FX bar + live readout strip into `src/ui.rs` (`browser_h=228.0 pt` at `1280×720 pt`), wired `src/main.rs` and `src/session.rs`, and verified `61/61` unit tests (`0` warnings) + `--preflight` + 5 s Release sanity run (`0` GL errors).
