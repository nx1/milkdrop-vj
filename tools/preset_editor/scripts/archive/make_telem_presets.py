import pathlib

src = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\presets\hydrogen_atom_orbitals.milk").read_text(encoding="utf-8")
scratch = pathlib.Path(r"%USERPROFILE%\.gemini\antigravity\brain\b3c79c8e-ea01-4202-839c-fa9ee8a11e67\scratch")

# Helper: inject 12x4 top-left telemetry strip into comp shader (uv.y < 4/720, uv.x < 12/1280)
# Encodes bass_att/4 (x 0..3), mid_att/4 (x 4..7), treb_att/4 (x 8..11) in 16-bit (R,G) with B=1.0 sentinel.
telem_snippet = [
    "comp_60=`    if (uv.y < 0.0056 && uv.x < 0.0094)",
    "comp_61=`    {",
    "comp_62=`        float px_x = uv.x * texsize.x;",
    "comp_63=`        float tv = (px_x < 4.0) ? (bass_att * 0.25) : ((px_x < 8.0) ? (mid_att * 0.25) : (treb_att * 0.25));",
    "comp_64=`        float sc = clamp(tv, 0.0, 0.99998) * 255.0;",
    "comp_65=`        ret = float3(floor(sc) / 255.0, frac(sc), 1.0);",
    "comp_66=`    }",
    "comp_67=`}",
]

lines = src.splitlines()
assert lines[-1].strip() == "comp_60=`}"
cur_lines = lines[:-1] + telem_snippet
(scratch / "hydrogen_telem_current.milk").write_text("\n".join(cur_lines) + "\n", encoding="utf-8")

# Build stronger reactivity proposal (identical at bass_att=mid_att=treb_att=1.0 silence!)
strong_lines = []
for ln in cur_lines:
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

(scratch / "hydrogen_telem_stronger.milk").write_text("\n".join(strong_lines) + "\n", encoding="utf-8")
print("Generated hydrogen_telem_current.milk and hydrogen_telem_stronger.milk")
