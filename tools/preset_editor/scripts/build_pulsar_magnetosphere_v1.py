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

parser = argparse.ArgumentParser(description="Generate nx1_pulsar_magnetosphere_v1.milk (Domain I, Idea 1 — v1).")
default_dir = os.environ.get("PULSAR_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PULSAR_OUT_NAME", "nx1_pulsar_magnetosphere_v1.milk")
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
# Wave 0: Pulsing 3D Closed Dipole Magnetosphere with Traveling Alfvén Waves
#   16 nested dipole arches (2 staggered shells x 8 longitudes, 32 pts each = 512 pts).
#   Boldly expands (+28% on Low kicks) and ripples with standing/traveling magnetic
#   Alfvén waves along each arch from pole to equator!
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
    "wavecode_0_g=0.720",
    "wavecode_0_b=0.980",
    "wavecode_0_a=0.880",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "arch = int(idx / 32);",
    "seg = idx - arch * 32;",
    "is_inner = above(arch, 7);",
    "az_i = arch - is_inner * 8;",
    "phi = (az_i + is_inner * 0.5) * 0.78539816;",
    "t_seg = max(0.0, min(1.0, (seg - 1.0) / 29.0));",
    "th = 0.14 + t_seg * 2.8615926;",
    "sth = sin(th); cth = cos(th);",
    # Bold Low-band expansion (+28%) + Mid-band traveling Alfvén wave along each magnetic arch
    "alfven = 1.0 + (0.15 * q1 + 0.10 * q2) * sin(th * 5.0 - q11 * 8.5 + az_i * 0.7854) * sth;",
    "r_max = if(is_inner, 0.35, 0.56) * (1.0 + 0.28 * q1 + 0.12 * q24) * alfven;",
    "rad = r_max * sth * sth;",
    "mx = rad * sth * cos(phi);",
    "my = rad * sth * sin(phi);",
    "mz = rad * cth;",
    # Transform from magnetic frame into 3D observer screen frame via gmegabuf(300..308)
    "px = gmegabuf(300) * mx + gmegabuf(301) * my + gmegabuf(302) * mz;",
    "py = gmegabuf(303) * mx + gmegabuf(304) * my + gmegabuf(305) * mz;",
    "pz = gmegabuf(306) * mx + gmegabuf(307) * my + gmegabuf(308) * mz;",
    "persp = 3.0 / max(1.4, 3.0 - pz);",
    "sx_p = px * persp; sy_p = py * persp;",
    # Verified Trap #13 exact mapping (works on 16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Traveling current pulse glowing along each arch + bold Low/Mid color surge
    "depth = 0.38 + 0.62 * max(0.0, min(1.0, (pz + 0.65) / 1.30));",
    "pulse_w = 0.5 + 0.5 * sin(t_seg * 6.283185 - q14 * 4.5 + az_i * 0.7854);",
    "pole_w = pow(abs(cth), 2.0);",
    "is_north = above(cth, 0.0);",
    # Palette: deep electric cobalt -> cyan-emerald surges + smoldering copper-crimson south cusp
    "base_r = 0.08 + 0.16 * q2 + 0.12 * q1 * pulse_w + pole_w * if(is_north, 0.08, 0.82);",
    "base_g = 0.42 + 0.36 * q2 + 0.18 * q1 * pulse_w + pole_w * if(is_north, 0.42, 0.18);",
    "base_b = 0.85 + 0.12 * q1 + pole_w * if(is_north, 0.14, -0.52);",
    "r = min(0.99, max(0.0, base_r * depth));",
    "g = min(0.99, max(0.0, base_g * depth));",
    "b = min(0.99, max(0.0, base_b * depth));",
    "end_fade = sin(t_seg * 3.14159265);",
    "vis = band(above(seg, 0), below(seg, 31));",
    "a = min(0.96, max(0.0, vis * (0.34 + 0.48 * q1 + 0.32 * q2 + 0.18 * q24) * depth * (0.38 + 0.62 * end_fade)));",
]

# ---------------------------------------------------------------------------
# Wave 1: Open Polar-Cap Parker-Spiral Ribbons (384 pts, continuous lines!)
#         + Treble-Driven Synchrotron Orbiting Filaments (128 pts)
#   Switched to continuous lines with a=0 breaks so the open polar streams and
#   swept-back spiral wakes look vivid and cohesive instead of faint isolated dots!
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
    "wavecode_1_r=0.250",
    "wavecode_1_g=0.850",
    "wavecode_1_b=0.960",
    "wavecode_1_a=0.880",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "is_ring = above(idx, 383);",
    # --- Part A (idx 0..383): 12 open Parker-spiral polar ribbons (6 north, 6 south) x 32 pts ---
    "str_i = int(idx / 32);",
    "seg_i = idx - str_i * 32;",
    "hemi = if(below(str_i, 6), 1.0, -1.0);",
    "s_az = (str_i - below(hemi, 0) * 6) * 1.0471975 + q12 * 0.5;",
    "u_f = max(0.0, min(1.0, (seg_i - 1.0) / 29.0));",
    "r_open = 0.04 + u_f * (0.68 + 0.16 * q3);",
    "cone_th = 0.12 + 0.42 * pow(u_f, 0.85);",
    "mx_a = r_open * sin(cone_th) * cos(s_az);",
    "my_a = r_open * sin(cone_th) * sin(s_az);",
    "mz_a = hemi * r_open * cos(cone_th);",
    "sx0 = gmegabuf(310) * mx_a + gmegabuf(311) * my_a + gmegabuf(312) * mz_a;",
    "sy0 = gmegabuf(313) * mx_a + gmegabuf(314) * my_a + gmegabuf(315) * mz_a;",
    "sz0 = gmegabuf(316) * mx_a + gmegabuf(317) * my_a + gmegabuf(318) * mz_a;",
    # Relativistic Parker backward spiral sweep (intensifies with High-Mid q3)
    "sw = -(1.35 + 0.65 * q3) * u_f * u_f;",
    "csw = cos(sw); ssw = sin(sw);",
    "sx1 = sx0 * csw - sz0 * ssw;",
    "sz1 = sx0 * ssw + sz0 * csw;",
    "sy1 = sy0;",
    "py_a0 = sy1 * q22 - sz1 * q23;",
    "pz_a  = sy1 * q23 + sz1 * q22;",
    "px_a  = sx1 * q17 - py_a0 * q18;",
    "py_a  = sx1 * q18 + py_a0 * q17;",
    # --- Part B (idx 384..511): 4 Equatorial Treble Synchrotron Arcs (32 pts each) ---
    "arc_i = int((idx - 384) / 32);",
    "aseg  = (idx - 384) - arc_i * 32;",
    "ua = max(0.0, min(1.0, (aseg - 1.0) / 29.0));",
    "a_ang = arc_i * 1.5707963 + q12 * 1.5 + ua * (0.95 + 0.45 * q4);",
    "a_rad = (0.52 + 0.14 * q1 + 0.08 * sin(arc_i * 2.1 + q11 * 3.0)) * (1.0 + 0.06 * sin(ua * 12.566 - q11 * 12.0) * q4);",
    "bx0 = a_rad * cos(a_ang); bz0 = a_rad * sin(a_ang); by0 = 0.06 * sin(a_ang * 2.0 + q11 * 4.0) * q4;",
    "py_b0 = by0 * q22 - bz0 * q23;",
    "pz_b  = by0 * q23 + bz0 * q22;",
    "px_b  = bx0 * q17 - py_b0 * q18;",
    "py_b  = bx0 * q18 + py_b0 * q17;",
    # Select Part A or Part B
    "px = if(is_ring, px_b, px_a);",
    "py = if(is_ring, py_b, py_a);",
    "pz = if(is_ring, pz_b, pz_a);",
    "persp = 3.0 / max(1.4, 3.0 - pz);",
    "sx_p = px * persp; sy_p = py * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "depth = 0.35 + 0.65 * max(0.0, min(1.0, (pz + 0.70) / 1.40));",
    # Traveling wave packets along open polar ribbons
    "pkt_glow = 0.35 + 0.65 * pow(0.5 + 0.5 * sin(u_f * 9.4247 - q14 * 8.0 + str_i), 2.0);",
    "r_a = if(above(hemi, 0), 0.08, 0.94);",
    "g_a = if(above(hemi, 0), 0.84, 0.34);",
    "b_a = if(above(hemi, 0), 0.98, 0.16);",
    "r = min(0.99, max(0.0, if(is_ring, 0.45 + 0.45 * q4, r_a) * depth));",
    "g = min(0.99, max(0.0, if(is_ring, 0.82, g_a) * depth));",
    "b = min(0.99, max(0.0, if(is_ring, 0.98, b_a) * depth));",
    "vis_a = band(above(seg_i, 0), below(seg_i, 31));",
    "vis_b = band(above(aseg, 0), below(aseg, 31));",
    "a_open = vis_a * (0.16 + 0.78 * q3 + 0.20 * q24) * sin(u_f * 3.14159265) * pkt_glow * depth;",
    "a_ring = vis_b * (0.04 + 0.86 * q4) * sin(ua * 3.14159265) * depth * q5;",
    "a = min(0.95, max(0.0, if(is_ring, a_ring, a_open)));",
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
# per_frame_init
# ---------------------------------------------------------------------------
pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0; f_cnt = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "beat_period = 0.46875;",
    "beat_phase = 0.0;",
    "last_onset_t = -1.0;",
    "prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0;",
    "shock_r = 1.2; shock_a = 0.0;",
    "kick_env = 0.0;",
    "flow_phase = 0.0;",
    "nutation = 0.0;",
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
# per_frame: calibrated 4-band split, beat clock, kick shockwaves, 3D matrices
# ---------------------------------------------------------------------------
pf = [
    "dt = if(has_t, max(0.0, min(0.08, time - prev_t)), 0.0);",
    "prev_t = time; has_t = 1; t_elap = t_elap + dt; f_cnt = f_cnt + 1;",
    "q16 = below(f_cnt, 3);",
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
    # Punchier dynamic curve in [0, 1] so fields visibly surge on music
    "r0 = if(is_active, max(0.0, min(1.0, (e0 / max(0.005, ema0) - 0.42) / 1.25)), 0.0);",
    "r1 = if(is_active, max(0.0, min(1.0, (e1 / max(0.003, ema1) - 0.42) / 1.25)), 0.0);",
    "r2 = if(is_active, max(0.0, min(1.0, (e2 / max(0.002, ema2) - 0.42) / 1.25)), 0.0);",
    "r3 = if(is_active, max(0.0, min(1.0, (e3 / max(0.0008, ema3) - 0.42) / 1.25)), 0.0);",
    "atk = min(1.0, dt * 32.0); rel = min(1.0, dt * 7.0);",
    "sm0 = sm0 + (r0 - sm0) * if(above(r0, sm0), atk, rel);",
    "sm1 = sm1 + (r1 - sm1) * if(above(r1, sm1), atk, rel);",
    "sm2 = sm2 + (r2 - sm2) * if(above(r2, sm2), atk, rel);",
    "sm3 = sm3 + (r3 - sm3) * if(above(r3, sm3), atk, rel);",
    "q1 = sm0; q2 = sm1; q3 = sm2; q4 = sm3;",
    # 3. Low-band onset detector & BPM-locked 16 / 32 / 64-beat phrase clock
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
    # Fast kick impulse envelope (q24) + expanding magnetic shockwave ring (q27=radius, q28=alpha)
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 9.5));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    "launch_shock = band(is_onset, above(shock_r, 0.42));",
    "shock_r = if(launch_shock, 0.04, min(1.30, shock_r + dt * (0.95 + 0.55 * sm0)));",
    "shock_a = if(launch_shock, 1.0, shock_a * exp(-dt * 3.4));",
    "shock_a = if(is_active, shock_a, 0.0);",
    "q27 = shock_r; q28 = shock_a;",
    # 4. Short rapid DARK atmospheric washes (strictly <= 0.11 luma, 0.0 in silence, no white/pink)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 10.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. Pulsar 3D kinematics on 16 / 32 / 64-beat cycles
    "nutation = if(is_onset, min(0.18, nutation + 0.09), nutation * exp(-dt * 6.0));",
    "alpha = 0.244 + 1.222 * 0.5 * (1.0 - cos(beat64 * 0.09817477)) + nutation;",
    "spin_phi = beat_phase * 3.14159265;",
    "cam_roll = 0.30 * sin(beat64 * 0.19634954);",
    "cam_pitch = 0.26 + 0.12 * sin(beat64 * 0.09817477);",
    "q11 = t_elap; q12 = spin_phi; q13 = alpha;",
    "flow_phase = flow_phase + dt * (0.55 + 1.45 * sm2 + 0.65 * kick_env);",
    "q14 = flow_phase;",
    "cr = cos(cam_roll); sr = sin(cam_roll); cp = cos(cam_pitch); sp = sin(cam_pitch);",
    "q17 = cr; q18 = sr; q22 = cp; q23 = sp;",
    # 6. Exact 3x3 magnetic-to-spin and magnetic-to-observer rotation matrices
    "ca = cos(alpha); sa = sin(alpha); cs = cos(spin_phi); ss = sin(spin_phi);",
    "gmegabuf(310) = ca * cs;  gmegabuf(311) = -ss; gmegabuf(312) = sa * cs;",
    "gmegabuf(313) = -sa;      gmegabuf(314) = 0.0; gmegabuf(315) = ca;",
    "gmegabuf(316) = ca * ss;  gmegabuf(317) = cs;  gmegabuf(318) = sa * ss;",
    "k = 0; loop(3, "
    "vx = gmegabuf(310 + k); vy = gmegabuf(313 + k); vz = gmegabuf(316 + k); "
    "wy = vy * cp - vz * sp; wz = vy * sp + vz * cp; "
    "gmegabuf(300 + k) = vx * cr - wy * sr; "
    "gmegabuf(303 + k) = vx * sr + wy * cr; "
    "gmegabuf(306 + k) = wz; "
    "k = k + 1;);",
    "q19 = gmegabuf(302); q20 = gmegabuf(305); q21 = gmegabuf(308);",
]

# ---------------------------------------------------------------------------
# warp: Living MHD Plasma Advection (inspired by user's Glowsticks/martin/shifter favorites!)
#   Samples previous frame along outward radial + rotational swirl + subtle noise curl
#   streamlines so spinning arches & polar jets shed silky plasma wakes that snap back
#   cleanly to exact #000000!
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 ctr = float2((uv.x - 0.5) * asp, uv.y - 0.5);",
    "    float r = length(ctr) + 0.0001;",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    // Subtle curl turbulence from built-in sampler_noise_mq (aspect-aware)",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * aspect.xy * 2.2 + float2(q11 * 0.05, -q11 * 0.04)).xy - 0.5;",
    "    // Outward MHD solar-wind push on Low + rotational drag on Low-Mid + curl on High-Mid (isotropic screen-space)",
    "    float pushOut = (0.0018 + 0.0065 * q1 + 0.0045 * q24) * smoothstep(0.02, 0.35, r);",
    "    float swirl   = (0.0022 + 0.0040 * q2) * (1.0 - smoothstep(0.20, 0.70, r));",
    "    float2 dIso = -rdir * pushOut - tdir * swirl + n2 * (0.0012 + 0.0028 * q3);",
    "    float2 duv = float2(dIso.x / asp, dIso.y);",
    "    float3 prev = GetPixel(uv + duv);",
    "    // Clean 2-frame startup flush (zero previous-preset ghosting) + hybrid decay with exact zero floor",
    "    float dec = 0.84 + 0.05 * q1;",
    "    ret = (q16 > 0.5) ? float3(0.0, 0.0, 0.0) : max(float3(0.0, 0.0, 0.0), prev * dec - (2.2 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: NO vertical lines! Instead:
#   1. Blur-gradient liquid-plasma refraction (inspired by shifter/EoS favorites!)
#   2. Twin volumetric 3D-noise relativistic polar jets along +/-mDir (sampler_noisevol_hq)
#   3. Expanding magnetic shockwave ring on Low kicks
#   4. Relativistic lighthouse beaming caustics + neutron star core
#   5. Restrained dark atmospheric washes (<= 0.11 luma, zero white/pink flashes)
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Short rapid DARK atmospheric wash (midnight blue / deep forest green / dark oxblood / slate grey)",
    "    float wAmt = q25;",
    "    float3 wCol0 = float3(0.015, 0.045, 0.125);",
    "    float3 wCol1 = float3(0.015, 0.095, 0.045);",
    "    float3 wCol2 = float3(0.115, 0.018, 0.025);",
    "    float3 wCol3 = float3(0.065, 0.072, 0.082);",
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.50 + 0.50 * (1.0 - smoothstep(0.20, 1.35, p_rad));",
    "    float3 col = washCol * wAmt * wVig;",
    "    // 2. Shifter/EoS-inspired blur-gradient refraction of the magnetosphere plasma (high-pass bloom, zero haze!)",
    "    float outerEdge = 1.0 - smoothstep(0.74, 0.94, p_rad);",
    "    float outerEnv = outerEdge * outerEdge;",
    "    float2 d = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * d) - GetBlur1(uv - float2(1.0, 0.0) * d);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * d) - GetBlur1(uv - float2(0.0, 1.0) * d);",
    "    float2 uv_ref = uv - float2(lum(b_dx), lum(b_dy)) * (0.045 + 0.055 * q2);",
    "    float3 crisp = GetPixel(uv_ref);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    col += (crisp * (1.10 + 0.25 * q1) + bloom * (0.55 + 0.35 * q2)) * outerEnv;",
    "    // 3. Twin Volumetric Relativistic Polar Jets along projected magnetic axis +/-mDir (sampler_noisevol_hq!)",
    "    float3 mDir = float3(q19, q20, q21);",
    "    float mLen2 = length(mDir.xy);",
    "    if (mLen2 > 0.04 && p_rad < 0.92)",
    "    {",
    "        float2 mAxis = mDir.xy / mLen2;",
    "        float2 mPerp = float2(-mAxis.y, mAxis.x);",
    "        float along = dot(p, mAxis);",
    "        float perp  = abs(dot(p, mPerp));",
    "        float aAbs  = abs(along);",
    "        float jetW  = 0.020 + aAbs * (0.14 + 0.05 * q3);",
    "        float inCone = exp(-pow(perp / max(0.012, jetW), 2.0));",
    "        float lenEnv = smoothstep(0.02, 0.12, aAbs) * (1.0 - smoothstep(0.45, 0.88, aAbs));",
    "        float3 volCoord = float3(perp * 3.8, aAbs * 2.4 - q14 * 0.65, q11 * 0.12);",
    "        float3 nVol = tex3D(sampler_noisevol_hq, volCoord).xyz;",
    "        float filament = pow(saturate(nVol.x * 0.6 + nVol.y * 0.4), 1.6);",
    "        float3 jetCol = (along >= 0.0) ? float3(0.08, 0.68, 0.95) : float3(0.92, 0.24, 0.12);",
    "        float jetPow = (0.18 + 0.65 * q3 + 0.32 * q24) * mLen2;",
    "        col += jetCol * inCone * lenEnv * (0.35 + 0.95 * filament) * jetPow;",
    "    }",
    "    // 4. Expanding Magnetic Shockwave Ring launched on Low-band kicks (fades cleanly to 0 before r=0.90)",
    "    if (q28 > 0.01 && p_rad < 0.92)",
    "    {",
    "        float shRing = exp(-pow((p_rad - q27) * 26.0, 2.0));",
    "        float shFade = (1.0 - smoothstep(0.58, 0.90, p_rad)) * q28;",
    "        float shMod  = 0.65 + 0.35 * sin(atan2(p.y, p.x) * 8.0 + q12 * 2.0);",
    "        float3 shCol = lerp(float3(0.08, 0.58, 0.92), float3(0.88, 0.26, 0.16), saturate(q26 * 0.33));",
    "        col += shCol * shRing * shFade * shMod * 0.65;",
    "    }",
    "    // 5. Relativistic Lighthouse Beaming Caustics when either magnetic pole points toward viewer",
    "    float northBeam = pow(max(0.0, mDir.z - 0.18) / 0.82, 2.0);",
    "    float southBeam = pow(max(0.0, -mDir.z - 0.18) / 0.82, 2.0);",
    "    float2 nPole = mDir.xy * 0.045;",
    "    float2 sPole = -mDir.xy * 0.045;",
    "    float dN = length(p - nPole);",
    "    float dS = length(p - sPole);",
    "    float nEnv = 1.0 - smoothstep(0.18, 0.82, dN);",
    "    float sEnv = 1.0 - smoothstep(0.18, 0.82, dS);",
    "    float nRing = exp(-pow((dN - 0.16) * 8.5, 2.0)) * nEnv * nEnv;",
    "    float sRing = exp(-pow((dS - 0.16) * 8.5, 2.0)) * sEnv * sEnv;",
    "    col += float3(0.06, 0.42, 0.95) * (exp(-dN * 3.8) * nEnv * nEnv * 0.60 + nRing * 0.55) * northBeam * (0.40 + 0.70 * q3);",
    "    col += float3(0.84, 0.18, 0.10) * (exp(-dS * 3.8) * sEnv * sEnv * 0.60 + sRing * 0.55) * southBeam * (0.40 + 0.70 * q1);",
    "    // 6. Neutron star core + twin rotating polar-cap hotspots",
    "    if (p_rad < 0.22)",
    "    {",
    "        float cEnv = 1.0 - smoothstep(0.06, 0.20, p_rad);",
    "        float star = exp(-dot(p, p) * 2000.0) * (0.90 + 0.45 * q1 + 0.25 * q24);",
    "        float halo = exp(-dot(p, p) * 75.0) * cEnv * cEnv * (0.32 + 0.30 * q2 + 0.20 * q24);",
    "        float capN = exp(-dot(p - nPole * 0.6, p - nPole * 0.6) * 1200.0) * max(0.0, mDir.z + 0.35);",
    "        float capS = exp(-dot(p - sPole * 0.6, p - sPole * 0.6) * 1200.0) * max(0.0, -mDir.z + 0.35);",
    "        col += float3(0.76, 0.90, 1.00) * star + float3(0.12, 0.48, 0.88) * halo;",
    "        col += float3(0.14, 0.82, 1.00) * capN * 0.85 + float3(0.96, 0.36, 0.16) * capS * 0.85;",
    "    }",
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
