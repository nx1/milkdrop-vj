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

parser = argparse.ArgumentParser(description="Generate nx1_glass_mandelbox_v1.milk (Infinite Fly-Through Glass Mandelbox Metropolis + Star-Swarm, City Lights & Lasers).")
default_dir = os.environ.get("GLASSBOX_V1_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("GLASSBOX_V1_OUT_NAME", "nx1_glass_mandelbox_v1.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# b1n=0.000 so warp's background firework/stratospheric plasma swarm has ZERO grey fog!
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
    "bAdditiveWaves=1",
    "bWaveDots=0",
    "bWaveThick=1",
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
# Idea 16 v1: INFINITE FLY-THROUGH GLASS MANDELBOX METROPOLIS
#   Inspired directly by the user's 5 favorites:
#     1. `martin - stratospheric turbulences`: 4-layer 3D rushing star-swarm + swirling atmospheric nebula sky
#     2. `martin - city lights`: embedded glittering architectural window grids + rushing micro-laser beams
#     3. `2009 4th of July` & `196`: live warp spark-burst firework swarm & curl-turbulence sky seen THROUGH glass!
#     4. `fiShbRaiN - witchcraft`: chromatic edge-embossing sheen along glowing fractal glass & sky currents!
#
#   Core 3D Engine:
#     - Seamless mirror-folded infinite 3D Mandelbox Metropolis (period 6.0, zero wrap seams!)
#     - Carved sinuous 3D flight canyon path(z) = (1.15*sin(0.21*z), 0.72*cos(0.17*z)) — camera flies endlessly
#       through towering transparent glass Mandelbox canyons, banking into every turn and accelerating on kicks!
#     - 26 adaptive transparent volumetric glass steps with Beer-Lambert absorption: rays pierce MULTIPLE
#       translucent glass walls, revealing glittering interior city-lights AND refracting the swirling
#       stratospheric star-swarm + firework sky behind them!
#
#   128-Beat (~60 s) 4-Act Flight Choreography:
#     Act 0 (0..32):   Abyssal Glass Metropolis (s=-2.44, soaring crystal towers + glittering city windows)
#     Act 1 (32..64):  Twisted Gothic Vortex Canyon (s=-2.68 + 38 deg internal fold twist + steeper banking roll!)
#     Act 2 (64..96):  Skeletal Filigree Laser-Storm (s=-2.94 lacy x-ray scaffolding + sweeping cyan/magenta canyon lasers!)
#     Act 3 (96..128): Hyperspace Pulse Canyon (breathing aperture + accelerated warp speed + rich jewel crescendo -> Act 0!)
#
# q-register map:
#   q1..q4     : Calibrated 4-band FFT (Low, Low-Mid, High-Mid, Treble)
#   q5, q6, q7 : Instrument transient envelopes (kick_env, snare_env, hat_env)
#   q8         : box_scale (Mandelbox scale s morphing smoothly across acts)
#   q9         : min_r2    (Mandelbox sphere-fold minRadius^2)
#   q10        : fold_rot  (internal fold-plane twist angle)
#   q11        : t_elap    (wall-clock seconds)
#   q12        : beat128   (128-beat macro-cycle 0..128)
#   q13        : cam_z     (continuously advancing 3D flight distance along Z — accelerates on Low/kicks!)
#   q14        : refr_amt  (Low/kick glass refractive ray-bending strength)
#   q15        : wash_env  (restrained dark atmospheric bar-16 wash, 0 in silence)
#   q16..q18   : 3D Camera Position ro = (path_x(cam_z), path_y(cam_z), cam_z)
#   q19..q21   : 3D Camera Look-Ahead Target ta = (path_x(cam_z+3.2), path_y(cam_z+3.2), cam_z+3.2)
#   q22        : cam_roll  (banking roll angle following canyon curvature + Act 1/3 dramatic barrel bank!)
#   q23        : abs_tint  (Mid-driven Beer-Lambert glass & sky color shift 0..1)
#   q24        : laser_pwr (sweeping canyon laser intensity — peaks in Act 2 + Hi-Hat hits!)
#   q25        : canyon_r  (carved flight canyon radius — breathes open on kicks & Act 2 filigree!)
# ---------------------------------------------------------------------------

# Shape 0: Live Background Firework / Stratospheric Swarm Sparks in warp (num_inst=20, inspired by 4th of July & 196!)
#   R = Kick wine-magenta bursts, G = Snare viridian-emerald streaks, B = Hi-Hat glacier-cyan starbursts!
shape0_cfg = [
    "shapecode_0_enabled=1",
    "shapecode_0_sides=5",
    "shapecode_0_additive=1",
    "shapecode_0_thickOutline=1",
    "shapecode_0_textured=0",
    "shapecode_0_num_inst=20",
    "shapecode_0_x=0.500",
    "shapecode_0_y=0.500",
    "shapecode_0_rad=0.025",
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
    "grp = id - int(id / 3) * 3;",  # 0=Kick, 1=Snare, 2=Hi-Hat
    "ang_s = id * 2.39996 + q11 * (0.65 + 0.35 * grp);",
    "rad_orb = 0.08 + 0.38 * (0.5 + 0.5 * sin(id * 1.9 + q11 * (0.9 + 0.4 * grp)));",
    "x = 0.5 + rad_orb * cos(ang_s);",
    "y = 0.5 + rad_orb * sin(ang_s);",
    "en = if(equal(grp, 0), 0.20 + 0.80 * q5, if(equal(grp, 1), 0.20 + 0.80 * q6, 0.20 + 0.80 * q7));",
    "rad = (0.012 + 0.036 * en);",
    "ang = ang_s * 2.0 + q11 * 3.0;",
    "r = if(equal(grp, 0), 0.86, if(equal(grp, 1), 0.06, 0.14));",
    "g = if(equal(grp, 0), 0.10, if(equal(grp, 1), 0.78, 0.84));",
    "b = if(equal(grp, 0), 0.62, if(equal(grp, 1), 0.48, 0.94));",
    "r2 = 0.0; g2 = 0.0; b2 = 0.0;",
    "border_r = r; border_g = g; border_b = b;",
    "a = 0.38 * en; a2 = 0.0;",
    "border_a = min(0.92, 0.30 + 0.65 * en);",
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
    "has_t = 0; prev_t = 0; t_elap = 0; cam_z = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0; abs_sm = 0.5;",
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
    "q1 = sm0; q2 = sm1; q3 = sm2; q4 = sm3;",
    # 3. Dedicated Instrument Transient Envelopes + 128-Beat Flight Clock
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat128 = beat_phase - int(beat_phase / 128.0) * 128.0;",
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
    "wash_env = if(band(is_active, bor(new_bar16, band(is_kick, above(n0, 1.78)))), 1.0, wash_env * exp(-dt * 10.0));",
    "q15 = wash_env;",
    # 4. 128-BEAT 4-ACT METROPOLIS FLIGHT WEIGHTS (smooth 4-beat pivots at beats 32, 64, 96!):
    #    Act 0 (0..32):   Abyssal Glass Metropolis Canyon (s=-2.44, soaring crystal towers + glittering city lights)
    #    Act 1 (32..64):  w_goth (Twisted Gothic Vortex Cathedral: s=-2.68 + 38 deg internal fold twist + banking roll!)
    #    Act 2 (64..96):  w_lase (Skeletal Filigree Laser-Storm: s=-2.94 open x-ray girders + sweeping canyon lasers!)
    #    Act 3 (96..128): w_warp (Hyperspace Pulse Canyon: accelerated flight + breathing canyon + rolling tunnel!)
    "s1a = max(0.0, min(1.0, (beat128 - 30.0) / 4.0)); s1b = max(0.0, min(1.0, (66.0 - beat128) / 4.0));",
    "w_goth = s1a * s1b; w_goth = w_goth * w_goth * (3.0 - 2.0 * w_goth);",
    "s2a = max(0.0, min(1.0, (beat128 - 62.0) / 4.0)); s2b = max(0.0, min(1.0, (98.0 - beat128) / 4.0));",
    "w_lase = s2a * s2b; w_lase = w_lase * w_lase * (3.0 - 2.0 * w_lase);",
    "s3a = max(0.0, min(1.0, (beat128 - 94.0) / 4.0)); s3b = max(0.0, min(1.0, (127.5 - beat128) / 4.0));",
    "w_warp = s3a * s3b; w_warp = w_warp * w_warp * (3.0 - 2.0 * w_warp);",
    # Mandelbox architectural fold parameters (ALL negative-scale hollow regimes!)
    "box_scale = -2.44 - 0.24 * w_goth - 0.48 * w_lase - 0.16 * w_warp - 0.08 * sm0;",
    "min_r2 = 0.26 + 0.10 * w_goth + 0.18 * w_lase + 0.08 * sin(beat128 * 0.09817) - 0.05 * kick_env;",
    "fold_rot = 0.62 * w_goth - 0.42 * w_lase + 0.35 * sin(t_elap * 0.28) * w_warp;",
    "q8 = box_scale; q9 = max(0.14, min(0.62, min_r2)); q10 = fold_rot;",
    "q11 = t_elap; q12 = beat128;",
    # Continuous high-speed 3D flight along Z — surges forward on Low & kicks, accelerates in Act 3 Hyperspace!
    "fly_spd = 1.65 + 1.55 * sm0 + 1.65 * kick_env + 1.35 * w_warp;",
    "cam_z = cam_z + dt * fly_spd;",
    "q13 = cam_z;",
    # Carved sinuous 3D canyon path(z) = (1.15*sin(0.21*z), 0.72*cos(0.17*z)) — matches comp's exact path(z)!
    "ro_x = 1.15 * sin(cam_z * 0.21); ro_y = 0.72 * cos(cam_z * 0.17);",
    "z_ahead = cam_z + 3.2;",
    "ta_x = 1.15 * sin(z_ahead * 0.21); ta_y = 0.72 * cos(z_ahead * 0.17);",
    "q16 = ro_x; q17 = ro_y; q18 = cam_z;",
    "q19 = ta_x; q20 = ta_y; q21 = z_ahead;",
    # Natural banking roll into canyon curves + dramatic continuous slow roll in Act 1 Gothic & Act 3 Hyperspace!
    "q22 = -0.45 * cos(cam_z * 0.21) + 0.75 * sin(t_elap * 0.32) * w_goth + 1.35 * sin(t_elap * 0.45) * w_warp;",
    # Low/kick optical glass refraction + Mid Beer-Lambert color shift + Canyon lasers + Canyon aperture
    "q14 = 0.024 + 0.052 * sm0 + 0.064 * kick_env;",
    "abs_tgt = if(is_active, max(0.0, min(1.0, 0.5 + 0.5 * (sm1 + sm2 - sm0))), 0.5 + 0.5 * sin(beat128 * 0.04909));",
    "abs_sm = abs_sm + (abs_tgt - abs_sm) * min(1.0, dt * 2.5);",
    "q23 = abs_sm;",
    "q24 = 0.28 + 0.72 * w_lase + 0.35 * w_warp + 0.75 * hat_env;",
    "q25 = 0.72 + 0.22 * w_lase + 0.14 * kick_env;",
]

# ---------------------------------------------------------------------------
# warp: STRATOSPHERIC SWARM & FIREWORK ENERGY SKY (inspired by 196 & stratospheric turbulences!)
#   Swirls the instanced Kick/Snare/Hat spark bursts outward along a radial curl-vortex
#   so the sky visible THROUGH the transparent Mandelbox glass arches is alive with flowing light!
# ---------------------------------------------------------------------------
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.8 + float2(q11 * 0.05, -q11 * 0.04)).xy - 0.5;",
    "    // 196 / stratospheric-style radial expansion + vortex swirl driven by local blur energy!",
    "    float bLum = lum(GetBlur1(uv));",
    "    float kAng = 0.045 * (1.0 + 2.2 * bLum + 0.8 * q6);",
    "    float cs = cos(kAng); float sn = sin(kAng);",
    "    float2 rotCtr = float2(ctr.x * cs - ctr.y * sn, ctr.x * sn + ctr.y * cs);",
    "    float zoomW = 0.978 - 0.014 * q5;",
    "    float2 uv_w = 0.5 + rotCtr * zoomW + n2 * (0.004 + 0.005 * q6);",
    "    float3 p0 = GetPixel(uv_w);",
    "    float3 b1 = GetBlur1(uv_w);",
    "    // Clean witch-craft edge contrast without grey fog (b1n = 0!)",
    "    float3 res = lerp(p0, b1, 0.22) * (0.91 + 0.04 * q1);",
    "    ret = max(float3(0.0, 0.0, 0.0), res - (2.2 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: INFINITE FLY-THROUGH GLASS MANDELBOX METROPOLIS + 4-LAYER STAR-SWARM +
#       EMBEDDED CITY LIGHTS + CANYON MICRO-LASERS + WITCHCRAFT CHROMATIC SKY!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Banking 3D Flight Camera Basis (ro = q16..18, look-ahead ta = q19..21, roll = q22)",
    "    float3 ro = float3(q16, q17, q18);",
    "    float3 ta = float3(q19, q20, q21);",
    "    float3 fwd = normalize(ta - ro);",
    "    float3 up0 = float3(sin(q22), cos(q22), 0.0);",
    "    float3 rgt = normalize(cross(up0, fwd));",
    "    float3 upv = cross(fwd, rgt);",
    "    float3 rd = normalize(fwd * 1.28 + rgt * scr.x + upv * scr.y);",
    "    float3 rd0 = rd;",
    "    float cf = cos(q10); float sf = sin(q10);",
    "    float bScale = q8; float minR2 = q9; float canR = q25;",
    "    // 2. VOLUMETRIC TRANSPARENT GLASS FLY-THROUGH RAYMARCHER (20 adaptive steps, 5 Mandelbox folds -> ~4ms GPU!)",
    "    //    Seamless mirror-folded infinite metropolis (period 6.0) with carved sinuous flight canyon!",
    "    float t = 0.24;",
    "    float3 T = float3(1.0, 1.0, 1.0);",
    "    float3 accum = float3(0.0, 0.0, 0.0);",
    "    float3 absSigma   = lerp(float3(0.42, 0.14, 0.18), float3(0.22, 0.38, 0.16), q23);",
    "    float3 glassCol   = lerp(float3(0.035, 0.25, 0.34), float3(0.20, 0.048, 0.38), q23);",
    "    float3 kickCol    = float3(0.78, 0.06, 0.48);",  # Dark wine-magenta inner cavities & beacons on kicks!
    "    float3 cityMidCol = float3(0.05, 0.72, 0.38);",  # Bioluminescent viridian-emerald city windows & ribs on snares!
    "    float3 laserCol   = float3(0.14, 0.88, 0.98);",  # Glacier-cyan micro-lasers & glass glints on hi-hats!
    "    [loop]",
    "    for (int st = 0; st < 20; st++) {",
    "        float3 pos = ro + rd * t;",
    "        // Exact carved sinuous canyon distance along flight path(pos.z) -> guarantees open fly-through!",
    "        float2 pPath = float2(1.15 * sin(pos.z * 0.21), 0.72 * cos(pos.z * 0.17));",
    "        float dPath = length(pos.xy - pPath);",
    "        float carve = canR - dPath;",
    "        // Sweeping Longitudinal Micro-Lasers inside the canyon (martin city-lights / 196 inspired!)",
    "        float2 dRel = pos.xy - pPath;",
    "        float lAng = atan2(dRel.y, dRel.x) + pos.z * 0.24 - q11 * 0.65;",
    "        float beamRing = abs(dPath - canR * 0.80);",
    "        float beamSpoke = abs(sin(lAng * 3.0));",
    "        float beamDist = sqrt(beamRing * beamRing + beamSpoke * beamSpoke * 0.12);",
    "        float pulseZ = 0.45 + 0.55 * cos(pos.z * 5.0 - q11 * 20.0);",
    "        float laserHit = (0.0024 / (beamDist * beamDist + 0.0028)) * pulseZ * q24 * exp(-t * 0.14);",
    "        accum += T * lerp(laserCol, kickCol, 0.38 * q5) * laserHit * 0.18;",
    "        if (carve > 0.18) {",
    "            t += carve * 0.80;",
    "            if (t > 13.0) break;",
    "            continue;",
    "        }",
    "        // Seamless triangle-wave mirror-folded infinite 3D metropolis cell in [-3, 3]^3 (ZERO wrap seams!)",
    "        float3 qCell = abs(frac(pos * 0.083333 + 0.5) * 2.0 - 1.0) * 6.0 - 3.0;",
    "        float3 z = qCell;",
    "        float dr = 1.0;",
    "        float trapCore = 100.0;",
    "        float trapFold = 0.0;",
    "        [unroll]",
    "        for (int it = 0; it < 5; it++) {",
    "            float3 zPre = z;",
    "            z = clamp(z, -1.0, 1.0) * 2.0 - z;",
    "            trapFold += length(z - zPre) * 0.18;",
    "            float nx = z.x * cf - z.z * sf; float nz = z.x * sf + z.z * cf;",
    "            z.x = nx; z.z = nz;",
    "            float r2 = dot(z, z);",
    "            trapCore = min(trapCore, r2);",
    "            if (r2 < minR2) { float m = 1.0 / minR2; z *= m; dr *= m; }",
    "            else if (r2 < 1.0) { float m = 1.0 / r2; z *= m; dr *= m; }",
    "            z = z * bScale + qCell;",
    "            dr = dr * abs(bScale) + 1.0;",
    "        }",
    "        float deBox = (length(z) - 0.12) / abs(dr);",
    "        float de = max(deBox, carve);",
    "        float ad = abs(de);",
    "        float shell = exp(-ad * 105.0);",
    "        float halo  = exp(-ad * 26.0) * 0.16;",
    "        float dFade = exp(-t * 0.14);",
    "        if (ad < 0.065) {",
    "            float3 bend = sin(pos * 2.2 + float3(0.0, 2.1, 4.2));",
    "            rd = normalize(rd + bend * (q14 * shell * 0.22));",
    "        }",
    "        // Crisp Embedded Architectural City-Lights Grid INSIDE the fractal glass facades (martin - city lights!)",
    "        float3 winG = abs(frac(pos * 3.4) - 0.5);",
    "        float winDot = exp(-(winG.x * winG.x + winG.y * winG.y + winG.z * winG.z) * 24.0);",
    "        float winFlick = step(0.52, frac(sin(dot(floor(pos * 3.4), float3(12.9898, 78.233, 37.719))) * 43758.5453 + q11 * 0.14));",
    "        float cityWin = winDot * winFlick * shell;",
    "        float coreMask  = exp(-trapCore * 3.6);",
    "        float ribMask   = smoothstep(0.65, 2.15, trapFold);",
    "        float glintMask = exp(-ad * 195.0) * (0.25 + 0.75 * ribMask);",
    "        float3 layer = glassCol * (shell * 0.46 + halo * 0.30);",
    "        layer += kickCol    * coreMask * (shell * 0.58 + halo * 0.20) * (0.35 + 0.92 * q5 + 0.25 * q1);",
    "        layer += cityMidCol * (ribMask * shell * (0.24 + 0.76 * q6) + cityWin * (1.25 + 1.45 * q6));",
    "        layer += laserCol   * (glintMask * (0.24 + 0.98 * q7) + cityWin * (0.55 + 0.95 * q7));",
    "        accum += T * layer * dFade * 0.48;",
    "        T *= exp(-absSigma * (shell * 0.32 + halo * 0.30));",
    "        if (dot(T, float3(0.33, 0.33, 0.33)) < 0.08) break;",
    "        t += max(0.082, ad * 0.72);",
    "        if (t > 13.0) break;",
    "    }",
    "    // 3. RICH MULTI-LAYER BACKGROUND SEEN & REFRACTED THROUGH THE GLASS MANDELBOX!",
    "    float2 skyUV = uv + (rd.xy - rd0.xy) * 0.42;",
    "    float3 stars = float3(0.0, 0.0, 0.0);",
    "    float2 sCtr = (skyUV - 0.5) * float2(asp, 1.0);",
    "    [unroll]",
    "    for (int sL = 1; sL <= 4; sL++) {",
    "        float dist = frac(float(sL) * 0.25 - q13 * 0.055);",
    "        float inten = (1.0 - dist) * pow(dist, 0.35);",
    "        float2 suv = sCtr * (26.0 * dist) + float2(float(sL) * 7.3, q11 * 0.15);",
    "        float2 cell = floor(suv);",
    "        float2 fuv = frac(suv) - 0.5;",
    "        float rnd = frac(sin(dot(cell, float2(127.1, 311.7))) * 43758.5453);",
    "        float starPt = step(0.915, rnd) * exp(-dot(fuv, fuv) * 52.0) * inten;",
    "        float3 sCol = (rnd > 0.97) ? float3(0.18, 0.88, 0.98) : ((rnd > 0.942) ? float3(0.78, 0.12, 0.58) : float3(0.14, 0.76, 0.46));",
    "        stars += sCol * starPt * (1.35 + 0.90 * q7);",
    "    }",
    "    // Fast 2D Stratospheric Nebula Clouds (much faster than 3D tex3D while staying deep & lush!)",
    "    float3 neb1 = tex2D(sampler_noise_hq, sCtr * 0.48 + float2(0.0, q13 * 0.015)).xyz;",
    "    float3 neb2 = tex2D(sampler_noise_hq, sCtr * 1.15 - float2(q11 * 0.018, q13 * 0.025)).xyz;",
    "    float3 nebCol = lerp(float3(0.048, 0.015, 0.120), float3(0.014, 0.092, 0.098), neb1.y);",
    "    nebCol = lerp(nebCol, float3(0.125, 0.018, 0.092), smoothstep(0.52, 0.88, neb2.z) * (0.4 + 0.6 * q5));",
    "    float3 sky = nebCol * (0.45 + 0.95 * smoothstep(0.22, 0.86, neb1.x * 0.65 + neb2.x * 0.35)) + stars;",
    "    // 3c. Live warp Firework/Swarm Energy + Witchcraft Chromatic Edge-Embossing!",
    "    float3 wSky = GetPixel(frac(skyUV)) + GetBlur1(frac(skyUV)) * 0.55;",
    "    float2 dW = texsize.zw * 4.0;",
    "    float gx = lum(GetBlur1(frac(skyUV + float2(dW.x, 0.0)))) - lum(GetBlur1(frac(skyUV - float2(dW.x, 0.0))));",
    "    float gy = lum(GetBlur1(frac(skyUV + float2(0.0, dW.y)))) - lum(GetBlur1(frac(skyUV - float2(0.0, dW.y))));",
    "    float3 witchRim = float3(0.65, 0.08, 0.48) * saturate(gx * 4.5) + float3(0.10, 0.74, 0.86) * saturate(-gx * 4.5) + float3(0.06, 0.62, 0.34) * saturate(abs(gy) * 3.5);",
    "    sky += wSky * 0.68 + witchRim * 0.65;",
    "    // Combine Volumetric Glass Metropolis (accum) + Refracted Background Sky (T * sky) + restrained dark bar wash!",
    "    float3 washCol = lerp(float3(0.012, 0.044, 0.056), float3(0.046, 0.012, 0.068), q23);",
    "    float3 col = accum + T * (sky + washCol * q15);",
    "    float vig = 1.0 - 0.30 * dot(uv - 0.5, uv - 0.5);",
    "    ret = 1.0 - exp(-max(float3(0.0, 0.0, 0.0), col * vig) * 1.24);",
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
