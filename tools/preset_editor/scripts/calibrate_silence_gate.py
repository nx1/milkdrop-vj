import os
import pathlib, re, subprocess, sys

PY = sys.executable
TOOLS_DIR = pathlib.Path(__file__).resolve().parents[1]
EDITOR = os.environ.get("MILKDROP_EDITOR_PY", str(TOOLS_DIR / "milkdrop_editor.py"))
OUT_DIR = pathlib.Path(os.environ.get("PRESET_EDITOR_OUT", str(TOOLS_DIR / "out" / "silence_gate")))
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Probe preset: wavecode_2 (bSpectrum=0, samples=480, fWaveScale=1.0, smoothing=0, a=0)
# Computes exact time-domain RMS over 480 samples (both value1 and value2), and also peak abs.
# Encodes:
#   band 0: time_rms * 10000 (range 0..0.0001)
#   band 1: time_rms * 100   (range 0..0.01)
#   band 2: time_rms * 1.0   (range 0..1.0)
#   band 3: time_peak * 100  (range 0..0.01)
#   band 4: time_peak * 1.0  (range 0..1.0)
#   band 5: sample_count / 512.0 (verify wave_per_point ran at a=0)
#   band 6: fft_rms * 100    (for comparison: bSpectrum=1 RMS)
#   band 7: fft_rms * 1.0
PROBE_MILK = """\
MILKDROP_PRESET_VERSION=201
PSVERSION=2
PSVERSION_WARP=2
PSVERSION_COMP=2
[preset00]
fRating=3.000000
fGammaAdj=1.000
fDecay=0.000
fWaveAlpha=0.000
fWaveScale=1.000
fWaveSmoothing=0.000
wavecode_2_enabled=1
wavecode_2_samples=480
wavecode_2_sep=0
wavecode_2_bSpectrum=0
wavecode_2_bUseDots=1
wavecode_2_bDrawThick=0
wavecode_2_bAdditive=0
wavecode_2_scaling=1.00000
wavecode_2_smoothing=0.00000
wavecode_2_r=0.000
wavecode_2_g=0.000
wavecode_2_b=0.000
wavecode_2_a=0.000
wave_2_per_frame1=reg00 = 0; reg01 = 0; reg02 = 0;
wave_2_per_point1=v = 0.5 * (value1 + value2);
wave_2_per_point2=reg00 = reg00 + v * v;
wave_2_per_point3=reg01 = max(reg01, abs(v));
wave_2_per_point4=reg02 = reg02 + 1;
wave_2_per_point5=x = 0.5; y = 0.5; a = 0;
wavecode_3_enabled=1
wavecode_3_samples=512
wavecode_3_sep=0
wavecode_3_bSpectrum=1
wavecode_3_bUseDots=1
wavecode_3_bDrawThick=0
wavecode_3_bAdditive=0
wavecode_3_scaling=1.00000
wavecode_3_smoothing=0.00000
wavecode_3_r=0.000
wavecode_3_g=0.000
wavecode_3_b=0.000
wavecode_3_a=0.000
wave_3_per_frame1=reg03 = 0;
wave_3_per_point1=vf = 0.5 * (value1 + value2);
wave_3_per_point2=reg03 = reg03 + vf * vf;
wave_3_per_point3=x = 0.5; y = 0.5; a = 0;
per_frame_1=trms = sqrt(reg00 / max(1, reg02));
per_frame_2=tpeak = reg01;
per_frame_3=frms = sqrt(reg03 / 512.0);
per_frame_4=q1 = min(0.9999, trms * 10000.0);
per_frame_5=q2 = min(0.9999, trms * 100.0);
per_frame_6=q3 = min(0.9999, trms);
per_frame_7=q4 = min(0.9999, tpeak * 100.0);
per_frame_8=q5 = min(0.9999, tpeak);
per_frame_9=q6 = min(0.9999, reg02 / 512.0);
per_frame_10=q7 = min(0.9999, frms * 100.0);
per_frame_11=q8 = min(0.9999, frms);
warp_1=shader_body
warp_2={
warp_3=    ret = float3(0.0, 0.0, 0.0);
warp_4=}
comp_1=shader_body
comp_2={
comp_3=    float b = floor(saturate(uv.x) * 8.0);
comp_4=    float v = 0.0;
comp_5=    v += q1 * step(abs(b - 0.0), 0.25);
comp_6=    v += q2 * step(abs(b - 1.0), 0.25);
comp_7=    v += q3 * step(abs(b - 2.0), 0.25);
comp_8=    v += q4 * step(abs(b - 3.0), 0.25);
comp_9=    v += q5 * step(abs(b - 4.0), 0.25);
comp_10=    v += q6 * step(abs(b - 5.0), 0.25);
comp_11=    v += q7 * step(abs(b - 6.0), 0.25);
comp_12=    v += q8 * step(abs(b - 7.0), 0.25);
comp_13=    float sc = clamp(v, 0.0, 0.99998) * 255.0;
comp_14=    ret = float3(floor(sc) / 255.0, frac(sc), 1.0);
comp_15=}
"""

probe_path = OUT_DIR / "stage2_silence_gate_probe.milk"
probe_path.write_text(PROBE_MILK, encoding="utf-8")

tests = [
    "silence",
    "noise:-90dbfs",
    "noise:-70dbfs",
    "tone:100:-70dbfs",
    "tone:8000:-70dbfs",
    "tone:100:-60dbfs",
    "tone:8000:-60dbfs",
    "tone:1000:1.0",
]

print(f"{'Stimulus':20s} | {'time_rms':>12s} | {'time_peak':>11s} | {'fft_rms':>11s} | {'pts':>5s} | {'ram':>6s} | {'rc':>2s}")
print("-" * 82)
for stim in tests:
    cmd = [
        PY, EDITOR, str(probe_path),
        "--verify-seconds", "1.0",
        "--max-seconds", "15",
        "--audio-stimulus", stim,
        "--read-bands", "8",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"BANDS\(8, sentinel_b=(\d+)\): (.+)", p.stdout)
    m_ram = re.search(r"peak_ram_mb=([0-9.]+)", p.stdout)
    ram = float(m_ram.group(1)) if m_ram else 0.0
    if not m:
        print(f"{stim:20s} | ERROR rc={p.returncode}: {p.stdout[-120:]}")
        continue
    vals = [float(x.split("=")[1]) for x in m.group(2).split(", ")]
    # Pick highest-precision non-saturated range for trms, tpeak, frms
    if vals[0] < 0.99:
        trms = vals[0] / 10000.0
    elif vals[1] < 0.99:
        trms = vals[1] / 100.0
    else:
        trms = vals[2]
    tpeak = vals[3] / 100.0 if vals[3] < 0.99 else vals[4]
    pts = int(round(vals[5] * 512))
    frms = vals[6] / 100.0 if vals[6] < 0.99 else vals[7]
    print(f"{stim:20s} | {trms:12.7f} | {tpeak:11.6f} | {frms:11.6f} | {pts:5d} | {ram:5.1f}M | {p.returncode:2d}")
