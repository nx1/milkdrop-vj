import os, pathlib, re, struct, subprocess, sys, zlib

PY = sys.executable
EDITOR = r"%USERPROFILE%\Desktop\antigravity\milkdrop_editor.py"
PRESET = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\presets\freq_percentile_32bpm.milk")
SCRATCH = pathlib.Path(r"%USERPROFILE%\.gemini\antigravity\brain\b3c79c8e-ea01-4202-839c-fa9ee8a11e67\scratch")
OUT_DIR = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage2_freq_percentile")
OUT_DIR.mkdir(parents=True, exist_ok=True)
WAV_PATH = r"%USERPROFILE%\Music\Jamida\Jamida - Shelter EP (2018)\Shelter_MASTER_Digital_4424.wav@60.0"

# Build a scratch diagnostic copy of freq_percentile_32bpm.milk that replaces ONLY comp_ with an 8-band 16-bit
# readout of (q1=p0, q2=p1, q3=p2, q4=p3, q9=ready, q10=is_active, q11=fill_frac, q13=stereo_ratio)
# PLUS a second copy reading raw tilt-compensated band energies (e0..e3) for pure-tone band-separation checks.
src_lines = PRESET.read_text(encoding="utf-8").splitlines()
pre_comp = [ln for ln in src_lines if not ln.startswith("comp_")]

diag_comp_pct = [
    "comp_1=`shader_body",
    "comp_2=`{",
    "comp_3=`    float b = floor(saturate(uv.x) * 8.0);",
    "comp_4=`    float v = 0.0;",
    "comp_5=`    v += q1  * step(abs(b - 0.0), 0.25);",
    "comp_6=`    v += q2  * step(abs(b - 1.0), 0.25);",
    "comp_7=`    v += q3  * step(abs(b - 2.0), 0.25);",
    "comp_8=`    v += q4  * step(abs(b - 3.0), 0.25);",
    "comp_9=`    v += q9  * step(abs(b - 4.0), 0.25);",
    "comp_10=`    v += q10 * step(abs(b - 5.0), 0.25);",
    "comp_11=`    v += q11 * step(abs(b - 6.0), 0.25);",
    "comp_12=`    v += q13 * step(abs(b - 7.0), 0.25);",
    "comp_13=`    float sc = clamp(v, 0.0, 0.99998) * 255.0;",
    "comp_14=`    ret = float3(floor(sc) / 255.0, frac(sc), 1.0);",
    "comp_15=`}",
]
diag_pct_path = SCRATCH / "stage2_diag_pct.milk"
diag_pct_path.write_text("\n".join(pre_comp + diag_comp_pct) + "\n", encoding="utf-8")

# Energy diagnostic copy: expose e0..e3 on q14..q17 and read via 8 bands
pre_comp_e = []
pf_max = 0
for ln in pre_comp:
    pre_comp_e.append(ln)
    m = re.match(r"per_frame_(\d+)=", ln)
    if m:
        pf_max = max(pf_max, int(m.group(1)))
pre_comp_e.append(f"per_frame_{pf_max+1}=q14 = min(0.9999, e0 * 4.0); q15 = min(0.9999, e1 * 4.0); q16 = min(0.9999, e2 * 4.0); q17 = min(0.9999, e3 * 4.0);")
diag_comp_e = [
    "comp_1=`shader_body",
    "comp_2=`{",
    "comp_3=`    float b = floor(saturate(uv.x) * 8.0);",
    "comp_4=`    float v = 0.0;",
    "comp_5=`    v += q14 * step(abs(b - 0.0), 0.25);",
    "comp_6=`    v += q15 * step(abs(b - 1.0), 0.25);",
    "comp_7=`    v += q16 * step(abs(b - 2.0), 0.25);",
    "comp_8=`    v += q17 * step(abs(b - 3.0), 0.25);",
    "comp_9=`    v += q9  * step(abs(b - 4.0), 0.25);",
    "comp_10=`    v += q10 * step(abs(b - 5.0), 0.25);",
    "comp_11=`    v += q11 * step(abs(b - 6.0), 0.25);",
    "comp_12=`    v += q13 * step(abs(b - 7.0), 0.25);",
    "comp_13=`    float sc = clamp(v, 0.0, 0.99998) * 255.0;",
    "comp_14=`    ret = float3(floor(sc) / 255.0, frac(sc), 1.0);",
    "comp_15=`}",
]
diag_e_path = SCRATCH / "stage2_diag_energy.milk"
diag_e_path.write_text("\n".join(pre_comp_e + diag_comp_e) + "\n", encoding="utf-8")

def run_ed(preset_p, secs, stim, extra=None):
    cmd = [PY, EDITOR, str(preset_p), "--verify-seconds", str(secs), "--max-seconds", "35", "--audio-stimulus", stim]
    if extra:
        cmd.extend(extra)
    p = subprocess.run(cmd, capture_output=True, text=True)
    m_ram = re.search(r"peak_ram_mb=([0-9.]+)", p.stdout)
    m_gl = re.search(r"GL errors=(\d+)", p.stdout)
    m_fps = re.search(r"\(([0-9.]+) FPS\)", p.stdout)
    m_bands = re.search(r"BANDS\(8, sentinel_b=(\d+)\): (.+)", p.stdout)
    bands = [float(x.split("=")[1]) for x in m_bands.group(2).split(", ")] if m_bands else None
    return {
        "rc": p.returncode,
        "ram": float(m_ram.group(1)) if m_ram else 0.0,
        "gl": int(m_gl.group(1)) if m_gl else -1,
        "fps": float(m_fps.group(1)) if m_fps else 0.0,
        "bands": bands,
        "stdout": p.stdout,
        "stderr": p.stderr,
    }

print("=== 1. SILENCE GATE & WARM-UP CHECKS ===")
print(f"{'Stimulus':20s} | {'active':>6s} | {'ready':>5s} | {'fill':>5s} | {'p0..p3':28s} | {'ram':>6s} | {'rc':>2s}")
print("-" * 92)
for stim in ("silence", "noise:-90dbfs", "noise:-70dbfs", "tone:100:-70dbfs", "tone:8000:-70dbfs"):
    r = run_ed(diag_pct_path, 2.4, stim, ["--read-bands", "8"])
    b = r["bands"]
    print(f"{stim:20s} | {b[5]:6.2f} | {b[4]:5.2f} | {b[6]:5.2f} | {b[0]:.2f} {b[1]:.2f} {b[2]:.2f} {b[3]:.2f}            | {r['ram']:5.1f}M | {r['rc']:2d}")

print("\n=== 2. 4-BAND TILT-COMPENSATED SEPARATION & STEREO CHECK ===")
print(f"{'Stimulus':20s} | {'e0(Low)':>8s} | {'e1(LMid)':>8s} | {'e2(HMid)':>8s} | {'e3(Treb)':>8s} | {'stereo':>6s} | {'ram':>6s} | {'rc':>2s}")
print("-" * 92)
for stim in ("tone:100:1.0", "tone:700:1.0", "tone:2000:1.0", "tone:8000:1.0", "stereo:100:4000:0.8"):
    r = run_ed(diag_e_path, 1.5, stim, ["--read-bands", "8"])
    b = r["bands"]
    print(f"{stim:20s} | {b[0]/4:8.5f} | {b[1]/4:8.5f} | {b[2]/4:8.5f} | {b[3]/4:8.5f} | {b[7]:6.3f} | {r['ram']:5.1f}M | {r['rc']:2d}")

print("\n=== 3. AM-MODULATED TONE (1.875s PERIOD) SWEEP CHECK (CLEAN PRESET + DIAG SNAPSHOTS) ===")
am_dir = OUT_DIR / "am_frames"
am_dir.mkdir(parents=True, exist_ok=True)
am_times = [2.8125, 3.047, 3.281, 3.516, 3.750, 3.984, 4.219, 4.453]
sched_str = ",".join(f"{t:.4f}" for t in am_times)
r_am_clean = run_ed(PRESET, 4.7, "am:1000:1.875:1.0", ["--capture-schedule", sched_str, "--capture-dir", str(am_dir)])
print(f"AM clean capture: rc={r_am_clean['rc']}, GL={r_am_clean['gl']}, FPS={r_am_clean['fps']:.1f}, ram={r_am_clean['ram']:.1f}M")

# Sample diag_pct at the same 8 AM timestamps to verify exact Band-1 (1000 Hz) percentile sweep
am_diag_dir = SCRATCH / "am_diag_frames"
am_diag_dir.mkdir(parents=True, exist_ok=True)
r_am_diag = run_ed(diag_pct_path, 4.7, "am:1000:1.875:1.0", ["--capture-schedule", sched_str, "--capture-dir", str(am_diag_dir)])
def decode_band_png(path):
    data = pathlib.Path(path).read_bytes()
    pos = 8; idat = bytearray(); w = h = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ct = data[pos+4:pos+8]; ch = data[pos+8:pos+8+length]; pos += 12 + length
        if ct == b"IHDR": w, h = struct.unpack(">II", ch[:8])
        elif ct == b"IDAT": idat.extend(ch)
    raw = zlib.decompress(bytes(idat))
    row_y = h // 2
    row_start = row_y * (1 + w * 3) + 1
    vals = []
    for i in range(8):
        x = int(((i + 0.5) / 8.0) * w)
        off = row_start + x * 3
        r_, g_, b_ = raw[off], raw[off+1], raw[off+2]
        vals.append((r_ + g_ / 255.0) / 255.0)
    return vals

for fp in sorted(am_diag_dir.glob("cycle_*.png")):
    v = decode_band_png(fp)
    print(f"  {fp.name}: Band1(1kHz) pct={v[1]*100:5.1f}% | ready={v[4]:.2f} active={v[5]:.2f}")

print("\n=== 4. STEADY WHITE NOISE (noise:0.5) DISTRIBUTION CHECK (30 snapshots post-warmup) ===")
wn_dir = SCRATCH / "wn_diag_frames"
wn_dir.mkdir(parents=True, exist_ok=True)
wn_times = [2.2 + 0.25 * i for i in range(30)]  # 2.2s .. 9.45s
r_wn = run_ed(diag_pct_path, 9.7, "noise:0.5", ["--capture-schedule", ",".join(f"{t:.2f}" for t in wn_times), "--capture-dir", str(wn_dir)])
print(f"White noise diag: rc={r_wn['rc']}, GL={r_wn['gl']}, FPS={r_wn['fps']:.1f}, ram={r_wn['ram']:.1f}M")
all_p = []
for fp in sorted(wn_dir.glob("cycle_*.png")):
    v = decode_band_png(fp)
    if v[4] > 0.5:
        all_p.extend(v[0:4])
n_tot = len(all_p)
n_blue = sum(1 for x in all_p if x < 0.25)
n_green = sum(1 for x in all_p if 0.25 <= x <= 0.75)
n_red = sum(1 for x in all_p if x > 0.75)
mean_p = sum(all_p) / max(1, n_tot)
print(f"  Post-warmup samples={n_tot} (4 bands x {n_tot//4} snaps): mean={mean_p*100:.1f}%, "
      f"Blue(<25%)={100*n_blue/n_tot:.1f}%, Green(25-75%)={100*n_green/n_tot:.1f}%, Red(>75%)={100*n_red/n_tot:.1f}%")

print("\n=== 5. CLEAN REAL MUSIC CAPTURE (Shelter@60s, 12.2s) ===")
mus_dir = OUT_DIR / "music_frames"
mus_dir.mkdir(parents=True, exist_ok=True)
mus_sched = "0.8,1.5,2.5,4.0,5.5,7.5,9.5,11.5"
r_mus = run_ed(PRESET, 12.2, f"wav:{WAV_PATH}", ["--capture-schedule", mus_sched, "--capture-dir", str(mus_dir)])
print(r_mus["stdout"].strip())

print("\n=== 6. CLEAN STEREO L!=R SNAPSHOT (stereo:100:4000:0.8) ===")
r_st = run_ed(PRESET, 2.6, "stereo:100:4000:0.8", ["--save-png", str(OUT_DIR / "test_stereo_100_4000.png")])
print(f"Stereo clean: rc={r_st['rc']}, GL={r_st['gl']}, FPS={r_st['fps']:.1f}, ram={r_st['ram']:.1f}M")

print("\n=== 7. GPU TIMING (VSync OFF, GL_TIME_ELAPSED, provisional laptop-limited) ===")
r_gpu = run_ed(PRESET, 3.0, f"wav:{WAV_PATH}", ["--vsync", "0", "--gpu-timing"])
for ln in r_gpu["stdout"].splitlines():
    if any(k in ln for k in ("VERIFY OK", "GPU TIMING", "RUN SUMMARY")):
        print(" ", ln)
