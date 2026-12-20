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

parser = argparse.ArgumentParser(description="Generate nx1_faraday_pilot_wave_v1.milk (Voronoi Acoustic-Cell Bath + Frequency-Assigned Droplets + Thin-Film Oil-Slick).")
default_dir = os.environ.get("FARADAY_V1_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("FARADAY_V1_OUT_NAME", "nx1_faraday_pilot_wave_v1.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# NOTE: b1n=0.000 so warp's active wave-dispersion sharpening (prev * 1.12 - blur1 * 0.24)
#       creates crisp etched dark-chrome capillary fractures with ZERO grey fog!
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
# Architecture (completely distinct from v0 and from Kuramoto v1!):
#   - 8 physical coupled Couder-Fort walking droplets in gmegabuf(400..463), split into
#     THREE acoustic resonance tribes:
#       * Droplets 0, 1, 2 -> LOW / KICK tribe   (cells surge & burn molten rust/crimson on kicks!)
#       * Droplets 3, 4, 5 -> MID / SNARE tribe  (cells shift smoked-violet / oxidized emerald on mids!)
#       * Droplets 6, 7    -> TREBLE / HAT tribe (cells + ALL Voronoi borders crackle copper-gold / ice-cyan on hats!)
#   - Instanced Shape 0 (num_inst=8): stamps crisp geometric hexagonal meniscus polygons right at
#     each droplet into RGB-separated channels of sampler_main whenever its tribe's frequency fires!
#   - warp: active wave-dispersion sharpening (suksma/martin difference-of-Gaussians feedback)
#     that etches expanding geometric capillary shock rings into dark chrome calligraphy!
#   - comp: Analytical 8-cell Voronoi Hydrodynamic Partition + 8-source Bessel Pilot-Wave Relief
#     + Hexagonal/Octagonal Faraday Superlattice (morphing over 32 beats) + Gloomy Oxidized
#     Bismuth/Oil-Slick Thin-Film Iridescence (moody dark charcoal/petrol/plum atmosphere!).
#
# q-register map (exact 32-register budget, zero collisions):
#   q1..q4   : Calibrated 4-band FFT (Low, Low-Mid, High-Mid, Treble)
#   q5       : kick_env (fast Low/kick transient envelope)
#   q6       : snare_env (fast Mid/snare transient envelope)
#   q7       : hat_env (ultra-snappy Treble/hi-hat transient envelope!)
#   q8       : inv_lam (reciprocal Faraday memory decay)
#   q9       : k_wave  (bath wavenumber k, modulated by Mid + 32-beat cycle)
#   q10      : faraday_ph (subharmonic Faraday oscillation phase)
#   q11      : t_elap  (wall-clock seconds)
#   q12      : beat32  (32-beat Faraday superlattice & symmetry choreography)
#   q13      : wash_env (restrained dark gloom wash on bar16, 0 in silence)
#   q14..q29 : Exact 8 walking droplet positions (x0,y0)..(x7,y7) in circular screen space!
#   q30..q32 : Trap #13 aspect handoff (aspectx, aspecty, pixelsx/pixelsy)
# ---------------------------------------------------------------------------

# Shape 0: 8 Frequency-Tribe Geometric Meniscus Polygons stamped into SEPARATE R/G/B channels of warp!
#   - Droplets 0..2 (Kick tribe)  -> stamp R channel strictly on Low/kick pulses!
#   - Droplets 3..5 (Mid tribe)   -> stamp G channel strictly on Mid/snare pulses!
#   - Droplets 6..7 (Hat tribe)   -> stamp B channel strictly on Treble/hi-hat pulses!
shape0_cfg = [
    "shapecode_0_enabled=1",
    "shapecode_0_sides=6",
    "shapecode_0_additive=1",
    "shapecode_0_thickOutline=1",
    "shapecode_0_textured=0",
    "shapecode_0_num_inst=8",
    "shapecode_0_x=0.500",
    "shapecode_0_y=0.500",
    "shapecode_0_rad=0.060",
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
    "did = instance;",
    "sx_p = gmegabuf(400 + did * 8);",
    "sy_p = gmegabuf(400 + did * 8 + 1);",
    # Exact shape viewport coordinate mapping (shapes use raw [0,1]x[0,1] UV with y=0 bottom, y=1 top — NO aspectx/aspecty division!)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q32);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = u;",
    "y = 1.0 - v;",
    "is_lo = below(did, 3);",
    "is_hi = above(did, 5);",
    "is_md = band(above(did, 2), below(did, 6));",
    "sides = if(is_lo, 6, if(is_md, 4, 3));",
    "ang = q11 * if(is_lo, 0.55, if(is_md, -0.85, 2.2)) + did * 0.785;",
    "en = if(is_lo, 0.14 + 0.85 * q5, if(is_md, 0.14 + 0.85 * q6, 0.12 + 0.88 * q7));",
    "rad = (0.028 + 0.072 * en) * if(is_lo, 1.25, if(is_md, 1.05, 0.85));",
    # Channel-separated impulse stamping: R=Kick, G=Snare/Mid, B=Hi-Hat!
    "r = is_lo * 0.92; g = is_md * 0.92; b = is_hi * 0.94;",
    "r2 = 0.0; g2 = 0.0; b2 = 0.0;",
    "border_r = is_lo * 0.96; border_g = is_md * 0.96; border_b = is_hi * 0.96;",
    "a = 0.10 * en; a2 = 0.0;",
    "border_a = min(0.95, 0.25 + 0.75 * en);",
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

# 8 droplets distributed across the full 16:9 widescreen bath (3 Kick, 3 Mid, 2 Hat)
INIT_DROPLETS = [
    (-1.02,  0.34,  0.24, -0.18, 0.00),  # 0: Kick
    ( 0.08, -0.36, -0.22,  0.24, 0.78),  # 1: Kick
    ( 1.04,  0.26, -0.20, -0.22, 1.57),  # 2: Kick
    (-0.58, -0.32,  0.20,  0.26, 2.35),  # 3: Mid
    ( 0.52,  0.38, -0.24, -0.18, 3.14),  # 4: Mid
    (-0.18,  0.30,  0.26,  0.14, 3.92),  # 5: Mid
    (-0.46,  0.02,  0.18, -0.28, 4.71),  # 6: Hat
    ( 0.54, -0.14, -0.20,  0.26, 5.50),  # 7: Hat
]

pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0; faraday_ph = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0;",
]
for i, (dx0, dy0, dvx, dvy, dph) in enumerate(INIT_DROPLETS):
    b = 400 + i * 8
    pfi.append(f"gmegabuf({b})={dx0:.3f}; gmegabuf({b+1})={dy0:.3f}; gmegabuf({b+2})={dvx:.3f}; gmegabuf({b+3})={dvy:.3f}; gmegabuf({b+4})={dph:.3f};")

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
    "q30 = aspectx; q31 = aspecty; q32 = pixelsx / max(1.0, pixelsy);",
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
    # 3. Three Independent Instrument Transient Envelopes: KICK (q5), SNARE/MID (q6), HI-HAT (q7)!
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat32 = beat_phase - int(beat_phase / 32.0) * 32.0;",
    "bar16 = int((beat_phase - int(beat_phase / 64.0) * 64.0) / 16.0);",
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
    # 4. Restrained DARK gloom bar-wash (<= 0.07 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_kick, above(n0, 1.80))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 10.0));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "q13 = wash_env;",
    # 5. Faraday Bath Memory & Wavenumber across 32-beat Superlattice Cycle
    "mem_ramp = 0.5 - 0.5 * cos(min(1.0, beat32 / 28.0) * 3.14159265);",
    "mem_ramp = if(above(beat32, 28.0), (32.0 - beat32) / 4.0, mem_ramp);",
    "mem_eff = min(1.0, max(0.0, 0.30 + 0.50 * mem_ramp + 0.26 * sm0 + 0.20 * kick_env));",
    "inv_lam = 1.28 - 0.72 * mem_eff;",
    "k_wave = 13.5 + 6.0 * sm1 + 2.4 * sin(beat32 * 0.19635);",
    "faraday_ph = faraday_ph + dt * (2.5 + 2.0 * sm0 + 1.4 * sm2);",
    "q8 = inv_lam; q9 = k_wave; q10 = faraday_ph; q11 = t_elap; q12 = beat32;",
    # 6. Exact 8-Droplet Coupled Couder-Fort Pilot-Wave Physics (2 sub-steps, frequency-tribe boosts!)
    "h_step = dt * 0.5;",
    "xlim = min(1.36, max(0.72, q32 * 0.76));",
    "ylim = 0.72;",
    "sub = 0;",
    "loop(2, "
    "i = 0; "
    "loop(8, "
    "bi = 400 + i * 8; "
    "xi = gmegabuf(bi); yi = gmegabuf(bi + 1); vxi = gmegabuf(bi + 2); vyi = gmegabuf(bi + 3); "
    "is_lo = below(i, 3); is_hi = above(i, 5); "
    "v_targ = if(is_lo, 0.30 + 0.42 * kick_env, if(is_hi, 0.44 + 0.48 * hat_env, 0.36 + 0.34 * snare_env)); "
    "fx = 0; fy = 0; "
    "j = 0; "
    "loop(8, "
    "bj = 400 + j * 8; "
    "dx = xi - gmegabuf(bj); dy = yi - gmegabuf(bj + 1); "
    "r2 = dx * dx + dy * dy; "
    "is_other = bnot(equal(i, j)); "
    "r = sqrt(r2 + 0.0004); "
    "ux = dx / r; uy = dy / r; "
    "kr = k_wave * r; kr2 = kr * kr; "
    "th = kr - 0.7854 * kr2 / (kr2 + 0.45); "
    "env = exp(-r * inv_lam) / pow(1.0 + 2.4674 * kr2, 0.25); "
    "f_wave = (k_wave * sin(th) + inv_lam * cos(th)) * env * 0.092; "
    "f_core = if(below(r, 0.28), 0.22 * (0.28 - r) / (r + 0.04), 0.0); "
    "f_tot = is_other * (f_wave + f_core); "
    "fx = fx + f_tot * ux; fy = fy + f_tot * uy; "
    "j = j + 1;); "
    "sp2 = vxi * vxi + vyi * vyi; "
    "f_walk = 3.0 * (v_targ * v_targ - sp2); "
    "swirl = 0.16 + 0.22 * sm2; "
    "fx = fx + f_walk * vxi - swirl * yi; "
    "fy = fy + f_walk * vyi + swirl * xi; "
    "ex = max(0.0, abs(xi) - xlim); ey = max(0.0, abs(yi) - ylim); "
    "fx = fx - 5.8 * ex * if(above(xi, 0), 1, -1); "
    "fy = fy - 5.8 * ey * if(above(yi, 0), 1, -1); "
    "vxi = max(-1.45, min(1.45, vxi + fx * h_step)); "
    "vyi = max(-1.45, min(1.45, vyi + fy * h_step)); "
    "xi = max(-xlim - 0.16, min(xlim + 0.16, xi + vxi * h_step)); "
    "yi = max(-ylim - 0.14, min(ylim + 0.14, yi + vyi * h_step)); "
    "gmegabuf(bi) = xi; gmegabuf(bi + 1) = yi; gmegabuf(bi + 2) = vxi; gmegabuf(bi + 3) = vyi; "
    "i = i + 1;); "
    "sub = sub + 1;);",
    # 7. Export all 8 droplet coordinates to comp shader via q14..q29
    "q14 = gmegabuf(400); q15 = gmegabuf(401);",
    "q16 = gmegabuf(408); q17 = gmegabuf(409);",
    "q18 = gmegabuf(416); q19 = gmegabuf(417);",
    "q20 = gmegabuf(424); q21 = gmegabuf(425);",
    "q22 = gmegabuf(432); q23 = gmegabuf(433);",
    "q24 = gmegabuf(440); q25 = gmegabuf(441);",
    "q26 = gmegabuf(448); q27 = gmegabuf(449);",
    "q28 = gmegabuf(456); q29 = gmegabuf(457);",
]

# ---------------------------------------------------------------------------
# warp: Active Wave-Dispersion Etching Feedback (suksma/martin DoG sharpening!)
#   Expands stamped R (Kick), G (Mid), B (Hat) geometric meniscus polygons outward
#   along a subtle acoustic dispersion warp and etches crisp capillary rings!
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.4 + float2(q11 * 0.03, -q11 * 0.02)).xy - 0.5;",
    "    // Gentle outward capillary expansion + organic liquid drift",
    "    float2 uv_ex = 0.5 + ctr * (0.992 - 0.006 * q5) + n2 * (0.0016 + 0.0020 * q6);",
    "    float3 p0 = GetPixel(uv_ex);",
    "    float3 b1 = GetBlur1(uv_ex);",
    "    // Active Difference-of-Gaussians edge etching: sharpens meniscus polygons into crisp liquid filaments!",
    "    float3 sharp = saturate(p0 * 1.12 - b1 * 0.24);",
    "    // Independent channel decay: Kick (R) lingers slowly, Mid (G) medium, Hi-Hat (B) ultra-snappy!",
    "    float3 dec = float3(0.90, 0.87, 0.78);",
    "    ret = max(float3(0.0, 0.0, 0.0), sharp * dec - (2.4 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: ANALYTICAL 8-CELL VORONOI ACOUSTIC-CELL BATH + OXIDIZED BISMUTH THIN-FILM
#       + HEXAGONAL/OCTAGONAL FARADAY SUPERLATTICE + FREQUENCY-TRIBE COLOR CHEMISTRY!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float invLam = q8; float kw = q9; float fph = q10;",
    "    float2 pts[8];",
    "    pts[0] = float2(q14, q15); pts[1] = float2(q16, q17);",
    "    pts[2] = float2(q18, q19); pts[3] = float2(q20, q21);",
    "    pts[4] = float2(q22, q23); pts[5] = float2(q24, q25);",
    "    pts[6] = float2(q26, q27); pts[7] = float2(q28, q29);",
    "    float H = 0.0;",
    "    float2 gradH = float2(0.0, 0.0);",
    "    float d1 = 99.0; float d2 = 99.0; int id1 = 0;",
    "    float dropBead = 0.0;",
    "    float kickCore = 0.0; float midCore = 0.0; float hatCore = 0.0;",
    "    [unroll]",
    "    for (int i = 0; i < 8; i++) {",
    "        float2 d = p - pts[i];",
    "        float r2 = dot(d, d);",
    "        float r = sqrt(r2 + 0.00025);",
    "        // Track exact 1st and 2nd nearest droplets for analytical Voronoi cell territory & seam!",
    "        if (r < d1) { d2 = d1; d1 = r; id1 = i; }",
    "        else if (r < d2) { d2 = r; }",
    "        float2 udir = d / r;",
    "        float kr = kw * r; float kr2 = kr * kr;",
    "        float ph_i = float(i) * 0.7854;",
    "        // Frequency-tribe amplitude boost: Kick droplets surge on Kicks, Mid on Snares, Hat on Hi-Hats!",
    "        float tAmp = (i < 3) ? (0.85 + 0.95 * q5) : ((i < 6) ? (0.85 + 0.85 * q6) : (0.80 + 1.05 * q7));",
    "        float th = kr - 0.7854 * kr2 / (kr2 + 0.45);",
    "        float env = tAmp * exp(-r * invLam) * pow(1.0 + 2.4674 * kr2, -0.25);",
    "        float st = 0.60 * cos(fph + ph_i);",
    "        float h_s = st * cos(th); float dh_s = -st * (kw * sin(th) + invLam * cos(th));",
    "        float th_t = th - fph * 0.90 - ph_i;",
    "        float h_t = 0.40 * cos(th_t); float dh_t = -0.40 * (kw * sin(th_t) + invLam * cos(th_t));",
    "        H += env * (h_s + h_t);",
    "        gradH += udir * (env * (dh_s + dh_t));",
    "        float bead = exp(-r2 * 3800.0);",
    "        dropBead += bead;",
    "        if (i < 3) kickCore += exp(-r2 * 180.0);",
    "        else if (i < 6) midCore += exp(-r2 * 200.0);",
    "        else hatCore += exp(-r2 * 240.0);",
    "    }",
    "    // 1. 32-Beat Faraday Superlattice Background Interference (Hexagonal beats 8..16 -> Octagonal beats 24..32!)",
    "    float latAmt = 0.14 + 0.22 * sin(q12 * 0.19635) * sin(q12 * 0.19635) + 0.16 * q2;",
    "    float lRot = q11 * 0.08 + q12 * 0.09817;",
    "    float2 pr = float2(p.x * cos(lRot) - p.y * sin(lRot), p.x * sin(lRot) + p.y * cos(lRot));",
    "    float lk = kw * 0.42;",
    "    float hexL = (cos(lk * pr.x) + cos(lk * (0.5 * pr.x + 0.866 * pr.y)) + cos(lk * (0.5 * pr.x - 0.866 * pr.y))) * 0.333;",
    "    float octL = (cos(lk * pr.x) + cos(lk * pr.y) + cos(lk * 0.7071 * (pr.x + pr.y)) + cos(lk * 0.7071 * (pr.x - pr.y))) * 0.25;",
    "    float latMix = smoothstep(14.0, 22.0, q12);",
    "    float superLat = lerp(hexL, octL, latMix) * latAmt;",
    "    float Htot = H + superLat * 1.15;",
    "    // 2. Analytical Voronoi Acoustic-Cell Territory & Capillary Seam Distance (d2 - d1)",
    "    float seamDist = d2 - d1;",
    "    // Rippled seam modulated by local Faraday wave height!",
    "    float seamLine = exp(-pow(abs(seamDist + H * 0.035) * 44.0, 2.0));",
    "    float seamWide = exp(-seamDist * 9.0);",
    "    // 3. Frequency-Tribe Cell Palette (each Voronoi territory shifts color with its tribe's audio band!)",
    "    float isLoCell = (id1 < 3) ? 1.0 : 0.0;",
    "    float isHiCell = (id1 > 5) ? 1.0 : 0.0;",
    "    float isMdCell = 1.0 - isLoCell - isHiCell;",
    "    // Gloomy, moody, oxidized-metal / oil-slick cell bases (NOT neon, NOT empty black!)",
    "    float3 loBase = lerp(float3(0.055, 0.024, 0.032), float3(0.32, 0.068, 0.022), saturate(0.25 * q1 + 0.85 * q5));",  # Dark charcoal-rust -> molten ember on kicks!
    "    float3 mdBase = lerp(float3(0.022, 0.048, 0.068), float3(0.14, 0.055, 0.24), saturate(0.35 * q2 + 0.75 * q6));",  # Deep abyssal slate -> smoked violet on snares/mids!
    "    mdBase = lerp(mdBase, float3(0.025, 0.165, 0.115), saturate(q3 * 0.75));",                                         # Oxidized verdigris on High-Mid vocals/synths!
    "    float3 hiBase = lerp(float3(0.028, 0.045, 0.055), float3(0.22, 0.24, 0.065), saturate(0.25 * q4 + 0.85 * q7));", # Dark pewter -> pale oxidized sulfur-bronze on hats!
    "    float3 cellCol = loBase * isLoCell + mdBase * isMdCell + hiBase * isHiCell;",
    "    // 4. 3D Liquid-Film Specular Relief + Dark Thin-Film Interference Iridescence (moody bismuth-oil sheen!)",
    "    float relief = 0.095 + 0.045 * q1 + 0.035 * q5;",
    "    float3 N = normalize(float3(-gradH.x * relief, -gradH.y * relief, 1.0));",
    "    float sw = q11 * 0.18 + q3 * 0.55;",
    "    float3 L1 = normalize(float3(0.84 * cos(sw), 0.84 * sin(sw), 0.45));",
    "    float3 H1 = normalize(L1 + float3(0.0, 0.0, 1.0));",
    "    float slope = length(gradH) * relief;",
    "    float spec = pow(saturate(dot(N, H1)), 16.0) * smoothstep(0.10, 0.72, slope);",
    "    // Thin-film optical phase shift (darkened & moody — oxidized copper, deep teal, bruised plum)",
    "    float filmPh = Htot * 2.4 + slope * 1.8 + q11 * 0.35;",
    "    float3 filmTint = 0.5 + 0.5 * cos(filmPh + float3(0.2, 2.15, 4.10));",
    "    filmTint = lerp(float3(0.18, 0.22, 0.26), filmTint, 0.55);",
    "    // Compose gloomy liquid interior: sculpted dark troughs + lit interference crests + superlattice",
    "    float crest = smoothstep(-0.35, 0.85, Htot);",
    "    float3 bath = cellCol * (0.44 + 1.05 * crest * (0.55 + 0.55 * saturate(dot(N, L1))));",
    "    bath += filmTint * spec * (0.64 + 0.48 * q3);",
    "    bath += cellCol * 0.65 * saturate(superLat) * smoothstep(0.05, 0.45, seamDist);",
    "    // Darken deep Voronoi valleys slightly so cells feel like sculpted basalt-glass basins",
    "    bath *= (1.0 - 0.42 * seamWide);",
    "    // 5. Voronoi Seam Crackles — HI-HATS & TREBLE fire sharp copper-gold / glacier-cyan lightning strictly along cell borders!",
    "    float3 seamCol = lerp(float3(0.14, 0.38, 0.48), float3(0.84, 0.62, 0.18), q7);",
    "    bath += seamCol * seamLine * (0.34 + 1.15 * q7 + 0.35 * q4);",
    "    // 6. Channel-Separated Geometric Meniscus Calligraphy from warp (R=Kick ember, G=Mid emerald/violet, B=Hat ice-gold!)",
    "    float3 wBuf = GetPixel(uv - gradH * 0.0005);",
    "    bath += float3(0.82, 0.18, 0.05) * wBuf.r * (0.55 + 0.65 * q5);",
    "    bath += float3(0.16, 0.58, 0.44) * wBuf.g * (0.50 + 0.60 * q6);",
    "    bath += float3(0.72, 0.86, 0.34) * wBuf.b * (0.55 + 0.85 * q7);",
    "    // 7. Frequency-Colored Walking Droplet Nuclei (pulse strictly with their own instrument!)",
    "    bath += float3(0.92, 0.24, 0.06) * min(1.0, kickCore) * (0.14 + 0.72 * q5);",
    "    bath += float3(0.28, 0.16, 0.78) * min(1.0, midCore)  * (0.14 + 0.68 * q6);",
    "    bath += float3(0.76, 0.90, 0.32) * min(1.0, hatCore)  * (0.14 + 0.82 * q7);",
    "    bath += float3(0.84, 0.90, 0.94) * min(1.0, dropBead) * 0.78;",
    "    // Subtle gloomy bar-16 wash + vignette (zero white/pink blowout)",
    "    bath += float3(0.018, 0.036, 0.048) * q13;",
    "    float vig = 1.0 - 0.35 * dot(uv - 0.5, uv - 0.5);",
    "    ret = 1.0 - exp(-max(float3(0.0, 0.0, 0.0), bath * vig) * 1.28);",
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
