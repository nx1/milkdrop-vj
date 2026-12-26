# AGENTS.md — AI Coding Assistant Handbook (`milkdrop-vj`)

Read this file before editing code in this repository. It captures the project's architecture, hard-won Windows/OpenGL invariants, testing rules, and roadmap so any developer or AI assistant can contribute safely without re-introducing subtle bugs.

For full background, design specs, and benchmarks, see [docs/project_research_and_design.md](docs/project_research_and_design.md). For continuous stage-by-stage progress and the Retest list, see [docs/PROJECT_NOTES.md](docs/PROJECT_NOTES.md).

---

## 1. Project Goal & Current State

`milkdrop-vj` is a human-in-the-loop **Video DJ (VJ)** desktop instrument for Windows written in **Rust**, powered by **`libprojectM` 4.1.8** (MilkDrop-compatible visualizer), designed to feel like **Traktor** (keyboard/mouse now, USB MIDI in Milestone 4).

### Current Milestone Progress
- **Milestone 1 (Complete):** Dual isolated `libprojectM 4.1.8` OpenGL 3.3 Core decks + native Windows WASAPI Loopback audio capture via a lock-free SPSC ring buffer.
- **Milestone 2 (Complete — All 6 Sub-Stages Verified on Desktop):**
  - `2A-1` **Done:** Control Bus (`0.0..=1.0`) + `mappings.json`, dark-venue `egui 0.37` console, custom zero-leak GL renderer (`src/egui_renderer.rs`), OpenGL 5.3 fence sync, non-blocking `GL_TIME_ELAPSED` deck timers, async `32x18` PBO blank-deck detector, `[LOAD-STALL]` logging.
  - `2A-2` **Done:** `GpuMixer` FBO (`src/mixer.rs`), Master preview, 5 blend modes (`Mix`, `Additive`, `Multiply`, `Difference`, `Luma Key`), `ON-AIR`/`MIXED`/`CUE` badges, 2-click Load Safety, `0.4 s` smooth Emergency Blackout (`Backspace`). *(Original crossfader was replaced by independent per-deck level faders in `4B-2b`.)*
  - `2A-3` **Done:** Remappable keyboard routing via Control Bus + Focus Model (`/` Typing Mode, `Esc`, `↑`/`↓`, `Enter`, `A`/`B`/`Shift`/`Ctrl`) + in-app `Keys` remap modal + UK ISO `KeyCode::IntlBackslash` fix.
  - `2A-4` & `2A-4b` **Done:** Background `preset-scanner` thread + `preset_cache.json` (with 1,000-file checkpoints), live Search / `Weight:` / `Folder:` filters, virtualized `ScrollArea::show_rows` (handles 9,800+ presets cleanly), Favorites (`*` / `FAV`) & ordered Curated Playlists (`playlists.json`).
  - `2A-5` **Done:** Top bar — live audio device dropdown (non-blocking background capture-thread restart, unplug-safe), `Live WASAPI` ↔ `Test Audio` switch, and runtime `1280x720` ↔ `1920x1080` deck resolution toggle.
  - `2B` **Done:** Borderless fullscreen Projector Output window (`src/projector.rs`) with shared GL context, GL 5.3 Master fence sync, aspect-preserving letterboxing, hotkey forwarding, and Single-VSync rule (`Projector=Wait(1), Console=DontWait`).
- **Milestone 3 (Complete — All 4 Sub-Stages + Traktor FX Routing Verified on Desktop):**
  - `3A` **Done:** Per-deck 3-band Linkwitz-Riley (`LR2`) Visual EQ (`src/audio/visual_eq.rs`), `Q`/`W`/`E` & `I`/`O`/`P` kills, automatic `mappings.json` target migration (`merge_missing_default_targets()`).
  - `3B` **Done:** Manual Beat Pulse (`Space`), Tap Tempo (`T`), phase-locked Auto-Pulse (`src/audio/beat_pulse.rs`), and `egui 0.37` slider double-click reset helper (`slider_double_clicked()` in `src/ui.rs`).
  - `3C` & `3C+` **Done:** Two live GPU Effect Racks (`FX1` Hue/Kaleidoscope `[C]`/Invert `[X]` + `FX2` BPM Strobe `[Z]`/Freeze `[V]`/Beat Zoom-Punch) with Traktor-style per-unit routing (`A` / `B` / `M`), 3-pass `GpuMixer` with live Cue-deck FX previews and independent Freeze FBOs (`Deck A`, `Deck B`, `Master`), and focus-loss momentary key safety.
  - `3D` **Done:** Hot-Preset Banks (`1`–`4` Deck A, `5`–`8` Deck B) persisted in `hot_banks.json` (`src/hot_banks.rs`), with Load Safety (`Ctrl+1..8` Force On-Air, `Shift+1..8` Hard Cut) and right-click assign/clear menus.
- **Milestone 4 (Complete — All 5 Sub-Stages Verified on Real Hardware):**
  - `4A` **Verified:** Audio input devices (`[Input]` + `[Loopback]` in existing dropdown, compact Top Bar Trim Gain, raw `CLIP` & post-gain `OVER`, Input-only mic-privacy warning, `#[cfg(windows)]` seams).
  - `4B-1` & `4B-2` **Verified (for tested items):** Listen-only MIDI probe (`midi_test.exe`) + non-blocking `midir 0.11.1` engine, Launch Control XL MK2 profile (`Ch 1`), CC coalescing, Soft Takeover (Pickup), Load Safety `Device` modifier, MIDI Learn, and unplug safety.
  - `4B-2b` **Verified:** Replaced the crossfader completely with two independent vertical deck level faders (`deck_a.level`, `deck_b.level`), renamed Mode 0 to `Mix` (index 0), updated `DeckAirState::from_levels`, added `Solo A`/`Both`/`Solo B` + `R`/`F`/`U`/`J` nudges + `DARK` Master pill, added `mappings.json` schema v2 migration with mandatory timestamped backup, and added CPU + 2x2 GPU blend verification (`--verify-blend-gpu`).
  - `4B-3` **Verified:** Launch Control XL MK2 SysEx LED feedback (`src/midi/lcxl_leds.rs`, diff-throttled off-thread `MidiOutput`, Hot-Bank/EQ-Kill/FX/Blackout/Beat LEDs, Top Bar toggle, all-LEDs-off on exit).
- **Post-M4 Approved Order:**
  - `4C` **Scenes (Verified):** Matched Deck A + Deck B pairs in `playlists.json` (`src/playlists.rs`, `src/ui.rs`, `src/main.rs`) with 5-row safe-recall state table, zero-layout-shift floating Pending Scene banner (`Ctrl+Enter` Commit / `Esc` Cancel), manual-load cancellation toast, disk file checks, and `1.5 s` smooth `deck_levels` glide with instant manual-fader override.
  - `4D` **Hide Preset & Session Restore (Verified):** Manual `Hide` / `Unhide` preset flag in `playlists.json` with `Show Hidden (N)` toggle + Status Strip `Undo` button; atomic `session.json` Session Restore (`src/session.rs`) restoring presets, blend mode, resolution, and audio source/device while **ALWAYS forcing FX OFF and Blackout OFF on startup**.
  - `4E` **`--preflight` Pre-Gig Diagnostics (Verified):** Silent CLI check (`src/preflight.rs`) verifying GPU/OpenGL/dual decks/5 blend modes (`0` GL errors), connected displays, WASAPI audio endpoints, USB MIDI availability, presets/cache, and saved JSON integrity (`mappings.json`, `playlists.json`/Scenes, `hot_banks.json`, `session.json`).
  - `4F` **Minimal Fullscreen Preset Browser / Triage Mode (Verified, Section 17):** Both standalone `--browse` (`src/browse.rs`, single `libprojectM` deck only, no Deck B/mixer/MIDI; verified 54.7 min / 2,000 presets, `0` GL errors) and in-app Top Bar `Browse` button (pauses Deck B & mixer, fullscreen Deck A + minimal top-right `* FAV`/`NOT FAV` + preset name HUD; `←`/`→` hard cuts auto-skipping unloadable presets, `F` favorite in `playlists.json`, `G`/click counter/`--start-at <N>` jump to preset number, `Esc` exit without touching `session.json`).
  - **Stage 5 (Built — Section 18):** `5A` **Verified:** Traktor-style vertical channel strips (circular rotary `HI`/`MID`/`LO` EQ knobs with `12 o'clock` unity, vertical drag, double-click reset, Kill dots stacked above each vertical opacity/level fader) · `5B` **Verified:** Mouse drag-and-drop presets from Browser onto Deck A/B (no confirmation; `Shift` = Hard Cut) + Favorite Undo/`playlists.json.bak` · `5C` **Built (awaiting desktop test):** Compact `34 pt` Browser rows with `48×27` cached thumbnails (`thumbnails/`, `--generate-thumbs` Favorites default, passive async `160×90` PBO capture, bounded `<= 256` LRU GPU cache, `256×144` hover preview).
  - **Active Stage (`Stage 6B` — FX Component Redesign Built, Section 19):** Removed Strobe, Freeze, Beat Zoom-Punch, and Kaleidoscope; replaced with symmetric rotary-knob `FX1` (Color & Light: `360°` Hue, Colorize, Vibrance/Black Crush, Invert + `BLK` dark-safe toggle) and `FX2` (Optics & Trails: Feedback Trails reusing the 3 freed Freeze FBOs, RGB Prism, Blacklight Edge, Glitch Slice `HIT` + `HLD/LAT` mode), independent simultaneous `A`/`B`/`M` routing, Launch Control XL MK2 Row 1/2 knob + pad LEDs, and backed-up `mappings.json` `v2 → v3` migration (`61/61` tests, `0` warnings, `0` GL errors; awaiting live desktop sign-off).
  - **Later Backlog:** Portable Windows release folder *(if needed)* -> **Master level knob** (`master.level`) & **Later Milestone** (`VideoOutput` trait for Resolume). See [docs/issue_triage.md](docs/issue_triage.md) for triaged GitHub issues `#1`–`#12`.
- **Later Milestone (Planned):** Cross-platform `VideoOutput` trait (Spout2 on Windows, Syphon on macOS, opt-in NDI for Resolume), per-deck RGB gain (`#1`), and macOS port.

---

## 2. Hard Engineering Invariants (Do Not Break)

These rules exist because each one solved a real, measured bug on Windows / OpenGL / NVIDIA drivers:

1. **Multi-Deck OpenGL 3.3 Core Pattern 1 + Section 5.3 Sync (`src/render_deck.rs`, `src/gl_state.rs`):**
   - Deck A and Deck B each run in their own OpenGL 3.3 Core WGL pbuffer context shared with the main window context (pbuffer config MUST use `.compatible_with_native_window(raw_window_handle)`).
   - Call `init_gl_loader_for_projectm()` (`glewInit()`) once after creating the main OpenGL context and before any `Deck::new()`.
   - Save and restore OpenGL state tightly around `projectm_opengl_render_frame()`.
   - After copying a deck's pbuffer to its shared `GL_TEXTURE_2D`, insert **`glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0)` + `glFlush()`** on the deck context. Before sampling that texture in the main or projector context, call GPU-only **`glWaitSync(fence, 0, GL_TIMEOUT_IGNORED)`**. Always retire signaled fences on the deck context that created them.
2. **Do NOT Re-Introduce `egui_glow` (`src/egui_renderer.rs`):**
   - `egui_glow::Painter::paint_mesh()` calls `glBufferData(..., GL_STREAM_DRAW)` ~25×/frame, which triggers a `+2.3 GiB/hr` driver memory leak across WGL shared contexts on NVIDIA (`596.58`).
   - Keep using our custom zero-reallocation batched `glBufferSubData` renderer (`src/egui_renderer.rs`) paired directly with `egui = { version = "0.37.0", features = ["default_fonts"] }` and `egui-winit 0.37.0`. (Never drop the `default_fonts` feature in `egui 0.37`, or all glyphs render as squares.)
3. **Unified Control Bus First (`src/control/mod.rs`):**
   - Every live performance control (UI widgets, keyboard shortcuts, future MIDI) MUST read and write normalized values (`0.0..=1.0`) or triggers through `ControlBus` and `mappings.json`. Never wire shortcut logic directly to widgets bypassing the bus.
4. **Never Stall the 60 FPS Render Loop:**
   - Never call `glFinish()` in normal live mode (allowed only behind diagnostic `--measure-gpu`). Use the non-blocking 3-slot `GL_TIME_ELAPSED` query ring in `src/render_deck.rs`.
   - Never call full-resolution synchronous `glReadPixels()`. Blank-deck detection MUST remain downscaled (`32x18`) asynchronous PBO readback (~2×/sec).
   - Keep disk scanning (`src/preset_browser.rs`) and audio capture / device restarts (`src/audio/capture_thread.rs`) off the main OpenGL thread.
   - Always chunk PCM fed into `libprojectM` to `<= 576` samples per channel per call (`projectm_pcm_get_max_samples()`).
5. **Single-VSync Swap-Interval Rule (for Stage `2B` Dual Windows):**
   - In a single-threaded OpenGL loop, only **one** window may use `SwapInterval::Wait(1)` (otherwise two consecutive VSync waits halve frame rate to `30 FPS`).
   - When the Projector window is open: `Wait(1)` on Projector Output, `DontWait` on Control Console. When only the Control Console is open: `Wait(1)` on Control Console.
6. **UI Layout, Keyboard, & Safety Contracts (`src/ui.rs`, `src/main.rs`):**
   - All UI sizes are `egui` logical points (`pt`), never raw pixels. Support minimum `1280x720 pt` and design `1920x1080 pt` without cutting off controls (Section 13 of design doc).
   - Keep UK/European ISO keyboard support (`KeyCode::IntlBackslash` -> `"Backslash"`, UK `#` -> `"Hash"`).
   - Keep Load Safety on `ON-AIR` (`level > 0.05` while other `<= 0.05`) and `MIXED` (both levels `> 0.05`) decks (`CUE` = `level <= 0.05`): 2-click 3-second `CONFIRM?` on mouse; `Ctrl` override on keyboard; `Device` + pad override on MIDI; `Shift` = Hard Cut. Double-clicking a deck level fader ALWAYS sets it to `100%` (never `0%`).
   - Pause all live performance hotkeys whenever Search Typing Mode or any modal (`Keys`, `Playlists`, `Save Scene`) is open. `Esc` exits modes/modals (or cancels a Pending Scene) and NEVER quits the app.

---

## 3. Repository, Workflow & Working Conventions

### Collaboration Workflow (Multiple Developers / LLMs)
- **Branches & Small Pull Requests:** Never push untested work directly to `main`. Work on a short-lived branch (`fix/issue-<N>-<slug>` or `feat/<stage>-<slug>`), keep each PR small and focused on one change, and sync (`rebase` or `merge`) with `origin/main` frequently.
- **Claim Your Area Before Editing:** Comment on the GitHub issue to claim the files/area you are touching (especially shared hotspots like `src/main.rs` and `src/ui.rs`) so parallel work does not collide. Do **not** perform large unapproved refactors/splits of `src/main.rs` or `src/ui.rs` without coordinating first.

### Mandatory Project Rules
- **Continuous Notes:** Read [docs/PROJECT_NOTES.md](docs/PROJECT_NOTES.md) ("Where We Are Now" and the last 2 entries) before starting work, and append a dated ISO 24495-1 entry after every verified stage or bugfix.
- **Pre-PR Verification:** Before opening a PR, run `cargo test` (0 warnings), `cargo build --release --bin milkdrop-vj`, and a `<= 60s` Release check confirming `Total GL errors: 0`.
- **Hardware-Limited Checks:** Record any hardware-limited or driver-specific behavior in the Retest list in [docs/PROJECT_NOTES.md](docs/PROJECT_NOTES.md) rather than silently skipping it.
- **Plain Language (ISO 24495-1):** Write comments, docs, commit messages, and user explanations in clear, concise plain English. Explain non-obvious Rust or OpenGL concepts plainly.
- **Keep Local Data Out of Git:** Never commit `target/`, `vcpkg_installed/`, `presets/`, `thumbnails/`, `logs/`, `mappings.json`, `preset_cache.json`, `playlists.json`, `playlists.json.bak*`, `hot_banks.json`, or `session.json`.
- **Measure Performance in Release Only:** Never compare Debug timings. When running on a constrained laptop, default to `1280x720` per deck and short `<= 60s` test runs, and label laptop benchmarks as *provisional, laptop-limited*.
- **No Silent Workarounds:** If a build, OpenGL check, or test fails, report the exact error rather than hiding it.

---

## 4. Quick Verification Commands (Windows PowerShell)

```powershell
# 1. Unit tests (must pass with 0 warnings)
cargo test

# 2. Optimized Release build (copies projectM-4.dll and glew32.dll via build.rs)
cargo build --release --bin milkdrop-vj

# 3. Short 6-second Release sanity check (verifies GL errors = 0, FPS, memory, clean exit)
.\target\release\milkdrop-vj.exe --audio-source test --auto-exit-secs 6 --log logs\_sanity.log
Get-Content logs\_sanity.log
Remove-Item logs\_sanity.log
```

---

## 5. Modular Skills (`.agents/skills/`)

Load the relevant skill file before making changes in that area:
- [`.agents/skills/build-and-verify/SKILL.md`](.agents/skills/build-and-verify/SKILL.md) — Windows environment setup, `vcpkg`, `cargo test`, Release verification, and log audit checklist.
- [`.agents/skills/opengl-multi-deck/SKILL.md`](.agents/skills/opengl-multi-deck/SKILL.md) — Shared WGL contexts, Section 5.3 fence sync, `egui_renderer.rs` leak invariant, GPU timers, and Stage `2B` dual-window VSync rules.
- [`.agents/skills/control-bus-and-ui/SKILL.md`](.agents/skills/control-bus-and-ui/SKILL.md) — Adding parameters/triggers to `ControlBus` & `mappings.json`, Section 13 layout math, Focus Model, UK ISO keys, and Load Safety.
