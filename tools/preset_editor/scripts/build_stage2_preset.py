import argparse
import os
import pathlib

parser = argparse.ArgumentParser(description="Generate the Stage 2 4-band frequency percentile preset.")
default_dir = os.environ.get("STAGE2_PRESET_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("STAGE2_PRESET_NAME", "nx1_freq_percentile_32bpm.milk")
parser.add_argument("--out-dir", type=str, default=default_dir, help="Output directory (default: tools/preset_editor/wip)")
parser.add_argument("--out-name", type=str, default=default_name, help="Output filename (default: nx1_freq_percentile_32bpm.milk)")
parser.add_argument(
    "--ties",
    choices=["mid", "strict"],
    default="mid",
    help="Tie handling within +/-2%%: 'mid' (default, ties=+0.5 -> steady tone 50%% green) or 'strict' (ties=0.0 -> steady tone 0%% blue).",
)
args = parser.parse_args()

# Measured Stage 0 512-bin RMS at amp=1.0 (from 01_milkdrop_engine_anatomy_projectm_418.md)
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
    "bAdditiveWaves=0",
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
    "sx=1.00000",
    "sy=1.00000",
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

# Wave 0: Left-channel stereo ribbon (UPPER, v = 0.820 +/- 0.025, vivid CYAN)
# Uses Trap #13 exact rule: x = 0.5 + (u - 0.5) / q30; y = 0.5 - (v - 0.5) / q31;
wave0_cfg = [
    "wavecode_0_enabled=1",
    "wavecode_0_samples=256",
    "wavecode_0_sep=0",
    "wavecode_0_bSpectrum=0",
    "wavecode_0_bUseDots=0",
    "wavecode_0_bDrawThick=1",
    "wavecode_0_bAdditive=0",
    "wavecode_0_scaling=1.00000",
    "wavecode_0_smoothing=0.00000",
    "wavecode_0_r=0.080",
    "wavecode_0_g=0.880",
    "wavecode_0_b=1.000",
    "wavecode_0_a=0.850",
]
wave0_pts = [
    "u = 0.18 + sample * 0.64;",
    "env = sin(sample * 3.14159265);",
    "v_sig = max(-0.025, min(0.025, value1 * 0.055 * env));",
    "v = 0.820 + v_sig;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "r = 0.06;",
    "g = 0.88;",
    "b = 1.00;",
    "a = min(1.0, max(0.0, (0.28 + 0.68 * q12) * env * q10));",
]

# Wave 1: Right-channel stereo ribbon (LOWER, v = 0.895 +/- 0.025, vivid CORAL, zero vertical overlap with L)
wave1_cfg = [
    "wavecode_1_enabled=1",
    "wavecode_1_samples=256",
    "wavecode_1_sep=0",
    "wavecode_1_bSpectrum=0",
    "wavecode_1_bUseDots=0",
    "wavecode_1_bDrawThick=1",
    "wavecode_1_bAdditive=0",
    "wavecode_1_scaling=1.00000",
    "wavecode_1_smoothing=0.00000",
    "wavecode_1_r=1.000",
    "wavecode_1_g=0.340",
    "wavecode_1_b=0.440",
    "wavecode_1_a=0.850",
]
wave1_pts = [
    "u = 0.18 + sample * 0.64;",
    "env = sin(sample * 3.14159265);",
    "v_sig = max(-0.025, min(0.025, value2 * 0.055 * env));",
    "v = 0.895 + v_sig;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "r = 1.00;",
    "g = 0.34;",
    "b = 0.44;",
    "a = min(1.0, max(0.0, (0.28 + 0.68 * q12) * env * q10));",
]

# Wave 2: Invisible (a=0) Time-Domain RMS silence-gate sensor (bSpectrum=0, flat 0 dB frequency response)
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
wave2_pf = [
    "reg00 = 0;",
    "reg01 = 0;",
    "reg02 = 0;",
]
wave2_pts = [
    "reg00 = reg00 + 0.5 * (value1 * value1 + value2 * value2);",
    "diff = value1 - value2;",
    "reg02 = reg02 + 0.5 * diff * diff;",
    "reg01 = reg01 + 1;",
    "x = 0.5; y = 0.5; a = 0;",
]

# Wave 3: Invisible (a=0) Tilt-Compensated Raw FFT 4-Band Sensor (bSpectrum=1, samples=512)
# Total band RMS (not divided by bin count) so a 0 dBFS tone in any band gives matched ~3.50 RMS.
# 0-based band index:
#   Band 0 (Low)     : bins  1..8   (~50-400 Hz @ 48 kHz)
#   Band 1 (Low-Mid) : bins  9..24  (~400-1150 Hz)
#   Band 2 (High-Mid): bins 25..85  (~1150-4000 Hz)
#   Band 3 (Treble)  : bins 86..340 (~4000-16000 Hz)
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
wave3_pf = [
    "reg04 = 0;",
    "reg05 = 0;",
    "reg06 = 0;",
    "reg07 = 0;",
]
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
    "has_t = 0; prev_t = 0;",
    "ring_cap = 42;",
    "slot_dt = 1.875 / 38.0;",
    "head = 0; pushed = 0;",
    "acc_dt = 0; acc_n = 0;",
    "acc0 = 0; acc1 = 0; acc2 = 0; acc3 = 0;",
    "pk0 = 0; pk1 = 0; pk2 = 0; pk3 = 0;",
    "i = 0; loop(512, gmegabuf(2000 + i) = 0; i = i + 1;);",
    "i = 0; loop(200, gmegabuf(i) = 0; i = i + 1;);",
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
    # 1. Wall-clock dt
    "dt = if(has_t, max(0.0, min(0.10, time - prev_t)), 0.0);",
    "prev_t = time; has_t = 1;",
    "q30 = aspectx; q31 = aspecty;",
    # 2. Time-domain RMS silence gate (-77.2 dBFS flat across all frequencies) & normalized stereo_ratio
    #    Normalized so identical mono = 0.0 and orthogonal L!=R stereo = 1.0
    "time_rms = sqrt(reg00 / max(1, reg01));",
    "stereo_rms = sqrt(reg02 / max(1, reg01));",
    "is_active = above(time_rms, 0.00005);",
    "q10 = is_active;",
    "q12 = min(1.0, time_rms * 3.2);",
    "q13 = min(1.0, stereo_rms / max(0.00001, time_rms));",
    # 3. Tilt-compensated total band RMS (matched ~3.50 for 0 dBFS tones in every band)
    "e0 = sqrt(reg04);",
    "e1 = sqrt(reg05);",
    "e2 = sqrt(reg06);",
    "e3 = sqrt(reg07);",
    # 4. Accumulate active frames into 49.34 ms mean slots; silent frames stay out of the window
    "acc0 = if(is_active, acc0 + e0, 0);",
    "acc1 = if(is_active, acc1 + e1, 0);",
    "acc2 = if(is_active, acc2 + e2, 0);",
    "acc3 = if(is_active, acc3 + e3, 0);",
    "acc_n = if(is_active, acc_n + 1, 0);",
    "acc_dt = if(is_active, acc_dt + dt, 0);",
    "do_push = band(is_active, band(above(acc_dt, slot_dt), above(acc_n, 0)));",
    "inv_n = 1.0 / max(1, acc_n);",
    "s_off = head * 4;",
    "gmegabuf(s_off + 0) = if(do_push, acc0 * inv_n, gmegabuf(s_off + 0));",
    "gmegabuf(s_off + 1) = if(do_push, acc1 * inv_n, gmegabuf(s_off + 1));",
    "gmegabuf(s_off + 2) = if(do_push, acc2 * inv_n, gmegabuf(s_off + 2));",
    "gmegabuf(s_off + 3) = if(do_push, acc3 * inv_n, gmegabuf(s_off + 3));",
    "head = if(do_push, (head + 1) % ring_cap, head);",
    "pushed = if(do_push, min(ring_cap, pushed + 1), pushed);",
    "acc0 = if(do_push, 0, acc0);",
    "acc1 = if(do_push, 0, acc1);",
    "acc2 = if(do_push, 0, acc2);",
    "acc3 = if(do_push, 0, acc3);",
    "acc_n = if(do_push, 0, acc_n);",
    "acc_dt = if(do_push, min(slot_dt * 0.5, acc_dt - slot_dt), acc_dt);",
    # 5. Current 100 ms mean (strictly lags 0..1 blended with live partial bucket)
    "s0_idx = ((head - 1 + ring_cap) % ring_cap) * 4;",
    "s1_idx = ((head - 2 + ring_cap) % ring_cap) * 4;",
    "live_w = min(0.5, 0.5 * (acc_dt / slot_dt)) * above(acc_n, 0);",
    "l0 = acc0 / max(1, acc_n); l1 = acc1 / max(1, acc_n); l2 = acc2 / max(1, acc_n); l3 = acc3 / max(1, acc_n);",
    "cur0 = live_w * l0 + 0.5 * gmegabuf(s0_idx + 0) + (0.5 - live_w) * gmegabuf(s1_idx + 0);",
    "cur1 = live_w * l1 + 0.5 * gmegabuf(s0_idx + 1) + (0.5 - live_w) * gmegabuf(s1_idx + 1);",
    "cur2 = live_w * l2 + 0.5 * gmegabuf(s0_idx + 2) + (0.5 - live_w) * gmegabuf(s1_idx + 2);",
    "cur3 = live_w * l3 + 0.5 * gmegabuf(s0_idx + 3) + (0.5 - live_w) * gmegabuf(s1_idx + 3);",
    # 6. Per-band energy floor (absolute floor 0.00025 + adjacent-band Hann spillover rejection)
    #    Blocks FFT sidelobe leakage on pure tones/AM/stereo while keeping all 4 bands live on -70 dBFS noise & music.
    "e_max = max(max(cur0, cur1), max(cur2, cur3));",
    "fl0 = max(0.00025, max(0.05 * cur1, 0.005 * e_max));",
    "fl1 = max(0.00025, max(max(0.02 * cur0, 0.05 * cur2), 0.005 * e_max));",
    "fl2 = max(0.00025, max(max(0.06 * cur1, 0.05 * cur3), 0.005 * e_max));",
    "fl3 = max(0.00025, max(0.05 * cur2, 0.0005 * e_max));",
    "n_hist = max(0, min(38, pushed - 3));",
    "ready = band(is_active, above(n_hist, 18));",
    "br0 = band(ready, above(cur0, fl0));",
    "br1 = band(ready, above(cur1, fl1));",
    "br2 = band(ready, above(cur2, fl2));",
    "br3 = band(ready, above(cur3, fl3));",
    "q9 = ready;",
    "q11 = min(1.0, n_hist / 38.0);",
    "q14 = br0; q15 = br1; q16 = br2; q17 = br3;",
    # 7. Percentile with 2% tie tolerance (strictly excluding lags 0..1):
    #    mid:    h < 0.98*cur -> +1.0;  0.98*cur <= h <= 1.02*cur -> +0.5;  h > 1.02*cur -> +0.0
    #    strict: h < 0.98*cur -> +1.0;  h >= 0.98*cur -> +0.0 (ties score 0 -> steady tone reads 0% blue)
    "lo0 = cur0 * 0.98; hi0 = cur0 * 1.02;",
    "lo1 = cur1 * 0.98; hi1 = cur1 * 1.02;",
    "lo2 = cur2 * 0.98; hi2 = cur2 * 1.02;",
    "lo3 = cur3 * 0.98; hi3 = cur3 * 1.02;",
    "c0 = 0; c1 = 0; c2 = 0; c3 = 0;",
    "k = 0;",
    (
        "loop(n_hist, "
        "ia = ((head - 3 - k + ring_cap * 2) % ring_cap) * 4; "
        "ib = ((head - 4 - k + ring_cap * 2) % ring_cap) * 4; "
        "h0 = 0.5 * (gmegabuf(ia + 0) + gmegabuf(ib + 0)); "
        "h1 = 0.5 * (gmegabuf(ia + 1) + gmegabuf(ib + 1)); "
        "h2 = 0.5 * (gmegabuf(ia + 2) + gmegabuf(ib + 2)); "
        "h3 = 0.5 * (gmegabuf(ia + 3) + gmegabuf(ib + 3)); "
        + (
            "c0 = c0 + below(h0, lo0); "
            "c1 = c1 + below(h1, lo1); "
            "c2 = c2 + below(h2, lo2); "
            "c3 = c3 + below(h3, lo3); "
            if args.ties == "strict"
            else
            "c0 = c0 + 0.5 * (below(h0, lo0) + bnot(above(h0, hi0))); "
            "c1 = c1 + 0.5 * (below(h1, lo1) + bnot(above(h1, hi1))); "
            "c2 = c2 + 0.5 * (below(h2, lo2) + bnot(above(h2, hi2))); "
            "c3 = c3 + 0.5 * (below(h3, lo3) + bnot(above(h3, hi3))); "
        )
        + "k = k + 1;);"
    ),
    "inv_h = 1.0 / max(1, n_hist);",
    "p0 = if(br0, c0 * inv_h, 0.0);",
    "p1 = if(br1, c1 * inv_h, 0.0);",
    "p2 = if(br2, c2 * inv_h, 0.0);",
    "p3 = if(br3, c3 * inv_h, 0.0);",
    "q1 = p0; q2 = p1; q3 = p2; q4 = p3;",
    # 8. Peak-hold markers: decay 28%/s (3.57 s full-scale 100%->0%), cleared immediately when band is idle
    "pk_drop = dt * 0.28;",
    "pk0 = if(br0, max(p0, pk0 - pk_drop), 0.0);",
    "pk1 = if(br1, max(p1, pk1 - pk_drop), 0.0);",
    "pk2 = if(br2, max(p2, pk2 - pk_drop), 0.0);",
    "pk3 = if(br3, max(p3, pk3 - pk_drop), 0.0);",
    "q5 = pk0; q6 = pk1; q7 = pk2; q8 = pk3;",
]

# Warp shader: fast decay with exact zero floor so the split stereo ribbons stay crisp with zero haze
warp = [
    "shader_body",
    "{",
    "    ret = max(float3(0.0, 0.0, 0.0), GetPixel(uv) * 0.65 - (3.0 / 255.0));",
    "}",
]

# Comp shader: 4 percentile monoliths + distinct upper-cyan (L) and lower-coral (R) stereo ribbons
comp = [
    "shader_body",
    "{",
    "    float3 col = float3(0.0, 0.0, 0.0);",
    "    // Split stereo ribbons from warp FBO, strictly masked to their lower zone (y in [0.78, 0.94])",
    "    float ribY = smoothstep(0.775, 0.788, uv.y) * (1.0 - smoothstep(0.928, 0.942, uv.y));",
    "    float ribX = 1.0 - smoothstep(0.325, 0.355, abs(uv.x - 0.5));",
    "    col += GetPixel(uv) * ribY * ribX;",
    "    // Four vertical percentile columns: Low (0.23), Low-Mid (0.41), High-Mid (0.59), Treble (0.77)",
    "    float yBot = 0.72;",
    "    float yTop = 0.12;",
    "    float barH = yBot - yTop;",
    "    float halfW = 0.056;",
    "    float normY = (yBot - uv.y) / barH;",
    "    float4 pVec  = float4(q1, q2, q3, q4);",
    "    float4 pkVec = float4(q5, q6, q7, q8);",
    "    float4 brVec = float4(q14, q15, q16, q17);",
    "    float4 cxVec = float4(0.23, 0.41, 0.59, 0.77);",
    "    for (int i = 0; i < 4; i++)",
    "    {",
    "        float cx = (i == 0) ? cxVec.x : ((i == 1) ? cxVec.y : ((i == 2) ? cxVec.z : cxVec.w));",
    "        float p  = (i == 0) ? pVec.x  : ((i == 1) ? pVec.y  : ((i == 2) ? pVec.z  : pVec.w));",
    "        float pk = (i == 0) ? pkVec.x : ((i == 1) ? pkVec.y : ((i == 2) ? pkVec.z : pkVec.w));",
    "        float br = (i == 0) ? brVec.x : ((i == 1) ? brVec.y : ((i == 2) ? brVec.z : brVec.w));",
    "        float dx = abs(uv.x - cx);",
    "        if (dx < halfW + 0.055 && normY > -0.06 && normY < 1.08)",
    "        {",
    "            float3 cBlue  = lerp(float3(0.08, 0.38, 1.00), float3(0.12, 0.74, 1.00), saturate(p * 4.0));",
    "            float3 cGreen = lerp(float3(0.05, 0.85, 0.42), float3(0.32, 0.98, 0.34), saturate((p - 0.25) * 2.0));",
    "            float3 cRed   = lerp(float3(1.00, 0.56, 0.08), float3(1.00, 0.14, 0.18), saturate((p - 0.75) * 4.0));",
    "            float wG = smoothstep(0.23, 0.27, p);",
    "            float wR = smoothstep(0.73, 0.77, p);",
    "            float3 activeCol = lerp(lerp(cBlue, cGreen, wG), cRed, wR);",
    "            float3 idleCol = float3(0.08, 0.32, 0.92);",
    "            float3 bandCol = lerp(idleCol, activeCol, br);",
    "            float fillH = lerp(0.07, 0.04 + 0.96 * p, br);",
    "            float inX = 1.0 - smoothstep(halfW - 0.004, halfW + 0.002, dx);",
    "            float inY = smoothstep(-0.004, 0.004, normY) * (1.0 - smoothstep(fillH - 0.006, fillH + 0.006, normY));",
    "            float seg = 0.86 + 0.14 * smoothstep(-0.2, 0.2, sin(normY * 38.0 * 3.14159265));",
    "            float spine = 0.72 + 0.38 * (1.0 - smoothstep(0.0, halfW * 0.85, dx));",
    "            float topCap = exp(-pow((normY - fillH) * 42.0, 2.0)) * inX * (1.0 - smoothstep(0.0, 0.08, abs(normY - fillH)));",
    "            col += bandCol * (inX * inY * seg * spine * lerp(0.45, 0.95, br) + topCap * lerp(0.35, 0.85, br));",
    "            float glowX = 1.0 - smoothstep(halfW * 0.6, halfW + 0.052, dx);",
    "            float dyBar = max(0.0, max(-normY, normY - fillH));",
    "            float glowY = 1.0 - smoothstep(0.0, 0.065, dyBar);",
    "            float gEnv = glowX * glowX * glowY * glowY;",
    "            col += bandCol * gEnv * lerp(0.14, 0.34, br);",
    "            // Peak-hold marker line (only visible when active and floating > 3% above bar top; 28%/s decay = 3.57s full-scale)",
    "            float showPk = br * step(p + 0.03, pk);",
    "            float pkLine = (1.0 - smoothstep(0.0025, 0.0075, abs(normY - (0.04 + 0.96 * pk)))) * inX * showPk;",
    "            col += float3(0.55, 0.60, 0.68) * pkLine * 0.65;",
    "            // Reference ticks at 0%, 25%, 75%, 100%",
    "            float tickX = (1.0 - smoothstep(halfW - 0.003, halfW + 0.003, dx)) * smoothstep(halfW * 0.72, halfW * 0.85, dx);",
    "            float t0   = 1.0 - smoothstep(0.002, 0.006, abs(normY - 0.00));",
    "            float t25  = 1.0 - smoothstep(0.002, 0.006, abs(normY - 0.28));",
    "            float t75  = 1.0 - smoothstep(0.002, 0.006, abs(normY - 0.76));",
    "            float t100 = 1.0 - smoothstep(0.002, 0.006, abs(normY - 1.00));",
    "            col += float3(0.18, 0.28, 0.42) * tickX * (t0 + t100) * 0.65;",
    "            col += float3(0.12, 0.35, 0.25) * tickX * t25 * 0.55;",
    "            col += float3(0.45, 0.22, 0.12) * tickX * t75 * 0.55;",
    "        }",
    "    }",
    "    // Subtle warm-up fill bar at y=0.755 (only while audio is active and window < 100% full)",
    "    float warmVis = q10 * (1.0 - step(0.99, q11));",
    "    if (warmVis > 0.5 && abs(uv.y - 0.755) < 0.006 && abs(uv.x - 0.5) < 0.33)",
    "    {",
    "        float wx = (uv.x - 0.174) / 0.652;",
    "        float wy = 1.0 - smoothstep(0.0015, 0.0045, abs(uv.y - 0.755));",
    "        float filled = step(0.0, wx) * (1.0 - smoothstep(q11 - 0.004, q11 + 0.004, wx));",
    "        col += float3(0.10, 0.45, 0.95) * wy * filled * 0.55;",
    "    }",
    "    ret = 1.0 - exp(-col * 1.25);",
    "}",
]

parts = []
parts.extend(header)
parts.extend(wave0_cfg)
parts.extend(emit_block("wave_0_per_point", wave0_pts))
parts.extend(wave1_cfg)
parts.extend(emit_block("wave_1_per_point", wave1_pts))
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
print(f"Wrote {out_path} ({len(parts)} lines, ties={args.ties})")
