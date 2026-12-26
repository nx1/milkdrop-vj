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
    description="Generate nx1_phason_quasicrystal_v4.milk (5-axis coupled longitudinal crystal phonons with variable wave thickness/wavelengths, blacklight psytrance jewel colors, prismatic edge dispersion, and obsidian tile bevels)."
)
default_dir = os.environ.get("PHASON_V4_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PHASON_V4_OUT_NAME", "nx1_phason_quasicrystal_v4.milk")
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
# Domain VII, Idea #20 v4: PSYTRANCE BLACKLIGHT CRYSTAL PHONONS (VARIABLE WAVELENGTHS)
#   Builds on v3's coherent 5-axis coupled longitudinal crystal phonon structure:
#     - Favorites-inspired color & optics:
#         * PieturP HSL / cosine jewel wheel: pure squared-cosine jewel hues
#           (acid emerald green, ruby crimson red, electric cobalt blue,
#           ultraviolet purple, abyssal cyan — zero muddy sepia, zero white blowout).
#         * Tripgnosis Blacklight Remix: deep obsidian tile centers with glowing
#           cut-crystal inner bevel rims against pure #000000 void.
#         * suksma colormuze: prismatic RGB chromatic dispersion fringes along
#           actively vibrating crystal lines.
#         * Hue-preserving peak-channel filmic rolloff (keeps 100% color purity
#           while hard-capping max_channel <= ~223/255).
#     - Variable Oscillation Wave Thickness (Wavelengths):
#         * Dynamic wavenumber q30 (0.85..2.85) varies continuously across time,
#           4 Acts, and Low-vs-High balance — shifting smoothly from broad tectonic
#           crystal swells to razor-fine high-frequency harmonic ripples.
#         * Per-axis golden-harmonic multipliers (0.80x..1.42x) so thick and thin
#           waves intersect simultaneously across different crystal axes.
#         * Exact scale-invariant non-inverting bound: u_i = (0.56 / k_i) * sin(dl_i * k_i) * env_i
#           guarantees |du_i/dx_i| <= 0.56 < 1.0 at every wavelength.
#
# Exact q1..q32 register map (32 registers, zero collisions):
#   q1, q2, q3 : Low (sm0), Mid (0.5*(sm1+sm2)), Treble (sm3)
#   q4..q8     : primary gamma_0..gamma_4 (exact sum = 0.5 identically)
#   q9..q13    : wp0..wp4 (5 coupled axis wave positions -13.5..+13.5; 99.0 idle)
#   q14..q18   : wa0..wa4 (5 coupled axis wave amplitudes 0.0..1.0; 0.0 in silence)
#   q19        : grid_scale (4.8..7.4 Act-modulated golden-ratio breathing)
#   q20, q21   : cos(cam_rot), sin(cam_rot) (drift + 8-beat 36-deg steps; also key light)
#   q22, q23   : pan_x, pan_y
#   q24        : tilt_amt (0.04..0.40 architectural perspective tilt; also drives rosAmt)
#   q25        : hat_env (optical phonon flexural buzz & vertex sparks; 0.0 in silence)
#   q26        : pulse_ph (Ammann-bar bond energy packet phase, mod 100.0)
#   q27        : sub_vis (0.04..0.92 phi-inflated parallax sub-lattice visibility)
#   q28        : hue_base (0..1 monotonic psytrance jewel base hue across 128-beat cycle)
#   q29        : hue_spread (0.18..0.35 per-axis chromatic contrast spread)
#   q30        : wave_k (0.85..2.85 dynamic wave wavenumber / inverse wavelength!)
#   q31        : opt_ph (fast optical phonon phase for bond flex, mod 20*pi)
#   q32        : wash_env (restrained dark jewel handoff flash, 0.0 in silence)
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
    "has_t = 0; prev_t = 0; t_elap = 0; pulse_ph = 0.0; opt_ph = 0.0; wl_ph = 0.0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0;",
    "prev_fam = -1; prev_act = -1; prev_step8 = -1;",
    "kick_env = 0.0; hat_env = 0.0; wash_env = 0.0;",
    "wp0 = 99.0; wp1 = 99.0; wp2 = 99.0; wp3 = 99.0; wp4 = 99.0;",
    "wv0 = 1.0; wv1 = 1.0; wv2 = 1.0; wv3 = 1.0; wv4 = 1.0;",
    "wa0 = 0.0; wa1 = 0.0; wa2 = 0.0; wa3 = 0.0; wa4 = 0.0;",
    "wr0 = 1; wr1 = 1; wr2 = 1; wr3 = 1; wr4 = 1;",
    "strike_ax = 0; dir_flip = 1.0;",
    "ph_ux = 0.14; ph_uy = 0.08; ph_ang = 0.0;",
    "cam_drift = 0.0; rot_target = 0.0; rot_snap = 0.0; pan_x = 0.0; pan_y = 0.0;",
    "a0 = 1.0; a1 = 0.0; a2 = 0.0; a3 = 0.0;",
    "sub_vis = 0.05; tilt_sm = 0.04; scale_sm = 5.2; hsp_sm = 0.20; wk_sm = 1.25;",
    "hue_drift = 0.0;",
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
    "is_snare = band(is_active, above(snare_flux, 0.21));",
    "hat_flux = max(0.0, n3 - prev_e3);",
    "prev_e3 = n3;",
    "hat_env = if(band(is_active, above(hat_flux, 0.16)), min(1.0, hat_flux * 3.0), hat_env * exp(-dt * 14.0));",
    "hat_env = if(is_active, hat_env, 0.0);",
    "q25 = hat_env;",
    # 4. 5-AXIS COUPLED LONGITUDINAL CRYSTAL WAVE RESONATOR
    "c_L = 17.5 + 7.5 * sm0;",
    "wp0 = if(above(wa0, 0.02), wp0 + dt * c_L * wv0, 99.0);",
    "wp1 = if(above(wa1, 0.02), wp1 + dt * c_L * wv1, 99.0);",
    "wp2 = if(above(wa2, 0.02), wp2 + dt * c_L * wv2, 99.0);",
    "wp3 = if(above(wa3, 0.02), wp3 + dt * c_L * wv3, 99.0);",
    "wp4 = if(above(wa4, 0.02), wp4 + dt * c_L * wv4, 99.0);",
    "wa0 = wa0 * exp(-dt * (0.95 + 1.4 * above(abs(wp0), 11.5)));",
    "wa1 = wa1 * exp(-dt * (0.95 + 1.4 * above(abs(wp1), 11.5)));",
    "wa2 = wa2 * exp(-dt * (0.95 + 1.4 * above(abs(wp2), 11.5)));",
    "wa3 = wa3 * exp(-dt * (0.95 + 1.4 * above(abs(wp3), 11.5)));",
    "wa4 = wa4 * exp(-dt * (0.95 + 1.4 * above(abs(wp4), 11.5)));",
    "wa0 = if(above(abs(wp0), 14.5), 0.0, wa0);",
    "wa1 = if(above(abs(wp1), 14.5), 0.0, wa1);",
    "wa2 = if(above(abs(wp2), 14.5), 0.0, wa2);",
    "wa3 = if(above(abs(wp3), 14.5), 0.0, wa3);",
    "wa4 = if(above(abs(wp4), 14.5), 0.0, wa4);",
    "wp0 = if(below(wa0, 0.02), 99.0, wp0);",
    "wp1 = if(below(wa1, 0.02), 99.0, wp1);",
    "wp2 = if(below(wa2, 0.02), 99.0, wp2);",
    "wp3 = if(below(wa3, 0.02), 99.0, wp3);",
    "wp4 = if(below(wa4, 0.02), 99.0, wp4);",
    # Kick launches primary longitudinal wave in 144-deg star-jump sequence (0->2->4->1->3->0)
    "n_ax = strike_ax + 2; n_ax = n_ax - int(n_ax * 0.2) * 5;",
    "strike_ax = if(is_kick, n_ax, strike_ax);",
    "dir_flip = if(is_kick, -dir_flip, dir_flip);",
    "k0 = band(is_kick, equal(strike_ax, 0)); k1 = band(is_kick, equal(strike_ax, 1));",
    "k2 = band(is_kick, equal(strike_ax, 2)); k3 = band(is_kick, equal(strike_ax, 3)); k4 = band(is_kick, equal(strike_ax, 4));",
    "wp0 = if(k0, -10.5 * dir_flip, wp0); wv0 = if(k0, dir_flip, wv0); wa0 = if(k0, 1.0, wa0); wr0 = if(k0, 0, wr0);",
    "wp1 = if(k1, -10.5 * dir_flip, wp1); wv1 = if(k1, dir_flip, wv1); wa1 = if(k1, 1.0, wa1); wr1 = if(k1, 0, wr1);",
    "wp2 = if(k2, -10.5 * dir_flip, wp2); wv2 = if(k2, dir_flip, wv2); wa2 = if(k2, 1.0, wa2); wr2 = if(k2, 0, wr2);",
    "wp3 = if(k3, -10.5 * dir_flip, wp3); wv3 = if(k3, dir_flip, wv3); wa3 = if(k3, 1.0, wa3); wr3 = if(k3, 0, wr3);",
    "wp4 = if(k4, -10.5 * dir_flip, wp4); wv4 = if(k4, dir_flip, wv4); wa4 = if(k4, 1.0, wa4); wr4 = if(k4, 0, wr4);",
    # Coupled vertex refraction into 144-deg star partner j = (k + 2) % 5 (order-independent!)
    "cr0 = band(equal(wr0, 0), band(above(wa0, 0.35), below(abs(wp0), 1.35)));",
    "cr1 = band(equal(wr1, 0), band(above(wa1, 0.35), below(abs(wp1), 1.35)));",
    "cr2 = band(equal(wr2, 0), band(above(wa2, 0.35), below(abs(wp2), 1.35)));",
    "cr3 = band(equal(wr3, 0), band(above(wa3, 0.35), below(abs(wp3), 1.35)));",
    "cr4 = band(equal(wr4, 0), band(above(wa4, 0.35), below(abs(wp4), 1.35)));",
    "wr0 = if(cr0, 1, wr0); wr1 = if(cr1, 1, wr1); wr2 = if(cr2, 1, wr2); wr3 = if(cr3, 1, wr3); wr4 = if(cr4, 1, wr4);",
    "s_wa0 = wa0; s_wa1 = wa1; s_wa2 = wa2; s_wa3 = wa3; s_wa4 = wa4;",
    "s_wv0 = wv0; s_wv1 = wv1; s_wv2 = wv2; s_wv3 = wv3; s_wv4 = wv4;",
    "rf0 = band(cr3, below(s_wa0, 0.38)); rf1 = band(cr4, below(s_wa1, 0.38));",
    "rf2 = band(cr0, below(s_wa2, 0.38)); rf3 = band(cr1, below(s_wa3, 0.38)); rf4 = band(cr2, below(s_wa4, 0.38));",
    "wp0 = if(rf0, 0.0, wp0); wv0 = if(rf0, -s_wv3, wv0); wa0 = if(rf0, max(s_wa0, s_wa3 * 0.80), wa0); wr0 = if(rf0, 1, wr0);",
    "wp1 = if(rf1, 0.0, wp1); wv1 = if(rf1, -s_wv4, wv1); wa1 = if(rf1, max(s_wa1, s_wa4 * 0.80), wa1); wr1 = if(rf1, 1, wr1);",
    "wp2 = if(rf2, 0.0, wp2); wv2 = if(rf2, -s_wv0, wv2); wa2 = if(rf2, max(s_wa2, s_wa0 * 0.80), wa2); wr2 = if(rf2, 1, wr2);",
    "wp3 = if(rf3, 0.0, wp3); wv3 = if(rf3, -s_wv1, wv3); wa3 = if(rf3, max(s_wa3, s_wa1 * 0.80), wa3); wr3 = if(rf3, 1, wr3);",
    "wp4 = if(rf4, 0.0, wp4); wv4 = if(rf4, -s_wv2, wv4); wa4 = if(rf4, max(s_wa4, s_wa2 * 0.80), wa4); wr4 = if(rf4, 1, wr4);",
    # Snare/Mid excites the 72-deg adjacent axis
    "sn_ax = strike_ax + 1; sn_ax = sn_ax - int(sn_ax * 0.2) * 5;",
    "sn0 = band(is_snare, band(equal(sn_ax, 0), below(wa0, 0.42)));",
    "sn1 = band(is_snare, band(equal(sn_ax, 1), below(wa1, 0.42)));",
    "sn2 = band(is_snare, band(equal(sn_ax, 2), below(wa2, 0.42)));",
    "sn3 = band(is_snare, band(equal(sn_ax, 3), below(wa3, 0.42)));",
    "sn4 = band(is_snare, band(equal(sn_ax, 4), below(wa4, 0.42)));",
    "wp0 = if(sn0, 9.8 * dir_flip, wp0); wv0 = if(sn0, -dir_flip, wv0); wa0 = if(sn0, 0.84, wa0); wr0 = if(sn0, 1, wr0);",
    "wp1 = if(sn1, 9.8 * dir_flip, wp1); wv1 = if(sn1, -dir_flip, wv1); wa1 = if(sn1, 0.84, wa1); wr1 = if(sn1, 1, wr1);",
    "wp2 = if(sn2, 9.8 * dir_flip, wp2); wv2 = if(sn2, -dir_flip, wv2); wa2 = if(sn2, 0.84, wa2); wr2 = if(sn2, 1, wr2);",
    "wp3 = if(sn3, 9.8 * dir_flip, wp3); wv3 = if(sn3, -dir_flip, wv3); wa3 = if(sn3, 0.84, wa3); wr3 = if(sn3, 1, wr3);",
    "wp4 = if(sn4, 9.8 * dir_flip, wp4); wv4 = if(sn4, -dir_flip, wv4); wa4 = if(sn4, 0.84, wa4); wr4 = if(sn4, 1, wr4);",
    # Silence gate forces clean rest state
    "wa0 = if(is_active, wa0, 0.0); wa1 = if(is_active, wa1, 0.0); wa2 = if(is_active, wa2, 0.0); wa3 = if(is_active, wa3, 0.0); wa4 = if(is_active, wa4, 0.0);",
    "wp0 = if(is_active, wp0, 99.0); wp1 = if(is_active, wp1, 99.0); wp2 = if(is_active, wp2, 99.0); wp3 = if(is_active, wp3, 99.0); wp4 = if(is_active, wp4, 99.0);",
    "wr0 = if(is_active, wr0, 1); wr1 = if(is_active, wr1, 1); wr2 = if(is_active, wr2, 1); wr3 = if(is_active, wr3, 1); wr4 = if(is_active, wr4, 1);",
    "q9 = wp0; q10 = wp1; q11 = wp2; q12 = wp3; q13 = wp4;",
    "q14 = wa0; q15 = wa1; q16 = wa2; q17 = wa3; q18 = wa4;",
    # 5. Smooth 4-Act 128-beat progressive arc + Dynamic Wavelength Thickness (q30) + Psytrance Hue (q28, q29)
    "aa_act = min(1.0, dt * 1.1);",
    "a0 = a0 + (equal(act_idx, 0) - a0) * aa_act;",
    "a1 = a1 + (equal(act_idx, 1) - a1) * aa_act;",
    "a2 = a2 + (equal(act_idx, 2) - a2) * aa_act;",
    "a3 = a3 + (equal(act_idx, 3) - a3) * aa_act;",
    "end_fade = max(0.0, min(1.0, (beat128 - 120.0) * 0.125));",
    "inv_ef = 1.0 - end_fade;",
    "t_sub   = (0.05 * a0 + 0.92 * a1 + 0.90 * a2 + 0.72 * a3) * inv_ef + 0.05 * end_fade;",
    "t_tilt  = (0.04 * a0 + 0.16 * a1 + 0.40 * a2 + 0.24 * a3) * inv_ef + 0.04 * end_fade;",
    "t_scale = (5.20 * a0 + 6.20 * a1 + 4.90 * a2 + 7.40 * a3) * inv_ef + 5.20 * end_fade;",
    "t_hsp   = (0.19 * a0 + 0.27 * a1 + 0.35 * a2 + 0.28 * a3) * inv_ef + 0.19 * end_fade;",
    "a_st = min(1.0, dt * 1.4);",
    "sub_vis  = sub_vis  + (t_sub   - sub_vis)  * a_st;",
    "tilt_sm  = tilt_sm  + (t_tilt  - tilt_sm)  * a_st;",
    "scale_sm = scale_sm + (t_scale - scale_sm) * a_st;",
    "hsp_sm   = hsp_sm   + (t_hsp   - hsp_sm)   * a_st;",
    # Dynamic wave thickness / wavenumber q30 (0.78 = thick tectonic swell .. 3.00 = tight fine ripples)
    "wl_ph = wl_ph + dt * (0.34 + 0.24 * q2);",
    "wl_ph = wl_ph - int(wl_ph * 0.0159154943) * 62.831853;",
    "t_wk_base = (1.10 * a0 + 2.25 * a1 + 1.75 * a2 + 0.98 * a3) * inv_ef + 1.10 * end_fade;",
    "t_wk = max(0.78, min(3.00, t_wk_base + 0.72 * sin(wl_ph) + 0.28 * cos(wl_ph * 1.618034) + 0.48 * (q3 - q1)));",
    "wk_sm = wk_sm + (t_wk - wk_sm) * min(1.0, dt * 2.4);",
    # Monotonic seamless psytrance jewel hue wheel across 128 beats (0.24 UV purple/cobalt -> emerald -> ruby -> UV purple)
    "hue_drift = hue_drift + dt * (0.020 * q2 + 0.026 * q3);",
    "hue_raw = 0.24 + beat128 * 0.0078125 + hue_drift + 0.05 * (q3 - q1);",
    "hue_base = hue_raw - int(hue_raw);",
    "hue_base = if(below(hue_base, 0.0), hue_base + 1.0, hue_base);",
    "q24 = tilt_sm;",
    "q27 = sub_vis;",
    "q28 = hue_base;",
    "q29 = hsp_sm;",
    "q30 = wk_sm;",
    # Restrained dark jewel handoff flash (strictly 0.0 in silence)
    "wash_trig = max(new_act, 0.55 * new_fam);",
    "wash_env = if(band(is_active, above(wash_trig, 0.0)), max(wash_env, wash_trig), wash_env * exp(-dt * 6.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "q32 = wash_env;",
    # 6. Exact 5D -> 2D Phason Vector (sum(gamma_k) = 0.5 identically every frame!)
    "ph_ang = ph_ang + dt * (0.23 + 0.18 * q2 + 0.14 * a3);",
    "ph_spd = 0.14 + 0.38 * sm0 + 0.85 * kick_env + 0.32 * a3;",
    "ph_ux = ph_ux + cos(ph_ang) * ph_spd * dt;",
    "ph_uy = ph_uy + sin(ph_ang * 1.13) * ph_spd * dt;",
    "q4 = 0.1 + ph_ux;",
    "q5 = 0.1 - 0.80901699 * ph_ux + 0.58778525 * ph_uy;",
    "q6 = 0.1 + 0.30901699 * ph_ux - 0.95105652 * ph_uy;",
    "q7 = 0.1 + 0.30901699 * ph_ux + 0.95105652 * ph_uy;",
    "q8 = 0.1 - 0.80901699 * ph_ux - 0.58778525 * ph_uy;",
    # 7. Quantized 5-fold clockwork rotation steps (+pi/5 every 8 beats on audio) + optical phonon phase
    "ang80 = beat80 * 0.078539816;",
    "cam_drift = cam_drift + dt * (0.032 + 0.025 * q2);",
    "rot_target = rot_target + if(band(is_active, new_step8), 0.62831853, 0.0);",
    "rot_snap = rot_snap + (rot_target - rot_snap) * min(1.0, dt * 4.2);",
    "cam_rot = cam_drift + rot_snap;",
    "pan_x = pan_x + dt * (0.055 * cos(ang80));",
    "pan_y = pan_y + dt * (0.055 * sin(ang80));",
    "pulse_ph = pulse_ph + dt * (0.28 + 0.65 * q2 + 0.85 * kick_env);",
    "pulse_ph = pulse_ph - int(pulse_ph * 0.01) * 100.0;",
    "opt_ph = opt_ph + dt * (14.0 + 18.0 * sm3 + 22.0 * hat_env);",
    "opt_ph = opt_ph - int(opt_ph * 0.0159154943) * 62.831853;",
    "q19 = max(4.8, min(7.4, scale_sm + 0.50 * sin(ang80) - 0.22 * kick_env));",
    "q20 = cos(cam_rot); q21 = sin(cam_rot);",
    "q22 = pan_x; q23 = pan_y;",
    "q26 = pulse_ph;",
    "q31 = opt_ph;",
]

# ---------------------------------------------------------------------------
# comp: PURE ANALYTICAL PSYTRANCE BLACKLIGHT CRYSTAL PHONONS (VARIABLE WAVELENGTHS)
#   - ZERO sampler_main / GetPixel / GetBlur* reads -> ZERO ghosting!
#   - ZERO circular or decagonal ring overlays!
#   - ZERO pow(x, 2.0) calls!
#   - Hue-preserving peak-channel filmic rolloff -> 100% jewel color saturation,
#     strictly capped <= ~223/255 against true #000000 black!
# ---------------------------------------------------------------------------
comp = [
    "float3 jCol(float h)",
    "{",
    "    float3 c = 0.5 + 0.5 * cos(6.2831853 * (h + float3(0.00, 0.34, 0.68)));",
    "    return c * c;",
    "}",
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Subtle architectural perspective tilt + hoisted rotation + scale",
    "    float pDen = max(0.50, 1.0 + q24 * scr.y * 0.72);",
    "    float invP = 1.0 / pDen;",
    "    float2 sp = scr * invP;",
    "    float2 pr = float2(sp.x * q20 - sp.y * q21, sp.x * q21 + sp.y * q20);",
    "    float2 dp = pr * q19;",
    "    float2 p = dp + float2(q22, q23);",
    "    float aa = max(0.010, q19 * texsize.w * 2.4 * invP);",
    "    float rosAmt = saturate(q24 * 2.5);",
    "    // 2. Project centered dp onto the 5 crystal normals e_k & pan-anchored p onto tangents ut_k",
    "    float x0 = dp.x;",
    "    float x1 = dp.x *  0.30901699 + dp.y *  0.95105652;",
    "    float x2 = dp.x * -0.80901699 + dp.y *  0.58778525;",
    "    float x3 = dp.x * -0.80901699 - dp.y *  0.58778525;",
    "    float x4 = dp.x *  0.30901699 - dp.y *  0.95105652;",
    "    float ut0 = p.y;",
    "    float ut1 = -0.95105652 * p.x + 0.30901699 * p.y;",
    "    float ut2 = -0.58778525 * p.x - 0.80901699 * p.y;",
    "    float ut3 =  0.58778525 * p.x - 0.80901699 * p.y;",
    "    float ut4 =  0.95105652 * p.x + 0.30901699 * p.y;",
    "    // 3. VARIABLE-THICKNESS 5-AXIS LONGITUDINAL PHONONS (NON-INVERTING AT ALL WAVELENGTHS!)",
    "    //    Per-axis golden-harmonic wavenumbers around q30 (0.85 thick .. 2.85 thin).",
    "    //    Amplitude = 0.56 / k_i => |du_i/dx_i| <= 0.56 < 1.0 ALWAYS!",
    "    float k0 = q30 * 0.80; float k1 = q30 * 1.22; float k2 = q30 * 0.94; float k3 = q30 * 1.42; float k4 = q30 * 1.06;",
    "    float dl0 = x0 - q9;  float ga0 = dl0 * (0.24 * k0); float env0 = exp(-ga0 * ga0) * q14;",
    "    float dl1 = x1 - q10; float ga1 = dl1 * (0.24 * k1); float env1 = exp(-ga1 * ga1) * q15;",
    "    float dl2 = x2 - q11; float ga2 = dl2 * (0.24 * k2); float env2 = exp(-ga2 * ga2) * q16;",
    "    float dl3 = x3 - q12; float ga3 = dl3 * (0.24 * k3); float env3 = exp(-ga3 * ga3) * q17;",
    "    float dl4 = x4 - q13; float ga4 = dl4 * (0.24 * k4); float env4 = exp(-ga4 * ga4) * q18;",
    "    float u0 = (0.56 / k0) * sin(dl0 * k0) * env0; float eps0 = cos(dl0 * k0) * env0;",
    "    float u1 = (0.56 / k1) * sin(dl1 * k1) * env1; float eps1 = cos(dl1 * k1) * env1;",
    "    float u2 = (0.56 / k2) * sin(dl2 * k2) * env2; float eps2 = cos(dl2 * k2) * env2;",
    "    float u3 = (0.56 / k3) * sin(dl3 * k3) * env3; float eps3 = cos(dl3 * k3) * env3;",
    "    float u4 = (0.56 / k4) * sin(dl4 * k4) * env4; float eps4 = cos(dl4 * k4) * env4;",
    "    // Taut flexural micro-vibration along each excited crystal line (optical phonon buzz)",
    "    float hBuzz = 0.018 * q25 * (0.35 + 0.65 * q3);",
    "    float flex0 = (0.038 * env0 + hBuzz) * sin(ut0 * 2.7 - q31 + 0.000000);",
    "    float flex1 = (0.038 * env1 + hBuzz) * sin(ut1 * 2.7 - q31 + 1.256637);",
    "    float flex2 = (0.038 * env2 + hBuzz) * sin(ut2 * 2.7 - q31 + 2.513274);",
    "    float flex3 = (0.038 * env3 + hBuzz) * sin(ut3 * 2.7 - q31 + 3.769911);",
    "    float flex4 = (0.038 * env4 + hBuzz) * sin(ut4 * 2.7 - q31 + 5.026548);",
    "    // 4. Primary de Bruijn pentagrid WITH variable-wavelength longitudinal waves built in",
    "    float s0 = p.x + q4 + u0 + flex0;",
    "    float s1 = p.x *  0.30901699 + p.y *  0.95105652 + q5 + u1 + flex1;",
    "    float s2 = p.x * -0.80901699 + p.y *  0.58778525 + q6 + u2 + flex2;",
    "    float s3 = p.x * -0.80901699 + p.y * -0.58778525 + q7 + u3 + flex3;",
    "    float s4 = p.x *  0.30901699 + p.y * -0.95105652 + q8 + u4 + flex4;",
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
    "    // 5. Mechanical strain tensor metrics",
    "    float st0 = abs(eps0); float st1 = abs(eps1); float st2 = abs(eps2); float st3 = abs(eps3); float st4 = abs(eps4);",
    "    float cp0 = max(0.0, eps0); float tn0 = max(0.0, -eps0);",
    "    float cp1 = max(0.0, eps1); float tn1 = max(0.0, -eps1);",
    "    float cp2 = max(0.0, eps2); float tn2 = max(0.0, -eps2);",
    "    float cp3 = max(0.0, eps3); float tn3 = max(0.0, -eps3);",
    "    float cp4 = max(0.0, eps4); float tn4 = max(0.0, -eps4);",
    "    float strSum = st0 + st1 + st2 + st3 + st4;",
    "    float strMax = max(max(st0, st1), max(max(st2, st3), st4));",
    "    float strCross = saturate((strSum - strMax) * strMax * 2.4);",
    "    float epsSum = eps0 + eps1 + eps2 + eps3 + eps4;",
    "    // 6. Per-axis Psytrance Blacklight Jewel Color Wheel (vivid emerald, ruby, cobalt, UV purple!)",
    "    float h0 = q28;",
    "    float h1 = q28 + q29;",
    "    float h2 = q28 + q29 * 2.0;",
    "    float h3 = q28 + q29 * 3.0;",
    "    float h4 = q28 + q29 * 4.0;",
    "    float3 cC0 = jCol(h0);        float3 cT0 = jCol(h0 + 0.34);",
    "    float3 cC1 = jCol(h1);        float3 cT1 = jCol(h1 + 0.34);",
    "    float3 cC2 = jCol(h2);        float3 cT2 = jCol(h2 + 0.34);",
    "    float3 cC3 = jCol(h3);        float3 cT3 = jCol(h3 + 0.34);",
    "    float3 cC4 = jCol(h4);        float3 cT4 = jCol(h4 + 0.34);",
    "    float3 crossCol = jCol(q28 + 0.50) * 0.72 + float3(0.28, 0.28, 0.32);",
    "    float3 sparkCol = jCol(q28 + 0.42) * 0.55 + float3(0.42, 0.44, 0.48);",
    "    float3 subTint  = jCol(q28 + 0.48) * 0.52;",
    "    // 7. Blacklight obsidian-center tiles with glowing cut-crystal jewel bevel rims!",
    "    float2 ep = float2(",
    "        n0 - 0.80901699 * n1 + 0.30901699 * n2 + 0.30901699 * n3 - 0.80901699 * n4,",
    "             0.58778525 * n1 - 0.95105652 * n2 + 0.95105652 * n3 - 0.58778525 * n4",
    "    );",
    "    float hDot = n0 * 1.13 + n1 * 2.71 + n2 * 4.19 + n3 * 5.87 + n4 * 7.31;",
    "    float tHash = frac(sin(hDot * 12.9898) * 43758.5453);",
    "    float parity = frac((n0 + n1 + n2 + n3 + n4) * 0.5) * 2.0;",
    "    float epLen = length(ep);",
    "    float2 epN = ep / max(0.001, epLen);",
    "    float facet = 0.5 + 0.5 * (epN.x * q20 + epN.y * q21);",
    "    float bevel = smoothstep(0.0, 0.12, dMin1);",
    "    float rimMask = smoothstep(0.0, 0.048, dMin1) * exp(-dMin1 * 11.5);",
    "    // True deep black obsidian centers so #000000 breathes through the crystal; crisp cut-crystal rims!",
    "    float3 restJewel = jCol(q28 + tHash * 0.30 + parity * 0.14);",
    "    float3 obsCore = restJewel * (0.016 + 0.026 * facet) * bevel;",
    "    float3 rimGlow = restJewel * (0.11 + 0.12 * facet) * rimMask;",
    "    // Michel-Levy photoelastic birefringence under live acoustic strain!",
    "    float3 birefCol = jCol(q28 + 0.22 + epsSum * 0.36 + tHash * 0.18);",
    "    float3 strainTile = birefCol * (0.46 * min(1.6, strSum) + 0.50 * strCross) * (0.14 * bevel + 1.05 * rimMask) * (0.55 + 0.45 * parity);",
    "    float3 col = (obsCore + rimGlow) * (0.78 + 0.22 * q1) + strainTile;",
    "    // 8. Sympathetically vibrating phi-inflated parallax sub-lattice (q27)",
    "    float invPSub = 1.0 / max(0.46, 1.0 + q24 * scr.y * 0.92);",
    "    float2 spSub = scr * invPSub;",
    "    float2 prSub = float2(spSub.x * q20 - spSub.y * q21, spSub.x * q21 + spSub.y * q20);",
    "    float2 pSub = prSub * (q19 * 0.61803399) + float2(q22, q23) * 0.61803399 + float2(0.37, -0.23);",
    "    float gs0 = 0.1 - 0.61803399 * (q4 - 0.1);",
    "    float gs1 = 0.1 - 0.61803399 * (q5 - 0.1);",
    "    float gs2 = 0.1 - 0.61803399 * (q6 - 0.1);",
    "    float gs3 = 0.1 - 0.61803399 * (q7 - 0.1);",
    "    float gs4 = 0.1 - 0.61803399 * (q8 - 0.1);",
    "    float ss0 = pSub.x + gs0 + u0 * 0.55;",
    "    float ss1 = pSub.x *  0.30901699 + pSub.y *  0.95105652 + gs1 + u1 * 0.55;",
    "    float ss2 = pSub.x * -0.80901699 + pSub.y *  0.58778525 + gs2 + u2 * 0.55;",
    "    float ss3 = pSub.x * -0.80901699 + pSub.y * -0.58778525 + gs3 + u3 * 0.55;",
    "    float ss4 = pSub.x *  0.30901699 + pSub.y * -0.95105652 + gs4 + u4 * 0.55;",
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
    "    col += subTint * (subEdge * 1.15 + subPin * 1.45) * subMask * q27 * (0.48 + 0.35 * q1 + 0.48 * min(1.0, strSum));",
    "    // 9. Per-axis multi-hue strained crystal lines + variable beam thickness + prismatic RGB dispersion!",
    "    float ik0 = min(1.40, 1.50 / k0); float ik1 = min(1.40, 1.50 / k1); float ik2 = min(1.40, 1.50 / k2);",
    "    float ik3 = min(1.40, 1.50 / k3); float ik4 = min(1.40, 1.50 / k4);",
    "    float eBase = aa * (1.10 + 0.28 * q1);",
    "    float ew0 = eBase + aa * 0.85 * st0 * ik0; float ew1 = eBase + aa * 0.85 * st1 * ik1;",
    "    float ew2 = eBase + aa * 0.85 * st2 * ik2; float ew3 = eBase + aa * 0.85 * st3 * ik3; float ew4 = eBase + aa * 0.85 * st4 * ik4;",
    "    float l0 = 1.0 - smoothstep(0.0, ew0, d0); float l1 = 1.0 - smoothstep(0.0, ew1, d1);",
    "    float l2 = 1.0 - smoothstep(0.0, ew2, d2); float l3 = 1.0 - smoothstep(0.0, ew3, d3); float l4 = 1.0 - smoothstep(0.0, ew4, d4);",
    "    // Jewel-tinted resting crystal seams (never sleepy grey-brown!)",
    "    col += (cC0 * 0.28 + float3(0.09, 0.10, 0.14)) * l0 * (0.52 + 0.18 * q1);",
    "    col += (cC1 * 0.28 + float3(0.09, 0.10, 0.14)) * l1 * (0.52 + 0.18 * q1);",
    "    col += (cC2 * 0.28 + float3(0.09, 0.10, 0.14)) * l2 * (0.52 + 0.18 * q1);",
    "    col += (cC3 * 0.28 + float3(0.09, 0.10, 0.14)) * l3 * (0.52 + 0.18 * q1);",
    "    col += (cC4 * 0.28 + float3(0.09, 0.10, 0.14)) * l4 * (0.52 + 0.18 * q1);",
    "    // Per-axis signed longitudinal strain color + crisp tight glow sheath",
    "    float g0 = exp(-d0 * 20.0); float g1 = exp(-d1 * 20.0); float g2 = exp(-d2 * 20.0); float g3 = exp(-d3 * 20.0); float g4 = exp(-d4 * 20.0);",
    "    col += (cC0 * cp0 + cT0 * tn0) * (l0 * 1.65 + g0 * 0.24);",
    "    col += (cC1 * cp1 + cT1 * tn1) * (l1 * 1.65 + g1 * 0.24);",
    "    col += (cC2 * cp2 + cT2 * tn2) * (l2 * 1.65 + g2 * 0.24);",
    "    col += (cC3 * cp3 + cT3 * tn3) * (l3 * 1.65 + g3 * 0.24);",
    "    col += (cC4 * cp4 + cT4 * tn4) * (l4 * 1.65 + g4 * 0.24);",
    "    // Prismatic chromatic dispersion fringes along actively vibrating crystal lines (suksma colormuze trick!)",
    "    float l0R = 1.0 - smoothstep(0.0, ew0, abs(d0 - 0.015 * eps0)); float l0B = 1.0 - smoothstep(0.0, ew0, abs(d0 + 0.015 * eps0));",
    "    float l1R = 1.0 - smoothstep(0.0, ew1, abs(d1 - 0.015 * eps1)); float l1B = 1.0 - smoothstep(0.0, ew1, abs(d1 + 0.015 * eps1));",
    "    float l2R = 1.0 - smoothstep(0.0, ew2, abs(d2 - 0.015 * eps2)); float l2B = 1.0 - smoothstep(0.0, ew2, abs(d2 + 0.015 * eps2));",
    "    float l3R = 1.0 - smoothstep(0.0, ew3, abs(d3 - 0.015 * eps3)); float l3B = 1.0 - smoothstep(0.0, ew3, abs(d3 + 0.015 * eps3));",
    "    float l4R = 1.0 - smoothstep(0.0, ew4, abs(d4 - 0.015 * eps4)); float l4B = 1.0 - smoothstep(0.0, ew4, abs(d4 + 0.015 * eps4));",
    "    float3 prism = float3(l0R, l0, l0B) * st0 + float3(l1R, l1, l1B) * st1 + float3(l2R, l2, l2B) * st2 + float3(l3R, l3, l3B) * st3 + float3(l4R, l4, l4B) * st4;",
    "    col += prism * 0.30;",
    "    // 10. Bond-conducted jewel energy packets zipping along crystal lines",
    "    float pt0 = (frac(ut0 * 0.24 - q26 + 0.00) - 0.5) * 11.0;",
    "    float pt1 = (frac(ut1 * 0.24 - q26 + 0.20) - 0.5) * 11.0;",
    "    float pt2 = (frac(ut2 * 0.24 - q26 + 0.40) - 0.5) * 11.0;",
    "    float pt3 = (frac(ut3 * 0.24 - q26 + 0.60) - 0.5) * 11.0;",
    "    float pt4 = (frac(ut4 * 0.24 - q26 + 0.80) - 0.5) * 11.0;",
    "    float3 pktSum = cT0 * (g0 * exp(-pt0 * pt0) * (0.20 + env0 * 1.15))",
    "                  + cT1 * (g1 * exp(-pt1 * pt1) * (0.20 + env1 * 1.15))",
    "                  + cT2 * (g2 * exp(-pt2 * pt2) * (0.20 + env2 * 1.15))",
    "                  + cT3 * (g3 * exp(-pt3 * pt3) * (0.20 + env3 * 1.15))",
    "                  + cT4 * (g4 * exp(-pt4 * pt4) * (0.20 + env4 * 1.15));",
    "    col += pktSum * (0.42 + 0.42 * q2);",
    "    // 11. Individual vibrating vertices, mechanical phason-flip hexagons & 5-fold rosettes",
    "    float hexZone = exp(-dMin3 * 11.0) * exp(-dMin2 * 7.0);",
    "    float flipEdge = (1.0 - smoothstep(0.0, aa * 2.0, dMin1)) * exp(-dMin2 * 9.0);",
    "    float flipTile = hexZone * (0.28 + 0.72 * tHash) * (0.32 + 0.90 * min(1.4, strSum) + 0.85 * strCross);",
    "    col += lerp(cC0, crossCol, min(1.0, strCross * 0.85 + q25 * 0.35)) * flipTile * (0.50 + 0.42 * min(1.0, strSum));",
    "    float nodeSpark = exp(-dMin2 * 24.0) * exp(-dMin1 * 24.0);",
    "    float tripleSpark = exp(-dMin3 * 22.0) * nodeSpark;",
    "    col += sparkCol * nodeSpark * (0.18 + 0.52 * q25 + 0.22 * q3 + 0.72 * strCross + 0.32 * min(1.2, strSum));",
    "    col += lerp(cC2, crossCol, strCross) * (tripleSpark * (0.46 + 0.82 * q25 + 0.66 * min(1.4, strSum)) + flipEdge * (0.16 + 0.36 * q25));",
    "    // 5-fold Penrose rosette resonance rings at perpendicular-space symmetry centers (Acts 2-3)",
    "    float rosMask = exp(-epLen * 0.62);",
    "    float rHex = sqrt(dMin1 * dMin1 + dMin2 * dMin2);",
    "    float rsd1 = (rHex - 0.16) * 28.0;",
    "    float rsd2 = (rHex - 0.08) * 34.0;",
    "    float rosRing = exp(-rsd1 * rsd1) * exp(-dMin3 * 6.0) * rosMask;",
    "    float rosInner = exp(-rsd2 * rsd2) * exp(-dMin3 * 8.0) * rosMask;",
    "    col += lerp(cT1, sparkCol, 0.30) * (rosRing + rosInner * 0.65 * rosAmt) * (rosAmt * (0.48 + 0.58 * q25 + 0.42 * q2) + 0.34 * strCross);",
    "    // 12. Palette-matched restrained dark jewel handoff flash (strictly 0.0 in silence)",
    "    col += jCol(q28 + 0.25) * (0.065 * q32);",
    "    // 13. Pure #000000 void framing vignette + HUE-PRESERVING peak-channel filmic rolloff",
    "    //     Preserves 100% pure psytrance jewel saturation; hard-caps output <= ~223/255!",
    "    float r2 = dot(scr, scr);",
    "    float vig = 1.0 - smoothstep(0.68, 2.88, r2);",
    "    float3 cV = max(float3(0.0, 0.0, 0.0), col * vig);",
    "    float mx = max(cV.r, max(cV.g, cV.b));",
    "    float sc = (mx > 0.0001) ? ((mx / (0.65 + mx * 1.12)) * 0.98 / mx) : 0.0;",
    "    ret = cV * sc;",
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
