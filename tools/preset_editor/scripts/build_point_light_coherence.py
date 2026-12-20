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

parser = argparse.ArgumentParser(description="Generate nx1_point_light_coherence_v0.milk (Domain V, Idea 14 — Johansson Biological-Motion & Coherent-Motion Horizon).")
default_dir = os.environ.get("POINTLIGHT_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("POINTLIGHT_OUT_NAME", "nx1_point_light_coherence_v0.milk")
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
    "b1n=0.000",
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
#   400..1935  : 512 particle entropy coordinates (ex, ey, ez), stride 3
#   2000..2511 : Stage 0 measured FFT inverse-gain table (48 kHz)
#   2600..4135 : 512 projected 2D screen positions + depth (sx, sy, depth), stride 3
#   4200..4711 : 512 per-particle lock thresholds (smooth wave-lock cascade!)
#
# Idea 14: Coherent-Motion Attentional Horizon (Johansson Biological Motion)
#   - 512 drifting twilight motes that dynamically phase-lock (coherence c in [0.06, 0.99])
#     into 4 completely distinct 3D moving organisms across a 128-beat (~60s) macro-cycle:
#       Act 0 (0..32):   Undulating 3D Swimming Bio-Manta (16 ribs x 32 wingspan points)
#       Act 1 (32..64):  4 Counter-Rotating Gyroscopic Astrolabe Gimbals
#       Act 2 (64..96):  Edge-to-Edge 3D Starling Murmuration Ribbon Wave
#       Act 3 (96..128): Twin Braided 3D Helical Double-Pendulum Tower
#   - Cohesive Nocturnal Palette:
#       * Unlocked entropy dust: smoked midnight amethyst
#       * Kicks (q5): surge coherence lock & glow inner spine in velvety dark wine-magenta
#       * Snares/Mids (q6): illuminate gossamer viridian-emerald Gestalt skeleton filaments (wavecode_1)!
#       * Hi-Hats (q7): spark glacier-cyan outer parallax vertices!
# ---------------------------------------------------------------------------

# Wave 0: 512 Point-Light Kinematogram Motes (dots, depth-shaded + frequency-tribe colored)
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
    "wavecode_0_r=0.200",
    "wavecode_0_g=0.800",
    "wavecode_0_b=0.860",
    "wavecode_0_a=0.920",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "b = 2600 + idx * 3;",
    "sx_p = gmegabuf(b); sy_p = gmegabuf(b + 1); dep = gmegabuf(b + 2);",
    # Exact verified Trap #13 coordinate mapping
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "thr = gmegabuf(4200 + idx);",
    "lk = max(0.0, min(1.0, (q14 - thr * 0.65) * 2.8));",
    "rib = int(idx / 32); col_i = idx - rib * 32;",
    "is_spine = below(abs(col_i - 15.5), 4.5);",
    "is_edge = above(abs(col_i - 15.5), 11.5);",
    # Unlocked = vivid smoked amethyst dust; Locked spine = dark wine-magenta (Kicks);
    # Locked body = bioluminescent viridian (Mids); Locked outer wingtips = glacier-cyan (Hi-Hats)!
    "cr_l = if(is_spine, 0.88 * (0.65 + 0.35 * q5), if(is_edge, 0.14, 0.12 + 0.30 * q5));",
    "cg_l = if(is_spine, 0.10 + 0.16 * q6, if(is_edge, 0.86 * (0.65 + 0.35 * q7), 0.72 * (0.60 + 0.40 * q6)));",
    "cb_l = if(is_spine, 0.62 * (0.65 + 0.35 * q5), if(is_edge, 0.94 * (0.65 + 0.35 * q7), 0.56 + 0.34 * q7));",
    "r = min(0.96, max(0.0, (0.48 * (1.0 - lk) + cr_l * lk) * dep));",
    "g = min(0.96, max(0.0, (0.24 * (1.0 - lk) + cg_l * lk) * dep));",
    "b = min(0.96, max(0.0, (0.76 * (1.0 - lk) + cb_l * lk) * dep));",
    "a = min(0.96, max(0.0, (0.68 + 0.28 * lk + 0.16 * q7 * is_edge) * dep));",
]

# Wave 1: Ephemeral Viridian-Emerald Gestalt Connective Skeleton (16 ribs x 32 pts = 512 pts, lines!)
#   Materializes ONLY as coherence crosses 45% + Mid/Snare swells, revealing the hidden kinematic bones!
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
    "wavecode_1_r=0.080",
    "wavecode_1_g=0.680",
    "wavecode_1_b=0.420",
    "wavecode_1_a=0.720",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "rib = int(idx / 32); k = idx - rib * 32;",
    "vis = band(above(k, 0), below(k, 31));",
    "b = 2600 + idx * 3;",
    "sx_p = gmegabuf(b); sy_p = gmegabuf(b + 1); dep = gmegabuf(b + 2);",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "gest = max(0.0, min(1.0, (q14 - 0.50) * 2.1));",
    "r = min(0.94, (0.08 + 0.56 * q5) * dep);",
    "g = min(0.94, (0.64 + 0.28 * q6 - 0.25 * q5) * dep);",
    "b = min(0.95, (0.46 + 0.42 * q7 + 0.18 * q5) * dep);",
    "a = min(0.72, max(0.0, vis * gest * (0.18 + 0.58 * q6 + 0.16 * q2) * dep));",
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
    "has_t = 0; prev_t = 0; t_elap = 0; kin_t = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0; coh_cur = 0.35;",
    # Initialize 512 entropy dust coordinates spread across the full 3D widescreen volume
    "i = 0;",
    "loop(512, "
    "h1 = sin(i * 12.9898 + 1.23) * 43758.5453; h1 = h1 - int(h1); "
    "h2 = sin(i * 78.233 + 4.56) * 29311.1234; h2 = h2 - int(h2); "
    "h3 = sin(i * 39.425 + 7.89) * 18421.7712; h3 = h3 - int(h3); "
    "gmegabuf(400 + i * 3)     = (h1 * 2.0 - 1.0) * 1.55; "
    "gmegabuf(400 + i * 3 + 1) = (h2 * 2.0 - 1.0) * 0.92; "
    "gmegabuf(400 + i * 3 + 2) = (h3 * 2.0 - 1.0) * 0.85; "
    "gmegabuf(4200 + i) = abs(sin(i * 2.39996)); "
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

pf = [
    "dt = if(has_t, max(0.0, min(0.05, time - prev_t)), 0.0);",
    "prev_t = time; has_t = 1; t_elap = t_elap + dt;",
    "q30 = aspectx; q31 = aspecty; q29 = pixelsx / max(1.0, pixelsy);",
    # 1. Flat time-domain silence gate (-77.2 dBFS)
    "time_rms = sqrt(reg00 / max(1, reg01));",
    "is_active = above(time_rms, 0.00005);",
    # 2. Calibrated 4-band total RMS + adaptive EMA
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
    # 3. Dedicated Instrument Transient Envelopes + 128-beat Macro-Clock
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat128 = beat_phase - int(beat_phase / 128.0) * 128.0;",
    "beat32 = beat128 - int(beat128 / 32.0) * 32.0;",
    "bar16 = int((beat128 - int(beat128 / 64.0) * 64.0) / 16.0);",
    "new_bar16 = bnot(equal(bar16, prev_bar16));",
    "prev_bar16 = bar16;",
    "kick_env = if(is_kick, 1.0, kick_env * exp(-dt * 7.2));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "e12 = 0.5 * (n1 + n2);",
    "snare_flux = max(0.0, e12 - prev_e12);",
    "prev_e12 = e12;",
    "snare_env = if(band(is_active, above(snare_flux, 0.20)), min(1.0, snare_flux * 2.5), snare_env * exp(-dt * 8.5));",
    "snare_env = if(is_active, snare_env, 0.0);",
    "hat_flux = max(0.0, n3 - prev_e3);",
    "prev_e3 = n3;",
    "hat_env = if(band(is_active, above(hat_flux, 0.16)), min(1.0, hat_flux * 3.0), hat_env * exp(-dt * 14.5));",
    "hat_env = if(is_active, hat_env, 0.0);",
    "q5 = kick_env; q6 = snare_env; q7 = hat_env;",
    # 4. Perceptual Coherence Ratio c in [0.06, 0.99]:
    #    Every 32-beat act builds out of entropy dust (beats 0..6), snaps to crisp biological lock (beats 6..26),
    #    and shatters back to drifting entropy dust (beats 26..32) right before the next organism forms!
    #    Live music kicks & low-end surge lock immediately!
    "env32 = min(1.0, max(0.0, (beat32 - 1.5) / 5.5)) * min(1.0, max(0.0, (30.5 - beat32) / 4.5));",
    "coh_tgt = if(is_active, min(0.99, max(0.08, 0.22 + 0.58 * env32 + 0.34 * sm0 + 0.22 * kick_env)), 0.08 + 0.90 * env32);",
    "coh_cur = coh_cur + (coh_tgt - coh_cur) * min(1.0, dt * 4.5);",
    "q14 = coh_cur;",
    "wash_env = if(band(is_active, above(coh_cur, 0.80) * is_kick), 1.0, wash_env * exp(-dt * 9.0));",
    "q15 = wash_env;",
    # 5. 4-Act Kinematic Archetype Selection (clean swap during the entropy shatter at beats 0, 32, 64, 96!):
    "act = int(beat128 / 32.0);",
    "is_a0 = equal(act, 0); is_a1 = equal(act, 1); is_a2 = equal(act, 2); is_a3 = equal(act, 3);",
    "kin_t = kin_t + dt * (1.15 + 1.10 * sm1 + 0.65 * snare_env);",
    "cam_y = t_elap * 0.22 + 0.35 * sin(beat128 * 0.04909);",
    "cam_p = 0.24 + 0.32 * sin(beat128 * 0.09817);",
    "c_yaw = cos(cam_y); s_yaw = sin(cam_y); c_pit = cos(cam_p); s_pit = sin(cam_p);",
    "q11 = t_elap; q12 = beat128;",
    # 6. Simulate all 512 Particles: Entropy Drift <-> Locked 3D Biological / Kinematic Skeleton!
    "i = 0;",
    "loop(512, "
    "eb = 400 + i * 3; "
    "ex = gmegabuf(eb); ey = gmegabuf(eb + 1); ez = gmegabuf(eb + 2); "
    # Smooth organic 3D entropy drift (wraps cleanly inside widescreen volume)
    "ex = ex + dt * (0.14 * sin(ey * 2.8 + t_elap * 0.5 + i * 0.1) + 0.06 * cos(i)); "
    "ey = ey + dt * (0.12 * cos(ex * 2.4 - t_elap * 0.4 + i * 0.2) + 0.04 * sin(i)); "
    "ez = ez + dt * (0.12 * sin(ex * 1.9 + ey * 2.1 + t_elap * 0.3)); "
    "ex = if(above(ex, 1.65), ex - 3.30, if(below(ex, -1.65), ex + 3.30, ex)); "
    "ey = if(above(ey, 1.00), ey - 2.00, if(below(ey, -1.00), ey + 2.00, ey)); "
    "ez = if(above(ez, 0.90), ez - 1.80, if(below(ez, -0.90), ez + 1.80, ez)); "
    "gmegabuf(eb) = ex; gmegabuf(eb + 1) = ey; gmegabuf(eb + 2) = ez; "
    # Parametric indices: 16 ribs (u_n in [-1,1]) x 32 nodes per rib (v_n in [-1,1])
    "rib = int(i / 32); k = i - rib * 32; "
    "u_n = (rib / 15.0) * 2.0 - 1.0; v_n = (k / 31.0) * 2.0 - 1.0; "
    # Act 0: Johansson Swimming Bio-Manta (broad sweeping wings + traveling sinusoidal propulsion wave!)
    "wing_env = max(0.08, 1.0 - 0.85 * u_n * u_n); "
    "mx0 = v_n * (0.95 * wing_env + 0.18 * (1.0 - abs(u_n))); "
    "my0 = u_n * 0.72 + 0.10 * sin(v_n * 2.4 - kin_t * 2.2); "
    "mz0 = 0.34 * sin(u_n * 2.8 - kin_t * 2.6) * (0.35 + 0.65 * abs(v_n)) + 0.18 * cos(v_n * 3.1 - kin_t * 2.2) * wing_env; "
    # Act 1: 4 Counter-Rotating Gyroscopic Astrolabe Gimbals (4 groups of 4 ribs each!)
    "gid = int(rib / 4); ga = (k / 31.0) * 6.2831853 + (rib - gid * 4) * 0.08; "
    "gr = 0.28 + gid * 0.22; "
    "gt = kin_t * (0.85 - gid * 0.42) * if(equal(gid - int(gid / 2) * 2, 0), 1.0, -1.0); "
    "gx_r = gr * cos(ga); gy_r = gr * sin(ga); "
    "mx1 = gx_r * cos(gt) - gy_r * sin(gt) * cos(gid * 0.9); "
    "my1 = gy_r * cos(gid * 0.9) * cos(gt * 0.7) + gx_r * sin(gt) * 0.5; "
    "mz1 = gy_r * sin(gid * 0.9 + gt * 0.5) + gx_r * sin(gt) * 0.4; "
    # Act 2: Edge-to-Edge 3D Starling Murmuration Ribbon Wave
    "ang_m = v_n * 3.14159265 + u_n * 0.85; "
    "mx2 = 1.18 * sin(ang_m + kin_t * 0.55) + 0.22 * u_n * cos(ang_m * 2.0 - kin_t * 0.9); "
    "my2 = 0.58 * sin(ang_m * 2.0 - kin_t * 0.80) + 0.24 * u_n * sin(ang_m + kin_t * 0.7); "
    "mz2 = 0.48 * cos(ang_m * 3.0 + kin_t * 0.65) + 0.20 * u_n; "
    # Act 3: Twin Braided 3D Helical Double-Pendulum Tower
    "h_s = if(below(rib, 8), 1.0, -1.0); "
    "h_th = v_n * 6.2831853 + kin_t * 1.1 * h_s + (rib - int(rib / 8) * 8) * 0.24; "
    "h_rad = (0.34 + 0.26 * abs(cos(v_n * 2.2 + kin_t * 0.6))) * (1.0 + 0.14 * kick_env); "
    "mx3 = h_rad * cos(h_th) + 0.28 * h_s * sin(v_n * 1.6 - kin_t * 0.7); "
    "my3 = v_n * 0.78; "
    "mz3 = h_rad * sin(h_th) + 0.20 * cos(h_th * 2.0); "
    "kx = is_a0 * mx0 + is_a1 * mx1 + is_a2 * mx2 + is_a3 * mx3; "
    "ky = is_a0 * my0 + is_a1 * my1 + is_a2 * my2 + is_a3 * my3; "
    "kz = is_a0 * mz0 + is_a1 * mz1 + is_a2 * mz2 + is_a3 * mz3; "
    # Smooth individual particle lock cascade driven by coherence q14
    "thr = gmegabuf(4200 + i); "
    "lk = max(0.0, min(1.0, (coh_cur - thr * 0.58) * 2.4)); "
    "lk = lk * lk * (3.0 - 2.0 * lk); "
    "px3 = ex * (1.0 - lk) + kx * lk; "
    "py3 = ey * (1.0 - lk) + ky * lk; "
    "pz3 = ez * (1.0 - lk) + kz * lk; "
    # 3D camera yaw + pitch + perspective projection (NEVER shadow MilkDrop's built-in cy/sy!)
    "rx1 = px3 * c_yaw - pz3 * s_yaw; rz1 = px3 * s_yaw + pz3 * c_yaw; "
    "ry2 = py3 * c_pit - rz1 * s_pit; rz2 = py3 * s_pit + rz1 * c_pit; "
    "persp = 2.8 / max(1.1, 2.8 - rz2); "
    "pb = 2600 + i * 3; "
    "gmegabuf(pb)     = rx1 * persp * 0.84; "
    "gmegabuf(pb + 1) = ry2 * persp * 0.84; "
    "gmegabuf(pb + 2) = 0.36 + 0.64 * max(0.0, min(1.0, (rz2 + 1.0) / 2.0)); "
    "i = i + 1;);",
]

# warp: crisp 4-tap GetPixel motion-parallax persistence trails (silky biological wake, zero fog!)
warp = [
    "shader_body",
    "{",
    "    float2 px1 = texsize.zw * 1.3;",
    "    float3 p0 = GetPixel(uv);",
    "    float3 p4 = 0.25 * (GetPixel(uv + float2(px1.x, px1.y)) + GetPixel(uv + float2(-px1.x, px1.y)) + GetPixel(uv + float2(px1.x, -px1.y)) + GetPixel(uv + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.35);",
    "    float dec = 0.80 + 0.08 * q14;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.2 / 255.0));",
    "}",
]

# comp: Moody Volumetric Twilight Perceptual Horizon + Coherence Gestalt Aura + Crisp Kinetic Points!
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float radP = length(p);",
    "    // 1. Gloomy volumetric twilight fog (midnight amethyst <-> deep abyssal teal, breathes with coherence q14!)",
    "    float3 nA = tex3D(sampler_noisevol_hq, float3(p * 0.42 + float2(q11 * 0.025, -q11 * 0.015), q11 * 0.03)).xyz;",
    "    float3 nB = tex3D(sampler_noisevol_hq, float3(p * 0.95 - float2(q11 * 0.018, q11 * 0.022), q11 * 0.045)).xyz;",
    "    float fog = smoothstep(0.22, 0.88, nA.x * 0.65 + nB.y * 0.35);",
    "    float3 bgEnt = float3(0.036, 0.014, 0.078);",  # Moody midnight amethyst in entropy state
    "    float3 bgLok = float3(0.012, 0.068, 0.062);",  # Bioluminescent dark viridian-teal when organism locks!
    "    float3 bgCol = lerp(bgEnt, bgLok, q14 * 0.78);",
    "    float horizon = exp(-p.y * p.y * 2.2) * 0.55 + 0.45 * (1.0 - smoothstep(0.3, 1.65, radP));",
    "    float3 col = bgCol * (0.28 + 0.82 * fog) * horizon;",
    "    // Subtle dark wine-magenta perceptual pulse when coherence crosses 80% on kicks!",
    "    col += float3(0.085, 0.012, 0.062) * q15 * (1.0 - smoothstep(0.2, 1.4, radP));",
    "    // 2. Composite crisp 512 kinetic motes + viridian Gestalt filaments from warp (zero muddy blur distortion!)",
    "    float3 pts = GetPixel(uv);",
    "    float3 glow = GetBlur1(uv);",
    "    col += pts * (1.28 + 0.25 * q7) + glow * (0.55 + 0.35 * q6);",
    "    float vig = 1.0 - 0.35 * dot(uv - 0.5, uv - 0.5);",
    "    ret = 1.0 - exp(-max(float3(0.0, 0.0, 0.0), col * vig) * 1.28);",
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
