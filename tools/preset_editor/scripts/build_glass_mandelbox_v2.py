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

parser = argparse.ArgumentParser(description="Generate nx1_glass_mandelbox_v2.milk (3D Corner/Climb/180-Turn Fly-Through + Backlit 196 Lasers + Burning Dichroic Glass).")
default_dir = os.environ.get("GLASSBOX_V2_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("GLASSBOX_V2_OUT_NAME", "nx1_glass_mandelbox_v2.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# b1n=0.000 so the 196-style background laser buffer stays pure #000000 between crisp laser beams!
header = [
    "MILKDROP_PRESET_VERSION=201",
    "PSVERSION=3",
    "PSVERSION_WARP=3",
    "PSVERSION_COMP=3",
    "[preset00]",
    "fRating=5.000000",
    "fGammaAdj=1.000",
    "fDecay=1.000",
    "b1n=0.000",
    "b1x=1.000",
    "b1ed=0.000",
    "b2n=0.000",
    "b2x=1.000",
    "b2ed=0.000",
    "fVideoEchoZoom=1.000",
    "fVideoEchoAlpha=0.000",
    "nVideoEchoOrientation=0",
    "nWaveMode=0",
    "bAdditiveWaves=0",
    "bWaveDots=0",
    "bWaveThick=0",
    "bModWaveAlphaByVolume=0",
    "bMaximizeWaveColor=0",
    "bTexWrap=1",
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
# Idea 16 v2: 3D MANEUVERING BURNING-GLASS MANDELBOX + BACKLIT 196 LASER ENGINE
#   - ZERO foreground floaters, ZERO noisy stars, ZERO muddy clouds!
#   - FULL 3D ORTHOGONAL CATHEDRAL GRID carved along ALL THREE AXES (X, Y, Z) with open
#     intersections every 6 units -> camera executes a real closed 6-leg 3D flight course:
#       * Leg 0 (beats   0..22): Fly +Z avenue
#       * Leg 1 (beats  22..44): 90 deg RIGHT TURN onto +X cross-avenue!
#       * Leg 2 (beats  44..64): 90 deg VERTICAL CLIMB straight UP +Y skylight shaft with roll!
#       * Leg 3 (beats  64..88): Level off + DRAMATIC 180 deg U-TURN PIVOT looking back, then fly -X!
#       * Leg 4 (beats  88..108): 90 deg TURN onto -Z upper viaduct!
#       * Leg 5 (beats 108..128): 90 deg CORKSCREW DIVE straight DOWN -Y atrium shaft back to (0,0,0)!
#   - BACKLIT 196.milk LASER SHOW STRICTLY BEHIND THE MANDELBOX:
#       warp runs 196-inspired `tan(z)*d` optical dispersion + razor-sharp sweeping multi-band club
#       lasers; comp multiplies background lasers by volumetric transmittance `T` so lasers ONLY
#       poke cleanly through open archways, shafts, and empty spaces behind the fractal!
#   - BURNING, COLOR-SHIFTING, REFLECTIVE DICHROIC GLASS MANDELBOX:
#       * Computes real 4-tap 3D surface normal N on the primary glass hit for true Fresnel rim +
#         mirror reflection of the backlit laser beams across the glass facets!
#       * Kicks (q5) launch traveling molten crimson-gold / wine-magenta COMBUSTION WAVES racing
#         outward along the fractal architecture!
#       * Snares/Mids (q6) sweep iridescent dichroic emerald <-> royal-amethyst reflections!
#       * Hi-Hats (q7) ignite razor-sharp glacier-cyan crystalline fold creases & laser flashes!
#
# q-register map:
#   q1..q4     : Calibrated 4-band FFT (Low, Low-Mid, High-Mid, Treble)
#   q5, q6, q7 : Instrument transient envelopes (kick_env, snare_env, hat_env)
#   q8         : box_scale (Mandelbox scale s morphing across flight legs!)
#   q9         : min_r2    (Mandelbox sphere-fold minRadius^2)
#   q10        : fold_rot  (internal fold-plane twist angle)
#   q11        : t_elap    (wall-clock seconds)
#   q12        : beat128   (128-beat flight cycle 0..128)
#   q13        : burn_ph   (advancing kick-driven combustion wave phase!)
#   q14        : refr_amt  (Low/kick glass refractive bend)
#   q15        : color_cyc (continuous frequency-modulated chromatic glass palette phase!)
#   q16..q18   : 3D Camera Position ro (x, y, z)
#   q19..q21   : 3D Camera Forward Direction fwd (fx, fy, fz) — includes smooth corners & 180 deg U-turn!
#   q22        : cam_roll  (banking & corkscrew roll angle)
#   q23..q25   : Smooth frequency dominance weights (dom_lo, dom_mid, dom_hi)
#   q26        : burn_int  (kick combustion wave intensity)
#   q27        : uturn_w   (180-degree U-turn pivot indicator for dramatic laser flare!)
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

# 6-Leg Closed 3D Grid Waypoints (period 6.0 -> every segment runs straight down an open X, Y, or Z avenue!)
#   Stored in gmegabuf(400..423): 6 waypoints (x, y, z, dummy) at equal 1/6 tour intervals (every ~21.33 beats)
WAYPOINTS = [
    ( 0.0,  0.0,  0.0),   # 0: Start -> +Z avenue
    ( 0.0,  0.0, 12.0),   # 1: 90 deg RIGHT TURN -> +X avenue
    (12.0,  0.0, 12.0),   # 2: 90 deg VERTICAL CLIMB -> +Y skylight shaft
    (12.0, 12.0, 12.0),   # 3: Level off + 180 deg U-TURN PIVOT -> -X upper avenue
    ( 0.0, 12.0, 12.0),   # 4: 90 deg TURN -> -Z upper viaduct
    ( 0.0, 12.0,  0.0),   # 5: 90 deg CORKSCREW DIVE -> -Y shaft back to (0, 0, 0)!
]

pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0; tour_u = 0; burn_ph = 0; col_ph = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0;",
    "dom_lo = 0.34; dom_mid = 0.33; dom_hi = 0.33;",
    "cam_fx = 0.0; cam_fy = 0.0; cam_fz = 1.0;",
]
for i, (wx, wy, wz) in enumerate(WAYPOINTS):
    b = 400 + i * 4
    pfi.append(f"gmegabuf({b})={wx:.1f}; gmegabuf({b+1})={wy:.1f}; gmegabuf({b+2})={wz:.1f};")

pfi.append("i = 0; loop(512, gmegabuf(2000 + i) = 0; i = i + 1;);")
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
    "q1 = sm0; q2 = sm1; q3 = sm2; q4 = sm3;",
    # 3. Dedicated Instrument Transients + 128-Beat Flight Clock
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
    "q5 = kick_env; q6 = snare_env; q7 = hat_env;",
    # 4. Frequency-Dominance Smooth Weights & Living Chromatic Combustion Phase!
    "sum_b = max(0.15, sm0 + 0.5 * (sm1 + sm2) + sm3);",
    "t_lo  = if(is_active, sm0 / sum_b, 0.45 + 0.30 * sin(beat128 * 0.04909));",
    "t_mid = if(is_active, 0.5 * (sm1 + sm2) / sum_b, 0.35 + 0.30 * cos(beat128 * 0.04909));",
    "t_hi  = if(is_active, sm3 / sum_b, 0.20 + 0.20 * sin(beat128 * 0.09817));",
    "a_dom = min(0.30, dt * 3.2);",
    "dom_lo = dom_lo + a_dom * (t_lo - dom_lo);",
    "dom_mid = dom_mid + a_dom * (t_mid - dom_mid);",
    "dom_hi = dom_hi + a_dom * (t_hi - dom_hi);",
    "q23 = dom_lo; q24 = dom_mid; q25 = dom_hi;",
    "burn_ph = burn_ph + dt * (5.2 + 6.5 * sm0 + 5.0 * kick_env);",
    "col_ph  = col_ph  + dt * (0.35 + 0.85 * sm1 + 0.65 * snare_env + 0.45 * kick_env);",
    "q13 = burn_ph; q15 = col_ph; q26 = 0.22 + 0.85 * kick_env + 0.35 * sm0;",
    # 5. TRUE 3D MULTI-LEG FLIGHT NAVIGATION WITH 90-DEG CORNERS, VERTICAL CLIMB/DIVE & 180-DEG U-TURN!
    #    tour_u advances smoothly 0..6 across ~56-60 seconds (accelerates on bass/kicks!)
    "tour_u = tour_u + dt * (0.108 + 0.045 * sm0 + 0.035 * kick_env);",
    "tour_u = tour_u - int(tour_u / 6.0) * 6.0;",
    "seg = int(tour_u); f_s = tour_u - seg;",
    "seg_prev = seg - 1; seg_prev = if(below(seg_prev, 0), 5, seg_prev);",
    "seg_next = seg + 1; seg_next = if(above(seg_next, 5), 0, seg_next);",
    "seg_n2   = seg + 2; seg_n2   = if(above(seg_n2, 5), seg_n2 - 6, seg_n2);",
    # Waypoint positions P0 (start of current leg), P1 (end of current leg), P_prev, P_next
    "p0x = gmegabuf(400 + seg * 4);      p0y = gmegabuf(400 + seg * 4 + 1);      p0z = gmegabuf(400 + seg * 4 + 2);",
    "p1x = gmegabuf(400 + seg_next * 4); p1y = gmegabuf(400 + seg_next * 4 + 1); p1z = gmegabuf(400 + seg_next * 4 + 2);",
    "ppx = gmegabuf(400 + seg_prev * 4); ppy = gmegabuf(400 + seg_prev * 4 + 1); ppz = gmegabuf(400 + seg_prev * 4 + 2);",
    "pnx = gmegabuf(400 + seg_n2 * 4);   pny = gmegabuf(400 + seg_n2 * 4 + 1);   pnz = gmegabuf(400 + seg_n2 * 4 + 2);",
    # Rounded 90-deg corner spline (quadratic Bezier fillet within 12% of every intersection -> stays inside R=1.55 plaza!)
    "c_rad = 0.12;",
    "in_start = below(f_s, c_rad);",
    "in_end   = above(f_s, 1.0 - c_rad);",
    # Fillet entry from previous leg into current leg (t_b in 0.5..1.0)
    "ts = 0.5 + 0.5 * (f_s / c_rad);",
    "m0x = ppx * c_rad + p0x * (1.0 - c_rad); m0y = ppy * c_rad + p0y * (1.0 - c_rad); m0z = ppz * c_rad + p0z * (1.0 - c_rad);",
    "m1x = p0x * (1.0 - c_rad) + p1x * c_rad; m1y = p0y * (1.0 - c_rad) + p1y * c_rad; m1z = p0z * (1.0 - c_rad) + p1z * c_rad;",
    "qsx = (1.0 - ts)*(1.0 - ts)*m0x + 2.0*(1.0 - ts)*ts*p0x + ts*ts*m1x;",
    "qsy = (1.0 - ts)*(1.0 - ts)*m0y + 2.0*(1.0 - ts)*ts*p0y + ts*ts*m1y;",
    "qsz = (1.0 - ts)*(1.0 - ts)*m0z + 2.0*(1.0 - ts)*ts*p0z + ts*ts*m1z;",
    # Fillet exit from current leg into next leg (t_e in 0.0..0.5)
    "te = 0.5 * ((f_s - (1.0 - c_rad)) / c_rad);",
    "e0x = p0x * c_rad + p1x * (1.0 - c_rad); e0y = p0y * c_rad + p1y * (1.0 - c_rad); e0z = p0z * c_rad + p1z * (1.0 - c_rad);",
    "e1x = p1x * (1.0 - c_rad) + pnx * c_rad; e1y = p1y * (1.0 - c_rad) + pny * c_rad; e1z = p1z * (1.0 - c_rad) + pnz * c_rad;",
    "qex = (1.0 - te)*(1.0 - te)*e0x + 2.0*(1.0 - te)*te*p1x + te*te*e1x;",
    "qey = (1.0 - te)*(1.0 - te)*e0y + 2.0*(1.0 - te)*te*p1y + te*te*e1y;",
    "qez = (1.0 - te)*(1.0 - te)*e0z + 2.0*(1.0 - te)*te*p1z + te*te*e1z;",
    # Straight middle leg
    "lx = p0x + (p1x - p0x) * f_s; ly = p0y + (p1y - p0y) * f_s; lz = p0z + (p1z - p0z) * f_s;",
    "ro_x = if(in_start, qsx, if(in_end, qex, lx));",
    "ro_y = if(in_start, qsy, if(in_end, qey, ly));",
    "ro_z = if(in_start, qsz, if(in_end, qez, lz));",
    "q16 = ro_x; q17 = ro_y; q18 = ro_z;",
    # Smooth tangent forward vector (looks smoothly around every 90-deg corner & vertical climb!)
    "tx_d = p1x - p0x; ty_d = p1y - p0y; tz_d = p1z - p0z;",
    "nx_d = pnx - p1x; ny_d = pny - p1y; nz_d = pnz - p1z;",
    "px_d = p0x - ppx; py_d = p0y - ppy; pz_d = p0z - ppz;",
    # Blend tangent smoothly across corners so camera anticipates every turn!
    "pre_b = max(0.0, min(1.0, (f_s - 0.78) / 0.22));",
    "post_b = max(0.0, min(1.0, (0.18 - f_s) / 0.18));",
    "dfx = tx_d * (1.0 - pre_b - post_b * 0.5) + nx_d * pre_b + px_d * post_b * 0.5;",
    "dfy = ty_d * (1.0 - pre_b - post_b * 0.5) + ny_d * pre_b + py_d * post_b * 0.5;",
    "dfz = tz_d * (1.0 - pre_b - post_b * 0.5) + nz_d * pre_b + pz_d * post_b * 0.5;",
    "dlen = max(0.001, sqrt(dfx * dfx + dfy * dfy + dfz * dfz));",
    "dfx = dfx / dlen; dfy = dfy / dlen; dfz = dfz / dlen;",
    # DRAMATIC 180-DEGREE U-TURN LOOKBACK PIVOT during Leg 3 (seg == 3, f_s in 0.22..0.78)!
    #   Camera smoothly whips 180 degrees around yaw to look backward down the glowing canyon, then whips forward!
    "is_u = equal(seg, 3);",
    "u_in  = max(0.0, min(1.0, (f_s - 0.18) / 0.14));",
    "u_out = max(0.0, min(1.0, (0.82 - f_s) / 0.14));",
    "uturn_w = is_u * u_in * u_out; uturn_w = uturn_w * uturn_w * (3.0 - 2.0 * uturn_w);",
    "u_ang = 3.14159265 * uturn_w;",
    "cu = cos(u_ang); su = sin(u_ang);",
    "tfx = dfx * cu - dfz * su; tfy = dfy; tfz = dfx * su + dfz * cu;",
    # Smooth critically-damped camera orientation tracking
    "cam_s = min(1.0, dt * 5.0);",
    "cam_fx = cam_fx + (tfx - cam_fx) * cam_s;",
    "cam_fy = cam_fy + (tfy - cam_fy) * cam_s;",
    "cam_fz = cam_fz + (tfz - cam_fz) * cam_s;",
    "clen = max(0.001, sqrt(cam_fx * cam_fx + cam_fy * cam_fy + cam_fz * cam_fz));",
    "cam_fx = cam_fx / clen; cam_fy = cam_fy / clen; cam_fz = cam_fz / clen;",
    "q19 = cam_fx; q20 = cam_fy; q21 = cam_fz; q27 = uturn_w;",
    # Banking roll on corners + continuous barrel roll during vertical climbs/dives (seg 2 & seg 5)!
    "is_vert = bor(equal(seg, 2), equal(seg, 5));",
    "q22 = 0.55 * sin(tour_u * 3.14159265) + 1.57 * sin(t_elap * 0.48) * is_vert + 0.45 * sin(u_ang);",
    # 6. Mandelbox Structural Fold Morphing Across the 6-Leg Tour (ALWAYS hollow & open!)
    "q8  = -2.46 - 0.36 * (0.5 + 0.5 * sin(tour_u * 1.0472)) - 0.08 * sm0;",
    "q9  = max(0.16, min(0.56, 0.28 + 0.14 * (0.5 + 0.5 * cos(tour_u * 1.0472)) - 0.05 * kick_env));",
    "q10 = 0.52 * sin(tour_u * 1.0472) * sin(tour_u * 1.0472);",
    "q11 = t_elap; q12 = beat128; q14 = 0.024 + 0.055 * sm0 + 0.068 * kick_env;",
]

# ---------------------------------------------------------------------------
# warp: PURE `196.milk`-INSPIRED BACKGROUND LASER LIGHTSHOW ENGINE!
#   Zero floaters, zero stars, zero noisy clouds — ONLY razor-sharp sweeping multi-beam
#   club lasers warped by 196.milk's optical `tan(z) * normalize(uv1)` dispersion!
#   This buffer sits STRICTLY BEHIND the 3D Mandelbox in comp, poking through ONLY in open spaces!
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float2 uv1 = (uv - 0.5) * aspect.xy;",
    "    float r = length(uv1) + 0.0001;",
    "    float ang = atan2(uv1.y, uv1.x);",
    "    // 196.milk optical tan(z) laser dispersion warp!",
    "    float z = (0.35 + 0.65 * q5) * 18.0 * abs(uv1.x * uv1.y);",
    "    float2 rs = clamp(tan(z) * (uv1 / r), -1.8, 1.8);",
    "    float2 uvw = uv - rs * 0.0034 + float2(0.0, lum(GetBlur1(uv)) * 0.018);",
    "    float3 prev = GetPixel(frac(uvw)) - GetBlur2(frac(uvw)) * 0.04;",
    "    // 1. Sweeping 196-style Radial Club Laser Fan (rotates & splits on Mids + Hi-Hats!)",
    "    float fanRot = q11 * 0.55 + q15 * 0.4;",
    "    float rays6 = abs(sin((ang + fanRot) * 6.0));",
    "    float rays9 = abs(sin((ang - fanRot * 1.35) * 9.0));",
    "    float beam1 = (0.0045 / (rays6 * rays6 + 0.004)) * smoothstep(0.04, 0.28, r) * (0.45 + 0.95 * q7 + 0.35 * q4);",
    "    float beam2 = (0.0035 / (rays9 * rays9 + 0.005)) * smoothstep(0.06, 0.35, r) * (0.35 + 0.85 * q6 + 0.30 * q2);",
    "    // 2. Intersecting Scanning Laser Sheets (horizontal/diagonal club laser planes pulsing on Kicks!)",
    "    float scanY = abs(uv1.y - 0.34 * sin(q11 * 1.4 + uv1.x * 2.2));",
    "    float scanD = abs((uv1.x * cos(q11 * 0.7) + uv1.y * sin(q11 * 0.7)) - 0.22 * cos(q11 * 1.9));",
    "    float sheet1 = (0.0018 / (scanY * scanY + 0.0014)) * (0.30 + 0.95 * q5);",
    "    float sheet2 = (0.0016 / (scanD * scanD + 0.0015)) * (0.25 + 0.85 * q7);",
    "    // Cohesive vivid club-laser colors: glacier-cyan, bioluminescent viridian, burning crimson-magenta!",
    "    float3 lCol1 = lerp(float3(0.06, 0.92, 1.00), float3(0.04, 0.90, 0.44), 0.5 + 0.5 * sin(q15));",
    "    float3 lCol2 = lerp(float3(0.95, 0.06, 0.54), float3(1.00, 0.26, 0.04), 0.5 + 0.5 * cos(q15 * 0.8));",
    "    float3 lasers = lCol1 * (beam1 * 0.68 + sheet2 * 0.55) + lCol2 * (beam2 * 0.58 + sheet1 * 0.68);",
    "    // Clean fast trail decay -> pure #000000 between razor-sharp blazing laser beams!",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * 0.84 + lasers * 0.68 - (2.2 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: 3D CORNER-TURNING / VERTICAL-CLIMBING / 180-UTURN BURNING-GLASS MANDELBOX
#       + REAL 4-TAP SURFACE NORMALS & DICHROIC FRESNEL LASER REFLECTION
#       + BACKLIT 196 LASERS POKING STRICTLY THROUGH EMPTY ARCHWAYS & SPACES!
# ---------------------------------------------------------------------------
comp = [
    "float deGrid(float3 pos, float bScale, float minR2, float cf, float sf, out float trapCore, out float trapFold)",
    "{",
    "    // Seamless mirror-folded period-6 infinite Mandelbox metropolis cell in [-3, 3]^3",
    "    float3 qCell = abs(frac(pos * 0.083333 + 0.5) * 2.0 - 1.0) * 6.0 - 3.0;",
    "    // Full 3D orthogonal open street grid (X-avenue, Z-avenue, Y-cathedral shaft) + open intersection plazas!",
    "    float sZ = length(qCell.xy);",
    "    float sX = length(qCell.yz);",
    "    float sY = length(qCell.xz);",
    "    float sPlaza = length(qCell) - 0.45;",
    "    float openGrid = min(min(sZ, sX), min(sY, sPlaza));",
    "    float carve = 1.12 - openGrid;",
    "    float3 z = qCell;",
    "    float dr = 1.0;",
    "    trapCore = 100.0;",
    "    trapFold = 0.0;",
    "    [unroll]",
    "    for (int it = 0; it < 5; it++) {",
    "        float3 zPre = z;",
    "        z = clamp(z, -1.0, 1.0) * 2.0 - z;",
    "        trapFold += length(z - zPre) * 0.18;",
    "        float nx = z.x * cf - z.z * sf; float nz = z.x * sf + z.z * cf;",
    "        z.x = nx; z.z = nz;",
    "        float r2 = dot(z, z);",
    "        trapCore = min(trapCore, r2);",
    "        if (r2 < minR2) { float m = 1.0 / minR2; z *= m; dr *= m; }",
    "        else if (r2 < 1.0) { float m = 1.0 / r2; z *= m; dr *= m; }",
    "        z = z * bScale + qCell;",
    "        dr = dr * abs(bScale) + 1.0;",
    "    }",
    "    float deBox = (length(z) - 0.12) / abs(dr);",
    "    return max(deBox, carve);",
    "}",
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Gimbal-Lock-Free 3D Flight Camera Basis (handles 90-deg turns, vertical +/-Y climbs, and 180-deg U-turn!)",
    "    float3 ro = float3(q16, q17, q18);",
    "    float3 fwd = normalize(float3(q19, q20, q21));",
    "    float3 refUp = normalize(lerp(float3(0.0, 1.0, 0.0), float3(0.0, 0.0, 1.0), smoothstep(0.65, 0.95, abs(fwd.y))));",
    "    float3 rgt0 = normalize(cross(refUp, fwd));",
    "    float3 up0  = cross(fwd, rgt0);",
    "    float cr = cos(q22); float sr = sin(q22);",
    "    float3 rgt = rgt0 * cr + up0 * sr;",
    "    float3 upv = up0 * cr - rgt0 * sr;",
    "    float3 rd = normalize(fwd * 1.25 + rgt * scr.x + upv * scr.y);",
    "    float3 rd0 = rd;",
    "    float cf = cos(q10); float sf = sin(q10);",
    "    float bScale = q8; float minR2 = q9;",
    "    // 2. VOLUMETRIC BURNING-GLASS MANDELBOX RAYMARCHER (22 adaptive steps + primary hit capture for true normal!)",
    "    float t = 0.25;",
    "    float3 T = float3(1.0, 1.0, 1.0);",
    "    float3 accum = float3(0.0, 0.0, 0.0);",
    "    float bestW = 0.0;",
    "    float3 bestPos = ro + rd * 2.0;",
    "    float bestFold = 0.0;",
    "    float solidOcc = 0.0;",
    "    // Vivid saturated frequency-driven Mandelbox glass base (deep royal-amethyst / bioluminescent emerald / abyssal cyan!)",
    "    float3 basePal = float3(0.28, 0.02, 0.48) * q23 + float3(0.02, 0.42, 0.22) * q24 + float3(0.02, 0.36, 0.52) * q25;",
    "    float3 absSigma = lerp(float3(0.55, 0.16, 0.22), float3(0.20, 0.48, 0.18), 0.5 + 0.5 * sin(q15));",
    "    [loop]",
    "    for (int st = 0; st < 22; st++) {",
    "        float3 pos = ro + rd * t;",
    "        float tc, tf;",
    "        float de = deGrid(pos, bScale, minR2, cf, sf, tc, tf);",
    "        float ad = abs(de);",
    "        if (de > 0.22) {",
    "            t += de * 0.78;",
    "            if (t > 13.5) break;",
    "            continue;",
    "        }",
    "        float shell = exp(-ad * 115.0);",
    "        float halo  = exp(-ad * 26.0) * 0.15;",
    "        float dFade = exp(-t * 0.14);",
    "        solidOcc += shell * 1.45 + halo * 0.85;",
    "        if (shell * dFade > bestW) {",
    "            bestW = shell * dFade; bestPos = pos; bestFold = tf;",
    "        }",
    "        // Optical glass refraction bend on Low/Kicks!",
    "        if (ad < 0.06) {",
    "            float3 bend = sin(pos * 2.2 + float3(0.0, 2.1, 4.2));",
    "            rd = normalize(rd + bend * (q14 * shell * 0.24));",
    "        }",
    "        // INCANDESCENT BURNING COMBUSTION WAVE racing outward along the Mandelbox architecture on Kicks (q26)!",
    "        float burnWave = pow(0.5 + 0.5 * sin(t * 1.8 - q13 + tf * 1.5), 4.0);",
    "        float3 burnCol = lerp(float3(1.15, 0.18, 0.02), float3(0.98, 0.04, 0.58), 0.5 + 0.5 * sin(q15 + t * 0.45));",
    "        burnCol += float3(0.85, 0.48, 0.02) * pow(burnWave, 2.0) * (0.35 + 0.85 * q5);",
    "        // Vivid Dichroic Color-Shifting Glass Facets driven by 3D spatial fold phase + music!",
    "        float huePh = tf * 1.75 + q15 * 1.35 + t * 0.28;",
    "        float3 dichCol = lerp(float3(0.32, 0.02, 0.58), float3(0.02, 0.78, 0.38), 0.5 + 0.5 * sin(huePh));",
    "        dichCol = lerp(dichCol, float3(0.04, 0.78, 0.96), (0.5 + 0.5 * cos(huePh * 1.3)) * (0.35 + 0.65 * q7));",
    "        float coreMask  = exp(-tc * 3.6);",
    "        float ribMask   = smoothstep(0.55, 2.05, tf);",
    "        float glintMask = exp(-ad * 210.0) * (0.25 + 0.75 * ribMask);",
    "        float3 layer = (basePal * 0.85 + dichCol * (0.48 + 0.82 * q6)) * (shell * 0.58 + halo * 0.24);",
    "        layer += burnCol * (burnWave * q26 * shell * 1.45 + coreMask * (shell * 0.52 + halo * 0.18) * (0.35 + 0.95 * q5));",
    "        layer += float3(0.10, 0.92, 1.00) * glintMask * (0.24 + 1.15 * q7 + 0.28 * q4);",
    "        accum += T * layer * dFade * 0.52;",
    "        T *= exp(-absSigma * (shell * 0.85 + halo * 0.55));",
    "        if (dot(T, float3(0.33, 0.33, 0.33)) < 0.03) break;",
    "        t += max(0.078, ad * 0.72);",
    "        if (t > 13.5) break;",
    "    }",
    "    // 3. REAL 4-TAP TETRAHEDRON SURFACE NORMAL ON PRIMARY GLASS HIT -> TRUE FRESNEL & LASER REFLECTIONS!",
    "    if (bestW > 0.08) {",
    "        float eps = 0.018; float dc1, df1;",
    "        float d1 = deGrid(bestPos + float3( eps, -eps, -eps), bScale, minR2, cf, sf, dc1, df1);",
    "        float d2 = deGrid(bestPos + float3(-eps, -eps,  eps), bScale, minR2, cf, sf, dc1, df1);",
    "        float d3 = deGrid(bestPos + float3(-eps,  eps, -eps), bScale, minR2, cf, sf, dc1, df1);",
    "        float d4 = deGrid(bestPos + float3( eps,  eps,  eps), bScale, minR2, cf, sf, dc1, df1);",
    "        float3 N = normalize(float3(d1 - d2 - d3 + d4, -d1 - d2 + d3 + d4, -d1 + d2 - d3 + d4) + float3(0.0001, 0.0, 0.0));",
    "        float fres = pow(1.0 - saturate(abs(dot(N, rd0))), 2.6);",
    "        float3 R = reflect(rd0, N);",
    "        float2 reflUV = frac(0.5 + float2(dot(R, rgt), -dot(R, upv)) * 0.48);",
    "        float3 reflLaser = GetPixel(reflUV) + GetBlur1(reflUV) * 0.65;",
    "        float3 fresCol = lerp(float3(0.06, 0.86, 0.96), float3(0.96, 0.06, 0.58), 0.5 + 0.5 * sin(q15 * 1.4 + bestFold));",
    "        accum += (fresCol * fres * (0.48 + 0.68 * q6 + 0.55 * q7) + reflLaser * (0.52 + 0.85 * fres)) * bestW;",
    "    }",
    "    // 4. BACKLIT `196` LASER LIGHTSHOW STRICTLY BEHIND THE MANDELBOX — OCCLUDED BY WALLS, BLAZES ONLY THROUGH EMPTY SPACES!",
    "    float openSpace = exp(-solidOcc * 3.6);",
    "    float2 bgUV = frac(uv + (rd.xy - rd0.xy) * 0.35);",
    "    float3 bgWarp = GetPixel(bgUV) * 1.25 + GetBlur1(bgUV) * 0.95 + GetBlur2(bgUV) * 0.55;",
    "    float lAng1 = atan2(rd.y, rd.x) + q11 * 0.42;",
    "    float lAng2 = atan2(rd.y, rd.z) - q11 * 0.32;",
    "    float lRay1 = (0.0036 / (pow(sin(lAng1 * 5.0), 2.0) + 0.0022)) * (0.45 + 1.15 * q7 + 0.55 * q27);",
    "    float lRay2 = (0.0032 / (pow(sin(lAng2 * 7.0), 2.0) + 0.0024)) * (0.40 + 1.05 * q5 + 0.48 * q6);",
    "    float3 bgLaserCol = lerp(float3(0.06, 0.92, 1.00), float3(0.04, 0.88, 0.44), 0.5 + 0.5 * sin(q15)) * lRay1 * 0.62;",
    "    bgLaserCol += lerp(float3(0.96, 0.06, 0.54), float3(1.00, 0.24, 0.04), 0.5 + 0.5 * cos(q15)) * lRay2 * 0.58;",
    "    float3 bgTotal = bgWarp * 1.15 + bgLaserCol;",
    "    // Strict open-space gating: lasers ONLY poke through hollow archways & empty voids behind the Mandelbox!",
    "    float3 col = accum + T * openSpace * bgTotal;",
    "    float vig = 1.0 - 0.32 * dot(uv - 0.5, uv - 0.5);",
    "    ret = 1.0 - exp(-max(float3(0.0, 0.0, 0.0), col * vig) * 1.25);",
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
parts.extend(emit_block("warp_", warp, backtick=True))
parts.extend(emit_block("comp_", comp, backtick=True))

out_dir = pathlib.Path(args.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / args.out_name
out_path.write_text("\n".join(parts) + "\n", encoding="utf-8")
print(f"Wrote {out_path} ({len(parts)} lines)")
