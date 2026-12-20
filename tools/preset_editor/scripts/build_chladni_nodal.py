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

parser = argparse.ArgumentParser(description="Generate nx1_chladni_nodal_v0.milk (Domain III, Idea 7).")
default_dir = os.environ.get("CHLADNI_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("CHLADNI_OUT_NAME", "nx1_chladni_nodal_v0.milk")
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
    "fDecay=0.840",
    "b1n=0.220",
    "b1x=1.000",
    "b1ed=0.000",
    "fVideoEchoZoom=1.000",
    "fVideoEchoAlpha=0.000",
    "nVideoEchoOrientation=0",
    "nWaveMode=0",
    "bAdditiveWaves=1",
    "bWaveDots=1",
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
#   400..2959  : 512 physical Chladni sand grains (5 doubles each: gx, gy, vx, vy, u_abs)
#   2000..2511 -> MOVE FFT table to 3500..4011 so there is zero overlap with 400..2959!
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Wave 0: 512 Primary Physical Chladni Sand Grains (thick bright crystalline grains)
#   Settled grains (u_abs ~ 0) glow crisp chilled silver-white on the nodal ridges;
#   Migrating / acoustically shaken grains glow luminous deep glacier-teal!
# ---------------------------------------------------------------------------
wave0_cfg = [
    "wavecode_0_enabled=1",
    "wavecode_0_samples=512",
    "wavecode_0_sep=0",
    "wavecode_0_bSpectrum=0",
    "wavecode_0_bUseDots=1",
    "wavecode_0_bDrawThick=1",
    "wavecode_0_bAdditive=1",
    "wavecode_0_scaling=1.00000",
    "wavecode_0_smoothing=0.00000",
    "wavecode_0_r=0.800",
    "wavecode_0_g=0.920",
    "wavecode_0_b=0.950",
    "wavecode_0_a=0.950",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "off = 400 + idx * 5;",
    "gx = gmegabuf(off + 0);",
    "gy = gmegabuf(off + 1);",
    "u_abs = gmegabuf(off + 4);",
    # Exact circular plate projection (matches comp inverse transform to <= 1 px across 16:9, 4:3, 1:1!)
    "sx_p = (gx * q17 - gy * q18) * q16;",
    "sy_p = (gx * q18 + gy * q17) * q16;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Settled grains shine warm champagne-silver quartz; agitated grains shift into electric glacier-teal!
    "ag = min(1.0, u_abs * 2.6);",
    "r = min(0.99, max(0.0, 0.98 - 0.82 * ag + 0.14 * q4 * ag));",
    "g = min(0.99, max(0.0, 0.94 - 0.04 * ag + 0.05 * q4));",
    "b = min(0.99, max(0.0, 0.82 + 0.16 * ag));",
    "rad_ok = below(gx*gx + gy*gy, 0.96);",
    "a = min(0.99, max(0.0, rad_ok * (0.88 + 0.11 * (1.0 - ag) + 0.10 * q4 * ag)));",
]

# ---------------------------------------------------------------------------
# Wave 1: 512 Fine Companion Sand Grains (acoustic cloud mist when shaken by Treble!)
#   Tightly locks to the nodal ridges in calm moments (doubling ridge density to 1,024 grains),
#   and bursts into shimmering silver-teal acoustic scatter clouds whenever |u| or Treble spikes!
# ---------------------------------------------------------------------------
wave1_cfg = [
    "wavecode_1_enabled=1",
    "wavecode_1_samples=512",
    "wavecode_1_sep=0",
    "wavecode_1_bSpectrum=0",
    "wavecode_1_bUseDots=1",
    "wavecode_1_bDrawThick=0",
    "wavecode_1_bAdditive=1",
    "wavecode_1_scaling=1.00000",
    "wavecode_1_smoothing=0.00000",
    "wavecode_1_r=0.450",
    "wavecode_1_g=0.880",
    "wavecode_1_b=0.940",
    "wavecode_1_a=0.850",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "off = 400 + idx * 5;",
    "gx0 = gmegabuf(off + 0);",
    "gy0 = gmegabuf(off + 1);",
    "vx0 = gmegabuf(off + 2);",
    "vy0 = gmegabuf(off + 3);",
    "u_abs = gmegabuf(off + 4);",
    # Tight micro-offset when settled on nodal valley; wide shimmering scatter cloud when agitated!
    "jit = 0.007 + (0.048 * u_abs + 0.055 * q4 * (0.3 + u_abs));",
    "ang = idx * 2.3999632 + q11 * (4.5 + 14.0 * q4);",
    "gx = gx0 - vx0 * 0.025 + jit * cos(ang);",
    "gy = gy0 - vy0 * 0.025 + jit * sin(ang);",
    "rr2 = gx*gx + gy*gy;",
    "sc_in = if(above(rr2, 0.92), 0.95 / sqrt(rr2), 1.0);",
    "gx = gx * sc_in; gy = gy * sc_in;",
    "sx_p = (gx * q17 - gy * q18) * q16;",
    "sy_p = (gx * q18 + gy * q17) * q16;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "ag = min(1.0, u_abs * 2.0 + q4 * 0.65);",
    "r = min(0.99, max(0.0, 0.92 - 0.72 * ag));",
    "g = min(0.99, max(0.0, 0.90 + 0.06 * q4));",
    "b = min(0.99, max(0.0, 0.78 + 0.20 * ag));",
    "tw = 0.65 + 0.35 * pow(max(0.0, sin(idx * 5.7 + q11 * 11.0)), 2.0);",
    "a = min(0.96, max(0.0, (0.60 + 0.36 * q4 + 0.18 * q2) * tw));",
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

# ---------------------------------------------------------------------------
# per_frame_init: seed 512 physical grains uniformly across the circular plate + FFT table
# ---------------------------------------------------------------------------
pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0;",
    # Vogel golden-angle disk distribution for uniform initial grain seeding across r <= 0.94
    "i = 0;",
    "loop(512, "
    "off = 400 + i * 5; "
    "rr = 0.93 * sqrt((i + 0.5) / 512.0); "
    "th = i * 2.39996323; "
    "gmegabuf(off + 0) = rr * cos(th); "
    "gmegabuf(off + 1) = rr * sin(th); "
    "gmegabuf(off + 2) = 0.0; "
    "gmegabuf(off + 3) = 0.0; "
    "gmegabuf(off + 4) = 0.5; "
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

# ---------------------------------------------------------------------------
# per_frame: 4-band FFT + 16/32/64-beat eigenmode ladder (2,3)->(3,5)->(4,7)->(5,8)
#            + real 64-bit analytical gradient-descent + acoustic-kick sand physics!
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
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 8.0));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    # 4. Restrained DARK atmospheric washes (deep teal / slate / dark oxblood, 0.0 in silence, zero white/pink)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. Curated 64-beat Chladni eigenmode ladder: (2,3) -> (3,5) -> (4,7) -> (5,8)
    #    Smoothly crossfades over the final 2.5 beats of each 16-beat bar!
    "b_in = beat64 - bar16 * 16.0;",
    "w_raw = max(0.0, min(1.0, (b_in - 13.5) / 2.5));",
    "w_next = w_raw * w_raw * (3.0 - 2.0 * w_raw);",
    "mA = if(equal(bar16, 0), 2.0, if(equal(bar16, 1), 3.0, if(equal(bar16, 2), 4.0, 5.0)));",
    "nA = if(equal(bar16, 0), 3.0, if(equal(bar16, 1), 5.0, if(equal(bar16, 2), 7.0, 8.0)));",
    "mB = if(equal(bar16, 0), 3.0, if(equal(bar16, 1), 4.0, if(equal(bar16, 2), 5.0, 2.0)));",
    "nB = if(equal(bar16, 0), 5.0, if(equal(bar16, 1), 7.0, if(equal(bar16, 2), 8.0, 3.0)));",
    "q6 = mA; q7 = nA; q8 = mB; q9 = nB; q10 = w_next;",
    #    Secondary higher-order harmonic driven by Mid (q2 + q3)
    "m2 = mA + 2.0; n2 = nA + 1.0;",
    "q19 = m2; q20 = n2;",
    "harm_amp = 0.14 * sm1 + 0.24 * sm2;",
    "q15 = harm_amp;",
    #    Low controls symmetric/antisymmetric mode mixing ratio a/b
    "mix_ang = 0.7854 + 0.58 * sin(beat64 * 0.19634954) + 0.42 * sm0 + 0.22 * kick_env;",
    "a_mix = cos(mix_ang); b_mix = sin(mix_ang);",
    "q13 = a_mix; q14 = b_mix;",
    #    Circular plate radius & slow 64-beat precession
    "q16 = 0.84 * (1.0 + 0.045 * sm0 + 0.025 * kick_env);",
    "plate_ang = beat64 * 0.049087385;",  # pi/2 over 64 beats (graceful 90 deg drift)
    "q17 = cos(plate_ang); q18 = sin(plate_ang);",
    "q11 = t_elap; q12 = beat64;",
    # 6. Physical 64-bit Chladni Sand Grain Integration (512 master grains in gmegabuf(400..2959))
    #    Gradient descent on V = 0.5 * u^2 (-u * grad(u)) pulls grains onto the exact u=0 nodal valleys;
    #    Treble (sm3) + kicks acoustically bounce grains proportional to local vibration |u|!
    "pi = 3.14159265;",
    "ma_p = mA * pi; na_p = nA * pi;",
    "mb_p = mB * pi; nb_p = nB * pi;",
    "m2_p = m2 * pi; n2_p = n2 * pi;",
    "wA = 1.0 - w_next; wB = w_next;",
    "g_pull = 1.15 + 0.55 * sm0 + 0.45 * w_next;",
    "agit = 0.42 + 1.45 * sm3 + 0.65 * kick_env + 0.45 * w_next;",
    "damp = exp(-dt * (7.2 - 1.8 * sm3));",
    "i = 0;",
    "loop(512, "
    "off = 400 + i * 5; "
    "gx = gmegabuf(off + 0); gy = gmegabuf(off + 1); "
    "vx = gmegabuf(off + 2); vy = gmegabuf(off + 3); "
    # Mode A value & exact analytical gradient
    "cmx = cos(ma_p * gx); smx = sin(ma_p * gx); cny = cos(na_p * gy); sny = sin(na_p * gy); "
    "cnx = cos(na_p * gx); snx = sin(na_p * gx); cmy = cos(ma_p * gy); smy = sin(ma_p * gy); "
    "uA = a_mix * cmx * cny + b_mix * cnx * cmy; "
    "duAx = -a_mix * ma_p * smx * cny - b_mix * na_p * snx * cmy; "
    "duAy = -a_mix * na_p * cmx * sny - b_mix * ma_p * cnx * smy; "
    # Mode B (only nonzero during 2.5-beat crossfade, fast!)
    "uB = if(above(wB, 0.001), a_mix * cos(mb_p*gx)*cos(nb_p*gy) + b_mix * cos(nb_p*gx)*cos(mb_p*gy), 0.0); "
    "duBx = if(above(wB, 0.001), -a_mix*mb_p*sin(mb_p*gx)*cos(nb_p*gy) - b_mix*nb_p*sin(nb_p*gx)*cos(mb_p*gy), 0.0); "
    "duBy = if(above(wB, 0.001), -a_mix*nb_p*cos(mb_p*gx)*sin(nb_p*gy) - b_mix*mb_p*cos(nb_p*gx)*sin(mb_p*gy), 0.0); "
    # Mid harmonic perturbation
    "uH = if(above(harm_amp, 0.005), harm_amp * (cos(m2_p*gx)*cos(n2_p*gy) - cos(n2_p*gx)*cos(m2_p*gy)), 0.0); "
    "duHx = if(above(harm_amp, 0.005), harm_amp * (-m2_p*sin(m2_p*gx)*cos(n2_p*gy) + n2_p*sin(n2_p*gx)*cos(m2_p*gy)), 0.0); "
    "duHy = if(above(harm_amp, 0.005), harm_amp * (-n2_p*cos(m2_p*gx)*sin(n2_p*gy) + m2_p*cos(n2_p*gx)*sin(m2_p*gy)), 0.0); "
    "uv_val = wA * uA + wB * uB + uH; "
    "gux = wA * duAx + wB * duBx + duHx; "
    "guy = wA * duAy + wB * duBy + duHy; "
    # Normalized gradient descent onto u=0 nodal ridges (strong crisp snap, zero overshoot!)
    "gmag = sqrt(gux*gux + guy*guy) + 0.85; "
    "fx = -uv_val * (gux / gmag) * g_pull * 10.5; "
    "fy = -uv_val * (guy / gmag) * g_pull * 10.5; "
    # Strong antinode acoustic bounce (kicks grains off grad(u)=0 hilltops immediately!)
    "uabs = abs(uv_val); "
    "j_ang = i * 2.3999632 + t_elap * 43.0 + gx * 29.0 - gy * 31.0; "
    "j_mag = (uabs * 3.8 + uabs * uabs * 5.0) * agit; "
    "vx = (vx + (fx + j_mag * cos(j_ang)) * dt) * damp; "
    "vy = (vy + (fy + j_mag * sin(j_ang)) * dt) * damp; "
    "gx = gx + vx * dt; gy = gy + vy * dt; "
    # Soft circular plate boundary reflection at r = 0.94
    "rr = sqrt(gx*gx + gy*gy) + 0.0001; "
    "out = above(rr, 0.94); "
    "gx = if(out, gx * (0.93 / rr), gx); "
    "gy = if(out, gy * (0.93 / rr), gy); "
    "vx = if(out, -vx * 0.4, vx); vy = if(out, -vy * 0.4, vy); "
    "gmegabuf(off + 0) = gx; gmegabuf(off + 1) = gy; "
    "gmegabuf(off + 2) = vx; gmegabuf(off + 3) = vy; "
    "gmegabuf(off + 4) = uabs; "
    "i = i + 1;);",
]

# ---------------------------------------------------------------------------
# warp: Fast silky grain-migration wakes (4-tap GetPixel micro-diffusion, zero b1n fog!)
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float2 px1 = texsize.zw * 1.25;",
    "    float3 p0 = GetPixel(uv);",
    "    float3 p4 = 0.25 * (GetPixel(uv + float2(px1.x, px1.y)) + GetPixel(uv + float2(-px1.x, px1.y)) + GetPixel(uv + float2(px1.x, -px1.y)) + GetPixel(uv + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.30);",
    "    float dec = 0.74 + 0.12 * q4 + 0.06 * q10;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.4 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: Exact Analytical Chladni Nodal Topography + 3D Standing-Wave Relief Shading
#       + Phase-Tinted Antinode Pockets + Razor-Sharp Migrating Sand Grains over #000000 Void!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Short rapid DARK atmospheric wash (deep teal / slate / dark oxblood, <= 0.11 luma, 0.0 in silence)",
    "    float3 wCol0 = float3(0.010, 0.068, 0.064);",  # deep forest-teal
    "    float3 wCol1 = float3(0.012, 0.036, 0.092);",  # midnight slate-blue
    "    float3 wCol2 = float3(0.092, 0.016, 0.022);",  # dark oxblood crimson
    "    float3 wCol3 = float3(0.044, 0.052, 0.060);",  # dark obsidian graphite
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.45 + 0.55 * (1.0 - smoothstep(0.25, 1.45, p_rad));",
    "    float3 col = washCol * q25 * wVig;",
    "    // 2. Inverse plate coordinates (exact match to wave0 & wave1 sand grain coordinates!)",
    "    float invR = 1.0 / max(0.15, q16);",
    "    float gx = (p.x * q17 + p.y * q18) * invR;",
    "    float gy = (-p.x * q18 + p.y * q17) * invR;",
    "    float rPl = length(float2(gx, gy));",
    "    // 3. Analytical Chladni Helmholtz Eigenmode Field inside the circular obsidian plate (rPl <= 1.04)",
    "    if (rPl < 1.05)",
    "    {",
    "        float pi = 3.14159265;",
    "        float ma = q6 * pi; float na = q7 * pi;",
    "        float mb = q8 * pi; float nb = q9 * pi;",
    "        float m2 = q19 * pi; float n2 = q20 * pi;",
    "        float aM = q13; float bM = q14;",
    "        float wB = q10; float wA = 1.0 - wB;",
    "        // Mode A value & exact analytical gradient",
    "        float cmx = cos(ma * gx); float smx = sin(ma * gx); float cny = cos(na * gy); float sny = sin(na * gy);",
    "        float cnx = cos(na * gx); float snx = sin(na * gx); float cmy = cos(ma * gy); float smy = sin(ma * gy);",
    "        float uA = aM * cmx * cny + bM * cnx * cmy;",
    "        float2 gA = float2(-aM * ma * smx * cny - bM * na * snx * cmy, -aM * na * cmx * sny - bM * ma * cnx * smy);",
    "        // Mode B (crossfades smoothly during beats 13.5..16.0)",
    "        float uB = aM * cos(mb * gx) * cos(nb * gy) + bM * cos(nb * gx) * cos(mb * gy);",
    "        float2 gB = float2(-aM * mb * sin(mb * gx) * cos(nb * gy) - bM * nb * sin(nb * gx) * cos(mb * gy),",
    "                           -aM * nb * cos(mb * gx) * sin(nb * gy) - bM * mb * cos(nb * gx) * sin(mb * gy));",
    "        // Mid-driven secondary harmonic perturbation",
    "        float uH = q15 * (cos(m2 * gx) * cos(n2 * gy) - cos(n2 * gx) * cos(m2 * gy));",
    "        float2 gH = q15 * float2(-m2 * sin(m2 * gx) * cos(n2 * gy) + n2 * sin(n2 * gx) * cos(m2 * gy),",
    "                                 -n2 * cos(m2 * gx) * sin(n2 * gy) + m2 * cos(n2 * gx) * sin(m2 * gy));",
    "        float uVal = wA * uA + wB * uB + uH;",
    "        float2 gU = wA * gA + wB * gB + gH;",
    "        float gMag = max(0.35, length(gU));",
    "        // Soft circular plate mask fading cleanly to exact #000000 at rPl = 1.02",
    "        float plateMask = 1.0 - smoothstep(0.95, 1.02, rPl);",
    "        float pm2 = plateMask * plateMask;",
    "        // 3A. Razor-fine |grad(u)|-normalized PRIMARY NODAL VALLEYS (u = 0): etched dark-silver & deep glacier-teal",
    "        float dNodal = abs(uVal) / gMag;",
    "        float nodalCore = 1.0 - smoothstep(0.0035, 0.0135, dNodal);",
    "        float nodalHalo = exp(-dNodal * 46.0);",
    "        // 3B. Nested architectural topographic elevation contours stepping down into the nodal valleys",
    "        float tFreq = 4.5 + 1.5 * q2;",
    "        float dTopo = abs(frac(uVal * tFreq + 0.5) - 0.5) / (gMag * 0.22 + 0.65);",
    "        float topoLine = (1.0 - smoothstep(0.022, 0.085, dTopo)) * (1.0 - nodalCore);",
    "        // 3C. Subtle phase-tinted antinode pockets: deep slate-teal (u > 0) vs dark oxblood-crimson on kicks (u < 0)",
    "        float negPhase = smoothstep(-0.12, -0.92, uVal);",
    "        float posPhase = smoothstep( 0.12,  0.92, uVal);",
    "        // 3D standing-wave relief grazing light across the vibrating membrane",
    "        float3 surfN = normalize(float3(-gU.x * (0.045 + 0.035 * q2), -gU.y * (0.045 + 0.035 * q2), 1.0));",
    "        float3 lDir = normalize(float3(-0.45, 0.55, 0.70));",
    "        float spec = pow(max(0.0, dot(surfN, lDir)), 10.0) * abs(uVal);",
    "        float3 topoCol = lerp(float3(0.04, 0.18, 0.22), float3(0.26, 0.06, 0.07), step(uVal, 0.0));",
    "        float3 nodalCol = float3(0.14, 0.42, 0.48) * nodalHalo * (0.28 + 0.22 * q2) + float3(0.24, 0.56, 0.62) * nodalCore * (0.34 + 0.24 * q1);",
    "        float3 pocketCol = float3(0.32, 0.045, 0.055) * negPhase * (0.14 + 0.42 * q1 + 0.38 * q24)",
    "                         + float3(0.025, 0.12, 0.15) * posPhase * (0.12 + 0.24 * q2);",
    "        float3 reliefCol = float3(0.10, 0.22, 0.26) * spec * (0.28 + 0.35 * q2);",
    "        col += (nodalCol + topoCol * topoLine * (0.24 + 0.22 * q3) + pocketCol + reliefCol) * pm2;",
    "        // Whisper-thin dark-silver circular plate bezel rim (rPl = 0.985)",
    "        float bezel = exp(-pow((rPl - 0.985) * 95.0, 2.0));",
    "        col += float3(0.18, 0.38, 0.44) * bezel * (0.42 + 0.30 * q1);",
    "    }",
    "    // 4. Crisp 1,024 migrating physical sand grains + soft high-pass bloom inside the circular plate",
    "    float grainMask = 1.0 - smoothstep(0.95, 1.02, rPl);",
    "    float3 crisp = GetPixel(uv);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv) - blur1_min);",
    "    col += (crisp * (1.55 + 0.32 * q4) + bloom * (0.52 + 0.34 * q2)) * grainMask;",
    "    col = max(float3(0.0, 0.0, 0.0), col - (1.0 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.32);",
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
