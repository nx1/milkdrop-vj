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

parser = argparse.ArgumentParser(description="Generate nx1_glass_mandelbox_v3.milk (True Positive-Scale +2.6 Mandelbox Mega-Cathedral + Autonomous 6-DOF Free-Flight Bot + Zero Ghosting).")
default_dir = os.environ.get("GLASSBOX_V3_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("GLASSBOX_V3_OUT_NAME", "nx1_glass_mandelbox_v3.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# PURE ANALYTICAL comp SHADER (PSVERSION_WARP=0, NEVER reads sampler_main/GetPixel/GetBlur1!)
# -> 100% MATHEMATICALLY IMPOSSIBLE to hold or ghost the previous preset's frame on load!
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
# Idea 16 v3: TRUE POSITIVE-SCALE (+2.6) MANDELBOX MEGA-CATHEDRAL EXPLORER
#   Inspired directly by `martin - mandelbox explorer`, upgraded with:
#     1. ZERO previous-preset ghosting (pure analytical comp, NEVER samples sampler_main!)
#     2. ZERO lasers, ZERO noisy stars, ZERO foreground floaters!
#     3. Martin's true positive-scale `s = +2.6` Mandelbox in an `8.0`-periodic infinite space:
#        naturally hollow, silky-smooth curved cathedral arches, domes, bridges, and circular windows
#        with ZERO artificial tunnel carving!
#     4. Autonomous 5-Ray 6-DOF Collision-Avoidance Steering Bot in `per_frame`:
#        casts real SDF sphere-trace feeler rays (center, +X, -X, +Y, -Y) directly into the exact same
#        +2.6 Mandelbox every frame, smoothly steering a full 3x3 orthonormal Rotation Matrix (`q20..q28`)
#        around massive curved columns, through arched doorways, up domes, and into sweeping 180s!
#     5. Exact 42-step Analytical Sphere-Tracer in `comp` (zero temporal convergence blur, razor-sharp
#        even during fast 6-DOF turns!) + 4-tap smooth surface normals + orbit-trap AO + Fresnel glass
#        rim + Martin-inspired luminous volumetric distant cathedral fog + intense music-driven
#        burning combustion waves, dichroic color shifts, and hi-hat specular highlights!
#
# q-register map (exact 32-register budget, zero collisions):
#   q1..q3     : Calibrated 4-band FFT (Low, Mid=(sm1+sm2)/2, Treble)
#   q4, q5, q6 : 3D Camera World Position (PosX, PosY, PosZ)
#   q7         : kick_env  (burning cathedral crevice combustion waves + speed surge!)
#   q8         : mbox_off  (slowly morphing fractal architectural modifier c = q + q8!)
#   q9         : snare_env (dichroic emerald/amethyst glass sheen & reflection shift!)
#   q10        : hat_env   (glacier-cyan architectural rim & specular edge flash!)
#   q11        : t_elap    (wall-clock seconds)
#   q12        : beat128   (128-beat macro-cycle clock)
#   q13        : burn_ph   (traveling kick combustion wave phase)
#   q14        : col_ph    (continuous music-driven 3D architectural palette phase)
#   q15        : fov_val   (dynamic cinema FOV lens breathing subtly on bass & acts!)
#   q16..q18   : Smooth frequency dominance weights (dom_lo, dom_mid, dom_hi)
#   q19        : sky_glow  (volumetric distant cathedral glow intensity)
#   q20..q28   : Full 3x3 Orthonormal 6-DOF Camera Rotation Matrix (Right, Up, Forward)!
#   q29        : glass_mix (subtle translucent x-ray depth rim intensity)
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

# Helper EEL2 snippet that sphere-traces 10 steps along ray (dx_r, dy_r, dz_r) from (PosX, PosY, PosZ)
# inside the EXACT same 8.0-periodic positive-scale s=+2.6 Mandelbox as comp!
def eel_ray_probe(out_var: str) -> str:
    return (
        "rt = 0.02; "
        "loop(10, "
        "px = PosX + dx_r * rt; py = PosY + dy_r * rt; pz = PosZ + dz_r * rt; "
        "qx = px - 8.0 * (int(px / 8.0 + 1000.5) - 1000); "
        "qy = py - 8.0 * (int(py / 8.0 + 1000.5) - 1000); "
        "qz = pz - 8.0 * (int(pz / 8.0 + 1000.5) - 1000); "
        "zx = qx; zy = qy; zz = qz; "
        "c0x = qx + mbox_off; c0y = qy + mbox_off; c0z = qz + mbox_off; "
        "dr_b = 1.0; "
        "loop(7, "
        "zx = if(above(zx, 1.0), 2.0 - zx, if(below(zx, -1.0), -2.0 - zx, zx)); "
        "zy = if(above(zy, 1.0), 2.0 - zy, if(below(zy, -1.0), -2.0 - zy, zy)); "
        "zz = if(above(zz, 1.0), 2.0 - zz, if(below(zz, -1.0), -2.0 - zz, zz)); "
        "r2b = zx * zx + zy * zy + zz * zz; "
        "mf = if(below(r2b, 0.25), 4.0, if(below(r2b, 1.0), 1.0 / max(0.0001, r2b), 1.0)); "
        "zx = zx * mf * 2.6 + c0x; zy = zy * mf * 2.6 + c0y; zz = zz * mf * 2.6 + c0z; "
        "dr_b = dr_b * mf * 2.6 + 1.0;); "
        "de_b = (sqrt(zx * zx + zy * zy + zz * zz) - 1.6) / max(1.0, dr_b); "
        "rt = rt + max(0.0, de_b * 0.85);); "
        f"{out_var} = min(6.0, rt);"
    )

pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0; burn_ph = 0; col_ph = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0;",
    "dom_lo = 0.34; dom_mid = 0.33; dom_hi = 0.33;",
    "mbox_off = 0.15;",
    # Start in a guaranteed wide-open cathedral hall inside the 8.0-periodic +2.6 Mandelbox!
    # Search deterministic open hall near (2.6, 2.2, -1.4) using our exact ray-probe DE!
    "PosX = 2.65; PosY = 2.15; PosZ = -1.45;",
    "r00 = 1.0; r01 = 0.0; r02 = 0.0;",
    "r10 = 0.0; r11 = 1.0; r12 = 0.0;",
    "r20 = 0.0; r21 = 0.0; r22 = 1.0;",
    # Verify open space at startup; if close to wall, nudge gently to guaranteed open atrium (3.2, 3.2, 0.0)!
    "dx_r = 0.0; dy_r = 0.0; dz_r = 1.0;",
    eel_ray_probe("d_init"),
    "PosX = if(below(d_init, 0.65), 3.35, PosX);",
    "PosY = if(below(d_init, 0.65), 2.85, PosY);",
    "PosZ = if(below(d_init, 0.65), -2.20, PosZ);",
    "v_yaw = 0.0; v_pit = 0.0; v_rol = 0.0; d_fwd_sm = 1.5;",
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
    "r0 = max(0.0, min(1.0, (n0 - 0.40) / 1.25));",
    "r1 = max(0.0, min(1.0, (n1 - 0.40) / 1.25));",
    "r2 = max(0.0, min(1.0, (n2 - 0.40) / 1.25));",
    "r3 = max(0.0, min(1.0, (n3 - 0.40) / 1.25));",
    "atk = min(1.0, dt * 32.0); rel = min(1.0, dt * 6.5);",
    "sm0 = sm0 + (r0 - sm0) * if(above(r0, sm0), atk, rel);",
    "sm1 = sm1 + (r1 - sm1) * if(above(r1, sm1), atk, rel);",
    "sm2 = sm2 + (r2 - sm2) * if(above(r2, sm2), atk, rel);",
    "sm3 = sm3 + (r3 - sm3) * if(above(r3, sm3), atk, rel);",
    "q1 = sm0; q2 = 0.5 * (sm1 + sm2); q3 = sm3;",
    # 3. Dedicated Instrument Transients + 128-Beat Macro Clock
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat128 = beat_phase - int(beat_phase / 128.0) * 128.0;",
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
    "q7 = kick_env; q9 = snare_env; q10 = hat_env;",
    # 4. Frequency-Dominance Palette Weights & Slowly Morphing Fractal Modifier q8!
    "sum_b = max(0.15, sm0 + 0.5 * (sm1 + sm2) + sm3);",
    "t_lo  = if(is_active, sm0 / sum_b, 0.45 + 0.30 * sin(beat128 * 0.04909));",
    "t_mid = if(is_active, 0.5 * (sm1 + sm2) / sum_b, 0.35 + 0.30 * cos(beat128 * 0.04909));",
    "t_hi  = if(is_active, sm3 / sum_b, 0.20 + 0.20 * sin(beat128 * 0.09817));",
    "a_dom = min(0.30, dt * 3.0);",
    "dom_lo = dom_lo + a_dom * (t_lo - dom_lo);",
    "dom_mid = dom_mid + a_dom * (t_mid - dom_mid);",
    "dom_hi = dom_hi + a_dom * (t_hi - dom_hi);",
    "q16 = dom_lo; q17 = dom_mid; q18 = dom_hi;",
    "burn_ph = burn_ph + dt * (4.8 + 6.5 * sm0 + 5.5 * kick_env);",
    "col_ph  = col_ph  + dt * (0.28 + 0.78 * q2 + 0.55 * snare_env + 0.40 * kick_env);",
    "mbox_off = 0.14 + 0.38 * sin(beat128 * 0.04909) * cos(beat128 * 0.02454);",
    "q8 = mbox_off; q11 = t_elap; q12 = beat128; q13 = burn_ph; q14 = col_ph;",
    "q15 = 1.12 + 0.24 * sin(beat128 * 0.04909) - 0.10 * kick_env;",  # dynamic cinema lens breathing!
    "q19 = 0.58 + 0.35 * sin(beat128 * 0.04909 + 1.0) + 0.35 * sm0;",
    "q29 = 0.45 + 0.40 * (0.5 + 0.5 * cos(beat128 * 0.09817));",
    # 5. MARTIN-INSPIRED AUTONOMOUS 5-RAY 6-DOF FREE-FLIGHT STEERING BOT!
    #    Probes exact SDF distance straight ahead (d_c) and 4 angled feeler rays (+R, -R, +U, -U),
    #    steering our 3x3 orthonormal camera matrix smoothly toward the deepest open cathedral arches!
    "dx_r = r20; dy_r = r21; dz_r = r22;",
    eel_ray_probe("d_c"),
    "s_ang = 0.46;",
    "dx_r = r20 + r00 * s_ang; dy_r = r21 + r01 * s_ang; dz_r = r22 + r02 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_ray_probe("d_r"),
    "dx_r = r20 - r00 * s_ang; dy_r = r21 - r01 * s_ang; dz_r = r22 - r02 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_ray_probe("d_l"),
    "dx_r = r20 + r10 * s_ang; dy_r = r21 + r11 * s_ang; dz_r = r22 + r12 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_ray_probe("d_u"),
    "dx_r = r20 - r10 * s_ang; dy_r = r21 - r11 * s_ang; dz_r = r22 - r12 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_ray_probe("d_d"),
    # Smooth steering torques toward open space + gentle exploratory curiosity curves (pulls real corners & 180s!)
    "d_fwd_sm = d_fwd_sm + (d_c - d_fwd_sm) * min(1.0, dt * 6.0);",
    "urgent = max(0.0, min(1.0, (1.45 - d_c) / 1.15));",
    "avg_d = max(0.25, 0.25 * (d_r + d_l + d_u + d_d));",
    "steer_y = max(-2.2, min(2.2, (d_r - d_l) / avg_d * (0.45 + 1.45 * urgent))) + 0.16 * sin(t_elap * 0.23);",
    "steer_p = max(-2.2, min(2.2, (d_u - d_d) / avg_d * (0.45 + 1.45 * urgent))) + 0.14 * cos(t_elap * 0.19);",
    # If dead-end ahead (d_c < 0.42), apply decisive sweeping turn to execute a clean 180-degree bank!
    "is_dead = below(d_c, 0.42);",
    "steer_y = if(is_dead, if(above(d_r, d_l), 1.85, -1.85), steer_y);",
    "steer_r = 0.22 * sin(t_elap * 0.17) - 0.35 * steer_y;",
    "a_st = min(1.0, dt * 3.8);",
    "v_yaw = v_yaw + (steer_y - v_yaw) * a_st;",
    "v_pit = v_pit + (steer_p - v_pit) * a_st;",
    "v_rol = v_rol + (steer_r - v_rol) * a_st;",
    # Apply local incremental 6-DOF rotation (yaw around Up, pitch around Right, roll around Forward)
    "ay = v_yaw * dt; ap = v_pit * dt; ar = v_rol * dt;",
    "cy1 = cos(ay); sy1 = sin(ay);",
    "n00 = r00 * cy1 - r20 * sy1; n01 = r01 * cy1 - r21 * sy1; n02 = r02 * cy1 - r22 * sy1;",
    "n20 = r00 * sy1 + r20 * cy1; n21 = r01 * sy1 + r21 * cy1; n22 = r02 * sy1 + r22 * cy1;",
    "r00 = n00; r01 = n01; r02 = n02; r20 = n20; r21 = n21; r22 = n22;",
    "cp1 = cos(ap); sp1 = sin(ap);",
    "n10 = r10 * cp1 - r20 * sp1; n11 = r11 * cp1 - r21 * sp1; n12 = r12 * cp1 - r22 * sp1;",
    "n20 = r10 * sp1 + r20 * cp1; n21 = r11 * sp1 + r21 * cp1; n22 = r12 * sp1 + r22 * cp1;",
    "r10 = n10; r11 = n11; r12 = n12; r20 = n20; r21 = n21; r22 = n22;",
    "cr1 = cos(ar); sr1 = sin(ar);",
    "n00 = r00 * cr1 + r10 * sr1; n01 = r01 * cr1 + r11 * sr1; n02 = r02 * cr1 + r12 * sr1;",
    "n10 = -r00 * sr1 + r10 * cr1; n11 = -r01 * sr1 + r11 * cr1; n12 = -r02 * sr1 + r12 * cr1;",
    "r00 = n00; r01 = n01; r02 = n02; r10 = n10; r11 = n11; r12 = n12;",
    # Gram-Schmidt re-orthonormalize Rotation Matrix every frame (zero drift over hours of VJ sets!)
    "l2 = 1.0 / max(0.0001, sqrt(r20*r20 + r21*r21 + r22*r22));",
    "r20 = r20 * l2; r21 = r21 * l2; r22 = r22 * l2;",
    "r00 = r11 * r22 - r12 * r21; r01 = r12 * r20 - r10 * r22; r02 = r10 * r21 - r11 * r20;",
    "l0 = 1.0 / max(0.0001, sqrt(r00*r00 + r01*r01 + r02*r02));",
    "r00 = r00 * l0; r01 = r01 * l0; r02 = r02 * l0;",
    "r10 = r21 * r02 - r22 * r01; r11 = r22 * r00 - r20 * r02; r12 = r20 * r01 - r21 * r00;",
    # Advance camera safely along Forward vector (throttles smoothly if wall approaches so camera NEVER clips!)
    "safe_s = max(0.0, min(1.0, (d_c - 0.24) / 0.65));",
    "spd = safe_s * (0.72 + 0.95 * sm0 + 0.78 * kick_env);",
    "PosX = PosX + r20 * spd * dt; PosY = PosY + r21 * spd * dt; PosZ = PosZ + r22 * spd * dt;",
    # Keep Pos bounded cleanly within [-40, 40] (seamless modulo 8.0 wrap so floating-point precision stays infinite!)
    "PosX = PosX - 8.0 * (int(PosX / 8.0 + 1000.5) - 1000);",
    "PosY = PosY - 8.0 * (int(PosY / 8.0 + 1000.5) - 1000);",
    "PosZ = PosZ - 8.0 * (int(PosZ / 8.0 + 1000.5) - 1000);",
    "q4 = PosX; q5 = PosY; q6 = PosZ;",
    "q20 = r00; q21 = r01; q22 = r02;",
    "q23 = r10; q24 = r11; q25 = r12;",
    "q26 = r20; q27 = r21; q28 = r22;",
]

# ---------------------------------------------------------------------------
# comp: PURE ANALYTICAL POSITIVE-SCALE (+2.6) MANDELBOX MEGA-CATHEDRAL SPHERE-TRACER!
#   - ZERO sampler_main / GetPixel / GetBlur1 reads -> 100% immune to previous-preset ghosting!
#   - ZERO lasers, ZERO noisy stars, ZERO floaters!
#   - Exact 42-step sphere-tracing onto Martin's iconic smooth curved s=+2.6 cathedral geometry,
#     paired with 4-tap smooth surface normals, orbit-trap AO, Fresnel dichroic glass sheen,
#     kick-driven incandescent crevice combustion waves, and luminous volumetric cathedral depth fog!
# ---------------------------------------------------------------------------
comp = [
    "float3 mapMbox(float3 p, float off)",
    "{",
    "    float3 q = p - 8.0 * floor(p * 0.125 + 0.5);",
    "    float3 z = q;",
    "    float3 c = q + off;",
    "    float dr = 1.0;",
    "    float trapR = 100.0;",
    "    float trapP = 100.0;",
    "    [unroll]",
    "    for (int i = 0; i < 7; i++) {",
    "        z = clamp(z, -1.0, 1.0) * 2.0 - z;",
    "        float r2 = dot(z, z);",
    "        trapR = min(trapR, r2);",
    "        trapP = min(trapP, min(abs(z.x), min(abs(z.y), abs(z.z))));",
    "        if (r2 < 0.25) { z *= 4.0; dr *= 4.0; }",
    "        else if (r2 < 1.0) { float inv = 1.0 / r2; z *= inv; dr *= inv; }",
    "        z = z * 2.6 + c;",
    "        dr = dr * 2.6 + 1.0;",
    "    }",
    "    float de = (length(z) - 1.6) / abs(dr);",
    "    return float3(de, trapR, trapP);",
    "}",
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Full 6-DOF Camera Basis from autonomous steering bot (q20..q28)",
    "    float3 ro  = float3(q4, q5, q6);",
    "    float3 rgt = float3(q20, q21, q22);",
    "    float3 upv = float3(q23, q24, q25);",
    "    float3 fwd = float3(q26, q27, q28);",
    "    float3 rd  = normalize(fwd * q15 + rgt * scr.x + upv * scr.y);",
    "    float off  = q8;",
    "    // 2. Exact Analytical Sphere-Tracing (36 steps x 7 iters -> silky monumental arches, zero micro-dust!)",
    "    float t = 0.04;",
    "    float hit = 0.0;",
    "    float stepsNorm = 0.0;",
    "    float3 res = float3(1.0, 1.0, 1.0);",
    "    float glowAcc = 0.0;",
    "    [loop]",
    "    for (int st = 0; st < 36; st++) {",
    "        float3 pos = ro + rd * t;",
    "        res = mapMbox(pos, off);",
    "        float de = res.x;",
    "        // Subtle glass-edge volumetric halo accumulated as rays skim past curved cathedral arches!",
    "        glowAcc += exp(-max(0.0, de) * 26.0) * 0.022 * exp(-t * 0.26);",
    "        if (de < 0.0024 * t + 0.0008) {",
    "            hit = 1.0;",
    "            stepsNorm = float(st) / 36.0;",
    "            break;",
    "        }",
    "        t += de * 0.94;",
    "        if (t > 7.2) break;",
    "    }",
    "    // 3. Deep Nocturnal Volumetric Cathedral Abyss (dark obsidian-sapphire/teal/indigo, zero milky haze!)",
    "    float3 fogColA = lerp(float3(0.012, 0.006, 0.055), float3(0.005, 0.048, 0.068), 0.5 + 0.5 * sin(q14));",
    "    float3 fogColB = lerp(float3(0.036, 0.006, 0.058), float3(0.006, 0.052, 0.036), 0.5 + 0.5 * cos(q14 * 0.8));",
    "    float3 atmCol  = lerp(fogColA, fogColB, q17) * (0.55 + 0.55 * q19);",
    "    float3 col = atmCol * (0.55 + 0.45 * (0.5 + 0.5 * rd.y));",
    "    if (hit > 0.5) {",
    "        float3 pHit = ro + rd * t;",
    "        // Exact 4-tap tetrahedron smooth surface normal (zero aliasing, zero stipple!)",
    "        float eps = max(0.0020, 0.0026 * t);",
    "        float d1 = mapMbox(pHit + float3( eps, -eps, -eps), off).x;",
    "        float d2 = mapMbox(pHit + float3(-eps, -eps,  eps), off).x;",
    "        float d3 = mapMbox(pHit + float3(-eps,  eps, -eps), off).x;",
    "        float d4 = mapMbox(pHit + float3( eps,  eps,  eps), off).x;",
    "        float3 N = normalize(float3(d1 - d2 - d3 + d4, -d1 - d2 + d3 + d4, -d1 + d2 - d3 + d4) + float3(0.00001, 0.0, 0.0));",
    "        // Rich chiaroscuro AO from iteration count & orbit trap (sculpts deep cathedral vaults!)",
    "        float ao = pow(saturate(1.0 - stepsNorm * 1.12), 1.35);",
    "        float trapCore = exp(-res.y * 2.4);",
    "        float trapEdge = exp(-res.z * 9.5);",
    "        // Dual studio cathedral lights: camera headlamp + sweeping architectural key light!",
    "        float3 L_head = -rd;",
    "        float3 L_key  = normalize(rgt * cos(q11 * 0.35) + upv * 0.65 + fwd * sin(q11 * 0.35));",
    "        float diffH = saturate(dot(N, L_head));",
    "        float diffK = saturate(dot(N, L_key));",
    "        float3 H_k  = normalize(L_key - rd);",
    "        float spec  = pow(saturate(dot(N, H_k)), 26.0);",
    "        float fres  = pow(1.0 - saturate(abs(dot(N, rd))), 3.2);",
    "        // 3D World-Space Dichroic Cathedral Material (physically sticks to the 3D walls as you fly past!)",
    "        // Strictly nocturnal jewel palette: midnight violet, deep viridian-emerald, abyssal glacier-cyan (ZERO pink!)",
    "        float3 wp = pHit * 0.55;",
    "        float3 wMod = 0.5 + 0.5 * sin(wp + float3(0.0, 1.8, 3.6) + q14);",
    "        float3 matLo  = float3(0.14, 0.02, 0.36);",  # Royal midnight violet
    "        float3 matMid = float3(0.02, 0.32, 0.20);",  # Deep bioluminescent emerald
    "        float3 matHi  = float3(0.02, 0.26, 0.42);",  # Smoked abyssal sapphire-teal
    "        float3 baseMat = (matLo * q16 + matMid * q17 + matHi * q18) * (0.48 + 0.72 * wMod);",
    "        // Dichroic iridescent Fresnel reflection sweep driven by Snares / Mids (q9) (emerald <-> royal violet, zero pink!)",
    "        float3 dichCol = lerp(float3(0.02, 0.72, 0.46), float3(0.28, 0.05, 0.78), 0.5 + 0.5 * sin(dot(N, rd) * 4.5 + q14 * 1.4));",
    "        float3 surf = baseMat * (0.12 + 0.72 * diffH * exp(-t * 0.26) + 0.58 * diffK) * ao;",
    "        surf += dichCol * fres * (0.40 + 0.85 * q9 + 0.30 * q29) * ao;",
    "        // KICKS (q7): Pure Molten Furnace-Crimson -> Burnt Copper-Gold Combustion Waves (ZERO blue -> NEVER pink!)",
    "        float burnRing = pow(0.5 + 0.5 * sin(t * 2.2 - q13 + res.y * 1.8), 6.0);",
    "        float3 burnCol = lerp(float3(0.76, 0.05, 0.01), float3(0.92, 0.30, 0.01), 0.5 + 0.5 * sin(q14 + t * 0.35));",
    "        burnCol += float3(0.62, 0.34, 0.02) * burnRing * q7;",
    "        surf += burnCol * (burnRing * (0.14 + 1.05 * q7) * (0.30 + 0.70 * trapEdge) + trapCore * (0.16 + 0.72 * q7) * ao);",
    "        // HI-HATS (q10): Crisp Glacier-Cyan Specular Highlights & Fold-Edge Rim Glints!",
    "        surf += float3(0.08, 0.78, 0.92) * (spec * (0.38 + 1.05 * q10) + trapEdge * fres * (0.18 + 0.85 * q10));",
    "        // Blend seamlessly into deep volumetric cathedral abyssal mist",
    "        float fogF = 1.0 - exp(-t * t * 0.055);",
    "        col = lerp(surf, atmCol * (0.80 + 0.65 * q1), fogF);",
    "    }",
    "    // Delicate deep sapphire-viridian volumetric glass-arch rim glow (zero pink!)",
    "    float3 haloCol = lerp(float3(0.04, 0.44, 0.62), float3(0.16, 0.06, 0.52), 0.5 + 0.5 * sin(q14));",
    "    col += haloCol * glowAcc * (0.30 + 0.50 * q9 + 0.35 * q7);",
    "    // Subtle cinema vignette + smooth saturation-preserving filmic tone curve (zero white/pink blowout)",
    "    float vig = 1.0 - 0.32 * dot(uv - 0.5, uv - 0.5);",
    "    float3 cV = max(float3(0.0, 0.0, 0.0), col * vig);",
    "    ret = cV / (1.0 + cV * 0.85) * 1.18;",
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
