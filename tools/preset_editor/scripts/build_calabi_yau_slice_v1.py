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

parser = argparse.ArgumentParser(description="Generate nx1_calabi_yau_slice_v1.milk (Smoked-Gold & Obsidian String-Theory Cathedral).")
default_dir = os.environ.get("CALABI_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("CALABI_OUT_NAME", "nx1_calabi_yau_slice_v1.milk")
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
# Wave 0: 16 Lush Calabi-Yau u-Interference Ribs on z1^n + z2^n = 1 (512 pts)
#   Deep verdigris-teal -> bioluminescent sea-emerald shaded by hidden 4th-dim W4!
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
    "wavecode_0_g=0.720",
    "wavecode_0_b=0.660",
    "wavecode_0_a=0.860",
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
    "u_p = (s_u - 0.5) * (2.15 + 0.38 * q2);",
    "v_p = 0.20 + 1.15 * (0.5 + 0.5 * sin(q15 * 0.48 + rib * 0.65));",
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
    "persp = 3.4 / max(1.05, 3.4 - z2 * sc);",
    "sx_p = x1 * sc * persp; sy_p = y2 * sc * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Rich abyssal verdigris-teal -> luminous sea-emerald (saturated glass, never white blowout!)
    "w_s = 0.5 + 0.5 * max(-1.0, min(1.0, W4 * 0.78));",
    "r = min(0.95, max(0.0, 0.04 + 0.14 * w_s + 0.10 * q1));",
    "g = min(0.98, max(0.0, 0.44 + 0.44 * w_s + 0.10 * q2));",
    "b = min(0.96, max(0.0, 0.40 + 0.34 * w_s));",
    "vis = band(above(seg, 0), below(seg, 31));",
    "end_f = sin(s_u * 3.14159265);",
    "a = min(0.76, max(0.0, vis * end_f * q10 * (0.28 + 0.36 * w_s + 0.22 * q2)));",
]

# ---------------------------------------------------------------------------
# Wave 1: 16 Orthogonal Molten-Gold / Burnished-Bronze Branch-Cut Ribs (512 pts)
#   Treble (q4) ignites golden branch-cut lightning along the Riemann sheet seams!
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
    "wavecode_1_r=0.920",
    "wavecode_1_g=0.580",
    "wavecode_1_b=0.160",
    "wavecode_1_a=0.840",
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
    "u_p = 0.90 * sin(q15 * 0.38 + rib * 0.92);",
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
    "persp = 3.4 / max(1.05, 3.4 - z2 * sc);",
    "sx_p = x1 * sc * persp; sy_p = y2 * sc * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Molten antique gold & burnished copper-amber with Treble branch-cut flares
    "w_s = 0.5 + 0.5 * max(-1.0, min(1.0, W4 * 0.78));",
    "cut_g = exp(-pow((s_v - 0.5) * 3.8, 2.0)) * (0.22 + 0.78 * q4);",
    "r = min(0.98, max(0.0, 0.62 + 0.30 * w_s + 0.14 * cut_g));",
    "g = min(0.95, max(0.0, 0.30 + 0.34 * w_s + 0.24 * cut_g));",
    "b = min(0.85, max(0.0, 0.06 + 0.14 * w_s + 0.18 * cut_g));",
    "vis = band(above(seg, 0), below(seg, 31));",
    "a = min(0.76, max(0.0, vis * q10 * (0.24 + 0.34 * w_s + 0.34 * q4 + 0.16 * q3)));",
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
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 7.5));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    # 4. Restrained DARK smoked-teal & antique-bronze washes (<= 0.10 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.0));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. Calabi-Yau degree n = 3 -> 4 -> 5 -> 6 across 64 beats with smooth 1.4-beat fade through dark obsidian
    "b_in = beat64 - bar16 * 16.0;",
    "fade_in  = min(1.0, b_in / 1.4);",
    "fade_out = min(1.0, (16.0 - b_in) / 1.4);",
    "f_env = min(fade_in, fade_out);",
    "q10 = f_env * f_env * (3.0 - 2.0 * f_env);",
    "q6 = 3.0 + bar16;",
    # 6. Low rotates hidden complex phase alpha + Mid drives rib breathing & 3D orbit
    "alp_4d = alp_4d + dt * (0.30 + 0.95 * sm0 + 0.58 * kick_env);",
    "cam_y = cam_y + dt * (0.22 + 0.38 * sm1);",
    "cam_p = 0.55 + 0.42 * sin(beat64 * 0.09817477);",
    "rib_t = rib_t + dt * (0.48 + 0.88 * sm2);",
    "q11 = t_elap; q12 = beat64; q15 = rib_t;",
    "q13 = cos(alp_4d); q14 = sin(alp_4d);",
    "q16 = 0.66 * (1.0 + 0.14 * sm0 + 0.06 * kick_env);",
    "q17 = cos(cam_y); q18 = sin(cam_y);",
    "q19 = cos(cam_p); q20 = sin(cam_p);",
]

# warp: n-fold symmetric liquid-glass swirl + 4-tap GetPixel micro-diffusion (ZERO b1n fog!)
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float ang = atan2(ctr.y, ctr.x);",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    float sym = sin(ang * q6 + q15 * 0.6);",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.5 + float2(q11 * 0.03, -q11 * 0.025)).xy - 0.5;",
    "    float2 duv = -tdir * (0.0014 + 0.0024 * q3) * smoothstep(0.03, 0.38, r) - rdir * (0.0012 * sym * (0.4 + q1)) + n2 * (0.0007 + 0.0015 * q2);",
    "    float2 u1 = uv + duv;",
    "    float2 px1 = texsize.zw * 1.45;",
    "    float3 p0 = GetPixel(u1);",
    "    float3 p4 = 0.25 * (GetPixel(u1 + float2(px1.x, px1.y)) + GetPixel(u1 + float2(-px1.x, px1.y)) + GetPixel(u1 + float2(px1.x, -px1.y)) + GetPixel(u1 + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.42);",
    "    float dec = 0.84 + 0.06 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.2 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: CALABI-YAU ALCHEMY — Full-Screen Smoked-Gold, Obsidian & Abyssal Emerald Cathedral!
#   1. Full-screen edge-to-edge complex rational modular surface w(z) = (z^n - e^ia) / (z^n + e^-ia)
#      domain-warped with smooth 3D curl noise (sampler_noisevol_hq), rendering:
#        - carved dark-obsidian & smoked-amber holomorphic streamlines
#        - antique molten-gold equipotential contours (log|w|)
#        - n orbiting singular branch-point vortex lenses pulsing on Low kicks
#        - 3D glass normal relief catching grazing candlelight
#   2. Double-offset prismatic smoked-glass refraction of the 3D Calabi-Yau chandelier!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. FULL-SCREEN COMPLEX RATIONAL CALABI-YAU MODULAR LANDSCAPE w(z) = (z^n - e^ia) / (z^n + e^-ia)",
    "    //    Smooth 3D curl-noise domain warp gives living smoked-glass breathing across the whole 16:9 frame!",
    "    float3 nW = tex3D(sampler_noisevol_hq, float3(p * 0.30 + float2(q15 * 0.02, -q15 * 0.015), q11 * 0.018)).xyz - 0.5;",
    "    float2 pw = p + nW.xy * (0.14 + 0.20 * q2 + 0.14 * q3);",
    "    float nD = q6;",
    "    float rZ = max(0.04, length(pw) * 0.92);",
    "    float aZ = atan2(pw.y, pw.x) + q12 * 0.049087;",
    "    float rn = pow(min(2.6, rZ), nD);",
    "    float cna = cos(nD * aZ); float sna = sin(nD * aZ);",
    "    // Numerator z^n - e^(i*alpha) (zeros = n singular branch points!) & Denominator z^n + e^(-i*alpha) (poles!)",
    "    float2 numC = float2(rn * cna - q13, rn * sna - q14);",
    "    float2 denC = float2(rn * cna + q13, rn * sna + q14);",
    "    float dDen = max(0.08, dot(denC, denC));",
    "    float2 wC = float2(numC.x * denC.x + numC.y * denC.y, numC.y * denC.x - numC.x * denC.y) / dDen;",
    "    float wMod = length(wC) + 0.002;",
    "    float wLog = log(wMod);",
    "    float wArg = atan2(wC.y, wC.x);",
    "    // Equipotential smoked-glass contours (log|w|) & orthogonal holomorphic streamlines (arg(w))",
    "    float eqFreq = 3.2 + 1.6 * q2;",
    "    float eqLine = pow(0.5 + 0.5 * cos(wLog * eqFreq - q15 * 0.65), 14.0);",
    "    float strLine = pow(0.5 + 0.5 * cos(wArg * 3.0 + q15 * 0.45), 16.0);",
    "    // Deep smoked-glass interference folds (thresholded to preserve rich #000000 obsidian cavities!)",
    "    float glassFold = pow(smoothstep(0.42, 0.92, 0.5 + 0.5 * sin(wLog * 2.2 - wArg + nW.z * 2.5)), 2.2);",
    "    // n orbiting singular branch-point vortex lenses (where z^n = e^(i*alpha))",
    "    float numMod = length(numC);",
    "    float singCore = exp(-numMod * 4.2);",
    "    float singRing = exp(-pow((numMod - 0.34) * 14.0, 2.0));",
    "    // Soft atmospheric widescreen depth fade (full-screen edge-to-edge, zero circular cut-off!)",
    "    float vig = 1.0 - 0.38 * smoothstep(1.05, 2.05, p_rad);",
    "    float envM = q10 * vig;",
    "    float3 col = float3(0.0, 0.0, 0.0);",
    "    // Smoked abyssal-teal glass folds & obsidian shadow cavities",
    "    float3 foldTint = lerp(float3(0.014, 0.088, 0.092), float3(0.095, 0.052, 0.014), smoothstep(-0.3, 0.4, nW.z));",
    "    col += foldTint * glassFold * envM * (0.48 + 0.48 * q2 + 0.32 * q1);",
    "    // Antique molten-gold equipotential ribs & verdigris holomorphic streamlines",
    "    col += float3(0.62, 0.38, 0.10) * eqLine * envM * (0.24 + 0.38 * q1 + 0.25 * q24);",
    "    col += float3(0.06, 0.38, 0.36) * strLine * envM * (0.22 + 0.42 * q4);",
    "    // Orbiting golden-amber branch-point singularity lenses",
    "    col += (float3(0.76, 0.44, 0.12) * singCore + float3(0.10, 0.54, 0.48) * singRing) * envM * (0.28 + 0.42 * q1 + 0.32 * q24);",
    "    // 2. Restrained DARK smoked-teal & burnt-bronze atmospheric wash (<= 0.10 luma, 0.0 in silence)",
    "    float3 wCol0 = float3(0.008, 0.062, 0.066);",
    "    float3 wCol1 = float3(0.070, 0.038, 0.010);",
    "    float3 wCol2 = float3(0.018, 0.046, 0.058);",
    "    float3 wCol3 = float3(0.052, 0.028, 0.012);",
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    col += washCol * q25 * (0.45 + 0.55 * vig);",
    "    // 3. Double-Offset Prismatic Smoked-Glass Refraction of the 3D Calabi-Yau Chandelier!",
    "    float2 dB = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * dB) - GetBlur1(uv - float2(1.0, 0.0) * dB);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * dB) - GetBlur1(uv - float2(0.0, 1.0) * dB);",
    "    float2 gradB = float2(lum(b_dx), lum(b_dy));",
    "    float2 uv_ref = uv - gradB * (0.032 + 0.048 * q3);",
    "    float2 disp = gradB * (0.012 + 0.020 * q4);",
    "    float3 crisp = float3(GetPixel(uv_ref + disp).r, GetPixel(uv_ref).g, GetPixel(uv_ref - disp).b);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    col += crisp * (1.16 + 0.30 * q2) + bloom * (0.56 + 0.36 * q1);",
    "    col = max(float3(0.0, 0.0, 0.0), col - (1.8 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.28);",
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
