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

parser = argparse.ArgumentParser(description="Generate nx1_calabi_yau_slice_v0.milk (Domain II, Idea 6).")
default_dir = os.environ.get("CALABI_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("CALABI_OUT_NAME", "nx1_calabi_yau_slice_v0.milk")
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
# Wave 0: 16 Calabi-Yau u-Interference Ribs on z1^n + z2^n = 1 (16 x 32 = 512 pts)
#   Exact complex-branch parameterization:
#     z1 = exp(i*2*pi*k1/n) * (cosh(u + i*v))^(2/n)
#     z2 = exp(i*2*pi*k2/n) * (i*sinh(u + i*v))^(2/n)
#   Projected via Low-driven 4D phase angle alpha: (Re z1, Re z2, cos(a)*Im z1 + sin(a)*Im z2)
#   Shaded dark-teal / smoked-glass by hidden 4th-dimension coordinate w_4d!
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
    "wavecode_0_r=0.140",
    "wavecode_0_g=0.680",
    "wavecode_0_b=0.720",
    "wavecode_0_a=0.880",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "rib = int(idx / 32);",
    "seg = idx - rib * 32;",
    "s_u = max(0.0, min(1.0, (seg - 1.0) / 29.0));",
    "n_deg = max(3.0, q6);",
    "inv_n = 1.0 / n_deg;",
    "k1 = rib - int(rib / n_deg) * n_deg;",
    "k2 = int(rib / n_deg);",
    "k2 = k2 - int(k2 / n_deg) * n_deg;",
    # Sweep complex parameter u in [-1.05, 1.05] along rotating v-slice modulated by Mid (q2/q3)
    "u_p = (s_u - 0.5) * (2.05 + 0.35 * q2);",
    "v_p = 0.25 + 1.05 * (0.5 + 0.5 * sin(q15 * 0.45 + rib * 0.65));",
    "eu = exp(u_p); emu = 1.0 / max(0.05, eu);",
    "chu = 0.5 * (eu + emu); shu = 0.5 * (eu - emu);",
    "cv = cos(v_p); sv = sin(v_p);",
    # z1_base = cosh(u + iv) = chu*cv + i*shu*sv
    "r1_re = chu * cv; r1_im = shu * sv;",
    "m1 = max(0.001, sqrt(r1_re*r1_re + r1_im*r1_im));",
    "a1 = atan2(r1_im, r1_re);",
    # z2_base = i*sinh(u + iv) = -chu*sv + i*shu*cv
    "r2_re = -chu * sv; r2_im = shu * cv;",
    "m2 = max(0.001, sqrt(r2_re*r2_re + r2_im*r2_im));",
    "a2 = atan2(r2_im, r2_re);",
    "p_exp = 2.0 * inv_n;",
    "rad1 = pow(m1, p_exp); th1 = (2.0 * a1 + 6.2831853 * k1) * inv_n;",
    "rad2 = pow(m2, p_exp); th2 = (2.0 * a2 + 6.2831853 * k2) * inv_n;",
    "z1r = rad1 * cos(th1); z1i = rad1 * sin(th1);",
    "z2r = rad2 * cos(th2); z2i = rad2 * sin(th2);",
    # Project C^2 -> R^3 using Low-driven hidden complex phase alpha (q13=cos(a), q14=sin(a))
    "X0 = z1r; Y0 = z2r;",
    "Z0 = z1i * q13 + z2i * q14;",
    "W4 = -z1i * q14 + z2i * q13;",
    # 3D camera yaw (q17,q18) + pitch (q19,q20) -> perspective projection
    "x1 = X0 * q17 - Z0 * q18; z1 = X0 * q18 + Z0 * q17;",
    "y2 = Y0 * q19 - z1 * q20; z2 = Y0 * q20 + z1 * q19;",
    "sc = q16;",
    "persp = 3.4 / max(1.1, 3.4 - z2 * sc);",
    "sx_p = x1 * sc * persp; sy_p = y2 * sc * persp;",
    # Exact verified Trap #13 mapping (16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Smoked-glass dark-teal & deep glacier-slate shaded by hidden 4th-dimension depth W4
    "w_s = 0.5 + 0.5 * max(-1.0, min(1.0, W4 * 0.75));",
    "r = min(0.98, max(0.0, 0.08 + 0.28 * w_s + 0.14 * q1));",
    "g = min(0.98, max(0.0, 0.42 + 0.42 * w_s + 0.12 * q2));",
    "b = min(0.98, max(0.0, 0.50 + 0.36 * w_s));",
    "vis = band(above(seg, 0), below(seg, 31));",
    "end_f = sin(s_u * 3.14159265);",
    "a = min(0.92, max(0.0, vis * end_f * q10 * (0.36 + 0.38 * w_s + 0.26 * q2)));",
]

# ---------------------------------------------------------------------------
# Wave 1: 16 Orthogonal Calabi-Yau v-Ribs & Singular Branch-Cut Geodesics (16 x 32 = 512 pts)
#   Sweeps v in [0, pi/2] across the folded Riemann sheets -> smoked ochre & golden-slate!
#   Treble (q4) illuminates fine golden-slate geodesic contours along the singular branch cuts!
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
    "wavecode_1_r=0.860",
    "wavecode_1_g=0.580",
    "wavecode_1_b=0.260",
    "wavecode_1_a=0.860",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "rib = int(idx / 32);",
    "seg = idx - rib * 32;",
    "s_v = max(0.0, min(1.0, (seg - 1.0) / 29.0));",
    "n_deg = max(3.0, q6);",
    "inv_n = 1.0 / n_deg;",
    "k1 = rib - int(rib / n_deg) * n_deg;",
    "k2 = int(rib / n_deg) + 1;",
    "k2 = k2 - int(k2 / n_deg) * n_deg;",
    "u_p = 0.85 * sin(q15 * 0.35 + rib * 0.92);",
    "v_p = s_v * 1.5707963;",
    "eu = exp(u_p); emu = 1.0 / max(0.05, eu);",
    "chu = 0.5 * (eu + emu); shu = 0.5 * (eu - emu);",
    "cv = cos(v_p); sv = sin(v_p);",
    "r1_re = chu * cv; r1_im = shu * sv;",
    "m1 = max(0.001, sqrt(r1_re*r1_re + r1_im*r1_im));",
    "a1 = atan2(r1_im, r1_re);",
    "r2_re = -chu * sv; r2_im = shu * cv;",
    "m2 = max(0.001, sqrt(r2_re*r2_re + r2_im*r2_im));",
    "a2 = atan2(r2_im, r2_re);",
    "p_exp = 2.0 * inv_n;",
    "rad1 = pow(m1, p_exp); th1 = (2.0 * a1 + 6.2831853 * k1) * inv_n;",
    "rad2 = pow(m2, p_exp); th2 = (2.0 * a2 + 6.2831853 * k2) * inv_n;",
    "z1r = rad1 * cos(th1); z1i = rad1 * sin(th1);",
    "z2r = rad2 * cos(th2); z2i = rad2 * sin(th2);",
    "X0 = z1r; Y0 = z2r;",
    "Z0 = z1i * q13 + z2i * q14;",
    "W4 = -z1i * q14 + z2i * q13;",
    "x1 = X0 * q17 - Z0 * q18; z1 = X0 * q18 + Z0 * q17;",
    "y2 = Y0 * q19 - z1 * q20; z2 = Y0 * q20 + z1 * q19;",
    "sc = q16;",
    "persp = 3.4 / max(1.1, 3.4 - z2 * sc);",
    "sx_p = x1 * sc * persp; sy_p = y2 * sc * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Smoked ochre & golden-slate branch-cut geodesics flaring on Treble (q4)!
    "w_s = 0.5 + 0.5 * max(-1.0, min(1.0, W4 * 0.75));",
    "cut_g = exp(-pow((s_v - 0.5) * 3.8, 2.0)) * (0.20 + 0.80 * q4);",
    "r = min(0.98, max(0.0, 0.56 + 0.30 * w_s + 0.16 * cut_g));",
    "g = min(0.98, max(0.0, 0.34 + 0.32 * w_s + 0.24 * cut_g));",
    "b = min(0.98, max(0.0, 0.14 + 0.22 * w_s + 0.22 * cut_g));",
    "vis = band(above(seg, 0), below(seg, 31));",
    "a = min(0.92, max(0.0, vis * q10 * (0.30 + 0.36 * w_s + 0.36 * q4 + 0.18 * q3)));",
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
    "alp_4d = 0.4; cam_y = 0.3; cam_p = 0.5; rib_t = 0.0;",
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
    # 4. Restrained DARK smoked-teal & bronze atmospheric washes (<= 0.10 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. Calabi-Yau Manifold Degree Progression: n = 3 -> 4 -> 5 -> 6 across 64 beats!
    #    Smooth amplitude crossfade envelope q10 dips cleanly to 0 across the 1.2-beat boundary
    #    so each new n-fold Riemann manifold materializes out of pure black with zero hard cuts!
    "b_in = beat64 - bar16 * 16.0;",
    "fade_in  = min(1.0, b_in / 1.2);",
    "fade_out = min(1.0, (16.0 - b_in) / 1.2);",
    "f_env = min(fade_in, fade_out);",
    "q10 = f_env * f_env * (3.0 - 2.0 * f_env);",
    "n_deg = 3.0 + bar16;",
    "q6 = n_deg;",
    # 6. Low rotates hidden complex phase alpha (unfolding hidden Im(z2) lobes smoothly!)
    "alp_4d = alp_4d + dt * (0.28 + 0.85 * sm0 + 0.50 * kick_env);",
    "cam_y = cam_y + dt * (0.20 + 0.35 * sm1);",
    "cam_p = 0.55 + 0.38 * sin(beat64 * 0.09817477);",
    "rib_t = rib_t + dt * (0.45 + 0.80 * sm2);",
    "q11 = t_elap; q12 = beat64; q15 = rib_t;",
    "q13 = cos(alp_4d); q14 = sin(alp_4d);",
    "q16 = 0.52 * (1.0 + 0.12 * sm0 + 0.05 * kick_env);",
    "q17 = cos(cam_y); q18 = sin(cam_y);",
    "q19 = cos(cam_p); q20 = sin(cam_p);",
]

# warp: smoked-glass fluid persistence with 4-tap GetPixel micro-diffusion (ZERO b1n grey fog!)
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.4 + float2(q11 * 0.025, -q11 * 0.02)).xy - 0.5;",
    "    float2 duv = -tdir * (0.0012 + 0.0020 * q3) * smoothstep(0.03, 0.35, r) + n2 * (0.0006 + 0.0012 * q2);",
    "    float2 u1 = uv + duv;",
    "    float2 px1 = texsize.zw * 1.4;",
    "    float3 p0 = GetPixel(u1);",
    "    float3 p4 = 0.25 * (GetPixel(u1 + float2(px1.x, px1.y)) + GetPixel(u1 + float2(-px1.x, px1.y)) + GetPixel(u1 + float2(px1.x, -px1.y)) + GetPixel(u1 + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.42);",
    "    float dec = 0.87 + 0.05 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.2 / 255.0));",
    "}",
]

# comp: Smoked-glass refraction of the 3D Calabi-Yau z1^n + z2^n = 1 interference ribs
#       + analytical n-fold complex branch-cut interference caustics (z^n - 1 phase singularities)!
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Short rapid DARK smoked-teal & bronze washes (<= 0.10 luma, 0.0 in silence)",
    "    float3 wCol0 = float3(0.008, 0.062, 0.068);",  # dark smoked teal
    "    float3 wCol1 = float3(0.072, 0.040, 0.012);",  # dark burnt ochre
    "    float3 wCol2 = float3(0.024, 0.044, 0.064);",  # deep slate glass
    "    float3 wCol3 = float3(0.052, 0.032, 0.018);",  # dark espresso bronze
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.45 + 0.55 * (1.0 - smoothstep(0.25, 1.50, p_rad));",
    "    float3 col = washCol * q25 * wVig;",
    "    // 2. Analytical n-fold Complex Algebraic Branch-Cut Interference Field (z^n - e^(i*alpha) = 0)",
    "    //    Adds subtle smoked-glass translucent depth & golden-slate branch-cut geodesics!",
    "    float envP = (1.0 - smoothstep(0.65, 1.05, p_rad)) * q10;",
    "    if (envP > 0.001)",
    "    {",
    "        float nD = q6;",
    "        float rZ = max(0.02, p_rad * 1.25);",
    "        float aZ = atan2(p.y, p.x) + q12 * 0.049087;",
    "        float rn = pow(rZ, nD);",
    "        // w = z^n - exp(i * alpha_4d): zeros sit at the exact n singular branch points!",
    "        float2 wC = float2(rn * cos(nD * aZ) - q13, rn * sin(nD * aZ) - q14);",
    "        float wMod = length(wC) + 0.001;",
    "        float wArg = atan2(wC.y, wC.x);",
    "        // Interference ribs along constant |z^n - e^(i*alpha)| and branch-cut phase geodesics!",
    "        float ribFreq = 5.5 + 3.0 * q2;",
    "        float rRib = pow(0.5 + 0.5 * cos(log(wMod) * ribFreq - q15 * 0.8), 10.0);",
    "        float cutLine = pow(0.5 + 0.5 * cos(wArg * 2.0 + q15 * 0.5), 14.0) * smoothstep(0.05, 0.55, wMod);",
    "        float singGlow = exp(-wMod * 4.5);",
    "        float e2 = envP * envP;",
    "        col += float3(0.04, 0.24, 0.28) * rRib * e2 * (0.28 + 0.34 * q2);",
    "        col += float3(0.58, 0.42, 0.18) * cutLine * e2 * (0.14 + 0.42 * q4) * smoothstep(0.18, 0.72, p_rad);",
    "        col += float3(0.68, 0.44, 0.16) * singGlow * e2 * (0.24 + 0.36 * q1 + 0.24 * q24);",
    "    }",
    "    // 3. Smoked-glass blur-gradient refraction of the 1,024 3D Calabi-Yau interference ribs!",
    "    float2 dB = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * dB) - GetBlur1(uv - float2(1.0, 0.0) * dB);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * dB) - GetBlur1(uv - float2(0.0, 1.0) * dB);",
    "    float2 uv_ref = uv - float2(lum(b_dx), lum(b_dy)) * (0.028 + 0.042 * q3);",
    "    float3 crisp = GetPixel(uv_ref);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    float outerMask = 1.0 - smoothstep(0.95, 1.38, p_rad);",
    "    col += (crisp * (1.28 + 0.32 * q2) + bloom * (0.62 + 0.38 * q1)) * outerMask;",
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
