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
    description="Generate nx1_phason_quasicrystal_v2.milk (crystal-propagating decagonal acoustic phonon waves, 5D Manhattan tile-hop illumination, directional Bragg shear wave, elastic lattice displacement, constructive wave interference)."
)
default_dir = os.environ.get("PHASON_V2_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PHASON_V2_OUT_NAME", "nx1_phason_quasicrystal_v2.milk")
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
# Domain VII, Idea #20 v2: CRYSTAL-PROPAGATING PHONON & PHASON QUASICRYSTAL
#   Replaces v1's isotropic circular kick ring with sound waves propagating
#   physically THROUGH the 5-fold Penrose quasicrystal lattice itself:
#     - Odd-kick decagonal phonon wave (Wave 1, q24) erupting from golden-angle
#       nucleation epicenters (ox1, oy1) anchored inside the crystal.
#     - Even-kick decagonal phonon wave (Wave 2, q12) erupting from the crystal
#       heart (pan_x, pan_y).
#     - Exact 5D Manhattan graph-hop distance (h1_t, h2_t) lighting whole
#       Penrose rhombs & decagonal shells tile-by-tile as each wave passes.
#     - Snare/Mid directional Bragg transverse shear plane wave (q31) sweeping
#       perpendicular to the active 16-beat crystal axis (leadDir = (q20, q21)).
#     - Real elastic lattice flexing (pEl = p + disp1 + disp2 + dispB).
#     - Constructive interference flashes (wCross) where waves collide.
#
#   - Pure analytical comp (PSVERSION_WARP=0, zero sampler_main reads -> zero ghosting)
#   - Zero screen-invariant sin/cos in comp (all frame trig hoisted to per_frame)
#   - Zero pow(x, 2.0) calls (explicit multiplies)
#   - Exact 5D -> 2D cut-and-project phason offsets (sum(gamma_k) = 0.5 identically)
#
# Exact q1..q32 register map (32 registers, zero collisions):
#   q1, q2, q3 : Low (sm0), Mid (0.5*(sm1+sm2)), Treble (sm3)
#   q4..q8     : primary gamma_0..gamma_4 (exact sum = 0.5 identically)
#   q9         : kick_env
#   q10        : snare_env
#   q11        : hat_env
#   q12        : wave2_h (even-kick crystal phonon wavefront in hops 0..34; 99.0 idle)
#   q13        : grid_scale (4.8..7.4 Act-modulated golden-ratio breathing)
#   q14, q15   : cos(cam_rot), sin(cam_rot) (drift + quantized 36-deg 8-beat steps)
#   q16, q17   : pan_x, pan_y (also Wave 2 epicenter)
#   q18, q19   : cos(light_ang), sin(light_ang)
#   q20, q21   : cos(fam_ang), sin(fam_ang) (smooth 16-beat leadDir axis vector)
#   q22, q23   : ox1, oy1 (odd-kick crystal nucleation epicenter in pentagrid space p)
#   q24        : wave1_h (odd-kick crystal phonon wavefront in hops 0..34; 99.0 idle)
#   q25        : sub_vis (0.04..0.95 phi-inflated parallax background sub-lattice)
#   q26        : pulse_ph (integrated Ammann-bar traveling packet phase, mod 100.0)
#   q27        : wash_env (palette-matched dark handoff wash, 0.0 in silence)
#   q28        : tilt_amt (0.04..0.42 architectural horizon tilt)
#   q29        : pal_ab (0..1: Graphite/Bronze -> Abyssal Viridian-Teal/Gold)
#   q30        : pal_c (0..1: -> Midnight Indigo-Amethyst/Burnished Copper)
#   q31        : bragg_pos (snare/mid Bragg shear plane wave; 99.0 idle)
#   q32        : rosette_amt (0.08..1.0: 5-fold symmetry rosette ring strength)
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
    "fam_step = 0; fam_ang = 0.0;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0;",
    "kick_par = 0; wave1_h = 99.0; wave2_h = 99.0; ox1 = 0.0; oy1 = 0.0; strike_ang = 0.7; bragg_pos = 99.0;",
    "ph_ux = 0.14; ph_uy = 0.08; ph_ang = 0.0;",
    "cam_drift = 0.0; rot_target = 0.0; rot_snap = 0.0; pan_x = 0.0; pan_y = 0.0; light_ang = 0.4;",
    "a0 = 1.0; a1 = 0.0; a2 = 0.0; a3 = 0.0;",
    "sub_vis = 0.04; tilt_sm = 0.04; scale_sm = 5.2; pal_ab_sm = 0.18; pal_c_sm = 0.08; ros_sm = 0.08;",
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
    # Smooth monotonic 16-beat crystal axis vector (q20, q21) — zero wrap-back jump!
    "fam_step = fam_step + new_fam;",
    "fam_ang = fam_ang + (fam_step * 1.25663706 - fam_ang) * min(1.0, dt * 3.8);",
    "q20 = cos(fam_ang); q21 = sin(fam_ang);",
    # Envelopes (strictly 0.0 in silence)
    "kick_env = if(is_kick, 1.0, kick_env * exp(-dt * 6.5));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "e12 = 0.5 * (n1 + n2);",
    "snare_flux = max(0.0, e12 - prev_e12);",
    "prev_e12 = e12;",
    "is_snare = band(is_active, above(snare_flux, 0.22));",
    "snare_env = if(band(is_active, above(snare_flux, 0.20)), min(1.0, snare_flux * 2.5), snare_env * exp(-dt * 8.0));",
    "snare_env = if(is_active, snare_env, 0.0);",
    "hat_flux = max(0.0, n3 - prev_e3);",
    "prev_e3 = n3;",
    "hat_env = if(band(is_active, above(hat_flux, 0.16)), min(1.0, hat_flux * 3.0), hat_env * exp(-dt * 14.0));",
    "hat_env = if(is_active, hat_env, 0.0);",
    "q9 = kick_env; q10 = snare_env; q11 = hat_env;",
    # Ping-pong dual crystal phonon wave dispatcher (Wave 1 odd kick / Wave 2 even kick)
    "is_k1 = band(is_kick, equal(kick_par, 0));",
    "is_k2 = band(is_kick, equal(kick_par, 1));",
    "kick_par = if(is_kick, 1 - kick_par, kick_par);",
    "strike_ang = strike_ang + if(is_k1, 2.3999632, 0.0);",
    "st_rad = 1.6 + 1.15 * sin(strike_ang * 1.618034);",
    "ox1 = if(is_k1, pan_x + cos(strike_ang) * st_rad, ox1);",
    "oy1 = if(is_k1, pan_y + sin(strike_ang) * st_rad, oy1);",
    "w_spd = 26.0 + 11.0 * sm0;",
    "wave1_h = if(is_k1, 0.35, min(99.0, wave1_h + dt * w_spd));",
    "wave2_h = if(is_k2, 0.35, min(99.0, wave2_h + dt * w_spd));",
    "wave1_h = if(is_active, wave1_h, 99.0);",
    "wave2_h = if(is_active, wave2_h, 99.0);",
    "q22 = ox1; q23 = oy1; q24 = wave1_h; q12 = wave2_h;",
    # Snare/Mid Directional Bragg Transverse Shear Plane Wave
    "trig_bragg = band(is_snare, above(bragg_pos, 3.0));",
    "bragg_pos = if(trig_bragg, -10.5, min(99.0, bragg_pos + dt * (22.0 + 9.0 * q2)));",
    "bragg_pos = if(is_active, bragg_pos, 99.0);",
    "q31 = bragg_pos;",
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
    # Stronger frequency-dominance steering on palette so real music shifts color dynamically
    "a_bias = min(1.0, dt * 4.5);",
    "bias_ab_sm = bias_ab_sm + (0.58 * (q2 - q1 * 0.55) + 0.22 * snare_env - bias_ab_sm) * a_bias;",
    "bias_c_sm  = bias_c_sm  + (0.62 * (q3 - q1 * 0.50) + 0.24 * hat_env   - bias_c_sm)  * a_bias;",
    "q25 = sub_vis;",
    "q28 = tilt_sm;",
    "q29 = max(0.0, min(1.0, pal_ab_sm + bias_ab_sm));",
    "q30 = max(0.0, min(1.0, pal_c_sm  + bias_c_sm));",
    "q32 = ros_sm;",
    # Restrained dark palette-matched handoff wash (strictly 0.0 in silence)
    "wash_trig = max(new_act, 0.55 * new_fam);",
    "wash_env = if(band(is_active, above(wash_trig, 0.0)), max(wash_env, wash_trig), wash_env * exp(-dt * 6.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "q27 = wash_env;",
    # 4. Exact 5D -> 2D Phason Vector (sum(gamma_k) = 0.5 identically every frame!)
    "ph_ang = ph_ang + dt * (0.23 + 0.18 * q2 + 0.14 * a3);",
    "ph_spd = 0.16 + 0.42 * sm0 + 0.95 * kick_env + 0.35 * a3;",
    "ph_ux = ph_ux + cos(ph_ang) * ph_spd * dt;",
    "ph_uy = ph_uy + sin(ph_ang * 1.13) * ph_spd * dt;",
    "q4 = 0.1 + ph_ux;",
    "q5 = 0.1 - 0.80901699 * ph_ux + 0.58778525 * ph_uy;",
    "q6 = 0.1 + 0.30901699 * ph_ux - 0.95105652 * ph_uy;",
    "q7 = 0.1 + 0.30901699 * ph_ux + 0.95105652 * ph_uy;",
    "q8 = 0.1 - 0.80901699 * ph_ux - 0.58778525 * ph_uy;",
    # 5. Quantized 5-fold clockwork rotation steps (+pi/5 every 8 beats on audio) + breathing
    "ang80 = beat80 * 0.078539816;",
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
    "q13 = max(4.8, min(7.4, scale_sm + 0.50 * sin(ang80) - 0.22 * kick_env));",
    "q14 = cos(cam_rot); q15 = sin(cam_rot);",
    "q16 = pan_x; q17 = pan_y;",
    "q18 = cos(light_ang); q19 = sin(light_ang);",
]

# ---------------------------------------------------------------------------
# comp: PURE ANALYTICAL CRYSTAL-PROPAGATING PHONON & PHASON QUASICRYSTAL
#   - ZERO sampler_main / GetPixel / GetBlur* reads -> ZERO previous-preset ghosting!
#   - ZERO screen-invariant sin/cos calls!
#   - ZERO pow(x, 2.0) calls (pure multiplies -> zero GLSL NaN risk)!
#   - NO isotropic circular ring: all beat waves follow the 5-fold crystal axes!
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
    "    // 2. Smooth leading-family & 144-deg star-partner weights derived from leadDir = (q20, q21)",
    "    float ld0 = q20;",
    "    float ld1 = q20 *  0.30901699 + q21 *  0.95105652;",
    "    float ld2 = q20 * -0.80901699 + q21 *  0.58778525;",
    "    float ld3 = q20 * -0.80901699 - q21 *  0.58778525;",
    "    float ld4 = q20 *  0.30901699 - q21 *  0.95105652;",
    "    float w0 = saturate((ld0 - 0.50) * 2.0); float w1 = saturate((ld1 - 0.50) * 2.0);",
    "    float w2 = saturate((ld2 - 0.50) * 2.0); float w3 = saturate((ld3 - 0.50) * 2.0); float w4 = saturate((ld4 - 0.50) * 2.0);",
    "    float st0 = saturate((-ld0 - 0.50) * 3.236); float st1 = saturate((-ld1 - 0.50) * 3.236);",
    "    float st2 = saturate((-ld2 - 0.50) * 3.236); float st3 = saturate((-ld3 - 0.50) * 3.236); float st4 = saturate((-ld4 - 0.50) * 3.236);",
    "    // 3. Cohesive 3-palette color chemistry + distinct acoustic wave colors (zero white/pink blowout)",
    "    float3 leadCol  = lerp(lerp(float3(0.84, 0.46, 0.14), float3(0.10, 0.78, 0.64), q29), float3(0.46, 0.34, 0.92), q30);",
    "    float3 starCol  = lerp(lerp(float3(0.14, 0.56, 0.60), float3(0.82, 0.62, 0.18), q29), float3(0.68, 0.28, 0.62), q30);",
    "    float3 pulseCol = lerp(lerp(float3(0.24, 0.86, 0.78), float3(0.95, 0.72, 0.24), q29), float3(0.92, 0.42, 0.20), q30);",
    "    float3 flipCol  = lerp(lerp(float3(0.86, 0.32, 0.10), float3(0.90, 0.60, 0.16), q29), float3(0.80, 0.22, 0.24), q30);",
    "    float3 sparkCol = lerp(float3(0.72, 0.68, 0.58), float3(0.42, 0.82, 0.94), q30);",
    "    float3 subTint  = lerp(lerp(float3(0.24, 0.18, 0.12), float3(0.08, 0.42, 0.38), q29), float3(0.28, 0.18, 0.52), q30);",
    "    float3 wave1Col = lerp(lerp(float3(0.94, 0.38, 0.12), float3(0.86, 0.68, 0.16), q29), float3(0.88, 0.28, 0.22), q30);",
    "    float3 wave2Col = lerp(lerp(float3(0.12, 0.82, 0.84), float3(0.16, 0.72, 0.96), q29), float3(0.32, 0.52, 0.96), q30);",
    "    float3 braggCol = lerp(lerp(float3(0.88, 0.62, 0.24), float3(0.24, 0.92, 0.68), q29), float3(0.76, 0.40, 0.92), q30);",
    "    float3 crossCol = lerp(float3(0.95, 0.78, 0.42), sparkCol, q30 * 0.65);",
    "    // 4. EXACT CRYSTAL-ANISOTROPIC DECAGONAL PHONON WAVES + BRAGG SHEAR PLANE WAVE",
    "    //    Wave 1: odd-kick wave erupting from golden-angle crystal epicenter (q22, q23)",
    "    float2 dp1 = p - float2(q22, q23);",
    "    float h1_c = abs(dp1.x) + abs(dp1.x * 0.30901699 + dp1.y * 0.95105652) + abs(dp1.x * -0.80901699 + dp1.y * 0.58778525) + abs(dp1.x * -0.80901699 - dp1.y * 0.58778525) + abs(dp1.x * 0.30901699 - dp1.y * 0.95105652);",
    "    float w1Alive = smoothstep(34.0, 22.0, q24) * smoothstep(0.0, 1.0, q24);",
    "    float w1Diff = h1_c - q24;",
    "    float w1cArg = w1Diff * 0.42;",
    "    float w1Crest = exp(-w1cArg * w1cArg) * w1Alive;",
    "    float w1Trail = smoothstep(1.8, -0.4, w1Diff) * exp(-max(0.0, -w1Diff) * 0.22) * w1Alive;",
    "    float w1Osc = sin(w1Diff * 2.0) * w1Trail;",
    "    float2 dir1 = dp1 / max(0.25, length(dp1));",
    "    float2 disp1 = dir1 * (w1Osc * 0.090 + w1Crest * 0.055);",
    "    //    Wave 2: even-kick wave erupting from central crystal heart (q16, q17)",
    "    float2 dp2 = pr * q13;",
    "    float h2_c = abs(dp2.x) + abs(dp2.x * 0.30901699 + dp2.y * 0.95105652) + abs(dp2.x * -0.80901699 + dp2.y * 0.58778525) + abs(dp2.x * -0.80901699 - dp2.y * 0.58778525) + abs(dp2.x * 0.30901699 - dp2.y * 0.95105652);",
    "    float w2Alive = smoothstep(34.0, 22.0, q12) * smoothstep(0.0, 1.0, q12);",
    "    float w2Diff = h2_c - q12;",
    "    float w2cArg = w2Diff * 0.42;",
    "    float w2Crest = exp(-w2cArg * w2cArg) * w2Alive;",
    "    float w2Trail = smoothstep(1.8, -0.4, w2Diff) * exp(-max(0.0, -w2Diff) * 0.22) * w2Alive;",
    "    float w2Osc = sin(w2Diff * 2.0) * w2Trail;",
    "    float2 dir2 = dp2 / max(0.25, length(dp2));",
    "    float2 disp2 = dir2 * (w2Osc * 0.090 + w2Crest * 0.055);",
    "    //    Wave 3: snare/mid directional Bragg transverse shear plane wave along leadDir",
    "    float sBragg = dp2.x * q20 + dp2.y * q21;",
    "    float bAlive = smoothstep(13.5, 8.0, q31) * smoothstep(-11.5, -8.5, q31);",
    "    float bDiff = sBragg - q31;",
    "    float bcArg = bDiff * 0.68;",
    "    float bCrest = exp(-bcArg * bcArg) * bAlive;",
    "    float bShear = sin(bDiff * 3.0) * exp(-abs(bDiff) * 0.46) * bAlive;",
    "    float2 dispB = float2(-q21, q20) * (bShear * 0.075);",
    "    //    Physical elastic lattice displacement!",
    "    float2 pEl = p + disp1 + disp2 + dispB;",
    "    float waveStrain = min(1.5, w1Crest + w2Crest + bCrest * 0.85);",
    "    // 5. Primary de Bruijn pentagrid evaluated on elastically flexed crystal coordinates pEl",
    "    float s0 = pEl.x + q4;",
    "    float s1 = pEl.x *  0.30901699 + pEl.y *  0.95105652 + q5;",
    "    float s2 = pEl.x * -0.80901699 + pEl.y *  0.58778525 + q6;",
    "    float s3 = pEl.x * -0.80901699 + pEl.y * -0.58778525 + q7;",
    "    float s4 = pEl.x *  0.30901699 + pEl.y * -0.95105652 + q8;",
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
    "    // 6. EXACT 5D MANHATTAN GRAPH-HOP DISTANCE FROM BOTH KICK EPICENTERS",
    "    //    Whole discrete Penrose tiles light up hop-by-hop as the acoustic wave travels!",
    "    float m1_0 = floor(q22 + q4);",
    "    float m1_1 = floor(q22 *  0.30901699 + q23 *  0.95105652 + q5);",
    "    float m1_2 = floor(q22 * -0.80901699 + q23 *  0.58778525 + q6);",
    "    float m1_3 = floor(q22 * -0.80901699 + q23 * -0.58778525 + q7);",
    "    float m1_4 = floor(q22 *  0.30901699 + q23 * -0.95105652 + q8);",
    "    float m2_0 = floor(q16 + q4);",
    "    float m2_1 = floor(q16 *  0.30901699 + q17 *  0.95105652 + q5);",
    "    float m2_2 = floor(q16 * -0.80901699 + q17 *  0.58778525 + q6);",
    "    float m2_3 = floor(q16 * -0.80901699 + q17 * -0.58778525 + q7);",
    "    float m2_4 = floor(q16 *  0.30901699 + q17 * -0.95105652 + q8);",
    "    float h1_t = abs(n0 - m1_0) + abs(n1 - m1_1) + abs(n2 - m1_2) + abs(n3 - m1_3) + abs(n4 - m1_4);",
    "    float h2_t = abs(n0 - m2_0) + abs(n1 - m2_1) + abs(n2 - m2_2) + abs(n3 - m2_3) + abs(n4 - m2_4);",
    "    float t1Arg = (h1_t - q24) * 0.56;",
    "    float t2Arg = (h2_t - q12) * 0.56;",
    "    float tileW1 = exp(-t1Arg * t1Arg) * w1Alive;",
    "    float tileW2 = exp(-t2Arg * t2Arg) * w2Alive;",
    "    float bTileArg = (floor(sBragg) - q31) * 0.80;",
    "    float tileBragg = exp(-bTileArg * bTileArg) * bAlive;",
    "    //    Constructive interference where crystal waves collide!",
    "    float wCross = min(1.0, (tileW1 + w1Crest) * (tileW2 + w2Crest) * 1.55 + (tileW1 + tileW2) * tileBragg * 1.25);",
    "    // 7. Dual 5D perpendicular-space tile identity + brushed multi-palette facets",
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
    "    float tileMask = (0.22 + 0.85 * bevel) * (0.65 + 0.35 * parity);",
    "    float3 tileWaveCol = wave1Col * (tileW1 * 0.48) + wave2Col * (tileW2 * 0.48) + braggCol * (tileBragg * 0.36) + crossCol * (wCross * 0.24);",
    "    float3 col = tileBase * (0.24 + 0.94 * bevel) * (0.76 + 0.32 * q1) + tileWaveCol * tileMask;",
    "    // 8. Layer 1 (Background): Golden-ratio phi-inflated parallax sub-lattice (echoes crystal waves!)",
    "    float invPSub = 1.0 / max(0.46, 1.0 + q28 * scr.y * 0.92);",
    "    float2 spSub = scr * invPSub;",
    "    float2 prSub = float2(spSub.x * q14 - spSub.y * q15, spSub.x * q15 + spSub.y * q14);",
    "    float2 pSub = prSub * (q13 * 0.61803399) + float2(q16, q17) * 0.61803399 + float2(0.37, -0.23) + (disp1 + disp2) * 0.35;",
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
    "    float subMask = smoothstep(0.015, 0.080, dMin1);",
    "    float subEcho = 1.0 + 0.55 * (w1Crest + w2Crest);",
    "    col += subTint * (subEdge * 1.15 + subPin * 1.45) * subMask * q25 * subEcho * (0.50 + 0.45 * q1 + 0.35 * q2);",
    "    // 9. Piezoelectric crystal edge conduction + traveling Ammann-bar packets",
    "    float eW = aa * (1.15 + 0.40 * q1 + 0.35 * (w1Crest + w2Crest) + 0.25 * bCrest);",
    "    float l0 = 1.0 - smoothstep(0.0, eW, d0);",
    "    float l1 = 1.0 - smoothstep(0.0, eW, d1);",
    "    float l2 = 1.0 - smoothstep(0.0, eW, d2);",
    "    float l3 = 1.0 - smoothstep(0.0, eW, d3);",
    "    float l4 = 1.0 - smoothstep(0.0, eW, d4);",
    "    float edgeAny = max(max(l0, l1), max(max(l2, l3), l4));",
    "    float leadEdge = l0 * w0 + l1 * w1 + l2 * w2 + l3 * w3 + l4 * w4;",
    "    float leadGlow = exp(-d0 * 13.0) * w0 + exp(-d1 * 13.0) * w1 + exp(-d2 * 13.0) * w2 + exp(-d3 * 13.0) * w3 + exp(-d4 * 13.0) * w4;",
    "    float starEdge = l0 * st0 + l1 * st1 + l2 * st2 + l3 * st3 + l4 * st4;",
    "    // Base machined seams + piezoelectric conduction along Wave 1, Wave 2, Bragg & crossings!",
    "    col += float3(0.18, 0.20, 0.24) * edgeAny * (0.50 + 0.24 * q1);",
    "    col += (wave1Col * w1Crest * 1.05 + wave2Col * w2Crest * 1.05 + braggCol * bCrest * 0.88 + crossCol * wCross * 0.85) * edgeAny;",
    "    float3 leadHi = lerp(leadCol, pulseCol, q10 * 0.48);",
    "    col += leadHi * leadEdge * (0.64 + 0.54 * q2 + 0.40 * q10);",
    "    col += leadCol * leadGlow * (0.16 + 0.30 * q2 + 0.22 * q10);",
    "    col += starCol * starEdge * (0.12 + 0.28 * q25 + 0.46 * q10 + 0.24 * q2);",
    "    // Traveling Ammann-bar energy packets along flexed line tangents",
    "    float ut0 = pEl.y;",
    "    float ut1 = -0.95105652 * pEl.x + 0.30901699 * pEl.y;",
    "    float ut2 = -0.58778525 * pEl.x - 0.80901699 * pEl.y;",
    "    float ut3 =  0.58778525 * pEl.x - 0.80901699 * pEl.y;",
    "    float ut4 =  0.95105652 * pEl.x + 0.30901699 * pEl.y;",
    "    float pt0 = (frac(ut0 * 0.24 - q26 + 0.00) - 0.5) * 11.0;",
    "    float pt1 = (frac(ut1 * 0.24 - q26 + 0.20) - 0.5) * 11.0;",
    "    float pt2 = (frac(ut2 * 0.24 - q26 + 0.40) - 0.5) * 11.0;",
    "    float pt3 = (frac(ut3 * 0.24 - q26 + 0.60) - 0.5) * 11.0;",
    "    float pt4 = (frac(ut4 * 0.24 - q26 + 0.80) - 0.5) * 11.0;",
    "    float lg0 = exp(-d0 * 18.0); float lg1 = exp(-d1 * 18.0); float lg2 = exp(-d2 * 18.0); float lg3 = exp(-d3 * 18.0); float lg4 = exp(-d4 * 18.0);",
    "    float leadPkt = lg0 * w0 * exp(-pt0 * pt0) + lg1 * w1 * exp(-pt1 * pt1) + lg2 * w2 * exp(-pt2 * pt2) + lg3 * w3 * exp(-pt3 * pt3) + lg4 * w4 * exp(-pt4 * pt4);",
    "    float pr0 = (frac(ut0 * 0.24 + q26 * 0.75 + 0.00) - 0.5) * 11.5;",
    "    float pr1 = (frac(ut1 * 0.24 + q26 * 0.75 + 0.33) - 0.5) * 11.5;",
    "    float pr2 = (frac(ut2 * 0.24 + q26 * 0.75 + 0.66) - 0.5) * 11.5;",
    "    float pr3 = (frac(ut3 * 0.24 + q26 * 0.75 + 0.99) - 0.5) * 11.5;",
    "    float pr4 = (frac(ut4 * 0.24 + q26 * 0.75 + 0.32) - 0.5) * 11.5;",
    "    float starPkt = lg0 * st0 * exp(-pr0 * pr0) + lg1 * st1 * exp(-pr1 * pr1) + lg2 * st2 * exp(-pr2 * pr2) + lg3 * st3 * exp(-pr3 * pr3) + lg4 * st4 * exp(-pr4 * pr4);",
    "    col += pulseCol * leadPkt * (0.62 + 0.80 * q2 + 0.65 * q10);",
    "    col += starCol  * starPkt * (0.25 + 0.55 * q25) * (0.38 + 0.60 * q10);",
    "    // 10. Strain-triggered phason-flip hexagons, vertex glints & 5-fold rosettes",
    "    float hexZone = exp(-dMin3 * 11.0) * exp(-dMin2 * 7.0);",
    "    float flipEdge = (1.0 - smoothstep(0.0, aa * 2.0, dMin1)) * exp(-dMin2 * 9.0);",
    "    float flipTile = hexZone * (0.30 + 0.70 * tHash) * (0.38 + 0.95 * waveStrain + 0.55 * q9);",
    "    float3 flipWarm = lerp(flipCol, crossCol, min(1.0, wCross * 0.85 + q11 * 0.40));",
    "    col += flipWarm * flipTile * (0.48 + 0.65 * waveStrain + 0.42 * q9);",
    "    float nodeSpark = exp(-dMin2 * 24.0) * exp(-dMin1 * 24.0);",
    "    float tripleSpark = exp(-dMin3 * 22.0) * nodeSpark;",
    "    col += sparkCol * nodeSpark * (0.16 + 0.48 * q11 + 0.22 * q3 + 0.55 * wCross);",
    "    col += lerp(pulseCol, crossCol, wCross) * (tripleSpark * (0.45 + 0.80 * q11 + 0.60 * waveStrain) + flipEdge * (0.14 + 0.36 * q11));",
    "    // 5-fold Penrose rosette resonance rings at perpendicular-space symmetry centers",
    "    float rosMask = exp(-epLen * 0.62);",
    "    float rHex = sqrt(dMin1 * dMin1 + dMin2 * dMin2);",
    "    float rsd1 = (rHex - 0.16) * 28.0;",
    "    float rsd2 = (rHex - 0.08) * 34.0;",
    "    float rosRing = exp(-rsd1 * rsd1) * exp(-dMin3 * 6.0) * rosMask;",
    "    float rosInner = exp(-rsd2 * rsd2) * exp(-dMin3 * 8.0) * rosMask;",
    "    col += lerp(starCol, sparkCol, 0.35) * (rosRing + rosInner * 0.65 * q32) * (q32 * (0.48 + 0.62 * q11 + 0.45 * q2) + 0.38 * waveStrain);",
    "    // 11. Palette-matched restrained dark handoff wash (strictly 0.0 in silence)",
    "    float3 washCol = lerp(lerp(float3(0.060, 0.032, 0.016), float3(0.014, 0.052, 0.048), q29), float3(0.042, 0.022, 0.058), q30);",
    "    col += washCol * q27;",
    "    // 12. Pure #000000 void framing vignette + saturation-preserving filmic rolloff",
    "    float r2 = dot(scr, scr);",
    "    float vig = 1.0 - smoothstep(0.68, 2.88, r2);",
    "    float3 cV = max(float3(0.0, 0.0, 0.0), col * vig);",
    "    ret = cV / (1.0 + cV * 1.02) * 0.95;",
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
