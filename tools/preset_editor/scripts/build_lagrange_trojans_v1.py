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

parser = argparse.ArgumentParser(description="Generate nx1_lagrange_trojans_v1.milk (Emerald & Deep-Blue + Lensed Cosmos).")
default_dir = os.environ.get("TROJANS_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("TROJANS_OUT_NAME", "nx1_lagrange_trojans_v1.milk")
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
# gmegabuf layout:
#   400..1079  : 85 real symplectic CR3BP bodies (8 doubles each: px, py, pz, vx, vy, vz, ax, ay)
#                0..27  = L4 leading Trojans (bioluminescent emerald / viridian green)
#                28..55 = L5 trailing Trojans (deep cobalt / sapphire blue)
#                56..84 = Sweeping L3-crossing horseshoes (abyssal teal-blue -> sea-jade turning glints)
#   2000..2511 : Stage 0 measured FFT inverse-gain table (48 kHz)
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Wave 0: 85 Curved Parabolic CR3BP Orbital Arcs (85 bodies x 6 pts = 510 pts + 2 hidden)
#   Each body draws a smooth 4-point curved trajectory arc (pts 1..4) using instantaneous
#   velocity + CR3BP acceleration (x + v*dt + 0.5*a*dt^2), bracketed by a=0 breaks (pts 0 & 5).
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
    "wavecode_0_r=0.080",
    "wavecode_0_g=0.880",
    "wavecode_0_b=0.550",
    "wavecode_0_a=0.900",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "valid_body = below(idx, 510);",
    "pid = min(84, int(idx / 6));",
    "seg = idx - pid * 6;",
    "off = 400 + pid * 8;",
    "px0 = gmegabuf(off + 0); py0 = gmegabuf(off + 1); pz0 = gmegabuf(off + 2);",
    "vx0 = gmegabuf(off + 3); vy0 = gmegabuf(off + 4); vz0 = gmegabuf(off + 5);",
    "ax0 = gmegabuf(off + 6); ay0 = gmegabuf(off + 7);",
    # 4-point curved parabolic arc from tail (seg=1) to comet head (seg=4)
    "vlen = sqrt(vx0*vx0 + vy0*vy0 + vz0*vz0) + 0.0001;",
    "v_clamp = min(1.0, 0.55 / vlen);",
    "u_arc = max(-1.0, min(0.0, (seg - 4.0) / 3.0));",
    "t_arc = u_arc * (0.095 + 0.090 * q3) * v_clamp;",
    "bx = px0 + vx0 * t_arc + 0.45 * ax0 * t_arc * t_arc;",
    "by = py0 + vy0 * t_arc + 0.45 * ay0 * t_arc * t_arc;",
    "bz = (pz0 + vz0 * t_arc) * (0.85 + 1.05 * q2);",
    "sc = q16;",
    "x0 = bx * sc; y0 = by * sc; z0 = bz * sc;",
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
    # Green & Dark-Blue palette:
    #   pid 0..27  -> L4 leading cloud: bioluminescent emerald / viridian green
    #   pid 28..55 -> L5 trailing cloud: deep electric sapphire / royal cobalt blue
    #   pid 56..84 -> Horseshoe L3-crossers: deep abyssal blue-teal with bright sea-emerald L3 turning glints
    "is_horse = above(pid, 55);",
    "is_l5 = band(above(pid, 27), below(pid, 56));",
    "near_l3 = exp(-((bx + 1.0)*(bx + 1.0) + by*by) * 3.5);",
    "glint = near_l3 * (0.25 + 0.75 * q4);",
    "cr_c = if(is_horse, 0.03 + 0.14 * glint, if(is_l5, 0.04 + 0.06 * q3, 0.06 + 0.12 * q1));",
    "cg_c = if(is_horse, 0.42 + 0.52 * glint + 0.15 * q2, if(is_l5, 0.28 + 0.26 * q2, 0.82 + 0.16 * q1));",
    "cb_c = if(is_horse, 0.84 - 0.18 * glint, if(is_l5, 0.94, 0.40 + 0.20 * q2));",
    "depth = 0.42 + 0.58 * max(0.0, min(1.0, (z2 + 0.65) / 1.30));",
    "head_w = 0.28 + 0.72 * (1.0 + u_arc);",
    "r = min(0.99, max(0.0, cr_c * depth));",
    "g = min(0.99, max(0.0, cg_c * depth));",
    "b = min(0.99, max(0.0, cb_c * depth));",
    "vis = band(valid_body, band(above(seg, 0), below(seg, 5)));",
    "a = min(0.96, max(0.0, vis * head_w * (0.50 + 0.36 * q1 + 0.26 * q3 + 0.25 * glint) * depth));",
]

# ---------------------------------------------------------------------------
# Wave 1: 3D Lissajous Trojan Dust + Roche-Lobe L1 Plasma Siphon & L2 Tidal Tail (512 pts)
#   0..339   : 4 companion 3D Lissajous halo particles per CR3BP body (85 x 4 = 340)
#   340..425 : L1 Roche-lobe plasma siphon streaming from M1 through L1 onto M2!
#   426..511 : L2 outer spiral tidal exhaust tail flung into deep space!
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
    "wavecode_1_r=0.080",
    "wavecode_1_g=0.850",
    "wavecode_1_b=0.650",
    "wavecode_1_a=0.850",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "is_tidal = above(idx, 339);",
    "is_l2 = above(idx, 425);",
    # Part A (0..339): 4 companion 3D Lissajous dust particles per each of the 85 bodies
    "pid = min(84, idx - int(idx / 85) * 85);",
    "sub = int(idx / 85);",
    "off = 400 + pid * 8;",
    "ang_s = idx * 2.3999632 + q11 * (0.85 + 0.35 * sub);",
    "spread = (0.040 + 0.025 * sub) * (1.0 + 0.35 * q2);",
    "bx_a = gmegabuf(off + 0) + spread * cos(ang_s);",
    "by_a = gmegabuf(off + 1) + spread * sin(ang_s);",
    "bz_a = gmegabuf(off + 2) * (0.85 + 1.10 * q2) + spread * 1.20 * sin(ang_s * 1.7 + q11 * 1.5);",
    # Part B1 (340..425): L1 Roche-lobe tidal siphon flowing from M1 (-mu) -> L1 -> M2 (1-mu)
    "u1 = (idx - 340) / 85.0;",
    "s1 = u1 + q11 * (0.45 + 0.45 * q3);",
    "s1 = s1 - int(s1);",
    "m1x = -q15; m2x = 1.0 - q15;",
    "bx_s1 = m1x + (m2x - m1x) * (0.22 + 0.72 * s1);",
    "env_s1 = sin(s1 * 3.14159265);",
    "w_s1 = (0.018 + 0.055 * env_s1) * (1.0 + 0.50 * q2);",
    "ph_s1 = s1 * 12.566 + q11 * 3.2 + idx * 0.7;",
    "by_s1 = 0.055 * sin(s1 * 3.14159265) + w_s1 * cos(ph_s1);",
    "bz_s1 = w_s1 * 1.2 * sin(ph_s1);",
    # Part B2 (426..511): L2 outer spiral tidal exhaust flung behind M2 into space
    "u2 = (idx - 426) / 85.0;",
    "s2 = u2 + q11 * (0.35 + 0.55 * q3);",
    "s2 = s2 - int(s2);",
    "r_ex = 1.08 + 0.46 * s2;",
    "th_ex = -0.10 - 1.35 * pow(s2, 1.15);",
    "jit_ex = (0.015 + 0.055 * s2) * sin(idx * 2.39996 + q11 * 4.5);",
    "bx_s2 = (r_ex + jit_ex) * cos(th_ex) - q15;",
    "by_s2 = (r_ex + jit_ex) * sin(th_ex);",
    "bz_s2 = (0.04 + 0.14 * s2) * sin(s2 * 9.0 + q11 * 3.0 + idx) * (0.5 + 0.8 * q4);",
    "bx = if(is_tidal, if(is_l2, bx_s2, bx_s1), bx_a);",
    "by = if(is_tidal, if(is_l2, by_s2, by_s1), by_a);",
    "bz = if(is_tidal, if(is_l2, bz_s2, bz_s1), bz_a);",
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
    "is_horse = above(pid, 55);",
    "is_l5 = band(above(pid, 27), below(pid, 56));",
    "r_a = if(is_horse, 0.04, if(is_l5, 0.05, 0.06));",
    "g_a = if(is_horse, 0.52, if(is_l5, 0.30, 0.88));",
    "b_a = if(is_horse, 0.86, if(is_l5, 0.96, 0.44));",
    # L1 siphon glows sea-emerald; L2 spiral exhaust fades emerald -> deep sapphire
    "r_t = if(is_l2, 0.04, 0.08);",
    "g_t = if(is_l2, 0.78 * (1.0 - 0.55 * s2), 0.92);",
    "b_t = if(is_l2, 0.55 + 0.40 * s2, 0.68);",
    "r = min(0.99, max(0.0, if(is_tidal, r_t, r_a) * depth));",
    "g = min(0.99, max(0.0, if(is_tidal, g_t, g_a) * depth));",
    "b = min(0.99, max(0.0, if(is_tidal, b_t, b_a) * depth));",
    "tw = 0.55 + 0.45 * pow(max(0.0, sin(idx * 3.1 + q11 * 6.5)), 2.0);",
    "a_dust = (0.30 + 0.44 * q2 + 0.24 * q1) * depth;",
    "a_s1 = (0.38 + 0.62 * q2 + 0.30 * q24) * env_s1 * depth;",
    "a_s2 = (0.34 + 0.62 * q4 + 0.30 * q3) * (1.0 - 0.80 * s2) * tw * depth;",
    "a = min(0.95, max(0.0, if(is_tidal, if(is_l2, a_s2, a_s1), a_dust)));",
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
# per_frame_init: seed 85 authentic CR3BP Trojan & Horseshoe bodies + FFT table
# ---------------------------------------------------------------------------
pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0; gw_phase = 0.0;",
    "mu_base = 0.032;",
    # Seed 85 bodies in gmegabuf(400..1079), 8 doubles each (px, py, pz, vx, vy, vz, ax, ay)
    #   0..27  : L4 emerald tadpoles (+60 deg)
    #   28..55 : L5 sapphire tadpoles (-60 deg)
    #   56..84 : Horseshoe L3-crossers (65 deg .. 295 deg)
    "i = 0;",
    "loop(85, "
    "off = 400 + i * 8; "
    "is_h = above(i, 55); "
    "is_5 = band(above(i, 27), below(i, 56)); "
    "f = (i - is_5 * 28 - is_h * 56) / if(is_h, 29.0, 28.0); "
    "th0 = if(is_h, 1.05 + f * 4.18, if(is_5, -1.0472 + (f - 0.5) * 0.85, 1.0472 + (f - 0.5) * 0.85)); "
    "dr0 = if(is_h, 0.055 * sin(i * 2.39996), 0.042 * sin(i * 2.39996)); "
    "r0_p = 1.0 + dr0; "
    "gmegabuf(off + 0) = r0_p * cos(th0) - mu_base; "
    "gmegabuf(off + 1) = r0_p * sin(th0); "
    "gmegabuf(off + 2) = 0.22 * sin(i * 1.61803); "
    "vth = -1.5 * dr0; "
    "gmegabuf(off + 3) = -vth * sin(th0); "
    "gmegabuf(off + 4) =  vth * cos(th0); "
    "gmegabuf(off + 5) = 0.22 * cos(i * 1.61803); "
    "gmegabuf(off + 6) = 0.0; gmegabuf(off + 7) = 0.0; "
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
# per_frame: 4-band FFT split + 16/32/64-beat phrase clock + 85-body symplectic
#            Boris-Coriolis CR3BP integrator + gravitational-wave phase!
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
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 8.5));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    # Expanding quadrupole gravitational wave ring on kicks
    "gw_phase = if(is_onset, 0.0, min(2.5, gw_phase + dt * 1.45));",
    "q27 = gw_phase;",
    # 4. Restrained DARK green & dark-blue atmospheric washes (<= 0.12 luma, 0.0 in silence, zero white/pink/red)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.75))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 10.0));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. CR3BP parameters & 32 / 64-beat choreography
    "mu_eff = 0.028 + 0.010 * sm0 + 0.004 * sin(beat64 * 0.19634954);",
    "q15 = mu_eff;",
    "q16 = 0.63 * (1.0 + 0.14 * sm0 + 0.05 * kick_env);",
    "cam_pitch = 0.87 * 0.5 * (1.0 - cos(beat64 * 0.09817477));",
    "cam_yaw = beat64 * 0.09817477;",
    "q11 = t_elap; q12 = beat64;",
    "q17 = cos(cam_yaw); q18 = sin(cam_yaw);",
    "q22 = cos(cam_pitch); q23 = sin(cam_pitch);",
    "res_wave = 0.5 * (1.0 - cos(beat64 * 0.19634954));",
    "q14 = res_wave;",
    # 6. Symplectic Boris-Coriolis 3D CR3BP integration for 85 bodies (stores ax, ay for curved arcs!)
    "h_step = dt * (0.55 + 0.65 * sm2 + 0.25 * sm0);",
    "c_cor = cos(2.0 * h_step); s_cor = sin(2.0 * h_step);",
    "m1 = 1.0 - mu_eff; m2 = mu_eff;",
    "i = 0;",
    "loop(85, "
    "off = 400 + i * 8; "
    "px = gmegabuf(off + 0); py = gmegabuf(off + 1); pz = gmegabuf(off + 2); "
    "vx = gmegabuf(off + 3); vy = gmegabuf(off + 4); vz = gmegabuf(off + 5); "
    "dx1 = px + mu_eff; dx2 = px - m1; "
    "r1_2 = dx1*dx1 + py*py + pz*pz + 0.04; r1_3 = r1_2 * sqrt(r1_2); "
    "r2_2 = dx2*dx2 + py*py + pz*pz + 0.024; r2_3 = r2_2 * sqrt(r2_2); "
    "ax = px - m1 * dx1 / r1_3 - m2 * dx2 / r2_3; "
    "ay = py - m1 * py / r1_3 - m2 * py / r2_3; "
    "az = -m1 * pz / r1_3 - m2 * pz / r2_3; "
    # Store full co-rotating acceleration (incl. Coriolis +2vy, -2vx) for curved wave0 arcs!
    "gmegabuf(off + 6) = ax + 2.0 * vy; "
    "gmegabuf(off + 7) = ay - 2.0 * vx; "
    "vx1 = vx + 0.5 * h_step * ax; vy1 = vy + 0.5 * h_step * ay; vz1 = vz + 0.5 * h_step * az; "
    "vx2 = vx1 * c_cor + vy1 * s_cor; vy2 = -vx1 * s_cor + vy1 * c_cor; "
    "vx = vx2 + 0.5 * h_step * ax; vy = vy2 + 0.5 * h_step * ay; vz = vz1 + 0.5 * h_step * az; "
    "rr = sqrt(px*px + py*py) + 0.0001; "
    "is_h = above(i, 55); "
    "band_w = if(is_h, 0.19, 0.14); "
    "r_exc = max(0.0, abs(rr - 1.0) - band_w) * if(above(rr, 1.0), 1.0, -1.0); "
    "vx = vx - (px / rr) * r_exc * h_step * 2.8; "
    "vy = vy - (py / rr) * r_exc * h_step * 2.8; "
    "tang = (res_wave * 0.06 + kick_env * 0.09) * if(is_h, 1.0, 0.45) * sin(i * 1.3 + t_elap * 0.65); "
    "vx = vx - (py / rr) * tang * h_step; vy = vy + (px / rr) * tang * h_step; "
    "spd2 = vx*vx + vy*vy; "
    "s_cap = if(above(spd2, 0.25), 0.50 / sqrt(spd2), 1.0); "
    "vx = vx * s_cap; vy = vy * s_cap; "
    "px = px + vx * h_step; py = py + vy * h_step; pz = pz + vz * h_step; "
    "bad = bor(below(r2_2, 0.055), bor(below(rr, 0.66), above(rr, 1.38))); "
    "re_th = if(is_h, 3.14159 + (i - 70) * 0.06, if(above(i, 27), -1.0472 + (i - 42) * 0.025, 1.0472 + (i - 14) * 0.025)); "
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
# warp: Silky Co-Rotating Plasma Wake with 4-tap GetPixel Micro-Diffusion (zero b1n fog!)
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.6 + float2(q11 * 0.045, -q11 * 0.032)).xy - 0.5;",
    "    float swirl = (0.0015 + 0.0028 * q3) * smoothstep(0.05, 0.28, r) * (1.0 - smoothstep(0.46, 0.74, r));",
    "    float push  = (0.0005 + 0.0020 * q1) * smoothstep(0.08, 0.42, r);",
    "    float2 duv = -tdir * swirl - rdir * push + n2 * (0.0006 + 0.0014 * q2);",
    "    float2 u1 = uv + duv;",
    "    float2 px1 = texsize.zw * 1.45;",
    "    float3 p0 = GetPixel(u1);",
    "    float3 p4 = 0.25 * (GetPixel(u1 + float2(px1.x, px1.y)) + GetPixel(u1 + float2(-px1.x, px1.y)) + GetPixel(u1 + float2(px1.x, -px1.y)) + GetPixel(u1 + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.42);",
    "    float dec = 0.86 + 0.055 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.0 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp:
#   1. Gravitationally Lensed Dark-Space Background (Einstein bending around M1 & M2,
#      3D volumetric abyssal-blue & deep-emerald filaments, quadrupole gravitational-wave
#      ripples on kicks, and lensed Treble micro-starfield — with pure #000000 dark voids!)
#   2. Subtle Whisper-Thin Green & Dark-Blue Roche/Jacobi Hill Equipotential Cartography
#   3. Deep-Sapphire Magnetar Primary M1 + Bioluminescent Emerald Gas Giant M2
#   4. Blur-Gradient Liquid-Plasma Refraction of the Curved Trojan & Tidal Swarms
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    float D = 3.2;",
    "    float cp = q22; float sp = q23;",
    "    float cy = q17; float sy = q18;",
    "    float mu = q15; float m1 = 1.0 - mu;",
    "    // Project M1 (-mu, 0, 0) and M2 (1-mu, 0, 0) into screen p-space for real Einstein gravitational lensing!",
    "    float x1_m1 = (-mu * q16) * cy; float y1_m1 = (-mu * q16) * sy;",
    "    float pr1 = D / max(1.4, D - y1_m1 * sp);",
    "    float2 pM1 = float2(x1_m1 * pr1, y1_m1 * cp * pr1);",
    "    float x1_m2 = (m1 * q16) * cy; float y1_m2 = (m1 * q16) * sy;",
    "    float pr2 = D / max(1.4, D - y1_m2 * sp);",
    "    float2 pM2 = float2(x1_m2 * pr2, y1_m2 * cp * pr2);",
    "    // 1. LIVING DARK-SPACE BACKGROUND: Silky domain-warped Einstein-lensed caustic veins + quadrupole GW ripples!",
    "    float2 d1 = p - pM1; float2 d2 = p - pM2;",
    "    float r1_s2 = dot(d1, d1); float r2_s2 = dot(d2, d2);",
    "    float lens_w1 = (0.055 + 0.022 * q1) / (r1_s2 + 0.036);",
    "    float lens_w2 = (0.030 + 0.016 * q2) / (r2_s2 + 0.011);",
    "    float2 p_lens = p - d1 * lens_w1 - d2 * lens_w2;",
    "    // Quadrupole binary gravitational-wave strain ripple radiating outward on Low kicks",
    "    float ang_b = atan2(d1.y, d1.x);",
    "    float r_b = sqrt(r1_s2);",
    "    float gw_r = q27 * 1.05;",
    "    float gw_ring = exp(-pow((r_b - gw_r) * 6.5, 2.0)) * (1.0 - smoothstep(1.2, 2.1, gw_r)) * q5;",
    "    float gw_quad = 0.5 + 0.5 * cos(2.0 * ang_b - q12 * 0.19635 - r_b * 7.5);",
    "    float2 p_gw = p_lens + normalize(d1 + float2(0.0001, 0.0)) * (gw_ring * (gw_quad - 0.5) * 0.085);",
    "    // Low-frequency smooth 3D curl warp -> silky flowing deep-space caustic ribbons (ZERO blotchy grain!)",
    "    float3 nW1 = tex3D(sampler_noisevol_hq, float3(p_gw * 0.24 + float2(q11 * 0.010, -q11 * 0.007), q11 * 0.016)).xyz - 0.5;",
    "    float3 nW2 = tex3D(sampler_noisevol_hq, float3((p_gw + nW1.xy * 0.65) * 0.38 - float2(q11 * 0.012, q11 * 0.009), q11 * 0.022 + 0.41)).xyz - 0.5;",
    "    float2 q_bg = p_gw + nW1.xy * 0.52 + nW2.xy * 0.28;",
    "    // Intersecting folded caustic filaments in deep abyssal blue & dark forest emerald",
    "    float ridge1 = 1.0 - abs(sin(q_bg.x * 2.6 + q_bg.y * 1.9 + nW2.z * 3.8 + q11 * 0.18));",
    "    float ridge2 = 1.0 - abs(sin(q_bg.x * 1.7 - q_bg.y * 2.9 + nW1.z * 3.4 - q11 * 0.14));",
    "    float caustic = pow(max(0.0, ridge1), 7.0) * 0.65 + pow(max(0.0, ridge2), 8.0) * 0.55;",
    "    float causticX = pow(max(0.0, ridge1 * ridge2), 4.5) * 1.25;",
    "    // Smooth Einstein-ring magnification halo around M2 and M1",
    "    float einsteinM2 = exp(-pow((sqrt(r2_s2) - 0.14) * 16.0, 2.0));",
    "    float einsteinBoost = 1.0 + 2.6 * einsteinM2 + 0.9 * exp(-r1_s2 * 3.8);",
    "    float bgFade = 1.0 - smoothstep(1.25, 1.95, p_rad);",
    "    float3 cBlue  = float3(0.008, 0.042, 0.145);",
    "    float3 cGreen = float3(0.008, 0.115, 0.068);",
    "    float3 bgCol = cBlue * caustic * (0.55 + 0.55 * q2) + cGreen * causticX * (0.50 + 0.70 * q1);",
    "    float3 col = bgCol * einsteinBoost * bgFade;",
    "    // Quadrupole gravitational-wave caustic pulse sweeping out across the widescreen canvas on Low kicks",
    "    col += float3(0.010, 0.095, 0.088) * gw_ring * pow(gw_quad, 2.0) * (0.45 + 0.75 * q1) * bgFade;",
    "    // Two parallax layers of lensed deep-field stars (tiny sapphire & emerald pinpoints that arc around M2!)",
    "    float2 stCell1 = floor(p_lens * 11.0); float2 stF1 = frac(p_lens * 11.0) - 0.5;",
    "    float stH1 = frac(sin(dot(stCell1, float2(127.1, 311.7))) * 43758.5453);",
    "    float2 stO1 = float2(frac(stH1 * 17.3) - 0.5, frac(stH1 * 31.7) - 0.5) * 0.64;",
    "    float stD1 = exp(-dot(stF1 - stO1, stF1 - stO1) * 260.0) * step(0.80, stH1);",
    "    float stTw1 = 0.40 + 0.60 * pow(0.5 + 0.5 * sin(q11 * 3.2 + stH1 * 62.8), 2.0);",
    "    float3 stC1 = lerp(float3(0.10, 0.44, 0.96), float3(0.12, 0.88, 0.54), frac(stH1 * 9.1));",
    "    col += stC1 * stD1 * stTw1 * (0.48 + 0.72 * q4) * einsteinBoost * bgFade;",
    "    float2 p_lens2 = p_lens * 18.0 + float2(q11 * 0.03, -q11 * 0.02);",
    "    float2 stCell2 = floor(p_lens2); float2 stF2 = frac(p_lens2) - 0.5;",
    "    float stH2 = frac(sin(dot(stCell2, float2(269.5, 183.3))) * 43758.5453);",
    "    float2 stO2 = float2(frac(stH2 * 23.1) - 0.5, frac(stH2 * 41.9) - 0.5) * 0.60;",
    "    float stD2 = exp(-dot(stF2 - stO2, stF2 - stO2) * 340.0) * step(0.86, stH2);",
    "    col += float3(0.08, 0.55, 0.72) * stD2 * (0.30 + 0.65 * q4) * einsteinBoost * bgFade;",
    "    // Short rapid DARK green & midnight-blue atmospheric wash (<= 0.11 luma, 0.0 in silence, zero white/pink/red)",
    "    float wAmt = q25;",
    "    float3 wCol0 = float3(0.008, 0.032, 0.110);",  # midnight sapphire blue
    "    float3 wCol1 = float3(0.008, 0.082, 0.042);",  # deep forest emerald
    "    float3 wCol2 = float3(0.006, 0.062, 0.088);",  # dark abyssal petrol teal
    "    float3 wCol3 = float3(0.016, 0.048, 0.092);",  # deep slate-indigo
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.45 + 0.55 * (1.0 - smoothstep(0.20, 1.40, p_rad));",
    "    col += washCol * wAmt * wVig;",
    "    // 2. Exact closed-form perspective intersection with the tilted z=0 CR3BP orbital plane",
    "    float denom = max(0.35, cp * D + p.y * sp);",
    "    float y1 = (p.y * D) / denom;",
    "    float x1 = p.x * (D - y1 * sp) / D;",
    "    float inv_sc = 1.0 / max(0.15, q16);",
    "    float rx = (x1 * cy + y1 * sy) * inv_sc;",
    "    float ry = (-x1 * sy + y1 * cy) * inv_sc;",
    "    float rPlane = length(float2(rx, ry));",
    "    // 3. REDUCED, whisper-thin green & dark-blue Roche / Jacobi Hill equipotential cartography",
    "    if (rPlane < 1.62 && p_rad < 0.98)",
    "    {",
    "        float r1 = length(float2(rx + mu, ry)) + 0.04;",
    "        float r2 = length(float2(rx - m1, ry)) + 0.025;",
    "        float omega = 0.5 * (rx * rx + ry * ry) + m1 / r1 + mu / r2;",
    "        float2 gOm = float2(rx - m1 * (rx + mu) / (r1 * r1 * r1) - mu * (rx - m1) / (r2 * r2 * r2),",
    "                            ry - m1 * ry / (r1 * r1 * r1) - mu * ry / (r2 * r2 * r2));",
    "        float gMag = max(0.12, length(gOm));",
    "        float planeFade = (1.0 - smoothstep(1.18, 1.56, rPlane)) * (1.0 - smoothstep(0.82, 0.97, p_rad));",
    "        float pf2 = planeFade * planeFade;",
    "        float innerMask = smoothstep(0.46, 0.66, r1) * smoothstep(0.16, 0.25, r2);",
    "        float cFreq = 18.0;",
    "        float cPhase = omega * cFreq - q1 * 1.2;",
    "        float distLine = abs(frac(cPhase + 0.5) - 0.5) / (gMag * 0.45 + 0.55);",
    "        float contour = (1.0 - smoothstep(0.018, 0.072, distLine)) * innerMask;",
    "        float sepGlow = exp(-pow((omega - 1.59) * 16.0, 2.0)) * innerMask;",
    "        float trojWell = exp(-pow((omega - 1.495) * 18.0, 2.0)) * innerMask;",
    "        // Much softer (~32% of v0) deep-sapphire & sea-emerald contours; zero red/orange!",
    "        float3 hillCol = lerp(float3(0.02, 0.14, 0.36), float3(0.03, 0.34, 0.24), trojWell);",
    "        col += hillCol * contour * pf2 * (0.14 + 0.18 * q1 + 0.12 * q24);",
    "        col += float3(0.015, 0.16, 0.12) * trojWell * pf2 * (0.06 + 0.09 * q2);",
    "        col += float3(0.02, 0.18, 0.34) * sepGlow * pf2 * (0.08 + 0.16 * q1 + 0.12 * q24);",
    "        // 4. Abyssal Singularity Primary M1 (dark shadow + emerald-cobalt photon ring) + Emerald Gas Giant M2",
    "        float dM1 = length(float2(rx + mu, ry));",
    "        float dM2 = length(float2(rx - m1, ry));",
    "        // Dark sapphire gravitational shadow inside a luminous emerald-cobalt photon ring",
    "        float shadowM1 = smoothstep(0.055, 0.115, dM1);",
    "        col *= lerp(0.12, 1.0, shadowM1);",
    "        float photonRing = exp(-pow((dM1 - 0.115) * 38.0, 2.0)) * (0.95 + 0.55 * q1 + 0.35 * q24);",
    "        float innerCore  = exp(-dM1 * dM1 * 420.0) * (0.28 + 0.22 * q4);",
    "        float starHalo   = exp(-dM1 * 6.5) * smoothstep(0.08, 0.15, dM1) * (1.0 - smoothstep(0.20, 0.58, dM1)) * (0.28 + 0.26 * q1);",
    "        col += float3(0.08, 0.86, 0.58) * photonRing + float3(0.10, 0.36, 0.96) * innerCore + float3(0.02, 0.22, 0.50) * starHalo;",
    "        // Emerald gas giant M2 with a sapphire Hill-sphere sheath",
    "        float plCore = exp(-dM2 * dM2 * 620.0) * (0.95 + 0.42 * q2);",
    "        float plHill = exp(-pow((dM2 - 0.19) * 28.0, 2.0)) * (0.18 + 0.38 * q4);",
    "        col += float3(0.12, 0.95, 0.58) * plCore + float3(0.04, 0.34, 0.82) * plHill;",
    "    }",
    "    // 5. Blur-gradient liquid-plasma refraction of the curved emerald & cobalt swarms + tidal siphon",
    "    float outerEdge = 1.0 - smoothstep(0.82, 0.98, p_rad);",
    "    float outerEnv = outerEdge * outerEdge;",
    "    float2 d = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * d) - GetBlur1(uv - float2(1.0, 0.0) * d);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * d) - GetBlur1(uv - float2(0.0, 1.0) * d);",
    "    float2 uv_ref = uv - float2(lum(b_dx), lum(b_dy)) * (0.036 + 0.048 * q3);",
    "    float3 crisp = GetPixel(uv_ref);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    col += (crisp * (1.32 + 0.36 * q1) + bloom * (0.76 + 0.44 * q2)) * outerEnv;",
    "    // Clean dark threshold floor so faint numerical nebula tail snaps cleanly to exact #000000",
    "    col = max(float3(0.0, 0.0, 0.0), col - (1.2 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.38);",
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
