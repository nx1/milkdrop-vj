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

parser = argparse.ArgumentParser(description="Generate nx1_faraday_pilot_wave_v0.milk (Domain III, Idea 9).")
default_dir = os.environ.get("FARADAY_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("FARADAY_OUT_NAME", "nx1_faraday_pilot_wave_v0.milk")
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
    "b1n=0.220",
    "b1x=1.000",
    "b1ed=0.000",
    "fVideoEchoZoom=1.000",
    "fVideoEchoAlpha=0.000",
    "nVideoEchoOrientation=0",
    "nWaveMode=0",
    "bAdditiveWaves=1",
    "bWaveDots=0",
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
#   400..463   : 8 walking droplets (stride 8: x, y, vx, vy, phase, speed, 0, 0)
#   500..755   : 16-slot position history ring per droplet (8 * 16 * 2 = 256 floats)
#   2000..2511 : Stage 0 measured FFT inverse-gain table (48 kHz)
#
# q-register map (exact 32-register budget, zero collisions):
#   q1..q4     : Calibrated 4-band FFT (Low, Low-Mid, High-Mid, Treble)
#   q5         : is_active (-77.2 dBFS flat time-domain silence gate)
#   q6         : inv_lam (reciprocal Faraday memory decay 1/lambda_mem)
#   q7         : k_wave  (bath wavenumber k, tuned by Mid + 32-beat cycle)
#   q8         : faraday_ph (subharmonic Faraday standing-wave phase)
#   q9         : kick_env (kick envelope for bath forcing)
#   q10, q11   : wash_env, wash_hue_idx (restrained dark petrol/slate washes, 0 in silence)
#   q12        : t_elap (elapsed wall-clock time)
#   q13        : beat32 (32-beat Faraday memory ramp cycle 0..32)
#   q14..q29   : 8 physical walking droplet positions (x0,y0)..(x7,y7) in circular screen space!
#   q30..q32   : Trap #13 aspect handoff (aspectx, aspecty, pixelsx/pixelsy)
# ---------------------------------------------------------------------------

# Wave 0: Gossamer Quantized Orbital Wake Trails behind the 8 walking droplets (144 pts = 8 * 18)
#   Each droplet gets 18 points: k=0 and k=17 are a=0 jump breaks; k=1..16 trace its 16-slot history!
wave0_cfg = [
    "wavecode_0_enabled=1",
    "wavecode_0_samples=144",
    "wavecode_0_sep=0",
    "wavecode_0_bSpectrum=0",
    "wavecode_0_bUseDots=0",
    "wavecode_0_bDrawThick=1",
    "wavecode_0_bAdditive=1",
    "wavecode_0_scaling=1.00000",
    "wavecode_0_smoothing=0.00000",
    "wavecode_0_r=0.300",
    "wavecode_0_g=0.720",
    "wavecode_0_b=0.880",
    "wavecode_0_a=0.720",
]
wave0_pts = [
    "idx = int(sample * 143.0 + 0.5);",
    "did = int(idx / 18);",
    "k = idx - did * 18;",
    "vis = band(above(k, 0), below(k, 17));",
    "age = max(0, min(15, k - 1));",
    "head = int(reg10);",
    "slot = head - age;",
    "slot = slot + if(below(slot, 0), 16, 0);",
    "base = 500 + did * 32 + slot * 2;",
    "sx_p = gmegabuf(base);",
    "sy_p = gmegabuf(base + 1);",
    # Exact verified Trap #13 coordinate mapping (16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q32);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "fade = (1.0 - age / 15.0);",
    "fade = fade * fade;",
    # Cool liquid-silver / glacier-cyan wake fading cleanly to dark petrol
    "r = min(0.95, 0.22 + 0.34 * fade + 0.18 * q4);",
    "g = min(0.95, 0.56 + 0.28 * fade + 0.14 * q3);",
    "b = min(0.98, 0.78 + 0.18 * fade);",
    "a = min(0.78, max(0.0, vis * fade * (0.36 + 0.28 * q1 + 0.24 * q4)));",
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

# Initial widescreen constellation for the 8 physical walking droplets (spread across full 16:9 bath!)
INIT_DROPLETS = [
    (-0.98,  0.34,  0.22, -0.18, 0.00),
    (-0.56, -0.38,  0.18,  0.26, 0.78),
    (-0.18,  0.22, -0.26,  0.16, 1.57),
    ( 0.22, -0.24,  0.24, -0.20, 2.35),
    ( 0.58,  0.40, -0.20, -0.24, 3.14),
    ( 1.02, -0.30, -0.24,  0.20, 3.92),
    (-0.34, -0.02,  0.14,  0.30, 4.71),
    ( 0.42,  0.06, -0.16, -0.28, 5.50),
]

pfi = [
    "has_t = 0; prev_t = 0; t_elap = 0; faraday_ph = 0;",
    "ema0 = 0.25; ema1 = 0.08; ema2 = 0.04; ema3 = 0.015;",
    "sm0 = 0; sm1 = 0; sm2 = 0; sm3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0;",
    "trail_head = 0; trail_acc = 0.0; reg10 = 0;",
]
for i, (dx0, dy0, dvx, dvy, dph) in enumerate(INIT_DROPLETS):
    b = 400 + i * 8
    pfi.append(f"gmegabuf({b})={dx0:.3f}; gmegabuf({b+1})={dy0:.3f}; gmegabuf({b+2})={dvx:.3f}; gmegabuf({b+3})={dvy:.3f}; gmegabuf({b+4})={dph:.3f};")
    hb = 500 + i * 32
    pfi.append(f"s = 0; loop(16, gmegabuf({hb} + s*2) = {dx0:.3f}; gmegabuf({hb} + s*2 + 1) = {dy0:.3f}; s = s + 1;);")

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
    "q5 = is_active;",
    # 2. Calibrated 4-band total RMS + adaptive EMA normalization
    "e0 = sqrt(reg04); e1 = sqrt(reg05); e2 = sqrt(reg06); e3 = sqrt(reg07);",
    "a_ema = min(0.25, dt * 0.45) * is_active;",
    "ema0 = ema0 + a_ema * (max(0.005, e0) - ema0);",
    "ema1 = ema1 + a_ema * (max(0.003, e1) - ema1);",
    "ema2 = ema2 + a_ema * (max(0.002, e2) - ema2);",
    "ema3 = ema3 + a_ema * (max(0.0008, e3) - ema3);",
    "r0 = if(is_active, max(0.0, min(1.0, (e0 / max(0.005, ema0) - 0.42) / 1.25)), 0.0);",
    "r1 = if(is_active, max(0.0, min(1.0, (e1 / max(0.003, ema1) - 0.42) / 1.25)), 0.0);",
    "r2 = if(is_active, max(0.0, min(1.0, (e2 / max(0.002, ema2) - 0.42) / 1.25)), 0.0);",
    "r3 = if(is_active, max(0.0, min(1.0, (e3 / max(0.0008, ema3) - 0.42) / 1.25)), 0.0);",
    "atk = min(1.0, dt * 30.0); rel = min(1.0, dt * 6.5);",
    "sm0 = sm0 + (r0 - sm0) * if(above(r0, sm0), atk, rel);",
    "sm1 = sm1 + (r1 - sm1) * if(above(r1, sm1), atk, rel);",
    "sm2 = sm2 + (r2 - sm2) * if(above(r2, sm2), atk, rel);",
    "sm3 = sm3 + (r3 - sm3) * if(above(r3, sm3), atk, rel);",
    "q1 = sm0; q2 = sm1; q3 = sm2; q4 = sm3;",
    # 3. Beat & 32-beat Faraday Memory Ramp Cycle (Memory builds to near-threshold on beat 28, damps on beat 1!)
    "kick_ratio = if(is_active, e0 / max(0.005, ema0), 0.0);",
    "since_onset = t_elap - last_onset_t;",
    "is_onset = band(is_active, band(above(kick_ratio, 1.38), above(since_onset, 0.30)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_onset, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_onset, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat32 = beat_phase - int(beat_phase / 32.0) * 32.0;",
    "bar16 = int((beat_phase - int(beat_phase / 64.0) * 64.0) / 16.0);",
    "new_bar16 = bnot(equal(bar16, prev_bar16));",
    "prev_bar16 = bar16;",
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 8.0));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q9 = kick_env;",
    # 4. Restrained DARK petrol-blue / abyssal-teal / slate atmospheric washes (<= 0.09 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q10 = wash_env; q11 = wash_hue_idx;",
    # 5. Faraday Bath Parameters:
    #    mem_frac ramps smoothly across 32 beats (low memory -> crisp short ripples; high memory -> deep standing lattice!)
    "mem_ramp = 0.5 - 0.5 * cos(min(1.0, beat32 / 28.0) * 3.14159265);",
    "mem_ramp = if(above(beat32, 28.0), (32.0 - beat32) / 4.0, mem_ramp);",
    #    Low drives Faraday bath forcing -> increases effective memory length lambda_mem!
    "mem_eff = min(1.0, max(0.0, 0.25 + 0.55 * mem_ramp + 0.28 * sm0 + 0.18 * kick_env));",
    "inv_lam = 1.32 - 0.78 * mem_eff;",
    #    Mid tunes bath wavenumber k (shifting quantized orbital radii!)
    "k_wave = 14.5 + 5.5 * sm1 + 2.2 * sin(beat32 * 0.19635);",
    "faraday_ph = faraday_ph + dt * (2.6 + 2.2 * sm0 + 1.2 * sm2);",
    "q6 = inv_lam; q7 = k_wave; q8 = faraday_ph; q12 = t_elap; q13 = beat32;",
    # 6. Exact 8-Droplet Coupled Pilot-Wave Physics (2 sub-steps per frame, wall-clock dt)
    "h_step = dt * 0.5;",
    "v_targ = 0.34 + 0.28 * sm0 + 0.18 * kick_env;",
    "xlim = min(1.34, max(0.70, q32 * 0.75));",
    "ylim = 0.70;",
    "sub = 0;",
    "loop(2, "
    "i = 0; "
    "loop(8, "
    "bi = 400 + i * 8; "
    "xi = gmegabuf(bi); yi = gmegabuf(bi + 1); vxi = gmegabuf(bi + 2); vyi = gmegabuf(bi + 3); "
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
    # Analytical -d/dr(J0(kr) * exp(-r/lam)) -> quantized orbital troughs where J1(kr)=0!
    "f_wave = (k_wave * sin(th) + inv_lam * cos(th)) * env * 0.085; "
    # Hydrophobic core repulsion prevents two droplets ever coalescing
    "f_core = if(below(r, 0.24), 0.18 * (0.24 - r) / (r + 0.04), 0.0); "
    "f_tot = is_other * (f_wave + f_core); "
    "fx = fx + f_tot * ux; fy = fy + f_tot * uy; "
    "j = j + 1;); "
    # Rayleigh walking speed self-regulation + gentle orbital swirl + smooth widescreen meniscus boundary
    "sp2 = vxi * vxi + vyi * vyi; "
    "f_walk = 2.8 * (v_targ * v_targ - sp2); "
    "swirl = 0.14 + 0.20 * sm2; "
    "fx = fx + f_walk * vxi - swirl * yi; "
    "fy = fy + f_walk * vyi + swirl * xi; "
    "ex = max(0.0, abs(xi) - xlim); ey = max(0.0, abs(yi) - ylim); "
    "fx = fx - 5.5 * ex * if(above(xi, 0), 1, -1); "
    "fy = fy - 5.5 * ey * if(above(yi, 0), 1, -1); "
    "vxi = max(-1.35, min(1.35, vxi + fx * h_step)); "
    "vyi = max(-1.35, min(1.35, vyi + fy * h_step)); "
    "xi = max(-xlim - 0.18, min(xlim + 0.18, xi + vxi * h_step)); "
    "yi = max(-ylim - 0.14, min(ylim + 0.14, yi + vyi * h_step)); "
    "gmegabuf(bi) = xi; gmegabuf(bi + 1) = yi; gmegabuf(bi + 2) = vxi; gmegabuf(bi + 3) = vyi; "
    "i = i + 1;); "
    "sub = sub + 1;);",
    # 7. Record 16-slot quantized orbital trail ring at ~30 Hz (wall-clock consistent across FPS!)
    "trail_acc = trail_acc + dt;",
    "do_push = above(trail_acc, 0.032);",
    "trail_acc = if(do_push, trail_acc - 0.032, trail_acc);",
    "trail_head = if(do_push, trail_head + 1, trail_head);",
    "trail_head = if(above(trail_head, 15.5), 0, trail_head);",
    "reg10 = trail_head;",
    "i = 0; loop(8, "
    "hb = 500 + i * 32 + int(trail_head) * 2; "
    "gmegabuf(hb) = gmegabuf(400 + i * 8); "
    "gmegabuf(hb + 1) = gmegabuf(400 + i * 8 + 1); "
    "i = i + 1;);",
    # 8. Export exact 8 droplet coordinates to comp shader via q14..q29
    "q14 = gmegabuf(400); q15 = gmegabuf(401);",
    "q16 = gmegabuf(408); q17 = gmegabuf(409);",
    "q18 = gmegabuf(416); q19 = gmegabuf(417);",
    "q20 = gmegabuf(424); q21 = gmegabuf(425);",
    "q22 = gmegabuf(432); q23 = gmegabuf(433);",
    "q24 = gmegabuf(440); q25 = gmegabuf(441);",
    "q26 = gmegabuf(448); q27 = gmegabuf(449);",
    "q28 = gmegabuf(456); q29 = gmegabuf(457);",
]

# warp: clean 4-tap GetPixel micro-diffusion for silky orbital wake trails (ZERO b1n grey fog!)
warp = [
    "shader_body",
    "{",
    "    float2 px1 = texsize.zw * 1.4;",
    "    float3 p0 = GetPixel(uv);",
    "    float3 p4 = 0.25 * (GetPixel(uv + float2(px1.x, px1.y)) + GetPixel(uv + float2(-px1.x, px1.y)) + GetPixel(uv + float2(px1.x, -px1.y)) + GetPixel(uv + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.42);",
    "    float dec = 0.85 + 0.05 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.2 / 255.0));",
    "}",
]

# comp: Full-screen 16:9 Liquid-Obsidian / Mercury Faraday Pilot-Wave Interferometer!
#   Superposes all 8 analytical damped Bessel standing+traveling pilot waves and their exact 2D gradient (Hx, Hy),
#   shading the surface with razor-sharp dual-rim mercury specular caustics over pitch-black nodal troughs,
#   plus pinpoint droplet meniscus beads & Treble specular bounce rings right at each (x_j, y_j)!
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float invLam = q6;",
    "    float kw = q7;",
    "    float fph = q8;",
    "    // Pack 8 droplet centers from q14..q29",
    "    float2 pts[8];",
    "    pts[0] = float2(q14, q15); pts[1] = float2(q16, q17);",
    "    pts[2] = float2(q18, q19); pts[3] = float2(q20, q21);",
    "    pts[4] = float2(q22, q23); pts[5] = float2(q24, q25);",
    "    pts[6] = float2(q26, q27); pts[7] = float2(q28, q29);",
    "    float H = 0.0;",
    "    float2 gradH = float2(0.0, 0.0);",
    "    float dropCore = 0.0;",
    "    float dropMenisc = 0.0;",
    "    float dropRing = 0.0;",
    "    float ringRad = 0.036 + 0.088 * q4;",
    "    [unroll]",
    "    for (int i = 0; i < 8; i++) {",
    "        float2 d = p - pts[i];",
    "        float r2 = dot(d, d);",
    "        float r = sqrt(r2 + 0.00025);",
    "        float2 udir = d / r;",
    "        float kr = kw * r;",
    "        float kr2 = kr * kr;",
    "        float ph_i = float(i) * 0.7854;",
    "        // Exact regularized Bessel-0 spatial profile J0(kr) * exp(-r/lam)",
    "        float th = kr - 0.7854 * kr2 / (kr2 + 0.45);",
    "        float env = exp(-r * invLam) * pow(1.0 + 2.4674 * kr2, -0.25);",
    "        // Blend 62% Faraday subharmonic standing wave + 38% outward pilot-wave ripple (never freezes or strobes!)",
    "        float stand_t = 0.62 * cos(fph + ph_i);",
    "        float h_stand = stand_t * cos(th);",
    "        float dh_stand = -stand_t * (kw * sin(th) + invLam * cos(th));",
    "        float th_tr = th - fph * 0.92 - ph_i;",
    "        float h_trav = 0.38 * cos(th_tr);",
    "        float dh_trav = -0.38 * (kw * sin(th_tr) + invLam * cos(th_tr));",
    "        H += env * (h_stand + h_trav);",
    "        gradH += udir * (env * (dh_stand + dh_trav));",
    "        // Walking droplet pearlescent mercury bead, dark recessed meniscus, and Treble bounce ring!",
    "        dropCore += exp(-r2 * 4800.0);",
    "        dropMenisc += exp(-pow((r - 0.028) * 95.0, 2.0));",
    "        dropRing += exp(-pow((r - ringRad) * 65.0, 2.0));",
    "    }",
    "    // 1. Short rapid DARK atmospheric washes (petrol-blue / abyssal-teal / slate, <= 0.09 luma, 0.0 in silence)",
    "    float3 wCol0 = float3(0.006, 0.044, 0.072);",
    "    float3 wCol1 = float3(0.008, 0.062, 0.056);",
    "    float3 wCol2 = float3(0.022, 0.032, 0.074);",
    "    float3 wCol3 = float3(0.026, 0.036, 0.044);",
    "    float3 washCol = (q11 < 0.5) ? wCol0 : ((q11 < 1.5) ? wCol1 : ((q11 < 2.5) ? wCol2 : wCol3));",
    "    float3 col = washCol * q10;",
    "    // 2. 3D Liquid-Obsidian / Mercury Normal Relief & Dual Grazing Specular Caustics",
    "    float relief = 0.115 + 0.055 * q1 + 0.038 * q9;",
    "    float3 N = normalize(float3(-gradH.x * relief, -gradH.y * relief, 1.0));",
    "    float sw = q12 * 0.14 + q3 * 0.45;",
    "    // Low grazing light angles (Lz=0.34) keep flat nodal troughs pitch-black #000000 obsidian while wave crests gleam!",
    "    float3 L1 = normalize(float3(0.92 * cos(sw), 0.92 * sin(sw), 0.34));",
    "    float3 L2 = normalize(float3(-0.90 * cos(sw * 0.7 + 1.1), -0.90 * sin(sw * 0.7 + 1.1), 0.38));",
    "    float3 V = float3(0.0, 0.0, 1.0);",
    "    float3 H1 = normalize(L1 + V);",
    "    float3 H2 = normalize(L2 + V);",
    "    float slope = length(gradH) * relief;",
    "    // Nodal troughs (low slope & negative H) stay PURE #000000 liquid-obsidian black!",
    "    float slopeMask = smoothstep(0.13, 0.78, slope);",
    "    float ridgeMask = smoothstep(0.16, 0.82, slope + max(0.0, H) * 0.30);",
    "    float spec1 = pow(max(0.0, dot(N, H1)), 22.0) * slopeMask;",
    "    float spec2 = pow(max(0.0, dot(N, H2)), 26.0) * slopeMask;",
    "    float caust = pow(max(0.0, H), 2.3) * smoothstep(0.32, 1.15, slope);",
    "    float3 petrolCol = float3(0.018, 0.175, 0.275);",
    "    float3 indigoCol = float3(0.052, 0.105, 0.320);",
    "    float3 mercuryCol = float3(0.62, 0.88, 0.96);",
    "    float3 fluid = petrolCol * ridgeMask * (0.48 + 0.46 * q1) + indigoCol * spec2 * (1.15 + 0.65 * q2);",
    "    fluid += mercuryCol * (spec1 * (0.95 + 0.55 * q3) + caust * (0.42 + 0.44 * q1 + 0.28 * q9));",
    "    // Subtle extreme-edge vignette ONLY at outer 8% of viewport so full widescreen bath breathes cleanly",
    "    float2 ev = abs(uv - 0.5) * 2.0;",
    "    float edgeFade = (1.0 - smoothstep(0.86, 1.0, ev.x)) * (1.0 - smoothstep(0.86, 1.0, ev.y));",
    "    col += fluid * edgeFade;",
    "    // 3. Gossamer quantized orbital wake trails from warp (softly refracted by the surface slope!)",
    "    float2 uv_w = uv - gradH * 0.00055;",
    "    float3 wake = GetPixel(uv_w);",
    "    float3 wakeBloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_w) - blur1_min);",
    "    col += (wake * 0.72 + wakeBloom * 0.34) * edgeFade;",
    "    // 4. Pinpoint Walking Droplet Beads + Recessed Meniscus + Treble Specular Bounce Rings",
    "    col *= (1.0 - 0.55 * min(1.0, dropMenisc));",
    "    col += float3(0.76, 0.94, 0.98) * min(1.0, dropCore) * (0.85 + 0.30 * q4);",
    "    col += float3(0.24, 0.78, 0.90) * min(1.0, dropRing) * (0.12 + 0.82 * q4);",
    "    // Clean obsidian black floor clamp (keeps nodal troughs exact #000000)",
    "    col = max(float3(0.0, 0.0, 0.0), col - (4.5 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.32);",
    "}",
]

parts = []
parts.extend(header)
parts.extend(wave0_cfg)
parts.extend(emit_block("wave_0_per_point", wave0_pts))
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
