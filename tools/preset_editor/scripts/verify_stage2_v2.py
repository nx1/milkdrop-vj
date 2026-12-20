import os
import csv, math, pathlib, re, struct, subprocess, sys, zlib

PY = sys.executable
TOOLS_DIR = pathlib.Path(__file__).resolve().parents[1]
EDITOR = os.environ.get("MILKDROP_EDITOR_PY", str(TOOLS_DIR / "milkdrop_editor.py"))
PRESET = pathlib.Path(os.environ.get("STAGE2_PRESET_PATH", str(TOOLS_DIR / "wip" / "nx1_freq_percentile_32bpm.milk")))
SCRATCH = pathlib.Path(os.environ.get("PRESET_EDITOR_OUT", str(TOOLS_DIR / "out" / "stage2_v2_tmp")))
SCRATCH.mkdir(parents=True, exist_ok=True)
OUT_DIR = pathlib.Path(os.environ.get("STAGE2_OUT_DIR", str(TOOLS_DIR / "out" / "stage2_v2")))
OUT_DIR.mkdir(parents=True, exist_ok=True)
WAV_PATH = os.environ.get("MILKDROP_TEST_WAV", "")

# 5x7 font (complete A-Z, 0-9, punctuation)
FONT = {
    'A': [0x0E,0x11,0x11,0x1F,0x11,0x11,0x11], 'B': [0x1E,0x11,0x11,0x1E,0x11,0x11,0x1E],
    'C': [0x0E,0x11,0x10,0x10,0x10,0x11,0x0E], 'D': [0x1C,0x12,0x11,0x11,0x11,0x12,0x1C],
    'E': [0x1F,0x10,0x10,0x1E,0x10,0x10,0x1F], 'F': [0x1F,0x10,0x10,0x1E,0x10,0x10,0x10],
    'G': [0x0E,0x11,0x10,0x17,0x11,0x11,0x0F], 'H': [0x11,0x11,0x11,0x1F,0x11,0x11,0x11],
    'I': [0x0E,0x04,0x04,0x04,0x04,0x04,0x0E], 'J': [0x07,0x02,0x02,0x02,0x12,0x12,0x0C],
    'K': [0x11,0x12,0x14,0x18,0x14,0x12,0x11], 'L': [0x10,0x10,0x10,0x10,0x10,0x10,0x1F],
    'M': [0x11,0x1B,0x15,0x15,0x11,0x11,0x11], 'N': [0x11,0x19,0x15,0x13,0x11,0x11,0x11],
    'O': [0x0E,0x11,0x11,0x11,0x11,0x11,0x0E], 'P': [0x1E,0x11,0x11,0x1E,0x10,0x10,0x10],
    'Q': [0x0E,0x11,0x11,0x11,0x15,0x12,0x0D], 'R': [0x1E,0x11,0x11,0x1E,0x14,0x12,0x11],
    'S': [0x0F,0x10,0x10,0x0E,0x01,0x01,0x1E], 'T': [0x1F,0x04,0x04,0x04,0x04,0x04,0x04],
    'U': [0x11,0x11,0x11,0x11,0x11,0x11,0x0E], 'V': [0x11,0x11,0x11,0x11,0x11,0x0A,0x04],
    'W': [0x11,0x11,0x11,0x15,0x15,0x1B,0x11], 'X': [0x11,0x11,0x0A,0x04,0x0A,0x11,0x11],
    'Y': [0x11,0x11,0x0A,0x04,0x04,0x04,0x04], 'Z': [0x1F,0x01,0x02,0x04,0x08,0x10,0x1F],
    '0': [0x0E,0x11,0x13,0x15,0x19,0x11,0x0E], '1': [0x04,0x0C,0x04,0x04,0x04,0x04,0x0E],
    '2': [0x0E,0x11,0x01,0x02,0x04,0x08,0x1F], '3': [0x1E,0x01,0x01,0x0E,0x01,0x01,0x1E],
    '4': [0x02,0x06,0x0A,0x12,0x1F,0x02,0x02], '5': [0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E],
    '6': [0x06,0x08,0x10,0x1E,0x11,0x11,0x0E], '7': [0x1F,0x01,0x02,0x04,0x08,0x08,0x08],
    '8': [0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E], '9': [0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C],
    '.': [0x00,0x00,0x00,0x00,0x00,0x0C,0x0C], ':': [0x00,0x0C,0x0C,0x00,0x0C,0x0C,0x00],
    '=': [0x00,0x00,0x1F,0x00,0x1F,0x00,0x00], '%': [0x18,0x19,0x02,0x04,0x08,0x13,0x03],
    '-': [0x00,0x00,0x00,0x1F,0x00,0x00,0x00], '+': [0x00,0x04,0x04,0x1F,0x04,0x04,0x00],
    ' ': [0x00,0x00,0x00,0x00,0x00,0x00,0x00], '/': [0x01,0x02,0x02,0x04,0x08,0x08,0x10],
    '(': [0x02,0x04,0x08,0x08,0x08,0x04,0x02], ')': [0x08,0x04,0x02,0x02,0x02,0x04,0x08],
    '|': [0x04,0x04,0x04,0x04,0x04,0x04,0x04], ',': [0x00,0x00,0x00,0x00,0x04,0x04,0x08],
}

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

def draw_text(buf, bw, bh, x0, y0, text, color=(235, 240, 245), scale=2):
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
                                    off = (py * bw + px) * 3
                                    buf[off:off+3] = bytes(color)
        cx += 6 * scale

def decode_band_png(path, n_bands=10):
    w, h, rgb = read_png(path)
    row_y = h // 2
    vals = []
    for i in range(n_bands):
        x = int(((i + 0.5) / n_bands) * w)
        off = (row_y * w + x) * 3
        vals.append((rgb[off] + rgb[off+1] / 255.0) / 255.0)
    return vals

# Build diagnostic copy of NEW preset reading 10 bands:
# 0..3 = p0..p3 (Low, Low-Mid, High-Mid, Treble)
# 4..7 = br0..br3 (per-band active/ready flags)
# 8 = is_active (global silence gate), 9 = stereo_ratio
src_lines = PRESET.read_text(encoding="utf-8").splitlines()
pre_comp = [ln for ln in src_lines if not ln.startswith("comp_")]
diag_comp = [
    "comp_1=`shader_body", "comp_2=`{",
    "comp_3=`    float b = floor(saturate(uv.x) * 10.0);",
    "comp_4=`    float v = 0.0;",
    "comp_5=`    v += q1*step(abs(b-0.0),0.25) + q2*step(abs(b-1.0),0.25) + q3*step(abs(b-2.0),0.25) + q4*step(abs(b-3.0),0.25);",
    "comp_6=`    v += q14*step(abs(b-4.0),0.25) + q15*step(abs(b-5.0),0.25) + q16*step(abs(b-6.0),0.25) + q17*step(abs(b-7.0),0.25);",
    "comp_7=`    v += q10*step(abs(b-8.0),0.25) + q13*step(abs(b-9.0),0.25);",
    "comp_8=`    float sc = clamp(v, 0.0, 0.99998) * 255.0;",
    "comp_9=`    ret = float3(floor(sc)/255.0, frac(sc), 1.0);",
    "comp_10=`}",
]
diag_pct = SCRATCH / "stage2_v2_diag_pct.milk"
diag_pct.write_text("\n".join(pre_comp + diag_comp) + "\n", encoding="utf-8")

def run_ed(preset_p, secs, stim, extra=None):
    cmd = [PY, EDITOR, str(preset_p), "--verify-seconds", str(secs), "--max-seconds", "35", "--audio-stimulus", stim]
    if extra: cmd.extend(extra)
    p = subprocess.run(cmd, capture_output=True, text=True)
    m_ram = re.search(r"peak_ram_mb=([0-9.]+)", p.stdout)
    m_gl = re.search(r"GL errors=(\d+)", p.stdout)
    m_fps = re.search(r"\(([0-9.]+) FPS\)", p.stdout)
    m_bands = re.search(r"BANDS\((\d+), sentinel_b=(\d+)\): (.+)", p.stdout)
    bands = [float(x.split("=")[1]) for x in m_bands.group(3).split(", ")] if m_bands else None
    assert p.returncode == 0, f"Run failed ({stim}): {p.stdout}\n{p.stderr}"
    return {"rc": p.returncode, "ram": float(m_ram.group(1)) if m_ram else 0.0,
            "gl": int(m_gl.group(1)) if m_gl else -1, "fps": float(m_fps.group(1)) if m_fps else 0.0,
            "bands": bands, "stdout": p.stdout}

print("=== 1. SILENCE GATE & STEADY TONES (PER-BAND FLOOR + 2% TIE TOLERANCE) ===")
print(f"{'Stimulus':20s} | {'Low(0)':>9s} | {'LMid(1)':>9s} | {'HMid(2)':>9s} | {'Treb(3)':>9s} | {'br0..3':>9s} | {'ram':>6s} | {'rc':>2s}")
print("-" * 92)
steady_stims = [
    ("silence", None),
    ("noise:-90dbfs", None),
    ("noise:-70dbfs", None),
    ("tone:100:1.0", "steady_100hz.png"),
    ("tone:700:1.0", "steady_700hz.png"),
    ("tone:3000:1.0", "steady_3000hz.png"),
    ("tone:8000:1.0", "steady_8000hz.png"),
]
steady_imgs = []
for stim, png_name in steady_stims:
    r = run_ed(diag_pct, 2.5, stim, ["--read-bands", "10"])
    b = r["bands"]
    br_str = "".join(str(int(round(x))) for x in b[4:8])
    print(f"{stim:20s} | {b[0]*100:8.1f}% | {b[1]*100:8.1f}% | {b[2]*100:8.1f}% | {b[3]*100:8.1f}% |    {br_str}   | {r['ram']:5.1f}M | {r['rc']:2d}")
    if png_name:
        out_p = OUT_DIR / png_name
        rc2 = run_ed(PRESET, 2.5, stim, ["--save-png", str(out_p)])
        steady_imgs.append((stim, out_p, b[0:4], b[4:8]))

# Build 2x2 steady-tones sheet with explicit Low | Low-Mid | High-Mid | Treble bar labels
tw, th, lbl_h, col_lbl_h, gap = 640, 360, 26, 20, 8
cw = 2 * tw + 3 * gap
ch = 2 * (th + col_lbl_h + lbl_h) + 3 * gap + 28
sheet = bytearray(cw * ch * 3)
for i in range(0, len(sheet), 3): sheet[i:i+3] = b"\x16\x18\x1e"
draw_text(sheet, cw, ch, gap + 4, 8, "STAGE 2 STEADY TONES (0-BASED: 0=LOW, 1=LOW-MID, 2=HIGH-MID, 3=TREBLE) - 2% TIE TOLERANCE", scale=2)
band_names = ["LOW", "LOW-MID", "HIGH-MID", "TREBLE"]
cx_norm = [0.23, 0.41, 0.59, 0.77]
for idx, (stim, fp, p4, br4) in enumerate(steady_imgs):
    w, h, rgb = read_png(fp)
    tl_nz = sum(1 for yy in range(16) for xx in range(16) if rgb[(yy*w+xx)*3] or rgb[(yy*w+xx)*3+1] or rgb[(yy*w+xx)*3+2])
    assert tl_nz == 0, f"Stray pixel in {fp}"
    dw, dh, drgb = downsample_2x(w, h, rgb)
    ri, ci = divmod(idx, 2)
    ox = gap + ci * (tw + gap)
    oy = 28 + gap + ri * (th + col_lbl_h + lbl_h + gap)
    for y in range(dh):
        sheet[((oy+y)*cw+ox)*3 : ((oy+y)*cw+ox+dw)*3] = drgb[y*dw*3 : (y+1)*dw*3]
    # Draw band names directly under each of the 4 bar centers
    for bi, bname in enumerate(band_names):
        bx = ox + int(cx_norm[bi] * tw) - (len(bname) * 6) // 2
        col = (130, 245, 160) if br4[bi] > 0.5 else (110, 150, 210)
        draw_text(sheet, cw, ch, bx, oy + th + 4, bname, color=col, scale=1)
    active_desc = ", ".join(f"{band_names[i]}={p4[i]*100:.0f}%" for i in range(4) if br4[i] > 0.5)
    draw_text(sheet, cw, ch, ox + 6, oy + th + col_lbl_h + 2, f"{stim.upper()} -> {active_desc}", scale=2)
write_png(OUT_DIR / "stage2_v2_steady_tones_sheet.png", cw, ch, sheet)
print("Saved stage2_v2_steady_tones_sheet.png")

print("\n=== 2. AM-MODULATED TONE (am:1000:1.875:1.0) — ONLY LOW-MID SHOULD SWEEP ===")
am_dir = OUT_DIR / "am_frames_v2"
am_dir.mkdir(parents=True, exist_ok=True)
am_diag_dir = SCRATCH / "am_diag_v2"
am_diag_dir.mkdir(parents=True, exist_ok=True)
am_times = [2.8125, 3.047, 3.281, 3.516, 3.750, 3.984, 4.219, 4.453]
sched_str = ",".join(f"{t:.4f}" for t in am_times)
r_am_clean = run_ed(PRESET, 4.7, "am:1000:1.875:1.0", ["--capture-schedule", sched_str, "--capture-dir", str(am_dir)])
r_am_diag = run_ed(diag_pct, 4.7, "am:1000:1.875:1.0", ["--capture-schedule", sched_str, "--capture-dir", str(am_diag_dir)])
print(f"AM clean: rc={r_am_clean['rc']}, GL={r_am_clean['gl']}, FPS={r_am_clean['fps']:.1f}, ram={r_am_clean['ram']:.1f}M")
am_vals = []
for fp in sorted(am_diag_dir.glob("cycle_*.png")):
    v = decode_band_png(fp, 10)
    br_s = "".join(str(int(round(x))) for x in v[4:8])
    print(f"  {fp.name}: Low={v[0]*100:4.1f}% Low-Mid={v[1]*100:5.1f}% High-Mid={v[2]*100:4.1f}% Treble={v[3]*100:4.1f}% | br={br_s}")
    am_vals.append(v)

# Build 4x2 AM sheet with explicit Low | Low-Mid | High-Mid | Treble bar labels
cols, rows = 4, 2
acw = cols * tw + (cols + 1) * gap
ach = rows * (th + col_lbl_h + lbl_h) + (rows + 1) * gap + 28
asheet = bytearray(acw * ach * 3)
for i in range(0, len(asheet), 3): asheet[i:i+3] = b"\x16\x18\x1e"
draw_text(asheet, acw, ach, gap + 4, 8, "AM 1 KHZ (1.875S PERIOD) - BAND 1 = LOW-MID (0-BASED: 0=LOW, 1=LOW-MID, 2=HIGH-MID, 3=TREBLE)", scale=2)
for idx, fp in enumerate(sorted(am_dir.glob("cycle_*.png"))[:8]):
    w, h, rgb = read_png(fp)
    tl_nz = sum(1 for yy in range(16) for xx in range(16) if rgb[(yy*w+xx)*3] or rgb[(yy*w+xx)*3+1] or rgb[(yy*w+xx)*3+2])
    assert tl_nz == 0
    pb = 100.0 * sum(1 for k in range(0, len(rgb), 3) if rgb[k]==0 and rgb[k+1]==0 and rgb[k+2]==0) / (w*h)
    dw, dh, drgb = downsample_2x(w, h, rgb)
    ri, ci = divmod(idx, cols)
    ox = gap + ci * (tw + gap)
    oy = 28 + gap + ri * (th + col_lbl_h + lbl_h + gap)
    for y in range(dh):
        asheet[((oy+y)*acw+ox)*3 : ((oy+y)*acw+ox+dw)*3] = drgb[y*dw*3 : (y+1)*dw*3]
    v = am_vals[idx]
    for bi, bname in enumerate(band_names):
        bx = ox + int(cx_norm[bi] * tw) - (len(bname) * 6) // 2
        col = (255, 220, 120) if v[4+bi] > 0.5 else (110, 150, 210)
        draw_text(asheet, acw, ach, bx, oy + th + 4, bname, color=col, scale=1)
    m = re.search(r"t([0-9.]+)s", fp.name)
    ts = m.group(1) if m else "?"
    draw_text(asheet, acw, ach, ox + 6, oy + th + col_lbl_h + 2, f"T={ts}S  LOW-MID={v[1]*100:.0f}%  BLK={pb:.1f}%", scale=2)
write_png(OUT_DIR / "stage2_v2_am_sweep_sheet.png", acw, ach, asheet)
print("Saved stage2_v2_am_sweep_sheet.png")

print("\n=== 3. STEREO TEST (L=100 Hz, R=3 kHz) — PER-FRAME RAW ENERGY LOG + ZOOMED RIBBON CROP ===")
# Use band_floor_probe.milk (which captures Sum, Left, Right, stereo_ratio across 14 bands) at 8 timestamps
st_diag_dir = SCRATCH / "stereo_energy_snaps"
st_diag_dir.mkdir(parents=True, exist_ok=True)
st_times = [0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8]
r_st_log = run_ed(TOOLS_DIR / "fixtures" / "band_floor_probe.milk", 2.0, "stereo:100:3000:0.8",
                  ["--capture-schedule", ",".join(f"{t:.1f}" for t in st_times), "--capture-dir", str(st_diag_dir)])
ns = [math.sqrt(8), math.sqrt(16), math.sqrt(61), math.sqrt(255)]
csv_path = OUT_DIR / "stereo_100_3000_energy.csv"
with csv_path.open("w", newline="", encoding="utf-8") as fh:
    w_csv = csv.writer(fh)
    w_csv.writerow(["t_s", "L_Low", "L_LMid", "L_HMid", "L_Treb", "R_Low", "R_LMid", "R_HMid", "R_Treb",
                    "Sum_Low", "Sum_LMid", "Sum_HMid", "Sum_Treb", "stereo_ratio"])
    for idx, fp in enumerate(sorted(st_diag_dir.glob("cycle_*.png"))):
        vals = decode_band_png(fp, 14)
        eS = [vals[i]*2.0*ns[i] for i in range(4)]
        eL = [vals[4+i]*2.0*ns[i] for i in range(4)]
        eR = [vals[8+i]*2.0*ns[i] for i in range(4)]
        # band_floor_probe divided stereo_rms/time_rms by 2.0 without the 0.5 factor inside reg02 -> divide by sqrt(2) for normalized ratio
        st_norm = (vals[12] * 2.0) / math.sqrt(2.0)
        w_csv.writerow([st_times[idx]] + [round(x, 5) for x in eL + eR + eS] + [round(st_norm, 4)])
        if idx in (0, 3, 7):
            print(f"  t={st_times[idx]:.1f}s | L=[{eL[0]:.3f}, {eL[1]:.4f}, {eL[2]:.4f}, {eL[3]:.4f}] "
                  f"| R=[{eR[0]:.4f}, {eR[1]:.4f}, {eR[2]:.3f}, {eR[3]:.4f}] | stereo_ratio={st_norm:.4f}")
print(f"Saved {csv_path} (ram={r_st_log['ram']:.1f}M, rc={r_st_log['rc']})")

# Clean preset screenshot on stereo:100:3000:0.8 + diag check + 2x zoomed stereo ribbons crop
r_st_pct = run_ed(diag_pct, 2.5, "stereo:100:3000:0.8", ["--read-bands", "10"])
sb = r_st_pct["bands"]
print(f"Stereo preset readout: Low={sb[0]*100:.1f}% LMid={sb[1]*100:.1f}% HMid={sb[2]*100:.1f}% Treb={sb[3]*100:.1f}% "
      f"| br={''.join(str(int(round(x))) for x in sb[4:8])} | stereo_ratio={sb[9]:.4f} (ram={r_st_pct['ram']:.1f}M)")

st_png = OUT_DIR / "test_stereo_100_3000_v2.png"
r_st_vis = run_ed(PRESET, 2.6, "stereo:100:3000:0.8", ["--save-png", str(st_png)])
print(f"Stereo clean visual: rc={r_st_vis['rc']}, GL={r_st_vis['gl']}, ram={r_st_vis['ram']:.1f}M")

# Create zoomed 2x crop of stereo ribbons region (x=210..1070, y=555..695) and verify distinct colors/positions
w, h, rgb = read_png(st_png)
x0, x1, y0, y1 = 210, 1070, 555, 695
cw0, ch0 = x1 - x0, y1 - y0
# Check peak RGB in upper band (y=568..612 -> v=0.79..0.85) vs lower band (y=622..668 -> v=0.86..0.93) and gap (y=614..620)
def band_color_stats(ya, yb):
    max_rgb = [0, 0, 0]; sum_rgb = [0, 0, 0]; nz = 0
    for yy in range(ya, yb):
        for xx in range(x0, x1):
            o = (yy * w + xx) * 3
            r_, g_, b_ = rgb[o], rgb[o+1], rgb[o+2]
            if r_ + g_ + b_ > 20:
                nz += 1
                sum_rgb[0] += r_; sum_rgb[1] += g_; sum_rgb[2] += b_
                if r_ > max_rgb[0]: max_rgb[0] = r_
                if g_ > max_rgb[1]: max_rgb[1] = g_
                if b_ > max_rgb[2]: max_rgb[2] = b_
    mean_rgb = [round(s / max(1, nz), 1) for s in sum_rgb]
    return nz, mean_rgb, max_rgb

u_nz, u_mean, u_max = band_color_stats(565, 612)
g_nz, g_mean, g_max = band_color_stats(614, 622)
l_nz, l_mean, l_max = band_color_stats(623, 672)
print(f"  Upper ribbon (L, y=565..612): nz={u_nz}, mean_rgb={u_mean}, max_rgb={u_max}")
print(f"  Middle gap   (   y=614..622): nz={g_nz}")
print(f"  Lower ribbon (R, y=623..672): nz={l_nz}, mean_rgb={l_mean}, max_rgb={l_max}")

# Nearest-neighbor 2x zoom with labels
zw, zh = cw0 * 2, ch0 * 2 + 44
zbuf = bytearray(zw * zh * 3)
for i in range(0, len(zbuf), 3): zbuf[i:i+3] = b"\x12\x14\x18"
for yy in range(ch0):
    for xx in range(cw0):
        o = ((y0 + yy) * w + (x0 + xx)) * 3
        px = rgb[o:o+3]
        for sy in range(2):
            for sx in range(2):
                d = ((44 + yy*2 + sy) * zw + (xx*2 + sx)) * 3
                zbuf[d:d+3] = px
draw_text(zbuf, zw, zh, 14, 12, "2X ZOOM CROP (STEREO L=100 HZ UPPER CYAN / R=3 KHZ LOWER CORAL)", color=(235, 240, 245), scale=2)
draw_text(zbuf, zw, zh, 14, 44 + 14, "LEFT 100 HZ (CYAN)", color=(40, 225, 255), scale=2)
draw_text(zbuf, zw, zh, 14, 44 + (ch0*2) - 34, "RIGHT 3 KHZ (CORAL)", color=(255, 100, 120), scale=2)
write_png(OUT_DIR / "stage2_v2_stereo_ribbons_crop.png", zw, zh, zbuf)
print("Saved stage2_v2_stereo_ribbons_crop.png")

print("\n=== 4. STEADY WHITE NOISE (noise:0.5) REGRESSION CHECK ===")
wn_dir = SCRATCH / "wn_diag_v2"
wn_dir.mkdir(parents=True, exist_ok=True)
wn_times = [2.2 + 0.25 * i for i in range(30)]
r_wn = run_ed(diag_pct, 9.7, "noise:0.5", ["--capture-schedule", ",".join(f"{t:.2f}" for t in wn_times), "--capture-dir", str(wn_dir)])
all_p = []
for fp in sorted(wn_dir.glob("cycle_*.png")):
    v = decode_band_png(fp, 10)
    for bi in range(4):
        if v[4 + bi] > 0.5:
            all_p.append(v[bi])
nt = len(all_p)
nb = sum(1 for x in all_p if x < 0.25)
ng = sum(1 for x in all_p if 0.25 <= x <= 0.75)
nr = sum(1 for x in all_p if x > 0.75)
print(f"White noise (n={nt}, ram={r_wn['ram']:.1f}M, rc={r_wn['rc']}): mean={100*sum(all_p)/nt:.1f}%, "
      f"Blue={100*nb/nt:.1f}%, Green={100*ng/nt:.1f}%, Red={100*nr/nt:.1f}%")

print("\n=== 5. REAL MUSIC REGRESSION CHECK (Shelter@60s, 12.2s) ===")
mus_dir = OUT_DIR / "music_frames_v2"
mus_dir.mkdir(parents=True, exist_ok=True)
r_mus = run_ed(PRESET, 12.2, f"wav:{WAV_PATH}", ["--capture-schedule", "0.8,1.5,2.5,4.0,5.5,7.5,9.5,11.5", "--capture-dir", str(mus_dir)])
for ln in r_mus["stdout"].splitlines():
    if any(k in ln for k in ("VERIFY OK", "RUN SUMMARY")):
        print(" ", ln)

msheet = bytearray(acw * ach * 3)
for i in range(0, len(msheet), 3): msheet[i:i+3] = b"\x16\x18\x1e"
draw_text(msheet, acw, ach, gap + 4, 8, "REAL MUSIC (SHELTER@60S) - 0-BASED: 0=LOW, 1=LOW-MID, 2=HIGH-MID, 3=TREBLE", scale=2)
tags = ["WARMUP", "LIVE", "LIVE", "LIVE", "LIVE", "LIVE", "LIVE", "LIVE"]
for idx, fp in enumerate(sorted(mus_dir.glob("cycle_*.png"))[:8]):
    w, h, rgb = read_png(fp)
    tl_nz = sum(1 for yy in range(16) for xx in range(16) if rgb[(yy*w+xx)*3] or rgb[(yy*w+xx)*3+1] or rgb[(yy*w+xx)*3+2])
    assert tl_nz == 0
    pb = 100.0 * sum(1 for k in range(0, len(rgb), 3) if rgb[k]==0 and rgb[k+1]==0 and rgb[k+2]==0) / (w*h)
    dw, dh, drgb = downsample_2x(w, h, rgb)
    ri, ci = divmod(idx, cols)
    ox = gap + ci * (tw + gap)
    oy = 28 + gap + ri * (th + col_lbl_h + lbl_h + gap)
    for y in range(dh):
        msheet[((oy+y)*acw+ox)*3 : ((oy+y)*acw+ox+dw)*3] = drgb[y*dw*3 : (y+1)*dw*3]
    for bi, bname in enumerate(band_names):
        bx = ox + int(cx_norm[bi] * tw) - (len(bname) * 6) // 2
        draw_text(msheet, acw, ach, bx, oy + th + 4, bname, color=(190, 205, 220), scale=1)
    m = re.search(r"t([0-9.]+)s", fp.name)
    ts = m.group(1) if m else "?"
    draw_text(msheet, acw, ach, ox + 6, oy + th + col_lbl_h + 2, f"T={ts}S  BLK={pb:.1f}%  {tags[idx]}", scale=2)
write_png(OUT_DIR / "stage2_v2_music_sheet.png", acw, ach, msheet)
print("Saved stage2_v2_music_sheet.png")

print("\n=== 6. GPU TIMING (VSync OFF, GL_TIME_ELAPSED, provisional laptop-limited) ===")
r_gpu = run_ed(PRESET, 3.0, f"wav:{WAV_PATH}", ["--vsync", "0", "--gpu-timing"])
for ln in r_gpu["stdout"].splitlines():
    if any(k in ln for k in ("VERIFY OK", "GPU TIMING", "RUN SUMMARY")):
        print(" ", ln)
