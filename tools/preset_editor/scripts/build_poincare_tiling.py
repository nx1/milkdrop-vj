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

parser = argparse.ArgumentParser(description="Generate nx1_poincare_tiling_v0.milk (Domain II, Idea 5).")
default_dir = os.environ.get("POINCARE_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("POINCARE_OUT_NAME", "nx1_poincare_tiling_v0.milk")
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
    "fDecay=0.500",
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
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0;",
    "glide_ph = 0.0; horo_ph = 0.0; rot_ph = 0.0;",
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
    # 3. Beat & 16 / 32 / 64-beat phrase clock
    "kick_ratio = if(is_active, e0 / max(0.005, ema0), 0.0);",
    "since_onset = t_elap - last_onset_t;",
    "is_onset = band(is_active, band(above(kick_ratio, 1.38), above(since_onset, 0.30)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_onset, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_onset, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat64 = beat_phase - int(beat_phase / 64.0) * 64.0;",
    "bar16 = int(beat64 / 16.0);",
    "new_bar16 = bnot(equal(bar16, prev_bar16));",
    "prev_bar16 = bar16;",
    "kick_env = if(is_onset, 1.0, kick_env * exp(-dt * 8.0));",
    "kick_env = if(is_active, kick_env, 0.0);",
    "q24 = kick_env;",
    # 4. Restrained DARK forest-green & slate atmospheric washes (<= 0.10 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. Smooth 64-beat Hyperbolic Coxeter Group Morph: {7,3} -> {5,4} -> {8,3} -> {6,4}!
    #    Exact inversion circle (C, R) with C^2 - R^2 = 1 for any hyperbolic (p, q):
    #      R = sin(pi/p) / sqrt(cos^2(pi/q) - sin^2(pi/p))
    #      C = cos(pi/q) / sqrt(cos^2(pi/q) - sin^2(pi/p))
    "b_in = beat64 - bar16 * 16.0;",
    "w_raw = max(0.0, min(1.0, (b_in - 13.0) / 3.0));",
    "w_next = w_raw * w_raw * (3.0 - 2.0 * w_raw);",
    "pA = if(equal(bar16, 0), 7.0, if(equal(bar16, 1), 5.0, if(equal(bar16, 2), 8.0, 6.0)));",
    "qA = if(equal(bar16, 0), 3.0, if(equal(bar16, 1), 4.0, if(equal(bar16, 2), 3.0, 4.0)));",
    "pB = if(equal(bar16, 0), 5.0, if(equal(bar16, 1), 8.0, if(equal(bar16, 2), 6.0, 7.0)));",
    "qB = if(equal(bar16, 0), 4.0, if(equal(bar16, 1), 3.0, if(equal(bar16, 2), 4.0, 3.0)));",
    "pi = 3.14159265;",
    "alpA = pi / pA; betA = pi / qA; alpB = pi / pB; betB = pi / qB;",
    "alp = alpA + (alpB - alpA) * w_next;",
    "bet = betA + (betB - betA) * w_next;",
    "sa = sin(alp); ca = cos(alp); cb = cos(bet);",
    "den = sqrt(max(0.025, cb * cb - sa * sa));",
    "R_inv = sa / den; C_inv = cb / den;",
    #    Store reflection mirror normal (-sin(alp), cos(alp)) and inversion circle (C_inv, R_inv)
    "q6 = alp; q7 = sa; q8 = ca; q9 = C_inv; q10 = R_inv;",
    # 6. Isometric Hyperbolic Geodesic Glide (Low-driven) + Horocyclic Phase (Treble-driven)
    "glide_ph = glide_ph + dt * (0.32 + 0.78 * sm0 + 0.45 * kick_env);",
    "rot_ph = rot_ph + dt * (0.09 + 0.16 * sm1);",
    "horo_ph = horo_ph + dt * (1.2 + 3.4 * sm3 + 1.1 * sm2);",
    #    Smooth Mobius translation point a = (ax, ay) staying safely inside |a| <= 0.62
    "g_rad = 0.42 + 0.18 * sin(glide_ph * 0.7);",
    "q11 = t_elap; q12 = beat64; q15 = horo_ph;",
    "q13 = g_rad * cos(glide_ph * 0.55); q14 = g_rad * sin(glide_ph * 0.85);",
    "q17 = cos(rot_ph); q18 = sin(rot_ph);",
    "q16 = 0.88 * (1.0 + 0.035 * sm0 + 0.02 * kick_env);",  # generous Poincare disk radius
    #    Horocycle ideal boundary anchor angle orbiting around |z| = 1
    "h_ang = beat64 * 0.09817477;",
    "q19 = cos(h_ang); q20 = sin(h_ang);",
]

# Pure analytical comp shader: warp clears cleanly to exact #000000
warp = [
    "shader_body",
    "{",
    "    ret = float3(0.0, 0.0, 0.0);",
    "}",
]

# ---------------------------------------------------------------------------
# comp: Exact Iterative Mobius Circle-Inversion Poincare Disk Tessellation H^2
#   - Isometric Mobius geodesic glide: z -> (z - a) / (1 - conj(a)*z)
#   - 20 exact Coxeter (2, p, q) hyperbolic reflections with accumulated conformal scale factor
#     so geodesic lattice edges stay razor-sharp at infinite depth toward |z| -> 1!
#   - Dual-graph alternating obsidian-emerald & dark antique-bronze shading + 3D vaulted relief
#   - Exact Poisson-kernel horocyclic phase waves tangent to the ideal boundary |z| = 1 on Treble!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Short rapid DARK atmospheric wash (deep forest emerald / dark slate, <= 0.10 luma, 0.0 in silence)",
    "    float3 wCol0 = float3(0.008, 0.072, 0.036);",  # deep forest emerald
    "    float3 wCol1 = float3(0.036, 0.044, 0.056);",  # dark architectural slate
    "    float3 wCol2 = float3(0.012, 0.052, 0.068);",  # deep verdigris teal
    "    float3 wCol3 = float3(0.062, 0.028, 0.012);",  # dark smoked bronze
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.45 + 0.55 * (1.0 - smoothstep(0.25, 1.55, p_rad));",
    "    float3 col = washCol * q25 * wVig;",
    "    // Map circular screen coordinates into open Poincare unit disk |z| < 1 (radius q16 ~ 0.88)",
    "    float2 z0 = float2(p.x * q17 + p.y * q18, -p.x * q18 + p.y * q17) / max(0.20, q16);",
    "    float r0 = length(z0);",
    "    // 2. EXACT POINCARE HYPERBOLIC TESSELLATION inside |z0| < 1.0",
    "    if (r0 < 0.999)",
    "    {",
    "        // Exact Poisson-kernel horocyclic phase ripples tangent to ideal boundary (q19, q20) & opposite pole!",
    "        float2 hP1 = float2(q19, q20);",
    "        float2 hP2 = float2(-q20, q19);",
    "        float oneMinusR2 = max(0.001, 1.0 - r0 * r0);",
    "        float pk1 = oneMinusR2 / max(0.002, dot(z0 - hP1, z0 - hP1));",
    "        float pk2 = oneMinusR2 / max(0.002, dot(z0 - hP2, z0 - hP2));",
    "        float horo1 = pow(0.5 + 0.5 * cos(log(pk1) * 4.5 - q15 * 1.4), 6.0);",
    "        float horo2 = pow(0.5 + 0.5 * cos(log(pk2) * 4.5 + q15 * 1.1), 6.0);",
    "        // Exact isometric Mobius geodesic translation: z = (z0 - a) / (1 - conj(a) * z0)",
    "        float2 aM = float2(q13, q14);",
    "        float2 num = z0 - aM;",
    "        float2 den = float2(1.0 - (aM.x * z0.x + aM.y * z0.y), -(aM.x * z0.y - aM.y * z0.x));",
    "        float d2m = max(0.0001, dot(den, den));",
    "        float2 z = float2(num.x * den.x + num.y * den.y, num.y * den.x - num.x * den.y) / d2m;",
    "        // Conformal derivative magnitude |dz/dz0| of the Mobius translation",
    "        float scale = (1.0 - dot(aM, aM)) / d2m;",
    "        // Iterative Coxeter (2, p, q) hyperbolic fundamental-domain folding (20 exact inversions)",
    "        float sa = q7; float ca = q8; float Cinv = q9; float Rinv = q10; float R2 = Rinv * Rinv;",
    "        float2 mirN = float2(-sa, ca);",  # inward normal of angle pi/p mirror line
    "        float flips = 0.0;",
    "        float invs = 0.0;",
    "        for (int i = 0; i < 20; i++)",
    "        {",
    "            // Mirror 1: reflect across x-axis (y >= 0)",
    "            if (z.y < 0.0) { z.y = -z.y; flips += 1.0; }",
    "            // Mirror 2: reflect across line theta = pi/p",
    "            float dn = dot(z, mirN);",
    "            if (dn > 0.0) { z -= 2.0 * dn * mirN; flips += 1.0; }",
    "            // Mirror 3: hyperbolic circle inversion across orthogonal circle (Cinv, 0), radius Rinv",
    "            float2 dz = z - float2(Cinv, 0.0);",
    "            float d2 = dot(dz, dz);",
    "            if (d2 < R2)",
    "            {",
    "                float k = R2 / max(0.00005, d2);",
    "                z = float2(Cinv, 0.0) + dz * k;",
    "                scale *= k;",
    "                flips += 1.0;",
    "                invs += 1.0;",
    "            }",
    "        }",
    "        // Exact Euclidean-compensated distances to the 3 fundamental Schwarz triangle geodesic edges!",
    "        float invSc = 1.0 / max(0.25, scale);",
    "        float dEdge1 = abs(z.y) * invSc;",
    "        float dEdge2 = abs(dot(z, mirN)) * invSc;",
    "        float dCirc  = abs(length(z - float2(Cinv, 0.0)) - Rinv) * invSc;",
    "        // Primary tiling polygon edges (dCirc) + dual graph edges (min(dEdge1, dEdge2))",
    "        float eW = 0.0038 + 0.0042 * q2;",
    "        float polyEdge = 1.0 - smoothstep(eW * 0.45, eW * 1.85, dCirc);",
    "        float polyHalo = exp(-dCirc / max(0.003, eW * 4.5));",
    "        float dDual = min(dEdge1, dEdge2);",
    "        float dualEdge = 1.0 - smoothstep(eW * 0.35, eW * 1.45, dDual);",
    "        // Vertex jewels at tile centers (origin of fundamental triangle) & polygon vertices",
    "        float dCtr = length(z) * invSc;",
    "        float vJewel = exp(-dCtr * dCtr / max(0.00004, eW * eW * 4.0));",
    "        // Alternating dual-graph parity shading (deep obsidian-emerald vs dark smoked-charcoal)",
    "        float par = frac(flips * 0.5) * 2.0;",
    "        float depthFade = exp(-invs * 0.11);",
    "        // Vaulted 3D interior shading inside each congruent hyperbolic polygon",
    "        float vault = smoothstep(0.0, 0.065, dCirc) * (1.0 - smoothstep(0.02, 0.18, dCtr));",
    "        float3 tileA = lerp(float3(0.012, 0.095, 0.064), float3(0.028, 0.22, 0.14), vault);",
    "        float3 tileB = lerp(float3(0.016, 0.024, 0.034), float3(0.055, 0.072, 0.088), vault);",
    "        float3 tileCol = lerp(tileA, tileB, par) * (0.55 + 0.45 * q2) * (0.45 + 0.55 * depthFade);",
    "        // Glowing verdigris-emerald primary geodesic lattice + subtle antique-bronze dual lattice",
    "        float3 latCol = lerp(float3(0.10, 0.68, 0.48), float3(0.76, 0.54, 0.22), smoothstep(0.35, 0.85, horo1)) * polyEdge * (0.65 + 0.35 * q1 + 0.25 * q24);",
    "        float3 haloCol = float3(0.04, 0.32, 0.24) * polyHalo * (0.28 + 0.28 * q2);",
    "        float3 dualCol = float3(0.34, 0.26, 0.14) * dualEdge * (0.22 + 0.26 * q3) * depthFade;",
    "        float3 jewCol  = float3(0.86, 0.58, 0.24) * vJewel * (0.30 + 0.45 * q4);",
    "        // Horocyclic copper-crimson & pale-emerald phase ripples tangent to |z| = 1 on Treble!",
    "        float3 horoCol = (float3(0.72, 0.22, 0.14) * horo1 + float3(0.10, 0.62, 0.46) * horo2) * (0.12 + 0.58 * q4 + 0.22 * q1) * (0.35 + 0.65 * polyHalo);",
    "        // Soft horizon anti-aliasing right at the ideal boundary |z0| = 1",
    "        float diskEdge = 1.0 - smoothstep(0.965, 0.998, r0);",
    "        col += (tileCol + latCol + haloCol + dualCol + jewCol + horoCol) * diskEdge;",
    "    }",
    "    // 3. Razor-thin glowing ideal boundary horizon (|z0| = 1) fading smoothly into #000000 outer void",
    "    float rim = exp(-pow((r0 - 0.992) * 85.0, 2.0));",
    "    float rimHalo = exp(-abs(r0 - 0.995) * 18.0) * smoothstep(0.90, 0.99, r0) * (1.0 - smoothstep(1.00, 1.12, r0));",
    "    col += float3(0.14, 0.62, 0.46) * rim * (0.55 + 0.35 * q1 + 0.25 * q24) + float3(0.04, 0.22, 0.18) * rimHalo * (0.30 + 0.30 * q2);",
    "    col = max(float3(0.0, 0.0, 0.0), col - (1.0 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.28);",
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
parts.extend(emit_block("warp_", warp, backtick=True))
parts.extend(emit_block("comp_", comp, backtick=True))

out_dir = pathlib.Path(args.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / args.out_name
out_path.write_text("\n".join(parts) + "\n", encoding="utf-8")
print(f"Wrote {out_path} ({len(parts)} lines)")
