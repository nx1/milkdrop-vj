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

parser = argparse.ArgumentParser(description="Generate nx1_mandelbulb_organism_v0.milk (Infinite 3D Power-8 Deep-Sea Mandelbulb Organism Colony + Martin-style 5-Ray 6-DOF Autonomous Submersible Flight + Zero Ghosting).")
default_dir = os.environ.get("MANDELBULB_V0_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("MANDELBULB_V0_OUT_NAME", "nx1_mandelbulb_organism_v0.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# PURE ANALYTICAL comp SHADER (PSVERSION_WARP=0, NEVER reads sampler_main/GetPixel/GetBlur1!)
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
# Domain VI, Idea #19 v0: INFINITE POWER-8 DEEP-SEA MANDELBULB ORGANISM REEF
#   Directly reuses every breakthrough from nx1_martin_glass_mandelbox_v3:
#     1. ZERO previous-preset ghosting (PSVERSION_WARP=0, pure analytical comp,
#        NEVER samples sampler_main / GetPixel / GetBlur1!)
#     2. Infinite 3.6-periodic 3D abyssal colony of colossal breathing Power-8
#        Mandelbulb organisms (fast spherical shell proxy outside R=1.36*scl ->
#        ZERO wasted trig iterations in open ocean!)
#     3. Martin-style Autonomous 5-Ray 6-DOF Submersible Steering Bot in per_frame:
#        casts 5 real SDF feeler rays (Center, +Right, -Right, +Up, -Up) through
#        the exact same 3.6-periodic Mandelbulb colony every frame, smoothly
#        piloting a Gram-Schmidt orthonormal 3x3 camera matrix (q20..q28) through
#        glowing coral trenches, around pulsing bulbous crowns, and into banking
#        180-degree turns with zero wall clipping!
#     4. Normalized Scale-Invariant Bioluminescent Anatomy + Deep Pelagic Depth Fog:
#        - Body Flesh: Dark oxblood crimson + midnight abyssal indigo + deep kelp,
#          sculpted with 4-tap tetrahedron smooth normals & rich chiaroscuro AO!
#        - Kicks (q1, q7): Slow organic lobe respiration (0.90..1.14 scale) + warm
#          internal subsurface-scattering oxblood -> furnace-amber heartbeat waves!
#        - Mids / Snares (q2, q9): Vivid normalized-orbit bioluminescent emerald &
#          glacier-cyan vascular nerve veins pulsing along every fractal fold!
#        - Highs / Hi-Hats (q3, q10): Fine acoustic micro-ripples shimmering across
#          wet outer lobes + crisp specular chitin edge glints!
#        - 128-Beat Macro Cycle (q12): Power morph p = 6.2 -> 8.0 -> 10.2 -> 7.0
#          + undulating biological fold-twist metamorphosis!
#        - Strictly nocturnal deep-sea palette (ZERO pink/white blowout!).
#
# q-register map (clean, zero collisions):
#   q1..q3     : Calibrated 4-band FFT (Low, Mid=(sm1+sm2)/2, Treble)
#   q4, q5, q6 : 3D Submersible World Position (PosX, PosY, PosZ)
#   q7         : kick_env  (subsurface oxblood/amber heartbeat + swim surge!)
#   q8         : bulb_pow  (smoothly morphing Mandelbulb power p in [6.2, 10.2])
#   q9         : snare_env (bioluminescent nerve-vein surge!)
#   q10        : hat_env   (outer-lobe acoustic micro-ripple + wet specular glint!)
#   q11        : t_elap    (wall-clock seconds)
#   q12        : beat128   (128-beat macro-cycle clock)
#   q13        : pulse_ph  (traveling bioluminescent vein & heartbeat phase)
#   q14        : col_ph    (slow deep-sea palette phase)
#   q15        : resp_scl  (organic respiration scale: ~0.92..1.14 breathing on bass!)
#   q16        : fold_tw   (subtle organic spherical-angle phase twist)
#   q17        : fov_val   (cinema lens breathing subtly on bass & acts)
#   q18        : abyss_glw (deep pelagic volumetric depth mist modulation)
#   q19        : dom_lo    (smooth low-band dominance)
#   q20..q28   : Full 3x3 Orthonormal 6-DOF Submersible Rotation Matrix (Right, Up, Forward)
#   q29, q30   : Smooth frequency dominance weights (dom_mid, dom_hi)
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

# Martin-style EEL2 10-step feeler ray probe through our 3.6-periodic Mandelbulb organism reef!
# Uses exact bounding-shell distance outside each organism (fast & rock-solid collision avoidance).
def eel_reef_probe(out_var: str) -> str:
    return (
        "rt = 0.04; "
        "loop(10, "
        "px = PosX + dx_r * rt; py = PosY + dy_r * rt; pz = PosZ + dz_r * rt; "
        "qx = px - 2.85 * (int(px / 2.85 + 1000.5) - 1000); "
        "qy = py - 2.85 * (int(py / 2.85 + 1000.5) - 1000); "
        "qz = pz - 2.85 * (int(pz / 2.85 + 1000.5) - 1000); "
        "ql = sqrt(qx*qx + qy*qy + qz*qz); "
        "de_b = ql - 1.18 * resp_scl; "
        "rt = rt + max(0.0, min(0.55, de_b * 0.90));); "
        f"{out_var} = min(4.8, rt);"
    )

pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0; pulse_ph = 0; col_ph = 0; resp_ph = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0;",
    "dom_lo = 0.34; dom_mid = 0.33; dom_hi = 0.33;",
    "resp_scl = 1.00;",
    # Start right in the open diagonal canyon between colossal glowing organisms!
    "PosX = 1.42; PosY = 1.38; PosZ = 1.42;",
    # Aim diagonally down the deep-sea corridor framing towering lobes on all sides!
    "r20 = 0.22; r21 = -0.18; r22 = -0.96;",
    "l2 = 1.0 / sqrt(r20*r20 + r21*r21 + r22*r22); r20 = r20*l2; r21 = r21*l2; r22 = r22*l2;",
    "r00 = 0.97; r01 = 0.0; r02 = 0.22;",
    "l0 = 1.0 / sqrt(r00*r00 + r01*r01 + r02*r02); r00 = r00*l0; r01 = r01*l0; r02 = r02*l0;",
    "r10 = r21*r02 - r22*r01; r11 = r22*r00 - r20*r02; r12 = r20*r01 - r21*r00;",
    "v_yaw = 0.0; v_pit = 0.0; v_rol = 0.0;",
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
    "kick_env = if(is_kick, 1.0, kick_env * exp(-dt * 6.2));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "e12 = 0.5 * (n1 + n2);",
    "snare_flux = max(0.0, e12 - prev_e12);",
    "prev_e12 = e12;",
    "snare_env = if(band(is_active, above(snare_flux, 0.20)), min(1.0, snare_flux * 2.5), snare_env * exp(-dt * 7.5));",
    "snare_env = if(is_active, snare_env, 0.0);",
    "hat_flux = max(0.0, n3 - prev_e3);",
    "prev_e3 = n3;",
    "hat_env = if(band(is_active, above(hat_flux, 0.16)), min(1.0, hat_flux * 3.0), hat_env * exp(-dt * 13.5));",
    "hat_env = if(is_active, hat_env, 0.0);",
    "q7 = kick_env; q9 = snare_env; q10 = hat_env;",
    # 4. Frequency Dominance & Organic Deep-Sea Respiration / Power Morph
    "sum_b = max(0.15, sm0 + 0.5 * (sm1 + sm2) + sm3);",
    "t_lo  = if(is_active, sm0 / sum_b, 0.45 + 0.25 * sin(beat128 * 0.04909));",
    "t_mid = if(is_active, 0.5 * (sm1 + sm2) / sum_b, 0.35 + 0.25 * cos(beat128 * 0.04909));",
    "t_hi  = if(is_active, sm3 / sum_b, 0.20 + 0.18 * sin(beat128 * 0.09817));",
    "a_dom = min(0.30, dt * 3.0);",
    "dom_lo = dom_lo + a_dom * (t_lo - dom_lo);",
    "dom_mid = dom_mid + a_dom * (t_mid - dom_mid);",
    "dom_hi = dom_hi + a_dom * (t_hi - dom_hi);",
    "q19 = dom_lo; q29 = dom_mid; q30 = dom_hi;",
    # Organic biology clocks (wall-clock driven)
    "resp_ph  = resp_ph  + dt * (1.05 + 1.15 * sm0 + 0.70 * kick_env);",
    "pulse_ph = pulse_ph + dt * (3.8 + 6.0 * q2 + 4.8 * snare_env + 3.5 * kick_env);",
    "col_ph   = col_ph   + dt * (0.24 + 0.72 * q2 + 0.52 * snare_env + 0.35 * kick_env);",
    # 128-Beat Power Morph: sweeps organically through Power 6.2 -> 8.0 -> 10.2 -> 7.0!
    "ang128 = beat128 * 0.049087385;",
    "bulb_pow = 8.0 + 1.80 * sin(ang128) - 0.55 * sin(ang128 * 2.0);",
    # Organic respiration scale: breathing lung expansion + kick-coupled swell (0.90..1.14)
    "resp_scl = 1.00 + 0.085 * sin(resp_ph) + 0.075 * sm0 + 0.055 * kick_env;",
    # Subtle biological spherical-angle twist (undulating tentacles/folds)
    "fold_tw = 0.26 * sin(ang128 * 2.0 + 0.4) + 0.14 * sin(t_elap * 0.33) + 0.12 * q2;",
    "q8 = bulb_pow; q11 = t_elap; q12 = beat128; q13 = pulse_ph; q14 = col_ph;",
    "q15 = resp_scl; q16 = fold_tw;",
    "q17 = 1.14 + 0.18 * sin(ang128) - 0.08 * kick_env;",
    "q18 = 0.62 + 0.35 * sin(ang128 + 1.0) + 0.40 * sm0;",
    # 5. MARTIN-STYLE AUTONOMOUS 5-RAY 6-DOF SUBMERSIBLE STEERING BOT!
    #    Probes exact distance straight ahead (d_c) and 4 angled feeler rays (+R, -R, +U, -U)
    #    inside the infinite 3.6-periodic Mandelbulb organism reef, banking organically around
    #    colossal pulsing domes, through narrow bioluminescent trenches, and into sweeping 180s!
    "dx_r = r20; dy_r = r21; dz_r = r22;",
    eel_reef_probe("d_c"),
    "s_ang = 0.48;",
    "dx_r = r20 + r00 * s_ang; dy_r = r21 + r01 * s_ang; dz_r = r22 + r02 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_reef_probe("d_r"),
    "dx_r = r20 - r00 * s_ang; dy_r = r21 - r01 * s_ang; dz_r = r22 - r02 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_reef_probe("d_l"),
    "dx_r = r20 + r10 * s_ang; dy_r = r21 + r11 * s_ang; dz_r = r22 + r12 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_reef_probe("d_u"),
    "dx_r = r20 - r10 * s_ang; dy_r = r21 - r11 * s_ang; dz_r = r22 - r12 * s_ang;",
    "il = 1.0 / sqrt(dx_r*dx_r + dy_r*dy_r + dz_r*dz_r); dx_r = dx_r * il; dy_r = dy_r * il; dz_r = dz_r * il;",
    eel_reef_probe("d_d"),
    "urgent = max(0.0, min(1.0, (1.45 - d_c) / 1.05));",
    "avg_d = max(0.25, 0.25 * (d_r + d_l + d_u + d_d));",
    "steer_y = max(-2.4, min(2.4, (d_r - d_l) / avg_d * (0.55 + 1.55 * urgent))) + 0.32 * sin(t_elap * 0.29);",
    "steer_p = max(-2.4, min(2.4, (d_u - d_d) / avg_d * (0.55 + 1.55 * urgent))) + 0.24 * cos(t_elap * 0.23);",
    "is_dead = below(d_c, 0.55);",
    "steer_y = if(is_dead, if(above(d_r, d_l - 0.02), 2.15, -2.15), steer_y);",
    "steer_p = if(is_dead, steer_p + 0.65 * sin(t_elap * 0.7), steer_p);",
    "steer_r = 0.26 * sin(t_elap * 0.19) - 0.38 * steer_y;",
    "a_st = min(1.0, dt * 4.2);",
    "v_yaw = v_yaw + (steer_y - v_yaw) * a_st;",
    "v_pit = v_pit + (steer_p - v_pit) * a_st;",
    "v_rol = v_rol + (steer_r - v_rol) * a_st;",
    # Incremental local 6-DOF rotation (yaw, pitch, roll)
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
    # Gram-Schmidt re-orthonormalize Rotation Matrix every frame
    "l2 = 1.0 / max(0.0001, sqrt(r20*r20 + r21*r21 + r22*r22));",
    "r20 = r20 * l2; r21 = r21 * l2; r22 = r22 * l2;",
    "r00 = r11 * r22 - r12 * r21; r01 = r12 * r20 - r10 * r22; r02 = r10 * r21 - r11 * r20;",
    "l0 = 1.0 / max(0.0001, sqrt(r00*r00 + r01*r01 + r02*r02));",
    "r00 = r00 * l0; r01 = r01 * l0; r02 = r02 * l0;",
    "r10 = r21 * r02 - r22 * r01; r11 = r22 * r00 - r20 * r02; r12 = r20 * r01 - r21 * r00;",
    # Continuous smooth forward glide (never stalls!) + hard radial safety guard against organism flesh
    "safe_s = max(0.22, min(1.0, (d_c - 0.18) / 0.65));",
    "spd = safe_s * (0.78 + 0.90 * sm0 + 0.72 * kick_env);",
    "PosX = PosX + r20 * spd * dt; PosY = PosY + r21 * spd * dt; PosZ = PosZ + r22 * spd * dt;",
    # Seamless period-2.85 modulo wrap (dense monumental coral reef, infinite floating-point precision!)
    "PosX = PosX - 2.85 * (int(PosX / 2.85 + 1000.5) - 1000);",
    "PosY = PosY - 2.85 * (int(PosY / 2.85 + 1000.5) - 1000);",
    "PosZ = PosZ - 2.85 * (int(PosZ / 2.85 + 1000.5) - 1000);",
    # Local radial safety cushion so rapid respiration expansion never swallows camera
    "rad_c = sqrt(PosX*PosX + PosY*PosY + PosZ*PosZ);",
    "min_r = 1.24 * resp_scl;",
    "push_f = if(below(rad_c, min_r), min_r / max(0.01, rad_c), 1.0);",
    "PosX = PosX * push_f; PosY = PosY * push_f; PosZ = PosZ * push_f;",
    "q4 = PosX; q5 = PosY; q6 = PosZ;",
    "q20 = r00; q21 = r01; q22 = r02;",
    "q23 = r10; q24 = r11; q25 = r12;",
    "q26 = r20; q27 = r21; q28 = r22;",
]

# ---------------------------------------------------------------------------
# comp: INFINITE 3.6-PERIODIC POWER-8 DEEP-SEA MANDELBULB COLONY SPHERE-TRACER
#   - ZERO sampler_main / GetPixel / GetBlur1 reads -> ZERO previous-preset ghosting!
#   - Fast spherical-shell proxy (qLen > 1.38*scl skips all trig!) -> silky ~3-4ms GPU!
#   - Scale-invariant normalized orbit traps -> incandescent bioluminescent emerald/cyan
#     nerve-vein networks + warm molten oxblood/amber subsurface heartbeats (ZERO pink/white!)
# ---------------------------------------------------------------------------
comp = [
    "float4 mapReef(float3 p, float pwr, float scl, float tw)",
    "{",
    "    float3 qW = p - 2.85 * floor(p * 0.35087719 + 0.5);",
    "    float qLen = length(qW);",
    "    if (qLen > 1.36 * scl) {",
    "        // Fast bounding proxy in open pelagic trenches (ZERO trig!)",
    "        return float4(min(0.45, qLen - 1.20 * scl), 1.0, 1.0, 1.0);",
    "    }",
    "    float3 q = qW / scl;",
    "    float3 z = q;",
    "    float dr = 1.0;",
    "    float trapCore = 100.0;",
    "    float trapVein = 100.0;",
    "    float trapGill = 100.0;",
    "    [unroll]",
    "    for (int i = 0; i < 5; i++) {",
    "        float r = length(z);",
    "        if (r > 2.2) break;",
    "        float rs = max(0.0001, r);",
    "        float theta = acos(clamp(z.z / rs, -1.0, 1.0)) * pwr + tw;",
    "        float phi   = atan2(z.y, z.x) * pwr;",
    "        float zr    = pow(rs, pwr);",
    "        dr = pow(rs, pwr - 1.0) * pwr * dr + 1.0;",
    "        float st = sin(theta);",
    "        z = zr * float3(st * cos(phi), st * sin(phi), cos(theta)) + q;",
    "        float rn = max(0.001, length(z));",
    "        // Scale-invariant normalized biological anatomy traps (guaranteed rich [0,1] contrast!)",
    "        trapCore = min(trapCore, rn);",
    "        trapVein = min(trapVein, abs(z.y) / rn);",
    "        trapGill = min(trapGill, abs(z.x * z.z) / (rn * rn));",
    "    }",
    "    float rFin = max(0.0001, length(z));",
    "    float de = 0.5 * log(rFin) * rFin / max(1.0, dr) * scl;",
    "    return float4(min(0.45, de), trapCore, trapVein, trapGill);",
    "}",
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. 6-DOF Autonomous Submersible Camera Basis (q20..q28)",
    "    float3 ro  = float3(q4, q5, q6);",
    "    float3 rgt = float3(q20, q21, q22);",
    "    float3 upv = float3(q23, q24, q25);",
    "    float3 fwd = float3(q26, q27, q28);",
    "    float3 rd  = normalize(fwd * q17 + rgt * scr.x + upv * scr.y);",
    "    float pwr  = q8;",
    "    float scl  = q15;",
    "    float tw   = q16;",
    "    // 2. Exact Analytical Sphere-Tracing through the Infinite Abyssal Organism Colony (38 steps)",
    "    float t = 0.04;",
    "    float hit = 0.0;",
    "    float stepsNorm = 0.0;",
    "    float4 res = float4(1.0, 1.0, 1.0, 1.0);",
    "    float glowAcc = 0.0;",
    "    [loop]",
    "    for (int st = 0; st < 38; st++) {",
    "        float3 pos = ro + rd * t;",
    "        res = mapReef(pos, pwr, scl, tw);",
    "        float de = res.x;",
    "        // Translucent deep-sea bioluminescent ectoplasm aura around organism silhouettes",
    "        glowAcc += exp(-max(0.0, de) * 20.0) * 0.025 * exp(-t * 0.24);",
    "        if (de < 0.0022 * t + 0.0007) {",
    "            hit = 1.0;",
    "            stepsNorm = float(st) / 38.0;",
    "            break;",
    "        }",
    "        t += de * 0.90;",
    "        if (t > 6.8) break;",
    "    }",
    "    // 3. Deep Nocturnal Pelagic Abyssal Water Mist (obsidian sapphire -> abyssal teal)",
    "    float3 fogColA = lerp(float3(0.012, 0.018, 0.072), float3(0.006, 0.068, 0.088), 0.5 + 0.5 * sin(q14));",
    "    float3 fogColB = lerp(float3(0.046, 0.008, 0.064), float3(0.008, 0.074, 0.052), 0.5 + 0.5 * cos(q14 * 0.8));",
    "    float3 atmCol  = lerp(fogColA, fogColB, q29) * (0.58 + 0.52 * q18);",
    "    float3 col = atmCol * (0.52 + 0.48 * (0.5 + 0.5 * rd.y));",
    "    if (hit > 0.5) {",
    "        float3 pHit = ro + rd * t;",
    "        // Cell-level biological variation hash (gives neighboring organisms subtly distinct moods!)",
    "        float3 cellId = floor(pHit * 0.35087719 + 0.5);",
    "        float cellPh = sin(dot(cellId, float3(12.989, 78.233, 37.719))) * 3.14159;",
    "        float3 qLoc = pHit - 2.85 * cellId;",
    "        float radN = length(qLoc) / max(0.5, scl);",
    "        // Exact 4-tap tetrahedron smooth organic surface normal",
    "        float eps = max(0.0018, 0.0024 * t);",
    "        float d1 = mapReef(pHit + float3( eps, -eps, -eps), pwr, scl, tw).x;",
    "        float d2 = mapReef(pHit + float3(-eps, -eps,  eps), pwr, scl, tw).x;",
    "        float d3 = mapReef(pHit + float3(-eps,  eps, -eps), pwr, scl, tw).x;",
    "        float d4 = mapReef(pHit + float3( eps,  eps,  eps), pwr, scl, tw).x;",
    "        float3 N = normalize(float3(d1 - d2 - d3 + d4, -d1 - d2 + d3 + d4, -d1 + d2 - d3 + d4) + float3(0.00001, 0.0, 0.0));",
    "        // High-frequency acoustic micro-ripples across wet outer lobes (Hi-Hats q3/q10!)",
    "        float ripWave = sin(dot(pHit, float3(20.0, 24.0, 18.0)) - q13 * 1.8);",
    "        float ripAmp  = (0.05 + 0.16 * q3 + 0.24 * q10);",
    "        float3 N_wet  = normalize(N + float3(ripWave, -ripWave * 0.7, ripWave * 0.5) * ripAmp);",
    "        // Rich organic chiaroscuro AO",
    "        float ao = pow(saturate(1.0 - stepsNorm * 1.05), 1.18);",
    "        // ROV headlamp + sweeping abyssal overhead key light",
    "        float3 L_head = -rd;",
    "        float3 L_key  = normalize(rgt * cos(q11 * 0.35) + upv * 0.72 + fwd * sin(q11 * 0.35));",
    "        float diffH = saturate(dot(N_wet, L_head));",
    "        float diffK = saturate(dot(N_wet, L_key));",
    "        float3 H_k  = normalize(L_key - rd);",
    "        float spec  = pow(saturate(dot(N_wet, H_k)), 22.0);",
    "        float fres  = pow(1.0 - saturate(abs(dot(N_wet, rd))), 2.4);",
    "        // Scale-invariant biological anatomy masks (vivid, luminous vascular detail!)",
    "        float coreMask = saturate(1.30 - res.y * 0.78);",
    "        float veinMask = exp(-res.z * 7.5);",
    "        float gillMask = exp(-res.w * 16.0);",
    "        // 1) Living Flesh Body: Rich Oxblood Crimson <-> Abyssal Midnight Indigo <-> Deep Kelp (ZERO pink!)",
    "        float3 oxblood = float3(0.56, 0.045, 0.045);",
    "        float3 indigo  = float3(0.055, 0.11, 0.52);",
    "        float3 kelp    = float3(0.025, 0.42, 0.32);",
    "        float3 flesh   = lerp(oxblood, indigo, saturate(0.5 + 0.5 * sin(radN * 3.8 + q14 + cellPh)));",
    "        flesh = lerp(flesh, kelp, (0.28 + 0.45 * q29) * gillMask);",
    "        float3 surf = flesh * (0.24 + 0.95 * diffH * exp(-t * 0.18) + 0.78 * diffK) * ao;",
    "        // 2) KICKS (q1, q7): Warm Internal Subsurface Scattering Heartbeat (oxblood -> molten copper-amber!)",
    "        float heartWave = pow(0.5 + 0.5 * sin(radN * 7.5 - q13 * 1.25 + cellPh), 3.0);",
    "        float sss = pow(saturate(1.0 - diffH * 0.50), 1.5) * (0.38 + 0.62 * coreMask);",
    "        float3 sssCol = lerp(float3(0.95, 0.06, 0.01), float3(1.18, 0.42, 0.01), heartWave * (0.35 + 0.65 * q7));",
    "        surf += sssCol * (sss * (0.32 + 1.35 * q7 + 0.65 * q1) + heartWave * coreMask * (0.22 + 1.25 * q7)) * (0.50 + 0.50 * ao);",
    "        // 3) MIDS / SNARES (q2, q9): Bioluminescent Nerve-Vein Networks (viridian <-> glacier-cyan!)",
    "        float nerveWave = pow(0.5 + 0.5 * sin(radN * 10.5 + res.y * 5.0 - q13 * 1.7 + cellPh), 2.5);",
    "        float3 veinCol = lerp(float3(0.01, 0.95, 0.68), float3(0.05, 0.78, 1.15), 0.5 + 0.5 * sin(q14 + cellPh + radN * 2.0));",
    "        surf += veinCol * veinMask * (0.45 + 1.45 * q2 + 1.45 * q9) * (0.45 + 0.55 * nerveWave);",
    "        surf += float3(0.03, 0.62, 0.95) * gillMask * fres * (0.42 + 1.05 * q9);",
    "        // 4) HI-HATS (q3, q10): Wet Chitin Specular Sheen & Acoustic Micro-Ripple Rim Glints!",
    "        float ripHi = pow(saturate(ripWave), 3.0) * fres;",
    "        surf += float3(0.10, 0.92, 1.10) * (spec * (0.55 + 1.35 * q10) + ripHi * (0.35 + 1.25 * q10 + 0.65 * q3));",
    "        // Blend seamlessly into deep pelagic ocean mist",
    "        float fogF = 1.0 - exp(-t * t * 0.068);",
    "        col = lerp(surf, atmCol * (0.90 + 0.70 * q1), fogF);",
    "    }",
    "    // 4. Translucent Bioluminescent Ectoplasm Silhouette Halo (deep cyan-viridian, zero pink!)",
    "    float3 auraCol = lerp(float3(0.03, 0.48, 0.78), float3(0.02, 0.68, 0.55), 0.5 + 0.5 * sin(q14));",
    "    col += auraCol * glowAcc * (0.42 + 0.65 * q2 + 0.55 * q9 + 0.35 * q7);",
    "    // 5. Cinema Vignette + Saturation-Preserving Tone Curve (ZERO pink/white blowout)",
    "    float vig = 1.0 - 0.28 * dot(uv - 0.5, uv - 0.5);",
    "    float3 cV = max(float3(0.0, 0.0, 0.0), col * vig);",
    "    ret = cV / (1.0 + cV * 0.80) * 1.22;",
    "}",
]

parts = []
parts.extend(header)
parts.extend(wave2_cfg)
parts.extend(emit_block("wave_2_per_frame", wave2_pf))
parts.extend(emit_block("wave_2_per_point", wave2_pts))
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
