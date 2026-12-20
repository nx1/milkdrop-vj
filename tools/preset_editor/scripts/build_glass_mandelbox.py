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

parser = argparse.ArgumentParser(description="Generate nx1_glass_mandelbox_v0.milk (Domain VI, Idea 16 — Glass-Volumetric Mandelbox Internal Anatomy).")
default_dir = os.environ.get("GLASSBOX_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("GLASSBOX_OUT_NAME", "nx1_glass_mandelbox_v0.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename")
args = parser.parse_args()

# Pure analytical comp volumetric raymarcher (PSVERSION_WARP=0, zero 8-bit feedback artifacts!)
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
# Idea 16: Glass-Volumetric Mandelbox Internal Anatomy (Pure comp Volumetric Raymarcher)
#   - Rays march THROUGH 42 adaptive steps of a 3D Mandelbox without stopping at the outer wall,
#     accumulating Beer-Lambert internal light absorption, refractive glass ray-bending on kicks,
#     and multi-layered translucent glass membranes revealing nested hidden anatomy!
#   - 128-Beat (~60 s) 4-Act Anatomical Tour:
#       Act 0 (0..32):   Outer Atrium Glass Monolith (s = -1.92, looking through translucent walls into vaults)
#       Act 1 (32..64):  MRI Cross-Section Slice (near-clip slice plane sweeps inward, carving open glowing cores!)
#       Act 2 (64..96):  Rotated Octagonal Glass Cathedral (s = -2.25 + 45 deg internal fold twist!)
#       Act 3 (96..128): Deep Interior Dive -> Crystalline Glass Chambers -> Smooth Pullback to Beat 0!
#   - Instrument Layers (Cohesive Nocturnal Purple / Viridian-Green / Glacier-Cyan / Dark Wine-Magenta):
#       * Low / Kicks (q1, q5):   Refractive ray-bending "glass breathing" + deep wine-magenta inner core veins!
#       * Mid / Snares (q2, q6):  Beer-Lambert absorption color shift (abyssal teal <-> amethyst) + viridian fold ribs!
#       * High / Hi-Hats (q4, q7): Razor-sharp glacier-cyan specular glints on grazing internal glass membranes!
#
# q-register map:
#   q1..q4     : Calibrated 4-band FFT (Low, Low-Mid, High-Mid, Treble)
#   q5, q6, q7 : Instrument transient envelopes (kick_env, snare_env, hat_env)
#   q8         : box_scale (Mandelbox scale s morphing smoothly across acts)
#   q9         : min_r2    (Mandelbox sphere-fold minRadius^2 breathing subtly with Low + acts)
#   q10        : fold_rot  (internal fold-plane twist angle — 0 in Act 0/1, rotated octagonal cathedral in Act 2!)
#   q11        : t_elap    (wall-clock seconds)
#   q12        : beat128   (128-beat macro-cycle clock 0..128)
#   q13        : slice_z   (Act 1 anatomical MRI near-clip depth offset!)
#   q14        : refr_amt  (Low/kick-driven volumetric optical refraction bend strength!)
#   q15        : wash_env  (restrained dark atmospheric wash on bar-16, 0 in silence)
#   q16..q18   : 3D Camera Position (ro.x, ro.y, ro.z)
#   q19..q21   : 3D Camera Forward Target (ta.x, ta.y, ta.z)
#   q22        : abs_tint  (Mid-driven Beer-Lambert internal absorption color blend 0..1)
#   q23        : slice_glow (glow strength of the active MRI cross-section cut plane in Act 1!)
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
    "has_t = 0; prev_t = 0; t_elap = 0;",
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
    # 3. Dedicated Instrument Transient Envelopes + 128-Beat Anatomical Clock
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
    # 4. 128-BEAT 4-ACT ANATOMICAL METAMORPHOSIS (smooth raised-cosine transitions at beats 32, 64, 96!):
    #    Act 0 (0..32):   Outer Atrium Glass Monolith (s = -1.95, camera orbits at R=5.6)
    #    Act 1 (32..64):  w_slice (MRI Anatomical Cross-Section Slice sweeps inward through glowing chambers!)
    #    Act 2 (64..96):  w_cath  (Rotated Octagonal Glass Cathedral: s = -2.28 + 38 deg internal fold twist!)
    #    Act 3 (96..128): w_dive  (Deep Interior Chamber Dive: camera glides inside R=2.6 amidst glowing crystal vaults!)
    "s1a = max(0.0, min(1.0, (beat128 - 30.0) / 4.0)); s1b = max(0.0, min(1.0, (66.0 - beat128) / 4.0));",
    "w_slice = s1a * s1b; w_slice = w_slice * w_slice * (3.0 - 2.0 * w_slice);",
    "s2a = max(0.0, min(1.0, (beat128 - 62.0) / 4.0)); s2b = max(0.0, min(1.0, (98.0 - beat128) / 4.0));",
    "w_cath = s2a * s2b; w_cath = w_cath * w_cath * (3.0 - 2.0 * w_cath);",
    "s3a = max(0.0, min(1.0, (beat128 - 94.0) / 4.0)); s3b = max(0.0, min(1.0, (127.5 - beat128) / 4.0));",
    "w_dive = s3a * s3b; w_dive = w_dive * w_dive * (3.0 - 2.0 * w_dive);",
    # Mandelbox architectural anatomy parameters — ALL negative-scale hollow crystal regimes (NEVER crosses s=0!):
    #   Act 0: s = -2.42 (crisp nested hollow glass atrium)
    #   Act 1: s = -2.28 + MRI anatomical slice plane carving open internal rooms!
    #   Act 2: s = -2.68 + 38 deg internal fold-axis twist (octagonal gothic glass cathedral!)
    #   Act 3: s = -2.96, minR2 = 0.44 (delicate skeletal hollow crystal-filigree chandelier!)
    "box_scale = -2.42 + 0.14 * w_slice - 0.26 * w_cath - 0.54 * w_dive - 0.08 * sm0;",
    "min_r2 = 0.28 + 0.12 * w_slice + 0.08 * w_cath + 0.16 * w_dive - 0.06 * kick_env;",
    "fold_rot = 0.58 * w_cath - 0.45 * w_dive + 0.08 * sin(t_elap * 0.22);",
    # Anatomical MRI near-clip depth plane (in Act 1, sweeps cleanly through the hollow interior!)
    "slice_wave = 0.5 - 0.5 * cos(max(0.0, min(1.0, (beat128 - 32.0) / 32.0)) * 6.2831853);",
    "slice_z = 0.10 + w_slice * (1.85 + 2.45 * slice_wave);",
    "q8 = box_scale; q9 = max(0.14, min(0.65, min_r2)); q10 = fold_rot;",
    "q11 = t_elap; q12 = beat128; q13 = slice_z; q23 = w_slice;",
    # Low drives optical glass refractive breathing; Mid drives Beer-Lambert absorption tint!
    "q14 = 0.025 + 0.055 * sm0 + 0.068 * kick_env;",
    "abs_tgt = if(is_active, max(0.0, min(1.0, 0.5 + 0.5 * (sm1 + sm2 - sm0))), 0.5 + 0.5 * sin(beat128 * 0.04909));",
    "abs_sm = abs_sm + (abs_tgt - abs_sm) * min(1.0, dt * 2.5);",
    "q22 = abs_sm;",
    # 5. Smooth 3D Orbital Camera Choreography (stays cleanly outside solid walls in ALL 4 Acts!)
    "cam_ang = t_elap * 0.16 + 0.45 * sin(beat128 * 0.04909);",
    "cam_el  = 0.42 * sin(t_elap * 0.12 + 0.7) + 0.26 * w_cath;",
    "cam_rad = 5.5 - 0.85 * w_slice - 0.70 * w_cath - 0.55 * w_dive;",
    "q16 = cam_rad * cos(cam_ang) * cos(cam_el);",
    "q17 = cam_rad * sin(cam_el);",
    "q18 = cam_rad * sin(cam_ang) * cos(cam_el);",
    "q19 = 0.25 * sin(t_elap * 0.19) * w_dive;",
    "q20 = 0.20 * cos(t_elap * 0.17) * w_dive;",
    "q21 = 0.25 * cos(t_elap * 0.21) * w_dive;",
]

# ---------------------------------------------------------------------------
# comp: PURE VOLUMETRIC GLASS MANDELBOX INTERNAL ANATOMY RAYMARCHER!
#   42 adaptive transparent steps through a 6-iteration Mandelbox DE with:
#   - Beer-Lambert spectral absorption (abyssal teal <-> deep amethyst <-> dark viridian)
#   - Low/Kick optical glass refractive ray-bending + wine-magenta inner core veins
#   - Mid/Snare bioluminescent viridian-emerald box-fold architectural ribs
#   - Hi-Hat/Treble razor-sharp glacier-cyan grazing glass membrane glints
#   - Act 1 MRI cross-section glowing slice plane revealing internal cavities!
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 scr = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    // 1. Orthonormal 3D Camera Basis (ro = q16..18, target = q19..21)",
    "    float3 ro = float3(q16, q17, q18);",
    "    float3 ta = float3(q19, q20, q21);",
    "    float3 fwd = normalize(ta - ro);",
    "    float3 rgt = normalize(cross(float3(0.0, 1.0, 0.0), fwd));",
    "    float3 upv = cross(fwd, rgt);",
    "    float3 rd = normalize(fwd * 1.45 + rgt * scr.x + upv * scr.y);",
    "    // Precompute internal fold-plane rotation (Act 2 octagonal glass cathedral twist!)",
    "    float cf = cos(q10); float sf = sin(q10);",
    "    float bScale = q8;",
    "    float minR2 = q9;",
    "    // 2. Analytical Bounding Sphere Jump (R=4.2): skips empty outer void in 0 steps for blazing fast GPU time!",
    "    float bHit = dot(ro, rd);",
    "    float cHit = dot(ro, ro) - 17.64;",
    "    float hDisc = bHit * bHit - cHit;",
    "    float3 T = float3(1.0, 1.0, 1.0);",
    "    float3 accum = float3(0.0, 0.0, 0.0);",
    "    if (hDisc > 0.0) {",
    "        float sqH = sqrt(hDisc);",
    "        float t = max(q13, -bHit - sqH);",
    "        float tMax = -bHit + sqH;",
    "        // Mid-driven Beer-Lambert optical absorption (dark smoked teal <-> deep midnight amethyst)",
    "        float3 absSigma = lerp(float3(0.58, 0.18, 0.22), float3(0.28, 0.52, 0.18), q22);",
    "        float3 glassCol = lerp(float3(0.025, 0.22, 0.28), float3(0.16, 0.04, 0.32), q22);",
    "        float3 kickCoreCol = float3(0.72, 0.05, 0.44);",  # Deep wine-magenta inner chambers on kicks!
    "        float3 foldRibCol  = float3(0.04, 0.62, 0.34);",  # Bioluminescent viridian-emerald fold ribs on snares!
    "        float3 glintCol    = float3(0.12, 0.80, 0.92);",  # Crisp glacier-cyan grazing glass glints on hi-hats!
    "        [loop]",
    "        for (int st = 0; st < 34; st++) {",
    "            if (t > tMax) break;",
    "            float3 pos = ro + rd * t;",
    "            // 6-Iteration 3D Mandelbox DE + Dual Orbit Traps (box-fold ribs & inner cavities!)",
    "            float3 z = pos;",
    "            float dr = 1.0;",
    "            float trapCore = 100.0;",
    "            float trapFold = 0.0;",
    "            [unroll]",
    "            for (int it = 0; it < 6; it++) {",
    "                float3 zPre = z;",
    "                z = clamp(z, -1.0, 1.0) * 2.0 - z;",
    "                trapFold += length(z - zPre) * 0.16;",
    "                float nx = z.x * cf - z.z * sf; float nz = z.x * sf + z.z * cf;",
    "                z.x = nx; z.z = nz;",
    "                float r2 = dot(z, z);",
    "                trapCore = min(trapCore, r2);",
    "                if (r2 < minR2) {",
    "                    float m = 1.0 / minR2;",
    "                    z *= m; dr *= m;",
    "                } else if (r2 < 1.0) {",
    "                    float m = 1.0 / r2;",
    "                    z *= m; dr *= m;",
    "                }",
    "                z = z * bScale + pos;",
    "                dr = dr * abs(bScale) + 1.0;",
    "            }",
    "            float de = (length(z) - 0.10) / abs(dr);",
    "            float ad = abs(de);",
    "            // RAZOR-SHARP TRANSPARENT GLASS MEMBRANES (ZERO milky fog emission — crystal-clear hollow interiors!)",
    "            float shell = exp(-ad * 145.0);",
    "            float halo  = exp(-ad * 34.0) * 0.18;",
    "            float depthFade = exp(-max(0.0, t - 1.5) * 0.16);",
    "            // Optical Glass Refractive Ray-Bending on Low/Kicks when crossing thin glass panes!",
    "            if (ad < 0.055) {",
    "                float3 bend = sin(pos * 2.6 + float3(0.0, 2.1, 4.2));",
    "                rd = normalize(rd + bend * (q14 * shell * 0.24));",
    "            }",
    "            // Act 1 MRI Cross-Section Cut Glow right on the near slice plane!",
    "            float sliceRim = (st < 2) ? (q23 * exp(-ad * 24.0) * 0.55) : 0.0;",
    "            float coreMask  = exp(-trapCore * 4.2);",
    "            float ribMask   = smoothstep(0.75, 2.45, trapFold);",
    "            float glintMask = exp(-ad * 260.0) * (0.25 + 0.75 * ribMask);",
    "            // Restrained dark smoked-glass radiance (stacks 4-8 translucent internal walls without ever blowing white!)",
    "            float3 layer = glassCol * (shell * 0.42 + halo * 0.30);",
    "            layer += kickCoreCol * coreMask * (shell * 0.55 + halo * 0.22) * (0.35 + 0.85 * q5 + 0.25 * q1);",
    "            layer += foldRibCol  * ribMask  * shell * (0.25 + 0.78 * q6 + 0.22 * q2);",
    "            layer += glintCol    * glintMask * (0.20 + 0.95 * q7 + 0.25 * q4);",
    "            layer += float3(0.14, 0.72, 0.82) * sliceRim;",
    "            accum += T * layer * depthFade * 0.40;",
    "            // Beer-Lambert optical attenuation through glass membranes & deep interior medium",
    "            T *= exp(-absSigma * (shell * 0.42 + halo * 0.45));",
    "            if (dot(T, float3(0.33, 0.33, 0.33)) < 0.05) break;",
    "            // Adaptive transparent step: leaps across hollow chambers, glides cleanly THROUGH razor-thin glass walls!",
    "            t += max(0.036, ad * 0.62);",
    "        }",
    "    }",
    "    // 3. Pure #000000 void outside glass + restrained bar-16 atmospheric wash (0.0 in silence)",
    "    float3 washCol = lerp(float3(0.008, 0.036, 0.048), float3(0.032, 0.010, 0.056), q22);",
    "    float3 col = accum + T * washCol * q15 * (1.0 - smoothstep(0.25, 1.55, length(scr)));",
    "    col = max(float3(0.0, 0.0, 0.0), col - (1.8 / 255.0));",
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
parts.extend(emit_block("comp_", comp, backtick=True))

out_dir = pathlib.Path(args.out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / args.out_name
out_path.write_text("\n".join(parts) + "\n", encoding="utf-8")
print(f"Wrote {out_path} ({len(parts)} lines)")
