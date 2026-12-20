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

parser = argparse.ArgumentParser(description="Generate nx1_predictive_error_v0.milk (Domain V, Idea 15 — Friston Free-Energy Predictive-Coding Surprise Field).")
default_dir = os.environ.get("PREDERR_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PREDERR_OUT_NAME", "nx1_predictive_error_v0.milk")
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
# gmegabuf layout:
#   400..655   : Live 16-beat (64 sixteenth-note slot) 4-band Bayesian Expectation Template
#                E_hat[slot * 4 + band] continuously learned via EMA from the live track!
#   2000..2511 : Stage 0 measured FFT inverse-gain table (48 kHz)
#
# Idea 15: Friston Free-Energy Predictive-Coding Surprise Field
#   - Computes real-time Bayesian prediction error eps_b = |E_b(t) - E_hat_b(t mod 16 beats)|:
#       * Steady groove (eps ~ 0) -> serene, moody, deeply symmetric midnight-amethyst & abyssal-teal lattice!
#       * Low Surprise  (q5)      -> radial fault-line shear + dark wine-magenta pressure waves!
#       * Mid Surprise  (q6)      -> asymmetric harmonic twist + bioluminescent viridian-emerald ribbons!
#       * High Surprise (q7)      -> razor-sharp glacier-cyan crystalline residual filaments!
#   - 128-Beat (~60 s) 4-Act Cognitive Symmetry Metamorphosis:
#       Act 0 (0..32):   6-Fold Hexagonal Bayesian Equilibrium Web
#       Act 1 (32..64):  Competing Bipolar Hypotheses (twin wrestling phase poles)
#       Act 2 (64..96):  10-Fold Penrose Quasicrystal (aperiodic cognitive order!)
#       Act 3 (96..128): Log-Spiral Recursive Equilibrium (draws residual errors inward to calm!)
# ---------------------------------------------------------------------------

# Shape 0: Instanced Surprise Fracture Echoes (num_inst=12, channel-separated R=LowErr, G=MidErr, B=HighErr)
shape0_cfg = [
    "shapecode_0_enabled=1",
    "shapecode_0_sides=10",
    "shapecode_0_additive=1",
    "shapecode_0_thickOutline=1",
    "shapecode_0_textured=0",
    "shapecode_0_num_inst=12",
    "shapecode_0_x=0.500",
    "shapecode_0_y=0.500",
    "shapecode_0_rad=0.120",
    "shapecode_0_ang=0.000",
    "shapecode_0_tex_ang=0.000",
    "shapecode_0_tex_zoom=1.000",
    "shapecode_0_r=0.000",
    "shapecode_0_g=0.000",
    "shapecode_0_b=0.000",
    "shapecode_0_a=0.000",
    "shapecode_0_r2=0.000",
    "shapecode_0_g2=0.000",
    "shapecode_0_b2=0.000",
    "shapecode_0_a2=0.000",
    "shapecode_0_border_r=0.950",
    "shapecode_0_border_g=0.950",
    "shapecode_0_border_b=0.950",
    "shapecode_0_border_a=0.000",
]
shape0_pf = [
    "id = instance;",
    "grp = int(id / 4);",  # 0=Low surprise, 1=Mid surprise, 2=High surprise
    "k = id - grp * 4;",
    "ang_s = k * 1.570796 + q11 * (0.45 + grp * 0.35) + grp * 0.52;",
    "dist_s = (0.08 + 0.14 * grp) + 0.16 * sin(q11 * 1.1 + id);",
    "x = 0.5 + dist_s * cos(ang_s) / max(1.0, q29);",
    "y = 0.5 + dist_s * sin(ang_s);",
    "sides = if(equal(grp, 0), 6, if(equal(grp, 1), 5, 3));",
    "ang = ang_s + q11 * 1.4;",
    "err_v = if(equal(grp, 0), q5, if(equal(grp, 1), q6, q7));",
    "rad = 0.04 + 0.16 * err_v;",
    "r = equal(grp, 0) * 0.92; g = equal(grp, 1) * 0.92; b = equal(grp, 2) * 0.95;",
    "r2 = 0.0; g2 = 0.0; b2 = 0.0;",
    "border_r = r; border_g = g; border_b = b;",
    "a = 0.04 * err_v; a2 = 0.0;",
    "border_a = min(0.90, max(0.0, (err_v - 0.18) * 1.15));",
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
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0;",
    "err_lo = 0.0; err_mid = 0.0; err_hi = 0.0; free_energy = 0.0; wash_env = 0.0;",
    # Initialize 64-slot 16-beat Bayesian expectation memory to neutral prior 0.35
    "i = 0; loop(256, gmegabuf(400 + i) = 0.35; i = i + 1;);",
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
    "q29 = pixelsx / max(1.0, pixelsy);",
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
    "r0 = max(0.0, min(1.0, (n0 - 0.38) / 1.25));",
    "r1 = max(0.0, min(1.0, (n1 - 0.38) / 1.25));",
    "r2 = max(0.0, min(1.0, (n2 - 0.38) / 1.25));",
    "r3 = max(0.0, min(1.0, (n3 - 0.38) / 1.25));",
    "atk = min(1.0, dt * 30.0); rel = min(1.0, dt * 6.5);",
    "sm0 = sm0 + (r0 - sm0) * if(above(r0, sm0), atk, rel);",
    "sm1 = sm1 + (r1 - sm1) * if(above(r1, sm1), atk, rel);",
    "sm2 = sm2 + (r2 - sm2) * if(above(r2, sm2), atk, rel);",
    "sm3 = sm3 + (r3 - sm3) * if(above(r3, sm3), atk, rel);",
    "q1 = sm0; q2 = sm1; q3 = sm2; q4 = sm3;",
    # 3. Beat Tracker & 16-beat Expectation Slot + 128-beat Macro-Clock
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat128 = beat_phase - int(beat_phase / 128.0) * 128.0;",
    "beat16 = beat128 - int(beat128 / 16.0) * 16.0;",
    "slot = max(0, min(63, int(beat16 * 4.0)));",
    # 4. LIVE BAYESIAN PREDICTIVE-CODING SURPRISE ENGINE (Friston Free Energy!)
    #    Reads learned expectation E_hat[slot] for each of the 4 bands, computes signed & unsigned
    #    prediction error eps_b = |E_b - E_hat_b|, then updates the internal 16-beat groove model!
    "sb = 400 + slot * 4;",
    "hat0 = gmegabuf(sb); hat1 = gmegabuf(sb + 1); hat2 = gmegabuf(sb + 2); hat3 = gmegabuf(sb + 3);",
    "raw_e_lo  = min(1.0, abs(sm0 - hat0) * 2.15);",
    "raw_e_mid = min(1.0, 0.5 * (abs(sm1 - hat1) + abs(sm2 - hat2)) * 2.25);",
    "raw_e_hi  = min(1.0, abs(sm3 - hat3) * 2.45);",
    # Slow EMA learning rate (~2-3 bars to absorb a new groove into equilibrium!)
    "lr = min(0.28, dt * 1.35) * is_active;",
    "gmegabuf(sb)     = hat0 + lr * (sm0 - hat0);",
    "gmegabuf(sb + 1) = hat1 + lr * (sm1 - hat1);",
    "gmegabuf(sb + 2) = hat2 + lr * (sm2 - hat2);",
    "gmegabuf(sb + 3) = hat3 + lr * (sm3 - hat3);",
    # In silence, gently breathe a low-level cognitive test wave so silence showcases calm equilibrium vs mild pulses
    "sil_p = 0.5 + 0.5 * sin(beat16 * 0.3927);",
    "t_el = if(is_active, raw_e_lo,  0.10 * sil_p);",
    "t_em = if(is_active, raw_e_mid, 0.10 * (1.0 - sil_p));",
    "t_eh = if(is_active, raw_e_hi,  0.08 * sin(beat16 * 0.7854) * sin(beat16 * 0.7854));",
    "err_lo  = err_lo  + (t_el - err_lo)  * min(1.0, dt * if(above(t_el, err_lo),  20.0, 5.5));",
    "err_mid = err_mid + (t_em - err_mid) * min(1.0, dt * if(above(t_em, err_mid), 20.0, 6.0));",
    "err_hi  = err_hi  + (t_eh - err_hi)  * min(1.0, dt * if(above(t_eh, err_hi),  26.0, 9.5));",
    "free_energy = min(1.0, 0.45 * err_lo + 0.35 * err_mid + 0.25 * err_hi);",
    "q5 = err_lo; q6 = err_mid; q7 = err_hi; q8 = free_energy;",
    "wash_env = if(band(is_active, above(err_lo, 0.58)), 1.0, wash_env * exp(-dt * 9.0));",
    "q15 = wash_env;",
    # 5. 128-BEAT 4-ACT COGNITIVE SYMMETRY METAMORPHOSIS (4-beat raised-cosine pivots at beats 32, 64, 96!):
    #    Act 0 (0..32):   6-Fold Hexagonal Bayesian Equilibrium Web
    #    Act 1 (32..64):  w_bipole  (Competing Bipolar Hypotheses — twin wrestling poles!)
    #    Act 2 (64..96):  w_penrose (10-Fold Penrose Aperiodic Quasicrystal Web!)
    #    Act 3 (96..128): w_spiral  (Concentric Log-Spiral Recursive Equilibrium!)
    "s1a = max(0.0, min(1.0, (beat128 - 30.0) / 4.0)); s1b = max(0.0, min(1.0, (66.0 - beat128) / 4.0));",
    "w_bipole = s1a * s1b; w_bipole = w_bipole * w_bipole * (3.0 - 2.0 * w_bipole);",
    "s2a = max(0.0, min(1.0, (beat128 - 62.0) / 4.0)); s2b = max(0.0, min(1.0, (98.0 - beat128) / 4.0));",
    "w_penrose = s2a * s2b; w_penrose = w_penrose * w_penrose * (3.0 - 2.0 * w_penrose);",
    "s3a = max(0.0, min(1.0, (beat128 - 94.0) / 4.0)); s3b = max(0.0, min(1.0, (127.5 - beat128) / 3.5));",
    "w_spiral = s3a * s3b; w_spiral = w_spiral * w_spiral * (3.0 - 2.0 * w_spiral);",
    "q11 = t_elap; q12 = beat128;",
    "q22 = w_bipole; q23 = w_penrose; q24 = w_spiral;",
]

# warp: clean radial expansion & per-channel decay of surprise echoes (R=LowErr, G=MidErr, B=HighErr)
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float2 uv_ex = 0.5 + ctr * (0.986 - 0.012 * q5);",
    "    float3 p0 = GetPixel(uv_ex);",
    "    float3 b1 = GetBlur1(uv_ex);",
    "    float3 sharp = saturate(p0 * 1.08 - b1 * 0.20);",
    "    float3 dec = float3(0.88, 0.85, 0.78);",
    "    ret = max(float3(0.0, 0.0, 0.0), sharp * dec - (2.4 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: FRISTON FREE-ENERGY COGNITIVE SYMMETRY & SURPRISE FRACTURE SHADER!
#   Calm Predicted Groove -> Symmetrical Midnight-Amethyst & Abyssal-Teal Optical Interference Web.
#   Live Prediction Error -> Fractures symmetry along fault lines (Low=wine-magenta, Mid=viridian, High=glacier-cyan)!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p0 = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Prediction-Error Domain Fracture (ONLY active when music breaks expectation!)",
    "    //    Low Surprise (q5): radial fault-line shear! Mid Surprise (q6): asymmetric angular twist!",
    "    float r0 = length(p0) + 0.001;",
    "    float a0 = atan2(p0.y, p0.x);",
    "    float fault = sin(a0 * 3.0 + q11 * 1.4) * sin(r0 * 5.0 - q11 * 3.2);",
    "    float2 p = p0 + (p0 / r0) * fault * 0.26 * q5;",
    "    float twist = 0.55 * q6 * sin(r0 * 3.4 - q11 * 1.6) + 0.14 * sin(q12 * 0.04909);",
    "    float ct = cos(twist); float st = sin(twist);",
    "    p = float2(p.x * ct - p.y * st, p.x * st + p.y * ct);",
    "    float kBase = 6.2 + 1.8 * sin(q12 * 0.09817) + 2.2 * q6;",
    "    // 2. Evaluate the 4 Cognitive Symmetry Architectures (smoothly crossfading every 32 beats!)",
    "    // Act 0: 6-Fold Hexagonal Bayesian Equilibrium Lattice",
    "    float ph0 = q11 * 0.55;",
    "    float fHex = (cos(kBase * p.x + ph0) + cos(kBase * (0.5 * p.x + 0.866025 * p.y) - ph0) + cos(kBase * (0.5 * p.x - 0.866025 * p.y) + ph0)) * 0.333;",
    "    // Act 1 (q22): Competing Bipolar Hypotheses — two wrestling radial interference poles!",
    "    float dL = length(p - float2(-0.68, 0.0));",
    "    float dR = length(p - float2( 0.68, 0.0));",
    "    float fBip = 0.5 * (cos(dL * kBase * 1.35 - q11 * 1.8) / (1.0 + 0.5 * dL) + cos(dR * kBase * 1.35 - q11 * 1.8 + 1.57 + q6 * 2.0) / (1.0 + 0.5 * dR));",
    "    // Act 2 (q23): 10-Fold Penrose Aperiodic Quasicrystal (5 plane waves at 36 deg intervals!)",
    "    float kp = kBase * 1.15;",
    "    float fPen = 0.2 * (cos(kp * p.x + ph0) + cos(kp * (0.8090 * p.x + 0.5878 * p.y) - ph0) + cos(kp * (0.3090 * p.x + 0.9511 * p.y) + ph0) + cos(kp * (-0.3090 * p.x + 0.9511 * p.y) - ph0) + cos(kp * (-0.8090 * p.x + 0.5878 * p.y) + ph0));",
    "    // Act 3 (q24): Concentric Log-Spiral Recursive Equilibrium",
    "    float rLog = log(length(p) + 0.08);",
    "    float aP = atan2(p.y, p.x);",
    "    float fSpi = 0.5 * (cos(rLog * 7.5 + aP * 4.0 - q11 * 1.4) + cos(rLog * 7.5 - aP * 4.0 - q11 * 1.1));",
    "    float w0 = saturate(1.0 - q22 - q23 - q24);",
    "    float field = fHex * w0 + fBip * q22 + fPen * q23 + fSpi * q24;",
    "    // 3. Sculpted Dark-Glass Equilibrium Contours & Analytical Gradient Relief",
    "    float nodal = exp(-pow(abs(field) * 6.5, 2.0));",
    "    float crest = smoothstep(-0.2, 0.95, field);",
    "    float fine  = exp(-pow(abs(sin(field * 6.28318)) * 5.2, 2.0));",
    "    // Cohesive Nocturnal Palette: Calm Midnight-Amethyst & Abyssal-Teal Equilibrium",
    "    float3 calmBg = lerp(float3(0.032, 0.012, 0.072), float3(0.014, 0.072, 0.088), 0.5 + 0.5 * sin(q12 * 0.04909));",
    "    float3 calmRib = lerp(float3(0.14, 0.05, 0.30), float3(0.04, 0.28, 0.34), crest);",
    "    float3 col = calmBg * (0.35 + 0.65 * crest) + calmRib * (0.42 * nodal + 0.22 * fine);",
    "    // 4. FREQUENCY-SPECIFIC PREDICTION ERROR LAYERS (ONLY flare on genuine musical surprise!)",
    "    //    Low Surprise (q5): Deep wine-magenta fault-line fissure glow!",
    "    float faultGlow = exp(-pow(abs(fault) * 3.8, 2.0)) * (0.4 + 0.6 * nodal);",
    "    col += float3(0.68, 0.07, 0.44) * (faultGlow * q5 * 1.05 + smoothstep(0.35, 0.95, abs(field)) * q5 * 0.42);",
    "    //    Mid Surprise (q6): Bioluminescent viridian-emerald harmonic fracture ribbons!",
    "    col += float3(0.05, 0.62, 0.34) * (fine * q6 * 1.10 + nodal * q6 * 0.48);",
    "    //    High Surprise (q7): Razor-sharp glacier-cyan crystalline residual filaments on outer perceptual horizon!",
    "    float hiFil = exp(-pow(abs(cos(field * 12.566 + r0 * 4.0)) * 6.0, 2.0)) * smoothstep(0.18, 0.95, r0);",
    "    col += float3(0.10, 0.78, 0.88) * hiFil * q7 * 1.15;",
    "    // 5. Composite Channel-Separated Surprise Echo Shapes from warp (R=magenta, G=viridian, B=cyan!)",
    "    float3 wBuf = GetPixel(uv);",
    "    col += float3(0.66, 0.07, 0.44) * wBuf.r * (0.55 + 0.65 * q5);",
    "    col += float3(0.06, 0.64, 0.34) * wBuf.g * (0.50 + 0.65 * q6);",
    "    col += float3(0.12, 0.80, 0.90) * wBuf.b * (0.55 + 0.80 * q7);",
    "    // Restrained dark wine-plum wash on big Low surprises (0.0 in silence) + gloomy vignette",
    "    col += float3(0.055, 0.010, 0.042) * q15;",
    "    float vig = 1.0 - 0.38 * dot(uv - 0.5, uv - 0.5);",
    "    ret = 1.0 - exp(-max(float3(0.0, 0.0, 0.0), col * vig) * 1.28);",
    "}",
]

parts = []
parts.extend(header)
parts.extend(shape0_cfg)
parts.extend(emit_block("shape_0_per_frame", shape0_pf))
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
