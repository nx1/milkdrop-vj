import pathlib

presets_dir = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\presets")
scratch = pathlib.Path(r"%USERPROFILE%\.gemini\antigravity\brain\b3c79c8e-ea01-4202-839c-fa9ee8a11e67\scratch")
base_text = (presets_dir / "hydrogen_atom_orbitals.milk").read_text(encoding="utf-8")
base_lines = base_text.splitlines()

# 1) hydrogen_react_half.milk: +12% radius, +25% glow, capped at measured post-2s p99 (bass_att = 3.15)
# Identical to locked hydrogen_atom_orbitals.milk at bass_att=mid_att=treb_att=1.0.
half_lines = []
for ln in base_lines:
    if ln.startswith("wave_0_per_point14="):
        ln = "wave_0_per_point14=rad3 = (0.04 + r_shell * pow(min(1.0, lobe * 1.15), 0.72)) * q5;"
    elif ln.startswith("wave_1_per_point14="):
        ln = "wave_1_per_point14=rad3 = (0.04 + r_shell * pow(min(1.0, lobe * 1.15), 0.72)) * q5;"
    elif ln.startswith("per_frame_4="):
        # db_n in [-0.35, 1.0], reaching 1.0 at bass_att = 3.15 (post-2s p99 cap)
        ln = "per_frame_4=db_n = max(-0.35, min(1.0, (bass_att - 1.0) / 2.15)); q5 = 1.0225 * (1.0 + 0.12 * db_n); q14 = 1.0 + 0.25 * db_n;"
    elif ln.startswith("per_frame_5="):
        ln = "per_frame_5=dm_n = max(-0.35, min(1.0, (mid_att - 1.0) / 2.15)); q6 = 0.45 + 1.80 * dm_n;"
    elif ln.startswith("per_frame_6="):
        ln = "per_frame_6=dt_n = max(-0.35, min(1.0, (treb_att - 1.0) / 2.15)); q7 = max(0.55, 0.9625 + 0.25 * dt_n);"
    elif ln.startswith("comp_14="):
        ln = "comp_14=`        float breathe = 1.0 / max(0.75, q5);"
    elif ln.startswith("comp_48="):
        ln = "comp_48=`                accum += phaseCol * prob * softEnv * 0.22 * q14;"
    elif ln.startswith("comp_54="):
        ln = "comp_54=`    float nuc = exp(-dot(p, p) * 160.0) * nucEnv * nucEnv * q7;"
    half_lines.append(ln)

(presets_dir / "hydrogen_react_half.milk").write_text("\n".join(half_lines) + "\n", encoding="utf-8")

# 2) hydrogen_react_strong.milk: clean copy of Stage 1d stronger setting (NO telemetry strip)
strong_lines = []
for ln in base_lines:
    if ln.startswith("wave_0_per_point14="):
        ln = "wave_0_per_point14=rad3 = (0.04 + r_shell * pow(min(1.0, lobe * 1.15), 0.72)) * q5;"
    elif ln.startswith("wave_1_per_point14="):
        ln = "wave_1_per_point14=rad3 = (0.04 + r_shell * pow(min(1.0, lobe * 1.15), 0.72)) * q5;"
    elif ln.startswith("per_frame_4="):
        ln = "per_frame_4=db = max(-0.45, min(1.30, bass_att - 1.0)); q5 = 1.0225 * (1.0 + 0.22 * db); q14 = 1.0 + 0.35 * db;"
    elif ln.startswith("per_frame_5="):
        ln = "per_frame_5=dm = max(-0.50, min(1.50, mid_att - 1.0)); q6 = 0.45 + 3.33 * dm;"
    elif ln.startswith("per_frame_6="):
        ln = "per_frame_6=dta = max(-0.40, min(1.50, treb_att - 1.0)); q7 = max(0.25, 0.9625 + 0.65 * dta);"
    elif ln.startswith("comp_14="):
        ln = "comp_14=`        float breathe = 1.0 / max(0.55, q5);"
    elif ln.startswith("comp_48="):
        ln = "comp_48=`                accum += phaseCol * prob * softEnv * 0.22 * q14;"
    elif ln.startswith("comp_54="):
        ln = "comp_54=`    float nuc = exp(-dot(p, p) * 160.0) * nucEnv * nucEnv * q7;"
    strong_lines.append(ln)

(presets_dir / "hydrogen_react_strong.milk").write_text("\n".join(strong_lines) + "\n", encoding="utf-8")

# 3) Controlled-still scratch presets at fixed t = 8.0 s (3d_z2 orbital) with forced bass_att = 1.0, 2.0, 3.0
ctrl_dir = scratch / "ctrl_stills"
ctrl_dir.mkdir(parents=True, exist_ok=True)
variants = {
    "current": base_lines,
    "half": half_lines,
    "strong": strong_lines,
}
for vname, vlines in variants.items():
    for bval in (1.0, 2.0, 3.0):
        out_lines = []
        for ln in vlines:
            if ln.startswith("per_frame_2="):
                ln = "per_frame_2=t = 8.0;"
            elif ln.startswith("per_frame_4="):
                ln = ln.replace("bass_att", f"{bval:.1f}")
            elif ln.startswith("per_frame_5="):
                ln = ln.replace("mid_att", "1.0")
            elif ln.startswith("per_frame_6="):
                ln = ln.replace("treb_att", "1.0")
            out_lines.append(ln)
        (ctrl_dir / f"ctrl_{vname}_b{int(bval)}.milk").write_text("\n".join(out_lines) + "\n", encoding="utf-8")

print("Wrote hydrogen_react_half.milk, hydrogen_react_strong.milk, and 9 controlled-still presets.")
