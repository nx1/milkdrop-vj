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

parser = argparse.ArgumentParser(description="Generate nx1_point_light_coherence_v1.milk (Twin Intertwined Kinetic Organisms + Rising Alchemical Flames & Spectral Color Morphing).")
default_dir = os.environ.get("POINTLIGHT_V1_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("POINTLIGHT_V1_OUT_NAME", "nx1_point_light_coherence_v1.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# b1n=0.000 so warp's thermal flame buoyancy + comp's dual-flame blackbody color grading have ZERO grey fog!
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
# Multi-Channel Thermal Flame Architecture:
#   - 512 particles split into TWO INTERTWINED 3D ORGANISMS:
#       * Organism A (indices   0..255, 8 ribs x 32 pts): writes thermal heat into R channel of warp!
#       * Organism B (indices 256..511, 8 ribs x 32 pts): writes thermal heat into G channel of warp!
#       * Hi-Hat ember sparks & braided crossing crests:  write crisp sparks into B channel of warp!
#   - warp runs REAL UPWARD THERMAL BUOYANCY + CURL-NOISE FLAME TONGUE ADVECTION on all 3 channels,
#     so both organisms trail living upward-licking flames, smoky embers, and braided fire wakes!
#   - comp runs a DYNAMIC DUAL-FLAME BLACKBODY / ALCHEMICAL LUT that continuously shifts both
#     organisms' flame color chemistry with frequency dominance & the 128-beat cycle:
#       * Low/Kick surges  -> Organism A burns deep crimson-volcanic fire -> molten ember-gold;
#                             Organism B burns velvety nocturnal wine-magenta -> amethyst flame!
#       * Mid/Snare surges -> Organism B erupts into alchemical Greek-fire viridian-emerald -> cyan;
#                             Organism A shifts into smoldering burnt-orchid & dark copper-crimson!
#       * Hi-Hat bursts    -> Crisp pale-gold & glacier-cyan embers spark along rising flame tips!
#   - 128-Beat (~60 s) 4-Act Intertwined Duets:
#       Act 0 (0..32):   Twin Yin-Yang Banking Bio-Mantas weaving through each other's flame wakes!
#       Act 1 (32..64):  Spinning Gyroscopic Astrolabe Cage (A) + Flaming Phoenix Ribbon (B) threading its core!
#       Act 2 (64..96):  Twin Braided Caduceus Murmuration Serpents spanning edge-to-edge!
#       Act 3 (96..128): Counter-Wound Twin Fire-Vortex Helical Spires!
#
# gmegabuf layout:
#   400..1935  : 512 entropy cinder coordinates (ex, ey, ez), stride 3
#   2000..2511 : Stage 0 measured FFT inverse-gain table (48 kHz)
#   2600..4135 : 512 projected 2D screen positions + depth (sx, sy, depth), stride 3
#   4200..4711 : 512 per-particle lock cascade thresholds
# ---------------------------------------------------------------------------

# Wave 0: 512 Rising Cinder & Organism Ember Motes (R=Organism A heat, G=Organism B heat, B=Hi-hat ember sparks!)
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
    "wavecode_0_r=0.900",
    "wavecode_0_g=0.900",
    "wavecode_0_b=0.900",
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
    "is_B = above(idx, 255);",
    "is_A = 1.0 - is_B;",
    "rib = int(idx / 32); k = idx - rib * 32;",
    "is_tip = above(abs(k - 15.5), 11.5);",
    "thr = gmegabuf(4200 + idx);",
    "lk = max(0.0, min(1.0, (q14 - thr * 0.62) * 2.6));",
    # Channel-encoded thermal emission into warp: R=Organism A fire, G=Organism B fire, B=Hi-Hat ember spark!
    "r = min(0.96, is_A * (0.55 + 0.42 * lk + 0.25 * q5) * dep);",
    "g = min(0.96, is_B * (0.55 + 0.42 * lk + 0.25 * q6) * dep);",
    "b = min(0.96, (0.14 + 0.82 * q7 * (0.35 + 0.65 * is_tip)) * dep);",
    "a = min(0.96, max(0.0, (0.64 + 0.32 * lk) * dep));",
]

# Wave 1: Twin Braided Luminous Skeletal Ribbons (16 ribs x 32 pts = 512 pts, lines — R=Org A, G=Org B!)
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
    "wavecode_1_r=0.900",
    "wavecode_1_g=0.900",
    "wavecode_1_b=0.500",
    "wavecode_1_a=0.780",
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
    "is_B = above(idx, 255);",
    "is_A = 1.0 - is_B;",
    # Only draw skeletal connecting ribbons once particles are strongly locked (q14 > 0.68) — prevents mid-chaos hairball blowout!
    "gest = max(0.0, min(1.0, (q14 - 0.68) * 3.2));",
    "r = min(0.92, is_A * (0.62 + 0.28 * q5) * dep);",
    "g = min(0.92, is_B * (0.62 + 0.28 * q6) * dep);",
    "b = min(0.86, (0.08 + 0.55 * q7) * dep);",
    "a = min(0.64, max(0.0, vis * gest * (0.24 + 0.42 * if(is_A, q5 + 0.32 * q1, q6 + 0.32 * q2)) * dep));",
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
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0; coh_cur = 0.40;",
    "pal_phase = 0.0;",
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
    # 4. Perceptual Coherence Lock Ratio q14 + Dynamic Flame Color-Chemistry Shift (q16, q17)!
    "env32 = min(1.0, max(0.0, (beat32 - 1.5) / 5.0)) * min(1.0, max(0.0, (30.5 - beat32) / 4.0));",
    "coh_tgt = if(is_active, min(0.99, max(0.10, 0.24 + 0.56 * env32 + 0.34 * sm0 + 0.24 * kick_env)), 0.10 + 0.88 * env32);",
    "coh_cur = coh_cur + (coh_tgt - coh_cur) * min(1.0, dt * 4.8);",
    "q14 = coh_cur;",
    "wash_env = if(band(is_active, above(coh_cur, 0.78) * is_kick), 1.0, wash_env * exp(-dt * 9.0));",
    "q15 = wash_env;",
    # Flame palette chemistry glides smoothly across the 128-beat cycle & reacts to Mid/Low balance!
    "pal_phase = beat128 * 0.04909 + 0.55 * (sm1 + sm2 - sm0);",
    "q16 = 0.5 + 0.5 * sin(pal_phase);",  # 0=Volcanic Fire & Amethyst-Magenta, 1=Alchemical Viridian Wildfire & Orchid!
    "q17 = 0.5 + 0.5 * cos(pal_phase * 0.75 + 0.8);",
    # 5. 4-Act Intertwined Twin-Organism Choreography (NEVER shadow MilkDrop's cy/sy!)
    "act = int(beat128 / 32.0);",
    "is_a0 = equal(act, 0); is_a1 = equal(act, 1); is_a2 = equal(act, 2); is_a3 = equal(act, 3);",
    "kin_t = kin_t + dt * (1.20 + 1.15 * sm1 + 0.70 * snare_env);",
    "cam_y = t_elap * 0.20 + 0.35 * sin(beat128 * 0.04909);",
    "cam_p = 0.22 + 0.28 * sin(beat128 * 0.09817);",
    "c_yaw = cos(cam_y); s_yaw = sin(cam_y); c_pit = cos(cam_p); s_pit = sin(cam_p);",
    "q11 = t_elap; q12 = beat128;",
    # 6. Simulate all 512 Particles: Rising Thermal Cinders <-> Twin Intertwined 3D Creatures (Org A & Org B)!
    "i = 0;",
    "loop(512, "
    "eb = 400 + i * 3; "
    "ex = gmegabuf(eb); ey = gmegabuf(eb + 1); ez = gmegabuf(eb + 2); "
    # Rising thermal cinder drift (gentle upward buoyancy in entropy state!)
    "ex = ex + dt * (0.14 * sin(ey * 2.8 + t_elap * 0.6 + i * 0.1)); "
    "ey = ey + dt * (0.18 + 0.12 * cos(ex * 2.4 - t_elap * 0.5 + i * 0.2)); "
    "ez = ez + dt * (0.12 * sin(ex * 1.9 + ey * 2.1 + t_elap * 0.35)); "
    "ex = if(above(ex, 1.65), ex - 3.30, if(below(ex, -1.65), ex + 3.30, ex)); "
    "ey = if(above(ey, 1.05), ey - 2.10, if(below(ey, -1.05), ey + 2.10, ey)); "
    "ez = if(above(ez, 0.90), ez - 1.80, if(below(ez, -0.90), ez + 1.80, ez)); "
    "gmegabuf(eb) = ex; gmegabuf(eb + 1) = ey; gmegabuf(eb + 2) = ez; "
    # Organism split: idx 0..255 = Organism A (s_org = +1), idx 256..511 = Organism B (s_org = -1)
    "is_B = above(i, 255); s_org = if(is_B, -1.0, 1.0); "
    "l_idx = i - is_B * 256; "
    "rib = int(l_idx / 32); k = l_idx - rib * 32; "
    "u_n = (rib / 7.0) * 2.0 - 1.0; v_n = (k / 31.0) * 2.0 - 1.0; "
    # ACT 0: Twin Yin-Yang Banking Bio-Mantas braiding in figure-8 orbits through each other's flame wakes!
    "wing = max(0.08, 1.0 - 0.82 * u_n * u_n); "
    "orb_a = kin_t * 0.55 + if(is_B, 3.14159265, 0.0); "
    "cx_m = 0.52 * sin(orb_a); cy_m = 0.26 * sin(orb_a * 2.0); cz_m = 0.44 * cos(orb_a); "
    "mx0 = cx_m + v_n * (0.64 * wing + 0.14) * cos(orb_a * 0.5) - s_org * 0.16 * sin(u_n * 2.2 - kin_t * 2.5); "
    "my0 = cy_m + u_n * 0.48 + 0.14 * sin(v_n * 2.6 - kin_t * 2.4 * s_org); "
    "mz0 = cz_m + 0.26 * sin(u_n * 3.0 - kin_t * 2.8) * (0.35 + 0.65 * abs(v_n)) + 0.14 * cos(v_n * 3.2 - kin_t * 2.3) * wing; "
    # ACT 1: Spinning 3-Ring Gyroscopic Astrolabe Cage (Org A) + Undulating Phoenix Fire-Ribbon (Org B) threading right through it!
    "gid = int(rib / 3); ga = (k / 31.0) * 6.2831853 + (rib - gid * 3) * 0.09; "
    "gr = 0.42 + gid * 0.26; gt = kin_t * (0.90 - gid * 0.45) * if(equal(gid, 1), -1.0, 1.0); "
    "ax1 = gr * cos(ga) * cos(gt) - gr * sin(ga) * sin(gt) * cos(gid * 1.05); "
    "ay1 = gr * sin(ga) * cos(gid * 1.05) * cos(gt * 0.7) + gr * cos(ga) * sin(gt) * 0.5; "
    "az1 = gr * sin(ga) * sin(gid * 1.05 + gt * 0.5) + gr * cos(ga) * sin(gt) * 0.4; "
    # Org B Phoenix ribbon threading figure-8 through the cage!
    "ph_b = v_n * 3.14159265 + kin_t * 0.95; "
    "bx1 = 1.05 * sin(ph_b) + 0.14 * u_n * cos(ph_b * 2.0); "
    "by1 = 0.52 * sin(ph_b * 2.0) + 0.16 * u_n; "
    "bz1 = 0.56 * cos(ph_b) + 0.14 * u_n * sin(ph_b * 3.0); "
    "mx1 = if(is_B, bx1, ax1); my1 = if(is_B, by1, ay1); mz1 = if(is_B, bz1, az1); "
    # ACT 2: Twin Braided Caduceus Murmuration Serpents weaving edge-to-edge!
    "ang_c = v_n * 4.2 + kin_t * 0.85 * s_org; "
    "mx2 = v_n * 1.32 + 0.18 * sin(ang_c * 2.0 + u_n); "
    "my2 = 0.46 * sin(ang_c + if(is_B, 3.14159265, 0.0)) + 0.16 * u_n * cos(ang_c); "
    "mz2 = 0.46 * cos(ang_c + if(is_B, 3.14159265, 0.0)) + 0.16 * u_n * sin(ang_c); "
    # ACT 3: Counter-Wound Twin Fire-Vortex Helical Spires!
    "h_th = v_n * 7.5 + kin_t * 1.25 * s_org + u_n * 0.55; "
    "h_r = (0.30 + 0.34 * (0.5 + 0.5 * cos(v_n * 2.4 + kin_t * 0.7 * s_org))) * (1.0 + 0.14 * kick_env); "
    "mx3 = h_r * cos(h_th) + 0.24 * s_org * sin(v_n * 2.0 - kin_t * 0.8); "
    "my3 = v_n * 0.82; "
    "mz3 = h_r * sin(h_th) + 0.22 * s_org * cos(v_n * 2.0 - kin_t * 0.8); "
    "kx = is_a0 * mx0 + is_a1 * mx1 + is_a2 * mx2 + is_a3 * mx3; "
    "ky = is_a0 * my0 + is_a1 * my1 + is_a2 * my2 + is_a3 * my3; "
    "kz = is_a0 * mz0 + is_a1 * mz1 + is_a2 * mz2 + is_a3 * mz3; "
    "thr = gmegabuf(4200 + i); "
    "lk = max(0.0, min(1.0, (coh_cur - thr * 0.56) * 2.4)); "
    "lk = lk * lk * (3.0 - 2.0 * lk); "
    "px3 = ex * (1.0 - lk) + kx * lk; "
    "py3 = ey * (1.0 - lk) + ky * lk; "
    "pz3 = ez * (1.0 - lk) + kz * lk; "
    "rx1 = px3 * c_yaw - pz3 * s_yaw; rz1 = px3 * s_yaw + pz3 * c_yaw; "
    "ry2 = py3 * c_pit - rz1 * s_pit; rz2 = py3 * s_pit + rz1 * c_pit; "
    "persp = 2.8 / max(1.1, 2.8 - rz2); "
    "pb = 2600 + i * 3; "
    "gmegabuf(pb)     = rx1 * persp * 0.84; "
    "gmegabuf(pb + 1) = ry2 * persp * 0.84; "
    "gmegabuf(pb + 2) = 0.38 + 0.62 * max(0.0, min(1.0, (rz2 + 1.0) / 2.0)); "
    "i = i + 1;);",
]

# ---------------------------------------------------------------------------
# warp: REAL RISING THERMAL BUOYANCY & CURL-NOISE FLAME TONGUE ADVECTION!
#   Samples slightly below (+uv.y in screen UV where y=0 is top, y=1 is bottom!) so flames
#   and glowing embers rise organically upward with curling turbulent tongues!
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    // Curl-noise turbulent flame licks rising upward (+uv.y samples from below -> visually rises UP!)",
    "    float2 n1 = tex2D(sampler_noise_mq, uv * float2(3.2, 2.2) + float2(q11 * 0.04, q11 * 0.34)).xy - 0.5;",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * float2(6.5, 4.5) + float2(-q11 * 0.07, q11 * 0.58)).xy - 0.5;",
    "    float2 curl = n1 * 0.0056 + n2 * 0.0028;",
    "    float rise = 0.0052 + 0.0048 * q5 + 0.0024 * q1;",
    "    float2 uv_f = uv + float2(curl.x * (1.15 + 0.75 * q6), rise + curl.y * 0.60);",
    "    // Smooth 4-tap GetPixel thermal diffusion (silky organic flame wisps, ZERO comb rungs, ZERO b1n fog!)",
    "    float2 px1 = texsize.zw * 1.6;",
    "    float3 p0 = GetPixel(uv_f);",
    "    float3 p4 = 0.25 * (GetPixel(uv_f + float2(px1.x, px1.y)) + GetPixel(uv_f + float2(-px1.x, px1.y)) + GetPixel(uv_f + float2(px1.x, -px1.y)) + GetPixel(uv_f + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.45);",
    "    // Independent flame cooling rates: Org A fire (R) & Org B fire (G) linger into lush rising tongues; Hi-Hat sparks (B) snap fast!",
    "    float3 dec = float3(0.90 + 0.03 * q1, 0.89 + 0.03 * q2, 0.75 + 0.06 * q7);",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.4 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: DYNAMIC DUAL-FLAME BLACKBODY / ALCHEMICAL COLOR-MORPHING SHADER!
#   Reads independent rising flame density fields R (Organism A), G (Organism B), B (Hi-Hat Sparks)
#   and maps them through two continuously shifting fire/spectral palettes over moody volumetric hearth smoke!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Moody dark volumetric hearth smoke (deep obsidian-amethyst / dark ember ash, NOT flat black!)",
    "    float3 smk = tex3D(sampler_noisevol_hq, float3(p * 0.50 + float2(0.0, -q11 * 0.09), q11 * 0.035)).xyz;",
    "    float3 smkCol = lerp(float3(0.036, 0.010, 0.048), float3(0.012, 0.042, 0.052), q16);",
    "    float3 col = smkCol * smoothstep(0.24, 0.88, smk.x) * (0.45 + 0.55 * (1.0 - smoothstep(0.25, 1.55, length(p))));",
    "    // 2. Sample rising thermal flame densities (crisp core + soft radiative flame halo)",
    "    float3 fRaw = GetPixel(uv);",
    "    float3 fHalo = GetBlur1(uv);",
    "    float hA = saturate(fRaw.r * 1.15 + fHalo.r * 0.58);",
    "    float hB = saturate(fRaw.g * 1.15 + fHalo.g * 0.58);",
    "    float hS = saturate(fRaw.b * 1.25 + fHalo.b * 0.42);",
    "    // 3. ORGANISM A FLAME LUT — continuously morphs between Volcanic Crimson-Ember Fire <-> Deep Orchid-Crimson Alchemical Fire!",
    "    //    Low heat -> dark crimson/plum smoke; Mid heat -> burnt amber/wine-magenta; Peak core -> molten gold / bright orchid!",
    "    float3 fA_volc = hA * float3(0.95, 0.14, 0.03) + pow(hA, 2.2) * float3(0.65, 0.48, 0.08);",
    "    float3 fA_orch = hA * float3(0.68, 0.06, 0.44) + pow(hA, 2.2) * float3(0.45, 0.18, 0.62);",
    "    float3 colA = lerp(fA_volc, fA_orch, q16 * 0.85);",
    "    // 4. ORGANISM B FLAME LUT — continuously morphs between Nocturnal Amethyst-Cyan Fire <-> Greek-Fire Bioluminescent Viridian Flame!",
    "    float3 fB_cyan = hB * float3(0.18, 0.08, 0.62) + pow(hB, 2.0) * float3(0.12, 0.68, 0.78);",
    "    float3 fB_viri = hB * float3(0.03, 0.46, 0.24) + pow(hB, 2.0) * float3(0.12, 0.74, 0.62);",
    "    float3 colB = lerp(fB_cyan, fB_viri, q17 * 0.88);",
    "    // 5. Energy-conserving Braided Interaction Plasma (rich jewel blending, NEVER clips to harsh white!)",
    "    float braid = saturate(hA * hB * 2.2);",
    "    float3 braidCol = lerp(float3(0.62, 0.16, 0.68), float3(0.14, 0.72, 0.64), q16) * braid * 0.55;",
    "    // 6. Hi-Hat Rising Ember Sparks (hS): crisp pale glacier-cyan / molten copper glints on flame tips!",
    "    float3 sparkCol = lerp(float3(0.86, 0.44, 0.12), float3(0.14, 0.80, 0.90), q16) * hS * (0.35 + 0.62 * q7);",
    "    col += max(colA, colB) + 0.35 * min(colA, colB) + braidCol + sparkCol;",
    "    // Restrained dark volcanic-plum wash on high-coherence kicks (0.0 in silence) + vignette",
    "    col += lerp(float3(0.068, 0.012, 0.022), float3(0.042, 0.010, 0.068), q16) * q15;",
    "    float vig = 1.0 - 0.34 * dot(uv - 0.5, uv - 0.5);",
    "    ret = 1.0 - exp(-max(float3(0.0, 0.0, 0.0), col * vig) * 1.24);",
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
