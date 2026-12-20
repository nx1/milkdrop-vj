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

parser = argparse.ArgumentParser(description="Generate nx1_chladni_nodal_v1.milk (Full-Screen Non-Euclidean Emerald & Violet Chladni Art).")
default_dir = os.environ.get("CHLADNI_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("CHLADNI_OUT_NAME", "nx1_chladni_nodal_v1.milk")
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
#   400..1167  : 128 full-screen Hamiltonian contour-surfing light streamers (6 doubles each: px, py, vx, vy, spd, tag)
#   3500..4011 : Stage 0 measured FFT inverse-gain table (48 kHz)
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Wave 0: 128 Full-Screen Flowing Bioluminescent Emerald & Amethyst Calligraphy Streamers
#   Each streamer draws a smooth velocity-aligned glowing filament (4 pts: a=0, tail, head, a=0)
#   surfing along the non-Euclidean Chladni standing-wave contours from edge to edge!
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
    "wavecode_0_g=0.950",
    "wavecode_0_b=0.480",
    "wavecode_0_a=0.900",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "pid = int(idx / 4);",
    "seg = idx - pid * 4;",
    "off = 400 + pid * 6;",
    "px0 = gmegabuf(off + 0); py0 = gmegabuf(off + 1);",
    "vx0 = gmegabuf(off + 2); vy0 = gmegabuf(off + 3);",
    "tag = gmegabuf(off + 5);",
    "vlen = sqrt(vx0*vx0 + vy0*vy0) + 0.0001;",
    "v_clamp = min(1.0, 0.75 / vlen);",
    "td = if(equal(seg, 1), -(0.075 + 0.085 * q3) * v_clamp, 0.0);",
    "sx_p = px0 + vx0 * td;",
    "sy_p = py0 + vy0 * td;",
    # Verified Trap #13 exact mapping across full 16:9 / 4:3 / 1:1 viewport!
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Deep royal ultraviolet (never pink/white!) and luminous emerald-jade streamers
    "is_vio = above(tag, 0.5);",
    "cr_c = if(is_vio, 0.34 + 0.14 * q1, 0.04 + 0.10 * q4);",
    "cg_c = if(is_vio, 0.06 + 0.10 * q3, 0.80 + 0.16 * q2);",
    "cb_c = if(is_vio, 0.88, 0.34 + 0.18 * q3);",
    "r = min(0.96, max(0.0, cr_c));",
    "g = min(0.96, max(0.0, cg_c));",
    "b = min(0.96, max(0.0, cb_c));",
    "vis = band(above(seg, 0), below(seg, 3));",
    "in_b = band(below(abs(sx_p), q29 * 0.98), below(abs(sy_p), 0.98));",
    "a = min(0.86, max(0.0, vis * in_b * (0.32 + 0.34 * q2 + 0.22 * q4)));",
]

# ---------------------------------------------------------------------------
# Wave 1: 512 Shimmering Acoustic Spores / Treble Sparks Drifting Across the Full Screen
#   4 companion glowing spores around each of the 128 streamers; bursts outward on Treble hits!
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
    "wavecode_1_r=0.500",
    "wavecode_1_g=0.950",
    "wavecode_1_b=0.700",
    "wavecode_1_a=0.850",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "pid = idx - int(idx / 128) * 128;",
    "sub = int(idx / 128);",
    "off = 400 + pid * 6;",
    "px0 = gmegabuf(off + 0); py0 = gmegabuf(off + 1);",
    "tag = gmegabuf(off + 5);",
    "ang = idx * 2.3999632 + q11 * (1.8 + 0.8 * sub + 4.5 * q4);",
    "spr = (0.025 + 0.028 * sub) * (1.0 + 1.65 * q4 + 0.55 * q24);",
    "sx_p = px0 + spr * cos(ang);",
    "sy_p = py0 + spr * sin(ang);",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "is_vio = above(tag, 0.5);",
    "r = min(0.96, max(0.0, if(is_vio, 0.42, 0.08 + 0.14 * q4)));",
    "g = min(0.96, max(0.0, if(is_vio, 0.10 + 0.14 * q4, 0.88)));",
    "b = min(0.96, max(0.0, if(is_vio, 0.94, 0.44)));",
    "tw = 0.45 + 0.55 * pow(max(0.0, sin(idx * 4.3 + q11 * 9.0)), 2.0);",
    "in_b = band(below(abs(sx_p), q29 * 0.98), below(abs(sy_p), 0.98));",
    "a = min(0.85, max(0.0, in_b * (0.22 + 0.52 * q4 + 0.20 * q1) * tw));",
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

# Wave 3: Invisible (a=0) Measured-Tilt 4-Band Raw FFT Sensor (bSpectrum=1, 48 kHz, table at gmegabuf(3500..4011))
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
    "ig = gmegabuf(3500 + idx);",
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
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0; flow_t = 0.0;",
    # Seed 128 full-screen widescreen streamers uniformly across [-1.6, 1.6] x [-0.92, 0.92]
    "i = 0;",
    "loop(128, "
    "off = 400 + i * 6; "
    "fx = ((i * 73) - int((i * 73) / 128) * 128) / 128.0; "
    "fy = (i + 0.5) / 128.0; "
    "gmegabuf(off + 0) = (fx - 0.5) * 3.1; "
    "gmegabuf(off + 1) = (fy - 0.5) * 1.80; "
    "gmegabuf(off + 2) = 0.0; gmegabuf(off + 3) = 0.0; gmegabuf(off + 4) = 0.0; "
    "gmegabuf(off + 5) = (i - int(i / 2) * 2); "
    "i = i + 1;);",
    "i = 0; loop(512, gmegabuf(3500 + i) = 0; i = i + 1;);",
]
ref_rms = 0.15498
for (b0, r0), (b1, r1) in zip(MEASURED_PTS[:-1], MEASURED_PTS[1:]):
    span = b1 - b0
    pfi.append(
        f"k = {b0}; loop({span + 1}, "
        f"fr = (k - {b0}) / {float(span):.1f}; "
        f"gmegabuf(3500 + k) = {ref_rms:.5f} / ({r0:.5f} + ({r1 - r0:.5f}) * fr); "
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
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 7.5));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    # 4. Restrained DARK purple & emerald atmospheric washes (<= 0.10 luma, 0.0 in silence, zero white/pink!)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.0));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. 4 Non-Euclidean Conformal Worlds over 64 beats (smooth 3-beat morph at end of each 16-beat bar!):
    #      bar 0: Conformal Bipolar Dipole Cathedral  ((z - a) / (z + a))
    #      bar 1: Hyperbolic Liquid-Labyrinth Inversion (z / (0.4 + 0.6*|z|^2))
    #      bar 2: 6-Fold Dihedral Kaleidoscope Log-Cathedral
    #      bar 3: Complex Joukowski / Saddle Petal Fold (0.45*z^2 + 0.55/z)
    "b_in = beat64 - bar16 * 16.0;",
    "w_raw = max(0.0, min(1.0, (b_in - 13.0) / 3.0));",
    "w_next = w_raw * w_raw * (3.0 - 2.0 * w_raw);",
    "w0 = if(equal(bar16, 0), 1.0 - w_next, if(equal(bar16, 3), w_next, 0.0));",
    "w1 = if(equal(bar16, 1), 1.0 - w_next, if(equal(bar16, 0), w_next, 0.0));",
    "w2 = if(equal(bar16, 2), 1.0 - w_next, if(equal(bar16, 1), w_next, 0.0));",
    "w3 = if(equal(bar16, 3), 1.0 - w_next, if(equal(bar16, 2), w_next, 0.0));",
    "q6 = w0; q7 = w1; q8 = w2; q9 = w3;",
    #    Smoothly evolving eigenmode frequencies & flow clock driven by Mid + Low
    "flow_t = flow_t + dt * (0.38 + 0.85 * sm1 + 0.65 * sm2);",
    "q11 = t_elap; q12 = beat64; q15 = flow_t;",
    "mix_ang = 0.7854 + 0.68 * sin(beat64 * 0.19634954) + 0.50 * sm0 + 0.25 * kick_env;",
    "q13 = cos(mix_ang); q14 = sin(mix_ang);",
    #    Slow graceful 64-beat screen rotation + Low breathing scale
    "rot_a = beat64 * 0.09817477 * 0.5 + 0.18 * sin(beat64 * 0.19634954);",
    "q17 = cos(rot_a); q18 = sin(rot_a);",
    "q16 = 1.0 + 0.16 * sm0 + 0.08 * kick_env;",
    #    Dipole foci separation breathing with Low & 32-beat wave
    "q19 = 0.68 + 0.24 * sin(beat64 * 0.19634954) + 0.16 * sm0;",
    # 6. 128 Full-Screen Hamiltonian Curl-Surfing Light Streamers (gmegabuf(400..1167))
    #    Combines gradient descent onto Chladni wave valleys WITH perpendicular Hamiltonian curl flow
    #    so glowing emerald & amethyst ribbons literally weave along the cathedral contours!
    "m_f = 2.6 + 0.7 * sin(beat64 * 0.09817477); n_f = 4.2 + 0.8 * cos(beat64 * 0.19634954);",
    "aM = q13; bM = q14; asp_lim = max(1.0, q29);",
    "spd_drv = 0.55 + 0.85 * sm2 + 0.45 * sm0;",
    "damp = exp(-dt * 3.8);",
    "i = 0;",
    "loop(128, "
    "off = 400 + i * 6; "
    "px = gmegabuf(off + 0); py = gmegabuf(off + 1); "
    "vx = gmegabuf(off + 2); vy = gmegabuf(off + 3); "
    # Evaluate smooth bipolar/radial standing-wave potential & perpendicular Hamiltonian curl
    "rx = (px * q17 + py * q18) / q16; ry = (-px * q18 + py * q17) / q16; "
    "u_v = aM * cos(m_f * rx + flow_t * 0.35) * cos(n_f * ry - flow_t * 0.25) + bM * cos(n_f * rx - flow_t * 0.22) * cos(m_f * ry + flow_t * 0.30); "
    "gx = -aM * m_f * sin(m_f * rx + flow_t * 0.35) * cos(n_f * ry - flow_t * 0.25) - bM * n_f * sin(n_f * rx - flow_t * 0.22) * cos(m_f * ry + flow_t * 0.30); "
    "gy = -aM * n_f * cos(m_f * rx + flow_t * 0.35) * sin(n_f * ry - flow_t * 0.25) - bM * m_f * cos(n_f * rx - flow_t * 0.22) * sin(m_f * ry + flow_t * 0.30); "
    # Rotate gradient back to screen space; blend downhill pull + perpendicular contour-surfing curl!
    "gxs = gx * q17 - gy * q18; gys = gx * q18 + gy * q17; "
    "gm = sqrt(gxs*gxs + gys*gys) + 0.6; "
    "nx = gxs / gm; ny = gys / gm; "
    "sgn = if(above(gmegabuf(off + 5), 0.5), 1.0, -1.0); "
    "fx = (-u_v * nx * 2.4 - ny * sgn * 2.8 * spd_drv); "
    "fy = (-u_v * ny * 2.4 + nx * sgn * 2.8 * spd_drv); "
    # Treble burst scatter
    "ja = i * 2.39996 + t_elap * 19.0; "
    "fx = fx + cos(ja) * sm3 * 2.6; fy = fy + sin(ja) * sm3 * 2.6; "
    "vx = (vx + fx * dt) * damp; vy = (vy + fy * dt) * damp; "
    "px = px + vx * dt; py = py + vy * dt; "
    # Toroidal widescreen wrap so streamers flow seamlessly across the entire 16:9 canvas forever!
    "px = if(above(px, asp_lim), px - 2.0 * asp_lim, if(below(px, -asp_lim), px + 2.0 * asp_lim, px)); "
    "py = if(above(py, 1.02), py - 2.04, if(below(py, -1.02), py + 2.04, py)); "
    "gmegabuf(off + 0) = px; gmegabuf(off + 1) = py; "
    "gmegabuf(off + 2) = vx; gmegabuf(off + 3) = vy; "
    "gmegabuf(off + 4) = abs(u_v); "
    "i = i + 1;);",
]

# ---------------------------------------------------------------------------
# warp: Living Liquid-Silk Advection (inspired by Flexi / martin / shifter!)
#   4-tap GetPixel micro-diffusion (ZERO b1n grey fog!) + curling fluid flow
#   so emerald & ultraviolet calligraphy ribbons leave velvety liquid trails!
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.8 + float2(q15 * 0.06, -q15 * 0.04)).xy - 0.5;",
    "    float2 duv = n2 * (0.0018 + 0.0032 * q2) - tdir * (0.0012 + 0.0024 * q3) * smoothstep(0.02, 0.35, r) - rdir * (0.0008 + 0.0022 * q1);",
    "    float2 u1 = uv + duv;",
    "    float2 px1 = texsize.zw * 1.45;",
    "    float3 p0 = GetPixel(u1);",
    "    float3 p4 = 0.25 * (GetPixel(u1 + float2(px1.x, px1.y)) + GetPixel(u1 + float2(-px1.x, px1.y)) + GetPixel(u1 + float2(px1.x, -px1.y)) + GetPixel(u1 + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.42);",
    "    float dec = 0.85 + 0.06 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.2 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: FULL-SCREEN NON-EUCLIDEAN CHLADNI CATHEDRAL (Venom Emerald & Abyssal Ultraviolet!)
#   - NO boring circular plate: fills the entire 16:9 canvas edge-to-edge!
#   - 4 complex conformal mathematical transforms smoothly morphing over 64 beats:
#       0: Complex Bipolar Dipole Inversion  (z - a) / (z + a) -> sweeping widescreen arches
#       1: Hyperbolic Poincare-Labyrinth     z / (0.42 + 0.58|z|^2)
#       2: 6-Fold Dihedral Gothic Kaleidoscope (log-polar folded Chladni stained glass)
#       3: Complex Joukowski / Saddle Petals 0.48*z^2 + 0.42/z
#   - Organic 3D curl-noise domain warp (sampler_noisevol_hq) so patterns breathe emotionally
#   - 3D liquid-velvet specular normal relief (suksma-inspired) + blur-gradient liquid refraction (Flexi/shifter)
#   - Rich emerald/jade nodal glass filaments over deep royal ultraviolet/amethyst basins & pure #000000 troughs!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p0 = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p0);",
    "    // Rotate & breathe full-screen coordinate space with Low kicks",
    "    float2 z = float2(p0.x * q17 + p0.y * q18, -p0.x * q18 + p0.y * q17) / max(0.25, q16);",
    "    float r2 = dot(z, z);",
    "    float r = sqrt(r2) + 0.0001;",
    "    // 1. FOUR NON-EUCLIDEAN COMPLEX CONFORMAL TRANSFORMS (smoothly blended over 64 beats: q6, q7, q8, q9)",
    "    // Transform 0: Smooth Branch-Cut-Free Bipolar Electrostatic Dipole Field (ZERO pie-slice or atan2 seam!)",
    "    float aDip = q19;",
    "    float2 zm = z - float2(aDip, 0.0);",
    "    float2 zp = z + float2(aDip, 0.0);",
    "    float2 wDip = (zm / (dot(zm, zm) + 0.34) - zp / (dot(zp, zp) + 0.34)) * 0.72 + z * 0.22;",
    "    // Transform 1: Smooth Hyperbolic Radial Inversion -> liquid cathedral labyrinth!",
    "    float2 wHyp = z * (1.25 / (0.48 + 0.52 * r2));",
    "    // Transform 2: 6-Fold Dihedral Log-Polar Kaleidoscope -> Gothic Chladni stained glass!",
    "    float kAng = atan2(z.y, z.x);",
    "    float sec = 1.04719755;",  # pi / 3 (6-fold dihedral mirror)
    "    float aFold = abs(frac(kAng / sec + 0.5) - 0.5) * sec;",
    "    float lRad = 0.52 * log(r + 0.18);",
    "    float2 wKal = float2(cos(aFold) * (0.95 + lRad), sin(aFold) * (0.95 + lRad)) * 1.08;",
    "    // Transform 3: Complex Joukowski / Saddle Petal Fold  w = 0.38*z^2 + 0.34/z",
    "    float2 zSq = float2(z.x * z.x - z.y * z.y, 2.0 * z.x * z.y);",
    "    float2 zInv = float2(z.x, -z.y) / max(0.22, r2 + 0.14);",
    "    float2 wJou = zSq * 0.38 + zInv * 0.34;",
    "    // Smooth 64-beat blend of the 4 mathematical geometries",
    "    float2 w = wDip * q6 + wHyp * q7 + wKal * q8 + wJou * q9;",
    "    // 2. Organic 3D Curl-Noise Domain Warp (Mid-reactive emotional liquid breathing!)",
    "    float3 nWarp = tex3D(sampler_noisevol_hq, float3(w * 0.34 + float2(q15 * 0.045, -q15 * 0.035), q11 * 0.022)).xyz - 0.5;",
    "    float3 nFine = tex3D(sampler_noisevol_hq, float3(w * 0.78 - float2(q15 * 0.06, q15 * 0.045), q11 * 0.036 + 0.37)).xyz - 0.5;",
    "    float warpAmt = 0.22 + 0.28 * q2 + 0.22 * q3 + 0.14 * q24;",
    "    float2 wc = w + nWarp.xy * warpAmt + nFine.xy * (0.06 + 0.10 * q3);",
    "    // 3. Dual-Harmonic Non-Euclidean Chladni Interference Field + Analytical Gradient!",
    "    float pi = 3.14159265;",
    "    float m1 = (1.8 + 0.7 * q7 + 0.9 * q8) * pi;",
    "    float n1 = (2.8 + 0.8 * q8 + 1.4 * q9) * pi;",
    "    float aM = q13; float bM = q14;",
    "    float ph1 = q15 * 0.52; float ph2 = -q15 * 0.38;",
    "    float cmx = cos(m1 * wc.x + ph1); float smx = sin(m1 * wc.x + ph1);",
    "    float cny = cos(n1 * wc.y + ph2); float sny = sin(n1 * wc.y + ph2);",
    "    float cnx = cos(n1 * wc.x - ph2); float snx = sin(n1 * wc.x - ph2);",
    "    float cmy = cos(m1 * wc.y - ph1); float smy = sin(m1 * wc.y - ph1);",
    "    float u1 = aM * cmx * cny + bM * cnx * cmy;",
    "    float2 g1 = float2(-aM * m1 * smx * cny - bM * n1 * snx * cmy, -aM * n1 * cmx * sny - bM * m1 * cnx * smy);",
    "    // Higher harmonic interference layer driven by High-Mid (q3) & Treble (q4), softened near origin",
    "    float hMix = (0.14 + 0.26 * q3 + 0.14 * q2) * smoothstep(0.08, 0.32, r);",
    "    float m2 = m1 * 1.62; float n2 = n1 * 1.42;",
    "    float u2 = cos(m2 * wc.x - ph2 * 1.3) * cos(n2 * wc.y + ph1 * 1.2) - cos(n2 * wc.x + ph1) * cos(m2 * wc.y - ph2);",
    "    float2 g2 = float2(-m2 * sin(m2 * wc.x - ph2 * 1.3) * cos(n2 * wc.y + ph1 * 1.2) + n2 * sin(n2 * wc.x + ph1) * cos(m2 * wc.y - ph2),",
    "                       -n2 * cos(m2 * wc.x - ph2 * 1.3) * sin(n2 * wc.y + ph1 * 1.2) + m2 * cos(n2 * wc.x + ph1) * sin(m2 * wc.y - ph2));",
    "    float uVal = u1 + hMix * u2;",
    "    float2 gU = g1 + hMix * g2;",
    "    float jScale = max(0.35, 1.0 / (0.48 + 0.52 * r2));",
    "    float gMag = max(0.75, length(gU) * jScale);",
    "    // 4. DEEP OBSIDIAN + VENOM EMERALD + ROYAL ULTRAVIOLET PALETTE (brooding #000000 troughs, zero white/pink!)",
    "    float dNodal = abs(uVal) / gMag;",
    "    float ridgeCore = 1.0 - smoothstep(0.003, 0.015, dNodal);",
    "    float ridgeGlow = exp(-dNodal * 38.0);",
    "    float dIso = abs(frac(uVal * (3.0 + 1.0 * q2) + 0.5) - 0.5) / (gMag * 0.26 + 0.78);",
    "    float isoLine = (1.0 - smoothstep(0.022, 0.082, dIso)) * (1.0 - ridgeCore);",
    "    // Carve deep #000000 obsidian channels around every nodal ridge so contrast stays razor-dramatic!",
    "    float vioWell = pow(smoothstep(0.42, 1.28, uVal), 2.1);",
    "    float emWell  = pow(smoothstep(-0.46, -1.28, uVal), 2.2);",
    "    float saddle = exp(-uVal * uVal * 22.0) * exp(-length(gU) * 0.25);",
    "    float3 sNorm = normalize(float3(-gU.x * (0.042 + 0.032 * q2), -gU.y * (0.042 + 0.032 * q2), 1.0));",
    "    float3 lDir1 = normalize(float3(-0.55, 0.45, 0.70));",
    "    float3 lDir2 = normalize(float3( 0.60, -0.40, 0.68));",
    "    float specG = pow(max(0.0, dot(sNorm, lDir1)), 14.0) * smoothstep(0.18, 0.85, abs(uVal));",
    "    float specV = pow(max(0.0, dot(sNorm, lDir2)), 12.0) * smoothstep(0.18, 0.85, abs(uVal));",
    "    float3 col = float3(0.0, 0.0, 0.0);",
    "    // Deep velvet royal violet basins surging on Low kicks (rich saturated violet, never pastel pink!)",
    "    col += lerp(float3(0.14, 0.015, 0.34), float3(0.36, 0.04, 0.68), smoothstep(0.2, 0.85, nFine.x + 0.5)) * vioWell * (0.34 + 0.48 * q1 + 0.36 * q24);",
    "    // Deep abyssal forest-emerald counter-basins breathing with Low-Mid",
    "    col += float3(0.015, 0.16, 0.085) * emWell * (0.26 + 0.38 * q2);",
    "    // Bioluminescent emerald-jade primary nodal filaments",
    "    float3 emCore = lerp(float3(0.05, 0.82, 0.34), float3(0.20, 0.96, 0.48), q4 * 0.5 + 0.25);",
    "    float3 emHalo = lerp(float3(0.03, 0.38, 0.18), float3(0.26, 0.05, 0.56), smoothstep(0.25, 0.75, nWarp.z + 0.5));",
    "    col += emHalo * ridgeGlow * (0.34 + 0.30 * q2) + emCore * ridgeCore * (0.56 + 0.34 * q1 + 0.24 * q24);",
    "    // Whisper-thin royal amethyst & dark viridian topographic harmonics",
    "    float3 isoTint = lerp(float3(0.28, 0.06, 0.54), float3(0.04, 0.40, 0.22), step(uVal, 0.0));",
    "    col += isoTint * isoLine * (0.18 + 0.22 * q3);",
    "    // Luminous emerald resonance caustics + subtle 3D specular sheen",
    "    col += float3(0.18, 0.88, 0.48) * saddle * (0.38 + 0.62 * q4 + 0.30 * q24);",
    "    col += float3(0.08, 0.56, 0.30) * specG * (0.24 + 0.28 * q3) + float3(0.34, 0.08, 0.68) * specV * (0.24 + 0.28 * q1);",
    "    // 5. Flexi/shifter-style Blur-Gradient Liquid Refraction of the 128 Full-Screen Calligraphy Streamers!",
    "    float2 dB = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * dB) - GetBlur1(uv - float2(1.0, 0.0) * dB);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * dB) - GetBlur1(uv - float2(0.0, 1.0) * dB);",
    "    float2 uv_ref = uv - float2(lum(b_dx), lum(b_dy)) * (0.030 + 0.042 * q3);",
    "    float3 crisp = GetPixel(uv_ref);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    col += crisp * (0.95 + 0.26 * q2) + bloom * (0.42 + 0.28 * q4);",
    "    // Subtle atmospheric edge depth vignette (stays full-screen edge-to-edge without any circular cut-off!)",
    "    float vig = 1.0 - 0.42 * smoothstep(0.90, 2.05, p_rad);",
    "    col *= vig;",
    "    // 6. Short rapid DARK violet & forest-emerald atmospheric wash (<= 0.10 luma, 0.0 in silence, zero white/pink!)",
    "    float3 wCol0 = float3(0.046, 0.006, 0.092);",  # deep royal ultraviolet
    "    float3 wCol1 = float3(0.006, 0.068, 0.030);",  # deep forest emerald
    "    float3 wCol2 = float3(0.020, 0.012, 0.082);",  # abyssal indigo-violet
    "    float3 wCol3 = float3(0.038, 0.010, 0.052);",  # dark obsidian plum
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    col += washCol * q25 * (0.55 + 0.45 * vig);",
    "    // Crisp dark obsidian floor so troughs hit exact #000000",
    "    col = max(float3(0.0, 0.0, 0.0), col - (3.2 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.24);",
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
