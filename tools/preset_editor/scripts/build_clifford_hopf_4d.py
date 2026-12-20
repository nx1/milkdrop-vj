import argparse
import os
import pathlib

# Measured Stage 0 512-bin RMS at amp=1.0 (48 kHz)
MEASURED_PTS = [
    (1, 0.00610),
    (2, 0.01212),   # 50 Hz
    (3, 0.01760),   # 100 Hz
    (4, 0.02448),   # 150 Hz
    (5, 0.03174),   # 200 Hz
    (7, 0.04668),   # 300 Hz
    (10, 0.06798),  # 440 Hz
    (21, 0.15498),  # 1000 Hz
    (43, 0.31444),  # 2000 Hz
    (85, 0.64166),  # 4000 Hz
    (171, 1.27926), # 8000 Hz
    (256, 1.78560), # 12000 Hz
    (341, 1.99978), # 16000 Hz
]

def emit_block(prefix: str, lines: list[str], backtick: bool = False) -> list[str]:
    bt = "`" if backtick else ""
    return [f"{prefix}{idx}={bt}{ln}" for idx, ln in enumerate(lines, start=1)]

parser = argparse.ArgumentParser(description="Generate nx1_clifford_hopf_4d_v0.milk (Domain II, Idea 4).")
default_dir = os.environ.get("HOPF_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("HOPF_OUT_NAME", "nx1_clifford_hopf_4d_v0.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

header = [
    "MILKDROP_PRESET_VERSION=201",
    "PSVERSION=3",
    "PSVERSION_WARP=2",
    "PSVERSION_COMP=3",
    "[preset00]",
    "fRating=5.000000",
    "fGammaAdj=1.000",
    "fDecay=0.880",
    "b1n=0.220",
    "b1x=1.000",
    "b1ed=0.000",
    "fVideoEchoZoom=1.000",
    "fVideoEchoAlpha=0.000",
    "nVideoEchoOrientation=0",
    "nWaveMode=0",
    "bAdditiveWaves=1",
    "bWaveDots=0",
    "bWaveThick=1",
    "bModWaveAlphaByVolume=0",
    "bMaximizeWaveColor=0",
    "bTexWrap=0",
    "bDarkenCenter=0",
    "bRedBlueStereo=0",
    "bBrighten=0",
    "bDarken=0",
    "bSolarize=0",
    "bInvert=0",
    "fWaveAlpha=0.000",
    "fWaveScale=1.000",
    "fWaveSmoothing=0.000",
    "fWaveParam=0.000",
    "fModWaveAlphaStart=0.000",
    "fModWaveAlphaEnd=0.000",
    "fWarpAnimSpeed=1.000",
    "fWarpScale=1.000",
    "fZoomExponent=1.0000",
    "fShader=0.000",
    "zoom=1.00000",
    "rot=0.00000",
    "cx=0.500",
    "cy=0.500",
    "dx=0.00000",
    "dy=0.00000",
    "warp=0.00000",
    "sx=1.0000",
    "sy=1.0000",
    "wave_r=0.000",
    "wave_g=0.000",
    "wave_b=0.000",
    "wave_x=0.500",
    "wave_y=0.500",
    "ob_size=0.000",
    "ob_r=0.000",
    "ob_g=0.000",
    "ob_b=0.000",
    "ob_a=0.000",
    "ib_size=0.000",
    "ib_r=0.000",
    "ib_g=0.000",
    "ib_b=0.000",
    "ib_a=0.000",
    "nMotionVectorsX=0.000",
    "nMotionVectorsY=0.000",
    "mv_dx=0.000",
    "mv_dy=0.000",
    "mv_l=0.000",
    "mv_r=0.000",
    "mv_g=0.000",
    "mv_b=0.000",
    "mv_a=0.000",
]

# ---------------------------------------------------------------------------
# Wave 0: 8 Intertwined 4D Clifford Torus-Knot Fibers on S^3 (8 x 64 = 512 pts)
#   Exact S^3 interpolation between current (pA, qA) and next (pB, qB) harmonic ladder:
#   (2,3) -> (3,5) -> (5,8) -> (1,1) over 64 beats!
#   True 4D isoclinic double rotation in orthogonal (x,w) and (y,z) planes -> stereographic S^3 -> R^3!
#   Palette: luminous deep sapphire-indigo & cold electric ice-cyan shifted by 4th-dim w!
# ---------------------------------------------------------------------------
wave0_cfg = [
    "wavecode_0_enabled=1",
    "wavecode_0_samples=512",
    "wavecode_0_sep=0",
    "wavecode_0_bSpectrum=0",
    "wavecode_0_bUseDots=0",
    "wavecode_0_bDrawThick=1",
    "wavecode_0_bAdditive=1",
    "wavecode_0_scaling=1.00000",
    "wavecode_0_smoothing=0.00000",
    "wavecode_0_r=0.180",
    "wavecode_0_g=0.580",
    "wavecode_0_b=0.980",
    "wavecode_0_a=0.920",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "fid = int(idx / 64);",
    "seg = idx - fid * 64;",
    "t_u = max(0.0, min(1.0, (seg - 1.0) / 61.0));",
    "ang = t_u * 6.2831853;",
    "phi_f = fid * 0.78539816 + q15 * 0.45;",  # 8 evenly spaced fibers (2*pi/8)
    "psi_f = fid * 0.78539816 - q15 * 0.30;",
    # Generalized Clifford torus aspect angle eta (q13=cos(eta), q14=sin(eta)) modulated by Mid
    "ce = q13; se = q14;",
    # Current winding (q6=pA, q7=qA) and next winding (q8=pB, q9=qB) smoothly morphed on S^3 (q10=w_next)
    "xA = ce * cos(q6 * ang + phi_f); yA = ce * sin(q6 * ang + phi_f);",
    "zA = se * cos(q7 * ang + psi_f); wA = se * sin(q7 * ang + psi_f);",
    "xB = ce * cos(q8 * ang + phi_f); yB = ce * sin(q8 * ang + phi_f);",
    "zB = se * cos(q9 * ang + psi_f); wB = se * sin(q9 * ang + psi_f);",
    "wb = q10; wa = 1.0 - wb;",
    "x0 = wa * xA + wb * xB; y0 = wa * yA + wb * yB; z0 = wa * zA + wb * zB; w0 = wa * wA + wb * wB;",
    "n4 = 1.0 / max(0.25, sqrt(x0*x0 + y0*y0 + z0*z0 + w0*w0));",
    "x0 = x0 * n4; y0 = y0 * n4; z0 = z0 * n4; w0 = w0 * n4;",
    # TRUE 4D ISOCLINIC DOUBLE ROTATION: simultaneously in (x,w) [q17,q18] and (y,z) [q19,q20]!
    "x1 = x0 * q17 - w0 * q18; w1 = x0 * q18 + w0 * q17;",
    "y1 = y0 * q19 - z0 * q20; z1 = y0 * q20 + z0 * q19;",
    # Smooth stereographic projection S^3 -> R^3 (swells majestically inside-out when w1 -> +1!)
    "st_d = max(0.45, 1.48 - w1);",
    "X3 = x1 / st_d; Y3 = y1 / st_d; Z3 = z1 / st_d;",
    # Slow 3D camera yaw (q21=cos, q22=sin) + perspective projection
    "xr = X3 * q21 - Z3 * q22; zr = X3 * q22 + Z3 * q21;",
    "sc = q16;",
    "persp = 3.2 / max(0.95, 3.2 - zr * sc);",
    "sx_p = xr * sc * persp; sy_p = Y3 * sc * persp;",
    # Exact verified Trap #13 mapping (16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Rich deep electric sapphire-indigo (never clips to white!)
    "w_n = 0.5 + 0.5 * w1;",
    "glint = pow(max(0.0, sin(ang * (q6 + q7) + q11 * 4.5 + fid)), 12.0) * (0.15 + 0.75 * q4);",
    "cr = 0.06 + 0.14 * w_n + 0.22 * glint;",
    "cg = 0.16 + 0.34 * w_n + 0.38 * glint;",
    "cb = 0.78 + 0.20 * w_n;",
    "r = min(0.95, max(0.0, cr));",
    "g = min(0.95, max(0.0, cg));",
    "b = min(0.98, max(0.0, cb));",
    "vis = band(above(seg, 0), below(seg, 63));",
    "in_b = band(below(abs(sx_p), q29 * 1.15), below(abs(sy_p), 1.15));",
    "a = min(0.72, max(0.0, vis * in_b * (0.20 + 0.30 * w_n + 0.16 * q1 + 0.22 * glint)));",
]

# ---------------------------------------------------------------------------
# Wave 1: 8 Dual Conjugate Villarceau Circles (counter-winding golden-amber / copper-bronze fibers!)
#   Threads orthogonally through Wave 0's Hopf family on S^3 without ever self-intersecting in 4D!
# ---------------------------------------------------------------------------
wave1_cfg = [
    "wavecode_1_enabled=1",
    "wavecode_1_samples=512",
    "wavecode_1_sep=0",
    "wavecode_1_bSpectrum=0",
    "wavecode_1_bUseDots=0",
    "wavecode_1_bDrawThick=1",
    "wavecode_1_bAdditive=1",
    "wavecode_1_scaling=1.00000",
    "wavecode_1_smoothing=0.00000",
    "wavecode_1_r=0.950",
    "wavecode_1_g=0.640",
    "wavecode_1_b=0.220",
    "wavecode_1_a=0.880",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "fid = int(idx / 64);",
    "seg = idx - fid * 64;",
    "t_u = max(0.0, min(1.0, (seg - 1.0) / 61.0));",
    "ang = t_u * 6.2831853;",
    # 8 DISTINCT linked Villarceau circles (phi + psi varies with fid so all 8 wrap around the entire torus!)
    "phi_f = fid * 0.78539816 + 0.392699 - q15 * 0.35;",
    "psi_f = fid * 0.78539816 + q15 * 0.40;",
    # Conjugate aspect (se, ce) so Wave 1 breathes in counter-phase to Wave 0 when Mid modulates eta!
    "ce = q14; se = q13;",
    # Linked dual Villarceau (1, -1) counter-winding circles
    "x0 = ce * cos(ang + phi_f); y0 = ce * sin(ang + phi_f);",
    "z0 = se * cos(-ang + psi_f); w0 = se * sin(-ang + psi_f);",
    # Same exact 4D isoclinic double rotation so both families interlock rigidly in 4D!
    "x1 = x0 * q17 - w0 * q18; w1 = x0 * q18 + w0 * q17;",
    "y1 = y0 * q19 - z0 * q20; z1 = y0 * q20 + z0 * q19;",
    "st_d = max(0.45, 1.48 - w1);",
    "X3 = x1 / st_d; Y3 = y1 / st_d; Z3 = z1 / st_d;",
    "xr = X3 * q21 - Z3 * q22; zr = X3 * q22 + Z3 * q21;",
    "sc = q16;",
    "persp = 3.2 / max(0.95, 3.2 - zr * sc);",
    "sx_p = xr * sc * persp; sy_p = Y3 * sc * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "w_n = 0.5 + 0.5 * w1;",
    "glint = pow(max(0.0, cos(ang * 4.0 - q11 * 5.0 + fid)), 12.0) * (0.15 + 0.75 * q4);",
    # Bioluminescent glacier-teal / emerald-cyan Villarceau circles (harmonious with sapphire, zero white clipping!)
    "r = min(0.95, max(0.0, 0.04 + 0.10 * w_n + 0.16 * glint));",
    "g = min(0.98, max(0.0, 0.54 + 0.36 * w_n + 0.20 * glint));",
    "b = min(0.98, max(0.0, 0.48 + 0.32 * w_n + 0.25 * glint));",
    "vis = band(above(seg, 0), below(seg, 63));",
    "in_b = band(below(abs(sx_p), q29 * 1.15), below(abs(sy_p), 1.15));",
    "a = min(0.72, max(0.0, vis * in_b * (0.20 + 0.28 * w_n + 0.16 * q2 + 0.24 * glint)));",
]

# Wave 2: Invisible (a=0) Flat Time-Domain Silence Gate (bSpectrum=0, -77.2 dBFS)
wave2_cfg = [
    "wavecode_2_enabled=1",
    "wavecode_2_samples=480",
    "wavecode_2_sep=0",
    "wavecode_2_bSpectrum=0",
    "wavecode_2_bUseDots=1",
    "wavecode_2_bDrawThick=0",
    "wavecode_2_bAdditive=0",
    "wavecode_2_scaling=1.00000",
    "wavecode_2_smoothing=0.00000",
    "wavecode_2_r=0.000",
    "wavecode_2_g=0.000",
    "wavecode_2_b=0.000",
    "wavecode_2_a=0.000",
]
wave2_pf = ["reg00 = 0;", "reg01 = 0;"]
wave2_pts = [
    "reg00 = reg00 + 0.5 * (value1 * value1 + value2 * value2);",
    "reg01 = reg01 + 1;",
    "x = 0.5; y = 0.5; a = 0;",
]

# Wave 3: Invisible (a=0) Measured-Tilt 4-Band Raw FFT Sensor (bSpectrum=1, 48 kHz)
wave3_cfg = [
    "wavecode_3_enabled=1",
    "wavecode_3_samples=512",
    "wavecode_3_sep=0",
    "wavecode_3_bSpectrum=1",
    "wavecode_3_bUseDots=1",
    "wavecode_3_bDrawThick=0",
    "wavecode_3_bAdditive=0",
    "wavecode_3_scaling=1.00000",
    "wavecode_3_smoothing=0.00000",
    "wavecode_3_r=0.000",
    "wavecode_3_g=0.000",
    "wavecode_3_b=0.000",
    "wavecode_3_a=0.000",
]
wave3_pf = ["reg04 = 0;", "reg05 = 0;", "reg06 = 0;", "reg07 = 0;"]
wave3_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "ig = gmegabuf(2000 + idx);",
    "e = 0.5 * (value1 * value1 + value2 * value2) * ig * ig;",
    "reg04 = reg04 + e * band(above(idx, 0), below(idx, 9));",
    "reg05 = reg05 + e * band(above(idx, 8), below(idx, 25));",
    "reg06 = reg06 + e * band(above(idx, 24), below(idx, 86));",
    "reg07 = reg07 + e * band(above(idx, 85), below(idx, 341));",
    "x = 0.5; y = 0.5; a = 0;",
]

pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0;",
    "ang_xw = 0.25; ang_yz = 0.55; ang_cam = 0.0; fib_ph = 0.0;",
    "i = 0; loop(512, gmegabuf(2000 + i) = 0; i = i + 1;);",
]
ref_rms = 0.15498
for (b0, r0), (b1, r1) in zip(MEASURED_PTS[:-1], MEASURED_PTS[1:]):
    span = b1 - b0
    pfi.append(
        f"k = {b0}; loop({span + 1}, "
        f"fr = (k - {b0}) / {float(span):.1f}; "
        f"gmegabuf(2000 + k) = {ref_rms:.5f} / ({r0:.5f} + ({r1 - r0:.5f}) * fr); "
        f"k = k + 1;);"
    )

pf = [
    "dt = if(has_t, max(0.0, min(0.05, time - prev_t)), 0.0);",
    "prev_t = time; has_t = 1; t_elap = t_elap + dt;",
    "q30 = aspectx; q31 = aspecty; q29 = pixelsx / max(1.0, pixelsy);",
    # 1. Flat time-domain silence gate (-77.2 dBFS)
    "time_rms = sqrt(reg00 / max(1, reg01));",
    "is_active = above(time_rms, 0.00005);",
    "q5 = is_active;",
    # 2. Calibrated 4-band total RMS + adaptive EMA normalization
    "e0 = sqrt(reg04); e1 = sqrt(reg05); e2 = sqrt(reg06); e3 = sqrt(reg07);",
    "a_ema = min(0.25, dt * 0.45) * is_active;",
    "ema0 = ema0 + a_ema * (max(0.005, e0) - ema0);",
    "ema1 = ema1 + a_ema * (max(0.003, e1) - ema1);",
    "ema2 = ema2 + a_ema * (max(0.002, e2) - ema2);",
    "ema3 = ema3 + a_ema * (max(0.0008, e3) - ema3);",
    "r0 = if(is_active, max(0.0, min(1.0, (e0 / max(0.005, ema0) - 0.42) / 1.25)), 0.0);",
    "r1 = if(is_active, max(0.0, min(1.0, (e1 / max(0.003, ema1) - 0.42) / 1.25)), 0.0);",
    "r2 = if(is_active, max(0.0, min(1.0, (e2 / max(0.002, ema2) - 0.42) / 1.25)), 0.0);",
    "r3 = if(is_active, max(0.0, min(1.0, (e3 / max(0.0008, ema3) - 0.42) / 1.25)), 0.0);",
    "atk = min(1.0, dt * 30.0); rel = min(1.0, dt * 6.5);",
    "sm0 = sm0 + (r0 - sm0) * if(above(r0, sm0), atk, rel);",
    "sm1 = sm1 + (r1 - sm1) * if(above(r1, sm1), atk, rel);",
    "sm2 = sm2 + (r2 - sm2) * if(above(r2, sm2), atk, rel);",
    "sm3 = sm3 + (r3 - sm3) * if(above(r3, sm3), atk, rel);",
    "q1 = sm0; q2 = sm1; q3 = sm2; q4 = sm3;",
    # 3. Beat & 16 / 32 / 64-beat phrase clock
    "kick_ratio = if(is_active, e0 / max(0.005, ema0), 0.0);",
    "since_onset = t_elap - last_onset_t;",
    "is_onset = band(is_active, band(above(kick_ratio, 1.38), above(since_onset, 0.30)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_onset, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_onset, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat64 = beat_phase - int(beat_phase / 64.0) * 64.0;",
    "bar16 = int(beat64 / 16.0);",
    "new_bar16 = bnot(equal(bar16, prev_bar16));",
    "prev_bar16 = bar16;",
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 8.0));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    # 4. Restrained DARK indigo & amber-slate atmospheric washes (<= 0.11 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. 64-beat Torus-Knot Winding Ladder: (2,3) -> (3,5) -> (5,8) -> (1,1) Villarceau fibers!
    "b_in = beat64 - bar16 * 16.0;",
    "w_raw = max(0.0, min(1.0, (b_in - 13.5) / 2.5));",
    "w_next = w_raw * w_raw * (3.0 - 2.0 * w_raw);",
    "pA = if(equal(bar16, 0), 2.0, if(equal(bar16, 1), 3.0, if(equal(bar16, 2), 5.0, 1.0)));",
    "qA = if(equal(bar16, 0), 3.0, if(equal(bar16, 1), 5.0, if(equal(bar16, 2), 8.0, 1.0)));",
    "pB = if(equal(bar16, 0), 3.0, if(equal(bar16, 1), 5.0, if(equal(bar16, 2), 1.0, 2.0)));",
    "qB = if(equal(bar16, 0), 5.0, if(equal(bar16, 1), 8.0, if(equal(bar16, 2), 1.0, 3.0)));",
    "q6 = pA; q7 = qA; q8 = pB; q9 = qB; q10 = w_next;",
    # 6. True 4D Isoclinic Double Rotation & Clifford Aspect Angle eta
    #    Low drives the 4th-dim (x,w) inversion speed; Mid modulates eta (inner ring <-> outer shell)!
    "ang_xw = ang_xw + dt * (0.34 + 1.05 * sm0 + 0.65 * kick_env);",
    "ang_yz = ang_yz + dt * (0.28 + 0.55 * sm2);",
    "ang_cam = ang_cam + dt * (0.14 + 0.22 * sm1);",
    "fib_ph = fib_ph + dt * (0.40 + 0.75 * sm2);",
    "eta = 0.7854 + 0.34 * sin(beat64 * 0.19634954) + 0.28 * (sm1 - 0.35);",
    "q11 = t_elap; q12 = beat64; q15 = fib_ph;",
    "q13 = cos(eta); q14 = sin(eta);",
    "q16 = 0.78 * (1.0 + 0.14 * sm0 + 0.06 * kick_env);",
    "q17 = cos(ang_xw); q18 = sin(ang_xw);",
    "q19 = cos(ang_yz); q20 = sin(ang_yz);",
    "q21 = cos(ang_cam); q22 = sin(ang_cam);",
]

# warp: silky 4-tap liquid-glass advection (ZERO b1n grey fog!)
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.4 + float2(q11 * 0.03, -q11 * 0.025)).xy - 0.5;",
    "    float2 duv = -rdir * (0.0014 + 0.0032 * q1) * smoothstep(0.02, 0.35, r) - tdir * (0.0010 + 0.0022 * q3) + n2 * (0.0006 + 0.0014 * q2);",
    "    float2 u1 = uv + duv;",
    "    float2 px1 = texsize.zw * 1.4;",
    "    float3 p0 = GetPixel(u1);",
    "    float3 p4 = 0.25 * (GetPixel(u1 + float2(px1.x, px1.y)) + GetPixel(u1 + float2(-px1.x, px1.y)) + GetPixel(u1 + float2(px1.x, -px1.y)) + GetPixel(u1 + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.40);",
    "    float dec = 0.78 + 0.06 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.4 / 255.0));",
    "}",
]

# comp: blur-gradient liquid-glass refraction + high-pass bloom + subtle 4D stereographic horizon caustics!
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Subtle 4D stereographic depth wash & restrained dark indigo/bronze atmospheric washes",
    "    float3 wCol0 = float3(0.012, 0.024, 0.115);",  # deep midnight indigo
    "    float3 wCol1 = float3(0.075, 0.040, 0.010);",  # dark smoked bronze
    "    float3 wCol2 = float3(0.010, 0.048, 0.095);",  # deep arctic slate-blue
    "    float3 wCol3 = float3(0.042, 0.046, 0.068);",  # dark graphite indigo
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.45 + 0.55 * (1.0 - smoothstep(0.25, 1.50, p_rad));",
    "    float3 col = washCol * q25 * wVig;",
    "    // Subtle stereographic S^3 equatorial caustic ring breathing with 4D rotation",
    "    float rHopf = 0.58 + 0.16 * q13 + 0.08 * q1;",
    "    float hRing = exp(-pow((p_rad - rHopf) * 8.0, 2.0)) * (0.06 + 0.12 * q2);",
    "    float hAng = atan2(p.y, p.x);",
    "    float hWave = 0.5 + 0.5 * cos(hAng * (q6 + q7) - q15 * 1.6);",
    "    col += lerp(float3(0.06, 0.24, 0.62), float3(0.55, 0.30, 0.08), hWave) * hRing * (0.35 + 0.65 * hWave);",
    "    // 2. Liquid-glass blur-gradient refraction of the 4D Clifford Hopf & Villarceau fibers!",
    "    float2 dB = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * dB) - GetBlur1(uv - float2(1.0, 0.0) * dB);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * dB) - GetBlur1(uv - float2(0.0, 1.0) * dB);",
    "    float2 uv_ref = uv - float2(lum(b_dx), lum(b_dy)) * (0.030 + 0.045 * q3);",
    "    float3 crisp = GetPixel(uv_ref);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    // Subtle chromatic edge-dispersion split along the refraction gradient for smoked-crystal 4D depth!",
    "    float2 disp = float2(lum(b_dx), lum(b_dy)) * (0.012 + 0.018 * q4);",
    "    float3 specDisp = float3(GetPixel(uv_ref + disp).r, crisp.g, GetPixel(uv_ref - disp).b);",
    "    col += lerp(crisp, specDisp, 0.45) * (1.05 + 0.28 * q1) + bloom * (0.48 + 0.32 * q2);",
    "    // Soft outer fade near extreme edges while letting 4D inversions fill the whole widescreen canvas",
    "    float edgeMask = 1.0 - 0.55 * smoothstep(1.35, 2.05, p_rad);",
    "    col *= edgeMask;",
    "    col = max(float3(0.0, 0.0, 0.0), col - (1.4 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.30);",
    "}",
]

parts = []
parts.extend(header)
parts.extend(wave0_cfg)
parts.extend(emit_block("wave_0_per_point", wave0_pts))
parts.extend(wave1_cfg)
parts.extend(emit_block("wave_1_per_point", wave1_pts))
parts.extend(wave2_cfg)
parts.extend(emit_block("wave_2_per_frame", wave2_pf))
parts.extend(emit_block("wave_2_per_point", wave2_pts))
parts.extend(wave3_cfg)
parts.extend(emit_block("wave_3_per_frame", wave3_pf))
parts.extend(emit_block("wave_3_per_point", wave3_pts))
parts.extend(emit_block("per_frame_init_", pfi))
parts.extend(emit_block("per_frame_", pf))
parts.extend(emit_block("warp_", warp, backtick=True))
parts.extend(emit_block("comp_", comp, backtick=True))

out_dir = pathlib.Path(args.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / args.out_name
out_path.write_text("\n".join(parts) + "\n", encoding="utf-8")
print(f"Wrote {out_path} ({len(parts)} lines)")
