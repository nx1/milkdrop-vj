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

parser = argparse.ArgumentParser(description="Generate nx1_lagrange_trojans_v0.milk (Domain I, Idea 2).")
default_dir = os.environ.get("TROJANS_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("TROJANS_OUT_NAME", "nx1_lagrange_trojans_v0.milk")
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
    "sx=1.00000",
    "sy=1.00000",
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
# gmegabuf layout:
#   400..1167  : 128 real symplectic CR3BP Trojan & Horseshoe particles (6 doubles each: x, y, z, vx, vy, vz)
#                0..63   = L4 / L5 Trojan tadpole & Lissajous halo swarms (32 at L4, 32 at L5)
#                64..127 = Sweeping horseshoe & L3-crossing resonance streams
#   1200..1327 : per-particle phase / halo seed / family tag
#   2000..2511 : Stage 0 measured FFT inverse-gain table
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Wave 0: 128 Real CR3BP Trojan & Horseshoe Comet Streaks (128 bodies x 4 pts = 512 pts)
#   Each body draws a 2-point velocity-aligned glowing comet streak (pts 1..2) bracketed
#   by a=0 jump breaks (pts 0 and 3) so there are zero stray connecting lines!
#   L4 leading Trojans glow electric cyan-teal; L5 trailing Trojans glow molten copper-amber;
#   Horseshoe L3-crossers glow luminous indigo-ice with bright turning-point glints!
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
    "wavecode_0_r=0.200",
    "wavecode_0_g=0.800",
    "wavecode_0_b=0.980",
    "wavecode_0_a=0.900",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "pid = int(idx / 4);",
    "seg = idx - pid * 4;",
    "off = 400 + pid * 6;",
    "px0 = gmegabuf(off + 0);",
    "py0 = gmegabuf(off + 1);",
    "pz0 = gmegabuf(off + 2);",
    "vx0 = gmegabuf(off + 3);",
    "vy0 = gmegabuf(off + 4);",
    "vz0 = gmegabuf(off + 5);",
    # Stretch streak backward along instantaneous co-rotating velocity (clamped to prevent comb sticks!)
    "vlen = sqrt(vx0*vx0 + vy0*vy0 + vz0*vz0) + 0.0001;",
    "v_clamp = min(1.0, 0.55 / vlen);",
    "trail_dt = if(equal(seg, 1), -(0.055 + 0.055 * q3) * v_clamp, 0.0);",
    "bx = px0 + vx0 * trail_dt;",
    "by = py0 + vy0 * trail_dt;",
    "bz = (pz0 + vz0 * trail_dt) * (0.75 + 0.95 * q2);",
    # Scale CR3BP unit circle (r=1) to screen radius q16 (~0.52, breathing with Low q1)
    "sc = q16;",
    "x0 = bx * sc; y0 = by * sc; z0 = bz * sc;",
    # Rotate orbital plane by cam_yaw (q17=cos, q18=sin), then tilt by cam_pitch (q22=cos, q23=sin)
    "x1 = x0 * q17 - y0 * q18;",
    "y1 = x0 * q18 + y0 * q17;",
    "y2 = y1 * q22 - z0 * q23;",
    "z2 = y1 * q23 + z0 * q22;",
    "persp = 3.2 / max(1.4, 3.2 - z2);",
    "sx_p = x1 * persp; sy_p = y2 * persp;",
    # Verified Trap #13 exact mapping (16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Color by orbital family:
    #   pid 0..31   -> L4 leading cloud (electric cyan-teal)
    #   pid 32..63  -> L5 trailing cloud (molten copper-amber)
    #   pid 64..127 -> Horseshoe L3-crossers (deep cobalt -> ice-gold turning glints on Treble q4)
    "is_horse = above(pid, 63);",
    "is_l5 = band(above(pid, 31), below(pid, 64));",
    "spd = min(1.0, sqrt(vx0*vx0 + vy0*vy0 + vz0*vz0) * 1.4);",
    "near_l3 = exp(-((bx + 1.0)*(bx + 1.0) + by*by) * 3.5);",
    "glint = near_l3 * (0.25 + 0.75 * q4);",
    "cr_c = if(is_horse, 0.22 + 0.65 * glint, if(is_l5, 0.94, 0.08 + 0.14 * q2));",
    "cg_c = if(is_horse, 0.48 + 0.42 * glint + 0.20 * spd, if(is_l5, 0.46 + 0.28 * q1, 0.76 + 0.18 * q2));",
    "cb_c = if(is_horse, 0.95, if(is_l5, 0.16 + 0.18 * q3, 0.96));",
    "depth = 0.42 + 0.58 * max(0.0, min(1.0, (z2 + 0.65) / 1.30));",
    "r = min(0.99, max(0.0, cr_c * depth));",
    "g = min(0.99, max(0.0, cg_c * depth));",
    "b = min(0.99, max(0.0, cb_c * depth));",
    "vis = band(above(seg, 0), below(seg, 3));",
    "a = min(0.96, max(0.0, vis * (0.48 + 0.36 * q1 + 0.28 * q3 + 0.25 * glint) * depth));",
]

# ---------------------------------------------------------------------------
# Wave 1: 512 Resonant Trojan Dust & 3D Lissajous Halo Filaments (bUseDots=1, thick dots)
#   Populates dense glowing tadpole/horseshoe dust clouds around the 128 master CR3BP bodies
#   plus fine Treble-reactive Lagrange-saddle sparks around L1, L2, and L3!
# ---------------------------------------------------------------------------
wave1_cfg = [
    "wavecode_1_enabled=1",
    "wavecode_1_samples=512",
    "wavecode_1_sep=0",
    "wavecode_1_bSpectrum=0",
    "wavecode_1_bUseDots=1",
    "wavecode_1_bDrawThick=1",
    "wavecode_1_bAdditive=1",
    "wavecode_1_scaling=1.00000",
    "wavecode_1_smoothing=0.00000",
    "wavecode_1_r=0.300",
    "wavecode_1_g=0.820",
    "wavecode_1_b=0.980",
    "wavecode_1_a=0.850",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "is_saddle = above(idx, 383);",
    # Part A (0..383): 3 companion dust / 3D Lissajous halo particles orbiting each of the 128 CR3BP bodies
    "pid = idx - int(idx / 128) * 128;",
    "sub = int(idx / 128);",
    "off = 400 + pid * 6;",
    "ang_s = idx * 2.3999632 + q11 * (0.9 + 0.4 * sub);",
    "spread = (0.042 + 0.028 * sub) * (1.0 + 0.35 * q2);",
    "bx_a = gmegabuf(off + 0) + spread * cos(ang_s);",
    "by_a = gmegabuf(off + 1) + spread * sin(ang_s);",
    "bz_a = gmegabuf(off + 2) * (0.85 + 1.05 * q2) + spread * 1.15 * sin(ang_s * 1.7 + q11 * 1.5);",
    # Part B (384..511): 128 Treble-reactive saddle sparks at L1 (0.78,0), L2 (1.18,0), L3 (-1.01,0)
    "si = idx - 384;",
    "s_grp = si - int(si / 3) * 3;",
    "cx_s = if(equal(s_grp, 0), 0.78, if(equal(s_grp, 1), 1.18, -1.01));",
    "sa = si * 2.3999632 + q11 * 2.4;",
    "sr_s = 0.025 + 0.095 * pow((si / 128.0), 0.7) * (1.0 + 0.4 * q4);",
    "bx_b = cx_s + sr_s * cos(sa);",
    "by_b = sr_s * sin(sa) * 1.35;",
    "bz_b = 0.08 * sin(sa * 2.0 + q11 * 3.0) * q4;",
    "bx = if(is_saddle, bx_b, bx_a);",
    "by = if(is_saddle, by_b, by_a);",
    "bz = if(is_saddle, bz_b, bz_a);",
    "sc = q16;",
    "x0 = bx * sc; y0 = by * sc; z0 = bz * sc;",
    "x1 = x0 * q17 - y0 * q18;",
    "y1 = x0 * q18 + y0 * q17;",
    "y2 = y1 * q22 - z0 * q23;",
    "z2 = y1 * q23 + z0 * q22;",
    "persp = 3.2 / max(1.4, 3.2 - z2);",
    "sx_p = x1 * persp; sy_p = y2 * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "depth = 0.35 + 0.65 * max(0.0, min(1.0, (z2 + 0.65) / 1.30));",
    "is_horse = above(pid, 63);",
    "is_l5 = band(above(pid, 31), below(pid, 64));",
    "r_a = if(is_horse, 0.25, if(is_l5, 0.92, 0.08));",
    "g_a = if(is_horse, 0.56, if(is_l5, 0.44, 0.80));",
    "b_a = if(is_horse, 0.96, if(is_l5, 0.16, 0.96));",
    "r = min(0.99, max(0.0, if(is_saddle, 0.88, r_a) * depth));",
    "g = min(0.99, max(0.0, if(is_saddle, 0.84, g_a) * depth));",
    "b = min(0.99, max(0.0, if(is_saddle, 0.62, b_a) * depth));",
    "tw = pow(max(0.0, sin(idx * 3.1 + q11 * 7.0)), 3.0);",
    "a_dust = (0.28 + 0.45 * q2 + 0.25 * q1) * depth;",
    "a_sad  = (0.06 + 0.85 * q4) * tw * depth * q5;",
    "a = min(0.95, max(0.0, if(is_saddle, a_sad, a_dust)));",
]

# ---------------------------------------------------------------------------
# Wave 2: Invisible (a=0) Flat Time-Domain Silence Gate (bSpectrum=0, -77.2 dBFS)
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Wave 3: Invisible (a=0) Measured-Tilt 4-Band Raw FFT Sensor (bSpectrum=1, 48 kHz)
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# per_frame_init: seed 128 authentic CR3BP Trojan & Horseshoe particles + FFT table
# ---------------------------------------------------------------------------
pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0;",
    "mu_base = 0.032;",
    # Seed 128 particles in gmegabuf(400..1167):
    #   0..31   : L4 tadpole swarm around angle +60 deg (+1.0472 rad)
    #   32..63  : L5 tadpole swarm around angle -60 deg (-1.0472 rad)
    #   64..127 : Horseshoe swarm spanning 65 deg .. 295 deg around L3 (-1, 0)
    "i = 0;",
    "loop(128, "
    "off = 400 + i * 6; "
    "is_h = above(i, 63); "
    "is_5 = band(above(i, 31), below(i, 64)); "
    "f = (i - is_5 * 32 - is_h * 64) / if(is_h, 64.0, 32.0); "
    "th0 = if(is_h, 1.05 + f * 4.18, if(is_5, -1.0472 + (f - 0.5) * 0.85, 1.0472 + (f - 0.5) * 0.85)); "
    "dr0 = if(is_h, 0.055 * sin(i * 2.39996), 0.042 * sin(i * 2.39996)); "
    "r0_p = 1.0 + dr0; "
    "gmegabuf(off + 0) = r0_p * cos(th0) - mu_base; "
    "gmegabuf(off + 1) = r0_p * sin(th0); "
    "gmegabuf(off + 2) = 0.22 * sin(i * 1.61803); "
    # Co-rotating velocity: azimuthal shear v_th = -1.5 * dr0 (exact Keplerian shear in co-rotating frame!)
    "vth = -1.5 * dr0; "
    "gmegabuf(off + 3) = -vth * sin(th0); "
    "gmegabuf(off + 4) =  vth * cos(th0); "
    "gmegabuf(off + 5) = 0.22 * cos(i * 1.61803); "
    "gmegabuf(1200 + i) = 0.03 + 0.04 * (i / 128.0); "
    "i = i + 1;);",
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

# ---------------------------------------------------------------------------
# per_frame: 4-band FFT split + 16/32/64-beat phrase clock + 128-body symplectic
#            Boris-Coriolis 3D CR3BP integrator!
# ---------------------------------------------------------------------------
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
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 9.0));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    # 4. Restrained DARK atmospheric washes (<= 0.11 luma, 0.0 in silence, zero white/pink)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.75))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 10.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. CR3BP parameters & 32 / 64-beat camera choreography
    #    Low pulses effective mass ratio mu slightly (0.026..0.038), breathing the L1/L2 potential necks!
    "mu_eff = 0.028 + 0.010 * sm0 + 0.004 * sin(beat64 * 0.19634954);",
    "q15 = mu_eff;",
    #    System screen scale breathes boldly with Low kicks
    "q16 = 0.62 * (1.0 + 0.13 * sm0 + 0.05 * kick_env);",
    #    64-beat tilt: 0 deg (top-down Roche map) -> 50 deg (3D Lissajous halo arches) -> 0 deg
    "cam_pitch = 0.87 * 0.5 * (1.0 - cos(beat64 * 0.09817477));",
    #    Slow co-rotating frame precession (1 full turn per 64 beats)
    "cam_yaw = beat64 * 0.09817477;",
    "q11 = t_elap; q12 = beat64;",
    "q17 = cos(cam_yaw); q18 = sin(cam_yaw);",
    "q22 = cos(cam_pitch); q23 = sin(cam_pitch);",
    #    32-beat tidal resonance transfer boost (pushes tadpoles toward horseshoe loops & re-captures!)
    "res_wave = 0.5 * (1.0 - cos(beat64 * 0.19634954));",
    "q14 = res_wave;",
    # 6. Symplectic Boris-Coriolis 3D CR3BP integration (NO linear friction inside co-orbital band,
    #    so L4/L5 remain dynamically Coriolis-stabilized instead of spiraling into M1!)
    "h_step = dt * (0.55 + 0.65 * sm2 + 0.25 * sm0);",
    "c_cor = cos(2.0 * h_step); s_cor = sin(2.0 * h_step);",
    "m1 = 1.0 - mu_eff; m2 = mu_eff;",
    "i = 0;",
    "loop(128, "
    "off = 400 + i * 6; "
    "px = gmegabuf(off + 0); py = gmegabuf(off + 1); pz = gmegabuf(off + 2); "
    "vx = gmegabuf(off + 3); vy = gmegabuf(off + 4); vz = gmegabuf(off + 5); "
    # Softened distances to primary (-mu,0,0) and secondary (1-mu,0,0)
    "dx1 = px + mu_eff; dx2 = px - m1; "
    "r1_2 = dx1*dx1 + py*py + pz*pz + 0.04; r1_3 = r1_2 * sqrt(r1_2); "
    "r2_2 = dx2*dx2 + py*py + pz*pz + 0.024; r2_3 = r2_2 * sqrt(r2_2); "
    # Exact CR3BP gravitational + centrifugal acceleration
    "ax = px - m1 * dx1 / r1_3 - m2 * dx2 / r2_3; "
    "ay = py - m1 * py / r1_3 - m2 * py / r2_3; "
    "az = -m1 * pz / r1_3 - m2 * pz / r2_3; "
    # Half-kick + exact 2D Coriolis rotation (+2vy, -2vx) + half-kick (symplectic Boris pusher!)
    "vx1 = vx + 0.5 * h_step * ax; vy1 = vy + 0.5 * h_step * ay; vz1 = vz + 0.5 * h_step * az; "
    "vx2 = vx1 * c_cor + vy1 * s_cor; vy2 = -vx1 * s_cor + vy1 * c_cor; "
    "vx = vx2 + 0.5 * h_step * ax; vy = vy2 + 0.5 * h_step * ay; vz = vz1 + 0.5 * h_step * az; "
    # Soft annulus wall ONLY outside the co-orbital band (r < 0.80 or r > 1.20) + speed limiter
    # Preserves authentic L4/L5 tadpoles and L3 horseshoes without secular drag collapse!
    "rr = sqrt(px*px + py*py) + 0.0001; "
    "is_h = above(i, 63); "
    "band_w = if(is_h, 0.19, 0.14); "
    "r_exc = max(0.0, abs(rr - 1.0) - band_w) * if(above(rr, 1.0), 1.0, -1.0); "
    "vx = vx - (px / rr) * r_exc * h_step * 2.8; "
    "vy = vy - (py / rr) * r_exc * h_step * 2.8; "
    # Subtle tangential tidal resonance pulse on beats + gentle z-oscillation energy maintenance
    "tang = (res_wave * 0.06 + kick_env * 0.09) * if(is_h, 1.0, 0.45) * sin(i * 1.3 + t_elap * 0.65); "
    "vx = vx - (py / rr) * tang * h_step; vy = vy + (px / rr) * tang * h_step; "
    "spd2 = vx*vx + vy*vy; "
    "s_cap = if(above(spd2, 0.25), 0.50 / sqrt(spd2), 1.0); "
    "vx = vx * s_cap; vy = vy * s_cap; "
    "px = px + vx * h_step; py = py + vy * h_step; pz = pz + vz * h_step; "
    # Respawn guard if a body gets ejected near M2 (r2 < 0.22) or leaves co-orbital zone (r < 0.65 or r > 1.38)
    "bad = bor(below(r2_2, 0.055), bor(below(rr, 0.66), above(rr, 1.38))); "
    "re_th = if(is_h, 3.14159 + (i - 96) * 0.045, if(above(i, 31), -1.0472 + (i - 48) * 0.02, 1.0472 + (i - 16) * 0.02)); "
    "re_dr = 0.035 * sin(i * 2.39996); "
    "px = if(bad, (1.0 + re_dr) * cos(re_th) - mu_eff, px); py = if(bad, (1.0 + re_dr) * sin(re_th), py); "
    "pz = if(bad, 0.20 * sin(i * 1.618), pz); "
    "re_vth = -1.5 * re_dr; "
    "vx = if(bad, -re_vth * sin(re_th), vx); vy = if(bad, re_vth * cos(re_th), vy); vz = if(bad, 0.20 * cos(i * 1.618), vz); "
    "gmegabuf(off + 0) = px; gmegabuf(off + 1) = py; gmegabuf(off + 2) = pz; "
    "gmegabuf(off + 3) = vx; gmegabuf(off + 4) = vy; gmegabuf(off + 5) = vz; "
    "i = i + 1;);",
]

# ---------------------------------------------------------------------------
# warp: Co-Rotating Orbital Wake Advection (silky curved orbital wakes -> exact #000000!)
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.5 + float2(q11 * 0.04, -q11 * 0.03)).xy - 0.5;",
    "    float swirl = (0.0014 + 0.0024 * q3) * smoothstep(0.05, 0.28, r) * (1.0 - smoothstep(0.45, 0.72, r));",
    "    float push  = (0.0004 + 0.0018 * q1) * smoothstep(0.08, 0.42, r);",
    "    float2 duv = -tdir * swirl - rdir * push + n2 * (0.0005 + 0.0012 * q2);",
    "    float2 u1 = uv + duv;",
    "    float2 px1 = texsize.zw * 1.45;",
    "    float3 p0 = GetPixel(u1);",
    "    float3 p4 = 0.25 * (GetPixel(u1 + float2(px1.x, px1.y)) + GetPixel(u1 + float2(-px1.x, px1.y)) + GetPixel(u1 + float2(px1.x, -px1.y)) + GetPixel(u1 + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.40);",
    "    float dec = 0.85 + 0.06 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.0 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: Exact Perspective Ray-Plane Intersection of CR3BP Jacobi/Roche Potential
#       + Blur-Gradient Liquid-Plasma Refraction of Trojan Swarms
#       + Primary Star M1, Secondary Planet M2, L4/L5 Wells & Safe Dark Washes!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Short rapid DARK atmospheric wash (<= 0.11 luma, 0.0 in silence, zero white/pink)",
    "    float wAmt = q25;",
    "    float3 wCol0 = float3(0.014, 0.042, 0.120);",  # midnight blue
    "    float3 wCol1 = float3(0.014, 0.090, 0.042);",  # deep forest green
    "    float3 wCol2 = float3(0.110, 0.018, 0.025);",  # dark oxblood red
    "    float3 wCol3 = float3(0.062, 0.068, 0.078);",  # dark slate grey
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.50 + 0.50 * (1.0 - smoothstep(0.20, 1.35, p_rad));",
    "    float3 col = washCol * wAmt * wVig;",
    "    // 2. Exact closed-form perspective intersection with the tilted z=0 CR3BP orbital plane",
    "    float D = 3.2;",
    "    float cp = q22; float sp = q23;",
    "    float cy = q17; float sy = q18;",
    "    float denom = max(0.35, cp * D + p.y * sp);",
    "    float y1 = (p.y * D) / denom;",
    "    float x1 = p.x * (D - y1 * sp) / D;",
    "    // Un-rotate by -cam_yaw and un-scale by system scale q16 -> exact CR3BP (rx, ry)",
    "    float inv_sc = 1.0 / max(0.15, q16);",
    "    float rx = (x1 * cy + y1 * sy) * inv_sc;",
    "    float ry = (-x1 * sy + y1 * cy) * inv_sc;",
    "    float rPlane = length(float2(rx, ry));",
    "    // 3. Analytical CR3BP Jacobi / Roche Effective Potential Hill Contours (fades cleanly to 0 at r=1.55)",
    "    if (rPlane < 1.62 && p_rad < 0.96)",
    "    {",
    "        float mu = q15;",
    "        float m1 = 1.0 - mu;",
    "        float r1 = length(float2(rx + mu, ry)) + 0.04;",
    "        float r2 = length(float2(rx - m1, ry)) + 0.025;",
    "        float omega = 0.5 * (rx * rx + ry * ry) + m1 / r1 + mu / r2;",
    "        // Analytical gradient magnitude |grad(omega)| for constant screen-pixel line thickness!",
    "        float2 gOm = float2(rx - m1 * (rx + mu) / (r1 * r1 * r1) - mu * (rx - m1) / (r2 * r2 * r2),",
    "                            ry - m1 * ry / (r1 * r1 * r1) - mu * ry / (r2 * r2 * r2));",
    "        float gMag = max(0.12, length(gOm));",
    "        float planeFade = (1.0 - smoothstep(1.18, 1.56, rPlane)) * (1.0 - smoothstep(0.80, 0.96, p_rad));",
    "        float pf2 = planeFade * planeFade;",
    "        // Inner well mask eliminates high-frequency contour Moire deep inside M1 and M2",
    "        float innerMask = smoothstep(0.46, 0.66, r1) * smoothstep(0.16, 0.25, r2);",
    "        // Fine Prussian-blue / slate Hill equipotentials breathing gently with Low (q1)",
    "        float cFreq = 18.0;",
    "        float cPhase = omega * cFreq - q1 * 1.4;",
    "        float distLine = abs(frac(cPhase + 0.5) - 0.5) / (gMag * 0.45 + 0.55);",
    "        float contour = (1.0 - smoothstep(0.025, 0.095, distLine)) * innerMask;",
    "        // Highlight the critical L4/L5 Trojan islands (omega ~ 1.48..1.52) and L1/L2/L3 separatrix (omega ~ 1.58..1.65)",
    "        float sepGlow = exp(-pow((omega - 1.59) * 14.0, 2.0)) * innerMask;",
    "        float trojWell = exp(-pow((omega - 1.495) * 18.0, 2.0)) * innerMask;",
    "        float3 hillCol = lerp(float3(0.06, 0.24, 0.46), float3(0.10, 0.54, 0.68), trojWell);",
    "        col += hillCol * contour * pf2 * (0.30 + 0.42 * q1 + 0.28 * q24);",
    "        col += float3(0.04, 0.26, 0.42) * trojWell * pf2 * (0.16 + 0.22 * q2);",
    "        col += float3(0.48, 0.17, 0.08) * sepGlow * pf2 * (0.15 + 0.40 * q1 + 0.30 * q24);",
    "        // 4. Primary Star M1 (-mu, 0) and Secondary Gas Giant M2 (1-mu, 0) locked to the exact CR3BP plane!",
    "        float dM1 = length(float2(rx + mu, ry));",
    "        float dM2 = length(float2(rx - m1, ry));",
    "        float starCore = exp(-dM1 * dM1 * 220.0) * (0.95 + 0.45 * q1 + 0.25 * q24);",
    "        float starHalo = exp(-dM1 * 7.5) * (1.0 - smoothstep(0.15, 0.55, dM1)) * (0.35 + 0.25 * q1);",
    "        col += float3(1.00, 0.78, 0.48) * starCore + float3(0.85, 0.36, 0.10) * starHalo;",
    "        float plCore = exp(-dM2 * dM2 * 650.0) * (0.95 + 0.40 * q2);",
    "        float plHill = exp(-pow((dM2 - 0.19) * 28.0, 2.0)) * (0.22 + 0.42 * q4);",
    "        col += float3(0.32, 0.80, 1.00) * plCore + float3(0.10, 0.45, 0.85) * plHill;",
    "        // Subtle L4 (+60 deg) and L5 (-60 deg) equilibrium beacons",
    "        float dL4 = length(float2(rx - (0.5 - mu), ry - 0.8660254));",
    "        float dL5 = length(float2(rx - (0.5 - mu), ry + 0.8660254));",
    "        col += float3(0.08, 0.72, 0.88) * exp(-dL4 * dL4 * 90.0) * (0.18 + 0.28 * q2);",
    "        col += float3(0.92, 0.40, 0.14) * exp(-dL5 * dL5 * 90.0) * (0.18 + 0.28 * q2);",
    "    }",
    "    // 5. Blur-gradient liquid-plasma refraction of the orbiting Trojan & Horseshoe swarms",
    "    float outerEdge = 1.0 - smoothstep(0.78, 0.96, p_rad);",
    "    float outerEnv = outerEdge * outerEdge;",
    "    float2 d = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * d) - GetBlur1(uv - float2(1.0, 0.0) * d);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * d) - GetBlur1(uv - float2(0.0, 1.0) * d);",
    "    float2 uv_ref = uv - float2(lum(b_dx), lum(b_dy)) * (0.035 + 0.045 * q3);",
    "    float3 crisp = GetPixel(uv_ref);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    col += (crisp * (1.30 + 0.35 * q1) + bloom * (0.72 + 0.42 * q2)) * outerEnv;",
    "    // Soft exponential rolloff preserving exact #000000 where col == 0",
    "    ret = 1.0 - exp(-col * 1.35);",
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
