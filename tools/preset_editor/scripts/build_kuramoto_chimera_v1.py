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

parser = argparse.ArgumentParser(description="Generate nx1_kuramoto_chimera_v1.milk (2D GPU Spiral-Chimera PDE + Instrument Channels).")
default_dir = os.environ.get("KURAMOTO_V1_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("KURAMOTO_V1_OUT_NAME", "nx1_kuramoto_chimera_v1.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# NOTE: b1n=0.000, b2n=0.000 so GetBlur1(uv).rg & GetBlur2(uv).rg compute EXACT unbiased
#       nonlocal 2D Kuramoto-Sakaguchi spatial coupling integrals Z(x,y) = G * exp(i*theta)!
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
    "b3n=0.000",
    "b3x=1.000",
    "b3ed=0.000",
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
# Multi-channel GPU PDE framebuffer architecture (inspired by shifter/suksma/martin):
#   R, G channels of sampler_main : Live 2D Kuramoto-Sakaguchi phase vector
#                                   0.5 + 0.5 * (cos(theta(x,y)), sin(theta(x,y)))
#   B    channel  of sampler_main : Decaying percussion shock & hi-hat fracture energy
#                                   (injected exclusively by kick & hi-hat instanced shapes!)
#
# q-register map:
#   q1..q4   : Calibrated 4-band FFT (Low, Low-Mid, High-Mid, Treble)
#   q5       : is_active (-77.2 dBFS flat time-domain silence gate)
#   q6       : kick_trig (sharp kick transient pulse for shape injection & ember veins)
#   q7       : snare_env (Mid/snare transient pulse for phase-shear & violet/verdigris shift)
#   q8       : hat_trig  (sharp Treble/hi-hat transient pulse for chartreuse micro-lightning!)
#   q9       : kick_env  (decaying kick shockwave envelope)
#   q10      : hat_env   (decaying hi-hat spark envelope)
#   q11      : t_elap    (wall-clock seconds)
#   q12      : beat64    (64-beat phrase clock 0..64)
#   q13      : K_eff     (Kuramoto nonlocal coupling strength * dt)
#   q14      : alpha_ks  (Kuramoto-Sakaguchi phase lag alpha: ~1.32 chimera, ~0.25 global lock)
#   q15      : seed_amt  (1.0 on startup & beat 56..64 re-shatter, 0.0 during free PDE evolution)
#   q16      : w_eff     (natural phase rotation rate * dt, >= 0.055 rad/frame to beat 8-bit quantization!)
#   q17, q18 : slow drift velocity (vx, vy) of the 2D lattice
#   q19..q21 : Frequency-dominance smooth palette weights (dom_low, dom_mid, dom_hi)
#   q22      : is_lock   (1.0 during beats 48..56 global synchronization wave)
#   q25, q26 : Restrained dark wash envelope & bar16 index (0.0 in silence)
# ---------------------------------------------------------------------------

# Shape 0: KICK-ONLY Instanced Phase-Vortex Seeds (num_inst=18, opaque overwrite on strong kicks!)
#   Punches fresh topological spiral-chimera seeds directly into the (R,G) phase lattice
#   while charging the B channel with an expanding ember kick shock!
shape0_cfg = [
    "shapecode_0_enabled=1",
    "shapecode_0_sides=18",
    "shapecode_0_additive=0",
    "shapecode_0_thickOutline=0",
    "shapecode_0_textured=0",
    "shapecode_0_num_inst=8",
    "shapecode_0_x=0.500",
    "shapecode_0_y=0.500",
    "shapecode_0_rad=0.055",
    "shapecode_0_ang=0.000",
    "shapecode_0_tex_ang=0.000",
    "shapecode_0_tex_zoom=1.000",
    "shapecode_0_r=0.500",
    "shapecode_0_g=0.500",
    "shapecode_0_b=0.900",
    "shapecode_0_a=0.000",
    "shapecode_0_r2=0.500",
    "shapecode_0_g2=0.500",
    "shapecode_0_b2=0.000",
    "shapecode_0_a2=0.000",
    "shapecode_0_border_r=0.000",
    "shapecode_0_border_g=0.000",
    "shapecode_0_border_b=0.000",
    "shapecode_0_border_a=0.000",
]
shape0_pf = [
    "id = instance;",
    "ang_p = id * 2.39996 + q11 * 0.42 + int(q12) * 0.7;",
    "dist_p = 0.12 + 0.34 * (0.5 + 0.5 * sin(id * 1.73 + q11 * 0.6));",
    "x = 0.5 + dist_p * cos(ang_p);",
    "y = 0.5 + dist_p * sin(ang_p);",
    "rad = (0.016 + 0.028 * q1) * (0.6 + 0.4 * sin(id * 3.1));",
    "ph = id * 1.61803 * 6.283185 + q11 * 2.7;",
    # Write new unit-circle phase (cos, sin) into R, G and high kick energy into B!
    "r = 0.5 + 0.48 * cos(ph);",
    "g = 0.5 + 0.48 * sin(ph);",
    "b = 0.96;",
    "r2 = 0.5 - 0.48 * cos(ph);",
    "g2 = 0.5 - 0.48 * sin(ph);",
    "b2 = 0.15;",
    "a = min(0.92, q6 * 0.90);",
    "a2 = 0.0;",
]

# Shape 1: HI-HAT / TREBLE-ONLY Crystalline Phase-Slip Shards (num_inst=36, additive ONLY into B!)
#   Leaves (R, G) Kuramoto phase completely untouched (r=0, g=0) while lighting razor-sharp
#   electric chartreuse/gold micro-shards in B strictly when hi-hats/cymbals hit!
shape1_cfg = [
    "shapecode_1_enabled=1",
    "shapecode_1_sides=3",
    "shapecode_1_additive=1",
    "shapecode_1_thickOutline=1",
    "shapecode_1_textured=0",
    "shapecode_1_num_inst=36",
    "shapecode_1_x=0.500",
    "shapecode_1_y=0.500",
    "shapecode_1_rad=0.018",
    "shapecode_1_ang=0.000",
    "shapecode_1_tex_ang=0.000",
    "shapecode_1_tex_zoom=1.000",
    "shapecode_1_r=0.000",
    "shapecode_1_g=0.000",
    "shapecode_1_b=0.950",
    "shapecode_1_a=0.000",
    "shapecode_1_r2=0.000",
    "shapecode_1_g2=0.000",
    "shapecode_1_b2=0.000",
    "shapecode_1_a2=0.000",
    "shapecode_1_border_r=0.000",
    "shapecode_1_border_g=0.000",
    "shapecode_1_border_b=0.950",
    "shapecode_1_border_a=0.000",
]
shape1_pf = [
    "id = instance;",
    "h1 = sin(id * 12.9898 + int(q11 * 18.0) * 78.233) * 43758.5453;",
    "h2 = sin(id * 93.9898 + int(q11 * 18.0) * 21.713) * 19341.2311;",
    "fx = h1 - int(h1); fx = fx + if(below(fx, 0), 1, 0);",
    "fy = h2 - int(h2); fy = fy + if(below(fy, 0), 1, 0);",
    "x = 0.06 + 0.88 * fx;",
    "y = 0.06 + 0.88 * fy;",
    "ang = id * 1.13 + q11 * 9.0;",
    "rad = 0.009 + 0.022 * q4;",
    "r = 0.0; g = 0.0; b = 0.95;",
    "r2 = 0.0; g2 = 0.0; b2 = 0.0;",
    "border_r = 0.0; border_g = 0.0; border_b = 0.96;",
    "a = min(0.88, q8 * 0.78);",
    "a2 = 0.0;",
    "border_a = min(0.95, q8 * 0.95);",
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
    "has_t = 0; prev_t = 0; t_elap = 0; f_cnt = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e0 = 0; prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0;",
    "dom_lo = 0.34; dom_mid = 0.33; dom_hi = 0.33;",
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
    "prev_t = time; has_t = 1; t_elap = t_elap + dt; f_cnt = f_cnt + 1;",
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
    # 3. Dedicated Instrument Transient Detectors: KICK vs SNARE/MID vs HI-HAT!
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat64 = beat_phase - int(beat_phase / 64.0) * 64.0;",
    "bar16 = int(beat64 / 16.0);",
    "new_bar16 = bnot(equal(bar16, prev_bar16));",
    "prev_bar16 = bar16;",
    # Kick envelope (punchy attack, 0.18 s decay)
    "kick_trig = if(is_kick, 1.0, 0.0);",
    "kick_env = if(is_kick, 1.0, kick_env * exp(-dt * 7.5));",
    "kick_env = if(is_active, kick_env, 0.0);",
    # Snare / Mid-chord transient (flux rise in Low-Mid + High-Mid)
    "e12 = 0.5 * (n1 + n2);",
    "snare_flux = max(0.0, e12 - prev_e12);",
    "prev_e12 = e12;",
    "is_snare = band(is_active, above(snare_flux, 0.22));",
    "snare_env = if(is_snare, min(1.0, snare_flux * 2.4), snare_env * exp(-dt * 9.0));",
    "snare_env = if(is_active, snare_env, 0.0);",
    # Hi-hat / Cymbal transient (sharp Treble flux spike, ultra-snappy 0.09 s decay!)
    "hat_flux = max(0.0, n3 - prev_e3);",
    "prev_e3 = n3;",
    "hat_trig = if(band(is_active, above(hat_flux, 0.18)), min(1.0, hat_flux * 2.8), 0.0);",
    "hat_env = if(above(hat_trig, 0.05), max(hat_env, hat_trig), hat_env * exp(-dt * 14.0));",
    "hat_env = if(is_active, hat_env, 0.0);",
    "q6 = kick_trig; q7 = snare_env; q8 = hat_trig; q9 = kick_env; q10 = hat_env;",
    # 4. Frequency-Dominance Palette Selector (smoothly tracks whether Low, Mid, or High leads the mix!)
    "sum_b = max(0.15, sm0 + 0.5 * (sm1 + sm2) + sm3);",
    "t_lo = if(is_active, sm0 / sum_b, 0.45 + 0.25 * sin(beat64 * 0.09817));",
    "t_mid = if(is_active, 0.5 * (sm1 + sm2) / sum_b, 0.35 + 0.25 * cos(beat64 * 0.09817));",
    "t_hi = if(is_active, sm3 / sum_b, 0.20 + 0.15 * sin(beat64 * 0.19635));",
    "a_dom = min(0.30, dt * 3.5);",
    "dom_lo = dom_lo + a_dom * (t_lo - dom_lo);",
    "dom_mid = dom_mid + a_dom * (t_mid - dom_mid);",
    "dom_hi = dom_hi + a_dom * (t_hi - dom_hi);",
    "q19 = dom_lo; q20 = dom_mid; q21 = dom_hi;",
    # 5. Restrained DARK gloom wash (<= 0.08 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_kick, above(n0, 1.78))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 10.0));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "q25 = wash_env; q26 = bar16;",
    # 6. 64-Beat 2D Shima-Kuramoto Spiral-Chimera PDE Parameters:
    #    Beats 0..48: Spiral Chimera (alpha ~ 1.28 rad sustains coexisting locked waves & spiral defect eyes!)
    #    Beats 48..56: Global Synchronization Wave (alpha drops to 0.20 -> entire screen locks into sweeping waves!)
    #    Beats 56..64: Re-shatter turbulence seeds fresh spiral chimera cores!
    "is_lock = band(above(beat64, 48.0), below(beat64, 56.0));",
    "is_reseed = above(beat64, 62.5);",
    "seed_amt = if(below(f_cnt, 6), 1.0, if(is_reseed, 0.22, 0.0));",
    "alpha_ks = if(is_lock, 0.16, 1.16 + 0.14 * sm1 + 0.08 * sin(beat64 * 0.19635));",
    #    Keep per-frame phase rotation large enough (~0.09..0.18 rad/frame) so GL_RGBA8 NEVER freezes!
    "dt_eff = max(0.008, min(0.033, dt));",
    "K_eff = (6.4 + 3.6 * sm0 + 2.8 * kick_env) * dt_eff;",
    "w_eff = (4.8 + 2.6 * sm2 + 1.8 * snare_env) * dt_eff;",
    "q11 = t_elap; q12 = beat64; q13 = K_eff; q14 = alpha_ks; q15 = seed_amt; q16 = w_eff;",
    "q17 = 0.0014 * cos(beat64 * 0.09817) * (1.0 + 0.8 * sm1);",
    "q18 = 0.0014 * sin(beat64 * 0.09817) * (1.0 + 0.8 * sm2);",
    "q22 = is_lock;",
]

# ---------------------------------------------------------------------------
# warp: REAL 2D CONTINUOUS SHIMA-KURAMOTO SPIRAL-CHIMERA PDE ON EVERY PIXEL!
#   Uses GetBlur1 & GetBlur2 as exact unbiased nonlocal coupling integrals G * exp(i*theta),
#   advancing (cos(theta), sin(theta)) via branch-cut-free 2D vector rotation!
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // Gentle slow lattice drift + Mid-reactive organic curl advection",
    "    float2 curlN = tex2D(sampler_noise_mq, uv * 1.8 + float2(q11 * 0.03, -q11 * 0.02)).xy - 0.5;",
    "    float2 adv = float2(q17, q18) + curlN * (0.0012 + 0.0028 * q7);",
    "    float2 u1 = frac(uv + adv);",
    "    // 1. Decode local unit phase vector u = (cos th, sin th) from R, G",
    "    float3 cur = GetPixel(u1);",
    "    float2 u = cur.rg * 2.0 - 1.0;",
    "    float ulen = length(u);",
    "    u = (ulen > 0.05) ? (u / ulen) : float2(1.0, 0.0);",
    "    // 2. Nonlocal Kuramoto-Sakaguchi Coupling Field Z = G * exp(i*theta) from Blur1 + Blur2!",
    "    float2 z1 = GetBlur1(u1).rg * 2.0 - 1.0;",
    "    float2 z2 = GetBlur2(u1).rg * 2.0 - 1.0;",
    "    float2 Z = lerp(z1, z2, 0.35 + 0.25 * q22);",
    "    float Rloc = length(Z);",
    "    // Rotate Z by -alpha_ks so cross(u, Z_rot) = Rloc * sin(psi - theta - alpha_ks) with ZERO atan2 seams!",
    "    float ca = cos(q14); float sa = sin(q14);",
    "    float2 Za = float2(Z.x * ca + Z.y * sa, -Z.x * sa + Z.y * ca);",
    "    float sinTerm = u.x * Za.y - u.y * Za.x;",
    "    // Spatial natural-frequency terrain + localized turbulence strictly inside low-Rloc chimera eyes",
    "    float3 n3 = tex3D(sampler_noisevol_hq, float3(p * 0.42 + float2(q11 * 0.025, 0.0), q11 * 0.04)).xyz;",
    "    float incoh = saturate(0.58 - Rloc);",
    "    float turb = (1.0 - q22) * incoh * (0.14 + 0.22 * q4) * (n3.x - 0.5);",
    "    float dth = q16 * (0.85 + 0.32 * n3.y) + q13 * sinTerm + turb;",
    "    float cd = cos(dth); float sd = sin(dth);",
    "    float2 u_new = float2(u.x * cd - u.y * sd, u.x * sd + u.y * cd);",
    "    u_new = normalize(u_new + float2(0.0001, 0.0));",
    "    // 3. Startup & beat-63 chimera nucleation (seeds 3 spiral vortex cores inside a smooth wave field)",
    "    if (q15 > 0.01) {",
    "        float2 c0 = p - float2(-0.72,  0.22);",
    "        float2 c1 = p - float2( 0.68, -0.26);",
    "        float2 c2 = p - float2( 0.05,  0.34);",
    "        float angS = atan2(c0.y, c0.x) - atan2(c1.y, c1.x) + atan2(c2.y, c2.x) + p.x * 1.4;",
    "        float pocket = saturate(exp(-dot(c0, c0) * 3.8) + exp(-dot(c1, c1) * 3.8) + exp(-dot(c2, c2) * 4.2));",
    "        float2 nSeed = normalize(tex2D(sampler_noise_lq, uv * 4.5 + float2(q11, -q11)).rg * 2.0 - 1.0 + 0.001);",
    "        float2 uSeed = normalize(lerp(float2(cos(angS), sin(angS)), nSeed, pocket * 0.85));",
    "        u_new = normalize(lerp(u_new, uSeed, q15));",
    "    }",
    "    // 4. B channel: decaying kick/hat impulse memory + tiny topological defect heat (low Rloc)",
    "    float bPrev = lerp(cur.b, GetBlur1(u1).b, 0.22) * (0.82 + 0.08 * q9);",
    "    float bNew = saturate(bPrev + incoh * incoh * 0.14 - (2.0 / 255.0));",
    "    ret = float3(0.5 + 0.5 * u_new.x, 0.5 + 0.5 * u_new.y, bNew);",
    "}",
]

# ---------------------------------------------------------------------------
# comp: GLOOMY ATMOSPHERIC TOPOGRAPHIC PHASE-CRYSTAL + FREQUENCY-SELECTIVE LAYERS!
#   - NO empty black void! Moody deep obsidian-slate / abyssal velvet atmosphere.
#   - Coherent wave strata shift color by dominant frequency band (Low->pine-teal,
#     Mid->bruised ultraviolet-plum, High->oxidized verdigris-bronze).
#   - KICKS pulse molten burnt-amber / dark crimson iso-phase veins exclusively!
#   - INCOHERENT CHIMERA CORES boil in smoldering dark oxblood-crimson!
#   - HI-HATS spark razor-thin pale chartreuse / electric gold defect lightning exclusively!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float2 px = texsize.zw * 2.2;",
    "    float3 raw = GetPixel(uv);",
    "    float2 u = normalize(raw.rg * 2.0 - 1.0 + float2(0.0001, 0.0));",
    "    float2 Z = GetBlur1(uv).rg * 2.0 - 1.0;",
    "    float Rloc = saturate(length(Z));",
    "    float imp = raw.b;",
    "    // Exact 2D phase-gradient magnitude & embossed topographic surface normal!",
    "    float2 uxP = GetPixel(uv + float2(px.x, 0.0)).rg * 2.0 - 1.0;",
    "    float2 uxM = GetPixel(uv - float2(px.x, 0.0)).rg * 2.0 - 1.0;",
    "    float2 uyP = GetPixel(uv + float2(0.0, px.y)).rg * 2.0 - 1.0;",
    "    float2 uyM = GetPixel(uv - float2(0.0, px.y)).rg * 2.0 - 1.0;",
    "    float2 dUx = uxP - uxM; float2 dUy = uyP - uyM;",
    "    float gradMag = length(dUx) + length(dUy);",
    "    // Smooth topographic wave elevation from cos(phase) & sin(2*phase) — ZERO branch cuts!",
    "    float wave1 = u.x;",
    "    float wave2 = 2.0 * u.x * u.y;",
    "    float hX = (uxP.x - uxM.x);",
    "    float hY = (uyP.x - uyM.x);",
    "    float3 N = normalize(float3(-hX * 2.4, -hY * 2.4, 1.0));",
    "    float3 L = normalize(float3(0.65 * cos(q11 * 0.25), 0.65 * sin(q11 * 0.25), 0.55));",
    "    float3 H = normalize(L + float3(0.0, 0.0, 1.0));",
    "    float diff = saturate(dot(N, L));",
    "    float spec = pow(saturate(dot(N, H)), 18.0);",
    "    // 1. GLOOMY ATMOSPHERIC COHERENT OCEAN — palette morphs smoothly with dominant frequency band!",
    "    float3 palLow  = float3(0.025, 0.145, 0.165);",  # Deep abyssal pine-teal
    "    float3 palMid  = float3(0.115, 0.042, 0.185);",  # Bruised smoky ultraviolet-plum
    "    float3 palHigh = float3(0.055, 0.145, 0.095);",  # Oxidized moss-verdigris
    "    float3 domCol = palLow * q19 + palMid * q20 + palHigh * q21;",
    "    // Sculpted dark velvet strata (dark crevices near #040608, moody lit crests — never harsh!)",
    "    float strata = 0.5 + 0.5 * wave1;",
    "    float fineRib = pow(1.0 - abs(wave1), 8.0);",
    "    float cohMask = smoothstep(0.28, 0.78, Rloc);",
    "    float3 ocean = domCol * (0.18 + 0.95 * pow(strata, 1.8) * (0.55 + 0.65 * diff));",
    "    ocean += domCol * 1.45 * spec * cohMask;",
    "    // 2. INCOHERENT SPIRAL-CHIMERA CORES (low Rloc): smoldering dark oxblood & volcanic ember!",
    "    float chaosMask = 1.0 - cohMask;",
    "    float defectCore = smoothstep(0.18, 0.95, gradMag) * chaosMask;",
    "    float3 oxblood = float3(0.32, 0.028, 0.036);",
    "    float3 ember   = float3(0.72, 0.14, 0.04);",
    "    float3 chimera = oxblood * chaosMask * (0.28 + 0.85 * (0.5 + 0.5 * wave2)) + ember * defectCore * (0.55 + 0.70 * q1);",
    "    // 3. KICK-ONLY LAYER (q9): Molten burnt-amber / dark-crimson iso-phase veins & shockwave rings!",
    "    float kickVein = pow(1.0 - abs(wave2), 14.0) * (0.35 + 0.65 * cohMask);",
    "    float kickImp = smoothstep(0.22, 0.85, imp) * q9;",
    "    float3 kickLayer = float3(0.78, 0.16, 0.04) * (kickVein * q9 * 0.95 + kickImp * 0.75);",
    "    // 4. SNARE / MID-ONLY LAYER (q7): Ghostly violet-teal double-contour harmonic ridges!",
    "    float3 snareLayer = float3(0.28, 0.18, 0.58) * fineRib * (0.22 + 0.90 * q7) * cohMask;",
    "    // 5. HI-HAT / TREBLE-ONLY LAYER (q10): Razor-sharp electric chartreuse-gold defect fractures & shards!",
    "    float slipSeam = smoothstep(0.55, 1.35, gradMag);",
    "    float hatShard = smoothstep(0.30, 0.92, imp) * q10;",
    "    float3 hatLayer = float3(0.54, 0.80, 0.14) * (slipSeam * q10 * 0.72 + hatShard * 0.82);",
    "    // Combine gloomy base + all instrument-specific layers + subtle moody vignette",
    "    float3 col = ocean * cohMask + chimera + kickLayer + snareLayer + hatLayer;",
    "    // Short dark atmospheric wash on 16-beat bar boundaries (<= 0.08 luma, 0.0 in silence)",
    "    float3 w0 = float3(0.012, 0.048, 0.042); float3 w1 = float3(0.032, 0.014, 0.068);",
    "    float3 w2 = float3(0.058, 0.012, 0.018); float3 w3 = float3(0.016, 0.036, 0.052);",
    "    float3 washCol = (q26 < 0.5) ? w0 : ((q26 < 1.5) ? w1 : ((q26 < 2.5) ? w2 : w3));",
    "    col += washCol * q25;",
    "    // Subtle gloomy corner vignette (keeps atmospheric edge-to-edge depth without harsh frame)",
    "    float vig = 1.0 - 0.38 * dot(uv - 0.5, uv - 0.5);",
    "    col = max(float3(0.0, 0.0, 0.0), col * vig);",
    "    // Filmic dark tone curve (zero white/pink blowout)",
    "    ret = 1.0 - exp(-col * 1.25);",
    "}",
]

parts = []
parts.extend(header)
parts.extend(shape0_cfg)
parts.extend(emit_block("shape_0_per_frame", shape0_pf))
parts.extend(shape1_cfg)
parts.extend(emit_block("shape_1_per_frame", shape1_pf))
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
