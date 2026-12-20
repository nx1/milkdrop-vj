import math, pathlib, re, shutil, struct, subprocess, sys, zlib

PY = sys.executable
EDITOR = r"%USERPROFILE%\Desktop\antigravity\milkdrop_editor.py"
PRESETS = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\presets")
SCRATCH = pathlib.Path(r"%USERPROFILE%\.gemini\antigravity\brain\b3c79c8e-ea01-4202-839c-fa9ee8a11e67\scratch")
OUT = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen\stage1f_surge")
OUT.mkdir(parents=True, exist_ok=True)

# 1. Rename hydrogen_react_half.milk -> hydrogen_atom_orbitals_pulse.milk (UNCHANGED, cap stays 3.15)
old_half = PRESETS / "hydrogen_react_half.milk"
pulse_path = PRESETS / "hydrogen_atom_orbitals_pulse.milk"
if old_half.exists():
    shutil.copy2(old_half, pulse_path)
    old_half.unlink()
    print(f"Renamed {old_half.name} -> {pulse_path.name} (unchanged, cap=3.15)")

# 2. Build hydrogen_atom_orbitals_surge.milk from hydrogen_react_strong.milk
#    Fix: compute C^2 outer fade on unscaled 3D radius s_rad = length(float3(p, z)) so it reaches
#    exact 0.0 smoothly at r_outer = 0.80 regardless of q5 expansion, and fade glow boost (q14)
#    toward 1.0 at the outer edge.
old_strong = PRESETS / "hydrogen_react_strong.milk"
surge_path = PRESETS / "hydrogen_atom_orbitals_surge.milk"
src_text = old_strong.read_text(encoding="utf-8") if old_strong.exists() else surge_path.read_text(encoding="utf-8")
lines = src_text.splitlines()

new_lines = []
for ln in lines:
    if ln.startswith("comp_43="):
        # Scale outer fade with radius scale (s_rad = length(float3(p, z)) = r3 * q5)
        new_lines.append("comp_43=`                float s_rad = length(float3(p, z));")
        new_lines.append("comp_44=`                float edge = 1.0 - smoothstep(0.38, r_outer, s_rad);")
    elif ln.startswith("comp_44="):
        new_lines.append("comp_45=`                float softEnv = edge * edge;")
    elif ln.startswith("comp_45="):
        new_lines.append("comp_46=`                float3 colPos = float3(0.10, 0.72, 1.00);")
    elif ln.startswith("comp_46="):
        new_lines.append("comp_47=`                float3 colNeg = float3(1.00, 0.28, 0.62);")
    elif ln.startswith("comp_47="):
        new_lines.append("comp_48=`                float3 phaseCol = (psi >= 0.0) ? colPos : colNeg;")
    elif ln.startswith("comp_48="):
        # Fade glow boost q14 smoothly out to 1.0 toward the outer edge
        new_lines.append("comp_49=`                float glowBoost = 1.0 + (q14 - 1.0) * edge;")
        new_lines.append("comp_50=`                accum += phaseCol * prob * softEnv * 0.22 * glowBoost;")
    elif ln.startswith("comp_"):
        m = re.match(r"comp_(\d+)=(.*)", ln)
        idx = int(m.group(1))
        if idx >= 49:
            new_lines.append(f"comp_{idx + 2}={m.group(2)}")
        else:
            new_lines.append(ln)
    else:
        new_lines.append(ln)

surge_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
if old_strong.exists():
    old_strong.unlink()
print(f"Wrote {surge_path.name} (and removed old hydrogen_react_strong.milk)")

# 3. Verify radial luminance profile of NEW Surge at bass_att = 1, 2, 3, 4 (t=8.0s)
def read_png(path):
    data = pathlib.Path(path).read_bytes()
    pos = 8; idat = bytearray(); w = h = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ct = data[pos+4:pos+8]; ch = data[pos+8:pos+8+length]; pos += 12 + length
        if ct == b"IHDR": w, h = struct.unpack(">II", ch[:8])
        elif ct == b"IDAT": idat.extend(ch)
    raw = zlib.decompress(bytes(idat))
    out = bytearray(w * h * 3)
    stride = w * 3; idx = 0
    for y in range(h):
        idx += 1; out[y*stride:(y+1)*stride] = raw[idx:idx+stride]; idx += stride
    return w, h, out

def radial_profile(path, n_bins=50):
    w, h, rgb = read_png(path)
    cx, cy = w * 0.5, h * 0.5
    rad_scale = h * 0.5
    sums = [0.0] * n_bins; cnts = [0] * n_bins
    for y in range(h):
        dy = (y + 0.5 - cy) / rad_scale; dy2 = dy * dy; row = y * w * 3
        for x in range(w):
            dx = (x + 0.5 - cx) / rad_scale
            r = math.sqrt(dx * dx + dy2)
            if r < 1.0:
                b = min(n_bins - 1, int(r * n_bins))
                o = row + x * 3
                sums[b] += (0.2126 * rgb[o] + 0.7152 * rgb[o+1] + 0.0722 * rgb[o+2]) / 255.0
                cnts[b] += 1
    prof = [sums[i] / max(1, cnts[i]) for i in range(n_bins)]
    dr = 1.0 / n_bins
    max_slope = 0.0; max_slope_r = 0.0
    for i in range(32, 43):
        sl = abs(prof[i+1] - prof[i]) / dr
        if sl > max_slope: max_slope, max_slope_r = sl, (i + 0.5) * dr
    return prof, max_slope, max_slope_r

old_ref = {
    1: (79.90, 0.0305),
    2: (71.75, 0.0615),
    3: (71.73, 0.0736),
    4: (71.73, 0.0736),
}
print("\n=== NEW SURGE RADIAL LUMINANCE PROFILE (t=8.0s, r in [0..1.0], step=0.02) ===")
for bval in (1.0, 2.0, 3.0, 4.0):
    out_l = []
    for ln in new_lines:
        if ln.startswith("per_frame_2="): ln = "per_frame_2=t = 8.0;"
        elif ln.startswith("per_frame_4="): ln = ln.replace("bass_att", f"{bval:.1f}")
        elif ln.startswith("per_frame_5="): ln = ln.replace("mid_att", "1.0")
        elif ln.startswith("per_frame_6="): ln = ln.replace("treb_att", "1.0")
        out_l.append(ln)
    p_milk = SCRATCH / f"new_surge_b{int(bval)}.milk"
    p_png = OUT / f"new_surge_b{int(bval)}.png"
    p_milk.write_text("\n".join(out_l) + "\n", encoding="utf-8")
    proc = subprocess.run([PY, EDITOR, str(p_milk), "--verify-seconds", "1.2", "--max-seconds", "20",
                           "--audio-stimulus", "silence", "--save-png", str(p_png)], capture_output=True, text=True)
    assert proc.returncode == 0
    pb = float(re.search(r"pure_black_pct=([0-9.]+)%", proc.stdout).group(1))
    lu = float(re.search(r"mean_luma=([0-9.]+)", proc.stdout).group(1))
    prof, ms, msr = radial_profile(p_png)
    ref_pb, ref_lu = old_ref[int(bval)]
    d_lu = 100.0 * (lu - ref_lu) / ref_lu
    d_nz = 100.0 * ((100.0 - pb) - (100.0 - ref_pb)) / (100.0 - ref_pb)
    outer_str = " ".join(f"{prof[i]:.4f}" for i in range(34, 43))
    print(f"bass_att={bval:.0f} | black={pb:5.2f}% (d_nz={d_nz:+5.1f}%) luma={lu:.4f} (d_lu={d_lu:+5.1f}%) | "
          f"max_outer_slope={ms:.4f} at r={msr:.2f} | r=0.68..0.84: [{outer_str}]")
