import os
import pathlib, re, subprocess, sys

PY = sys.executable
TOOLS_DIR = pathlib.Path(__file__).resolve().parents[1]
EDITOR = os.environ.get("MILKDROP_EDITOR_PY", str(TOOLS_DIR / "milkdrop_editor.py"))
SCRATCH = pathlib.Path(os.environ.get("PRESET_EDITOR_OUT", str(TOOLS_DIR / "out" / "band_floors")))
SCRATCH.mkdir(parents=True, exist_ok=True)
WAV_PATH = os.environ.get("MILKDROP_TEST_WAV", "")

# Measured Stage 0 points
MEASURED_PTS = [
    (1, 0.00610), (2, 0.01212), (3, 0.01760), (4, 0.02448), (5, 0.03174),
    (7, 0.04668), (10, 0.06798), (21, 0.15498), (43, 0.31444), (85, 0.64166),
    (171, 1.27926), (256, 1.78560), (341, 1.99978),
]

def emit_block(prefix, lines, backtick=False):
    bt = "`" if backtick else ""
    return [f"{prefix}{i}={bt}{ln}" for i, ln in enumerate(lines, 1)]

# Probe outputs 8 bands in log-ish / scaled range (e / 2.0 so range 0..2.0 never clips!)
# Mode A: summed e0..e3 + time_rms + stereo_ratio
# Mode B: left eL0..eL3 + right eR0..eR3
pfi = ["i = 0; loop(512, gmegabuf(2000 + i) = 0; i = i + 1;);"]
for (b0, r0), (b1, r1) in zip(MEASURED_PTS[:-1], MEASURED_PTS[1:]):
    span = b1 - b0
    pfi.append(
        f"k = {b0}; loop({span + 1}, "
        f"fr = (k - {b0}) / {float(span):.1f}; "
        f"gmegabuf(2000 + k) = 0.15498 / ({r0:.5f} + ({r1 - r0:.5f}) * fr); "
        f"k = k + 1;);"
    )

base = [
    "MILKDROP_PRESET_VERSION=201", "PSVERSION=2", "PSVERSION_WARP=2", "PSVERSION_COMP=2", "[preset00]",
    "fGammaAdj=1.000", "fDecay=0.000", "fWaveAlpha=0.000", "fWaveScale=1.000", "fWaveSmoothing=0.000",
    "wavecode_2_enabled=1", "wavecode_2_samples=480", "wavecode_2_bSpectrum=0", "wavecode_2_scaling=1.0", "wavecode_2_smoothing=0.0", "wavecode_2_a=0.0",
    "wave_2_per_frame1=reg00=0; reg01=0; reg02=0;",
    "wave_2_per_point1=reg00=reg00+0.5*(value1*value1+value2*value2); d=value1-value2; reg02=reg02+d*d; reg01=reg01+1; x=0.5; y=0.5; a=0;",
    "wavecode_3_enabled=1", "wavecode_3_samples=512", "wavecode_3_bSpectrum=1", "wavecode_3_scaling=1.0", "wavecode_3_smoothing=0.0", "wavecode_3_a=0.0",
    "wave_3_per_frame1=reg04=0; reg05=0; reg06=0; reg07=0; reg10=0; reg11=0; reg12=0; reg13=0; reg14=0; reg15=0; reg16=0; reg17=0;",
    "wave_3_per_point1=idx = int(sample * 511.0 + 0.5); ig = gmegabuf(2000 + idx); ig2 = ig * ig;",
    "wave_3_per_point2=eL = value1 * value1 * ig2; eR = value2 * value2 * ig2; eS = 0.5 * (eL + eR);",
    "wave_3_per_point3=m0=band(above(idx,0),below(idx,9)); m1=band(above(idx,8),below(idx,25)); m2=band(above(idx,24),below(idx,86)); m3=band(above(idx,85),below(idx,341));",
    "wave_3_per_point4=reg04=reg04+eS*m0; reg05=reg05+eS*m1; reg06=reg06+eS*m2; reg07=reg07+eS*m3;",
    "wave_3_per_point5=reg10=reg10+eL*m0; reg11=reg11+eL*m1; reg12=reg12+eL*m2; reg13=reg13+eL*m3;",
    "wave_3_per_point6=reg14=reg14+eR*m0; reg15=reg15+eR*m1; reg16=reg16+eR*m2; reg17=reg17+eR*m3;",
    "wave_3_per_point7=x=0.5; y=0.5; a=0;",
] + emit_block("per_frame_init_", pfi)

pf = [
    "time_rms = sqrt(reg00 / max(1, reg01));",
    "stereo_rms = sqrt(reg02 / max(1, reg01));",
    "eS0 = sqrt(reg04 / 8.0); eS1 = sqrt(reg05 / 16.0); eS2 = sqrt(reg06 / 61.0); eS3 = sqrt(reg07 / 255.0);",
    "eL0 = sqrt(reg10 / 8.0); eL1 = sqrt(reg11 / 16.0); eL2 = sqrt(reg12 / 61.0); eL3 = sqrt(reg13 / 255.0);",
    "eR0 = sqrt(reg14 / 8.0); eR1 = sqrt(reg15 / 16.0); eR2 = sqrt(reg16 / 61.0); eR3 = sqrt(reg17 / 255.0);",
    "q1 = min(0.9999, eS0 / 2.0); q2 = min(0.9999, eS1 / 2.0); q3 = min(0.9999, eS2 / 2.0); q4 = min(0.9999, eS3 / 2.0);",
    "q5 = min(0.9999, eL0 / 2.0); q6 = min(0.9999, eL1 / 2.0); q7 = min(0.9999, eL2 / 2.0); q8 = min(0.9999, eL3 / 2.0);",
    "q9 = min(0.9999, eR0 / 2.0); q10 = min(0.9999, eR1 / 2.0); q11 = min(0.9999, eR2 / 2.0); q12 = min(0.9999, eR3 / 2.0);",
    "q13 = min(0.9999, stereo_rms / max(0.00001, time_rms) / 2.0);",
    "q14 = min(0.9999, time_rms);",
]
warp = ["shader_body", "{", "    ret = float3(0,0,0);", "}"]
comp = [
    "shader_body", "{",
    "    float b = floor(saturate(uv.x) * 14.0);",
    "    float v = 0.0;",
    "    v += q1*step(abs(b-0.0),0.25) + q2*step(abs(b-1.0),0.25) + q3*step(abs(b-2.0),0.25) + q4*step(abs(b-3.0),0.25);",
    "    v += q5*step(abs(b-4.0),0.25) + q6*step(abs(b-5.0),0.25) + q7*step(abs(b-6.0),0.25) + q8*step(abs(b-7.0),0.25);",
    "    v += q9*step(abs(b-8.0),0.25) + q10*step(abs(b-9.0),0.25) + q11*step(abs(b-10.0),0.25) + q12*step(abs(b-11.0),0.25);",
    "    v += q13*step(abs(b-12.0),0.25) + q14*step(abs(b-13.0),0.25);",
    "    float sc = clamp(v, 0.0, 0.99998) * 255.0;",
    "    ret = float3(floor(sc)/255.0, frac(sc), 1.0);",
    "}",
]
probe = SCRATCH / "band_floor_probe.milk"
probe.write_text("\n".join(base + emit_block("per_frame_", pf) + emit_block("warp_", warp, True) + emit_block("comp_", comp, True)) + "\n", encoding="utf-8")

stims = [
    ("tone:100:1.0", 1.2),
    ("tone:1000:1.0", 1.2),
    ("tone:3000:1.0", 1.2),
    ("tone:8000:1.0", 1.2),
    ("stereo:100:3000:0.8", 1.2),
    ("noise:-70dbfs", 1.2),
    ("noise:0.5", 1.2),
    (f"wav:{WAV_PATH}", 3.0),
]

for stim, dur in stims:
    cmd = [PY, EDITOR, str(probe), "--verify-seconds", str(dur), "--max-seconds", "20", "--audio-stimulus", stim, "--read-bands", "14"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"BANDS\(14, sentinel_b=(\d+)\): (.+)", p.stdout)
    vals = [float(x.split("=")[1]) for x in m.group(2).split(", ")]
    eS = [v * 2.0 for v in vals[0:4]]
    eL = [v * 2.0 for v in vals[4:8]]
    eR = [v * 2.0 for v in vals[8:12]]
    st = vals[12] * 2.0
    tr = vals[13]
    mx = max(eS) if max(eS) > 0 else 1.0
    ratios = [x / mx for x in eS]
    label = stim if not stim.startswith("wav:") else "wav:Shelter@60s(3s)"
    print(f"\n[{label}] time_rms={tr:.6f} stereo_ratio={st:.4f}")
    print(f"  Sum  : Low={eS[0]:.5f} LMid={eS[1]:.5f} HMid={eS[2]:.5f} Treb={eS[3]:.5f} | rel={[round(r,4) for r in ratios]}")
    print(f"  Left : Low={eL[0]:.5f} LMid={eL[1]:.5f} HMid={eL[2]:.5f} Treb={eL[3]:.5f}")
    print(f"  Right: Low={eR[0]:.5f} LMid={eR[1]:.5f} HMid={eR[2]:.5f} Treb={eR[3]:.5f}")
