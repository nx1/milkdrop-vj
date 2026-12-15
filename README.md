# MilkDrop VJ

A live, human-in-the-loop **Video DJ (VJ)** instrument for Windows powered by **`libprojectM` 4.1.8** and written in **Rust**.

Mix two independent MilkDrop visual decks live like DJing music in **Traktor**—with a dark-venue control console, keyboard-first controls, real-time Windows audio capture, curated playlists, and a unified control bus designed for USB MIDI controllers.

---

## What Works Today

- **Dual Independent MilkDrop Decks (Deck A & Deck B):** Two isolated `libprojectM 4.1.8` OpenGL 3.3 Core instances rendering simultaneously with zero visual bleed.
- **Live GPU Mixer & Master Preview:** Independent vertical visibility level faders per deck (`0%` = black to `100%` = full, double-click sets `100%` and never blacks out), **`ON-AIR` / `MIXED` / `CUE`** deck indicators, **`DARK`** Master pill when both decks are `<= 5%`, **`Solo A` / `Both` / `Solo B`** quick-cut buttons, and 5 blend modes:
  - `Mix`, `Additive`, `Multiply`, `Difference`, and `Luma Key`
- **Emergency Blackout:** Smooth `0.4 s` fade-to-black panic toggle (`Backspace` / MIDI `Mute`) on the Master output (preserves both deck levels underneath).
- **Live Windows Audio Inputs & Loopback (`4A`):** Captures both Windows system audio (`[Loopback]`) and external Line-In / USB audio interfaces (`[Input]`) via a lock-free ring buffer, with live **Audio Source** switching (`Live WASAPI` ↔ `Test Audio`), an **unplug-safe Audio Device dropdown** with non-blocking reconnect and one-click **`Retry`** on `DEVICE LOST`, a compact Top Bar **Trim Gain** slider (`-24 dB` to `+24 dB`), separate pre-gain hardware **`CLIP`** and post-gain **`OVER`** badges, and an Input-only Windows Mic Privacy warning (`MIC BLOCKED?`).
- **Runtime Resolution Toggle (`720p` ↔ `1080p`):** Switch both decks and the Master FBO cleanly between `1280x720` and `1920x1080` live in the Top Bar with zero OpenGL errors.
- **Borderless Fullscreen Projector Output:** Open a clean, cursor-hidden borderless fullscreen output on any external monitor or projector (plus a `1280x720` Windowed Preview option), using GPU-only cross-context fence sync, aspect-preserving letterboxing, forwarded hotkeys, and a Single-VSync rule so dual windows hold locked `60.0–60.1 FPS` (`logs/stage_2b.log`, *provisional, laptop-limited*).
- **Keyboard-First Controls & Unified Control Bus:** Every live control reads and writes normalized values (`0.0` to `1.0`) through `mappings.json`. Remap any key in the app (**`Keys`** button), including UK/European ISO `\` keyboard support.
- **Load Safety Guard:** Prevents accidentally overwriting a live (`ON-AIR` or `MIXED`) deck with a single stray keypress or click (requires a 2-click **`CONFIRM?`** on mouse, or **`Ctrl+A` / `Ctrl+B`** on keyboard).
- **10,000-Preset Browser, Favorites, & Curated Playlists:**
  - Non-blocking background scanner + local `preset_cache.json` disk cache (loads `9,805` cached presets in `~1.60 s` — `logs/stage_2a4b.log`, *provisional, laptop-limited*).
  - Live multi-word search (`/`), estimated load filter (**`Weight:`** `Light` / `Med` / `Heavy`), and **`Folder:`** filter.
  - One-click **Favorites (`*` / `FAV`, with 15-second `Undo` and automatic `playlists.json.bak`)** and ordered **Curated Playlists** saved to `playlists.json` (with `< Prev` / `Next >` stepping through your playlist order), direct **mouse drag-and-drop** onto Deck A / Deck B (`Shift` = Hard Cut), and compact **`48×27` cached preview thumbnails** inside `34 pt` rows with **`256×144` hover zoom** (`--generate-thumbs` defaults to Favorites only; passive async PBO capture also fills thumbnails automatically as you play or `--browse`).
- **Live Safety Telemetry:** Non-blocking `GL_TIME_ELAPSED` GPU render timers per deck, asynchronous `32x18` PBO blank-deck detection (warns if a broken preset stays black for 2+ seconds), and preset-load stall logging.
- **Per-Deck Traktor Vertical Channel Strips (Rotary 3-Band Visual EQ & Opacity Fader):** Each deck has an inboard vertical mixer strip beside Master with circular rotary **HI (`> 2,500 Hz`)**, **MID (`250–2,500 Hz`)**, and **LO (`< 250 Hz`)** Linkwitz-Riley (`LR2`) Visual EQ knobs (`12 o'clock` = unity, drag up/down, double-click resets to `12 o'clock`, round Kill LED buttons synced with **`Q`/`W`/`E`** and **`I`/`O`/`P`**; speakers are never altered) stacked directly above the vertical deck visibility fader (double-click always sets `100%`).
- **Manual Beat Pulse (`Space`), Tap Tempo (`T`), & Auto-Pulse:** Injects a damped `70 Hz` visual bass kick into both decks on demand or on a phase-locked BPM beat grid so visuals still punch during quiet intros or Bass Kill.
- **Two Live GPU Effect Racks with Traktor-Style Routing (`A` / `B` / `M`):**
  - **FX1 (Color & Geometry):** Luminance-preserving **Hue Shift (`0°–360°`)**, **Mirror / Kaleidoscope (`[C]`, `2x`–`8x`)**, and **Color Invert (`[X]`)**.
  - **FX2 (Performance & Punch):** BPM-synced (or `12 Hz`) **Strobe (`[Z]`)**, independent per-target **Frame Freeze (`[V]`)** with live FX1/Strobe on top, and **Beat Zoom-Punch** synced to `Space` / Auto-Pulse.
  - Route **FX1** and **FX2** independently to **Deck A**, **Deck B**, **`A + B`**, or **Master** (from the FX bar or column headers) with **live Cue-deck FX previews** even when a deck's level fader is at `0%`.
- **Hot-Preset Banks (`1`–`4` Deck A, `5`–`8` Deck B):** 4 instant-recall pads per deck saved to local `hot_banks.json`, with Load Safety (`Ctrl+1..8` or MIDI `Device` + pad to Force On-Air, `Shift+1..8` Hard Cut) and right-click assign/clear menus.
- **USB MIDI Controller Support, MIDI Learn, & Launch Control XL LED Feedback (`4B-2` – `4B-3`):** Non-blocking `midir 0.11.1` engine with a verified **Novation Launch Control XL MK2** default profile (User Template #1, `Ch 1`, symmetric 8 faders with Fader 4 = Deck A Level and Fader 5 = Deck B Level), Soft Takeover (Pickup) with amber slider ticks, last-seen MIDI channel display, explicit **MIDI Learn** tab in `mappings.json` (schema v2 with automatic timestamped backup on v1 → v2 migration), hot-unplug momentary FX release, and off-thread SysEx LED feedback (Hot-Bank brightness, Red EQ Kills/Blackout/Strobe/Clip, Beat Pulse flashes, Top Bar toggle, all-LEDs-off on exit).
- **Scenes — Matched Deck A + Deck B Pairs (`4C`):** Save matched Deck A + Deck B preset pairs inside `playlists.json` (with optional Blend Mode, smooth `1.5 s` Deck Levels glide, FX1/FX2 routing, and playlist tags — all optional toggles default OFF). Recalling a Scene loads any off-air (`CUE`) deck immediately and arms any on-air (`ON-AIR`/`MIXED`) deck(s) or mixer changes in a zero-layout-shift floating **Pending Scene** banner (`Commit [Ctrl+Enter]` or `Cancel [Esc]`; manually loading a queued deck cancels cleanly, and touching a level fader during a glide overrides immediately).
- **Manual Hide Preset & Session Restore (`4D`):** Manually **`Hide`** unwanted presets from the Preset Browser or Deck `+List` menu (reversible via the one-click Status Strip **`Undo`** button or the **`Show Hidden (N)`** toggle; never auto-hides or deletes files). Automatically saves and restores your Deck A/B presets, Blend Mode, deck resolution (`720p`/`1080p`), and audio source/device in local `session.json` while **always starting with FX OFF and Blackout OFF** for live safety (use `--no-session-restore` for a clean start).
- **Pre-Gig Preflight Check (`4E`, `--preflight`):** Run `.\target\release\milkdrop-vj.exe --preflight` before a show for a ~2-second silent `[PASS]`/`[WARN]`/`[FAIL]` check of your GPU & OpenGL 3.3 Core dual decks (including 5-blend GPU verification with `0` GL errors), external displays, Windows audio `[Loopback]`/`[Input]` devices, USB MIDI port availability, preset cache, and every saved Scene & Hot-Bank file on disk.
- **Minimal Fullscreen Preset Browser (`4F`, `--browse` or Top Bar `Browse`):** Lightweight single-deck fullscreen audition mode for rapidly triaging thousands of presets (`←` / `→` instant hard cuts auto-skipping unloadable/hidden presets, `F` toggle Favorite into `playlists.json`, `G` or click counter or `--start-at <N>` to jump to any preset number, `Esc` exit without changing `session.json`), with a compact top-right HUD showing the active preset name and `* FAV` / `NOT FAV` status.

---

## Roadmap & Current Status

| Milestone | Scope | Status |
| :--- | :--- | :--- |
| **Milestone 1** | Dual `libprojectM 4.1.8` OpenGL engine + WASAPI Loopback audio + lock-free ring buffer | **Complete** |
| **Milestone 2 (`2A-1` – `2B`)** | Control Bus, dark-venue `egui` console, GPU mixer (5 blend modes + Blackout), remappable keys, 10k-preset browser + Favorites/Playlists, Top Bar audio switcher & `720p`/`1080p` toggle, Borderless Fullscreen Projector Output | **Complete** |
| **Milestone 3 (`3A` – `3D`)** | Per-deck 3-band Visual EQ + Kills (`Q`/`W`/`E`, `I`/`O`/`P`), Beat Pulse (`Space`) + Tap Tempo (`T`) + Auto-Pulse, 2 GPU Effect Racks with Traktor `A`/`B`/`M` routing, Hot-Preset Banks (`1`–`8`, `hot_banks.json`) | **Complete** |
| **Milestone 4** | **4A:** Audio inputs + Trim + `CLIP`/`OVER` · **4B-1/4B-2/4B-2b:** USB MIDI + MIDI Learn + Soft Takeover + Per-Deck Vertical Level Faders · **4B-3:** Launch Control XL MK2 SysEx LED feedback | **Complete** |
| **Post-M4 Polish** | **4C Scenes** · **4D Hide Preset & Session Restore** · **4E `--preflight`** · **4F Minimal Fullscreen Preset Browser** | **Complete** |
| **Stage 5 (UX Polish)** | **5A** Traktor-style rotary EQ knobs stacked above vertical deck faders *(Verified)* · **5B** Drag-and-drop presets onto decks *(Verified)* · **5C** Cached preset preview thumbnails in Browser *(Built)* | Built |
| **Later Milestone** | **Video Output & macOS Port:** swappable `VideoOutput` trait (Spout2 on Windows, Syphon on macOS, opt-in NDI for Resolume), per-deck RGB gain (`#1`), and macOS port (see [docs/issue_triage.md](docs/issue_triage.md)) | Planned |

For full architecture notes, benchmarks, and UI specifications, read [docs/project_research_and_design.md](docs/project_research_and_design.md).

---

## Quick Start on Windows

### 1. Install Prerequisites (One-Time Setup)

You need a 64-bit Windows 10/11 machine with an OpenGL 3.3+ GPU (dedicated NVIDIA or AMD GPU strongly recommended) and these tools:

1. **Git for Windows:** https://git-scm.com/download/win
2. **Visual Studio 2022 Build Tools** (with the **Desktop development with C++** workload): https://visualstudio.microsoft.com/visual-cpp-build-tools/
3. **Rust (`rustup`):** https://rustup.rs (choose the default `x86_64-pc-windows-msvc` toolchain)
4. **LLVM (for `libclang`, used by Rust `bindgen`):** Install from https://github.com/llvm/llvm-project/releases (or `winget install LLVM.LLVM`), then set your user environment variable:
   ```powershell
   [Environment]::SetEnvironmentVariable("LIBCLANG_PATH", "C:\Program Files\LLVM\bin", "User")
   ```
5. **`vcpkg` (C++ package manager for `libprojectM` 4.1.8):**
   ```powershell
   git clone https://github.com/microsoft/vcpkg.git C:\vcpkg
   C:\vcpkg\bootstrap-vcpkg.bat
   [Environment]::SetEnvironmentVariable("VCPKG_ROOT", "C:\vcpkg", "User")
   ```
   *(Open a fresh PowerShell window after setting environment variables.)*

### 2. Clone the Repository & Install `libprojectM`

```powershell
git clone https://github.com/nx1/milkdrop-vj.git C:\dev\vj
cd C:\dev\vj

# Builds and installs libprojectM 4.1.8 + GLEW into .\vcpkg_installed\x64-windows\
C:\vcpkg\vcpkg.exe install --triplet=x64-windows
```

### 3. Add MilkDrop Presets (`.milk` Files)

Preset files are **not** stored in this Git repository (they are gitignored). The easiest way to get started is the open-source **Cream of the Crop** collection (~9,795 curated presets):

```powershell
git clone --depth 1 https://github.com/projectM-visualizer/presets-cream-of-the-crop.git C:\dev\vj\presets\library
Remove-Item -Recurse -Force C:\dev\vj\presets\library\.git
```

*(You can also drop any individual `.milk` files directly into `presets\` or subfolders under `presets\`.)*

### 4. Test, Build (Release), and Run

Always run the **Release** build for smooth 60 FPS visuals:

```powershell
# Run unit tests (verifies audio ring buffer, Control Bus, complexity badges, cache, playlists, mixer)
cargo test

# Build optimized Release executable (copies projectM-4.dll and glew32.dll automatically)
cargo build --release --bin milkdrop-vj

# Launch with live Windows system audio (WASAPI Loopback)
.\target\release\milkdrop-vj.exe
```

#### Useful CLI Flags

| Flag | Example | What It Does |
| :--- | :--- | :--- |
| `--audio-source` | `--audio-source test` | Use built-in synthetic beat audio instead of live Windows audio (`live` is default) |
| `--audio-device` | `--audio-device "USB"` | Pick a Windows output device by 1-based index or name substring |
| `--deck-size` | `--deck-size 1920x1080` | Internal render resolution per deck (default `1280x720`) |
| `--auto-exit-secs` | `--auto-exit-secs 10` | Automatically exit cleanly after `N` seconds (useful for quick sanity checks) |
| `--browse` | `--browse --start-at 2001` | Launch directly into minimal single-deck fullscreen Preset Browser mode (`←`/`→` switch, `F` fav, `G` jump, `Esc` exit; optional `--start-at <N>`) |
| `--generate-thumbs` | `--generate-thumbs` | Generate cached `160×90` preview thumbnails into `thumbnails\` for **Favorites only** (add `--all`, `--force`, or `--limit N` if needed) |
| `--preflight` | `--preflight` | Run fast pre-gig diagnostic check (GPU/OpenGL, displays, audio, MIDI, presets, saved JSONs) and exit |
| `--no-session-restore` | `--no-session-restore` | Start fresh without loading or overwriting `session.json` |
| `--log` | `--log logs\my_run.log` | Write session telemetry and OpenGL error checks to a custom log path |
| `--measure-gpu` | `--measure-gpu` | Diagnostic `glFinish()` timing (keep off during live shows) |

---

## Controls & Keyboard Shortcuts

All live shortcuts can be remapped inside the app via the top-bar **`Keys`** button (saved to local `mappings.json`).

### Performance Mode (Default)

| Key | Action |
| :--- | :--- |
| **`[`** / **`\`** / **`]`** | Quick Mix: **Solo Deck A** (`A 100% / B 0%`) / **Both Full** (`A 100% / B 100%`) / **Solo Deck B** (`A 0% / B 100%`) |
| **`R`** / **`F`** | Deck A Level: Fade Up / Fade Down (`5%` steps; hold to fade smoothly) |
| **`U`** / **`J`** | Deck B Level: Fade Up / Fade Down (`5%` steps; hold to fade smoothly) |
| **`M`** | Cycle GPU blend mode (`Mix` → `Additive` → `Multiply` → `Difference` → `Luma Key`) |
| **`Backspace`** | Toggle **Emergency Blackout** (`0.4 s` smooth fade to/from black; keeps deck levels underneath) |
| **`↑`** / **`↓`** | Select previous / next preset row in the filtered browser list |
| **`Enter`** | Load selected preset into whichever deck is off-air (`CUE`, level `<= 5%`; if both are `CUE`, loads Deck A). Hold **`Shift`** for Hard Cut |
| **`A`** / **`B`** | Load selected preset into Deck A / Deck B (blocked if live; use **`Ctrl+A`** / **`Ctrl+B`** to force load; add **`Shift`** for Hard Cut) |
| **`Q`** / **`W`** / **`E`** | Deck A Visual EQ: Bass / Mid / Treble Kill toggle |
| **`I`** / **`O`** / **`P`** | Deck B Visual EQ: Bass / Mid / Treble Kill toggle |
| **`Space`** / **`T`** | Manual Beat Pulse (`70 Hz` visual kick) / Tap Tempo (sets BPM & Auto-Pulse phase) |
| **`Z`** / **`X`** / **`C`** / **`V`** | Hold for momentary **Strobe** / **Invert** / **Kaleidoscope** / **Freeze** (click bar buttons to latch) |
| **`1`–`4`** / **`5`–`8`** | Recall Hot-Preset Banks for Deck A (`1`–`4`) / Deck B (`5`–`8`). Add **`Ctrl`** to force on-air, **`Shift`** for Hard Cut |
| **`/`** | Focus the Search box (**Typing Mode** — pauses all live performance hotkeys with an amber banner) |
| **`Esc`** | Cancel Pending Scene, exit Typing Mode, or close modals (second `Esc` clears search; `Esc` never quits the app) |
| **`Ctrl+Enter`** | **Commit** an armed Pending Scene (confirms Load Safety and applies queued deck(s) + mixer options) |

### Load Safety Rules

- **`CUE`** (deck level `<= 5%`): Off-air / black. Loads immediately on one click or keypress.
- **`ON-AIR`** (deck level `> 5%` while the other deck is `<= 5%`) or **`MIXED`** (both deck levels `> 5%`): Protected. Clicking `[Load A]`, `[Load B]`, `< Prev`, `Next >`, or a filled Hot-Bank pad arms a yellow **`CONFIRM?`** state for 3 seconds; click again to confirm. On keyboard use **`Ctrl`**; on MIDI hold **`Device`** + pad.

---

## Project Structure

```text
.
├── AGENTS.md                        # Universal AI coding agent handbook (read first if using an LLM!)
├── CLAUDE.md / GEMINI.md            # Entry pointers for Claude Code & Gemini CLI
├── .github/
│   ├── copilot-instructions.md      # Entry pointer for GitHub Copilot
│   └── ISSUE_TEMPLATE/bug_report.md # Structured bug-report template (OS, GPU, audio, --log)
├── .agents/skills/                  # Modular task playbooks (build/verify, OpenGL, Control Bus/UI)
├── docs/
│   ├── PROJECT_NOTES.md             # Continuous stage-by-stage dev log & Retest list
│   └── project_research_and_design.md  # Architecture, benchmarks, UI spec, Scenes & Milestone 4 plans
├── build.rs                         # Links libprojectM + GLEW via vcpkg, runs bindgen, copies DLLs
├── vcpkg.json                       # Declares C++ dependency (projectm)
└── src/
    ├── main.rs                      # App event loop, keyboard router, audio/deck/mixer orchestration
    ├── lib.rs                       # Shared library exports for binaries & unit tests
    ├── ui.rs                        # Dark-venue egui 0.37 console, Keys modal, Playlists modal
    ├── egui_renderer.rs             # Zero-reallocation OpenGL 3.3 batched renderer (avoids NVIDIA WGL leak)
    ├── render_deck.rs               # Per-deck WGL pbuffer context, GL 5.3 fence sync, GPU timers, blank PBO
    ├── mixer.rs                     # 3-pass GPU mixer (per-deck FX1/FX2, 5 blends, 3 Freeze FBOs, blackout)
    ├── projector.rs                 # Borderless fullscreen Projector window, shared GL context, letterboxing
    ├── deck.rs                      # Safe Rust wrapper around libprojectM C FFI + PCM chunking
    ├── gl_state.rs                  # Saves/restores OpenGL state around libprojectM calls
    ├── gl_log.rs                    # Per-frame OpenGL error logger & telemetry log writer
    ├── metrics.rs                   # Frame timing statistics & Windows process memory sampler
    ├── control/mod.rs               # Unified Control Bus (0.0..=1.0), FX routing, & mappings.json
    ├── hot_banks.rs                 # Persistent Hot-Preset Banks (`1`-`8`, hot_banks.json)
    ├── preset_browser.rs            # Background scanner thread, preset_cache.json, fast filter
    ├── preset_meta.rs               # Static .milk complexity estimator (enabled shapecode num_inst)
    ├── playlists.rs                 # Favorites & curated playlists (playlists.json)
    ├── audio/                       # AudioSource trait, WASAPI Loopback, ring buffer, Visual EQ, Beat Pulse
    ├── test_audio.rs                # Synthetic beat & harmonic audio generator (--audio-source test)
    └── bin/audio_test.rs            # Standalone console audio meter utility
```

**Local files kept out of Git (`.gitignore`):** `target/`, `vcpkg_installed/`, `presets/`, `thumbnails/`, `logs/`, `mappings.json`, `preset_cache.json`, `playlists.json`, `playlists.json.bak*`, `hot_banks.json`, and `session.json`.

---

## Contributing With an AI Assistant

If you are contributing using **Antigravity, Claude Code, Codex, Cursor, Windsurf, GitHub Copilot, or Gemini CLI**, your assistant should automatically pick up the project instructions from:

- **[AGENTS.md](AGENTS.md)** — core architecture, OpenGL & NVIDIA driver invariants, coding rules, and current milestone status.
- **[.agents/skills/](.agents/skills/)** — step-by-step playbooks for building/verifying, touching OpenGL multi-deck code, and adding new controls through the Control Bus.

Always run `cargo test` and verify `Total GL errors: 0` in the Release log before opening a pull request.

---

## Credits & Licensing Notes

- Visual engine: [**libprojectM 4.x**](https://github.com/projectM-visualizer/projectm) (LGPL-2.1, linked dynamically via `projectM-4.dll` on Windows).
- Preset collection referenced in setup: [**presets-cream-of-the-crop**](https://github.com/projectM-visualizer/presets-cream-of-the-crop) (check its `LICENSE.md` for public/commercial show guidance).
- Windows `vcpkg` + `bindgen` and OpenGL state-isolation lessons inspired by [**OpenDrop-VJ**](https://github.com/kushiemoon-dev/OpenDrop-VJ) (MIT).
