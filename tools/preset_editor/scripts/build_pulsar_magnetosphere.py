import argparse
import os
import pathlib

# Measured Stage 0 512-bin RMS at amp=1.0 (48 kHz, from 01_milkdrop_engine_anatomy_projectm_418.md)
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

parser = argparse.ArgumentParser(description="Generate nx1_pulsar_magnetosphere.milk (Domain I, Idea 1).")
default_dir = os.environ.get("PULSAR_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PULSAR_OUT_NAME", "nx1_pulsar_magnetosphere.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory (default: tools/preset_editor/wip)")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename (default: nx1_pulsar_magnetosphere.milk)")
args = parser.parse_args()

header = [
    "MILKDROP_PRESET_VERSION=201",
    "PSVERSION=3",
    "PSVERSION_WARP=2",
    "PSVERSION_COMP=3",
    "[preset00]",
    "fRating=5.000000",
    "fGammaAdj=1.000",
    "fDecay=0.840",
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
# Wave 0: Closed 3D Dipole Magnetosphere (16 arches x 32 points = 512 points)
#   Exact magnetic dipole curve r = R_max * sin^2(theta) rotated by the
#   3x3 magnetic frame in gmegabuf(300..308). Points 0 and 31 have a=0 to break
#   between arches cleanly. Uses verified Trap #13 inverse rule and Trap #10 <= 0.99 clamp.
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
    "wavecode_0_g=0.620",
    "wavecode_0_b=0.960",
    "wavecode_0_a=0.750",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "arch = int(idx / 32);",
    "seg = idx - arch * 32;",
    "is_inner = above(arch, 7);",
    "az_i = arch - is_inner * 8;",
    "phi = (az_i + is_inner * 0.5) * 0.78539816;",
    # r_max breathes subtly with Low band (q1), staying strictly inside light cylinder R_LC = 0.58
    "r_max = if(is_inner, 0.34, 0.53) * (1.0 + 0.08 * q1);",
    "t_seg = max(0.0, min(1.0, (seg - 1.0) / 29.0));",
    "th = 0.17 + t_seg * 2.8015926;",
    "sth = sin(th); cth = cos(th);",
    "rad = r_max * sth * sth;",
    "mx = rad * sth * cos(phi);",
    "my = rad * sth * sin(phi);",
    "mz = rad * cth;",
    # Transform from magnetic frame into 3D observer screen frame via gmegabuf(300..308)
    "px = gmegabuf(300) * mx + gmegabuf(301) * my + gmegabuf(302) * mz;",
    "py = gmegabuf(303) * mx + gmegabuf(304) * my + gmegabuf(305) * mz;",
    "pz = gmegabuf(306) * mx + gmegabuf(307) * my + gmegabuf(308) * mz;",
    # Gentle perspective foreshortening (z camera at +3.2)
    "persp = 3.2 / max(1.6, 3.2 - pz);",
    "sx_p = px * persp; sy_p = py * persp;",
    # Verified Trap #13 exact mapping (works on 16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Depth shading + polar-cap tinting (north = ice-cobalt, south = dark crimson-amber)
    "depth = 0.36 + 0.64 * max(0.0, min(1.0, (pz + 0.55) / 1.10));",
    "pole_w = pow(abs(cth), 2.2);",
    "is_north = above(cth, 0.0);",
    "base_r = 0.08 + 0.10 * q2 + pole_w * if(is_north, 0.06, 0.72);",
    "base_g = 0.36 + 0.24 * q2 + pole_w * if(is_north, 0.34, 0.14);",
    "base_b = 0.78 + 0.16 * q1 + pole_w * if(is_north, 0.20, -0.42);",
    "r = min(0.99, max(0.0, base_r * depth));",
    "g = min(0.99, max(0.0, base_g * depth));",
    "b = min(0.99, max(0.0, base_b * depth));",
    "end_fade = sin(t_seg * 3.14159265);",
    "vis = band(above(seg, 0), below(seg, 31));",
    "a = min(0.95, max(0.0, vis * (0.28 + 0.44 * q2 + 0.18 * q1) * depth * (0.35 + 0.65 * end_fade)));",
]

# ---------------------------------------------------------------------------
# Wave 1: Open Polar-Cap Curvature Streams (384 pts) + Light-Cylinder Synchrotron Sparks (128 pts)
#   Open polar field lines sweep backward into a relativistic Parker spiral past R_LC = 0.56.
#   Driven by High-Mid (q3) for streaming plasma and Treble (q4) for light-cylinder shear glints.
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
    "wavecode_1_r=0.250",
    "wavecode_1_g=0.800",
    "wavecode_1_b=0.950",
    "wavecode_1_a=0.800",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "is_spark = above(idx, 383);",
    # --- Part A (idx 0..383): 12 open polar streams (6 north, 6 south) x 32 streaming plasma packets ---
    "str_i = int(idx / 32);",
    "pkt_i = idx - str_i * 32;",
    "hemi = if(below(str_i, 6), 1.0, -1.0);",
    "s_az = (str_i - below(hemi, 0) * 6) * 1.0471975 + q12 * 0.4;",
    # Continuous outward relativistic stream phase driven by time + High-Mid (q3)
    "u_flow = (pkt_i / 32.0 + q14) - int(pkt_i / 32.0 + q14);",
    "r_open = 0.045 + u_flow * 0.74;",
    "cone_th = 0.14 + 0.34 * pow(u_flow, 0.85);",
    "mx_a = r_open * sin(cone_th) * cos(s_az);",
    "my_a = r_open * sin(cone_th) * sin(s_az);",
    "mz_a = hemi * r_open * cos(cone_th);",
    # Transform open stream to spin frame, apply Parker backward sweep-back ~ -(r/R_LC)^2, then observer tilt
    "sx0 = gmegabuf(310) * mx_a + gmegabuf(311) * my_a + gmegabuf(312) * mz_a;",
    "sy0 = gmegabuf(313) * mx_a + gmegabuf(314) * my_a + gmegabuf(315) * mz_a;",
    "sz0 = gmegabuf(316) * mx_a + gmegabuf(317) * my_a + gmegabuf(318) * mz_a;",
    "sw = -1.25 * u_flow * u_flow;",
    "csw = cos(sw); ssw = sin(sw);",
    "sx1 = sx0 * csw - sz0 * ssw;",
    "sz1 = sx0 * ssw + sz0 * csw;",
    "sy1 = sy0;",
    # Apply camera roll (q17=cos, q18=sin) & view pitch (q22=cos, q23=sin)
    "py_a0 = sy1 * q22 - sz1 * q23;",
    "pz_a  = sy1 * q23 + sz1 * q22;",
    "px_a  = sx1 * q17 - py_a0 * q18;",
    "py_a  = sx1 * q18 + py_a0 * q17;",
    # --- Part B (idx 384..511): 128 Light-Cylinder synchrotron shear sparks driven by Treble (q4) ---
    "sp_i = idx - 384;",
    "sp_ang = sp_i * 2.3999632 + q11 * 1.9;",
    "sp_r = 0.56 + 0.04 * sin(sp_i * 1.7 + q11 * 3.1);",
    "sp_h = ((sp_i * 0.6180339 + q11 * 0.25) - int(sp_i * 0.6180339 + q11 * 0.25) - 0.5) * 1.05;",
    "bx0 = sp_r * cos(sp_ang); bz0 = sp_r * sin(sp_ang); by0 = sp_h;",
    "py_b0 = by0 * q22 - bz0 * q23;",
    "pz_b  = by0 * q23 + bz0 * q22;",
    "px_b  = bx0 * q17 - py_b0 * q18;",
    "py_b  = bx0 * q18 + py_b0 * q17;",
    # Select Part A or Part B
    "px = if(is_spark, px_b, px_a);",
    "py = if(is_spark, py_b, py_a);",
    "pz = if(is_spark, pz_b, pz_a);",
    "persp = 3.2 / max(1.6, 3.2 - pz);",
    "sx_p = px * persp; sy_p = py * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "depth = 0.35 + 0.65 * max(0.0, min(1.0, (pz + 0.65) / 1.30));",
    # Colors: North open stream = cyan-teal, South = smoldering crimson-amber, LC sparks = cool ice-steel
    "r_a = if(above(hemi, 0), 0.10, 0.90);",
    "g_a = if(above(hemi, 0), 0.78, 0.32);",
    "b_a = if(above(hemi, 0), 0.96, 0.20);",
    "edge_a = max(0.0, min(1.0, (0.82 - sqrt(sx_p*sx_p + sy_p*sy_p)) / 0.14));",
    "r = min(0.99, max(0.0, if(is_spark, 0.62, r_a) * depth));",
    "g = min(0.99, max(0.0, if(is_spark, 0.80, g_a) * depth));",
    "b = min(0.99, max(0.0, if(is_spark, 0.96, b_a) * depth));",
    "a_open = (0.18 + 0.72 * q3) * sin(u_flow * 3.14159265) * edge_a * depth;",
    "sp_tw = pow(max(0.0, sin(sp_i * 3.7 + q11 * 11.0)), 4.0);",
    "a_spark = (0.04 + 0.86 * q4) * sp_tw * depth * q5;",
    "a = min(0.95, max(0.0, if(is_spark, a_spark, a_open)));",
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
# per_frame_init: populate measured Stage 0 inverse-gain table + beat tracker state
# ---------------------------------------------------------------------------
pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0;",
    # Adaptive EMA baselines for the 4 calibrated FFT bands (silence frozen out)
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    # Beat & 16 / 32 / 64-beat phrase tracker (128 BPM = 0.46875s fallback)
    "beat_period = 0.46875;",
    "beat_phase = 0.0;",
    "last_onset_t = -1.0;",
    "prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0;",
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
# per_frame: wall-clock dt, calibrated 4-band split, 16/32/64-beat phrase clock,
#            exact 3D oblique dipole + observer rotation matrices
# ---------------------------------------------------------------------------
pf = [
    "dt = if(has_t, max(0.0, min(0.08, time - prev_t)), 0.0);",
    "prev_t = time; has_t = 1; t_elap = t_elap + dt;",
    "q30 = aspectx; q31 = aspecty; q29 = pixelsx / max(1.0, pixelsy);",
    # 1. Flat time-domain silence gate (-77.2 dBFS)
    "time_rms = sqrt(reg00 / max(1, reg01));",
    "is_active = above(time_rms, 0.00005);",
    "q5 = is_active;",
    # 2. Calibrated 4-band total RMS + adaptive EMA normalization (frozen in silence!)
    "e0 = sqrt(reg04); e1 = sqrt(reg05); e2 = sqrt(reg06); e3 = sqrt(reg07);",
    "a_ema = min(0.25, dt * 0.45) * is_active;",
    "ema0 = ema0 + a_ema * (max(0.005, e0) - ema0);",
    "ema1 = ema1 + a_ema * (max(0.003, e1) - ema1);",
    "ema2 = ema2 + a_ema * (max(0.002, e2) - ema2);",
    "ema3 = ema3 + a_ema * (max(0.0008, e3) - ema3);",
    # Relative band drives in [0, 1] (0.0 in silence, punchy ~0.2..1.0 on live music)
    "r0 = if(is_active, max(0.0, min(1.0, (e0 / max(0.005, ema0) - 0.55) / 1.45)), 0.0);",
    "r1 = if(is_active, max(0.0, min(1.0, (e1 / max(0.003, ema1) - 0.55) / 1.45)), 0.0);",
    "r2 = if(is_active, max(0.0, min(1.0, (e2 / max(0.002, ema2) - 0.55) / 1.45)), 0.0);",
    "r3 = if(is_active, max(0.0, min(1.0, (e3 / max(0.0008, ema3) - 0.55) / 1.45)), 0.0);",
    # Fast attack, smooth wall-clock release per band
    "atk = min(1.0, dt * 28.0); rel = min(1.0, dt * 7.5);",
    "sm0 = sm0 + (r0 - sm0) * if(above(r0, sm0), atk, rel);",
    "sm1 = sm1 + (r1 - sm1) * if(above(r1, sm1), atk, rel);",
    "sm2 = sm2 + (r2 - sm2) * if(above(r2, sm2), atk, rel);",
    "sm3 = sm3 + (r3 - sm3) * if(above(r3, sm3), atk, rel);",
    "q1 = sm0; q2 = sm1; q3 = sm2; q4 = sm3;",
    # 3. Low-band onset detector & BPM-locked 16 / 32 / 64-beat phrase clock
    "kick_ratio = if(is_active, e0 / max(0.005, ema0), 0.0);",
    "since_onset = t_elap - last_onset_t;",
    "is_onset = band(is_active, band(above(kick_ratio, 1.48), above(since_onset, 0.32)));",
    # Lock beat_period smoothly when inter-onset interval falls in musical club range (92..158 BPM)
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_onset, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_onset, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat64 = beat_phase - int(beat_phase / 64.0) * 64.0;",
    "bar16 = int(beat64 / 16.0);",
    "new_bar16 = bnot(equal(bar16, prev_bar16));",
    "prev_bar16 = bar16;",
    # 4. Short, rapid DARK atmospheric wash (85 ms exponential decay, triggered on bar-16 or strong Low onset)
    #    Strictly 0.0 in silence; cycles dark hues (0=midnight blue, 1=deep forest green, 2=dark oxblood, 3=slate grey)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.85))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 11.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. Pulsar astrophysical kinematics on 16 / 32 / 64-beat cycles
    #    Obliquity alpha sweeps 14 deg -> 84 deg -> 14 deg over 64 beats + Low-band nutation kick
    "nutation = if(is_onset, min(0.14, nutation + 0.07), nutation * exp(-dt * 6.5));",
    "alpha = 0.244 + 1.222 * 0.5 * (1.0 - cos(beat64 * 0.09817477)) + nutation;",
    #    Spin phase: 1 full pulsar rotation every 2 beats (32 rotations per 64-beat phrase)
    "spin_phi = beat_phase * 3.14159265;",
    #    32-beat gentle camera roll (+/- 16 deg) & viewing tilt (14 deg)
    "cam_roll = 0.28 * sin(beat64 * 0.19634954);",
    "cam_pitch = 0.24 + 0.10 * sin(beat64 * 0.09817477);",
    "q11 = t_elap; q12 = spin_phi; q13 = alpha;",
    "flow_phase = flow_phase + dt * (0.45 + 1.15 * sm2);",
    "q14 = flow_phase;",
    "cr = cos(cam_roll); sr = sin(cam_roll); cp = cos(cam_pitch); sp = sin(cam_pitch);",
    "q17 = cr; q18 = sr; q22 = cp; q23 = sp;",
    # 6. Build exact 3x3 magnetic-to-spin matrix in gmegabuf(310..318):
    #    R_spin(spin_phi) around Y_spin * R_obliquity(alpha) around Z
    "ca = cos(alpha); sa = sin(alpha); cs = cos(spin_phi); ss = sin(spin_phi);",
    # Columns of M_mag_to_spin: e1 = (ca*cs, -sa, ca*ss), e2 = (-ss, 0, cs), m = (sa*cs, ca, sa*ss)
    "gmegabuf(310) = ca * cs;  gmegabuf(311) = -ss; gmegabuf(312) = sa * cs;",
    "gmegabuf(313) = -sa;      gmegabuf(314) = 0.0; gmegabuf(315) = ca;",
    "gmegabuf(316) = ca * ss;  gmegabuf(317) = cs;  gmegabuf(318) = sa * ss;",
    # Compose with observer view (pitch around X then roll around Z) -> gmegabuf(300..308)
    # Row 0 (px) = cr * row_x - sr * (cp * row_y - sp * row_z)
    # Row 1 (py) = sr * row_x + cr * (cp * row_y - sp * row_z)
    # Row 2 (pz) = sp * row_y + cp * row_z
    "k = 0; loop(3, "
    "vx = gmegabuf(310 + k); vy = gmegabuf(313 + k); vz = gmegabuf(316 + k); "
    "wy = vy * cp - vz * sp; wz = vy * sp + vz * cp; "
    "gmegabuf(300 + k) = vx * cr - wy * sr; "
    "gmegabuf(303 + k) = vx * sr + wy * cr; "
    "gmegabuf(306 + k) = wz; "
    "k = k + 1;);",
    # Export North magnetic pole direction (mx, my, mz) in observer space to comp (q19, q20, q21)
    "q19 = gmegabuf(302); q20 = gmegabuf(305); q21 = gmegabuf(308);",
]

# ---------------------------------------------------------------------------
# warp: crisp fast decay with exact zero floor (zero grey haze!)
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    ret = max(float3(0.0, 0.0, 0.0), GetPixel(uv) * 0.78 - (2.5 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: Pure #000000 void + Neutron Star Core + Light Cylinder Silhouette +
#       Relativistic Lighthouse Beaming Caustics + Epilepsy-Safe Dark Washes
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    // Circular screen coordinates: +p.x right, +p.y up, |p.y|=1 touches top/bottom edges",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Short rapid DARK atmospheric wash (strictly low-luminance <= 0.11, zero white/pink)",
    "    float wAmt = q25;",
    "    float3 wCol0 = float3(0.015, 0.045, 0.125);",  # midnight blue
    "    float3 wCol1 = float3(0.015, 0.095, 0.045);",  # deep forest green
    "    float3 wCol2 = float3(0.115, 0.018, 0.025);",  # dark oxblood red
    "    float3 wCol3 = float3(0.065, 0.072, 0.082);",  # dark slate grey
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    // Soft vignette so even the dark wash stays heaviest in the atmosphere and gentle at edges",
    "    float wVig = 0.55 + 0.45 * (1.0 - smoothstep(0.25, 1.35, p_rad));",
    "    float3 col = washCol * wAmt * wVig;",
    "    // 2. Magnetosphere field lines & polar streams from warp FBO (C^2 soft outer fade to exact 0.0)",
    "    float outerEdge = 1.0 - smoothstep(0.72, 0.90, p_rad);",
    "    float3 fb = GetPixel(uv) * outerEdge * outerEdge;",
    "    col += fb;",
    "    // 3. Light-Cylinder silhouette (r_perp = R_LC = 0.56 in spin-aligned coordinates)",
    "    float cr = q17; float sr = q18;",
    "    float2 ps = float2(p.x * cr + p.y * sr, -p.x * sr + p.y * cr);",
    "    float lcDist = abs(abs(ps.x) - 0.56);",
    "    float lcLine = (1.0 - smoothstep(0.002, 0.012, lcDist)) * (1.0 - smoothstep(0.42, 0.64, abs(ps.y)));",
    "    col += float3(0.10, 0.18, 0.28) * lcLine * (0.28 + 0.55 * q4);",
    "    // 4. Relativistic Lighthouse Curvature-Radiation Caustics when either pole sweeps toward viewer",
    "    float3 mDir = float3(q19, q20, q21);",
    "    float northBeam = pow(max(0.0, mDir.z - 0.22) / 0.78, 2.2);",
    "    float southBeam = pow(max(0.0, -mDir.z - 0.22) / 0.78, 2.2);",
    "    float2 nPole = mDir.xy * 0.045;",
    "    float2 sPole = -mDir.xy * 0.045;",
    "    float dN = length(p - nPole);",
    "    float dS = length(p - sPole);",
    "    float nEnv = 1.0 - smoothstep(0.18, 0.78, dN);",
    "    float sEnv = 1.0 - smoothstep(0.18, 0.78, dS);",
    "    float nRing = exp(-pow((dN - 0.14) * 9.5, 2.0)) * nEnv * nEnv;",
    "    float sRing = exp(-pow((dS - 0.14) * 9.5, 2.0)) * sEnv * sEnv;",
    "    col += float3(0.06, 0.34, 0.88) * (exp(-dN * 4.2) * nEnv * nEnv * 0.55 + nRing * 0.45) * northBeam * (0.35 + 0.65 * q3);",
    "    col += float3(0.76, 0.14, 0.10) * (exp(-dS * 4.2) * sEnv * sEnv * 0.55 + sRing * 0.45) * southBeam * (0.35 + 0.65 * q1);",
    "    // 5. Neutron star core + twin polar-cap hotspots (finite-radius, exact 0 outside r=0.18)",
    "    if (p_rad < 0.20)",
    "    {",
    "        float cEnv = 1.0 - smoothstep(0.05, 0.18, p_rad);",
    "        float star = exp(-dot(p, p) * 2200.0) * (0.85 + 0.35 * q1);",
    "        float halo = exp(-dot(p, p) * 95.0) * cEnv * cEnv * (0.28 + 0.22 * q2);",
    "        float capN = exp(-dot(p - nPole * 0.6, p - nPole * 0.6) * 1400.0) * max(0.0, mDir.z + 0.35);",
    "        float capS = exp(-dot(p - sPole * 0.6, p - sPole * 0.6) * 1400.0) * max(0.0, -mDir.z + 0.35);",
    "        col += float3(0.75, 0.88, 1.00) * star + float3(0.12, 0.42, 0.82) * halo;",
    "        col += float3(0.15, 0.78, 1.00) * capN * 0.75 + float3(0.95, 0.34, 0.18) * capS * 0.75;",
    "    }",
    "    // Soft exponential rolloff preserving exact #000000 where col == 0",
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
