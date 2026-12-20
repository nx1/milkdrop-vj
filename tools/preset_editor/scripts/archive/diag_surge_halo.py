import math, pathlib, re, struct, subprocess, sys, zlib

PY = sys.executable
EDITOR = r"%USERPROFILE%\Desktop\antigravity\milkdrop_editor.py"
PRESETS = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\presets")
SCRATCH = pathlib.Path(r"%USERPROFILE%\.gemini\antigravity\brain\b3c79c8e-ea01-4202-839c-fa9ee8a11e67\scratch")
OUT = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen\stage1f_surge")
OUT.mkdir(parents=True, exist_ok=True)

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
    """Mean luminance vs normalized circular radius r in [0, 1.0] (where 1.0 = half-height = 360px)."""
    w, h, rgb = read_png(path)
    cx, cy = w * 0.5, h * 0.5
    rad_scale = h * 0.5  # |p|=1.0 touches top/bottom edges
    sums = [0.0] * n_bins
    cnts = [0] * n_bins
    for y in range(h):
        dy = (y + 0.5 - cy) / rad_scale
        dy2 = dy * dy
        row = y * w * 3
        for x in range(w):
            dx = (x + 0.5 - cx) / rad_scale
            r = math.sqrt(dx * dx + dy2)
            if r < 1.0:
                b = int(r * n_bins)
                if b >= n_bins: b = n_bins - 1
                o = row + x * 3
                lum = (0.2126 * rgb[o] + 0.7152 * rgb[o+1] + 0.0722 * rgb[o+2]) / 255.0
                sums[b] += lum
                cnts[b] += 1
    prof = [sums[i] / max(1, cnts[i]) for i in range(n_bins)]
    # Largest absolute slope in outer 20% of active range (r in [0.64, 0.84], bins 32..42 -> dr = 0.02)
    dr = 1.0 / n_bins
    max_slope = 0.0
    max_slope_r = 0.0
    for i in range(32, 43):
        sl = abs(prof[i+1] - prof[i]) / dr
        if sl > max_slope:
            max_slope = sl
            max_slope_r = (i + 0.5) * dr
    return prof, max_slope, max_slope_r

# Generate controlled t=8.0s presets for OLD strong at bass_att = 1, 2, 3, 4
base_lines = (PRESETS / "hydrogen_react_strong.milk").read_text(encoding="utf-8").splitlines()
print("=== OLD STRONG RADIAL LUMINANCE PROFILE (t=8.0s, r in [0..1.0], step=0.02) ===")
for bval in (1.0, 2.0, 3.0, 4.0):
    out_l = []
    for ln in base_lines:
        if ln.startswith("per_frame_2="): ln = "per_frame_2=t = 8.0;"
        elif ln.startswith("per_frame_4="): ln = ln.replace("bass_att", f"{bval:.1f}")
        elif ln.startswith("per_frame_5="): ln = ln.replace("mid_att", "1.0")
        elif ln.startswith("per_frame_6="): ln = ln.replace("treb_att", "1.0")
        out_l.append(ln)
    p_milk = SCRATCH / f"old_strong_b{int(bval)}.milk"
    p_png = OUT / f"old_strong_b{int(bval)}.png"
    p_milk.write_text("\n".join(out_l) + "\n", encoding="utf-8")
    proc = subprocess.run([PY, EDITOR, str(p_milk), "--verify-seconds", "1.2", "--max-seconds", "20",
                           "--audio-stimulus", "silence", "--save-png", str(p_png)], capture_output=True, text=True)
    assert proc.returncode == 0
    m_pb = re.search(r"pure_black_pct=([0-9.]+)%", proc.stdout)
    m_lu = re.search(r"mean_luma=([0-9.]+)", proc.stdout)
    prof, ms, msr = radial_profile(p_png)
    # Print outer region r=0.60..0.88 (bins 30..44)
    outer_str = " ".join(f"{prof[i]:.4f}" for i in range(34, 43))
    print(f"bass_att={bval:.0f} | black={float(m_pb.group(1)):5.2f}% luma={float(m_lu.group(1)):.4f} | "
          f"max_outer_slope={ms:.4f} at r={msr:.2f} | r=0.68..0.84: [{outer_str}]")
