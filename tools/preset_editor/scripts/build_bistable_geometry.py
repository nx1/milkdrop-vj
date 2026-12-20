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

parser = argparse.ArgumentParser(description="Generate nx1_bistable_geometry_v0.milk (Domain V, Idea 13 — Multistable Necker/Escher Architecture).")
default_dir = os.environ.get("BISTABLE_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("BISTABLE_OUT_NAME", "nx1_bistable_geometry_v0.milk")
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
    "fDecay=0.860",
    "b1n=0.000",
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
# Idea 13: Multistable Necker / Escher / Schröder Optical-Illusion Architecture
#   - Full-screen analytical Rhombille / Isometric Cube Tessellation in comp:
#     every tile is simultaneously a protruding 3D cube AND a recessed stairwell!
#   - Bistable Depth Flip (q14): smooth polarity flip triggered on kicks & bar-8 boundaries
#     inverts Top/Left/Right directional lighting so the entire 3D wall pops inside-out!
#   - Wave 0: Strictly ORTHOGRAPHIC (zero perspective foreshortening!) rotating 4D Necker
#     Hypercube / Tesseract wireframe (32 exact edges of {4,3,3} in R^4!) floating over
#     the isometric architecture with zero depth cues so the viewer's visual cortex flips it!
#   - 128-Beat (~60 s) 4-Act Metamorphosis:
#       Act 0 (0..32):   Infinite Orthographic Necker Cube Wall + floating 4D Necker Tesseract
#       Act 1 (32..64):  Schröder Wave-Sheared Impossible Escher Staircases!
#       Act 2 (64..96):  Complex Log-Polar Escher Droste Spiral (w = log(z))!
#       Act 3 (96..128): Dual-Scale Mach Fold Counter-Rotating Isometric Interference!
#   - Cohesive Nocturnal Palette: Midnight amethyst, dark wine-magenta (Kicks / Top faces),
#     bioluminescent viridian-emerald (Snares / Left faces), glacier-cyan (Hi-Hats / Edges & Tesseract).
# ---------------------------------------------------------------------------

# Precompute the 32 exact edges of a 4D hypercube (tesseract) with vertices (+/-1, +/-1, +/-1, +/-1)
TESS_VERTS = [(x, y, z, w) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)]
TESS_EDGES = []
for i in range(16):
    for j in range(i + 1, 16):
        diff = sum(1 for k in range(4) if TESS_VERTS[i][k] != TESS_VERTS[j][k])
        if diff == 1:
            TESS_EDGES.append((i, j))
assert len(TESS_EDGES) == 32

# Wave 0: 32 exact edges of an ORTHOGRAPHIC 4D Necker Hypercube (32 * 16 = 512 pts)
#   k=0 and k=15 are a=0 jump breaks; k=1..14 trace each straight edge with ZERO perspective!
wave0_cfg = [
    "wavecode_0_enabled=1",
    "wavecode_0_samples=512",
    "wavecode_0_sep=0",
    "wavecode_0_bSpectrum=0",
    "wavecode_0_bUseDots=0",
    "wavecode_0_bDrawThick=1",
    "wavecode_0_bAdditive=1",
    "wavecode_0_scaling=1.00000",
    "wavecode_0_smoothing=0.00000",
    "wavecode_0_r=0.140",
    "wavecode_0_g=0.780",
    "wavecode_0_b=0.860",
    "wavecode_0_a=0.840",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "eid = int(idx / 16);",
    "k = idx - eid * 16;",
    "vis = band(above(k, 0), below(k, 15));",
    "t = max(0.0, min(1.0, (k - 1.0) / 13.0));",
    "v0 = gmegabuf(500 + eid * 2);",
    "v1 = gmegabuf(500 + eid * 2 + 1);",
    "sx_p = gmegabuf(400 + v0 * 2) * (1.0 - t) + gmegabuf(400 + v1 * 2) * t;",
    "sy_p = gmegabuf(400 + v0 * 2 + 1) * (1.0 - t) + gmegabuf(400 + v1 * 2 + 1) * t;",
    # Exact verified Trap #13 wave coordinate mapping (16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Strictly uniform orthographic edge brightness (NO depth-fog so bistable depth stays 100% ambiguous!)
    # Edges shift hue between glacier-cyan (hats), viridian-emerald (mids), and dark wine-magenta (kicks)!
    "is_w = gmegabuf(580 + eid);",  # 1 if 4th-dimension connecting strut, 0 if inner/outer cube edge
    "r = min(0.95, if(is_w, 0.62 * (0.45 + 0.55 * q5), 0.10 + 0.25 * q5));",
    "g = min(0.95, if(is_w, 0.14 + 0.45 * q6, 0.66 + 0.26 * q7));",
    "b = min(0.96, if(is_w, 0.48 + 0.35 * q5, 0.78 + 0.18 * q7));",
    "a = min(0.88, max(0.0, vis * (0.42 + 0.36 * q7 + 0.22 * q5) * q28));",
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
    "prev_e12 = 0; prev_e3 = 0;",
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar8 = -1;",
    "kick_env = 0.0; snare_env = 0.0; hat_env = 0.0; wash_env = 0.0;",
    "flip_target = 1.0; flip_cur = 1.0;",
    "ang_xw = 0.0; ang_yz = 0.0; ang_xz = 0.61548;",
]
# Store 16 hypercube 4D vertices in gmegabuf(300..363)
for i, (vx, vy, vz, vw) in enumerate(TESS_VERTS):
    b = 300 + i * 4
    pfi.append(f"gmegabuf({b})={vx}; gmegabuf({b+1})={vy}; gmegabuf({b+2})={vz}; gmegabuf({b+3})={vw};")
# Store 32 hypercube edges in gmegabuf(500..563) and w-strut flag in gmegabuf(580..611)
for idx_e, (v0, v1) in enumerate(TESS_EDGES):
    is_w = 1 if TESS_VERTS[v0][3] != TESS_VERTS[v1][3] else 0
    pfi.append(f"gmegabuf({500 + idx_e * 2})={v0}; gmegabuf({500 + idx_e * 2 + 1})={v1}; gmegabuf({580 + idx_e})={is_w};")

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
    # 3. Dedicated Instrument Transient Envelopes + 128-beat Macro-Clock + Bistable Depth Flip!
    "since_onset = t_elap - last_onset_t;",
    "is_kick = band(is_active, band(above(n0, 1.36), above(since_onset, 0.28)));",
    "valid_ibi = band(above(since_onset, 0.375), below(since_onset, 0.652));",
    "beat_period = if(band(is_kick, valid_ibi), beat_period * 0.82 + since_onset * 0.18, beat_period);",
    "last_onset_t = if(is_kick, t_elap, last_onset_t);",
    "beat_phase = beat_phase + dt / max(0.35, beat_period);",
    "beat128 = beat_phase - int(beat_phase / 128.0) * 128.0;",
    "bar8 = int(beat128 / 8.0);",
    "new_bar8 = bnot(equal(bar8, prev_bar8));",
    "prev_bar8 = bar8;",
    # Bistable depth flip toggles polarity cleanly on every bar-8 OR heavy kick drop!
    "do_flip = bor(new_bar8, band(is_kick, above(n0, 1.65)));",
    "flip_target = if(do_flip, -flip_target, flip_target);",
    "flip_cur = flip_cur + (flip_target - flip_cur) * min(1.0, dt * 7.5);",
    "kick_env = if(is_kick, 1.0, kick_env * exp(-dt * 7.5));",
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
    "wash_env = if(band(is_active, new_bar8), 1.0, wash_env * exp(-dt * 10.0));",
    "q15 = wash_env;",
    # 4. 128-BEAT 4-ACT COGNITIVE ARCHITECTURE WEIGHTS (smooth 4-beat pivots at beats 32, 64, 96!):
    #    Act 0 (0..32):   Infinite Necker Cube Wall + floating 4D Orthographic Tesseract
    #    Act 1 (32..64):  w_stair  (Schröder wave-sheared impossible Escher staircases!)
    #    Act 2 (64..96):  w_droste (Complex log-polar Escher Print-Gallery spiral!)
    #    Act 3 (96..128): w_mach   (Dual-scale counter-rotating Mach fold interference + large Tesseract!)
    "s1a = max(0.0, min(1.0, (beat128 - 30.0) / 4.0)); s1b = max(0.0, min(1.0, (66.0 - beat128) / 4.0));",
    "w_stair = s1a * s1b; w_stair = w_stair * w_stair * (3.0 - 2.0 * w_stair);",
    "s2a = max(0.0, min(1.0, (beat128 - 62.0) / 4.0)); s2b = max(0.0, min(1.0, (98.0 - beat128) / 4.0));",
    "w_droste = s2a * s2b; w_droste = w_droste * w_droste * (3.0 - 2.0 * w_droste);",
    "s3a = max(0.0, min(1.0, (beat128 - 94.0) / 4.0)); s3b = max(0.0, min(1.0, (127.5 - beat128) / 3.5));",
    "w_mach = s3a * s3b; w_mach = w_mach * w_mach * (3.0 - 2.0 * w_mach);",
    "q11 = t_elap; q12 = beat128; q14 = flip_cur;",
    "q22 = w_stair; q23 = w_droste; q24 = w_mach;",
    # 5. Strictly ORTHOGRAPHIC 4D Necker Hypercube projection (ZERO perspective -> pure bistable ambiguity!)
    "ang_xw = ang_xw + dt * (0.28 + 0.55 * sm0 + 0.35 * kick_env);",
    "ang_yz = ang_yz + dt * (0.22 + 0.42 * sm1 + 0.28 * snare_env);",
    "ang_xz = 0.61548 + 0.35 * sin(beat128 * 0.04909);",
    "cxw = cos(ang_xw); sxw = sin(ang_xw);",
    "cyz = cos(ang_yz); syz = sin(ang_yz);",
    "cxz = cos(ang_xz); sxz = sin(ang_xz);",
    "c_iso = 0.70710678; s_iso = 0.70710678;",
    "sc_t = (0.34 + 0.14 * w_mach) * (1.0 + 0.08 * kick_env);",
    # Tesseract fades softly during Act 2 Droste spiral so the spiral stands pure, prominent in Acts 0, 1, 3!
    "q28 = 1.0 - 0.78 * w_droste;",
    "i = 0;",
    "loop(16, "
    "b = 300 + i * 4; "
    "x0 = gmegabuf(b); y0 = gmegabuf(b + 1); z0 = gmegabuf(b + 2); w0 = gmegabuf(b + 3); "
    "x1 = x0 * cxw - w0 * sxw; w1 = x0 * sxw + w0 * cxw; "
    "y1 = y0 * cyz - z0 * syz; z1 = y0 * syz + z0 * cyz; "
    "x2 = x1 * cxz - z1 * sxz; z2 = x1 * sxz + z1 * cxz; "
    # Pure orthographic isometric projection (with slight 4D w-orthographic shear, ZERO 1/(d-z)!)
    "px_o = (x2 - z2) * c_iso + 0.36 * w1; "
    "py_o = (x2 + z2) * 0.4082 + y1 * 0.8165 - 0.22 * w1; "
    "gmegabuf(400 + i * 2) = px_o * sc_t; "
    "gmegabuf(400 + i * 2 + 1) = py_o * sc_t; "
    "i = i + 1;);",
]

# warp: clean razor-sharp 4-tap GetPixel persistence ONLY for the orthographic 4D Necker Hypercube trails
warp = [
    "shader_body",
    "{",
    "    float2 px1 = texsize.zw * 1.2;",
    "    float3 p0 = GetPixel(uv);",
    "    float3 p4 = 0.25 * (GetPixel(uv + float2(px1.x, px1.y)) + GetPixel(uv + float2(-px1.x, px1.y)) + GetPixel(uv + float2(px1.x, -px1.y)) + GetPixel(uv + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.30);",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * 0.78 - (2.5 / 255.0));",
    "}",
]

# ---------------------------------------------------------------------------
# comp: FULL-SCREEN ANALYTICAL RHOMBILLE / NECKER-ESCHER ISOMETRIC ARCHITECTURE!
#   Exact 3-axis isometric rhombille cube tiling with:
#   - Bistable polarity flip (q14) inverting convex cubes <-> concave stairwells on kicks/bar-8
#   - Act 1 (q22) Schröder wave-sheared impossible staircases
#   - Act 2 (q23) Complex log-polar Droste Escher Print-Gallery spiral
#   - Act 3 (q24) Dual-scale counter-rotating Mach Fold isometric interference
#   - Cohesive Nocturnal Palette: Midnight amethyst, dark wine-magenta (Kicks), viridian-emerald (Snares), glacier-cyan (Hats)!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p0 = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // Slow architectural drift & subtle rotation",
    "    float rotA = 0.12 * sin(q12 * 0.04909) + 0.35 * q24 * sin(q11 * 0.18);",
    "    float cr = cos(rotA); float sr = sin(rotA);",
    "    float2 p = float2(p0.x * cr - p0.y * sr, p0.x * sr + p0.y * cr);",
    "    // Act 1 (q22): Schröder impossible staircase wave-shear!",
    "    float shear = sin(p.y * 2.8 + q11 * 0.85) * 0.38 * q22;",
    "    p.x += shear;",
    "    p.y += cos(p.x * 2.2 - q11 * 0.65) * 0.24 * q22;",
    "    // Act 2 (q23): Complex Log-Polar Droste Escher Spiral (w = log(z) rotated by Escher conformal twist!)",
    "    float rLog = log(length(p0) + 0.06);",
    "    float angL = atan2(p0.y, p0.x);",
    "    // Twist angle arctan(1 / (2*pi/3)) keeps isometric tiles seamless around the 2*pi branch cut!",
    "    float2 pDroste = float2(rLog * 1.45 + angL * 0.9549 - q11 * 0.35, angL * 1.9098 - rLog * 0.72 + q11 * 0.18);",
    "    float2 q = lerp(p * (2.6 + 0.45 * sin(q12 * 0.09817)) + float2(q11 * 0.16, -q11 * 0.10), pDroste, q23);",
    "    // Exact 3-Axis Isometric Rhombille Cube Tiling Evaluation (pure analytical, razor-sharp at every zoom!)",
    "    // Project q onto hexagonal/isometric grid via (u, v) = (x / sqrt(3) + y/3, -x / sqrt(3) + y/3) -> cube coords!",
    "    float2 e0 = float2(0.8660254,  0.5);",
    "    float2 e1 = float2(-0.8660254, 0.5);",
    "    float gx = dot(q, e0); float gy = dot(q, e1); float gz = -gx - gy;",
    "    float rx = floor(gx + 0.5); float ry = floor(gy + 0.5); float rz = floor(gz + 0.5);",
    "    float dx = abs(rx - gx); float dy = abs(ry - gy); float dz = abs(rz - gz);",
    "    if (dx > dy && dx > dz) rx = -ry - rz;",
    "    else if (dy > dz) ry = -rx - rz;",
    "    else rz = -rx - ry;",
    "    float3 loc = float3(gx - rx, gy - ry, gz - rz);",
    "    // Inside each unit hexagon cell, the 3 rhombic cube faces are defined by which component is min/max!",
    "    // Bistable flip (q14 in [-1, 1]): smoothly flips loc -> -loc, popping every cube from convex <-> concave!",
    "    float3 locB = loc * q14;",
    "    // Determine exact rhomb face ID (0=Top, 1=Left, 2=Right) & exact edge distance to all 3 rhomb creases!",
    "    float dEdge1 = min(abs(loc.x - loc.y), min(abs(loc.y - loc.z), abs(loc.z - loc.x)));",
    "    float dOuter = 0.5 - max(abs(loc.x), max(abs(loc.y), abs(loc.z)));",
    "    float edgeDist = min(dEdge1 * 0.866, dOuter);",
    "    float isTop   = step(locB.x, locB.z) * step(locB.y, locB.z);",
    "    float isLeft  = (1.0 - isTop) * step(locB.y, locB.x);",
    "    float isRight = saturate(1.0 - isTop - isLeft);",
    "    // Smooth face transitions during the 150ms bistable depth flip so there is zero harsh pop!",
    "    float fGrad = 0.5 + 0.5 * clamp((locB.z - 0.5 * (locB.x + locB.y)) * 3.5, -1.0, 1.0);",
    "    // Checker parity across cells for subtle architectural depth rhythm",
    "    float parity = frac((rx - ry) * 0.5);",
    "    // Cohesive Nocturnal Jewel Face Shading (Midnight Amethyst / Dark Wine-Magenta / Viridian-Emerald / Glacier-Cyan!)",
    "    //   Top Face (Kick-driven): deep midnight-plum -> smoldering dark wine-magenta on kicks!",
    "    float3 colTop   = lerp(float3(0.068, 0.022, 0.135), float3(0.36, 0.042, 0.26), saturate(0.20 * q1 + 0.85 * q5));",
    "    //   Left Face (Snare/Mid-driven): deep abyssal teal-slate -> bioluminescent viridian-emerald on snares/mids!",
    "    float3 colLeft  = lerp(float3(0.018, 0.062, 0.078), float3(0.028, 0.25, 0.155), saturate(0.28 * q2 + 0.82 * q6));",
    "    //   Right Face (Shadow / High-Mid): deep obsidian violet-indigo (creates strong 3D Necker depth illusion!)",
    "    float3 colRight = lerp(float3(0.014, 0.012, 0.036), float3(0.065, 0.028, 0.145), saturate(0.35 * q3));",
    "    float3 faceCol = colTop * isTop + colLeft * isLeft + colRight * isRight;",
    "    // Subtle bevel lighting across each rhomb face + parity shading",
    "    faceCol *= (0.72 + 0.42 * fGrad) * (0.84 + 0.24 * parity);",
    "    // Razor-sharp isometric wireframe edges & corner vertices: pulse glacier-cyan strictly on HI-HATS (q7)!",
    "    float wire = exp(-pow(edgeDist * 48.0, 2.0));",
    "    float vtx  = exp(-dot(loc.xy, loc.xy) * 140.0);",
    "    float3 wireCol = lerp(float3(0.14, 0.08, 0.34), float3(0.12, 0.78, 0.88), saturate(0.25 + 0.85 * q7));",
    "    float3 col = faceCol + wireCol * wire * (0.28 + 0.95 * q7 + 0.25 * q4);",
    "    col += float3(0.16, 0.86, 0.92) * vtx * (0.18 + 0.85 * q7);",
    "    // Act 3 (q24): Dual-Scale Counter-Rotating Mach Fold Interference Lattice (ghostly second isometric web!)",
    "    if (q24 > 0.02) {",
    "        float aM = -rotA * 2.2 + 0.5236;",
    "        float2 q2m = float2(p0.x * cos(aM) - p0.y * sin(aM), p0.x * sin(aM) + p0.y * cos(aM)) * 4.5 - float2(q11 * 0.24, 0.0);",
    "        float m0 = abs(frac(dot(q2m, e0)) - 0.5);",
    "        float m1 = abs(frac(dot(q2m, e1)) - 0.5);",
    "        float m2 = abs(frac(-dot(q2m, e0) - dot(q2m, e1)) - 0.5);",
    "        float mLine = exp(-pow(min(m0, min(m1, m2)) * 36.0, 2.0));",
    "        col += lerp(float3(0.05, 0.52, 0.32), float3(0.54, 0.08, 0.42), 0.5 + 0.5 * q14) * mLine * q24 * (0.42 + 0.45 * q6);",
    "    }",
    "    // Composite floating Orthographic 4D Necker Hypercube wireframe from warp!",
    "    float3 tess = GetPixel(uv);",
    "    float3 tessGlow = GetBlur1(uv);",
    "    col += tess * (1.15 + 0.35 * q7) + tessGlow * (0.38 + 0.28 * q5);",
    "    // Restrained dark amethyst wash on bar-8 depth flips (0.0 in silence) + moody vignette",
    "    col += float3(0.032, 0.010, 0.056) * q15;",
    "    float vig = 1.0 - 0.38 * dot(uv - 0.5, uv - 0.5);",
    "    ret = 1.0 - exp(-max(float3(0.0, 0.0, 0.0), col * vig) * 1.28);",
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
