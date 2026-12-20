import math, pathlib, re, struct, subprocess, sys, zlib

PY = sys.executable
EDITOR = r"%USERPROFILE%\Desktop\antigravity\milkdrop_editor.py"
PRESETS = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\presets")
SCRATCH = pathlib.Path(r"%USERPROFILE%\.gemini\antigravity\brain\b3c79c8e-ea01-4202-839c-fa9ee8a11e67\scratch")
OUT = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen\stage1f_surge")
OUT.mkdir(parents=True, exist_ok=True)

# Rebuild hydrogen_atom_orbitals_surge.milk from locked Calm (hydrogen_atom_orbitals.milk)
# Key fix:
#   q15 = max(0.0, db / 1.30)  (0.0 at bass_att <= 1.0, 1.0 at bass_att >= 2.30)
#   scrEdge = 1.0 - smoothstep(0.62, r_outer, s_rad)
#   rimFade = lerp(1.0, scrEdge, q15)
#   softEnv = edge * edge * rimFade * rimFade
#   glowBoost = 1.0 + (q14 - 1.0) * rimFade
# At bass_att=1.0: db=0 -> q5=1.0225, q14=1.0, q15=0.0 -> rimFade=1.0, glowBoost=1.0 -> PIXEL-IDENTICAL TO CALM!
# At bass_att>1.0: interior r < 0.62 has scrEdge=1.0 (0% interior luma loss!), while 0.62..0.80 smoothly tapers to exact 0.0!
base_lines = (PRESETS / "hydrogen_atom_orbitals.milk").read_text(encoding="utf-8").splitlines()
surge_lines = []
for ln in base_lines:
    if ln.startswith("wave_0_per_point14="):
        surge_lines.append("wave_0_per_point14=rad3 = (0.04 + r_shell * pow(min(1.0, lobe * 1.15), 0.72)) * q5;")
    elif ln.startswith("wave_1_per_point14="):
        surge_lines.append("wave_1_per_point14=rad3 = (0.04 + r_shell * pow(min(1.0, lobe * 1.15), 0.72)) * q5;")
    elif ln.startswith("per_frame_4="):
        surge_lines.append("per_frame_4=db = max(-0.45, min(1.30, bass_att - 1.0)); q5 = 1.0225 * (1.0 + 0.22 * db); q14 = 1.0 + 0.35 * db; q15 = max(0.0, db / 1.30);")
    elif ln.startswith("per_frame_5="):
        surge_lines.append("per_frame_5=dm = max(-0.50, min(1.50, mid_att - 1.0)); q6 = 0.45 + 3.33 * dm;")
    elif ln.startswith("per_frame_6="):
        surge_lines.append("per_frame_6=dta = max(-0.40, min(1.50, treb_att - 1.0)); q7 = max(0.25, 0.9625 + 0.65 * dta);")
    elif ln.startswith("comp_14="):
        surge_lines.append("comp_14=`        float breathe = 1.0 / max(0.55, q5);")
    elif ln.startswith("comp_44="):
        surge_lines.append("comp_44=`                float s_rad = length(float3(p, z));")
        surge_lines.append("comp_45=`                float scrEdge = 1.0 - smoothstep(0.62, r_outer, s_rad);")
        surge_lines.append("comp_46=`                float rimFade = lerp(1.0, scrEdge, q15);")
        surge_lines.append("comp_47=`                float softEnv = edge * edge * rimFade * rimFade;")
    elif ln.startswith("comp_48="):
        surge_lines.append("comp_51=`                float glowBoost = 1.0 + (q14 - 1.0) * rimFade;")
        surge_lines.append("comp_52=`                accum += phaseCol * prob * softEnv * 0.22 * glowBoost;")
    elif ln.startswith("comp_54="):
        surge_lines.append("comp_58=`    float nuc = exp(-dot(p, p) * 160.0) * nucEnv * nucEnv * q7;")
    elif ln.startswith("comp_"):
        m = re.match(r"comp_(\d+)=(.*)", ln)
        idx = int(m.group(1))
        if 45 <= idx < 48:
            surge_lines.append(f"comp_{idx + 3}={m.group(2)}")
        elif idx >= 49:
            surge_lines.append(f"comp_{idx + 4}={m.group(2)}")
        else:
            surge_lines.append(ln)
    else:
        surge_lines.append(ln)

surge_path = PRESETS / "hydrogen_atom_orbitals_surge.milk"
surge_path.write_text("\n".join(surge_lines) + "\n", encoding="utf-8")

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

def write_png(path, w, h, rgb):
    scan = bytearray(); rb = w * 3
    for y in range(h):
        scan.append(0); scan.extend(rgb[y*rb:(y+1)*rb])
    def chunk(t, d):
        return struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    pathlib.Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(scan), 6)) + chunk(b"IEND", b""))

def downsample_2x(w, h, rgb):
    nw, nh = w // 2, h // 2
    out = bytearray(nw * nh * 3)
    for y in range(nh):
        r0 = (2*y)*w*3; r1 = (2*y+1)*w*3; dst = y*nw*3
        for x in range(nw):
            o0 = r0 + 2*x*3; o1 = r1 + 2*x*3; d = dst + x*3
            for c in range(3):
                out[d+c] = (rgb[o0+c] + rgb[o0+3+c] + rgb[o1+c] + rgb[o1+3+c]) >> 2
    return nw, nh, out

FONT = {
    'A':[0x0E,0x11,0x11,0x1F,0x11,0x11,0x11],'B':[0x1E,0x11,0x11,0x1E,0x11,0x11,0x1E],'C':[0x0E,0x11,0x10,0x10,0x10,0x11,0x0E],
    'D':[0x1C,0x12,0x11,0x11,0x11,0x12,0x1C],'E':[0x1F,0x10,0x10,0x1E,0x10,0x10,0x1F],'F':[0x1F,0x10,0x10,0x1E,0x10,0x10,0x10],
    'G':[0x0E,0x11,0x10,0x17,0x11,0x11,0x0F],'H':[0x11,0x11,0x11,0x1F,0x11,0x11,0x11],'I':[0x0E,0x04,0x04,0x04,0x04,0x04,0x0E],
    'K':[0x11,0x12,0x14,0x18,0x14,0x12,0x11],'L':[0x10,0x10,0x10,0x10,0x10,0x10,0x1F],'M':[0x11,0x1B,0x15,0x15,0x11,0x11,0x11],
    'N':[0x11,0x19,0x15,0x13,0x11,0x11,0x11],'O':[0x0E,0x11,0x11,0x11,0x11,0x11,0x0E],'P':[0x1E,0x11,0x11,0x1E,0x10,0x10,0x10],
    'R':[0x1E,0x11,0x11,0x1E,0x14,0x12,0x11],'S':[0x0F,0x10,0x10,0x0E,0x01,0x01,0x1E],'T':[0x1F,0x04,0x04,0x04,0x04,0x04,0x04],
    'U':[0x11,0x11,0x11,0x11,0x11,0x11,0x0E],'V':[0x11,0x11,0x11,0x11,0x11,0x0A,0x04],'W':[0x11,0x11,0x11,0x15,0x15,0x1B,0x11],
    'X':[0x11,0x11,0x0A,0x04,0x0A,0x11,0x11],'0':[0x0E,0x11,0x13,0x15,0x19,0x11,0x0E],'1':[0x04,0x0C,0x04,0x04,0x04,0x04,0x0E],
    '2':[0x0E,0x11,0x01,0x02,0x04,0x08,0x1F],'3':[0x1E,0x01,0x01,0x0E,0x01,0x01,0x1E],'4':[0x02,0x06,0x0A,0x12,0x1F,0x02,0x02],
    '5':[0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E],'6':[0x06,0x08,0x10,0x1E,0x11,0x11,0x0E],'7':[0x1F,0x01,0x02,0x04,0x08,0x08,0x08],
    '8':[0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E],'9':[0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C],'.':[0x00,0x00,0x00,0x00,0x00,0x0C,0x0C],
    '=':[0x00,0x00,0x1F,0x00,0x1F,0x00,0x00],'%':[0x18,0x19,0x02,0x04,0x08,0x13,0x03],' ':[0x00,0x00,0x00,0x00,0x00,0x00,0x00],
    '(':[0x02,0x04,0x08,0x08,0x08,0x04,0x02],')':[0x08,0x04,0x02,0x02,0x02,0x04,0x08],'-':[0x00,0x00,0x00,0x1F,0x00,0x00,0x00],
}
def draw_text(buf, bw, bh, x0, y0, text, color=(235,240,245), scale=2):
    cx = x0
    for ch in text.upper():
        g = FONT.get(ch, FONT[' '])
        for ry, bits in enumerate(g):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    for sy in range(scale):
                        py = y0 + ry * scale + sy
                        if 0 <= py < bh:
                            for sx in range(scale):
                                px = cx + rx * scale + sx
                                if 0 <= px < bw:
                                    o = (py * bw + px) * 3; buf[o:o+3] = bytes(color)
        cx += 6 * scale

def analyze_radial(path, n_bins=50):
    w, h, rgb = read_png(path)
    cx, cy = w * 0.5, h * 0.5; rad_scale = h * 0.5
    sums = [0.0]*n_bins; cnts = [0]*n_bins
    in_sum = 0.0; in_cnt = 0
    out_sum = 0.0; out_cnt = 0
    tot_sum = 0.0; nz = 0; peak_lum = 0.0
    for y in range(h):
        dy = (y + 0.5 - cy) / rad_scale; dy2 = dy * dy; row = y * w * 3
        for x in range(w):
            dx = (x + 0.5 - cx) / rad_scale; r = math.sqrt(dx*dx + dy2)
            o = row + x * 3
            r_, g_, b_ = rgb[o], rgb[o+1], rgb[o+2]
            if r_ or g_ or b_: nz += 1
            lum = (0.2126*r_ + 0.7152*g_ + 0.0722*b_) / 255.0
            tot_sum += lum
            if lum > peak_lum: peak_lum = lum
            if r < 0.56:
                in_sum += lum; in_cnt += 1
            elif r < 0.80:
                out_sum += lum; out_cnt += 1
            if r < 1.0:
                b = min(n_bins - 1, int(r * n_bins))
                sums[b] += lum; cnts[b] += 1
    prof = [sums[i]/max(1,cnts[i]) for i in range(n_bins)]
    dr = 1.0 / n_bins; ms = 0.0; msr = 0.0
    for i in range(32, 43):
        sl = abs(prof[i+1] - prof[i]) / dr
        if sl > ms: ms, msr = sl, (i + 0.5) * dr
    n_px = w * h
    return {
        "black_pct": 100.0 * (n_px - nz) / n_px,
        "luma": tot_sum / n_px,
        "in_luma": in_sum / max(1, in_cnt),
        "out_luma": out_sum / max(1, out_cnt),
        "peak_lum": peak_lum,
        "max_slope": ms,
        "norm_slope": ms / max(1e-6, peak_lum),
        "max_slope_r": msr,
        "outer_bins": [prof[i] for i in range(34, 43)],
        "w": w, "h": h, "rgb": rgb,
    }

# Render Surge v2 at bass_att = 1, 2, 3, 4
surge_pngs = {}
for bval in (1.0, 2.0, 3.0, 4.0):
    out_l = []
    for ln in surge_lines:
        if ln.startswith("per_frame_2="): ln = "per_frame_2=t = 8.0;"
        elif ln.startswith("per_frame_4="): ln = ln.replace("bass_att", f"{bval:.1f}")
        elif ln.startswith("per_frame_5="): ln = ln.replace("mid_att", "1.0")
        elif ln.startswith("per_frame_6="): ln = ln.replace("treb_att", "1.0")
        out_l.append(ln)
    p_milk = SCRATCH / f"surge_v2_b{int(bval)}.milk"
    p_png = OUT / f"surge_v2_b{int(bval)}.png"
    p_milk.write_text("\n".join(out_l) + "\n", encoding="utf-8")
    proc = subprocess.run([PY, EDITOR, str(p_milk), "--verify-seconds", "1.2", "--max-seconds", "20",
                           "--audio-stimulus", "silence", "--save-png", str(p_png)], capture_output=True, text=True)
    assert proc.returncode == 0
    surge_pngs[int(bval)] = p_png

# Compare Calm, Pulse, Old Strong, and New Surge at bass_att = 1, 2, 3
ctrl_dir = SCRATCH / "ctrl_stills"
print("=== SPLIT LUMA (r<0.56 vs 0.56..0.80) & NORMALIZED OUTER SLOPE (slope / peak_luma) ===")
print(f"{'Variant':12s} | {'B':>1s} | {'black%':>6s} | {'luma':>6s} | {'in<0.56':>7s} | {'0.56-80':>7s} | {'peakL':>5s} | {'slope/pk':>8s} | {'r=0.74..0.82':>26s}")
print("-" * 102)
for vname, getter in [
    ("Calm",       lambda b: ctrl_dir / f"ctrl_current_b{b}.png"),
    ("Pulse",      lambda b: ctrl_dir / f"ctrl_half_b{b}.png"),
    ("OldStrong",  lambda b: OUT / f"old_strong_b{b}.png"),
    ("NewSurge",   lambda b: surge_pngs[b]),
]:
    for b in (1, 2, 3):
        st = analyze_radial(getter(b))
        ob = " ".join(f"{x:.4f}" for x in st["outer_bins"][3:8])
        print(f"{vname:12s} | {b:1d} | {st['black_pct']:6.2f} | {st['luma']:6.4f} | {st['in_luma']:7.4f} | {st['out_luma']:7.4f} | {st['peak_lum']:5.3f} | {st['norm_slope']:8.4f} | [{ob}]")

# Pixel-by-pixel diff of NewSurge(b=1) vs Calm(b=1)
w, h, rgb_calm = read_png(ctrl_dir / "ctrl_current_b1.png")
_, _, rgb_surge1 = read_png(surge_pngs[1])
diff_px = 0; max_diff = 0
diff_buf = bytearray(w * h * 3)
for i in range(0, len(rgb_calm), 3):
    dr = abs(rgb_calm[i] - rgb_surge1[i])
    dg = abs(rgb_calm[i+1] - rgb_surge1[i+1])
    db = abs(rgb_calm[i+2] - rgb_surge1[i+2])
    if dr or dg or db:
        diff_px += 1
        md = max(dr, dg, db)
        if md > max_diff: max_diff = md
        diff_buf[i] = min(255, dr * 16)
        diff_buf[i+1] = min(255, dg * 16)
        diff_buf[i+2] = min(255, db * 16)
write_png(OUT / "surge_vs_calm_b1_diff.png", w, h, diff_buf)
print(f"\nREST-STATE DIFF (NewSurge B=1 vs Calm B=1): differing_pixels={diff_px}, max_channel_diff={max_diff} -> surge_vs_calm_b1_diff.png")

# Rebuild 4x brightness before/after and 3x3 stills with NewSurge v2
tw, th, lbl_h, gap = 640, 360, 28, 8
cw4 = 2 * tw + 3 * gap; ch4 = th + lbl_h + 2 * gap
buf4 = bytearray(cw4 * ch4 * 3)
for i in range(0, len(buf4), 3): buf4[i:i+3] = b"\x16\x18\x1e"
for idx, (lbl, fp) in enumerate([("OLD STRONG B=3 (4X BRIGHTNESS)", OUT / "old_strong_b3.png"),
                                  ("NEW SURGE B=3 (4X BRIGHTNESS)", surge_pngs[3])]):
    w, h, rgb = read_png(fp)
    boosted = bytearray(min(255, b * 4) for b in rgb)
    dw, dh, drgb = downsample_2x(w, h, boosted)
    ox = gap + idx * (tw + gap); oy = gap
    for y in range(dh):
        buf4[((oy+y)*cw4+ox)*3 : ((oy+y)*cw4+ox+dw)*3] = drgb[y*dw*3 : (y+1)*dw*3]
    draw_text(buf4, cw4, ch4, ox + 8, oy + th + 6, lbl, scale=2)
write_png(OUT / "surge_4x_brightness_before_after.png", cw4, ch4, buf4)

gcw = 3 * tw + 4 * gap; gch = 3 * (th + lbl_h) + 4 * gap
grid = bytearray(gcw * gch * 3)
for i in range(0, len(grid), 3): grid[i:i+3] = b"\x16\x18\x1e"
for ri, (rname, getter) in enumerate([
    ("CALM",  lambda b: ctrl_dir / f"ctrl_current_b{b}.png"),
    ("PULSE", lambda b: ctrl_dir / f"ctrl_half_b{b}.png"),
    ("SURGE", lambda b: surge_pngs[b]),
]):
    for ci, b in enumerate((1, 2, 3)):
        st = analyze_radial(getter(b))
        dw, dh, drgb = downsample_2x(st["w"], st["h"], st["rgb"])
        ox = gap + ci * (tw + gap); oy = gap + ri * (th + lbl_h + gap)
        for y in range(dh):
            grid[((oy+y)*gcw+ox)*3 : ((oy+y)*gcw+ox+dw)*3] = drgb[y*dw*3 : (y+1)*dw*3]
        draw_text(grid, gcw, gch, ox + 8, oy + th + 6, f"{rname} B={b}.0  BLK={st['black_pct']:.1f}%  L={st['luma']:.3f}", scale=2)
write_png(OUT / "stage1f_controlled_calm_pulse_surge.png", gcw, gch, grid)
print("Updated surge_4x_brightness_before_after.png and stage1f_controlled_calm_pulse_surge.png")
