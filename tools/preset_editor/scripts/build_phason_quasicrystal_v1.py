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
    description="Generate nx1_phason_quasicrystal_v1.milk (4-Act progressive de Bruijn pentagrid quasicrystal with phi-inflated sub-lattice, Ammann-bar pulses, radial kick rings, 5-fold rosettes, and 3-palette audio-steered color chemistry)."
)
default_dir = os.environ.get("PHASON_V1_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PHASON_V1_OUT_NAME", "nx1_phason_quasicrystal_v1.milk")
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
# Domain VII, Idea #20 v1: QUASICRYSTAL PHASON FLIPS — 4-ACT EVOLUTION
#   Inspired by minimalist geometric favorites (Martin - beamer code 06h/20h,
#   Waltra - Neon Lines): quantized 5-fold clockwork rotation steps, traveling
#   Ammann-bar energy packets along active grid tracks, golden-ratio phi-inflated
#   parallax sub-lattice, kick radial harmonic rings, and 5-fold symmetry rosettes.
#
#   - Pure analytical comp (PSVERSION_WARP=0, zero sampler_main reads -> zero ghosting)
#   - Zero screen-invariant sin/cos in comp (all hoisted to per_frame -> q1..q32)
#   - Exact 5D -> 2D cut-and-project phason offsets (sum(gamma_k) = 0.5 identically)
#   - 4-Act 128-beat progressive arc (~60 s at 128 BPM):
#       Act 0 (  0-31): Monolith & Breath (clean graphite & smoked bronze)
#       Act 1 ( 32-63): Phi-Inflation Depth & Ammann-Bar Pulses (abyssal teal & gold)
#       Act 2 ( 64-95): Architectural Tilt & 5-Fold Rosettes (indigo-amethyst & copper)
#       Act 3 (96-127): Phason Cascade & Golden Contraction (resolves smoothly to Act 0)
#
# Exact q1..q32 register map (32 registers, zero collisions):
#   q1, q2, q3 : Low (sm0), Mid (0.5*(sm1+sm2)), Treble (sm3)
#   q4..q8     : primary gamma_0..gamma_4 (exact sum = 0.5 identically)
#   q9         : kick_env
#   q10        : snare_env
#   q11        : hat_env
#   q12        : phason_vel (smoothed |du_perp/dt| in [0..1])
#   q13        : grid_scale (4.6..7.8 Act-modulated golden-ratio breathing)
#   q14, q15   : cos(cam_rot), sin(cam_rot) (drift + quantized 36-deg 8-beat steps)
#   q16, q17   : pan_x, pan_y
#   q18, q19   : cos(light_ang), sin(light_ang)
#   q20..q24   : smooth leading-family weights w0..w4 (16 beats per family, 80-beat sub-cycle)
#   q25        : sub_vis (0.0..0.92 phi-inflated parallax background sub-lattice visibility)
#   q26        : pulse_ph (integrated Ammann-bar traveling packet phase, mod 100.0)
#   q27        : wash_env (palette-matched dark handoff wash, 0.0 in silence)
#   q28        : tilt_amt (0.04..0.32 subtle architectural horizon tilt)
#   q29        : pal_ab (0..1: Graphite/Bronze -> Abyssal Viridian-Teal/Gold)
#   q30        : pal_c (0..1: -> Midnight Indigo-Amethyst/Burnished Copper)
#   q31        : ring_r (kick-triggered expanding radial harmonic wave radius; 5.0 idle)
#   q32        : rosette_amt (0.05..1.0: 5-fold symmetry rosette ring & cascade strength)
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
    "has_t = 0; prev_t = 0; t_elap = 0; pulse_ph = 0.0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0;",
    "prev_fam = -1; prev_act = -1; prev_step8 = -1;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0; ring_r = 5.0;",
    "ph_ux = 0.14; ph_uy = 0.08; ph_vel_sm = 0.0; ph_ang = 0.0;",
    "cam_drift = 0.0; rot_target = 0.0; rot_snap = 0.0; pan_x = 0.0; pan_y = 0.0; light_ang = 0.4;",
    "w0 = 1.0; w1 = 0.0; w2 = 0.0; w3 = 0.0; w4 = 0.0;",
    "a0 = 1.0; a1 = 0.0; a2 = 0.0; a3 = 0.0;",
    "sub_vis = 0.06; tilt_sm = 0.04; scale_sm = 5.4; pal_ab_sm = 0.12; pal_c_sm = 0.05; ros_sm = 0.10;",
    "bias_ab_sm = 0.0; bias_c_sm = 0.0;",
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
    # 3. Instrument transients + 80-beat family cycle + 128-beat 4-Act arc
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat80 = beat_phase - int(beat_phase * 0.0125) * 80.0;",
    "fam_idx = int(beat80 * 0.0625);",
    "new_fam = band(above(prev_fam, -0.5), bnot(equal(fam_idx, prev_fam)));",
    "prev_fam = fam_idx;",
    "beat128 = beat_phase - int(beat_phase * 0.0078125) * 128.0;",
    "act_idx = int(beat128 * 0.03125);",
    "new_act = band(above(prev_act, -0.5), bnot(equal(act_idx, prev_act)));",
    "prev_act = act_idx;",
    "step8 = int(beat128 * 0.125);",
    "new_step8 = band(above(prev_step8, -0.5), bnot(equal(step8, prev_step8)));",
    "prev_step8 = step8;",
    # Envelopes (strictly 0.0 in silence)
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
    # Kick-triggered expanding radial harmonic wave (idle = 5.0, strictly off in silence)
    "ring_r = if(is_kick, 0.08, min(5.0, ring_r + dt * (2.5 + 1.0 * sm0)));",
    "ring_r = if(is_active, ring_r, 5.0);",
    "q31 = ring_r;",
    # Smooth exponential crossfade across the 5 pentagrid families (16 beats each)
    "af = min(1.0, dt * 3.2);",
    "w0 = w0 + (equal(fam_idx, 0) - w0) * af;",
    "w1 = w1 + (equal(fam_idx, 1) - w1) * af;",
    "w2 = w2 + (equal(fam_idx, 2) - w2) * af;",
    "w3 = w3 + (equal(fam_idx, 3) - w3) * af;",
    "w4 = w4 + (equal(fam_idx, 4) - w4) * af;",
    "q20 = w0; q21 = w1; q22 = w2; q23 = w3; q24 = w4;",
    # Smooth 4-Act weights (glide over ~2.5 s) + final 8-beat loop back to Act 0
    "aa_act = min(1.0, dt * 1.1);",
    "a0 = a0 + (equal(act_idx, 0) - a0) * aa_act;",
    "a1 = a1 + (equal(act_idx, 1) - a1) * aa_act;",
    "a2 = a2 + (equal(act_idx, 2) - a2) * aa_act;",
    "a3 = a3 + (equal(act_idx, 3) - a3) * aa_act;",
    "end_fade = max(0.0, min(1.0, (beat128 - 120.0) * 0.125));",
    "inv_ef = 1.0 - end_fade;",
    "t_sub   = (0.04 * a0 + 0.95 * a1 + 0.92 * a2 + 0.72 * a3) * inv_ef + 0.04 * end_fade;",
    "t_tilt  = (0.04 * a0 + 0.16 * a1 + 0.42 * a2 + 0.22 * a3) * inv_ef + 0.04 * end_fade;",
    "t_scale = (5.20 * a0 + 6.20 * a1 + 4.90 * a2 + 7.40 * a3) * inv_ef + 5.20 * end_fade;",
    "t_pab   = (0.18 * a0 + 0.88 * a1 + 0.30 * a2 + 0.48 * a3) * inv_ef + 0.18 * end_fade;",
    "t_pc    = (0.08 * a0 + 0.14 * a1 + 0.88 * a2 + 0.52 * a3) * inv_ef + 0.08 * end_fade;",
    "t_ros   = (0.08 * a0 + 0.42 * a1 + 1.00 * a2 + 0.76 * a3) * inv_ef + 0.08 * end_fade;",
    "a_st = min(1.0, dt * 1.4);",
    "sub_vis   = sub_vis   + (t_sub   - sub_vis)   * a_st;",
    "tilt_sm   = tilt_sm   + (t_tilt  - tilt_sm)   * a_st;",
    "scale_sm  = scale_sm  + (t_scale - scale_sm)  * a_st;",
    "pal_ab_sm = pal_ab_sm + (t_pab   - pal_ab_sm) * a_st;",
    "pal_c_sm  = pal_c_sm  + (t_pc    - pal_c_sm)  * a_st;",
    "ros_sm    = ros_sm    + (t_ros   - ros_sm)    * a_st;",
    # Stronger frequency-dominance steering on palette so real music paints live color shifts even inside Act 0!
    "a_bias = min(1.0, dt * 4.5);",
    "bias_ab_sm = bias_ab_sm + (0.58 * (q2 - q1 * 0.55) + 0.22 * snare_env - bias_ab_sm) * a_bias;",
    "bias_c_sm  = bias_c_sm  + (0.62 * (q3 - q1 * 0.50) + 0.24 * hat_env   - bias_c_sm)  * a_bias;",
    "q25 = sub_vis;",
    "q28 = tilt_sm;",
    "q29 = max(0.0, min(1.0, pal_ab_sm + bias_ab_sm));",
    "q30 = max(0.0, min(1.0, pal_c_sm  + bias_c_sm));",
    "q32 = ros_sm;",
    # Restrained dark palette-matched handoff wash (0.55 on 16-beat family, 1.0 on 32-beat Act; 0.0 in silence)
    "wash_trig = max(new_act, 0.55 * new_fam);",
    "wash_env = if(band(is_active, above(wash_trig, 0.0)), max(wash_env, wash_trig), wash_env * exp(-dt * 6.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "q27 = wash_env;",
    # 4. Exact 5D -> 2D Phason Vector (sum(gamma_k) = 0.5 identically every frame!)
    "ph_ang = ph_ang + dt * (0.23 + 0.18 * q2 + 0.14 * a3);",
    "ph_spd = 0.16 + 0.42 * sm0 + 0.95 * kick_env + 0.35 * a3;",
    "ph_ux = ph_ux + cos(ph_ang) * ph_spd * dt;",
    "ph_uy = ph_uy + sin(ph_ang * 1.13) * ph_spd * dt;",
    "inst_vel = min(1.0, ph_spd * 0.65);",
    "ph_vel_sm = ph_vel_sm + (inst_vel - ph_vel_sm) * min(1.0, dt * 8.0);",
    "q12 = ph_vel_sm;",
    "q4 = 0.1 + ph_ux;",
    "q5 = 0.1 - 0.80901699 * ph_ux + 0.58778525 * ph_uy;",
    "q6 = 0.1 + 0.30901699 * ph_ux - 0.95105652 * ph_uy;",
    "q7 = 0.1 + 0.30901699 * ph_ux + 0.95105652 * ph_uy;",
    "q8 = 0.1 - 0.80901699 * ph_ux - 0.58778525 * ph_uy;",
    # 5. Quantized 5-fold clockwork rotation steps (+pi/5 every 8 beats on audio) + breathing
    "ang80 = beat80 * 0.078539816;", # 2*pi / 80
    "cam_drift = cam_drift + dt * (0.032 + 0.025 * q2);",
    "rot_target = rot_target + if(band(is_active, new_step8), 0.62831853, 0.0);",
    "rot_snap = rot_snap + (rot_target - rot_snap) * min(1.0, dt * 4.2);",
    "cam_rot = cam_drift + rot_snap;",
    "pan_x = pan_x + dt * (0.055 * cos(ang80));",
    "pan_y = pan_y + dt * (0.055 * sin(ang80));",
    "light_ang = light_ang + dt * (0.28 + 0.36 * q2 + 0.28 * snare_env);",
    # Traveling Ammann-bar packet phase (wrapped mod 100.0 for perpetual float precision)
    "pulse_ph = pulse_ph + dt * (0.28 + 0.55 * q2 + 0.95 * snare_env);",
    "pulse_ph = pulse_ph - int(pulse_ph * 0.01) * 100.0;",
    "q26 = pulse_ph;",
    "q13 = max(4.6, min(7.8, scale_sm + 0.55 * sin(ang80) - 0.28 * kick_env));",
    "q14 = cos(cam_rot); q15 = sin(cam_rot);",
    "q16 = pan_x; q17 = pan_y;",
    "q18 = cos(light_ang); q19 = sin(light_ang);",
]

# ---------------------------------------------------------------------------
# comp: PURE ANALYTICAL DUAL-SCALE DE BRUIJN PENTAGRID QUASICRYSTAL
#   - ZERO sampler_main / GetPixel / GetBlur* reads -> ZERO previous-preset ghosting!
#   - ZERO screen-invariant sin/cos calls!
#   - ZERO pow(x, 2.0) calls (pure multiplies -> zero GLSL NaN risk)!
#   - Layer 1: Golden-ratio phi-inflated counter-phason parallax sub-lattice
#   - Layer 2: Primary Penrose pentagrid + brushed dual-space tile shading
#   - Layer 3: Dynamic line thickness + traveling Ammann-bar light packets
#   - Layer 4: Phason-flip hexagons + kick radial harmonic ring + 5-fold rosettes
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Subtle architectural perspective tilt + hoisted rotation + scale",
    "    float pDen = max(0.50, 1.0 + q28 * scr.y * 0.72);",
    "    float invP = 1.0 / pDen;",
    "    float2 sp = scr * invP;",
    "    float2 pr = float2(sp.x * q14 - sp.y * q15, sp.x * q15 + sp.y * q14);",
    "    float2 p = pr * q13 + float2(q16, q17);",
    "    // Analytical pixel footprint in pentagrid coordinates (prevents line shimmer)",
    "    float aa = max(0.010, q13 * texsize.w * 2.4 * invP);",
    "    // 2. Cohesive 3-palette color chemistry (zero white/pink blowout)",
    "    //    A = Graphite & Smoked Bronze | B = Abyssal Viridian-Teal & Gold | C = Indigo-Amethyst & Copper",
    "    float3 leadCol  = lerp(lerp(float3(0.84, 0.46, 0.14), float3(0.10, 0.78, 0.64), q29), float3(0.46, 0.34, 0.92), q30);",
    "    float3 starCol  = lerp(lerp(float3(0.14, 0.56, 0.60), float3(0.82, 0.62, 0.18), q29), float3(0.68, 0.28, 0.62), q30);",
    "    float3 pulseCol = lerp(lerp(float3(0.24, 0.86, 0.78), float3(0.95, 0.72, 0.24), q29), float3(0.92, 0.42, 0.20), q30);",
    "    float3 ringCol  = lerp(lerp(float3(0.86, 0.28, 0.14), float3(0.12, 0.82, 0.86), q29), float3(0.36, 0.48, 0.96), q30);",
    "    float3 flipCol  = lerp(lerp(float3(0.86, 0.32, 0.10), float3(0.90, 0.60, 0.16), q29), float3(0.80, 0.22, 0.24), q30);",
    "    float3 sparkCol = lerp(float3(0.72, 0.68, 0.58), float3(0.42, 0.82, 0.94), q30);",
    "    float3 subTint  = lerp(lerp(float3(0.24, 0.18, 0.12), float3(0.08, 0.42, 0.38), q29), float3(0.28, 0.18, 0.52), q30);",
    "    // 3. Kick-triggered expanding radial harmonic ring (q31)",
    "    float rSp = length(sp);",
    "    float ringArg = (rSp - q31) * 4.8;",
    "    float ringBand = exp(-ringArg * ringArg) * smoothstep(3.2, 0.35, q31) * smoothstep(0.0, 0.10, q31);",
    "    // 4. Primary de Bruijn pentagrid basis vectors e_k = (cos(2*pi*k/5), sin(2*pi*k/5))",
    "    float s0 = p.x + q4;",
    "    float s1 = p.x *  0.30901699 + p.y *  0.95105652 + q5;",
    "    float s2 = p.x * -0.80901699 + p.y *  0.58778525 + q6;",
    "    float s3 = p.x * -0.80901699 + p.y * -0.58778525 + q7;",
    "    float s4 = p.x *  0.30901699 + p.y * -0.95105652 + q8;",
    "    float n0 = floor(s0); float n1 = floor(s1); float n2 = floor(s2); float n3 = floor(s3); float n4 = floor(s4);",
    "    float f0 = s0 - n0; float f1 = s1 - n1; float f2 = s2 - n2; float f3 = s3 - n3; float f4 = s4 - n4;",
    "    float d0 = min(f0, 1.0 - f0); float d1 = min(f1, 1.0 - f1); float d2 = min(f2, 1.0 - f2);",
    "    float d3 = min(f3, 1.0 - f3); float d4 = min(f4, 1.0 - f4);",
    "    // Track 3 smallest distances dMin1 <= dMin2 <= dMin3",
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
    "    // 5. Dual 5D perpendicular-space tile identity + brushed multi-palette facets",
    "    float2 ep = float2(",
    "        n0 - 0.80901699 * n1 + 0.30901699 * n2 + 0.30901699 * n3 - 0.80901699 * n4,",
    "             0.58778525 * n1 - 0.95105652 * n2 + 0.95105652 * n3 - 0.58778525 * n4",
    "    );",
    "    float hDot = n0 * 1.13 + n1 * 2.71 + n2 * 4.19 + n3 * 5.87 + n4 * 7.31;",
    "    float tHash = frac(sin(hDot * 12.9898) * 43758.5453);",
    "    float parity = frac((n0 + n1 + n2 + n3 + n4) * 0.5) * 2.0;",
    "    float epLen = length(ep);",
    "    float2 epN = ep / max(0.001, epLen);",
    "    float facet = 0.5 + 0.5 * (epN.x * q18 + epN.y * q19);",
    "    float3 palA_tile = lerp(float3(0.042, 0.046, 0.056) + float3(0.088, 0.078, 0.068) * (0.25 + 0.75 * tHash), float3(0.210, 0.112, 0.044) * (0.30 + 0.70 * facet), 0.32 + 0.42 * facet);",
    "    float3 palB_tile = lerp(float3(0.024, 0.068, 0.078) + float3(0.036, 0.094, 0.092) * (0.25 + 0.75 * tHash), float3(0.042, 0.195, 0.180) * (0.35 + 0.65 * parity), 0.36 + 0.40 * facet);",
    "    float3 palC_tile = lerp(float3(0.036, 0.030, 0.082) + float3(0.068, 0.046, 0.115) * (0.25 + 0.75 * tHash), float3(0.135, 0.062, 0.198) * (0.32 + 0.68 * facet), 0.34 + 0.42 * parity);",
    "    float3 tileBase = lerp(lerp(palA_tile, palB_tile, q29), palC_tile, q30);",
    "    float bevel = smoothstep(0.0, 0.12, dMin1);",
    "    float3 col = tileBase * (0.24 + 0.94 * bevel) * (0.76 + 0.32 * q1) + ringCol * ringBand * (0.045 + 0.14 * bevel);",
    "    // 6. Layer 1 (Background): Golden-ratio phi-inflated counter-phason parallax sub-lattice",
    "    float invPSub = 1.0 / max(0.46, 1.0 + q28 * scr.y * 0.92);",
    "    float2 spSub = scr * invPSub;",
    "    float2 prSub = float2(spSub.x * q14 - spSub.y * q15, spSub.x * q15 + spSub.y * q14);",
    "    float2 pSub = prSub * (q13 * 0.61803399) + float2(q16, q17) * 0.61803399 + float2(0.37, -0.23);",
    "    float gs0 = 0.1 - 0.61803399 * (q4 - 0.1);",
    "    float gs1 = 0.1 - 0.61803399 * (q5 - 0.1);",
    "    float gs2 = 0.1 - 0.61803399 * (q6 - 0.1);",
    "    float gs3 = 0.1 - 0.61803399 * (q7 - 0.1);",
    "    float gs4 = 0.1 - 0.61803399 * (q8 - 0.1);",
    "    float ss0 = pSub.x + gs0;",
    "    float ss1 = pSub.x *  0.30901699 + pSub.y *  0.95105652 + gs1;",
    "    float ss2 = pSub.x * -0.80901699 + pSub.y *  0.58778525 + gs2;",
    "    float ss3 = pSub.x * -0.80901699 + pSub.y * -0.58778525 + gs3;",
    "    float ss4 = pSub.x *  0.30901699 + pSub.y * -0.95105652 + gs4;",
    "    float sf0 = frac(ss0); float sf1 = frac(ss1); float sf2 = frac(ss2); float sf3 = frac(ss3); float sf4 = frac(ss4);",
    "    float sd0 = min(sf0, 1.0 - sf0); float sd1 = min(sf1, 1.0 - sf1); float sd2 = min(sf2, 1.0 - sf2);",
    "    float sd3 = min(sf3, 1.0 - sf3); float sd4 = min(sf4, 1.0 - sf4);",
    "    float dsMin1 = 10.0; float dsMin2 = 10.0;",
    "    float dsTmp = sd0; if (dsTmp < dsMin1) { dsMin2 = dsMin1; dsMin1 = dsTmp; } else if (dsTmp < dsMin2) { dsMin2 = dsTmp; }",
    "    dsTmp = sd1; if (dsTmp < dsMin1) { dsMin2 = dsMin1; dsMin1 = dsTmp; } else if (dsTmp < dsMin2) { dsMin2 = dsTmp; }",
    "    dsTmp = sd2; if (dsTmp < dsMin1) { dsMin2 = dsMin1; dsMin1 = dsTmp; } else if (dsTmp < dsMin2) { dsMin2 = dsTmp; }",
    "    dsTmp = sd3; if (dsTmp < dsMin1) { dsMin2 = dsMin1; dsMin1 = dsTmp; } else if (dsTmp < dsMin2) { dsMin2 = dsTmp; }",
    "    dsTmp = sd4; if (dsTmp < dsMin1) { dsMin2 = dsMin1; dsMin1 = dsTmp; } else if (dsTmp < dsMin2) { dsMin2 = dsTmp; }",
    "    float subEdge = 1.0 - smoothstep(0.0, aa * 1.15, dsMin1);",
    "    float subPin = exp(-dsMin2 * 20.0) * exp(-dsMin1 * 20.0);",
    "    // Keep recessed sub-lattice cleanly behind primary tile interiors",
    "    float subMask = smoothstep(0.015, 0.080, dMin1);",
    "    col += subTint * (subEdge * 1.15 + subPin * 1.45) * subMask * q25 * (0.50 + 0.45 * q1 + 0.35 * q2);",
    "    // 7. Layer 2 & 3: Music-reactive line thickness, star-partner family & Ammann-bar pulses",
    "    float eW = aa * (1.15 + 0.45 * q1 + 0.35 * q9 + 0.40 * ringBand);",
    "    float l0 = 1.0 - smoothstep(0.0, eW, d0);",
    "    float l1 = 1.0 - smoothstep(0.0, eW, d1);",
    "    float l2 = 1.0 - smoothstep(0.0, eW, d2);",
    "    float l3 = 1.0 - smoothstep(0.0, eW, d3);",
    "    float l4 = 1.0 - smoothstep(0.0, eW, d4);",
    "    float edgeAny = max(max(l0, l1), max(max(l2, l3), l4));",
    "    float leadEdge = l0 * q20 + l1 * q21 + l2 * q22 + l3 * q23 + l4 * q24;",
    "    float leadGlow = exp(-d0 * 13.0) * q20 + exp(-d1 * 13.0) * q21 + exp(-d2 * 13.0) * q22 + exp(-d3 * 13.0) * q23 + exp(-d4 * 13.0) * q24;",
    "    // Exact 144-deg golden-star partner family (+2 mod 5) highlighted on snares in Acts 1-3",
    "    float starEdge = l0 * q23 + l1 * q24 + l2 * q20 + l3 * q21 + l4 * q22;",
    "    // Base machined seams + kick radial harmonic ring boost (contrasting ringCol!)",
    "    col += lerp(float3(0.18, 0.20, 0.24), ringCol, ringBand * 0.95) * edgeAny * (0.52 + 0.26 * q1 + 0.85 * ringBand);",
    "    // Leading 16-beat family core + soft aura + contrasting 144-deg golden-star partner",
    "    float3 leadHi = lerp(leadCol, pulseCol, q10 * 0.48);",
    "    col += leadHi * leadEdge * (0.68 + 0.56 * q2 + 0.42 * q10);",
    "    col += leadCol * leadGlow * (0.18 + 0.32 * q2 + 0.24 * q10);",
    "    col += starCol * starEdge * (0.12 + 0.28 * q25 + 0.48 * q10 + 0.26 * q2);",
    "    // Traveling Ammann-bar energy packets along exact line tangents u_k = (-e_k.y, e_k.x) . p",
    "    float u0 = p.y;",
    "    float u1 = -0.95105652 * p.x + 0.30901699 * p.y;",
    "    float u2 = -0.58778525 * p.x - 0.80901699 * p.y;",
    "    float u3 =  0.58778525 * p.x - 0.80901699 * p.y;",
    "    float u4 =  0.95105652 * p.x + 0.30901699 * p.y;",
    "    float pt0 = (frac(u0 * 0.24 - q26 + 0.00) - 0.5) * 11.0;",
    "    float pt1 = (frac(u1 * 0.24 - q26 + 0.20) - 0.5) * 11.0;",
    "    float pt2 = (frac(u2 * 0.24 - q26 + 0.40) - 0.5) * 11.0;",
    "    float pt3 = (frac(u3 * 0.24 - q26 + 0.60) - 0.5) * 11.0;",
    "    float pt4 = (frac(u4 * 0.24 - q26 + 0.80) - 0.5) * 11.0;",
    "    float lg0 = exp(-d0 * 18.0); float lg1 = exp(-d1 * 18.0); float lg2 = exp(-d2 * 18.0); float lg3 = exp(-d3 * 18.0); float lg4 = exp(-d4 * 18.0);",
    "    float leadPkt = lg0 * q20 * exp(-pt0 * pt0) + lg1 * q21 * exp(-pt1 * pt1) + lg2 * q22 * exp(-pt2 * pt2) + lg3 * q23 * exp(-pt3 * pt3) + lg4 * q24 * exp(-pt4 * pt4);",
    "    // Counter-propagating packets on the golden-star partner during Acts 1-3",
    "    float pr0 = (frac(u0 * 0.24 + q26 * 0.75 + 0.00) - 0.5) * 11.5;",
    "    float pr1 = (frac(u1 * 0.24 + q26 * 0.75 + 0.33) - 0.5) * 11.5;",
    "    float pr2 = (frac(u2 * 0.24 + q26 * 0.75 + 0.66) - 0.5) * 11.5;",
    "    float pr3 = (frac(u3 * 0.24 + q26 * 0.75 + 0.99) - 0.5) * 11.5;",
    "    float pr4 = (frac(u4 * 0.24 + q26 * 0.75 + 0.32) - 0.5) * 11.5;",
    "    float starPkt = lg0 * q23 * exp(-pr0 * pr0) + lg1 * q24 * exp(-pr1 * pr1) + lg2 * q20 * exp(-pr2 * pr2) + lg3 * q21 * exp(-pr3 * pr3) + lg4 * q22 * exp(-pr4 * pr4);",
    "    col += pulseCol * leadPkt * (0.65 + 0.85 * q2 + 0.70 * q10);",
    "    col += starCol  * starPkt * (0.25 + 0.55 * q25) * (0.40 + 0.65 * q10);",
    "    // 8. Layer 4: Phason-flip hexagons, vertex glints & 5-fold symmetry rosette rings",
    "    float hexZone = exp(-dMin3 * 11.0) * exp(-dMin2 * 7.0);",
    "    float flipEdge = (1.0 - smoothstep(0.0, aa * 2.0, dMin1)) * exp(-dMin2 * 9.0);",
    "    float flipTile = hexZone * (0.30 + 0.70 * tHash) * (0.42 + 0.85 * q12 + 0.72 * q9 + 0.45 * ringBand);",
    "    float3 flipWarm = lerp(flipCol, pulseCol, q11 * 0.55);",
    "    col += flipWarm * flipTile * (0.50 + 0.65 * q12 + 0.45 * q9);",
    "    float nodeSpark = exp(-dMin2 * 24.0) * exp(-dMin1 * 24.0);",
    "    float tripleSpark = exp(-dMin3 * 22.0) * nodeSpark;",
    "    col += sparkCol * nodeSpark * (0.16 + 0.48 * q11 + 0.22 * q3 + 0.30 * ringBand);",
    "    col += pulseCol * (tripleSpark * (0.45 + 0.80 * q11 + 0.55 * q9) + flipEdge * (0.14 + 0.36 * q11));",
    "    // 5-fold Penrose rosette resonance rings at perpendicular-space symmetry centers (small epLen)",
    "    float rosMask = exp(-epLen * 0.62);",
    "    float rHex = sqrt(dMin1 * dMin1 + dMin2 * dMin2);",
    "    float rsd1 = (rHex - 0.16) * 28.0;",
    "    float rsd2 = (rHex - 0.08) * 34.0;",
    "    float rosRing = exp(-rsd1 * rsd1) * exp(-dMin3 * 6.0) * rosMask;",
    "    float rosInner = exp(-rsd2 * rsd2) * exp(-dMin3 * 8.0) * rosMask;",
    "    col += lerp(starCol, sparkCol, 0.35) * (rosRing + rosInner * 0.65 * q32) * q32 * (0.48 + 0.62 * q11 + 0.45 * q2);",
    "    // 9. Palette-matched restrained dark handoff wash (strictly 0.0 in silence)",
    "    float3 washCol = lerp(lerp(float3(0.060, 0.032, 0.016), float3(0.014, 0.052, 0.048), q29), float3(0.042, 0.022, 0.058), q30);",
    "    col += washCol * q27;",
    "    // 10. Pure #000000 void framing vignette + saturation-preserving filmic rolloff",
    "    float r2 = dot(scr, scr);",
    "    float vig = 1.0 - smoothstep(0.68, 2.88, r2);",
    "    float3 cV = max(float3(0.0, 0.0, 0.0), col * vig);",
    "    ret = cV / (1.0 + cV * 0.88) * 0.96;",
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
