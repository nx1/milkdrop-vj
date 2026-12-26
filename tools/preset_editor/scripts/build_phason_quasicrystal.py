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

parser = argparse.ArgumentParser(
    description="Generate nx1_phason_quasicrystal_v0.milk (de Bruijn pentagrid Penrose quasicrystal with phason flips, pure analytical comp, zero ghosting)."
)
default_dir = os.environ.get("PHASON_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PHASON_OUT_NAME", "nx1_phason_quasicrystal_v0.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# PURE ANALYTICAL comp SHADER (PSVERSION_WARP=0, NEVER reads sampler_main/GetPixel/GetBlur*!)
# -> 100% immune to previous-preset ghosting on load.
header = [
    "MILKDROP_PRESET_VERSION=201",
    "PSVERSION=3",
    "PSVERSION_WARP=0",
    "PSVERSION_COMP=3",
    "[preset00]",
    "fRating=5.000000",
    "fGammaAdj=1.000",
    "fDecay=0.900",
    "b1n=0.000",
    "b1x=1.000",
    "b1ed=0.000",
    "fVideoEchoZoom=1.000",
    "fVideoEchoAlpha=0.000",
    "nVideoEchoOrientation=0",
    "nWaveMode=0",
    "bAdditiveWaves=0",
    "bWaveDots=0",
    "bWaveThick=0",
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
# Domain VII, Idea #20 v0: QUASICRYSTAL PHASON FLIPS (de Bruijn Pentagrid)
#   - Pure analytical comp (PSVERSION_WARP=0, zero sampler_main reads -> zero ghosting)
#   - Zero screen-invariant sin/cos in comp (all hoisted to per_frame -> q1..q30)
#   - Exact 5D -> 2D cut-and-project phason offsets gamma_0..gamma_4 with sum(gamma_k) = 0.5
#     identically at every frame, keeping the tiling strictly inside the valid Penrose subspace.
#   - Graphite, dark slate, and smoked antique bronze over pure #000000 void.
#   - Audio mapping:
#       Low / Kicks (q1, q9)   -> phason slide + impulsive flip-cascade surges
#       Mid / Snares (q2, q10) -> highlights the active 16-beat grid family (w0..w4)
#       High / Hats (q3, q11)  -> crisp amber/silver glints on freshly flipped hexagons
#   - 80-beat cycle (5 x 16 beats): a new grid family takes the lead every 16 beats.
#
# q-register map (exact 30 registers, zero collisions):
#   q1, q2, q3 : Low (sm0), Mid (0.5*(sm1+sm2)), Treble (sm3)
#   q4..q8     : gamma_0..gamma_4 (exact sum = 0.5 identically!)
#   q9         : kick_env
#   q10        : snare_env
#   q11        : hat_env
#   q12        : phason_vel (smoothed |du_perp/dt| in [0..1])
#   q13        : grid_scale (4.2..7.6 golden-ratio breathing)
#   q14, q15   : cos(cam_rot), sin(cam_rot)
#   q16, q17   : pan_x, pan_y
#   q18, q19   : cos(light_ang), sin(light_ang)
#   q20..q24   : smooth leading-family weights w0..w4 (16 beats per family, 80-beat cycle)
#   q25        : t_elap (wall-clock seconds)
#   q26        : beat80 (0..80)
#   q27        : wash_env (restrained dark bronze-slate bar wash, 0.0 in silence)
#   q28        : tilt_amt (0.0..0.28 subtle architectural perspective tilt)
#   q29        : col_shift (0.5 + 0.5 * sin(col_ph))
#   q30        : is_active (0 or 1)
# ---------------------------------------------------------------------------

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
    "has_t = 0; prev_t = 0; t_elap = 0; col_ph = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_fam = -1;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0;",
    "ph_ux = 0.14; ph_uy = 0.08; ph_vel_sm = 0.0; ph_ang = 0.0;",
    "cam_rot = 0.0; pan_x = 0.0; pan_y = 0.0; light_ang = 0.4;",
    "w0 = 1.0; w1 = 0.0; w2 = 0.0; w3 = 0.0; w4 = 0.0;",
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
    # 1. Flat time-domain silence gate (-77.2 dBFS)
    "time_rms = sqrt(reg00 / max(1, reg01));",
    "is_active = above(time_rms, 0.00005);",
    "q30 = is_active;",
    # 2. Calibrated 4-band total RMS + adaptive EMA normalization
    "e0 = sqrt(reg04); e1 = sqrt(reg05); e2 = sqrt(reg06); e3 = sqrt(reg07);",
    "a_ema = min(0.25, dt * 0.45) * is_active;",
    "ema0 = ema0 + a_ema * (max(0.005, e0) - ema0);",
    "ema1 = ema1 + a_ema * (max(0.003, e1) - ema1);",
    "ema2 = ema2 + a_ema * (max(0.002, e2) - ema2);",
    "ema3 = ema3 + a_ema * (max(0.0008, e3) - ema3);",
    "n0 = if(is_active, e0 / max(0.005, ema0), 0.0);",
    "n1 = if(is_active, e1 / max(0.003, ema1), 0.0);",
    "n2 = if(is_active, e2 / max(0.002, ema2), 0.0);",
    "n3 = if(is_active, e3 / max(0.0008, ema3), 0.0);",
    "r0 = max(0.0, min(1.0, (n0 - 0.40) * 0.80));",
    "r1 = max(0.0, min(1.0, (n1 - 0.40) * 0.80));",
    "r2 = max(0.0, min(1.0, (n2 - 0.40) * 0.80));",
    "r3 = max(0.0, min(1.0, (n3 - 0.40) * 0.80));",
    "atk = min(1.0, dt * 32.0); rel = min(1.0, dt * 6.5);",
    "sm0 = sm0 + (r0 - sm0) * if(above(r0, sm0), atk, rel);",
    "sm1 = sm1 + (r1 - sm1) * if(above(r1, sm1), atk, rel);",
    "sm2 = sm2 + (r2 - sm2) * if(above(r2, sm2), atk, rel);",
    "sm3 = sm3 + (r3 - sm3) * if(above(r3, sm3), atk, rel);",
    "q1 = sm0; q2 = 0.5 * (sm1 + sm2); q3 = sm3;",
    # 3. Dedicated Instrument Transients + 80-Beat (5 x 16) Leading-Family Cycle
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat80 = beat_phase - int(beat_phase * 0.0125) * 80.0;",
    "fam_idx = int(beat80 * 0.0625);",
    "new_fam = bnot(equal(fam_idx, prev_fam));",
    "prev_fam = fam_idx;",
    "kick_env = if(is_kick, 1.0, kick_env * exp(-dt * 6.5));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "e12 = 0.5 * (n1 + n2);",
    "snare_flux = max(0.0, e12 - prev_e12);",
    "prev_e12 = e12;",
    "snare_env = if(band(is_active, above(snare_flux, 0.20)), min(1.0, snare_flux * 2.5), snare_env * exp(-dt * 8.0));",
    "snare_env = if(is_active, snare_env, 0.0);",
    "hat_flux = max(0.0, n3 - prev_e3);",
    "prev_e3 = n3;",
    "hat_env = if(band(is_active, above(hat_flux, 0.16)), min(1.0, hat_flux * 3.0), hat_env * exp(-dt * 14.0));",
    "hat_env = if(is_active, hat_env, 0.0);",
    "q9 = kick_env; q10 = snare_env; q11 = hat_env;",
    # Smooth exponential crossfade across the 5 pentagrid families (16 beats each!)
    "af = min(1.0, dt * 3.2);",
    "w0 = w0 + (equal(fam_idx, 0) - w0) * af;",
    "w1 = w1 + (equal(fam_idx, 1) - w1) * af;",
    "w2 = w2 + (equal(fam_idx, 2) - w2) * af;",
    "w3 = w3 + (equal(fam_idx, 3) - w3) * af;",
    "w4 = w4 + (equal(fam_idx, 4) - w4) * af;",
    "q20 = w0; q21 = w1; q22 = w2; q23 = w3; q24 = w4;",
    # Restrained dark bronze-slate handoff wash on 16-beat family switches (0.0 in silence)
    "wash_env = if(band(is_active, new_fam), 1.0, wash_env * exp(-dt * 7.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "q27 = wash_env;",
    # 4. Exact 5D -> 2D Phason Vector (Low/Kicks slide (ph_ux, ph_uy) along smooth spiraling path!)
    #    Projecting onto the 2nd harmonic star e_perp_k = (cos(4*pi*k/5), sin(4*pi*k/5))
    #    guarantees sum_{k=0..4}(gamma_k) = 0.5 identically at every frame!
    "ph_ang = ph_ang + dt * (0.23 + 0.18 * q2);",
    "ph_spd = 0.16 + 0.42 * sm0 + 0.95 * kick_env;",
    "dux = cos(ph_ang) * ph_spd * dt;",
    "duy = sin(ph_ang * 1.13) * ph_spd * dt;",
    "ph_ux = ph_ux + dux;",
    "ph_uy = ph_uy + duy;",
    "inst_vel = min(1.0, ph_spd * 0.72);",
    "ph_vel_sm = ph_vel_sm + (inst_vel - ph_vel_sm) * min(1.0, dt * 8.0);",
    "q12 = ph_vel_sm;",
    "q4 = 0.1 + ph_ux;",
    "q5 = 0.1 - 0.80901699 * ph_ux + 0.58778525 * ph_uy;",
    "q6 = 0.1 + 0.30901699 * ph_ux - 0.95105652 * ph_uy;",
    "q7 = 0.1 + 0.30901699 * ph_ux + 0.95105652 * ph_uy;",
    "q8 = 0.1 - 0.80901699 * ph_ux - 0.58778525 * ph_uy;",
    # 5. Slow camera breathing, rotation, drift, perspective tilt & hoisted trig!
    "ang80 = beat80 * 0.078539816;", # 2*pi / 80
    "cam_rot = cam_rot + dt * (0.045 + 0.035 * q2);",
    "pan_x = pan_x + dt * (0.06 * cos(ang80));",
    "pan_y = pan_y + dt * (0.06 * sin(ang80));",
    "light_ang = light_ang + dt * (0.28 + 0.35 * q2 + 0.25 * snare_env);",
    "col_ph = col_ph + dt * (0.19 + 0.32 * q2);",
    "q13 = 5.6 + 1.55 * sin(ang80) - 0.25 * kick_env;",
    "q14 = cos(cam_rot); q15 = sin(cam_rot);",
    "q16 = pan_x; q17 = pan_y;",
    "q18 = cos(light_ang); q19 = sin(light_ang);",
    "q25 = t_elap; q26 = beat80;",
    "q28 = 0.13 + 0.13 * sin(ang80 * 2.0 + 0.5);",
    "q29 = 0.5 + 0.5 * sin(col_ph);",
]

# ---------------------------------------------------------------------------
# comp: PURE ANALYTICAL DE BRUIJN PENTAGRID QUASICRYSTAL
#   - ZERO sampler_main / GetPixel / GetBlur* reads -> ZERO previous-preset ghosting!
#   - ZERO screen-invariant sin/cos calls!
#   - Pixel-footprint anti-aliasing (aa scaled by perspective depth) -> zero shimmer!
#   - Discrete 5D dual-space tile shading (n_k jumps visibly during phason flips!)
#   - Exact triple-intersection hexagon detection lights freshly flipped clusters!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Subtle architectural perspective tilt + hoisted rotation + golden-ratio zoom",
    "    float pDen = max(0.55, 1.0 + q28 * scr.y * 0.65);",
    "    float invP = 1.0 / pDen;",
    "    float2 sp = scr * invP;",
    "    float2 pr = float2(sp.x * q14 - sp.y * q15, sp.x * q15 + sp.y * q14);",
    "    float2 p = pr * q13 + float2(q16, q17);",
    "    // Analytical pixel footprint in pentagrid coordinates (prevents line shimmer!)",
    "    float aa = max(0.010, q13 * texsize.w * 2.5 * invP);",
    "    // 2. Five de Bruijn pentagrid basis vectors e_k = (cos(2*pi*k/5), sin(2*pi*k/5))",
    "    float s0 = p.x + q4;",
    "    float s1 = p.x *  0.30901699 + p.y *  0.95105652 + q5;",
    "    float s2 = p.x * -0.80901699 + p.y *  0.58778525 + q6;",
    "    float s3 = p.x * -0.80901699 + p.y * -0.58778525 + q7;",
    "    float s4 = p.x *  0.30901699 + p.y * -0.95105652 + q8;",
    "    // Discrete integer strip indices n_k (jump instantaneously on phason flips!)",
    "    float n0 = floor(s0); float n1 = floor(s1); float n2 = floor(s2); float n3 = floor(s3); float n4 = floor(s4);",
    "    // Distance to nearest grid line in each of the 5 families",
    "    float f0 = s0 - n0; float f1 = s1 - n1; float f2 = s2 - n2; float f3 = s3 - n3; float f4 = s4 - n4;",
    "    float d0 = min(f0, 1.0 - f0); float d1 = min(f1, 1.0 - f1); float d2 = min(f2, 1.0 - f2);",
    "    float d3 = min(f3, 1.0 - f3); float d4 = min(f4, 1.0 - f4);",
    "    // 3. Track 3 smallest distances dMin1 <= dMin2 <= dMin3 for intersections & phason-flip hexagons",
    "    float dMin1 = 10.0; float dMin2 = 10.0; float dMin3 = 10.0;",
    "    float dTmp = d0;",
    "    if (dTmp < dMin1) { dMin3 = dMin2; dMin2 = dMin1; dMin1 = dTmp; } else if (dTmp < dMin2) { dMin3 = dMin2; dMin2 = dTmp; } else if (dTmp < dMin3) { dMin3 = dTmp; }",
    "    dTmp = d1;",
    "    if (dTmp < dMin1) { dMin3 = dMin2; dMin2 = dMin1; dMin1 = dTmp; } else if (dTmp < dMin2) { dMin3 = dMin2; dMin2 = dTmp; } else if (dTmp < dMin3) { dMin3 = dTmp; }",
    "    dTmp = d2;",
    "    if (dTmp < dMin1) { dMin3 = dMin2; dMin2 = dMin1; dMin1 = dTmp; } else if (dTmp < dMin2) { dMin3 = dMin2; dMin2 = dTmp; } else if (dTmp < dMin3) { dMin3 = dTmp; }",
    "    dTmp = d3;",
    "    if (dTmp < dMin1) { dMin3 = dMin2; dMin2 = dMin1; dMin1 = dTmp; } else if (dTmp < dMin2) { dMin3 = dMin2; dMin2 = dTmp; } else if (dTmp < dMin3) { dMin3 = dTmp; }",
    "    dTmp = d4;",
    "    if (dTmp < dMin1) { dMin3 = dMin2; dMin2 = dMin1; dMin1 = dTmp; } else if (dTmp < dMin2) { dMin3 = dMin2; dMin2 = dTmp; } else if (dTmp < dMin3) { dMin3 = dTmp; }",
    "    // 4. Dual 5D perpendicular-space tile identity (changes discretely when a tile flips!)",
    "    float2 ep = float2(",
    "        n0 - 0.80901699 * n1 + 0.30901699 * n2 + 0.30901699 * n3 - 0.80901699 * n4,",
    "             0.58778525 * n1 - 0.95105652 * n2 + 0.95105652 * n3 - 0.58778525 * n4",
    "    );",
    "    // Deterministic tile hash from exact 5-tuple strip indices + smooth parity",
    "    float hDot = n0 * 1.13 + n1 * 2.71 + n2 * 4.19 + n3 * 5.87 + n4 * 7.31;",
    "    float tHash = frac(sin(hDot * 12.9898) * 43758.5453);",
    "    float parity = frac((n0 + n1 + n2 + n3 + n4) * 0.5) * 2.0;",
    "    float epLen = length(ep);",
    "    float2 epN = ep / max(0.001, epLen);",
    "    // Brushed graphite / dark-bronze tile facet sheen from hoisted key light (q18, q19)",
    "    float facet = 0.5 + 0.5 * (epN.x * q18 + epN.y * q19);",
    "    float3 graphite = float3(0.036, 0.042, 0.052) + float3(0.088, 0.080, 0.072) * (0.25 + 0.75 * tHash);",
    "    float3 darkBronze = float3(0.185, 0.105, 0.042) * (0.30 + 0.70 * facet);",
    "    float3 slateTeal = float3(0.032, 0.108, 0.125) * (0.35 + 0.65 * parity);",
    "    float3 tileBase = lerp(graphite, lerp(darkBronze, slateTeal, q29 * 0.52), 0.30 + 0.45 * facet);",
    "    // Subtle inner tile bevel shadow right next to every edge",
    "    float bevel = smoothstep(0.0, 0.12, dMin1);",
    "    float3 col = tileBase * (0.24 + 0.96 * bevel) * (0.72 + 0.38 * q1);",
    "    // 5. Anti-aliased per-family pentagrid edges (active 16-beat family glows smoked antique bronze!)",
    "    float eW = aa * 1.40;",
    "    float l0 = 1.0 - smoothstep(0.0, eW, d0);",
    "    float l1 = 1.0 - smoothstep(0.0, eW, d1);",
    "    float l2 = 1.0 - smoothstep(0.0, eW, d2);",
    "    float l3 = 1.0 - smoothstep(0.0, eW, d3);",
    "    float l4 = 1.0 - smoothstep(0.0, eW, d4);",
    "    float edgeAny = max(max(l0, l1), max(max(l2, l3), l4));",
    "    float leadEdge = l0 * q20 + l1 * q21 + l2 * q22 + l3 * q23 + l4 * q24;",
    "    float leadGlow = exp(-d0 * 12.0) * q20 + exp(-d1 * 12.0) * q21 + exp(-d2 * 12.0) * q22 + exp(-d3 * 12.0) * q23 + exp(-d4 * 12.0) * q24;",
    "    // Base machined graphite seams",
    "    col += float3(0.16, 0.18, 0.21) * edgeAny * (0.50 + 0.30 * q1);",
    "    // Active 16-beat grid family in warm smoked bronze / burnished copper (Mid + Snare!)",
    "    float3 bronzeHi = lerp(float3(0.76, 0.42, 0.14), float3(0.90, 0.56, 0.20), q10);",
    "    col += bronzeHi * leadEdge * (0.62 + 0.65 * q2 + 0.48 * q10);",
    "    col += float3(0.42, 0.20, 0.06) * leadGlow * (0.14 + 0.35 * q2 + 0.25 * q10);",
    "    // 6. EXACT PHASON-FLIP CASCADE HIGHLIGHTING (triple grid-line coincidences!)",
    "    //    Whenever 3 grid lines cross near one point (dMin3 -> 0), that exact local hexagon",
    "    //    of 3 Penrose rhombs is undergoing a phason flip.",
    "    float hexZone = exp(-dMin3 * 11.0) * exp(-dMin2 * 7.0);",
    "    float flipEdge = (1.0 - smoothstep(0.0, aa * 2.0, dMin1)) * exp(-dMin2 * 9.0);",
    "    float flipTile = hexZone * (0.30 + 0.70 * tHash) * (0.45 + 0.85 * q12 + 0.75 * q9);",
    "    float3 flipWarm = lerp(float3(0.80, 0.36, 0.10), float3(0.92, 0.64, 0.28), q11);",
    "    col += flipWarm * flipTile * (0.55 + 0.70 * q12 + 0.48 * q9);",
    "    // Crisp silver-amber glints on freshly crossed vertices (Hi-Hats q11 + kicks q9!)",
    "    float nodeSpark = exp(-dMin2 * 24.0) * exp(-dMin1 * 24.0);",
    "    float tripleSpark = exp(-dMin3 * 22.0) * nodeSpark;",
    "    col += float3(0.58, 0.54, 0.46) * nodeSpark * (0.18 + 0.50 * q11 + 0.24 * q3);",
    "    col += float3(0.88, 0.56, 0.22) * (tripleSpark * (0.48 + 0.85 * q11 + 0.60 * q9) + flipEdge * (0.16 + 0.40 * q11));",
    "    // 7. Restrained dark bronze-slate bar wash on 16-beat family switches (0.0 in silence)",
    "    col += float3(0.065, 0.038, 0.020) * q27;",
    "    // 8. Pure #000000 void framing vignette + saturation-preserving filmic rolloff (zero white/pink blowout)",
    "    float r2 = dot(scr, scr);",
    "    float vig = 1.0 - smoothstep(0.65, 2.85, r2);",
    "    float3 cV = max(float3(0.0, 0.0, 0.0), col * vig);",
    "    ret = cV / (1.0 + cV * 0.92) * 0.96;",
    "}",
]

parts = []
parts.extend(header)
parts.extend(wave2_cfg)
parts.extend(emit_block("wave_2_per_frame", wave2_pf))
parts.extend(emit_block("wave_2_per_point", wave2_pts))
parts.extend(wave3_cfg)
parts.extend(emit_block("wave_3_per_frame", wave3_pf))
parts.extend(emit_block("wave_3_per_point", wave3_pts))
parts.extend(emit_block("per_frame_init_", pfi))
parts.extend(emit_block("per_frame_", pf))
parts.extend(emit_block("comp_", comp, backtick=True))

out_dir = pathlib.Path(args.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / args.out_name
out_path.write_text("\n".join(parts) + "\n", encoding="utf-8")
print(f"Wrote {out_path} ({len(parts)} lines)")
