# MilkDrop Preset Editor & Verification Harness

Lightweight native Win32/WGL Python viewer and verifier for `.milk` presets (zero third-party Python packages).

## How `projectM-4.dll` and `glew32.dll` Are Found
By default, `milkdrop_editor.py` resolves `<repo-root>/target/release` relative to its own file location (`tools/preset_editor/milkdrop_editor.py`).
You can override either path with environment variables:
- `MILKDROP_VJ_ROOT`: path to the `milkdrop-vj` repository root.
- `PROJECTM_DLL_DIR`: directory containing `projectM-4.dll` and `glew32.dll`.

## Common Run Commands (from repo root)

```powershell
# Interactive viewer (hot-reloads on save; E=Edit, R=Reload, O=Open, N=New, Esc=Quit)
python tools/preset_editor/milkdrop_editor.py presets/custom/nx1_hydrogen_atom_orbitals.milk

# Headless verification with 60s default watchdog (exits 124 on timeout, 0 on pass)
python tools/preset_editor/milkdrop_editor.py tools/preset_editor/fixtures/black.milk --verify-seconds 2 --max-seconds 20

# Real-time audio stimulus check (silence, noise:-70dbfs, tone:1000:1.0, am:1000:1.875:1.0, stereo:100:3000:0.8, wav:<path>@<sec>)
python tools/preset_editor/milkdrop_editor.py presets/custom/nx1_hydrogen_atom_orbitals.milk --verify-seconds 3 --audio-stimulus silence

# GPU timing check (VSync OFF, GL_TIME_ELAPSED)
python tools/preset_editor/milkdrop_editor.py presets/custom/nx1_hydrogen_atom_orbitals.milk --verify-seconds 3 --vsync 0 --gpu-timing
```

## Directory Layout
- `tools/preset_editor/milkdrop_editor.py`: main viewer and verification harness.
- `tools/preset_editor/fixtures/`: test, trap, and telemetry `.milk` fixtures (kept out of `presets/`).
- `tools/preset_editor/wip/`: work-in-progress presets not yet approved for `presets/custom/`.
- `tools/preset_editor/scripts/`: reusable preset generators, calibration, and verification scripts (script-relative paths).
- `tools/preset_editor/scripts/archive/`: historical one-off Stage 1/2 diagnostic and patch scripts. **Note:** these archived scripts still contain hard-coded paths from the original Desktop workspace and are kept for reference only (not runnable from here).

## Checklist: Promoting a WIP Preset to Final (`presets/custom/`)
Do not run this until the preset has passed live testing and user approval:
1. Update `.gitignore`: remove or narrow the WIP ignore line (for example `/presets/custom/nx1_freq_percentile*.milk`).
2. Move the approved `nx1_*.milk` file from `tools/preset_editor/wip/` into `presets/custom/`.
3. Remove any temporary A/B or test copies from `presets/custom/`.
4. Record the SHA-256 hash of the promoted file in `docs/preset_research/preset_research_notes.md`.
5. Refresh `preset_cache.json` on next `milkdrop-vj` launch (or `--preflight`) and regenerate thumbnails (`--generate-thumbs` or passive deck capture).
