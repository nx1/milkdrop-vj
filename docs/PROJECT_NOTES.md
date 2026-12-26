# MilkDrop VJ Project — Continuous Notes

> **Where We Are Now (Updated 2026-12-26 — Stage `6B` FX Redesign Built; Awaiting Desktop Verification)**
> - **Milestones 1, 2, 3, Milestone 4 (`4A`–`4B-3`), Post-M4 (`4C`–`4F`), & Stage 5 (`5A`–`5C`):** Complete and verified (`0` GL errors across every stage).
> - **Active Stage (`Stage 6B` — Full FX Component Redesign Built on `feat/nx1-terminal-ui`):** Removed Strobe, Freeze, Beat Zoom-Punch, and Kaleidoscope cleanly; added independent simultaneous **`A` / `B` / `M`** routing per FX unit; built the approved symmetric rotary-knob `FX1` (`HUE` 360° wrap, `COL`, `VIB`, `INV [X]` + `BLK ON/OFF`) and `FX2` (`TRL` trails reusing the 3 freed Freeze FBOs, `RGB` prism, `EDG` blacklight edge, `HIT [Z]` glitch slice + `MODE HLD/LAT`) with live numeric readout, Launch Control XL MK2 defaults (`CC 13–15`, `CC 29–31`, `Note 76`/`89`) + SysEx LEDs, and backed-up `mappings.json` `v2 → v3` migration. Passed `61/61` unit tests (`0` warnings), `--verify-blend-gpu` (`300/300`, `max_err=0.00196`), `--preflight` (`0` FAIL), and 5 s Release sanity check (`GL errors=0`, `browser_h=228.0pt` at `1280×720 pt`) *(provisional, laptop-limited)*.
> - **Later Backlog:** Portable Windows release folder *(if needed)*, **Master level knob** (`master.level`), **`VideoOutput` trait** (Spout2/Syphon/NDI for Resolume), and **Per-deck RGB gain `#1`**.
> - **Active Rules:** Light-load mode (`1280×720` default, `<= 60s` runs, all laptop numbers marked *provisional, laptop-limited*), ISO 24495-1 plain language, no commits or pushes without asking.

> **Writing standard:** All entries in this notebook follow **ISO 24495-1 (Plain Language)**.
> Every entry must be:
> 1. **Relevant:** Focus only on facts, decisions, and next actions that help move the project forward.
> 2. **Findable:** Use dated headings, short sections, and bullet lists.
> 3. **Understandable:** Use plain English, short sentences, active voice, and explain technical terms.
> 4. **Usable:** State clearly what changed and what happens next.

---

## Project Goal (Always Visible)

Build a **human-in-the-loop Video DJ (VJ)** program for Windows using a MilkDrop-compatible visual engine.

- **Core feel:** Play visuals live with a **keyboard and mouse**, similar to DJing music in **Traktor**.
- **Future expansion:** Add **USB MIDI controllers** to control faders, knobs, and effects.
- **Target hardware:** Dell Precision 7740 laptop with an NVIDIA Quadro RTX 3000 GPU (6 GB VRAM).

---

## Entry 1 — 2026-11-22: Initial Research and Architecture Plan

### What We Did
- Researched the two starting repositories:
  - `projectM-visualizer/projectm` (`libprojectM` 4.x)
  - `milkdrop2077/MilkDrop3`
- Researched related open-source and commercial MilkDrop VJ projects: `OpenDrop-VJ`, `BeatDrop`, `Butterchurn`, and `NestDrop`.
- Checked the graphics capabilities of the Dell Precision 7740 (Quadro RTX 3000) and checked what developer tools are currently installed on Windows.
- Created the full research and concept plan document.

### Key Findings
- **`libprojectM` 4.x is the best visual engine.** It is open-source (LGPL), actively maintained, uses OpenGL, and provides a clean C API. Most importantly, we can run multiple independent MilkDrop instances (Deck A and Deck B) inside one program.
- **MilkDrop 3 is better as inspiration than as a code base.** It uses DirectX 9 and is structured as a standalone app rather than a reusable multi-deck library.
- **`OpenDrop-VJ` proves the concept works well in Rust.** It is an MIT-licensed 4-deck MilkDrop VJ app written in Rust (`egui` + `libprojectM`) with MIDI and Spout support.
- **Your laptop hardware is more than strong enough.** The Quadro RTX 3000 supports OpenGL 4.6, DirectX 12, and external 4K/60 Hz displays via HDMI 2.0, Mini DisplayPort 1.4, and Thunderbolt 3.
- **Clean Windows dev environment.** Git, CMake, Rust, and C++ compilers are not installed yet. We will install only the exact tools required once we pick a language.

### Key Design Ideas Captured
- **Two visual decks (Deck A and Deck B)** with live previews on the laptop screen and a clean full-screen output for a projector or second monitor.
- **Visual Audio EQ (Bass / Mid / Treble + Kill switches)** and a **Manual Beat Pulse (`Spacebar`)** so the user can shape how visuals react to music in real time.
- **Two live GPU effects racks** (Hue, Mirror/Kaleidoscope, Invert, Strobe, Freeze, Blackout).
- **Unified Control Bus (`0.0` to `1.0` parameters)** so keyboard/mouse controls work first and USB MIDI controllers plug in later with a simple MIDI Learn system.

### Open Decisions (Waiting on User)
1. **Language choice:** Rust, C++, or a Python prototype first?
2. **Build strategy:** Build our own focused Traktor-style app from scratch with `libprojectM`, or first inspect `OpenDrop-VJ`?
3. **Primary audio input to test first:** Windows system audio (WASAPI Loopback) or external Line-In / USB audio interface?

### Next Step
Wait for your answers to the three decisions above, then install the required tools and build **Milestone 1** (single MilkDrop deck reacting to live Windows audio at 60 FPS).

---

## Entry 2 — 2026-11-22: Verification Audit, Decisions Locked In, and Toolchain Plan

### Decisions Confirmed by User
1. **Language:** **Rust.** We are skipping a Python prototype so we do not hit garbage-collection stutters or packaging surprises late in the project. Every code module will be heavily commented and explained here in plain English. If building `libprojectM` on Windows from Rust turns out to be a major blocker, we will reconsider C++.
2. **Scratch vs. Fork:** Build our own focused app **from scratch**, while borrowing proven low-level patterns from `OpenDrop-VJ` (MIT license).
3. **Audio Source:** Build **WASAPI Loopback** first (for music playing on the laptop), and design audio capture behind a swappable `AudioSource` trait so **Line-In / USB audio interfaces** plug in cleanly next.

### Evidence-Based Findings (Verified Directly on GitHub & `crates.io`)
- **`OpenDrop-VJ` (`kushiemoon-dev/OpenDrop-VJ`):**
  - Confirmed active: 23 stars, 2 open issues, last commit pushed 2026-11-20.
  - Confirmed license: **MIT** (with optional GPL Ableton Link feature OFF by default).
  - Confirmed features in code: 4 `libprojectM` decks, MIDI (`midir`), OSC (`rosc`), Ableton Link, Spout (`spout2-rs`), and NDI (`grafton-ndi`).
  - **Why not fork it:** Although the code is clean, it is a large broadcast suite (Twitch chat, Kick chat, OBS WebSocket, cloud presets, phone remote, `ffmpeg`) and requires installing the external NewTek NDI SDK just to compile. Building from scratch gives you full understanding of every line of code.
  - **What we will borrow:** Its `vcpkg` + `bindgen` build recipe for `libprojectM` on Windows, and its OpenGL state save/restore discipline around `projectm_opengl_render_frame()`.
- **`MilkDrop 3` (`milkdrop2077/MilkDrop3`):**
  - Confirmed: `code/LICENSE.txt` is BSD 3-Clause (from BeatDrop), there is no root license file, `README.md` states some shaders are closed-source, and `milkdrop3.com` states the free build is for personal non-remunerated use while a paid PRO tier unlocks commercial/live use, MIDI, and Spout.
- **Multiple `libprojectM` 4.x Instances:**
  - Confirmed possible via shared OpenGL contexts (switching contexts per deck + saving/restoring GL state) or `projectm_opengl_render_frame_fbo` (added in `libprojectM 4.2.0`).
  - **Action:** Testing two simultaneous `libprojectM` instances will be our **very first task in Milestone 1**.
- **Rust Crates Checked (`crates.io`):**
  - Well-maintained: `wasapi` (`0.27.0`), `cpal` (`0.18.2`), `eframe` (`0.37.0`), `glow` (`0.18.0`), `midir` (`0.11.1`).
  - Caution: `spout2-rs` (`0.1.1`) is young and has no linked repository on `crates.io`; keep it isolated in Milestone 4 behind a trait.
  - Avoid: `projectm-rs` / `projectm-sys` on `crates.io` have not been updated since Dec 2024; use `bindgen` + `vcpkg` directly instead.

### Design Updates Completed in the Research Document
- Fixed keyboard conflicts: separated **Manual Beat Pulse (`Spacebar`)** from **Tap Tempo (`T`)**, added symmetric **Deck B EQ Kills (`I`/`O`/`P`)**, moved crossfader cuts to **`[` / `\` / `]`** (plus `←`/`→`), and defined a concrete **`mappings.json` schema** shared by keyboard and future MIDI.
- Explained **Visual EQ** (operates on a read-only copy of PCM audio; audience speakers are never altered) and **Manual Beat Injection** (synthesizes a damped ~70 Hz PCM pulse into `libprojectM`, plus its rolling-average and preset-dependency limits).
- Added **Preset Licensing** guidance for public performances (`presets-cream-of-the-crop` `LICENSE.md`), **Latency Targets** (35–50 ms audio-to-visual target, 70 ms ceiling), **Dell Precision 7740 Multi-Monitor / BIOS Direct Output Mode** handling, and a **Risk Register**.

### Next Step (Waiting for User Go-Ahead)
We have listed the exact Windows toolchain needed for Rust + `libprojectM` (Git, Visual Studio 2022 Build Tools with C++ workload, CMake, LLVM/Clang for `bindgen`, Rustup, and `vcpkg`). We will wait for your approval before installing anything.

---

## Entry 3 — 2026-11-22: Pre-Install Checks and Toolchain Install Log

### Pre-Install Checks Completed
- **Disk space on `C:`:** `85.93 GB` free out of `472.96 GB` total (above the 20 GB minimum).
- **Windows version:** Microsoft Windows 11 Pro `25H2` (Build `26200`, 64-bit).
- **`winget`:** Available and working (`v1.29.380`).
- **OneDrive & paths:** `Desktop` was not redirected into OneDrive, but we still chose short paths outside the user profile for builds:
  - Code repository: `C:\dev\vj\`
  - Master research & design doc: [project_research_and_design.md](project_research_and_design.md)
  - `vcpkg` root: `C:\vcpkg`
  - Continuous notes: kept at `docs/PROJECT_NOTES.md` (moved into the repository in Entry 21).
- **Document updates verified:**
  - Marked Dell Precision 7740 *"Direct Graphics Controller Direct Output Mode"* and per-port GPU wiring as **UNVERIFIED** (only **Video → Switchable Graphics** is verified in official Precision 7740 docs). No BIOS changes requested.
  - Added WASAPI loopback device selection and monitoring behavior (speakers, USB DJ interface Master vs. Cue, ASIO exclusive mode, and external mixer) to `AudioSource`.
  - Cited `src/libprojectM/Audio/Loudness.cpp` and `Loudness.hpp` for `libprojectM`'s short-term and long-term exponential moving average beat detection.

### Tools Installed (Step-by-Step Log)

| Step | Tool | Version | Path | Result |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Git for Windows (`Git.Git`) | `git version 2.56.1.windows.1` | `C:\Program Files\Git\cmd\git.exe` | **Success** (requested UAC approval; verified with `git --version`). |
| 2 | Visual Studio 2022 Build Tools (`Microsoft.VisualStudio.2022.BuildTools`, C++ workload + Windows SDK `10.0.26100.0`) | VS `17.14.45` / `cl.exe` `19.44.35230` (x64) | `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe` | **Success** (verified via `vswhere`, `cl.exe`, and Windows Kits `10.0.26100.0`). |
| 3 | CMake (`Kitware.CMake`) | `cmake version 4.4.4` | `C:\Program Files\CMake\bin\cmake.exe` | **Success** (added to Machine `PATH`; verified with `cmake --version`). |
| 4 | LLVM / Clang (`LLVM.LLVM`) + `LIBCLANG_PATH` | `clang version 23.1.6` (`x86_64-pc-windows-msvc`) | `C:\Program Files\LLVM\bin\clang.exe` (`libclang.dll` verified at `C:\Program Files\LLVM\bin\libclang.dll`) | **Success** (MSI did not add `LLVM\bin` to `PATH`, so we added it to User `PATH` and set User env `LIBCLANG_PATH=C:\Program Files\LLVM\bin`). |
| 5 | Rust (`Rustlang.Rustup`) | `rustc 1.100.0` / `cargo 1.100.0` (`stable-x86_64-pc-windows-msvc`) | `%USERPROFILE%\.cargo\bin\rustc.exe` | **Success** (added to User `PATH`; verified with `rustc --version`, `cargo --version`, and `rustup show`). |
| 6 | `vcpkg` | `2026-10-29-139f2e53438b1529e178f6295bc563f4e0de734f` | `C:\vcpkg\vcpkg.exe` | **Success** (set User env `VCPKG_ROOT=C:\vcpkg` and added `C:\vcpkg` to User `PATH`). `vcpkg search projectm` returned **`projectm 4.1.8`** (older than 4.2.0); paused before building to get user's decision. |

### `libprojectM` Version Decision (Option A)
- **Decision:** Build the official **`projectm 4.1.8`** port from `vcpkg` using **manifest mode** (`C:\dev\vj\vcpkg.json` with a pinned `builtin-baseline`) and the dynamic **`x64-windows`** triplet.
- **Reason:** As of **2026-11-22**, `v4.1.8` is the latest official stable release of `libprojectM`; `projectm_opengl_render_frame_fbo` exists only on the unreleased `master` branch. **Pattern 1** (one shared OpenGL context per deck using `projectm_opengl_render_frame`) is already proven on `4.1.x` by `OpenDrop-VJ`. We will test Pattern 1 first in the two-instance spike and only reconsider building from `master` (Option B) if Pattern 1 hits unfixable visual bleed or GL state problems.
- **Master document updated:** Corrected Section 2.1, the Risk Register, and Milestone 1 in [docs/project_research_and_design.md](project_research_and_design.md).

---

## Entry 4 — 2026-11-22: `vcpkg` Manifest Build (`projectm 4.1.8`) and First Rust Link Check

### Plain-Language Concepts Introduced Today
- **Manifest (`vcpkg.json`):** A small file inside `C:\dev\vj\` listing the C/C++ libraries this project needs (`projectm`). Instead of installing libraries globally for the whole computer, `vcpkg` installs them privately inside `C:\dev\vj\vcpkg_installed\`.
- **Baseline (`builtin-baseline`):** A specific Git commit ID of `C:\vcpkg` (`93ad765c7b66ab9ce97469ec23a90b15c3a14ee5`) written into `vcpkg.json`. It locks the exact versions of `projectm` and its dependencies so another machine (or a rebuild months later) gets the exact same versions.

### `vcpkg` Build Summary (`projectm:x64-windows@4.1.8`)
- **Command run (from normal PowerShell in `C:\dev\vj\` — no Visual Studio Developer Prompt needed):**
  `C:\vcpkg\vcpkg.exe install --triplet=x64-windows`
- **Compiler detected automatically by `vcpkg`:** `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe`
- **Total elapsed time:** `188.4 seconds` (~3 minutes).
- **All 9 packages installed:** `egl-registry@2026-11-06`, `glew@2.3.1#1`, `glm@1.0.3`, `opengl@2022-12-04#3`, `opengl-registry@2026-08-03`, `projectm-eval@1.0.8`, `vcpkg-cmake@2026-11-09`, `vcpkg-cmake-config@2026-07-21`, and **`projectm@4.1.8`**.
- **Output paths:**
  - **DLLs:** `C:\dev\vj\vcpkg_installed\x64-windows\bin\projectM-4.dll` (`772,608` bytes), `glew32.dll` (`504,832` bytes), `projectM-4-playlist.dll` (`77,312` bytes).
  - **Import library:** `C:\dev\vj\vcpkg_installed\x64-windows\lib\projectM-4.lib` (`16,942` bytes).
  - **Headers:** `C:\dev\vj\vcpkg_installed\x64-windows\include\projectM-4\projectM.h` (plus `core.h`, `memory.h`, `version.h`, etc.).
- **Verified C API functions in headers (`core.h` and `memory.h`):**
  - `projectm_get_version_string()` (caller must free result with `projectm_free_string()`).
  - `projectm_get_version_components(int* major, int* minor, int* patch)`.

### Minimal Rust Project (`C:\dev\vj\`) and Exact Error Encountered
- **Files created:**
  - `Cargo.toml`: Declares package `milkdrop-vj` and build dependency `bindgen = "0.73.2"`.
  - `build.rs`: Tells Rust to link `projectM-4.lib`, generates Rust bindings from `projectM-4/projectM.h`, and copies runtime DLLs next to the `.exe`.
  - `src/main.rs`: Calls `projectm_get_version_string()` (freeing it with `projectm_free_string()`) and `projectm_get_version_components()`. No OpenGL context or window yet.
- **Compile & link result:** **Succeeded** in `29.09s` (`target\debug\milkdrop-vj.exe` built cleanly with `bindgen` + `libclang` + `projectM-4.lib`).
- **Runtime result (initial run):** Failed with exit code `0xc0000135` (`STATUS_DLL_NOT_FOUND`).
- **Confirmed cause (with `OUT_DIR` evidence):** Printing `OUT_DIR` from `build.rs` showed:
  - Debug: `C:\dev\vj\target\debug\build\milkdrop-vj/d1595610e2cd8072\out`
  - Release: `C:\dev\vj\target\release\build\milkdrop-vj/bfa231643f5dfde6\out`
  - This matches Cargo's new build-directory layout (`target/<profile>/build/<pkg>/<hash>/out`), which is 4 levels below `target/<profile>` instead of the older 3-level layout (`<pkg>-<hash>/out`). Walking 3 parents up (`.ancestors().nth(3)`) silently copied the DLLs into `target\debug\build\` instead of `target\debug\`.
- **Verified DLL dependencies (`dumpbin /dependents`):**
  - `projectM-4.dll` depends only on **`glew32.dll`** plus standard Windows / MSVC runtime DLLs (`OPENGL32.dll`, `MSVCP140.dll`, `VCRUNTIME140.dll`, `KERNEL32.dll`, CRT DLLs).
  - `glew32.dll` depends only on system DLLs (`OPENGL32.dll`, `VCRUNTIME140.dll`, `KERNEL32.dll`).
  - `projectM-4-playlist.dll` is **not** needed because we do not link or call the playlist library.
- **Fix applied and verified:**
  - Updated `build.rs` to walk up `OUT_DIR` until it finds the `"build"` directory, take its parent, and panic with a clear error if that parent's name does not match Cargo's `PROFILE` (`debug` or `release`).
  - Restricted `build.rs` to copy only `projectM-4.dll` and `glew32.dll` (leaving out `projectM-4-playlist.dll`).
  - Deleted the 3 misplaced DLLs from `target\debug\build\`.
  - **Debug (`cargo run`) passed (exit code 0):** printed `4.1.8` and `major=4, minor=1, patch=8`; `target\debug\` contains `milkdrop-vj.exe`, `projectM-4.dll`, and `glew32.dll`.
  - **Release (`cargo build --release` + `target\release\milkdrop-vj.exe`) passed (exit code 0):** printed `4.1.8` and `major=4, minor=1, patch=8`; `target\release\` contains `milkdrop-vj.exe`, `projectM-4.dll`, and `glew32.dll`.
- **Lesson learned:** Never locate Cargo output folders by counting a fixed number of parent directories. Always match directory names (such as `"build"` + `PROFILE`) and fail loudly if the layout is unexpected.
- **Note for future tests and examples (not built yet):** `cargo test` runs from `target\debug\deps\` and `cargo run --example` runs from `target\debug\examples\`. Windows will **not** automatically find DLLs sitting in `target\debug\` from those subfolders. When we start writing tests or examples, we can either add `cargo:rustc-link-search=native=<vcpkg_bin>` (which Cargo adds to `PATH` during `cargo test`/`cargo run`) or copy the two DLLs into `deps\` and `examples\` as well.
- **Plain-language summary of `unsafe` blocks in `src/main.rs`:**
  - Rust normally guarantees memory safety at compile time, but it cannot inspect compiled C/C++ code inside a `.dll`. Any call across the C boundary (FFI) must sit inside an `unsafe` block to tell Rust *"I checked the C library's rules myself."*
  - Block 1 (`get_projectm_version_string`): Calls `projectm_get_version_string()`, checks the returned pointer is not null, copies the text into a safe Rust `String`, and immediately calls `projectm_free_string()` so `projectM-4.dll` frees its own memory.
  - Block 2 (`get_projectm_version_components`): Passes mutable pointers to three local `c_int` variables (`major`, `minor`, `patch`) so `projectm_get_version_components()` can write the three version numbers into them.
- **First Git commit (`0636e8c`):** Committed `.gitignore`, `Cargo.toml`, `Cargo.lock`, `vcpkg.json`, `build.rs`, `src/main.rs`, and `docs/project_research_and_design.md` in `C:\dev\vj\`. Verified `target/` and `vcpkg_installed/` are ignored (`git status --ignored`).

### Next Step (Waiting on User)
Toolchain and `libprojectM 4.1.8` runtime linking are verified in both Debug and Release modes. Waiting for your go-ahead before starting the **Milestone 1 two-instance OpenGL spike** (Pattern 1: one shared OpenGL context per deck).

---

## Entry 5 — 2026-11-22: Two-Instance Spike (Stage 1 Passed, Stage 2 Ready to Watch)

### Stage 1 — Window and OpenGL 3.3 Core Context (Passed)
- **Crate choice:** **`winit 0.30.13` + `glutin 0.32.3` + `glutin-winit 0.5.0` + `glow 0.17.0`**.
  - **Why:** Unlike `eframe` (which hides `glutin` handles), `winit` + `glutin` gives us direct shared OpenGL context creation (`with_sharing`) for Pattern 1 and multi-window support for Milestone 2's projector window, while matching the exact crate versions required by `egui-winit 0.37` and `egui_glow 0.37`.
- **OpenGL profile & loading:** Requested OpenGL 3.3 Core Profile; loaded modern OpenGL functions at runtime via `glow` + `glutin::display::GlDisplay::get_proc_address` (`wglGetProcAddress` on Windows).
- **Verified GPU & log results (`logs/gl_errors.log`):**
  - `GL_VENDOR: NVIDIA Corporation`
  - `GL_RENDERER: Quadro RTX 3000/PCIe/SSE2`
  - `GL_VERSION: 3.3.0 NVIDIA 596.58`
  - **User desktop verification:** Closed cleanly after `222 frames` in `4.01s`, **`Total GL errors: 0`**, smooth pulsing colors confirmed on screen.
- **What we learned:**
  - GUI windows started inside the agent's background tool shell do not surface on the user's desktop. Running `.\target\debug\milkdrop-vj.exe` from the user's own PowerShell window shows the window directly.
  - NVIDIA puts `"NVIDIA Corporation"` in `GL_VENDOR` and `"Quadro RTX 3000/PCIe/SSE2"` in `GL_RENDERER`.
- **Git commit:** `7475abe`.

### Stage 2 — Safe `Deck` Wrapper, Generated Test Audio, and 10 Official Presets (Built, Ready to Run)
- **Plain-language Rust concepts added:**
  - **Ownership of a C handle (`struct Deck` in `src/deck.rs`):** In C, `projectm_create()` returns a raw pointer (`projectm_handle`). Wrapping that pointer privately inside `Deck` ensures only one part of our program owns it—preventing memory leaks or double-free crashes. All `unsafe` `libprojectM` calls live inside `src/deck.rs`.
  - **`Drop` trait:** Like Python's `__del__`, except deterministic: Rust automatically calls `Deck::drop()` at the exact point `Deck` goes out of scope. Our `Drop` unregisters the error callback and calls `projectm_destroy()`. Inside `Stage2State`, we declare `deck` *before* `gl_context` because Rust drops struct fields top-to-bottom—so `projectm_destroy()` always runs while the OpenGL context is still alive.
  - **`Box<RefCell<Option<String>>>`:** Keeps the preset-error slot at a fixed memory address on the heap so `libprojectM`'s C error callback pointer stays valid even if `Deck` moves.
- **Test audio (`src/test_audio.rs`):** Deterministic 48 kHz stereo generator combining a 200–2,000 Hz sine sweep, a 65 Hz 120 BPM bass pulse, and subtle white noise (plus a `Spacebar` silence toggle). No WASAPI yet.
- **Presets (`C:\dev\vj\presets\`, ignored by Git):** Downloaded 10 diverse `.milk` presets (one each from `Fractal`, `Geometric`, `Hypnotic`, `Particles`, `Supernova`, `Waveform`, `Sparkle`, `Reaction`, `Drawing`, and `Dancer`) from the official [`projectM-visualizer/presets-cream-of-the-crop`](https://github.com/projectM-visualizer/presets-cream-of-the-crop) repository.
  - **License note:** Per `presets-cream-of-the-crop/LICENSE.md`, classic community MilkDrop presets were shared without formal licenses; original authors theoretically hold copyright, and `projectM` treats them as effectively public domain for visualization playback (removing any preset on author request). Do not resell the preset pack; keep a separate explicitly licensed folder for commercial broadcast work.
- **Git commit:** `67a406b` (zero compiler warnings).
- **Next step:** User runs Stage 2 in PowerShell (`cd C:\dev\vj; .\target\debug\milkdrop-vj.exe`), tests preset switching and audio/silence, and reports what appeared on screen before we build Stage 3 (two side-by-side instances).

#### Stage 2 Crash Found and Fixed (`fc6b67e`)
- **What happened on first run:** A blank white window appeared, arrow keys did nothing, and the program exited with **`0xC0000005` (`STATUS_ACCESS_VIOLATION`)** at fault offset **`0x0000000000000000`** (confirmed in Windows Application Event Log) right before `projectm_create()` finished.
- **Exact root cause (verified in `libprojectM 4.1.8` source code):**
  - `src/libprojectM/projectM-opengl.h` compiles `libprojectM`'s Windows OpenGL calls against `glew32.dll`, and **`libprojectM` never calls `glewInit()` itself**.
  - `projectM`'s own test app (`src/sdl-test-ui/setup.cpp`, line 178) explicitly calls `glewInit()` under `#if defined(_WIN32)` before calling `projectm_create()`.
  - Without `glewInit()`, every OpenGL function pointer inside `glew32.dll` stays null (`0x0`), so the first GL call inside `projectm_create()` jumps to address `0x0` and crashes.
- **Fix applied:** Linked `glew32.lib` in `build.rs`, added a safe `init_gl_loader_for_projectm()` wrapper calling `glewInit()` in `src/deck.rs` (keeping all `unsafe` FFI inside `deck.rs`), and called it once on the active OpenGL context before `Deck::new()`.
- **Lesson learned:** On Windows, `glow` loads OpenGL function pointers only for our Rust code—we must also call `glewInit()` once for `projectM-4.dll` before creating any `Deck`.

#### Stage 2 Visual Verification (Passed)
- User ran `.\target\debug\milkdrop-vj.exe` after the `glewInit()` fix and confirmed live MilkDrop visuals worked smoothly.
- `logs/gl_errors.log` confirmed **`Total GL errors: 0`** across preset switching (`01_Fractal` → `02_Geometric`) and audio/silence toggling on the Quadro RTX 3000.

### Stage 3 — Two Independent `libprojectM` Decks Side by Side at 1080p × 2 (Built, Ready to Test)
- **Pattern 1 architecture (`src/render_deck.rs`, `src/gl_state.rs`, `src/compositor.rs`, `src/metrics.rs`):**
  - Deck A and Deck B each own an independent **OpenGL 3.3 Core context** sharing textures (`.with_sharing(&main_context)`) with the main window context, an off-screen **1920×1080 WGL pbuffer surface**, a shared **1920×1080 `GL_TEXTURE_2D`**, and an independent `Deck` (`libprojectM 4.1.8`).
  - Around every `projectm_opengl_render_frame()` call, `GlStateSnapshot::save` / `restore` preserves OpenGL state, and `reset_read_to_default_fbo` resets `READ_FRAMEBUFFER` to FBO 0 before `glCopyTexSubImage2D`.
  - **Single-threaded rendering:** All three contexts (Deck A, Deck B, main window) run sequentially on the main thread because OpenGL contexts are thread-local state machines and `libprojectM` / `glew32.dll` are not safe for concurrent cross-thread calls.
- **`cargo test` DLL lookup verified (not assumed):** Added `cargo:rustc-link-search=native=<vcpkg_bin>` in `build.rs` and added unit test `deck::tests::runtime_version_is_4_1_8`. Running `cargo test` passed (`1 passed; 0 failed`), proving Cargo adds `vcpkg_installed\x64-windows\bin` to `PATH` for test binaries automatically.
- **Bad preset test file:** Created `C:\dev\vj\presets\_bad_corrupt_test.milk` (excluded from Git via `/presets`) containing deliberately broken syntax for Test 3.
- **Git commit:** Committed Stage 3 release build (zero warnings); ready for user interactive verification and 10-minute stability soak (`--soak-minutes 10`).

#### Stage 3 WGL Pbuffer Error Found and Fixed
- **Error hit on first Stage 3 run:** `Failed to create 1920x1080 pbuffer: [ffffffffc0070591] OS Error -1073281647` (`0xC0070591`, Win32 error `0x0591 = 1425 = ERROR_DC_NOT_FOUND`).
- **Exact root cause (verified in `glutin-0.32.3/src/api/wgl/config.rs`, lines 34–38):** When `ConfigTemplateBuilder` has no `.compatible_with_native_window(raw_window_handle)`, `glutin` calls `GetDC(0)` (the desktop screen DC) instead of our real OpenGL window's DC, causing NVIDIA's `wglCreatePbufferARB` to reject the DC handle.
- **Fix applied:** Added `.compatible_with_native_window(raw_window_handle)` to `pbuffer_template` in `src/main.rs` and rebuilt `--release`.

#### Stage 3 Interactive Run Results (149.60s / 8,596 Frames)
- **GPU confirmed:** `NVIDIA Corporation` / `Quadro RTX 3000/PCIe/SSE2` / `OpenGL 3.3.0 NVIDIA 596.58`.
- **Total GL errors:** **`0`** across all `8,596 frames`.
- **PNG captures verified (`C:\dev\vj\docs\spike\`):**
  - `deck_a.png` (`2.49 MB`, `1920×1080`): `02_Geometric_Martin - underwater cathedral` — crisp, zero artifacts.
  - `deck_b.png` (`1.96 MB`, `1920×1080`): `06_Waveform_Jc - Flow with the Go` — crisp, zero visual bleed from Deck A.
- **Test-by-test status:**
  1. **Independence (`1` / `2` keys):** Passed — Deck A reacted while Deck B stayed silent; user confirmed visually.
  2. **No bleed / Swap (`S` key):** Passed — 5 live preset swaps between Deck A and Deck B with zero bleed and 0 GL errors.
  3. **Bad preset (`E` key) — PARTLY VERIFIED:** No crash confirmed (triggered 8 times, 0 GL errors, Deck B kept running at 60 FPS). However, `on_preset_switch_failed` has **not yet been seen to fire** because `libprojectM`'s parser accepted the first test file. Next diagnostic run adds missing-file, empty-file, and broken `shader_body` tests.
  4. **Frame time & FPS (`1920×1080` per deck) — PARTLY PASSED:**
     - Overall run: `8,596 frames` in `149.60s` (`avg 57.46 FPS`); steady **`60.0 FPS`** on presets `01`–`06` and `10`.
     - **Important observation 1 (VSync wait in timer):** Raw timers showed `Deck A avg 13.45 ms (max 73.84 ms)` vs `Deck B avg 2.69 ms (max 32.64 ms)`, `Total avg 16.56 ms (max 76.69 ms)`. Deck A's timer absorbed ~11 ms of idle VSync wait from the previous frame's `swap_buffers`. Actual per-deck work was ~2–3 ms on normal presets.
     - **Important observation 2 (Heavy presets):** Switching Deck A to `08_Reaction` and `09_Drawing` dropped FPS to `42–51 FPS` at `1080p × 2` (`25.5 FPS` briefly during shader compilation), then recovered immediately to `60.0 FPS` on `10_Dancer` and `01_Fractal`. This is **not** a spike failure; it is recorded as a **Milestone 2 requirement**: selectable deck resolution (e.g., `1920×1080` or `1280×720`) and a live FPS warning.
  5. **Memory (2.5-minute run):** Start `WorkingSet=72.8 MiB / PrivateCommit=261.7 MiB` → End `WorkingSet=167.1 MiB / PrivateCommit=388.4 MiB` (jumped to ~167 MiB when cycling through all 10 presets and capturing two 1080p PNGs, then stayed flat around `165–167 MiB`). **Full 10-minute active stability soak still pending.**

#### Spike Pass Criteria Status (Honest Summary)
- **Passed:** Two independent decks, no visual bleed, `0` GL errors, NVIDIA Quadro RTX 3000 active, bad preset does not crash.
- **Partly passed:** `60 FPS` at `1080p` per deck (holds on normal presets; heavy presets `08`/`09` dip below 60 FPS → Milestone 2 selectable deck resolution + FPS warning).
- **Still pending before closing spike:** Explicit bad-preset error callback verification, heavy-preset `1080p` vs. `720p` steady-state test, 10-preset load-time benchmark, and 10-minute active soak with `nvidia-smi` telemetry.

---

## Entry 6 — 2026-11-22: Complete Stage 3 Diagnostic Runs & 10-Minute Active Stability Soak

> **Note:** All performance, frame-time, and thermal numbers recorded on this Dell Precision 7740 laptop are **provisional, laptop-limited** (see *Retest on Better Hardware* below).

### Test Environment Settings Recorded
- **Power:** Dell Precision 7740 plugged into **mains power**, Windows power mode set to **Best performance**.
- **Thermal behavior observed by user:** Fans reached max speed (`3,700 RPM`); during Run 3A GPU temp was `~74°C` (unidentified sensor `temp0` `~80°C`), and during the 10-minute active soak (Run 4) GPU reached `80°C` (`nvidia-smi`) and unidentified sensor `temp0` reached `92°C`. *(Checked Windows WMI `Win32_PerfFormattedData_Counters_ThermalZoneInformation`, which returned only generic `\_TZ.THM`; therefore `temp0` is kept labeled as **unidentified sensor** until verified with a tool that names it.)*

### Run 1 — Bad-Preset Test Cases (`logs/test_bad_presets.log`, 15.09s, `0` GL errors)
| Case Tested on Deck A | `on_preset_switch_failed` Fired? | Error Text Logged | Deck A Visual Behavior | Deck B Live FPS |
| :--- | :---: | :--- | :--- | :---: |
| **Baseline (valid preset 01)** | — | — | Normal (`luma 145.2/255`) | `61.1 FPS` |
| **1. Missing file (`_does_not_exist.milk`)** | **YES** | `Failed to load preset ...: Unknown exception` | Previous preset stayed on (`luma 146.4/255`) | `60.3 FPS` |
| **2. Empty 0-byte file (`_bad_empty_test.milk`)** | **YES** | `Failed to load preset ...: Unknown exception` | Previous preset stayed on (`luma 142.3/255`) | `60.2 FPS` |
| **3. Broken `shader_body` (`_bad_shader_test.milk`)** | **NO** | `<none>` | **Went black/blank (`luma 0.0/255`)** — no crash | `59.7 FPS` |

- **Milestone 2 UI takeaway:** File/parse failures keep the previous preset safely and fire our error callback, but a broken `shader_body` fails silently to a black deck. Milestone 2 should show a **blank/black-deck warning indicator** (and optionally a preset library scanner) so broken presets are caught off-air.

### Run 2 — 10-Preset Load-Time Benchmark (`logs/test_preset_loads.log`, 0.58s, `0` GL errors)
Measured at `1920×1080` on Deck A (cold load vs. warm reload using NVIDIA's driver shader cache):

| # | Preset | Cold Load | Cold 1st Frame | Warm Load | Warm 1st Frame |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | `01_Fractal` | `24.51 ms` | `5.18 ms` | `8.70 ms` | `4.75 ms` |
| 2 | `02_Geometric` | `10.75 ms` | `5.11 ms` | `10.63 ms` | `5.63 ms` |
| 3 | `03_Hypnotic` | `10.97 ms` | `7.98 ms` | `9.43 ms` | `5.81 ms` |
| 4 | `04_Particles` | `18.84 ms` | `8.38 ms` | `9.75 ms` | `8.96 ms` |
| 5 | `05_Supernova` | `9.59 ms` | `6.33 ms` | `7.52 ms` | `4.87 ms` |
| 6 | `06_Waveform` | `10.98 ms` | `6.37 ms` | `11.04 ms` | `7.75 ms` |
| 7 | `07_Sparkle` | `9.92 ms` | **`26.98 ms`** | `9.48 ms` | **`24.80 ms`** |
| 8 | `08_Reaction` | `12.79 ms` | **`29.22 ms`** | `11.01 ms` | **`25.66 ms`** |
| 9 | `09_Drawing` | `15.35 ms` | `6.47 ms` | `14.79 ms` | `6.10 ms` |
| 10 | `10_Dancer` | `7.07 ms` | `6.71 ms` | `7.49 ms` | `6.37 ms` |

- **Takeaway & caveats:** Most presets loaded in `7–15 ms` and rendered in `5–9 ms`; `07_Sparkle` and `08_Reaction` exceeded `16.67 ms`.
  - **Cache caveat:** Pass 1 ("Cold Load") was **not a true cold start**, because NVIDIA's on-disk shader cache was already warmed by earlier Stage 2 and Stage 3 runs.
  - **Reconciling `7–25 ms` loads vs. `73–76 ms` / `111.74 ms` worst frames:** In interactive `stage3_spike.log`, `73–76 ms` occurred during rapid back-to-back manual preset switches while `08_Reaction` was active (`load_preset` + shader setup + `~25–29 ms` heavy frame + VSync in the same frame window). In `test_soak_1920x1080.log`, we only logged 30-second summary lines rather than the exact frame time right after each of the 59 switches, so per-switch worst times cannot be reconstructed from that log.
  - **Static `shapecode_*_num_inst` check across all 10 presets:** Top 3 by `num_inst` sum (`08_Reaction` = `3,584`, `07_Sparkle` = `2,451`, `04_Particles` = `365`) match the Top 3 slowest `Warm1stFrMs` (`25.66 ms`, `24.80 ms`, `8.96 ms`). Among lighter presets (`4.75–7.75 ms`), `02_Geometric` (`81` total, only 1 shape enabled) ranked faster than `06_Waveform` (`4`), showing that summing **enabled** shapes only will be cleaner once Runs 3C–3E confirm the cause.

### Run 3A — Heavy Presets (`08_Reaction` + `09_Drawing`) at `1920×1080` With `--measure-gpu` (`logs/test_heavy_1920x1080.log`)
- **Warmup (first 5.01s):** `199 frames`, `avg 39.7 FPS`, worst frame delta `38.31 ms`.
- **Steady State (120.01s, `4,634 frames`):**
  - **Deck A (`08_Reaction`):** **`avg 22.84 ms` | `worst 34.69 ms`** — genuinely slow in steady state at 1080p!
  - **Deck B (`09_Drawing`):** **`avg 2.16 ms` | `worst 10.62 ms`** — fast!
  - **Total work (`A + B + Composite`):** `avg 25.31 ms` | `worst 37.53 ms` → steady **`38.61 FPS`** (`1s buckets: min 34.5 / avg 38.6 / max 40.2`, `4,634` frames `< 55 FPS`, **`0` GL errors**).
- **Run 3B — Heavy Presets (`08_Reaction` + `09_Drawing`) at `1280×720` on Balanced Power Mode (`logs/test_heavy_1280x720.log`, `0` GL errors) — COMPARISON WITH RUN 3A MARKED INVALID:**
  - Warmup (`5.02s`): `179 frames`, `avg 35.7 FPS`, worst frame delta `53.86 ms`.
  - Steady State (`120.02s`, `3,603 frames`): Deck A (`08_Reaction`) `avg 28.20 ms` (worst `121.30 ms`), Deck B (`09_Drawing`) `avg 2.82 ms` (worst `38.19 ms`), Total `avg 31.70 ms` → steady `30.02 FPS` (`1s buckets: min 22.7 / avg 30.0 / max 36.0`). PrivateCommit dropped from `314.8 MiB` (`1080p`) to `234.1 MiB` (`720p`); fans stayed at max speed.
  - **Why Run 3A vs. Run 3B is INVALID as proof:** Two variables changed at once—resolution (`1080p` → `720p`) **and** Windows power mode (`Best performance` → `Balanced`). Therefore, the difference could be caused by power mode, resolution, or both.
  - **Current hypothesis (likely CPU-bound, being tested):** High `shapecode_*_num_inst` counts (`08_Reaction` = `3,584`, `07_Sparkle` = `2,451`, `09_Drawing` = `4`) are a plausible cause—either from shape-equation math in `projectM-eval`, CPU time submitting thousands of draw calls to the OpenGL driver, or both. We are **testing this directly** with controlled Best-Performance runs (**Run 3C** at `1280×720`, **Run 3D** at `1920×1080` with `08_Reaction` copy `num_inst=1`, optional **Run 3E** `num_inst=64`) using split `cpu_submit_ms` (before `glFinish`) vs. `gpu_wait_ms` (inside `glFinish`).

### Run 4 — 10-Minute Active Stability Soak (`logs/test_soak_1920x1080.log`, `600.01s`)
- **Workload:** `34,587 frames`, **`59` live preset switches** (every 10 seconds alternating Deck A / Deck B across all 10 presets including `08_Reaction`, `09_Drawing`, and 9 injections of `_bad_shader_test.milk`).
- **OpenGL Errors:** **`0`** (zero errors across 10 minutes!).
- **Memory Stability (Zero Leak):**
  - Start (cold): `WorkingSet = 72.9 MiB`, `PrivateCommit = 262.4 MiB`, `VRAM = 1,145 MiB`.
  - Minute 1.5 (`90s`, after loading all presets): `WorkingSet = 116.9 MiB`, `PrivateCommit = 349.0 MiB`, `VRAM = 1,217 MiB`.
  - Minute 10.0 (`600s` end): **`WorkingSet = 116.7 MiB`, `PrivateCommit = 347.7 MiB`, `VRAM = 1,193 MiB`**.
  - **Net drift over 8.5 minutes of active switching:** `-0.2 MiB` WorkingSet / `-1.3 MiB` PrivateCommit → **no memory leak**.
- **FPS & Slow-Frame Breakdown:**
  - Overall 10-minute average: **`57.64 FPS`** (`1s buckets: min 44.7 / avg 57.6 / max 61.3`).
  - Total frames `< 55 FPS`: **`5,970`** out of `34,587` (`~5,000` occurred during the 5 intervals when `08_Reaction` was loaded at `1080p`, where FPS was `45–52 FPS`; normal presets held a rock-solid `59.9–60.1 FPS`).
- **GPU Clock & Thermal Check (`nvidia-smi`):**
  - GPU temp rose from `66°C` to `80°C` peak; unidentified sensor `temp0` reached `92°C` (user observation).
  - GPU graphics clock ran at `945–1,035 MHz` on light presets and boosted cleanly to **`1,395 MHz`** every single time heavy presets ran (including at `570s` / `80°C`) — **no GPU clock throttling observed**.
  - **Gig heat note:** Running two `1080p` decks continuously pushes fans to max (`3,700 RPM`) and unidentified sensor `temp0` to `92°C`. Run 3C (`1280×720` on Best Performance) will test whether lower resolution reduces load/heat cleanly.

### Final Verdict on the Two-Instance Spike
**PASSED (with Milestone 2 design requirements clearly defined).** Pattern 1 on official `libprojectM 4.1.8` is proven stable, leak-free, zero-GL-error, and ready to build on.

### Controlled Follow-Up Runs 3C, 3D, 3E (All Mains Power + Best Performance, `0` GL Errors)

| Run | Deck A Preset (`num_inst` Total) | Deck Size | Steady FPS (120s) | Deck A Total | Deck A `cpu_submit` | Deck A `gpu_wait` | Deck B (`09_Drawing`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **3A** *(baseline)* | `08_Reaction` (`3,584`) | `1920×1080` | `38.61 FPS` | `22.84 ms` | *(unsplit)* | *(unsplit)* | `2.16 ms` |
| **3C** | `08_Reaction` (`3,584`) | `1280×720` | `40.03 FPS` | `22.35 ms` | **`10.25 ms`** | **`12.11 ms`** | `1.71 ms` (`0.80` + `0.91`) |
| **3D** | `_test_08_inst1` (`4`) | `1920×1080` | **`60.00 FPS`** | **`2.64 ms`** | **`1.43 ms`** | **`1.20 ms`** | `2.16 ms` (`0.74` + `1.42`) |
| **3E** | `_test_08_inst64` (`256`) | `1920×1080` | **`59.99 FPS`** | **`5.32 ms`** | **`2.45 ms`** | **`2.87 ms`** | `2.22 ms` (`0.81` + `1.41`) |

- **Thermals observed by user across Runs 3C–3E (plugged in, Best Performance):** GPU maxed at `~80°C`, unidentified sensor `temp0` topped out at `90–91°C`.
- **Verified conclusions (backed by controlled data):**
  1. **Instance count (`shapecode_*_num_inst`) is proven as the cause:** Holding `1920×1080` and all shaders fixed, changing only `num_inst` from `3,584` → `256` → `4` dropped Deck A's render time from **`22.84 ms` → `5.32 ms` → `2.64 ms`** (`38.6 FPS` → **`60.0 FPS`**).
  2. **Resolution barely affects `08_Reaction`:** Comparing `3A` (`1080p`, `22.84 ms`) vs. `3C` (`720p`, `22.35 ms`) on identical power settings saved only **`0.49 ms`** (~2%).
  3. **Cost is split roughly 50/50 between CPU and GPU — NOT purely CPU-bound:** Across all three split-timed runs (`3C`, `3D`, `3E`), `cpu_submit` (~46%) and `gpu_wait` (~54%) scaled together as `num_inst` grew (`1.43/1.20 ms` → `2.45/2.87 ms` → `10.25/12.11 ms`).
  4. **Static badge validated:** Summing `shapecode_*_num_inst` (ideally for *enabled* shapes) accurately flags the heavy presets (`08_Reaction`, `07_Sparkle`) before they go on-air in Milestone 2.

---

## Entry 7 — 2026-11-22: Milestone 1 Part 2 — Stage A (`AudioSource` + WASAPI Loopback Console Tool)

### Crate Choice: `wasapi 0.27.0` vs. `cpal 0.18.2` (Verified on `crates.io` & GitHub)
- **`wasapi` (`v0.27.0`, updated 2026-11-06, 569k downloads) — CHOSEN:**
  - Verified directly in `HEnquist/wasapi-rs` (`examples/record.rs`, `examples/devices.rs`): supports loopback capture natively on any Windows `Direction::Render` output device by initializing `IAudioClient` with `Direction::Capture`.
  - Gives direct control over: (1) event wait timeouts (`wait_for_event(20)`) so Windows loopback silence never blocks forever; (2) exact native mix format inspection (`get_mixformat()`) before our own stereo `f32` converter & multi-channel downmixer; (3) clean detection of device unplug / invalidation errors without panics; and (4) the exact same crate supports `Direction::Capture` for Line-In / USB inputs later.
- **`cpal` (`v0.18.2`, updated 2026-08-16, 30M downloads) — Not chosen:** Cross-platform and supports Windows loopback via `build_input_stream` on output devices, but hides WASAPI's event timeouts and Windows-specific device-loss error handling behind generic callbacks.

### What Was Built (Commit `e4c3907`, Zero Warnings, 3/3 Unit Tests Passed)
- **Shared library (`src/lib.rs`):** Exposes `audio`, `deck`, and `test_audio` so both `milkdrop-vj.exe` and the standalone console tool `audio_test.exe` share tested code.
- **Swappable `AudioSource` trait (`src/audio/mod.rs`):** Defines `list_devices()`, `select_device(id)`, `start()`, `stop()`, and `read_pcm_stereo()`. Includes unit-tested conversion from native `Float32`, `Int16`, `Int24`, and `Int32` (1, 2, or >2 channels downmixed cleanly to stereo `f32` without clipping).
- **`WasapiLoopbackSource` (`src/audio/wasapi_loopback.rs`):** Enumerates active Windows output endpoints, opens native mix format (44.1 kHz / 48 kHz / multi-channel), waits at most 20 ms per read so silence never blocks (injecting zeroed silence frames), and handles device loss cleanly without crashing.
- **`TestAudioSource` (`src/audio/test_source.rs`):** Wraps our existing `TestAudioGenerator` inside the exact same `AudioSource` trait.
- **New Rust concept explained (`Box<dyn AudioSource>`):** A *trait object*—a heap pointer that can hold *any* type implementing `AudioSource` (either `WasapiLoopbackSource` or `TestAudioSource`), allowing runtime swapping without changing downstream code.
- **Stage A console meter (`src/bin/audio_test.rs`):** Lists active Windows output devices + Synthetic Test Signal, prints native vs. converted format, shows live Peak & RMS dBFS bars + `pkts/s` + status (`LIVE`, `SILENCE(0pkt)`, `DEVICE LOST`), tracks Windows default output device changes, and writes `logs/audio_stage_a.log` on `Ctrl+C`.

### Stage A Verification Results (`logs/audio_stage_a.log`, 34.82s — ALL 4 CHECKS PASSED)
- **Active output devices found:** `[1] Speakers (2- USB Audio CODEC ) [DEFAULT]` and `[2] Speakers/Headphones (Realtek(R) Audio)`.
- **Native format opened:** `48000 Hz, 2 channel(s), 32-bit Float` in `EventsShared` mode → normalized to `48000 Hz, 2 ch stereo f32`, steady **`100 pkt/s`** (`10 ms` per packet).
- **1. Live music:** Peak/RMS responded cleanly up to `-4.5 dB` peak / `-13.4 dB` RMS at `100 pkt/s`.
- **2. Silence behavior verified:** When music paused (`t = 0.1–3.4s` and `10.1–13.1s`), Windows stopped sending loopback packets completely (`0 pkt/s`). Our 20 ms timeout prevented blocking and delivered `599` zeroed silence reads cleanly (`SILENCE(0pkt)`), resuming immediately at `100 pkt/s` when music resumed.
- **3. Windows volume & mute behavior verified:** WASAPI loopback sits **post-volume / post-mute** on this Windows 11 + USB Audio CODEC setup. Lowering Windows volume lowered Peak/RMS (`-33 dB` → `-15 dB` → `-5 dB`), and Muting dropped captured audio to **`-100 to -105 dB`** while keeping `100 pkt/s` flowing. *(Design note: For a DJ who mutes laptop speakers while sending audio elsewhere, use a dedicated USB Master endpoint or Line-In in Milestone 4.)*
- **4. Device unplug & default switch verified:** Unplugging the USB Audio CODEC at `t = 28.6s` triggered Windows error **`0x88890004` (`AUDCLNT_E_DEVICE_INVALIDATED`)**. The app caught it cleanly (**no crash**), switched to `DEVICE LOST`, kept delivering silence, and logged Windows's automatic switch to `Realtek(R) Audio` at `t = 29.2s`.

### Stage B — Lock-Free Ring Buffer + Live Audio Connected to Both Decks (Built, Commit `733c975`)
- **Verified `libprojectM` PCM C API (`projectM-4/audio.h`, lines 42–60):**
  - `projectm_pcm_get_max_samples()` returns the max samples per channel accepted per call (unit-tested `>= 512`, printed at startup).
  - `projectm_pcm_add_float(instance, samples, count, PROJECTM_STEREO)` takes interleaved `LRLRLR` `f32` samples in `-1.0..=1.0`, where `count` is frames per channel (`<= max_samples`).
- **Plain-language guide to new Rust concurrency concepts (`src/audio/ring_buffer.rs`, `src/audio/capture_thread.rs`):**
  - **Thread (`std::thread::spawn`):** Runs WASAPI audio capture independently in the background so waiting for Windows audio packets never delays 60 FPS OpenGL rendering.
  - **Ring buffer:** A fixed-size circular array (`4,096` pre-allocated timestamped stereo frames, ~85 ms @ 48 kHz) where the audio thread only moves `write_pos` and the render thread only moves `read_pos`—zero locks and zero heap allocations during live capture.
  - **Atomics (`AtomicUsize`, `AtomicU64`, `Acquire`/`Release`):** Special numbers safe to read/write across two threads without a mutex lock. `Release` on writes and `Acquire` on reads ensure audio samples are fully visible in RAM before the render thread reads them.
  - **`Send` marker trait:** A compile-time badge meaning a type can safely move onto another thread. `RingProducer` is `Send` (moved to the capture thread), while OpenGL `RenderDeck` handles are **not** `Send` and stay strictly on the main thread.
- **Audio-to-visual delay measurement:** Each stereo frame carries a microsecond capture timestamp. Right before `projectm_pcm_add_float()`, we measure `now - oldest_sample_timestamp` (`avg` and `max` in ms) and compare against our `35–50 ms` target.
  - **What CANNOT be measured from inside the app:** Upstream player/Windows mixer buffering *before* WASAPI loopback taps the stream, and downstream GPU scanout + monitor/projector panel pixel response *after* `swap_buffers()`.
- **Unit tests:** `6/6` passed (`libprojectM 4.1.8`, `projectm_pcm_get_max_samples`, mono `i16` + 6-ch surround downmix, ring buffer wrap/overrun/underrun, cross-thread `Send` test).
- **Stage B Interactive Run #1 (`logs/stage_b_live.log`, 152.24s, `8,800 frames`, `0` GL errors) — CRITICAL LATENCY BUG CAUGHT & FIXED (`8941342`):**
  - **What worked:** Visually smooth (`avg 57.80 FPS`), `0` OpenGL errors, `0` device-lost events, `14,057` WASAPI packets captured from `Speakers (2- USB Audio CODEC )`, `WorkingSet 74.9 → 119.4 MiB`.
  - **Bug caught by measuring `audio_age` and `overruns`:**
    - `projectm_pcm_get_max_samples()` returned **`576` frames**.
    - At `48,000 Hz` and `60 FPS`, Windows delivers **`800` stereo frames per video frame** (`48000 / 60`).
    - Because our first Stage B loop popped only `576` frames per tick, we fell behind by `224` frames every single frame—filling the entire 4,096-frame ring buffer (`85.3 ms`), pinning **`audio_age` to `avg 126.52 ms` (worst `352.79 ms`)** and causing **`2,049,664` dropped overrun frames**!
  - **Fix applied (`8941342`, zero warnings, `6/6` tests passed):**
    - Main render loop now drains **all** newly arrived frames from the ring buffer on each tick (`pop_stereo(..., 4096)`).
    - `Deck::add_pcm_stereo()` sends them to `projectm_pcm_add_float()` in chronological chunks of `<= 576` frames so the ring buffer stays empty (`0` overruns) while never exceeding `libprojectM`'s per-call limit.
- **Stage B Interactive Run #2 (`logs/stage_b_live.log`, 77.04s, Balanced power, `0` GL errors — provisional, laptop-limited) — RING-DRAIN FIX VERIFIED:**
  - **Measured internal `audio_age`:** Dropped 5.5× from `126.52 ms` down to **`avg 23.12 ms`** (`22.0–22.3 ms` during steady 60 FPS playback; worst `168.60 ms` during a brief 28 FPS dip on Balanced power). *Note what `audio_age` starts from:* it measures time from **WASAPI packet arrival** (minus packet duration) to `projectm_pcm_add_float()`—**not** from original sound production.
  - **Estimated total audio-to-visual latency (not directly measured end-to-end):** Combining the **measured** `22–23 ms` internal `audio_age` with **assumed** GPU render (`~5–8 ms`) and **assumed** VSync scanout (`~8–16.7 ms`) gives an **estimated `~35–48 ms`** (excluding unmeasured upstream player/Windows mixer buffering and monitor/projector pixel response). Because Run #2 ran on Balanced power with brief frame dips, we do **not** claim "on target" yet; full end-to-end verification is on the Retest list.
  - **Ring overruns dropped 130×:** `0` overruns across 39 continuous seconds of steady 60 FPS playback (`t = 18s` to `57s`); small bounded drops (`15,712` total frames) occurred only during temporary `28–30 FPS` dips on Balanced power so stale audio was discarded instead of inflating latency.
  - **Health:** `Total GL errors = 0`, `device-lost = 0`, `7,208` WASAPI packets captured cleanly, `WorkingSet 74.8 → 123.7 MiB`.
  - **10-minute live-audio soak:** **Deferred** (approved by user, not failed) and added to *Retest on Better Hardware* below.

---

## Retest on Better Hardware

Because this Dell Precision 7740 is thermally/CPU limited under sustained load, all performance, latency, and thermal numbers measured on it are labeled **provisional, laptop-limited**. Re-run these tests when stronger hardware is available:

1. **10-minute live-audio soak:** Real music via WASAPI loopback with periodic preset switching across both decks.
2. **Heavy-preset timings (Runs 3A and 3C to 3E) at `1920×1080`:** Re-check steady-state FPS, `cpu_submit_ms`, and `gpu_wait_ms`.
3. **Audio-to-visual latency:** Report measured parts (`audio_age` from WASAPI packet arrival, actual GPU render time) and assumed/unmeasured parts (upstream player buffer, VSync, display pixel response) separately.
4. **Thermals and GPU clock behavior over a long run:** Log GPU temp, GPU clock, fan behavior, and named CPU sensor temps.
5. **Projector output:** Verify which GPU drives the external display, measure lag, and check VSync behavior across two windows.
6. **Full preset library scan time:** Measure background scan and cache-build time across the full ~9,795-preset `presets-cream-of-the-crop` pack.
7. **Resolution toggle stress test — DONE (provisional, laptop-limited):** Completed **24 consecutive live `720p ↔ 1080p` toggles** in `logs/stage_2a5.log` with **`0` GL errors** and flat `124.5 MiB` working set (re-verify on stronger hardware / non-NVIDIA GPU when available).
8. **1-hour+ live soak with full Milestone 3 pipeline *(Partial result recorded — provisional, laptop-limited)*:**
   - *Partial result (`logs/stage_4b2.log`, 2026-11-28, `1,550.01 s` / `25.8 min`, `92,341` frames, `1280×720` decks, live WASAPI + MIDI, Projector OFF during most of run):* **`Avg FPS: 59.57`**, **`Total GL errors: 0`**, memory `WorkingSet 80.6 → 141.4 MiB` (`124.2 → 141.4 MiB` after startup scan settled), `PrivateCommit 229.2 → 312.8 MiB` (held flat at `141.3–141.4 MiB WS` / `312.8 MiB PC` over the final 2+ minutes).
   - *Still needed on better hardware:* Full `>= 60 minute` soak with Visual EQ active, FX1/FX2 routed everywhere, Borderless Fullscreen Projector open continuously, periodic preset + Hot-Bank switching, and thermal/clock logging.
9. **`1920×1080` timings with both FX racks active and Projector open:** Measure per-deck `GL_TIME_ELAPSED`, 3-pass `GpuMixer` + Freeze cost, and steady-state dual-window FPS at `1080p`.
10. **Projector lag measurement:** Measure Console-to-Projector glass-to-glass lag by placing the laptop display and external projector side-by-side, filming both at `240 fps` on a high-speed phone camera (or using a photodiode latency tester) while triggering an instant single-frame visual event (such as `Invert [X]` or `Strobe [Z]`), and counting the frame difference (`frames / 240 × 1000 ms`).
11. **Non-NVIDIA GPU verification (AMD / Intel — e.g., friend's machine):** Test shared WGL pbuffer contexts, `glFenceSync`/`glWaitSync`, `GL_TIME_ELAPSED` timer queries, `EguiGlRenderer` (`glBufferSubData`), and runtime resolution toggles on non-NVIDIA drivers to confirm zero GL errors and no driver-specific regressions.
12. **USB Audio CODEC live-signal input level & mono-to-stereo check (Stage `4A` open item):** Re-run `audio_test.exe` / `milkdrop-vj.exe` on `[Input] Microphone (2- USB Audio CODEC )` with a real live audio source connected (starting low, ~20–30% volume) to verify whether the jack is mic-level or line-level and confirm stereo L/R visuals react evenly. (Mono `f32` -> stereo unity copy is verified by unit test `converts_mono_f32_to_stereo_both_channels_equal`.)

*(Add new items here whenever later milestones uncover hardware-limited tests.)*

---

## Entry 8 — 2026-11-22: Milestone 1 Sign-Off, Light-Load Rules, Technical Checks, and Milestone 2 Plan

### 1. Milestone 1 Accepted & Light-Load Development Rules
- **Milestone 1 is accepted as complete.** The 10-minute live-audio soak is recorded as **deferred** (not failed).
- **Light-load rules active for the rest of the project:**
  - Keep every test run to **60 seconds or less** (except functional checks that genuinely need longer).
  - **No** soak tests, **no** 120-second heavy-preset runs, and **no** repeated max-load runs.
  - Plugged in + **Balanced** power mode is fine for functional testing. Default deck resolution during development is **`1280×720` per deck**.
  - Label every performance, latency, or thermal measurement from this laptop **"provisional, laptop-limited"**.
  - Scale down any heavy test automatically and report what was cut.

### 2. Milestone 1 Technical Follow-Up Checks
- **`libprojectM 4.1.8` PCM chunking (`PCM.cpp` & `AudioConstants.hpp`):**
  - **Files verified:** `src/libprojectM/Audio/AudioConstants.hpp` (lines 8–10) and `src/libprojectM/Audio/PCM.cpp` (lines 10–34, 49–68).
  - **What happens:** `libprojectM`'s internal input buffer (`m_inputBufferL/R`) has a fixed circular capacity of **`AudioBufferSamples = 576`** samples (`12.0 ms` at `48 kHz`). `PCM::AddToBuffer()` writes incoming samples modulo `576`, and `PCM::UpdateFrameAudioData()` runs **once per rendered frame** to compute the 512-sample FFT (`UpdateSpectrum`) and loudness bands (`m_bass`, `m_middles`, `m_treble`).
  - **Are earlier chunks lost?** **Yes.** When we feed `~800` stereo frames (`16.7 ms`) per 60 FPS frame in two chunks (`576` + `224`), the second chunk overwrites the oldest `224` samples (`4.7 ms`). Only the **most recent `576` samples (`12.0 ms`)** reach the FFT and loudness math.
  - **Does this hurt bass-hit detection?** Barely for real music: a 60–80 Hz kick drum lasts `40–100+ ms` (3–6 video frames), so it is still captured cleanly across consecutive frames. Only an ultra-short `< 4.7 ms` transient landing strictly inside that overwritten window could be missed.
- **`GL_TIME_ELAPSED` GPU timer queries:**
  - `GL_TIME_ELAPSED` (`GL_ARB_timer_query`) is part of OpenGL 3.3 Core and supported by our NVIDIA 596.58 driver (we did not spend time building a separate runtime probe for it). It is a better way to measure pure GPU time than `glFinish()` because querying the result 1–2 frames later avoids stalling the CPU pipeline, though it still adds query-ring overhead so our diagnostic `--measure-gpu` stays off during normal live runs.
- **Preset-load stall logging (normal runs):**
  - Starting in Milestone 2 (`2A-1`/`2A-4`), normal runs will automatically log the **frame containing each preset load plus the next two frames** (total frame time and per-deck render time for both decks), so we can see directly whether an off-air preset load stalls the on-air deck without running a special stress test.

### 3. Milestone 2 Pre-Code Technical Checks (Verified Before `2A-1`)
- **`egui` crate versions (`crates.io` re-verified):** `egui 0.37.0`, `egui-winit 0.37.0`, and `egui_glow 0.37.0` all match our exact locked dependencies (`glow ^0.17.0`, `winit ^0.30.13`, `glutin ^0.32.3`).
- **Cross-context texture sharing rule (OpenGL 3.3 Core Spec, Chapter 5 / Section 5.3):**
  - Shared textures are visible across contexts in the same share group, **but each context has an independent GPU command stream**. `glFlush()` alone does **not** guarantee Context A's copy finishes before Context B reads the texture.
  - **Rule we will apply:** After `glCopyTexSubImage2D` in each deck's context, insert **`glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0)`** followed immediately by **`glFlush()`** (required so the fence enters the GPU queue and cannot deadlock). In the main window context (and projector window in `2B`), call **`glWaitSync(sync, 0, GL_TIMEOUT_IGNORED)`** before sampling that deck's texture, then delete the sync object (`glDeleteSync`). Because `glWaitSync` is GPU-side only, it guarantees correct ordering with **zero CPU stall**.
- **Blank-deck warning design:** Never read back full `720p`/`1080p` frames every frame. Instead, blit each deck's texture to a tiny downscaled buffer (e.g., `32×18`) and read it back **asynchronously via a Pixel Buffer Object (PBO)** about **2 times per second** (reading the previous sample while starting the next). We will measure and report the actual frame-time cost in a Release build.
- **Complexity badge calibration & `CustomShape.cpp` verification:**
  - **Source verified (`src/libprojectM/MilkdropPreset/CustomShape.cpp`):** Line 80 reads `shapecode_N_enabled` (`m_enabled`), line 85 reads `shapecode_N_num_inst` (`m_instances`), lines 126–129 confirm **`if (!m_enabled) { return; }`** (disabled shapes do zero draw work), and line 133 confirms **`for (int instance = 0; instance < m_instances; instance++)`** (`num_inst` is literally the per-frame loop count).
  - **Calibrated thresholds (sum of `num_inst` for `enabled=1` shapes only, from our measured data — provisional, laptop-limited):**
    - **Light (`0–100` enabled instances):** All 8 fast presets (`0`–`78` enabled instances + `_test_08_inst1` `4` = `2.64 ms`) ran in `2–8 ms` at locked `60 FPS`.
    - **Medium (`101–500` enabled instances):** `_test_08_inst64` (`256` = `5.32 ms`, `59.99 FPS`) and `04_Particles` (`353` = `8.96 ms`) stay under `16.67 ms` solo, but pairing two Medium presets approaches the 60 FPS limit.
    - **Heavy (`> 500` enabled instances):** `07_Sparkle` (`2,451` = `24.80 ms`) and `08_Reaction` (`3,584` = `22.84–25.66 ms`) exceed `16.67 ms` on one deck alone.
  - **Labeling:** Clearly labeled in the UI as an **estimated CPU/draw load**, not a guarantee (real frame cost also depends on shader math, resolution, power mode, and any per-frame equation that modifies `num_inst`).
- **Preset scanning (`2A-4`):** Scan presets on a background thread and cache metadata (name, folder, enabled shape count, badge, file mtime) to a local cache file so the UI never freezes. Test with a few hundred presets from `presets-cream-of-the-crop` (gitignored); full ~9,795-preset scan timing goes on the Retest list.
- **Audio device dropdown (`2A-5`):** Switching devices restarts the background capture thread asynchronously so the 60 FPS render loop never freezes. Test live with a short run, including unplugging the USB audio device while the dropdown is open.
- **Resolution toggle (`2A-5`):** Switching between `1280×720` and `1920×1080` recreates deck pbuffers, shared textures, and updates `libprojectM` viewport size. Test ~5 toggles in a row (reporting GL errors and memory change); 20-toggle stress test is on the Retest list.
- **Two-window swap interval (`2B`):** Only **one** window should wait for VSync (`SwapInterval::Wait(1)`) so two consecutive VSync blocks in a single-threaded loop never halve frame rate to `30 FPS`. When the Projector window is open, put `Wait(1)` on the **Projector Output** (audience display gets tear-free VSync) and `DontWait` on the **Control Console**; when only the Control Console is open, put `Wait(1)` on the Control Console.

### 4. Revised Milestone 2 Structure (Control Bus First)
- **Control Bus first:** Build the normalized (`0.0..=1.0`) control bus + `mappings.json` loader/saver **in `2A-1` before widgets**, so both `egui` widgets and remappable keyboard shortcuts write to the exact same bus from day one.
- **Six sub-stages (report & wait after each):**
  1. **`2A-1`:** `egui` dark-venue window with Deck A & Deck B previews, FPS display, preset-load + next-2-frame logging, OpenGL `glFenceSync`/`glWaitSync`, blank-deck async readback warning, and the Control Bus + `mappings.json` foundation (no mixer yet).
  2. **`2A-2`:** GPU mixer, crossfader, and 5 blend modes wired through the Control Bus.
  3. **`2A-3`:** Remappable keyboard mapping through the Control Bus (including in-app key remap test).
  4. **`2A-4`:** Preset browser with background scanner, disk cache, search, complexity badge, and off-air load to Deck A / Deck B (~few hundred presets).
  5. **`2A-5`:** Top bar with audio device dropdown (unplug-safe non-blocking restart), Live/Test source switch, and runtime resolution toggle (5× test).
  6. **`2B`:** Borderless fullscreen Projector Output window (30–60s test on a real second monitor; GPU, dual-window FPS, and UI smoothness logged).
- **Next step:** Wireframe approved with layout/safety refinements and saved to [project_research_and_design.md (Section 13)](project_research_and_design.md#13-milestone-2-wireframe-and-ui-specification-approved) (exact `egui` point sums for `1280×720 pt` and `1920×1080 pt`, large top-bar audio status, global FPS + per-deck ms thresholds `< 6.0 / 6.0–9.9 / >= 10.0 ms`, `ON-AIR`/`MIXED`/`CUE` thresholds, blank-deck `< 3.0/255` for `>= 2.0s`, unified key/focus/load-safety rules, Luma Key blend formula, `Backspace` Emergency Blackout in `2A-2`, and `libprojectM` auto-switch verification). Starting **`2A-1`** now.

---

## Entry 9 — 2026-11-22: Milestone 2 Stage `2A-1` Built (Control Bus + Dark-Venue `egui` Console)

### 1. Approved Wireframe & Thresholds Recorded
- Full updated wireframe, `egui` logical point budgets (`1280×720 pt` min = `56 + 306 + 322 + 28 + 8 = 720 pt`; `1920×1080 pt` design = `56 + 432 + 556 + 28 + 8 = 1080 pt`), key/focus/load-safety rules, 5 blend mode formulas (using **Luma Key**), and `Backspace` Emergency Blackout (`2A-2`) are saved in [project_research_and_design.md (Section 13)](project_research_and_design.md#13-milestone-2-wireframe-and-ui-specification-approved).
- **Per-deck render time thresholds (provisional, laptop-limited):** `< 6.0 ms` normal, `6.0–9.9 ms` yellow (`SLOW`), `>= 10.0 ms` red (`OVER BUDGET`) — chosen because Deck A + Deck B + Mixer/UI (~2 ms) share one `16.67 ms` 60 Hz frame budget (`~7 ms` per deck).
- **Blank-deck warning thresholds:** Average Rec. 709 luma `< 3.0 / 255.0` sustained continuously for `>= 2.0 seconds` (`4` consecutive `500 ms` async PBO samples). Chosen because broken `shader_body` presets measured `0.0/255` while valid dim presets stay `> 5/255` and brief fades-to-black rarely stay pure black for 2 full seconds.
- **`libprojectM 4.1.8` no-auto-switch verification:** Confirmed in `ProjectM.cpp` (lines 108–125) and `ProjectM.hpp` (lines 195–208) that `libprojectM` never loads presets on its own; `Deck::new()` additionally sets both `projectm_set_preset_locked(handle, true)` and `projectm_set_hard_cut_enabled(handle, false)` so only user actions can change a preset. Default transition is `Smooth (1.5 s)` (`Shift` = hard cut).

### 2. What Was Built in Stage `2A-1` (Zero Warnings, `10/10` Unit Tests Passed)
- **Control Bus FIRST (`src/control/mod.rs`):** Normalized `0.0..=1.0` parameter store (`BTreeMap<String, f32>`), one-shot trigger queue (`ControlTrigger`), and `MappingsConfig` (`serde` + `serde_json`) reading/writing `mappings.json` (gitignored so personal remaps stay local). All working `2A-1` deck buttons (`< Prev`, `Next >`, `Smooth 1.5s / Hard Cut`, `Test Blank`) write through the Control Bus.
- **Calibrated Complexity Estimator (`src/preset_meta.rs`):** Parses `.milk` text and sums `shapecode_N_num_inst` across `enabled=1` shapes only (`Light <= 100`, `Medium 101–500`, `Heavy > 500`, labeled as an estimate).
- **OpenGL 3.3 Core Spec Section 5.3 Cross-Context Sync (`src/render_deck.rs`, `src/main.rs`):** Each deck inserts `glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0)` + `glFlush()` after `glCopyTexSubImage2D`; main window context calls GPU-only `glWaitSync` + `glDeleteSync` before `egui_glow` samples Deck A and Deck B textures (zero CPU stall).
- **Async `32×18` PBO Blank-Deck Detector (`src/render_deck.rs`):** Hardware linear blit (`GL_SCISSOR_TEST` disabled before blit so presets cannot clip it) + asynchronous `2,304`-byte PBO readback every `500 ms` (reads previous sample with zero pipeline stall, measures and logs CPU microseconds).
- **Dark-Venue `egui 0.37` Console (`src/ui.rs`, `src/main.rs`):**
  - Default **`1280×720`** per deck (Light-Load Rules); window min inner size `1280×720 pt` (DPI-aware `egui` points).
  - Top bar (`56 pt`): greyed-out `2A-5` audio dropdowns, live stereo peak meter + large bold `LIVE` / `TEST` / `SILENCE` / `! DEVICE LOST !` pill, greyed-out `2A-5`/`2B`/`2A-3` placeholders, GPU badge, and large global FPS readout.
  - Visual Stage: Deck A (Cyan) & Deck B (Amber) live 16:9 previews sized by stage height (`ON-AIR`/`MIXED`/`CUE` badges hidden until `2A-2`), center Master `2A-2` greyed-out placeholder, blank-deck warning slot, and working Control Bus deck buttons.
  - Preset Browser (`CentralPanel`): greyed-out `2A-4` search & `Weight:` filter bar + 34-pt preview rows of the 10 starter presets.
  - Status Strip (`28 pt`): audio rate, `Last load` with Risk 8 stall highlight (`>= 16.7 ms` yellow, `>= 33.3 ms` red), GL error count, Blank PBO average microseconds, and Control Bus status.
- **Preset-Load Stall Logging (`[LOAD-STALL]`):** Every preset load logs Frame `+0` (load frame), Frame `+1`, and Frame `+2` (`load_call_ms`, `frame_work`, `prev_frame_dt`, `DeckA_cpu`, `DeckB_cpu`) to both console and `logs/stage_2a1.log`.
- **Plain-language Rust concepts added:**
  - **`Arc<glow::Context>`:** An *Atomic Reference Counted* smart pointer (like Python's refcounted object handle) allowing both `main.rs` (for `glWaitSync` and `glGetError`) and `egui_glow::Painter` to share ownership of the main OpenGL context safely.
  - **`serde` (`Serialize` / `Deserialize`):** Compile-time code generation that turns Rust structs (`MappingsConfig`) directly into validated `mappings.json` text and back with zero boilerplate.
- **Next step (waiting on user):** Run the Stage `2A-1` Release binary (`<= 60s`) in PowerShell, verify layout, resizing down to `1280×720 pt`, preset switching, `[Test Blank]` 2-second warning, and log numbers (`GL errors`, `Blank PBO` us, `[LOAD-STALL]` frames) before starting **`2A-2`**.

### 3. Three Bugs Caught & Fixed From First `2A-1` Run (`logs/stage_2a1.log`)
1. **All text rendered as squares (reported by user):**
   - *Exact cause:* In `egui 0.37.0`, `default_fonts` is no longer in `default` features (`egui-0.37.0/Cargo.toml` line 62: `default = []`), so zero fonts were bundled.
   - *Fix:* Enabled `egui = { version = "0.37.0", features = ["default_fonts"] }` (pulls in `epaint_default_fonts 0.37.0`).
2. **Memory leak (`WorkingSet 131.4 → 503.6 MiB`, `+3.2 MiB` every `5 s` = `+2.3 GiB/hr`, caught in `logs/stage_2a1.log`):**
   - *Exact cause (isolated by 16-second controlled bisections):* `egui_ctx.run_ui` + `tessellate` leaked `0.0 MiB`; `RenderDeck` + `glFenceSync`/`glWaitSync` + `BlankDetector` leaked `0.0 MiB`; the leak scaled strictly with the number of `egui` meshes drawn by `egui_glow::Painter::paint_mesh()`, which calls `glBufferData(..., GL_STREAM_DRAW)` ~25× per frame across our WGL shared contexts on NVIDIA `596.58`.
   - *Fix:* Replaced `egui_glow` with our own 250-line zero-reallocation batched `glBufferSubData` OpenGL 3.3 Core renderer (`src/egui_renderer.rs`). In a 16-second verification run (`Total GL errors: 0`), `WorkingSet` flattened from `+6.6 MiB / 10s` down to `+0.3 MiB / 10s` (`162.0 → 162.1 → 162.3 MiB`).
3. **Deck A render time showed `11.7 ms` (false `OVER BUDGET` warning) while Deck B showed `1.8 ms`:**
   - *Exact cause:* With VSync `Wait(1)`, NVIDIA's driver waits for the previous frame's VSync inside Deck A's first OpenGL call, inflating CPU wall-clock timing by `~10 ms`.
   - *Fix:* Added a non-blocking 3-slot **`GL_TIME_ELAPSED`** GPU timer query ring per deck (`src/render_deck.rs`), reading results from 2 frames earlier with zero CPU stall. Verified live on NVIDIA `596.58` with **`0` GL errors**: Deck A now shows its real **`~0.62 ms`** GPU time and Deck B **`~1.10 ms`** (provisional, laptop-limited).
- **Updated next step:** Re-run `.\target\release\milkdrop-vj.exe` for `<= 60s` to verify crisp readable text, flat memory, real Deck A/B `ms`, resizing, preset switching (`[LOAD-STALL]`), and the 2-second `Test Blank` warning before `2A-2`.

### 4. Stage `2A-1` Desktop Verification Results (`logs/stage_2a1.log`, `265.23s`, `14,547` frames — provisional, laptop-limited)
- **Visual checks confirmed by user:** Crisp fonts, live top-bar audio meter, Deck A and Deck B `0.5–2.0 ms` on normal presets, `LIGHT` / `HEAVY` complexity badges, and bottom starter preset list visible.
- **Stability & memory (leak 100% eliminated):** **`Total GL errors = 0`** across `14,547` frames. Memory stayed completely flat during steady playback (`t = 55s–140s`: `WorkingSet = 114.0–114.1 MiB`, `PrivateCommit = 251.9 MiB` — `0.0 MiB` drift; `t = 221s–246s`: `131.6 MiB` / `275.4 MiB` — `0.0 MiB` drift).
- **Async `32×18` Blank-Deck PBO cost (Release):** **`avg 230.0 us` (`0.23 ms`)** across `1,026` samples (`max 9.17 ms` during a heavy-load spike).
- **`GL_TIME_ELAPSED` deck timers:** Light presets `0.5–1.4 ms`, `04_Particles` `3.6 ms`, `07_Sparkle` `16.2 ms`, `08_Reaction` `18.6 ms` (`avg 0.98 ms` Deck A / `5.20 ms` Deck B across the run).
- **`[LOAD-STALL]` evidence (Risk 8 answered directly):** Confirmed that loading a preset on one deck stalls **both** decks on Frame `+0`: normal presets took `22–32 ms` in `load_call` → **`31–44 ms` total frame time on `+0`** (~1–2 frames), recovering cleanly on Frame `+1` (`5–8 ms`). Loading a heavy preset while another heavy preset is active spiked `+0` to `53–81 ms`.
- **Next step:** Wait for user after laptop reboot, then start **Stage `2A-2`** (GPU mixer, Master preview, 5 blend modes including Luma Key, crossfader with double-click center, `ON-AIR`/`MIXED`/`CUE` badges, and `Backspace` Emergency Blackout).

---

## Entry 10 — 2026-11-22: Milestone 2 Stage `2A-2` Built (GPU Mixer, 5 Blend Modes, Crossfader, Load Safety, Emergency Blackout)

### What Was Built (Zero Warnings, `12/12` Unit Tests Passed)
- **GPU Mixer FBO & Shader (`src/mixer.rs`):**
  - Renders Deck A's and Deck B's shared `GL_TEXTURE_2D` outputs on the main OpenGL 3.3 Core context (right after `glWaitSync` on both deck fences) into a dedicated `master_texture` attached to `master_fbo` (`1280×720` default, resizable for `2A-5`, directly reusable by the `2B` Projector window).
  - Implements all **5 blend modes** from Section 13.3: `Crossfade` (default), `Additive`, `Multiply`, `Difference`, and `Luma Key`.
  - Smooth **Emergency Blackout**: ramps `blackout_alpha` linearly over **`0.4 seconds`** (`step_blackout_alpha`) when `master.blackout` is toggled on the Control Bus.
  - Unit tests (`2/2` new): verified `DeckAirState` thresholds (`<= 0.05` `CUE`, `0.05..0.95` `MIXED`, `>= 0.95` `ON-AIR`) and exact `0.4 s` blackout fade-out / fade-in timing.
- **Live Master Column, Air Badges, & Load Safety (`src/ui.rs`, `src/main.rs`):**
  - **Center Master Column:** Displays the live 16:9 `master_texture` preview, `LIVE` / `BLACKOUT` status pill, Blend Mode dropdown (`Crossfade`..`Luma Key`), wide Crossfader slider (`A`..`B` with live percentage readout and **double-click-to-center**), `Cut A [[]` / `Center [\]` / `Cut B []]` buttons, and `BLACKOUT` toggle button — **all writing strictly through the Control Bus (`0.0..=1.0`)**.
  - **Deck `ON-AIR` / `MIXED` / `CUE` Badges:** Now visible on Deck A and Deck B headers, computed directly from `mixer.crossfader`.
  - **2-Click Load Safety Guard (`LoadGuardState`):** Clicking `< Prev`, `Next >`, or `Test Blank` on a `CUE` deck (`w <= 5%`) loads immediately; clicking on an `ON-AIR` or `MIXED` deck (`w > 5%`) arms a bright amber **`CONFIRM?`** state for 3 seconds so a live deck cannot be overwritten by a single stray click.
- **Stage `2A-2` Desktop Verification Results (`logs/stage_2a2.log`, `346.34s`, `20,005` frames — provisional, laptop-limited):**
  - **User confirmed:** Crossfader, all 5 blend modes, 2-click Load Safety confirm, and smooth Emergency Blackout all worked smoothly.
  - **Stability & metrics:** **`Total GL errors = 0`**, steady **`60.0 FPS`** on normal presets (`57.76 FPS` overall including heavy preset testing), flat steady memory (`t = 195–280s`: `WS 128.6–128.7 MiB`, `PC 281.9–282.0 MiB`), async Blank PBO `avg 217.1 us`, internal WASAPI `audio_age` `avg 21.76 ms`.

---

## Entry 11 — 2026-11-22: Milestone 2 Stage `2A-3` Built (Remappable Keyboard Mapping Through Control Bus)

### What Was Built (Zero Warnings, `13/13` Unit Tests Passed)
- **Control Bus Key Matching & Remapping (`src/control/mod.rs`):**
  - Added canonical modifier normalization (`Ctrl`/`Shift`/`Alt`), `find_keyboard_matches()`, `remap_keyboard()` (with duplicate-combo conflict detection), dynamic button hint getters (`hint_for_set`, `hint_for_target`), and plain-English `action_description()` labels.
  - New unit test (`keyboard_matching_and_remapping_work_cleanly`) verifies exact modifier matching, remapping `M` → `N`, and live UI hint updates.
- **Physical-Key Routing & Focus Model (`src/main.rs`):**
  - Maps `winit` `PhysicalKey::Code(KeyCode::...)` so `Shift` and `Ctrl` combinations (`Shift+A`, `Ctrl+A`, `Ctrl+Shift+A`) work reliably on Windows without character-code mangling.
  - Allows key repeat ONLY for `Nudge` (`←`/`→` smoothly slide the crossfader when held) and blocks key repeat on `Toggle`/`Trigger`/`Cycle`/`Set`.
  - **Exact Focus Model (Section 13):**
    - **Performance Mode (default):** `[`/`\`/`]`, `←`/`→`, `M`, `Backspace`, `↑`/`↓` (select list row), `Enter`/`Shift+Enter` (load safe `CUE` deck), `A`/`B` (+ `Shift` hard cut, `Ctrl` force on-air), `/` (enter Typing Mode without typing a slash), `Esc` (clears search text if non-empty; never quits app).
    - **Typing Mode (Search box focused):** `30 pt` bright amber **`KEYS PAUSED — TYPING IN SEARCH`** banner + cyan box border; `←`/`→` move text cursor; `↑`/`↓` still step through list rows; first `Enter` exits Typing Mode without loading; `Esc` exits Typing Mode immediately.
    - **Load Safety Toasts:** Pressing `Enter` at `50/50` (`MIXED`) or `A`/`B` on a live deck refuses the load and flashes an inline amber notice in the Status Strip (`3.5 s`).
- **In-App `Keys` Remapping Modal (`src/ui.rs`):**
  - Top-bar **`Keys`** button opens the `Keyboard Mappings (mappings.json)` modal (pausing all live performance shortcuts while open).
  - Clicking **`Remap`** captures the next keypress + modifiers, warns if conflicting, saves immediately to `mappings.json`, and updates all center-column button hints live. Includes **`Reset Defaults`**.
- **Stage `2A-3` Desktop Verification Results (`logs/stage_2a3.log`, `408.06s`, `23,446` frames — provisional, laptop-limited):**
  - **User confirmed:** `[`/`]`, `←`/`→`, `M`, `Backspace`, `A`/`Ctrl+A`/`B`, `/` opening Search, live audio response, and remapping Center → `Z` in `Keys` (`[KEYS] Saved 'Crossfader: Center (50% / 50%)' -> [Z]`) all worked cleanly.
  - **Stability & metrics:** **`Total GL errors = 0`**, flat steady memory (`132.4 MiB`), async Blank PBO `avg 212.7 us`, internal WASAPI `audio_age` `avg 20.18 ms`.
  - **One bug found:** Physical `\` key did not register on the user's **UK ISO keyboard** because the `\` key between Left Shift and `Z` emits `KeyCode::IntlBackslash` (OEM_102), not `KeyCode::Backslash`. Fixed immediately in `2A-4`.

---

## Entry 12 — 2026-11-22: Milestone 2 Stage `2A-4` Built (Preset Browser, Background Scanner & Cache, UK ISO `\` Fix)

### 1. UK ISO Keyboard `\` Fix (`src/main.rs`, `src/control/mod.rs`)
- **Cause:** On UK / European ISO keyboards, the physical `\` / `|` key between Left Shift and `Z` reports `KeyCode::IntlBackslash`, while the physical key next to Enter (`KeyCode::Backslash` on US ANSI) produces `#` / `~`.
- **Fix:** Updated `keycode_to_mapping_name(code, &event.logical_key)` to map `KeyCode::IntlBackslash` → `"Backslash"`, map `KeyCode::Backslash` → `"Hash"` when the logical character is `#`/`~` (else `"Backslash"`), and added support for `Backquote`, `Delete`, `Insert`, `Home`, `End`, `PageUp`, `PageDown`, and `Numpad0`–`Numpad9`.

### 2. What Was Built in Stage `2A-4` (Zero Warnings, `14/14` Unit Tests Passed)
- **Curated Test Library (`C:\dev\vj\presets\library\`, gitignored):** Downloaded **290 curated `.milk` presets** across 17 category subfolders from `projectM-visualizer/presets-cream-of-the-crop` via `git sparse-checkout`, giving **300 total presets across 18 folders** (`Starter` + 17 library categories).
- **Background Scanner & Disk Cache (`src/preset_browser.rs`, gitignored `preset_cache.json`):**
  - Bootstraps the 10 starter presets immediately so Deck A and Deck B start with zero delay, then spawns a dedicated **`preset-scanner`** worker thread so the 60 FPS OpenGL loop never freezes.
  - Reuses cached complexity counts from `preset_cache.json` whenever `(relative_path, file_size, modified_secs)` matches, parses only cache misses, excludes `_*.milk` test files, sorts deterministically (`Starter` first, then folders & names alphabetically), and writes `preset_cache.json` atomically.
  - Plain-language Rust concept: uses **`std::sync::mpsc::channel()`** (like Python's `queue.Queue`) so the scanner thread pushes progress updates and the main UI thread drains them with non-blocking `try_recv()`.
- **Live Preset Browser UI (`src/ui.rs`, `src/main.rs`):**
  - **Live filters:** Multi-word case-insensitive **`Search [/]`** (matches preset name and folder), **`Weight:`** pills (`All`, `Light`, `Med`, `Heavy`), **`Folder:`** dropdown, **`Reset Filters`**, and **`Rescan`** button. Filtered indices are cached behind a dirty check (zero per-frame search work).
  - **Virtualized list (`ScrollArea::show_rows`):** Renders only visible rows (`34 pt` height), keeping layout cost O(1) for 300 or 10,000 presets, with live `[A]` / `[B]` badges showing which presets are currently loaded.
  - **Load Safety everywhere:** Row **`[Load A]`** / **`[Load B]`** buttons route through `ControlBus` and enforce the exact 2-click 3-second **`CONFIRM?`** guard whenever that deck is `ON-AIR` or `MIXED` (`Shift+Click` = hard cut). Deck `< Prev` / `Next >` buttons now step cleanly through the **currently filtered list**.
  - **Measured Release scan timings (`--audio-source test --auto-exit-secs 6`, provisional, laptop-limited):**
    - **Cold scan (no `preset_cache.json`):** `300` presets (`0` hits, `300` parsed) in **`4,082.62 ms`** (~4.1s, likely Windows Defender first-read scan) while UI stayed locked at **`59.64 FPS`** with **`0` GL errors**.
    - **Warm scan (from `preset_cache.json`):** `300` presets (`300` hits, `0` parsed) in **`59.84 ms`** (**68× faster**), **`59.80 FPS`**, **`0` GL errors**.
- **Stage `2A-4` Desktop Verification Results (`logs/stage_2a4.log`, `641+ s` live music run — provisional, laptop-limited):**
  - **User confirmed:** Fast startup, UK ISO `\` key working (`[KEYS] Saved 'Crossfader: Center (50% / 50%)' -> [\]`), live search working, mouse `[Load A]`/`[Load B]` and keyboard `A`/`B` working, and smooth live audio response.
  - **Stability & metrics:** **`Total GL errors = 0`** across 10+ minutes of real music and dozens of preset loads; warm background scan of 300 presets took **`49.82 ms`** (`300` cache hits, `0` parsed); steady memory stayed completely flat (`t = 561–641s`: `WS 174.6–174.7 MiB`, `PC 321.9 MiB`); async Blank PBO `avg 206.8 us`.
  - **Preset-load note (`[LOAD-STALL]`):** First-time cold shader compiles on complex presets (`suksma`, `AdamFX`, `Machine Code`) took `80–341 ms` on Frame `+0` (recovering on `+1`); re-loading previously compiled presets dropped to `14–27 ms`.
  - **New user request captured:** Add **Favorites (`*` / `FAV`) & Curated Playlists** (like Traktor crates) + full `presets-cream-of-the-crop` library download now as Stage `2A-4b`.

---

## Entry 13 — 2026-11-22: Stage `2A-4b` Built (Full 9,795-Preset Library + Favorites & Curated Playlists)

### What Was Built (Zero Warnings, `15/15` Unit Tests Passed)
- **Full `presets-cream-of-the-crop` Pack Installed (`C:\dev\vj\presets\library\`, gitignored):** Cloned all **`9,795`** `.milk` presets (and removed `.git` inside `presets\library\` to save disk space), giving **`9,805`** total presets with the 10 starter presets.
- **Favorites & Curated Playlists Engine (`src/playlists.rs`, gitignored `playlists.json`):**
  - Stores starred `favorites` and ordered custom `playlists` keyed by normalized relative preset path (`rel_path`), backed by an O(1) `HashSet<String>` for zero-cost 60 FPS UI checks and atomic `.tmp` + rename saves.
  - Preserves each playlist's exact **curated order** when viewed in the browser (so `< Prev` / `Next >` on Deck A & Deck B step through your setlist in order).
- **Live Curation UI (`src/ui.rs`, `src/main.rs`):**
  - **Deck A & Deck B headers:** One-click **`FAV`** / **`+Fav`** star button and **`+List`** menu to star or add whatever is currently playing live.
  - **Browser header:** **`All`**, **`Favorites (N)`**, **`Playlists (N)`** dropdown, and **`Manage Lists`** modal (create, rename, open, 2-click `CONFIRM?` delete; pauses all live performance shortcuts while open; `Esc` closes).
  - **Browser rows:** One-click amber **`*`** favorite toggle, **`+List`** / **`List(N)`** checkbox menu (with `+ New Playlist with this preset...`), plus **`^`** / **`v`** reorder and **`x`** remove buttons when viewing a custom playlist.
- **10,000-Preset Scaling Optimizations (`src/preset_browser.rs`):**
  - Precomputed lowercased `search_haystack` per preset for instant multi-word filtering across 9,805 entries.
  - Switched `preset_cache.json` to compact JSON (3× smaller & faster warm loads) and added **1,000-preset incremental cache checkpoints** during cold scans so closing early never loses scan progress.
  - Verified in a 6-second Release sanity check (`--audio-source test --auto-exit-secs 6`, provisional, laptop-limited): instant boot (`59.68 FPS`, `DeckA 0.55 ms`, `DeckB 1.09 ms`, **`0` GL errors**) while the background scanner walked all `9,805` files.
- **Stage `2A-4b` Desktop Verification Results (`logs/stage_2a4b.log`, provisional, laptop-limited):**
  - **User confirmed:** All **`9,805` presets** across **`185` folders** loaded cleanly, disk caching worked across relaunches, and **`25` Favorites** reloaded from `playlists.json`.
  - **Warm full-library scan:** **`1,604.44 ms` (`1.60 s`)** for all `9,805` presets (`9,805` cache hits, `0` parsed) on the background thread while UI stayed at **`60.0 FPS`** with **`0` GL errors**.
- **Next step (waiting on user):** Push `C:\dev\vj\` to GitHub (`milkdrop-vj`), then resume **Stage `2A-5`** (Top Bar: audio device dropdown with unplug-safe restart, Live/Test switch, and runtime `720p` ↔ `1080p` toggle).

---

## Entry 14 — 2026-11-23: Prepared Repository for GitHub & Multi-LLM Collaboration

### What We Added
- **Human-readable `README.md`** (ISO 24495-1 Plain Language): features, roadmap, complete Windows prerequisite & build guide for a friend joining the project, preset setup command, keyboard shortcuts, Load Safety rules, and folder map.
- **Universal AI assistant onboarding files:**
  - `AGENTS.md` (single source of truth for all coding LLMs — status, OpenGL/NVIDIA invariants, Control Bus rules, verification commands).
  - `CLAUDE.md`, `GEMINI.md`, and `.github/copilot-instructions.md` (thin pointers to `AGENTS.md` so nothing drifts).
  - `.agents/skills/{build-and-verify,opengl-multi-deck,control-bus-and-ui}/SKILL.md` (modular playbooks following the Agent Skills standard).
- **Fresh-clone polish:**
  - Removed 3 local user-profile links from `docs/project_research_and_design.md` before pushing to GitHub.
  - Updated `discover_immediate_starter_presets()` in `src/preset_browser.rs` to fall back to the first 10 presets in subfolders (`presets\library\`) so a collaborator cloning presets straight into `presets\library\` can launch immediately with zero error (`15/15` unit tests passing, 0 warnings).

---

## Entry 15 — 2026-11-23: Milestone 2 Stage `2A-5` Built (Top Bar: Audio Switcher, Unplug-Safe Dropdown, Runtime `720p` ↔ `1080p` Toggle)

### What Was Built (Zero Warnings, `15/15` Unit Tests Passed)
- **Non-Blocking Audio Switcher & Device Enumerator (`src/audio/capture_thread.rs`):**
  - Added `AsyncAudioSwitch` and `AsyncDeviceListRefresh`: both stopping/joining the old WASAPI thread and opening/starting the new WASAPI loopback stream run completely off the main OpenGL thread, using monotonic `request_id` tokens so rapid clicks discard stale completions cleanly.
  - Switching between **`Live WASAPI`** and **`Test Audio`** drops the old capture thread off-thread so the 60 FPS loop never stalls.
  - On unplug (`AUDCLNT_E_DEVICE_INVALIDATED`) or selecting an unplugged endpoint, the Top Bar immediately displays **`! DEVICE LOST !`** + a 1-click **`Retry`** button and refreshes the active device list automatically without crashing.
- **Zero-Leak Runtime Resolution Toggle (`src/render_deck.rs`, `src/mixer.rs`, `src/main.rs`):**
  - `RenderDeck::resize()` drains in-flight fences on that deck's context, swaps to a fresh `new_w × new_h` WGL pbuffer surface (dropping the old one cleanly), resizes `output_texture` **in-place** (`glTexImage2D`, keeping the `egui` texture ID valid with zero re-registration), re-attaches `BlankDetector`'s source FBO, and calls `projectm_set_window_size()`.
  - `GpuMixer::resize()` resizes `master_texture` in-place and verifies `GL_FRAMEBUFFER_COMPLETE`.
- **Live Top Bar UI (`src/ui.rs`):**
  - Enabled **`Live WASAPI` / `Test Audio`** dropdown, **Audio Device** dropdown (`System Default`, active endpoints, `Refresh Devices`, `Reconnect Audio`, auto-refresh on open), **`SWITCHING...`** and **`! DEVICE LOST !` + `Retry`** controls, and **`Res: 720p` / `Res: 1080p`** toggle button. (`Proj: OFF (2B)` remains greyed out until Stage `2B`.)
- **Automated 5-Toggle Release Verification (`--audio-source test --test-res-toggles 5 --auto-exit-secs 8`, provisional, laptop-limited):**
  - **5 toggles in a row (`720p ↔ 1080p`):** `36.90 ms`, `27.64 ms`, `45.05 ms`, `25.15 ms`, `29.72 ms`.
  - **`Total GL errors: 0`** across all 5 toggles and `471` frames (`Avg FPS: 58.81`).
  - **Memory flat across toggles:** WorkingSet settled at `132.2 → 132.5 → 132.5 MiB` across toggles 3–5; PrivateCommit returned cleanly (`241.8 MiB` at `720p`, `316.9–319.1 MiB` at `1080p`). *(Full 20-toggle stress test stays on the Retest on Better Hardware list.)*
- **Stage `2A-5` Desktop Verification Results (`logs/stage_2a5.log`, `459.42s`, `27,415` frames — provisional, laptop-limited):**
  - **User confirmed:** Live ↔ Test audio switch, physical USB audio disconnect & reconnect, and runtime resolution toggle all worked cleanly.
  - **Stability & metrics:** **`Avg FPS: 59.67`**, **`Total GL errors: 0`** across `27,415` frames; async Blank PBO `avg 246.9 us`; internal WASAPI `audio_age` `avg 21.77 ms`.
  - **USB Unplug & Reconnect Verified:** Physical disconnect triggered `DEVICE LOST (0x88890004)` -> auto-refreshed device list (`1 found`) -> re-plug refreshed (`2 found`) -> async reconnect restored `Speakers (2- USB Audio CODEC )` cleanly at `60.2 FPS`.
  - **24 Live Resolution Toggles Verified (`720p ↔ 1080p`):** All 24 consecutive toggles completed in `31.0–42.3 ms` each with **`0` GL errors** and flat `WorkingSet = 124.5 MiB` (zero leak — also satisfied the 20-toggle stress check on this laptop!).
- **Next step:** Built **Stage `2B`** below.

---

## Entry 16 — 2026-11-23: Milestone 2 Stage `2B` Built (Borderless Fullscreen Projector Output Window)

### What Was Built (Zero Warnings, `16/16` Unit Tests Passed)
- **Projector Output Window (`src/projector.rs`):**
  - Enumerates all connected Windows displays (`available_monitors()`), listing external monitors first plus a `Windowed Preview (1280x720)` fallback for single-screen testing.
  - Opens a borderless fullscreen (`Fullscreen::Borderless`) window with cursor hidden, its own OpenGL 3.3 Core context shared with `main_context`, and a zero-VBO aspect-preserving fullscreen-triangle blit shader (letterboxes/pillarboxes cleanly with black bars if display aspect differs from `16:9`; unit-tested for `16:9`, `4:3`, and `21:9`).
  - Logs target display topology, physical resolution, scale factor, and `Projector GL_RENDERER` (verifying which GPU drives the external display).
- **Cross-Context Sync & Single-VSync Rule (`src/main.rs`):**
  - After `GpuMixer::render()` writes `master_texture` on the main context, inserts `glFenceSync` + `glFlush` (retiring signaled fences cleanly on the main context); the Projector context issues GPU-only `glWaitSync` before sampling `master_texture` (zero CPU stall).
  - Enforces the **Single-VSync swap-interval rule:** when Projector is ON, sets `Wait(1)` on Projector and `DontWait` on Control Console (preventing 30 FPS halving); when Projector closes, restores `Wait(1)` on Control Console immediately.
  - Forwards keyboard events from the Projector window through `handle_keyboard_event()` so Emergency Blackout (`Backspace`) and mixer controls always work even if window focus shifts; closing the Projector window closes ONLY the Projector without exiting the Control Console.
- **Top Bar `Proj:` Menu (`src/ui.rs`):**
  - **`Proj: OFF`** / green **`Proj: ON`** menu lists connected displays (external first), `Windowed Preview (1280x720)`, `Refresh Displays`, active GPU readout, and red **`Close Projector Output`**.
- **Automated 7-Second Dual-Window Release Check (`--audio-source test --test-projector-windowed --auto-exit-secs 7`, provisional, laptop-limited):**
  - Detected 2 connected displays: `Display 1 (Primary, 1920x1080)` and `Display 2 (External, 1920x1080)`.
  - `Projector GL_RENDERER: Quadro RTX 3000/PCIe/SSE2`, `Single-VSync active: Projector=Wait(1), Control Console=DontWait`.
  - Steady **`60.0 FPS`** with **`Proj=ON`** (`DeckA 0.55 ms`, `DeckB 1.05 ms`), **`Total GL errors: 0`**, clean exit.
- **Stage `2B` Real Second-Monitor Verification Results (`logs/stage_2b.log`, `71.21s`, `4,153` frames — provisional, laptop-limited):**
  - **User confirmed:** Borderless fullscreen on the 2nd monitor (`Display 2 External, 1920x1080`), crossfader, and `Backspace` Emergency Blackout all worked smoothly.
  - **External Display GPU & Single-VSync Verified:** `Projector GL_RENDERER: Quadro RTX 3000/PCIe/SSE2` (dedicated NVIDIA GPU, zero Intel routing overhead), `Single-VSync active: Projector=Wait(1), Control Console=DontWait`.
  - **Stability & metrics:** Locked **`60.0–60.1 FPS`** continuously with **`Proj=ON`** (`t=45s–70s`), **`Total GL errors: 0`** across `4,153` frames, completely flat memory while Projector was open (`WS 124.0 MiB`, `PC 277.9 MiB` — `0.0 MiB` drift), async Blank PBO `avg 268.0 us`, WASAPI `audio_age` `avg 21.79 ms`.
  - **Milestone 2 is now COMPLETE.** Starting **Milestone 3** below.

---

## Entry 17 — 2026-11-23: Milestone 3 Stage `3A` Built (Per-Deck 3-Band Visual EQ & Kill Switches)

### What Was Built (Zero Warnings, `20/20` Unit Tests Passed)
- **3-Band Linkwitz-Riley (`LR2`) Visual EQ DSP (`src/audio/visual_eq.rs`):**
  - Splits each deck's private read-only copy of stereo PCM into **Bass (`< 250 Hz`)**, **Mid (`250–2,500 Hz`)**, and **Treble (`> 2,500 Hz`)** using matched bilinear 2nd-order Linkwitz-Riley (`-12 dB/oct`) crossovers. Audience speakers are never modified.
  - **Unit-tested DSP accuracy (3 new tests):** flat unity magnitude (`< 3%` error from `60 Hz` to `8 kHz`) at neutral `0.5` (`1.0x`), **`> 20 dB` Bass Kill isolation at `60 Hz`**, clean Mid/Treble kill isolation, and safe `2.0x` boost clamping to `-1.0..=1.0`. Zero per-frame heap allocations via reusable `eq_buf_a` / `eq_buf_b`.
- **Control Bus Integration & `mappings.json` Migration (`src/control/mod.rs`):**
  - Added 12 normalized parameters (`deck_{a,b}.eq.{bass,mid,treble}` default `0.5`, `deck_{a,b}.eq.{bass,mid,treble}_kill` default `0.0`).
  - Added default remappable toggle keys **`Q`/`W`/`E`** (Deck A Bass/Mid/Treble Kill) and **`I`/`O`/`P`** (Deck B Bass/Mid/Treble Kill), plus `merge_missing_default_targets()` so existing `mappings.json` files automatically gain the new Milestone 3 keys without overwriting personal remaps (verified: `15 -> 21 keys`).
- **Dark-Venue Per-Deck Visual EQ Strip (`src/ui.rs`, `src/main.rs`):**
  - Added a compact horizontal `EQ:` bar inside Deck A and Deck B with dynamic-hint kill buttons (`B[Q]`, `M[W]`, `T[E]` / `B[I]`, `M[O]`, `T[P]` — bright red when killed), `0.0..=1.0` sliders (`0.0x` to `2.0x`, double-click resets to `1.0x`), and a yellow-highlighted `0dB` reset button. Adjusted stage height budget cleanly for `1280×720 pt` minimum and `1920×1080 pt` design sizes.
  - Verified in a 6-second Release sanity check (`--audio-source test`, provisional, laptop-limited): `60.1 FPS`, `DeckA 0.55 ms`, `DeckB 1.05 ms`, **`Total GL errors: 0`**, clean exit.
- **Stage `3A` Desktop Verification Results (`logs/stage_3a.log`, `475.41s`, `27,758` frames — provisional, laptop-limited):**
  - **User confirmed:** Visual EQ sliders, kill switches (`Q`/`W`/`E`, `I`/`O`/`P`), and `0dB` reset all worked cleanly (`Total GL errors = 0`, flat memory, `1080p` resolution toggles while Projector ON also clean).
  - **One bug found & fixed immediately in `3B`:** Double-clicking sliders did not reset to unity/center because `egui 0.37`'s `Slider` allocates `Sense::drag()` without `Sense::CLICK`, making `Response::double_clicked()` always `false`.

---

## Entry 18 — 2026-11-23: Milestone 3 Stage `3B` Built (Manual Beat Pulse `Space`, Tap Tempo `T`, & Slider Double-Click Fix)

### What Was Built (Zero Warnings, `23/23` Unit Tests Passed)
- **Slider Double-Click Reset Fix (`src/ui.rs`):**
  - Added `slider_double_clicked(ui, &resp)` checking `ui.input(|i| i.pointer.button_double_clicked(Primary) && interact_pos in resp.rect)` so double-clicking works reliably on **all** Visual EQ sliders (resets to `1.0x`), the Master Crossfader slider (resets to `50/50`), and the Beat Strength slider (resets to `75%`).
- **Manual Beat Pulse & Tap Tempo Engine (`src/audio/beat_pulse.rs`):**
  - Synthesizes a damped **`70 Hz`** visual kick transient (`28 ms` decay constant, zero DC click) mixed into Deck A and Deck B's PCM copies **after** Visual EQ (so `Space` still punches cleanly during silence, ambient intros, or Bass Kill; speakers are never altered).
  - Tap Tempo averages the last 6 taps (`40–220 BPM`, auto-resets after a `> 2 s` pause) and drives an optional phase-locked **`AUTO`** beat grid.
  - 3 new unit tests verified BPM accuracy + pause reset, damped pulse decay to silence, and Auto-Pulse beat timing.
- **Control Bus & Master Column UI (`src/control/mod.rs`, `src/ui.rs`, `src/main.rs`):**
  - Added `master.beat_pulse` (`Space`), `master.tap_tempo` (`T`), `master.beat_auto`, and `master.beat_strength` (`0.75` default); automatically merged into `mappings.json` (`21 → 23 keys`).
  - Added the compact **`BEAT [Space]`** (flashes cyan on every hit), **`TAP [T]`**, **`--- BPM`** pill (+ `x` clear button), **`AUTO`** toggle, and Beat Strength slider row inside the center Master column.
  - 6-second Release sanity check (`--audio-source test`, provisional, laptop-limited): `60.1 FPS`, `DeckA 0.50 ms`, `DeckB 1.04 ms`, **`Total GL errors: 0`**, clean exit.
- **Stage `3B` Desktop Verification Results (`logs/stage_3b.log`, `530.5s`, `31,628` frames — provisional, laptop-limited):**
  - **User confirmed:** Double-clicking sliders (Visual EQ, Crossfader, Beat Strength), Manual Beat Pulse (`Space`), and Tap Tempo (`T`) + `AUTO` pulse all worked smoothly.
  - **Stability:** `59.62 FPS` average, **`Total GL errors: 0`** across `31,628` frames.

---

## Entry 19 — 2026-11-23: Milestone 3 Stage `3C` Built (Two Live GPU Effect Racks: FX1 Color/Geo + FX2 Performance/Punch)

### What Was Built (Zero Warnings, `24/24` Unit Tests Passed)
- **GPU Mixer Effect Pipeline & Freeze FBO (`src/mixer.rs`):**
  - Extended `GpuMixer`'s single-pass OpenGL 3.3 Core fragment shader with two live effect racks (zero per-frame heap/texture allocations):
    - **FX1 (Color & Geometry):** Luminance-preserving YIQ **Hue Shift** (`0°–360°`), polar-coordinate **Mirror / Kaleidoscope** (`Off → 2x Mirror → 4-way → 6-way → 8-way`), and instant **Color Invert**.
    - **FX2 (Performance & Punch):** Beat-synced **Strobe** (16th-note pulse locked to Tap Tempo BPM, or `12 Hz` when no BPM is tapped; unit-tested), **Frame Freeze** via a dedicated reusable `freeze_fbo`/`freeze_texture` that captures the clean Deck A/B blend on the rising edge so FX1, Strobe, and Blackout stay live on top of the frozen frame, and **Beat Zoom-Punch** (center-anchored GPU zoom kick driven by `Space` / `AUTO` Beat Pulse flash).
  - Resized `freeze_texture` cleanly inside `GpuMixer::resize()` (for runtime `720p ↔ 1080p` switches) and destroyed both `freeze_fbo` and `freeze_texture` in `GpuMixer::destroy()`.
- **Control Bus & Momentary Key Safety (`src/control/mod.rs`, `src/main.rs`):**
  - Added 6 normalized parameters (`master.fx.hue`, `master.fx.kaleidoscope`, `master.fx.invert`, `master.fx.strobe`, `master.fx.freeze`, `master.fx.zoom_punch`) and 4 default momentary bindings (`Z` Strobe, `X` Invert, `C` Kaleidoscope 6-way, `V` Freeze), automatically merged into `mappings.json` (`23 → 27 keys`).
  - Added `release_held_momentary_keys()` on `WindowEvent::Focused(false)` (both Console and Projector windows) so Alt-Tabbing while holding a momentary key never leaves Strobe or Invert stuck on, while preserving mouse-latched FX states.
- **Compact `34 pt` FX Racks Bar (`src/ui.rs`):**
  - Added `fx_racks_bar` directly below the Visual Stage (adjusted stage height budget cleanly for `1280×720 pt` minimum and `1920×1080 pt` design sizes) with dynamic key hints (`[C]`, `[X]`, `[Z]`, `[V]`), double-click-to-reset Hue and Kaleidoscope sliders, click-to-latch FX buttons, `Beat Zoom: ON/OFF` toggle, and a highlighted **`Reset FX`** panic button.
  - 6-second Release sanity check (`--audio-source test`, provisional, laptop-limited): `59.58 FPS` (`358` frames), `DeckA 0.67 ms`, `DeckB 1.17 ms`, `mappings.json` auto-upgraded to `27 keys`, **`Total GL errors: 0`**, clean exit.
- **Stage `3C` Extension — Traktor-Style Per-Deck & Master FX Routing (`A` / `B` / `M`, `26/26` Unit Tests Passed):**
  - Added per-unit routing parameters (`master.fx1.route_{a,b,master}`, `master.fx2.route_{a,b,master}`) and smart `ControlBus::toggle_fx_route()` (clicking `A` or `B` clears `M` in one click while allowing `A + B` together; clicking `M` clears `A` & `B` so effects never double-apply; clicking the last active target bypasses that FX unit dry).
  - Upgraded `GpuMixer` to a zero-allocation 3-pass pipeline with 6 reusable `FboTarget`s (`Deck A FX`, `Deck B FX`, `Master`, plus independent `Freeze A`, `Freeze B`, and `Freeze Master`). Registered `mixer.deck_a_texture()` and `mixer.deck_b_texture()` with `egui` so **Deck A and Deck B preview boxes show pre-fader FX live, even when off-air in `CUE`**.
  - Added compact Traktor-style **`[A] [B] [M]`** route pills next to `FX1` and `FX2` on the FX Racks bar, plus synced **`FX1` `FX2`** assign buttons right in the **Deck A**, **Master Output**, and **Deck B** headers.
  - 6-second Release sanity check with live `720p -> 1080p -> 720p` toggles (`--audio-source test --test-res-toggles 2`, provisional, laptop-limited): `60.0 FPS` steady, `24.84 ms` / `23.18 ms` full 6-FBO resize, **`Total GL errors: 0`**, clean exit.
  - **User confirmed:** Stage `3C` GPU Effect Racks and Traktor-style per-deck (`A`/`B`) & Master (`M`) FX routing both worked smoothly.

---

## Entry 20 — 2026-11-23: Milestone 3 Stage `3D` Built (Hot-Preset Banks `1`–`4` Deck A, `5`–`8` Deck B)

### What Was Built (Zero Warnings, `27/27` Unit Tests Passed)
- **Persistent Hot-Preset Bank Store (`src/hot_banks.rs` -> `hot_banks.json`, gitignored):**
  - Stores 4 portable preset slots for Deck A (`1`–`4`) and 4 slots for Deck B (`5`–`8`) using relative paths under `presets/` plus cached display names (unit-tested round-trip save/load/assign/clear).
  - Direct-path fallback in `main.rs` allows instant Hot-Bank recall even during the first second of boot before the background 9,805-preset scan completes.
- **Control Bus & Modifier-Aware Hotkeys (`src/control/mod.rs`, `src/main.rs`):**
  - Added 8 canonical trigger targets (`deck_a.hot_bank_1..4`, `deck_b.hot_bank_1..4`) and default remappable bindings `1`–`8`, auto-merged into existing `mappings.json` (`27 -> 35 keys`).
  - Full Load Safety & transition modifier support:
    - `1`–`4` (Deck A) / `5`–`8` (Deck B): loads immediately when deck is in `CUE`; blocks with clear toast when `ON-AIR`/`MIXED`.
    - `Ctrl+1..8`: force load on-air.
    - `Shift+1..8`: hard cut (still respects Load Safety).
    - `Ctrl+Shift+1..8`: force load + hard cut.
- **Compact Deck A & Deck B Hot-Bank Pads (`src/ui.rs`):**
  - Moved the quiet `Luma` readout / `! BLANK` badge onto the right side of the `< Prev | Next > | Smooth` row (zero net card height increase so `1280×720 pt` stays unclipped).
  - Added 4 equal-width Hot-Bank pads directly below each deck's Visual EQ strip:
    - Click an **empty** pad (`[1] +Save`) to save that deck's current preset immediately.
    - Click a **filled** pad to load it (respects 2-click `[CONFIRM?]` Load Safety when `ON-AIR`/`MIXED`; `Shift+Click` hard-cuts; currently loaded pad glows bright Cyan/Amber).
    - **Right-click** any pad to save that deck's current preset, save the currently selected Preset Browser row, or clear the pad.
  - 6-second Release sanity check (`--audio-source test`, provisional, laptop-limited): `59.70 FPS` avg (`60.0 FPS` steady at `t=5.0s`), `DeckA 0.62 ms`, `DeckB 1.09 ms`, `mappings.json` auto-upgraded to `35 keys`, **`Total GL errors: 0`**, clean exit.

### Planned Future Addition (Backlog — User Request)
- **Preset Combinations ("Scenes / Matched Pairs") inside Playlists:**
  - Extend `playlists.json` (and the Playlist UI) so a user can save not only individual presets, but also **named two-preset combinations** (Deck A preset + Deck B preset — and optionally the Blend Mode, Crossfader balance, and FX1/FX2 routing) that are known to blend well together, with safe recall onto both decks (respecting Load Safety / queuing cleanly).
- **Stage `3D` Desktop Verification Results:**
  - **User confirmed:** Hot-Preset Banks (`1`–`4` Deck A, `5`–`8` Deck B) persist across relaunch (`hot_banks.json`), and `Ctrl+1..8` Force On-Air loads work cleanly alongside Load Safety.
  - **Milestone 3 (Human-in-the-Loop Performance Controls) is now 100% COMPLETE.** Ready for **Playlist Preset Combinations** or **Milestone 4** (`4A` Line-In/USB Audio Input, `4B` USB MIDI + MIDI Learn, `4C` Spout2 Output).

---

## Entry 21 — 2026-11-24: Docs Housekeeping, Repo Notes Migration, & Friend's GitHub Issues Triage (#1–#12)

### What Was Done (Docs Only — No App Code Changed)
- Added `.github/ISSUE_TEMPLATE/bug_report.md` (OS, GPU/driver, audio device, steps, `--log` output).
- Cleaned and moved `PROJECT_NOTES.md` into `docs/PROJECT_NOTES.md` (removed local username paths and `file:///` URIs; left a one-line pointer file at the old Desktop location).
- Added the multi-developer branch/PR workflow and the 3 mandatory verification/notes rules to `AGENTS.md`.
- Recorded the revised **Scenes** spec (Section 14), **Milestone 4A/4B** detailed spec + Launch Control XL layout (Section 15), and **Later Milestone** verified/unverified platform audit (Section 16) in `docs/project_research_and_design.md`.
- Read and triaged all 12 open GitHub issues (`#1`–`#12`) from `viatekh` (all 12 are feature requests; 0 bug reports). Verified key technical claims directly against our codebase and `libprojectM 4.1.8` source (notably confirming `libprojectM 4.1.8` has no time-step scale API for Issue #1's speed request, and noting that Milestone 3 already implemented parts of `#5`, `#8`, and `#11`).
- **Next step (waiting on user):** Confirm issue triage/replies, revised Scenes design, and final Launch Control XL EQ placement (Faders vs. Knobs) before starting the approved order of work (Portable release folder → Stage `4A` → Stage `4B-1`/`4B-2` → Scenes → Hide/Session Restore → `4B-3` → `--preflight`).

---

## Entry 22 — 2026-11-24: Milestone 4 Stage `4A` Built (Audio Input Devices, Trim Gain, Raw `CLIP` / Post `OVER`, & `#[cfg(windows)]` Seams)

### What Was Built (Zero Warnings, `30/30` Unit Tests Passed)
- **Unified `[Input]` + `[Loopback]` Enumeration & Capture (`src/audio/mod.rs`, `src/audio/wasapi_loopback.rs`, `src/bin/audio_test.rs`):**
  - Added `AudioDeviceKind::{OutputLoopback, Input}` (`[Loopback]` / `[Input]`) to `AudioDeviceInfo` and `AudioStreamFormat`.
  - Extended `WasapiLoopbackSource` to list and open both active Windows `Direction::Render` (Loopback) and `Direction::Capture` (Input: Line-In / USB / Mic) endpoints while keeping System Default Output Loopback as the startup default.
  - Updated `audio_test.exe` to list both `[Loopback]` and `[Input]` endpoints, flag `RAW CLIP`, and detect Input-only `MIC BLOCKED?`.
- **Control Bus Input Trim Gain & Dual Clip Indicators (`src/audio/mod.rs`, `src/control/mod.rs`, `src/ui.rs`, `src/main.rs`):**
  - Added `param::AUDIO_INPUT_GAIN` (`0.0..=1.0` -> `-24 dB .. +24 dB`, `0.5` = `0.0 dB` unity) and unit-tested `apply_input_trim_and_measure()` (3 new unit tests verifying unity/endpoints, pre-gain hardware `CLIP` even under negative digital trim, and post-gain software `OVER` with safe `-1.0..=1.0` clamping).
  - Placed a compact Top Bar `Trim` slider (double-click resets to `0 dB`, fits inside `1280×720 pt` minimum) alongside red **`CLIP`** (pre-gain raw, `1.5 s` latch) and amber **`OVER`** (post-gain, `1.5 s` latch) pills.
- **Input-Only Windows Microphone Privacy Warning (`src/audio/wasapi_loopback.rs`, `src/main.rs`, `src/ui.rs`):**
  - Strictly scoped to `AudioDeviceKind::Input` devices (silence on Output Loopback NEVER triggers this warning).
  - Flags **`MIC BLOCKED?`** with a direct pointer to *Windows Settings → Privacy & security → Microphone → Let desktop apps access your microphone* on `E_ACCESSDENIED` (`0x80070005`) or `>= 2.0 s` of continuous exact bit-zero (`0.0`) input packets.
- **Cross-Platform Seams (`Cargo.toml`, `src/audio/mod.rs`, `src/metrics.rs`):**
  - Moved `wasapi = "0.27.0"` under `[target.'cfg(windows)'.dependencies]`, gated `wasapi_loopback` & `capture_thread` with `#[cfg(target_os = "windows")]`, and verified `metrics.rs` already provides a `#[cfg(not(target_os = "windows"))]` stub. (No macOS claims and no ASIO feature.)
- **6-Second Release Sanity Check (`--audio-source test --auto-exit-secs 6`, provisional, laptop-limited):**
  - Enumerated `(4 inputs, 2 outputs)`, `Frames=357`, `Avg FPS=59.46` (`60.0 FPS` steady at `t=5.0s`), `DeckA 0.67 ms`, `DeckB 1.06 ms`, **`Total GL errors: 0`**, clean exit.
- **Next step (waiting on user):** Run the short `<= 60s` Stage `4A` tests (USB Audio CODEC input test + 30-second Windows Mic Privacy toggle test + Top Bar Trim / `CLIP` / `OVER` check) before moving to **Stage `4B-1`** (console MIDI probe for Novation Launch Control XL).

---

## Entry 23 — 2026-11-24: Stage `4A` Verified & Stage `4B-1` Listen-Only MIDI Probe Built

### Stage `4A` Desktop Verification Results (provisional, laptop-limited)
- **Test 1 (USB Audio CODEC input, `42.93 s`):** Confirmed Mono `48 kHz` 32-bit Float capture (`4,269` packets, `0` raw CLIP). Signal was near silence (`-88.9 dB` peak / `-100.7 dB` RMS), so live-signal level check and live mono-to-stereo check are recorded as open Retest item #12. Added unit test `converts_mono_f32_to_stereo_both_channels_equal` in `src/audio/mod.rs` confirming exact L=R unity copy for mono `f32`. *(Note: `logs/audio_stage_a.log` was overwritten by Test 2 because `audio_test.exe` truncates its log on each run.)*
- **Test 2 (Windows 11 25H2 Mic Privacy OFF, Logitech mic — `logs/audio_stage_a.log`):** **Verified:** Windows 11 25H2 immediately returns **`E_ACCESSDENIED` (`0x80070005`)** when opening an `[Input]` device with *"Let desktop apps access your microphone"* OFF, displaying our exact `[MIC-PRIVACY]` message. The silent zero-buffer case did not occur.
- **Test 3 (App, 3 runs — `logs/stage_4a.log`):** **`0` GL errors** across all 3 runs; two runs held `59.4–59.6 FPS` (Run #3 in `logs/stage_4a.log`: `47.88s`, `2,846` frames, `59.44 FPS` avg, live async switch to `[Input] Microphone (2- USB Audio CODEC )`, `Total GL errors: 0`). Run #1's `25.46 FPS` log was overwritten by Runs #2 and #3, so its slowdown cause cannot be proven from disk (consistent with Windows modal title-bar drag/resize pausing redraws).
- **Stage `4A` marked VERIFIED** (with Test 1 live-signal level check open as Retest #12).

### Stage `4B-1` Built (Listen-Only Console MIDI Probe — `src/bin/midi_test.rs`)
- Added `midir = "0.11.1"` to `Cargo.toml` (default Windows `WinMM` backend) and created `src/bin/midi_test.rs` (listen-only: never transmits MIDI or SysEx).
- Lists all MIDI Input & Output port names verbatim (identifying exact controller model/ports without guessing), handles busy-port errors cleanly, prints raw hex + decoded CC/NoteOn/NoteOff/PitchBend/SysEx + 1-based channel + normalized `0.0..=1.0` value live, saves `logs/midi_probe.log` on `Ctrl+C`, and includes unit tests for MIDI message decoding.
- Replaced `<YOUR_REPO_URL>` in `README.md` with `https://github.com/nx1/milkdrop-vj.git`.
- **Stage `4B-1` Hardware Probe Verified (`logs/midi_probe.log`, `35.66 s`, `3,569` messages):**
  - **Ports:** Input `Launch Control XL` (+ `MIDIIN2 (Launch Control XL)`); Output `Launch Control XL` (+ `MIDIOUT2 (Launch Control XL)`).
  - **Verified Control Map (`Ch 1` observed; all 56 physical controls confirmed):** Knobs `CC 13–20`, `CC 29–36`, `CC 49–56`; Faders `CC 77–84` (`0` bottom → `127` top); Track Focus `Notes 41–44, 57–60`; Track Control `Notes 73–76, 89–92`; Side buttons (`Device/Mute/Solo/Record Arm`) `Notes 105–108`; Arrows `CC 104–107` (`127`/`0`).
  - **Verified SysEx:** Switching to Factory Template 1 emitted `F0 00 20 29 02 11 77 08 F7` (confirming the classic MK1/MK2 `02 11` SysEx header).
- **Next step (waiting on user):** Confirm unit model label + whether to default the Launch Control XL profile to `Ch 1` (User Template 1) or `Ch 9` (Factory Template 1), then begin **Stage `4B-2`**.

---

## Entry 24 — 2026-11-24: Milestone 4 Stage `4B-2` Built (USB MIDI Input Engine, Launch Control XL MK2 Profile, Soft Takeover, & MIDI Learn)

### What Was Built (Zero Warnings, `37/37` Unit Tests Passed)
- **User Confirmed Hardware:** **Novation Launch Control XL MK2** on **User Template #1 (`Ch 1`)**.
- **Non-Blocking USB MIDI Engine, Coalescing, & Soft Takeover (`src/midi/mod.rs`):**
  - Background worker thread (`midi-input-worker` using `midir 0.11.1`) handles WinMM port scanning, automatic connection to `Launch Control XL` (skipping `MIDIIN2`), hot-unplug detection + automatic reconnect on replug, and clear port-busy errors (`"MIDI port busy — close Novation Components or other MIDI apps"`). Zero OpenGL calls off the main thread.
  - Per-frame CC coalescing (`coalesce_midi_events`) collapses fader/knob/pitch-bend floods to the latest value per `(channel, kind, number)` while keeping exact press/release order for buttons and CC arrows (`CC 104–107`).
  - **Soft Takeover (Pickup):** `SoftTakeoverState` prevents sudden value jumps by requiring every continuous fader/knob to enter the deadband (`<= 0.03`) or cross the current Control Bus value before taking control; re-arms automatically whenever mouse/keyboard moves a slider or the controller reconnects.
  - 4 new unit tests verify MIDI decoding (CC, NoteOn/Off, NoteOn vel=0, PitchBend), CC coalescing vs button ordering, Soft Takeover deadband + fast crossing + external-move re-arming, and Launch Control XL port selection.
- **Launch Control XL MK2 Default Profile & `mappings.json` (`midi_profiles/novation_launch_control_xl_mk2.json`, `src/control/mod.rs`):**
  - Added all 35 verified `Ch 1` Launch Control XL MK2 bindings (Faders 1–3 Deck A EQ, Fader 4 Crossfader, Faders 6–8 mirrored Deck B EQ; Knob Row 1 Hue/Kaleid/Trim/Beat Strength; Knob Row 2 `CC 29–36` reserved for Issue `#1` RGB gain; Track Focus Notes `41–44`/`57–60` Hot Banks 1–4 A/B; Track Control Notes `73–75`/`90–92` mirrored EQ Kills, `76` Strobe, `89` Freeze; Side Notes `105` `Device` Force On-Air modifier, `106` Blackout, `107` Tap Tempo, `108` Beat Pulse; Arrows `CC 104–107` Browser Prev/Next, Blend Mode Cycle, Invert Hold).
  - Auto-upgrades older 2-entry placeholder `mappings.json` files on load without disturbing custom keyboard or MIDI remaps (verified in unit tests).
- **Dark-Venue MIDI UI, Pickup Cues, & MIDI Learn Modal (`src/ui.rs`, `src/main.rs`):**
  - **Top Bar `MIDI` menu:** Shows green `MIDI Ch1` (or `MIDI ON` / amber `MIDI BUSY` / muted `MIDI`), always displays **last-seen MIDI channel** (flagging template mismatches away from `Ch 1`), lists detected ports + `Auto (Launch Control XL)` / `Disconnect` / `Refresh MIDI Ports`, and links straight to `MIDI Learn`. Fits cleanly inside `1280×720 pt`.
  - **Pickup indicators:** Amber `PICKUP [Ch1 CC 80]: Master Crossfader — move DOWN (...)` status-strip readout plus amber outline and physical-position marker tick directly on sliders waiting for pickup.
  - **Keys & MIDI Modal (`mappings.json`):** Two tabs (**Keyboard** | **MIDI Learn**), explicit capture mode (`Esc` cancels, pauses live keys & MIDI), `(channel, kind, number)` conflict warning, `+ Add Mapping`, `x` delete, and `Load Launch Control XL MK2 Defaults`.
  - **Load Safety & Unplug Safety:** Holding `Device` (`Note 105`) + a Hot-Bank pad performs Force Load On-Air with normal smooth transition (`hard_cut = false`); unplugging or disconnecting immediately releases held momentary MIDI FX and resets Soft Takeover.
- **6-Second Release Sanity Check (`--audio-source test --auto-exit-secs 6`, provisional, laptop-limited):**
  - Auto-connected live to hardware: `[MIDI] MIDI connected: Launch Control XL`.
  - `mappings.json` auto-upgraded to `35 keys, 35 MIDI`.
  - `Frames=358`, `Avg FPS=59.55` (`60.1 FPS` steady at `t=5.0s`), `DeckA=0.78 ms`, `DeckB=1.04 ms`, **`Total GL errors: 0`**, clean exit.
- **Stage `4B-2` Desktop Verification Results (`logs/stage_4b2.log`, `1,550.01 s`, `92,341` frames — provisional, laptop-limited):**
  - **Stability & metrics:** **`Avg FPS: 59.57`**, **`Total GL errors: 0`** across 25.8 minutes of live operation; Deck A avg `0.86 ms`, Deck B avg `0.76 ms`; async Blank PBO avg `215.7 us`; WASAPI `audio_age` avg `21.75 ms`; memory `WS 80.6 -> 141.4 MiB`, `PC 229.2 -> 312.8 MiB`.
  - **Verified on Launch Control XL MK2 (User Template #1, `Ch 1`):**
    - Selecting User Template #1 switches readout to `MIDI Ch1`.
    - Fader 4 Crossfader; Faders 1–3 Deck A EQ.
    - Knob Row 1: Col 1 Hue, Col 2 Kaleidoscope, Col 4 Input Trim, Col 5 Beat Strength.
    - Side buttons: `Mute` Blackout, `Solo` Tap Tempo, `Record Arm` Beat Pulse.
    - Arrows: Up/Down preset browse, Right arrow holds Invert.
    - Track Focus pads 1–3 load Deck A Hot Banks; Load Safety blocks on-air load and holding `Device` overrides it.
    - MIDI Learn remapping from the Keys & MIDI modal (saved to `mappings.json`).
    - Holding Strobe and unplugging USB releases Strobe cleanly (`[MIDI] MIDI controller unplugged: Launch Control XL`).
  - **Not yet tested:** Deck B faders 6–8, EQ kills, Freeze, Left arrow (Blend Mode cycle), 4th Hot-Bank pad, Deck B Hot-Bank pads, and replug auto-reconnect.
- **Next step (Design First — Waiting on User Approval):** Design replacing the crossfader with independent per-deck vertical level faders (`Deck A Level` and `Deck B Level`) before Stage `4B-3` (LED feedback).

---

## Entry 25 — 2026-11-28: Milestone 4 Stage `4B-2b` Built (Per-Deck Vertical Level Faders, `Mix` Mode 0, GPU Blend Check, & `mappings.json` v2 Migration)

### What Was Built (Zero Warnings, `42/42` Unit Tests Passed)
- **Complete Crossfader Removal & Two-Level Blend Engine (`src/mixer.rs`):**
  - Removed `mixer.crossfader`, `u_crossfader`, `DeckAirState::from_weight`, `Cut A`/`Center`/`Cut B`, and `←`/`→` crossfader nudges across code, tests, profiles, and docs.
  - Replaced with independent `deck_a.level` and `deck_b.level` (`u_level_a`, `u_level_b`, `0.0` = black → `1.0` = 100% visible) and renamed Mode 0 from `Crossfade` to **`Mix`** (kept at index `0`).
  - Added continuous Luma Key (`effective_mask = mix(1.0, smoothstep(0.08, 0.35, luma(B)), smoothstep(0.0, 0.20, a)) * b; return mix(A * a, B, effective_mask);`) and explicit `hi <= 1e-5` / `max(sum, 1e-5)` NaN guards across all 5 blend modes.
  - Added `DeckAirState::from_levels(my_level, other_level)` (`CUE <= 0.05`, `ON-AIR` when `> 0.05` and other `<= 0.05`, `MIXED` when both `> 0.05`).
  - Added CPU reference function `blend_decks_cpu()` with unit tests for all 5 modes at `(0,0)`, `(1,0)`, `(0,1)`, `(1,1)`, `(0.5,0.5)`, tiny near-zero NaN guards, and 100-step continuity sweeps across every axis and diagonal.
  - Added `--verify-blend-gpu` (2×2 RGBA8 textures with 4 distinct test pixels across all 5 modes × 5 level pairs = `300` RGB channel readbacks): **PASS (`max_err = 0.00196`, `GL_errors = 0`)**.
- **Vertical Deck Level Faders, Quick Cuts, & Layout Fix (`src/ui.rs`, `src/main.rs`):**
  - Added inboard vertical level fader strips (`%` label + vertical slider + deck letter + horizontal amber Soft Takeover pickup tick) beside Deck A's and Deck B's 16:9 previews; double-clicking ALWAYS sets level to **`100%`** (never `0%`).
  - Replaced `Cut A`/`Center`/`Cut B` with **`Solo A [[]`**, **`Both [\]`**, **`Solo B []]`**; added **`R`/`F`** (Deck A) and **`U`/`J`** (Deck B) smooth held-key level nudges (`MappingMode::Nudge`); added amber **`DARK`** pill on Master when both levels are `<= 5%` and Blackout is OFF.
  - Caught and fixed a pre-existing width overflow on filled Hot-Bank pads (`add_sized` + exact char truncation) and tightened `preview_h_from_stage` (`stage_h - 168.0`) during real-run layout testing.
- **Safe `mappings.json` Schema v2 Migration (`src/control/mod.rs`, `midi_profiles/novation_launch_control_xl_mk2.json`):**
  - Bumped `CURRENT_SCHEMA_VERSION = 2` and updated Launch Control XL MK2 defaults to symmetric 8 faders (`CC 80 = deck_a.level`, `CC 81 = deck_b.level`; `36` bindings total).
  - Always writes a timestamped backup (`mappings.json.bak-<YYYYMMDD-HHMMSS>`) before migrating v1 → v2 and aborts if the backup fails; preserves all custom keyboard remaps and MIDI Learn bindings (verified by 3 new unit tests + live migration of local `mappings.json` → backup `mappings.json.bak-20261128-120308`, `37 keys, 7 MIDI` preserved).
- **Docs & Backlog Updated:** Updated `README.md`, `AGENTS.md`, `docs/project_research_and_design.md` (Sections 13–15, including `deck_levels` Scenes spec), `.agents/skills/control-bus-and-ui/SKILL.md`, and recorded the `1,550.01 s` (`25.8 min`) `logs/stage_4b2.log` memory result (`WS 80.6 -> 141.4 MiB`, `PC 229.2 -> 312.8 MiB`) as a partial result under Retest item #8 (provisional, laptop-limited). Added **Master level knob** to the backlog.

### Real-Run Verification (Release, `--audio-source test`, provisional, laptop-limited)
- **GPU 2×2 Blend Check (`--verify-blend-gpu`):** `300/300` channel readbacks matched CPU reference (`max_err = 0.00196`, **`Total GL errors: 0`**).
- **`1280×720 pt` (6s sanity check & equivalent to `1920×1080` at `150%` Windows scale):** `col_w=414.7pt`, `deck_a/b=416.2×297.0pt` (`<= 300pt` inner stage), `master=414.7×271.0pt`, `browser_h=272.0pt`, `Avg FPS = 59.28`, `DeckA 0.55 ms`, `DeckB 1.06 ms`, **`Total GL errors: 0`**.
- **`1536×864 pt` (3s check, equivalent to `1920×1080` at `125%` Windows scale):** `col_w=500.0pt`, `deck_a/b=501.6×330.6pt` (`<= 333.6pt` inner stage), `master=500.0×304.6pt`, `browser_h=382.4pt`, **`Total GL errors: 0`**.
- **`1920×1080 pt` (3s check, `100%` scale):** `col_w=628.0pt`, `deck_a/b=628.0×417.0pt` (`<= 420.0pt` inner stage), `master=628.0×391.0pt`, `browser_h=512.0pt`, **`Total GL errors: 0`**.
- **Stage `4B-2b` Desktop Verification Results (`logs/stage_4b2b.log`, `845.85 s` / `14.1 min`, `50,556` frames — provisional, laptop-limited):**
  - **Stability & metrics:** **`Avg FPS: 59.77`**, **`Total GL errors: 0`**, Deck A avg `0.60 ms`, Deck B avg `0.66 ms`, async Blank PBO avg `197.4 us`, WASAPI `audio_age` avg `21.79 ms`, memory `WorkingSet 86.7 -> 133.4 MiB` / `PrivateCommit 231.8 -> 292.2 MiB` (including live Display 1 & Display 2 Borderless Fullscreen Projector switching at `60.0 FPS`!).
  - **User confirmed:** Faders 4 & 5 control Deck A/B brightness (`0%` = pure black), `R`/`F` & `U`/`J` step ±5%, double-clicking faders jumps to `100%`, Soft Takeover (Pickup) prevents blacking out after double-click until physical fader reaches `100%`, `M` cycles blend modes, `Backspace` blacks out cleanly, and default Launch Control XL EQ faders work on both Deck A and Deck B.

---

## Entry 26 — 2026-11-28: Milestone 4 Stage `4B-3` Built (Novation Launch Control XL MK2 SysEx LED Feedback)

### What Was Built (Zero Warnings, `45/45` Unit Tests Passed)
- **Launch Control XL MK2 SysEx LED Protocol (`src/midi/lcxl_leds.rs`):**
  - Verified against the *Novation Launch Control XL Programmer's Reference Guide* and our `4B-1` probe header (`F0 00 20 29 02 11`):
    - LED SysEx command: `F0 00 20 29 02 11 78 <template> [<index> <color>]... F7` targeting User Template #1 (`0x00`).
    - Bi-color LEDs (`0x00–0x27` Knobs + Track Focus + Track Control): `(green << 4) | red | 0x0C` (`Off=0x0C`, `Red=0x0D/0x0F`, `Green=0x1C/0x3C`, `Amber=0x1D/0x3F`, `Yellow=0x3E`).
    - Single-color LEDs (`0x28–0x2F` Side buttons + Arrows): driven with Red bits (`0x0C` off, `0x0D` low, `0x0F` full).
  - **Dark-booth color map:**
    - Track Focus Pads `1–4` (Deck A Hot Banks): Off = empty, Green Low = saved, Green Full = currently loaded on Deck A.
    - Track Focus Pads `5–8` (Deck B Hot Banks): Off = empty, Amber Low = saved, Amber Full = currently loaded on Deck B.
    - Track Control Pads `1–3` & `6–8` (mirrored EQ Kills): Green/Amber Low = normal, **Red Full** = band killed; Pad `4` = **Red Full** while Strobe active; Pad `5` = **Amber Full** while Freeze active.
    - Knob Row 1: Col 1 Amber when Hue active, Col 2 Green when Kaleidoscope active, Col 4 Green Low at 0 dB / Amber when trimmed / **Red Full** on `CLIP`/`OVER`, Col 5 flashes Green Full on Beat Pulse.
    - Side buttons & Arrows: `Device` Full while held, `Mute` Full when Blackout ON, `Solo` pulses on Beat Pulse when BPM is set, `Record Arm` flashes on Beat Pulse, Arrows Up/Down Low when library loaded, Left Full on non-default Blend Mode, Right Full while Invert active.
  - 3 new unit tests verify Novation color encoding, batched diff-only SysEx framing + 48-LED all-off reset, and template-change SysEx decoding (`F0 00 20 29 02 11 77 08 F7`).
- **Off-Thread Non-Blocking LED Output Worker (`src/midi/mod.rs`, `src/main.rs`, `src/ui.rs`):**
  - `MidiOutput` opens and writes strictly on `midi-input-worker` (zero OpenGL calls, diff-throttled `<= 30 Hz`, coalesces burst updates).
  - Re-enables SysEx on input (`Ignore::TimeAndActiveSense`) to detect hardware template switches (`F0 .. 77 <tpl> F7`), automatically refreshing all 48 LEDs when returning to User Template #1 and showing a toast if switched away.
  - Added **`Launch Control XL LED Feedback`** toggle checkbox + status line inside the Top Bar **`MIDI`** menu.
  - Sends a clean all-48-LEDs-off SysEx frame on app shutdown, MIDI disconnect, or disabling LEDs.
- **6-Second Release Sanity Check (`--audio-source test --auto-exit-secs 6`, provisional, laptop-limited):**
  - Auto-opened live LED port: `[MIDI-LED] State -> Active { port_name: "Launch Control XL" }` / `[MIDI] MIDI connected: Launch Control XL (LEDs active)`.
  - `Frames=359`, `Avg FPS=59.67` (`60.0 FPS` steady at `t=5.0s`), `DeckA 0.66 ms`, `DeckB 1.13 ms`, **`Total GL errors: 0`**, clean all-LEDs-off shutdown.
- **Stage `4B-3` Desktop Verification Results (`logs/stage_4b3.log`, `435.9+ s`, `60.0–60.2 FPS` with Projector ON & 6 live `720p ↔ 1080p` toggles — provisional, laptop-limited):**
  - **Stability & metrics:** **`0` GL errors** across the entire run, `60.0–60.2 FPS` steady with Borderless Fullscreen Projector ON, 6 live resolution toggles in `31.2–38.5 ms` each (`WS 135.5 MiB` flat), Deck A `0.95 ms` / Deck B `0.48 ms`.
  - **User confirmed on Launch Control XL MK2 (User Template #1):** Pads light up on User Template #1, Hot-Bank pads light up and clear when quick presets are removed, EQ Kill pads kill EQ and turn Red, and the Top Bar `Launch Control XL LED Feedback` toggle works cleanly (`[MIDI-LED] OFF -> ON`).
  - **Milestone 4 (`4A`, `4B-1`, `4B-2`, `4B-2b`, `4B-3`) is now 100% COMPLETE & VERIFIED.**
- **Next step:** Build **Scenes** (matched Deck A + Deck B pairs in `playlists.json`, approved Section 14 spec).

---

## Entry 27 — 2026-11-28: Stage `4C` Built (Scenes — Matched Deck A + Deck B Pairs in `playlists.json`)

### What Was Built (Zero Warnings, `48/48` Unit Tests Passed)
- **Single-Source-of-Truth Scene Store & Pure Recall/Glide Engine (`src/playlists.rs`):**
  - Extended `playlists.json` (100% backward-compatible via `#[serde(default)]`) with `scenes: Vec<SceneEntry>` storing `name`, `deck_a_rel_path`, `deck_b_rel_path`, `deck_a_name`, `deck_b_name`, optional `playlist_names` tags, and optional audience-visible fields (`blend_mode`, `deck_levels: Option<[f32; 2]>`, `fx1_route`, `fx2_route`).
  - Keeping playlist rename/delete operations in sync automatically updates or clears matching tags in `scene.playlist_names`.
  - Implemented and unit-tested `plan_scene_recall()` covering all 5 rows of Section 14.2's safe-recall state table (including treating fading Blackout `< 0.99` as OFF and queueing audience-visible options in `CUE + CUE` so clicking a Scene never unexpectedly illuminates a dark screen).
  - Implemented and unit-tested `SceneLevelGlide` (`1.5 s` smooth linear glide for optional `deck_levels`) that cancels immediately if the user touches either level fader (`> 0.008` delta from last written value via mouse, keyboard, Solo/Both, or MIDI).
  - 3 new unit tests: `scenes_round_trip_and_sync_playlist_tags`, `scene_recall_state_table_matches_section_14_spec`, `scene_level_glide_reaches_target_and_cancels_on_manual_touch`.
- **Scenes Browser UI, Save Scene Modal, & Zero-Layout-Shift Pending Banner (`src/ui.rs`, `src/preset_browser.rs`):**
  - Added **`Scenes (N)`** collection pill and **`+ Save Scene`** button in the Preset Browser header.
  - Every Scene row displays a bold cyan **`SCENE`** badge, `A: ... + B: ...` names, compact chips for any optional saved settings, **`Recall`**, **`+List`** playlist tagger, and 2-click **`Del` / `CONFIRM?`**. Scenes tagged into a playlist also appear at the top of that playlist view.
  - **Save Scene modal:** pauses all live performance hotkeys (`Esc` closes), blocks saving if Deck A is running `_bad_shader_test.milk`, and defaults all optional audience-visible checkboxes (`Blend mode`, `Deck levels`, `FX1 routing`, `FX2 routing`) to **OFF**.
  - **Floating Pending Scene banner:** rendered via `egui::Area` (`Order::Foreground`, anchored above the 28 pt Status Strip) for **0.0 pt layout shift** at `1280×720 pt`. Stays armed with **`Commit [Ctrl+Enter]`** and **`Cancel [Esc]`** — no silent timeout.
- **Safety Checks, Commit, & Manual-Load Cancellation (`src/main.rs`):**
  - Verifies BOTH Deck A and Deck B `.milk` files exist on disk at **Save**, **Recall**, and **Commit** (refuses cleanly with a toast naming missing file(s); never half-loads).
  - **Commit** acts as the explicit Load Safety confirmation (no second `[CONFIRM?]` click), re-checking `DeckAirState` and file existence before applying queued deck(s) and optional Blend / FX routing / `1.5 s` level glide.
  - Manually loading any preset onto a deck currently queued in a Pending Scene cancels the Pending Scene immediately with a clear toast (`Cancelled pending Scene "<name>" (Deck A/B loaded manually)`).
  - Recalling a new Scene cleanly replaces any previous Pending Scene; `Up`/`Down` + `Enter` navigate and recall inside the `Scenes` tab.
- **6-Second Release Sanity Check (`--audio-source test --window-size 1280x720 --auto-exit-secs 6`, provisional, laptop-limited):**
  - Existing `playlists.json` loaded cleanly (`26 favorites, 0 curated lists, 0 scenes`).
  - `[LAYOUT] window=1280x720pt (ppp=1.00) | col_w=414.7pt | deck_a=416.2x297.0pt | master=414.7x271.0pt | deck_b=416.2x297.0pt | stage_cap=312.0pt | browser_h=272.0pt` (zero overflow / zero shift).
  - `Frames=358`, `Avg FPS=59.53` (`60.1 FPS` steady at `t=5.0s`), `DeckA=0.56 ms`, `DeckB=1.24 ms`, **`Total GL errors: 0`**, clean exit.
- **Stage `4C` Desktop Verification Results (`logs/stage_4c_scenes.log`, `999.42 s` / `16.7 min`, `59,371` frames — provisional, laptop-limited):**
  - **Stability & metrics:** **`Avg FPS: 59.41`**, **`Total GL errors: 0`**, Deck A avg `0.73 ms`, Deck B avg `2.28 ms`, async Blank PBO avg `202.5 us`, WASAPI `audio_age` avg `21.07 ms`, memory `WorkingSet 83.5 -> 132.4 MiB`, `PrivateCommit 233.8 -> 404.4 MiB` (included Display 2 Borderless Fullscreen Projector ON and live `1920×1080` toggle at `60.0 FPS`).
  - **User confirmed:** Saved two Scenes (`BounceGlow`, `ShifterDisks`) with checkboxes and `Esc` modal close, `Enter` queues a Scene, `Ctrl+Enter` commits smoothly (with level glide), `Backspace` blacks out, and pressing `Enter` during full Blackout switches to the new Scene immediately.

---

## Entry 28 — 2026-11-28: Stage `4D` Built (Manual "Hide This Preset" Flag + Session Restore)

### What Was Built (Zero Warnings, `50/50` Unit Tests Passed)
- **Manual "Hide This Preset" Flag (`src/playlists.rs`, `src/preset_browser.rs`, `src/ui.rs`, `src/main.rs`):**
  - Added backward-compatible `hidden: Vec<String>` (with O(1) `hidden_set`) inside `playlists.json` (never auto-populated; manual hide only).
  - Added **`Hide`** / **`Unhide`** buttons directly on every Preset Browser row and **`Hide this preset`** / **`Unhide this preset`** inside Deck A/B's `+List` menu (keeping `1280×720` deck column width unchanged).
  - Added a **`Show Hidden (N)`** toggle button in the Preset Browser filter bar (amber when active) and a muted **`HIDDEN`** pill badge on hidden rows.
  - Added an 8-second one-click **`Undo`** / **`Undo Hide`** button right inside the bottom Status Strip whenever a preset is hidden.
  - Extended `preset_browser.rs` unit test to confirm hidden presets are excluded when `show_hidden = false`, revealed when `show_hidden = true`, and restored on `unhide_preset()`.
- **Session Restore (`src/session.rs` → gitignored `session.json`, `.gitignore`, `src/lib.rs`, `src/main.rs`):**
  - Atomically saves and restores Deck A & Deck B presets (each verified on disk before loading, with starter fallback if moved/deleted and full complexity refresh once background scan finishes), Blend Mode (`0..5`), deck render resolution (`1280×720` or `1920×1080`), and audio source/device (with safe fallback to Windows System Default if a saved USB endpoint is unplugged).
  - **Hard Live Safety Rule enforced on every launch (`apply_session_to_bus_safely`):** ALL GPU FX (`Hue`, `Kaleidoscope`, `Invert`, `Strobe`, `Freeze`, `Zoom-Punch`) and Emergency **Blackout** are explicitly forced **OFF** on every startup.
  - Explicit CLI flags (`--deck-size`, `--audio-source`, `--audio-device`) override saved session values; `--no-session-restore` skips restore/save cleanly; short diagnostic `--auto-exit-secs` runs never overwrite a user's live `session.json`.
  - 2 new unit tests verify `session.json` atomic round-trip, corrupt/missing file safety, resolution/blend clamping, and forced FX-OFF / Blackout-OFF startup invariant.
- **6-Second Release Sanity Check (`--audio-source test --window-size 1280x720 --auto-exit-secs 6`, provisional, laptop-limited):**
  - Loaded existing `playlists.json` cleanly (`26 favorites, 0 curated lists, 2 scenes, 0 hidden`).
  - `[LAYOUT] window=1280x720pt (ppp=1.00) | col_w=414.7pt | deck_a=416.2x297.0pt | master=414.7x271.0pt | deck_b=416.2x297.0pt | stage_cap=312.0pt | browser_h=272.0pt`.
  - `Frames=357`, `Avg FPS=59.48` (`60.0 FPS` steady at `t=5.0s`), `DeckA=0.51 ms`, `DeckB=1.06 ms`, **`Total GL errors: 0`**, clean exit.
- **Stage `4D` Desktop Verification Results (`logs/stage_4d_session.log`, provisional, laptop-limited):**
  - **User confirmed:** Manual preset hiding works, `Show Hidden` toggle works and flags hidden presets with the `HIDDEN` badge (`2` hidden persisted in `playlists.json`), and closing & relaunching restores the last Deck A & Deck B presets (`1920×1080`, `blend_mode=1`, live WASAPI `Speakers (2- USB Audio CODEC )`, FX=OFF, Blackout=OFF, **`0` GL errors**).

---

## Entry 29 — 2026-12-01: Stage `4E` Built (`--preflight` Pre-Gig Diagnostic Command)

### What Was Built (Zero Warnings, `51/51` Unit Tests Passed)
- **Pre-Gig Diagnostic Module (`src/preflight.rs`, exported from `src/lib.rs`):**
  - Implements `CheckStatus::{Pass, Warn, Fail}`, `PreflightReport` (formatted plain-English terminal & log summary, exit code `0` on Pass/Warn, `1` on any Fail), `check_saved_files()`, and `check_midi_ports()`.
  - Verifies:
    - `presets/` folder and warm `preset_cache.json` count.
    - `mappings.json` schema & binding counts (`FAIL` if corrupt).
    - `playlists.json` (Favorites, Playlists, Hidden, and disk-existence check for **every saved Scene's** Deck A & B `.milk` files).
    - `hot_banks.json` (disk-existence check for **every assigned Hot Bank slot**).
    - `session.json` (resolution, blend mode, audio mode, disk-existence check for saved Deck A/B presets, FX/Blackout forced OFF).
    - USB MIDI input/output ports (`midir` listen-only probe, catching exclusive port-busy locks like Novation Components without changing controller LEDs).
  - 1 new unit test verifies missing Scene files, missing Hot Bank files, corrupt `mappings.json`, and exit code `0` vs `1`.
- **Silent Hardware & Engine Check (`src/main.rs`, `src/midi/mod.rs`):**
  - Added `--preflight` CLI flag (defaults log to `logs/preflight.log`; creates a hidden `winit` window via `.with_visible(false)` so nothing flashes on screen; skips writing `session.json` and skips the 9,805-file background scan).
  - Runs WASAPI device enumeration on a short worker thread (`std::thread::spawn`) so `wasapi::initialize_mta()` never collides with `winit`'s STA `OleInitialize()` on the main thread (caught and fixed during live verification!).
  - Verifies real GPU/OpenGL 3.3 Core context, `libprojectM 4.1.8`, dual shared Deck A & Deck B pbuffers, 2×2 GPU blend check (`300` readbacks across all 5 blend modes, `0` GL errors), connected Windows displays (external projector check), and active live WASAPI audio stream + all `[Loopback]`/`[Input]` endpoints.
- **Live Release `--preflight` Verification (provisional, laptop-limited):**
  - `8 PASS | 1 WARN (no USB MIDI plugged in) | 0 FAIL`, `exit_code = 0`:
    - `Presets`: `9,805` cached presets
    - `Mappings`: `v2` (`37` keyboard, `36` MIDI)
    - `Playlists/Scenes`: `26` favorites, `0` playlists, `2` scenes, `2` hidden (all files verified on disk)
    - `Hot Banks`: `6 / 8` assigned (all files verified on disk)
    - `Session Restore`: `1920x1080`, `blend=1`, `audio=Live`, FX & Blackout forced OFF
    - `GPU & OpenGL`: `RTX 3000 | libprojectM 4.1.8 | dual 1920x1080 decks + 5 blend modes verified (300 checks, max_err=0.00196, 0 GL errors)`
    - `Displays`: `2` displays detected (`Display 1 Primary 1920x1080`, `Display 2 External 1920x1080`)
    - `Windows Audio`: Live WASAPI active (`Speakers (2- USB Audio CODEC )`, `48000 Hz`, `2` loopback + `4` input endpoints)
- **Stage `4E` Desktop Verification:** User confirmed `.\target\release\milkdrop-vj.exe --preflight` ran cleanly from PowerShell (`8 PASS | 1 WARN | 0 FAIL`, `0` GL errors — provisional, laptop-limited).

---

## Entry 30 — 2026-12-05: Stage `4F` Built (Minimal Fullscreen Preset Browser — `--browse` & Top Bar Button)

### What Was Built (Zero Warnings, `51/51` Unit Tests Passed)
- **Browse Index & Wrap-Around Stepper (`src/preset_browser.rs`):**
  - Added `build_browse_indices()`, `step_browse_preset()`, and `current_browse_position()` skipping manually hidden presets in `playlists.json`, wrapping cleanly forward/backward, and preserving position when the background library scan finishes (unit-tested).
- **Minimal Top-Right HUD & Top Bar Entry (`src/ui.rs`):**
  - Added `draw_browse_mode_ui()` rendering the active deck fullscreen on pure black (aspect-preserving, cursor kept visible) with a single compact semi-transparent top-right pill showing `* FAV` (gold) or `NOT FAV` (muted), active preset name, `pos / total` counter, and key reminder.
  - Added a compact **`Browse`** button in the Top Bar (`TopBarAction::EnterBrowseMode`) that fits cleanly at `1280×720 pt`.
- **Ultra-Lightweight Standalone `--browse` Mode (`src/browse.rs`) & In-App Browse Mode (`src/main.rs`):**
  - **`milkdrop-vj.exe --browse`:** Dedicated single-deck path — never allocates Deck B, the 6-FBO GPU mixer, Visual EQ, MIDI worker, or Projector window; opens straight in borderless fullscreen with live WASAPI audio (or `--audio-source test`) and background preset scanning.
  - **In-App `Browse` button:** Registers Deck A's direct output texture (`deck_a_raw_tex_id`), switches the Console window to borderless fullscreen, and pauses Deck B and the 6-FBO mixer completely until `Esc` returns to the Console.
  - **Strictly 4 keys:** `←` / `→` instant hard cuts (`smooth = false`, no confirmation), `F` toggle Favorite (saved atomically to `playlists.json`), `Esc` exit cleanly without modifying `session.json`.
- **5-Second Release Sanity Checks (provisional, laptop-limited):**
  - **`--browse --audio-source test --auto-exit-secs 5`:** `300` frames, **`Avg FPS: 59.96`**, **`Total GL errors: 0`**, `9,805` presets (`9,803` visible), end memory **`WS 118.5 MiB / PC 144.9 MiB`** (less than half the full 2-deck console's `327.9 MiB` PrivateCommit). Caught and fixed an accidental `CStr::from_ptr` over a Rust `String` in `GL_RENDERER` logging during this check.
  - **Console `1280×720` (`--audio-source test --window-size 1280x720 --auto-exit-secs 5`):** `[LAYOUT]` unchanged (`deck_a/b=416.2×297.0pt`, `browser_h=272.0pt`), **`Total GL errors: 0`**.
- **Bugfix during desktop testing (`logs/browse_mode.log`, `187.95 s`, `11,103` frames, `59.08 FPS`, `0` GL errors):** Preset #88 (`library/Dancer/Blobby/suksma - dicked.milk`) threw `Unknown exception` in `libprojectM 4.1.8`, leaving `current` at #87 so pressing `→` retried #88 repeatedly. Fixed both standalone `--browse` (`src/browse.rs`) and in-app Browse Mode (`src/main.rs`) to automatically step past unloadable presets (up to 32 consecutive failures) and show a 3-second amber `Skipped unloadable: <name>` note in the top-right HUD.
- **Stage `4F` Long-Run Desktop Verification (`logs/browse_mode.log`, `3,283.73 s` / `54.7 min`, `188,224` frames — provisional, laptop-limited):**
  - User triaged the first **2,000 presets** in standalone `--browse`, starring ~180 favorites and cleanly auto-skipping 14 unloadable `.milk` presets with **`Avg FPS: 57.32`**, **`Total GL errors: 0`**, and **`WS 229.4 MiB / PC 364.5 MiB`**.
- **Follow-Up Addition (Jump to Preset Number):**
  - Added **`G`** shortcut (and clickable `pos / total` counter in the top-right HUD) to type any 1-based preset number + `Enter` (works in both standalone `--browse` and in-app **`Browse`** mode; `Esc` cancels only the jump box).
  - Added CLI **`--start-at <N>`** (e.g., `milkdrop-vj.exe --browse --start-at 2001`) to jump straight to preset `#N` automatically once the background library scan completes.
  - Added `browse_index_for_1based()` with unit tests in `src/preset_browser.rs`.

---

## Entry 31 — 2026-12-15: Stage `5A` Built (Traktor Vertical Channel Strips — Rotary EQ Knobs Above Opacity Faders)

### What Was Built (Zero Warnings, `52/52` Unit Tests Passed)
- **Stage 5 Plan Locked (`docs/project_research_and_design.md`, Section 18):** Recorded the user's three Stage 5 decisions (`5A` no separate `0dB` button, double-click resets knob to 12 o'clock; `5B` no Load Safety confirmation on drag-and-drop; `5C` maximum-compact `34 pt` rows with `48×27` cached thumbnails and Favorites-only default for `--generate-thumbs`).
- **Traktor-Style Inboard Vertical Channel Strips (`src/ui.rs`):**
  - Replaced each deck's horizontal Visual EQ strip and the two loose level faders beside Master with a dedicated `62 pt` Traktor-style vertical channel strip inside each deck card (Deck A strip inboard on the RIGHT next to Master; Deck B strip inboard on the LEFT next to Master), matching the user's `faders.png` reference.
  - **Rotary EQ Knobs (`HI` -> `MID` -> `LO`, `draw_rotary_eq_knob_row`):**
    - Sweeps `270°` from `~7:30` (`0.0` / silent) through **`12 o'clock` (`0.5` / `1.00x` unity)** to `~4:30` (`1.0` / `2.00x` boost), painting a bipolar arc from `12 o'clock` (dimmed grey when killed).
    - **Vertical drag:** Dragging **up** increases the value, dragging **down** decreases it (`Shift` = 3× fine precision); **double-clicking** resets cleanly to `12 o'clock` (`0.5`). No separate `0dB` button.
    - **Kill LED dot:** Small circular clickable Kill button directly beside each `HI`/`MID`/`LO` label, synced live with `Q`/`W`/`E`, `I`/`O`/`P`, and Launch Control XL LEDs.
    - **Soft Takeover (MIDI Pickup):** Amber outer ring and physical-angle marker dot on the knob arc whenever MIDI pickup is waiting.
  - **Custom Traktor Vertical Opacity Fader (`draw_traktor_vertical_fader`):**
    - Stacked directly beneath `LO` with 11 horizontal calibration tick marks, dark recessed groove with glowing deck-accent fill, wide metallic cap with a white center line, `%` readout below, and amber Soft Takeover pickup tick.
    - **Hard safety invariant preserved:** Double-clicking the fader **always** sets `100%` and never blacks out a live deck.
  - **Unit test added (`src/ui.rs`):** `rotary_eq_knob_angles_and_vertical_drag_match_spec` verifies the `12 o'clock` / `~7:30` / `~4:30` angles, drag-up/drag-down direction, clamping, and `Shift` fine sensitivity.
- **Short Release Layout & GL Verification (provisional, laptop-limited):**
  - `1280×720 pt` (5s): `deck_a=414.7×300.0pt | master=414.7×297.0pt | deck_b=414.7×300.0pt | stage_cap=312.0pt | browser_h=272.0pt`, `Avg FPS: 56.48`, **`Total GL errors: 0`**.
  - `1536×864 pt` (3s): `deck_a=500.0×333.7pt | master=500.0×330.6pt | deck_b=500.0×333.7pt | stage_cap=345.6pt | browser_h=382.4pt`, `Avg FPS: 55.18`, **`Total GL errors: 0`**.
  - `1920×1080 pt` (3s): `deck_a=628.0×420.0pt | master=628.0×417.0pt | deck_b=628.0×420.0pt | stage_cap=432.0pt | browser_h=512.0pt`, `Avg FPS: 46.59`, **`Total GL errors: 0`**.
- **Stage `5A` Desktop Verification:** User confirmed Stage `5A` on desktop and approved starting Stage `5B`.

---

## Entry 32 — 2026-12-15: Stage `5B` Built (Mouse Drag-and-Drop Presets onto Deck A / Deck B)

### What Was Built (Zero Warnings, `53/53` Unit Tests Passed)
- **Browser Row Drag Interaction (`src/ui.rs`):**
  - Registered each virtualized preset row's background `Sense::click_and_drag()` hit area **before** child buttons (`*`, `Load A`, `Load B`, `Hide`, `+List`, `^`/`v`/`x`) so row buttons keep top hit-test priority while clicking/dragging anywhere else on a row selects or drags it.
  - Added `PresetDragState` (`>= 6.0 pt` activation threshold via `should_activate_preset_drag()` so ordinary clicks never flash a drag state) and `PresetDropAction` on `UiInteractionState`.
  - Works across `All`, `Favorites`, and custom `Playlist` browser views without losing the drag even if the list scrolls or re-filters.
- **Foreground Drop Highlights & Floating Cursor Pill (`update_and_draw_preset_drag_overlay` in `src/ui.rs`):**
  - While dragging (`>= 6.0 pt`), switches the cursor to `Grabbing`, outlines both Deck A (cyan) and Deck B (amber), glows the hovered deck card with a bright `3.0 pt` border + centered `DROP ON DECK A` / `DROP ON DECK B` pill (showing `(HARD CUT)` when `Shift` is held), and draws a compact clamped floating preset pill near the cursor.
  - Cancels cleanly on `Esc`, window focus loss, modal open, or releasing outside both decks.
- **Direct Deliberate Load (`process_preset_drop_actions` in `src/main.rs`):**
  - Dropping a preset onto Deck A or Deck B loads it immediately with **no Load Safety confirmation** (per user decision: dragging onto a specific deck card is a deliberate action).
  - Respects that deck's `Smooth` / `Cut` setting (`Shift` + drop forces an instant Hard Cut), cancels any queued Pending Scene targeting that deck, logs `[DROP]`, updates `session.json`, and displays a confirmation toast.
- **Unit Test & 5-Second Release Sanity Check (`1280×720`, provisional, laptop-limited):**
  - Added `ui::tests::preset_drag_threshold_and_deck_drop_hit_test_match_spec` (`53/53` passed, `0` warnings).
  - Release 5s check: `287` frames, `Avg FPS: 57.26`, `deck_a=414.7×300.0pt | master=414.7×297.0pt | deck_b=414.7×300.0pt | browser_h=272.0pt`, **`Total GL errors: 0`**.
- **Follow-Up Fix (Drag-Intercept Bug + Favorite Safety, `55/55` tests, `0` warnings):**
  - **Root cause of unresponsive row drag:** `egui 0.37` enables `selectable_labels = true` by default, so `ui.label(...)` on preset names, badges, and folder labels registered `Sense::click_and_drag()` on top of the row drag area and intercepted the drag. Fixed by setting `ui.style_mut().interaction.selectable_labels = false` inside each preset row, setting `DragScroll::Never` on `preset_browser_scroll` (wheel & scrollbar still scroll normally), and ignoring presses on child buttons (`*`, `Load A`, `Load B`, `Hide`, `+List`). Verified end-to-end with a headless `egui` pointer-drag simulation test (`ui::tests::simulated_egui_mouse_drag_from_row_name_drops_onto_deck_a`).
  - **Favorite safety fixes:** `PlaylistStore::save_atomic()` now copies the previous `playlists.json` to `playlists.json.bak` before replacing it (unit-tested, gitignored); every star/unstar now logs `[PLAYLISTS]` to the `.log` file; unstarring a favorite displays a 15-second **`Undo` / `Undo Unfav`** button in the Status Strip (`PlaylistAction::RestoreFavorite`); `*` tooltip distinguishes `Add to Favorites` vs `Remove from Favorites`.
  - Release 5s re-check (`1280×720`, provisional, laptop-limited): `282` frames, `Avg FPS: 56.24`, **`Total GL errors: 0`**.
- **Stage `5B` Desktop Verification:** User confirmed drag-and-drop and favorite Undo on desktop and approved starting Stage `5C`.

---

## Entry 33 — 2026-12-15: Stage `5C` Built (Compact Browser Preview Thumbnails, `--generate-thumbs`, & Passive PBO Capture)

### What Was Built (Zero Warnings, `58/58` Unit Tests Passed)
- **Disk Cache & Off-Thread LRU Loader (`src/thumbnails.rs`, exported from `src/lib.rs`, `/thumbnails` in `.gitignore`):**
  - Stores cached `160×90` (`16:9`) RGB PNGs in gitignored `thumbnails/<fnv1a-64-hex>.png` (`~6–19 KiB` per preset, using existing `png = "0.18"` — zero new dependencies).
  - `ThumbnailUiCache`: loads & decodes PNGs strictly on a background `thumb-loader` thread for visible rows only, uploads at most `8` textures per frame to keep 60 FPS smooth, and strictly bounds GPU texture memory to `<= 256` textures (`<= 14.4 MiB` VRAM) with LRU eviction (`egui` automatically calls `glDeleteTexture` via `EguiGlRenderer`).
  - `PassiveThumbSaver`: scans existing cached filenames once at startup and encodes newly captured frames atomically on a background `thumb-saver` thread.
  - Added 3 unit tests covering slash-normalized FNV-1a hashing, bottom-up OpenGL -> top-down PNG round-trip, and strict LRU GPU cache eviction.
- **Zero-Stall Async `160×90` PBO Passive Capture (`src/render_deck.rs`, `src/main.rs`, `src/browse.rs`):**
  - Added `ThumbCapturer` to `RenderDeck`: after a preset plays for `>= 1.5 s` without a cached thumbnail (and is not blank), blits `output_texture -> 160×90` into a `57.6 KiB` PBO and reads it back 2 frames later (`~33 ms`, zero stall), skipping pure-black frames (`avg_luma < 4.0`). Works in Console Deck A/B, In-App Browse Mode, and standalone `--browse`.
- **Dedicated Explicit Generator CLI (`src/thumb_gen.rs`, `--generate-thumbs`):**
  - Defaults to **Favorites only** (`playlists.json`), skips existing cached thumbnails unless `--force`, skips unloadable `.milk` files cleanly, and supports optional `--all` and `--limit N`. Runs on a single hidden `160×90` deck feeding `28` synthetic beat frames per preset.
- **Compact `34 pt` Browser Rows + `256×144` Hover Zoom (`src/ui.rs`):**
  - Kept `row_height = 34.0 pt` (zero height increase), placing a crisp `48×27` (`16:9`) thumbnail right after `*` (accent-bordered when loaded on Deck A/B, quiet `---` placeholder when uncached) and a `256×144` hover zoom popup on both the thumbnail and preset name (hidden during active drag-and-drop).
- **Release Sanity Checks (provisional, laptop-limited):**
  - `--generate-thumbs --limit 10`: generated `10 / 10` Favorite thumbnails (`6–19 KiB` each, visually verified crisp and right-side-up) in **`1.90 s`**, **`Total GL errors: 0`**.
  - `1280×720` Console (5s): `297` frames, **`Avg FPS: 59.27`**, `0.0 pt` overflow layout, passive PBO automatically captured an 11th thumbnail during the 5s run, **`Total GL errors: 0`**.
- **Next Step:** Wait for user desktop verification of Stage `5C` (including running `--generate-thumbs` for all 319 Favorites if desired).

---

## Entry 34 — 2026-12-20: `nx1.info` Brutalist Monochrome Terminal UI Facelift (`feat/nx1-terminal-ui`)

### What We Did
- Committed prior local preset research docs/sheets (`af990df`) and custom `nx1_` presets/generators (`f181276`) on `main` (local only, not pushed).
- Created branch **`feat/nx1-terminal-ui`** and restyled **`src/ui.rs`** (which also drives fullscreen `--browse` mode via `apply_dark_venue_style` and `draw_browse_mode_ui`) to match `nx1.info`:
  - **Pure black & monochrome palette:** Replaced all bluish-slate surfaces with pure `#000000` black, neutral greys (`#060606`, `#0C0C0C`, `#181818`), `#D3D3D3` secondary ink, and `#FFFFFF` primary ink. Kept raw semantic color strictly for live signals (Deck A cyan keyline, Deck B amber keyline, `OK`/green, `WARN`/yellow, `ALERT`/red).
  - **Sharp geometry & zero shadows:** Replaced all 39 `CornerRadius::same(*)` calls and 15 `painter.rect_*` corner radii with `CornerRadius::ZERO` / `0.0`, and set `window_shadow` and `popup_shadow` to `Shadow::NONE`.
  - **Inverse-video active widgets:** Flat black buttons with `1px` `#383838` hairline borders; hover lifts border to `#FFFFFF`; active press swaps to `#FFFFFF` fill with `#000000` text.
  - **100% monospace typography:** Converted all 51 `FontId::proportional(...)` sites to built-in `FontId::monospace(...)` (`Hack`) sized compactly so `1280×720 pt` layouts fit without crowding.
  - **Custom controls & rows:** Updated rotary EQ knobs, vertical level faders, browser rows (crisp `1px` `#FFFFFF` selected row + `>` marker, `0.0` thumbnail corners), and the `--browse` HUD (`rgba(0,0,0,232)`, `0 pt` corners, white/yellow border).
  - **No engine changes:** Left `src/egui_renderer.rs`, OpenGL sync/mixer code, Control Bus targets, and saved JSON files untouched.

### Verification (Zero Warnings, `Total GL errors: 0`)
- **`cargo test`:** `58/58` passed (`47` lib + `1` `midi_test` + `10` bin, `0` warnings).
- **`cargo build --release --bin milkdrop-vj`:** Succeeded cleanly (`0` warnings).
- **6-second Release sanity check (`logs\_ui_facelift_sanity.log`, *provisional, laptop-limited*):**
  - Loaded `session.json` (`1920×1080`, Deck A `nx1_martin_glass_mandelbox_v3.milk` `9.30 ms`, Deck B `06_Waveform_Jc` `0.79 ms`).
  - `Frames=278`, `Avg FPS=46.32` (at `1920×1080` with the heavy Mandelbox on Deck A), **`Total GL errors: 0`**.
  - Layout healthy at `1440×860 pt`: `deck_a=468.7×332.0pt | master=468.7×322.0pt | deck_b=468.7×332.0pt | stage_cap=344.0pt | browser_h=380.0pt`.
- **Follow-Up Fix (`ecefdd4`):** Restored `widgets.active.fg_stroke` to white (because `egui 0.37`'s `Visuals::strong_text_color()` reads it) so `Live WASAPI` / device `ComboBox` labels and `.strong()` text stay legible on `#000000`. Passed `58/58` tests, `0` warnings, `59.54 FPS`, **`Total GL errors: 0`** *(provisional, laptop-limited)*.
- **User Feedback:** Confirmed the updated GUI looks improved after `ecefdd4`, and asked to note **"redo the FX component"** in the plan/backlog for a future stage.
- **Next Step:** Merge `feat/nx1-terminal-ui` into `main` when ready; keep FX component redo on the backlog (design TBD).

---

## Entry 35 — 2026-12-26: Stage 6 FX Component Redesign Plan (`6A` Standalone GUI Preview → `6B` Integration)

### Decisions Recorded (Design Phase — No Code Written Yet)
- **Remove completely:** Strobe, Freeze (freeing its 3 FBOs), Beat Zoom-Punch, and Kaleidoscope (in its current form). Skip Audio/Beat link toggle for now.
- **Keep:** Two-unit Traktor routing (`FX1` / `FX2` → `A / B / M`), preserving existing `playlists.json` Scenes without schema migration, plus startup FX-OFF safety and Emergency Blackout priority.
- **Rotary knobs for all FX parameters:** Match the Stage `5A` EQ knob interaction (vertical drag, `Shift` = fine, double-click reset, `nx1` monochrome style), extended to support wider sweeps past 5 and 7 o'clock and full `360°` wrapping spin (e.g., for Hue).
- **FX1 (Color & Light):** Perceptual `360°` **Hue**, **Colorize** (blacklight duotone anchored on Hue), **Vibrance / Black Crush** (bipolar monochrome ↔ vivid + black crush), and **Invert** (exact mode pending clarification).
- **FX2 (Optics & Trails):** **Feedback Trails** (reuses freed Freeze FBOs with safe hybrid decay) + **RGB Prism** (radial chromatic aberration) + final slot selection pending clarification.
- **Two-step build order:**
  - **Stage `6A`:** Build a small standalone preview binary (`src/bin/fx_gui_preview.rs`) showing only the new FX GUI strip so we can tune knob sweep, labels, and spacing live before touching `milkdrop-vj`.
  - **Stage `6B`:** Wire the approved FX GUI, GLSL shader passes, Launch Control XL knobs/pads, and backed-up `mappings.json` `v2 → v3` migration into `milkdrop-vj`.
- **Stage `6A` Built (`2026-12-26`, awaiting desktop UI review):** Created standalone [src/bin/fx_gui_preview.rs](../src/bin/fx_gui_preview.rs) (reuses `src/egui_renderer.rs` directly; zero new dependencies; `milkdrop-vj.exe` untouched). Symmetric 3-knob + 1-button `FX1` (`HUE` 360° wrap, `COL` 315°, `VIB` bipolar 315°, `INV [X]` + `BLK ON/OFF`) and `FX2` (`TRL`, `RGB`, `FX3` TBD, `HIT [Z]` + `MODE HLD/LAT`), width switcher (`1280pt` / `1440pt` / `1920pt`), `RESET ALL`, and compact live parameter readout bar underneath.
  - **Verification:** `cargo test --bin fx_gui_preview` (`2/2` passed, `0` warnings), `cargo build --release --bin fx_gui_preview` (`0` warnings), 3 s Release sanity run: `182` frames, **`Avg FPS: 60.22`**, **`Total GL errors: 0`** *(provisional, laptop-limited)*.
- **Next Step:** User reviews `fx_gui_preview.exe` live, approves or tunes the FX GUI layout/knobs, and chooses the final `FX2` slot #3 & button behavior before Stage `6B` integration.

---

## Entry 36 — 2026-12-26: Stage `6B` Built (Full FX Component Redesign Integrated into `milkdrop-vj`)

### What We Built (Zero Warnings, `61/61` Unit Tests Passed)
- **User Sign-Off from Stage `6A`:** Approved the standalone rotary FX GUI (`fx_gui_preview.exe`) and asked to keep simultaneous **`A`**, **`B`**, and **`M`** routing toggles (clicking `A` does not turn off `M`).
- **GPU Mixer & Shaders (`src/mixer.rs`):**
  - Removed Strobe (`compute_strobe_flash`), Freeze, Beat Zoom-Punch, and Kaleidoscope cleanly with zero dead code left behind.
  - Replaced `MasterFxParams` with the new symmetric `FX1` (`hue_shift`, `colorize`, `vibrance` neutral `0.5`, `invert`, `invert_dark_safe`) + `FX2` (`trails`, `rgb_prism`, `edge`, `hit`, `time_secs`) fields.
  - Upgraded `MIXER_FRAG_SRC`: branchless RGB↔HSV chroma-preserving `360°` hue shift, blacklight duotone `Colorize` anchored on `Hue`, bipolar `Vibrance / Black Crush`, dark-safe `Invert` (`BLK ON` keeps `#000000` black; `BLK OFF` = full negative), radial `RGB Prism`, 5-tap `Blacklight Edge` over `#000000`, dark-safe animated `Glitch Slice + Prism Burst` (`HIT`), and `Feedback Trails` with safe hybrid decay to exact `#000000`.
  - Repurposed the 3 freed Freeze FBOs into `trail_a_target`, `trail_b_target`, and `trail_master_target` (`glBlitFramebuffer` after each active trail pass; zero extra VRAM; cleared automatically when `trails <= 0.005` or on resize).
- **Control Bus, Independent Routing & `mappings.json` `v2 → v3` Migration (`src/control/mod.rs`, `midi_profiles/novation_launch_control_xl_mk2.json`):**
  - Changed `ControlBus::toggle_fx_route()` so `A`, `B`, and `M` toggle independently and can be engaged in any combination simultaneously (`A+B+M`, `A+M`, etc.).
  - Bumped `CURRENT_SCHEMA_VERSION` to `3` with automatic `v1/v2 → v3` migration that ALWAYS writes a timestamped backup (`mappings.json.bak-<YYYYMMDD-HHMMSS>`) before touching `mappings.json`, preserves all custom keyboard & MIDI Learn bindings, migrates retired Strobe→`HIT`, Kaleidoscope→`COL`, Freeze→`BLK` toggle, removes retired `C`/`V` keys, and adds unused Launch Control XL MK2 knobs (`CC 15` `VIB`, `CC 29–31` `TRL`/`RGB`/`EDG`).
- **Session Safety, Launch Control XL LEDs & Main Loop (`src/session.rs`, `src/midi/lcxl_leds.rs`, `src/main.rs`):**
  - `apply_session_to_bus_safely()` forces all active FX OFF / neutral (`vibrance=0.5`, `invert_dark=1.0`, `hit_latch=0.0`) and Blackout OFF on every launch.
  - Updated `LcxlLedSnapshot` and SysEx LED table to light Knob Row 1 (`HUE`/`COL`/`VIB`), Knob Row 2 (`TRL`/`RGB`/`EDG`), Pad 4 (`HIT`), Pad 5 (`BLK`), and Arrow Right (`INV`).
- **Symmetric Rotary FX GUI (`src/ui.rs`):**
  - Integrated the approved `78 pt` `nx1` monochrome rotary FX strip directly into `draw_fx_racks_bar` with `360°` wrapping `HUE`, `315°` wide-sweep `COL`/`VIB`/`TRL`/`RGB`/`EDG`, MIDI Soft Takeover pickup rings, `INV [X]` + `BLK ON/OFF`, `HIT [Z]` + `MODE HLD/LAT`, `RESET`, and the compact single-line live readout underneath.

### Verification (Zero Warnings, `Total GL errors: 0`)
- **`cargo test`:** `61/61` passed (`48` lib + `2` `fx_gui_preview` + `1` `midi_test` + `10` bin, `0` warnings), including new unit tests for simultaneous `A`/`B`/`M` routing, `v2 → v3` migration + custom MIDI protection, and `360°`/`315°` FX knob drag math.
- **`cargo build --release --bin milkdrop-vj --bin fx_gui_preview`:** Built cleanly (`0` warnings).
- **Live Migration & `--verify-blend-gpu`:** Automatically backed up local `mappings.json` to `mappings.json.bak-20261226-205156`, migrated cleanly to `v3` (`35` keys, `40` MIDI bindings), and passed `300/300` GPU blend checks (`max_err=0.00196`, `GL_errors=0`).
- **`--preflight`:** `7 PASS | 2 WARN (no USB MIDI / 1 display) | 0 FAIL` on `Quadro RTX 3000`.
- **5-second Release Sanity Check (`1280×720`, `--audio-source test`, `logs/stage_6b_fx_sanity.log`, *provisional, laptop-limited*):**
  - `Frames=282`, `Avg FPS=56.27` (`60.2 FPS` steady at `t=5.0 s`), `DeckA=0.52 ms`, `DeckB=1.04 ms`, **`Total GL errors: 0`**.
  - `[LAYOUT]` at `1280×720 pt`: `deck_a=415.4×300.0pt | master=415.3×290.0pt | deck_b=415.9×300.0pt | browser_h=228.0pt` (zero clipping).
- **Follow-Up Tweaks (post-`da56dad`, after live desktop test):**
  - Committed prior preset work (`44a362d`) and Stage `6B` (`da56dad`) locally on `feat/nx1-terminal-ui`.
  - Moved `fx_racks_bar` directly below `top_bar` and above `visual_stage` (`src/ui.rs`). A hard `.exact_size(64.0)` clipped the bottom readout row at 1080p, so replaced it with auto-fit `.resizable(false)` (`74 pt` natural height: `3 pt` margins, `44 pt` Row 1 with `30 pt` dials, and `13 pt` `interact_size.y` Row 2 readout in `10.0 pt` monospace — zero clipping at any resolution or Windows DPI scale). Measured `browser_h=232.0 pt` at `1280×720 pt` and `browser_h=472.0 pt` at `1920×1080 pt`.
  - Strengthened `FX2` **RGB Prism** in `src/mixer.rs` (stronger `0.145` radial dispersion + diagonal prism shear `vec2(0.036, 0.010)` so centered geometry splits cleanly, plus black-safe spectral dispersion so single-hue/monochrome presets refract into vivid R/G/B layers while keeping `#000000` black). Re-verified `10/10` bin tests (`0` warnings), `--verify-blend-gpu` (`300/300`, `max_err=0.00196`), and 3 s Release runs at `1280×720` (`163` frames, `54.17 FPS`, `Total GL errors: 0`) and `1920×1080` (`163` frames, `54.13 FPS`, `Total GL errors: 0`) *(provisional, laptop-limited)*.
- **Next Step:** User checks the auto-fit `74 pt` FX bar live at 1080p in `milkdrop-vj.exe`.
