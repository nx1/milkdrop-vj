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

parser = argparse.ArgumentParser(description="Generate nx1_kuramoto_chimera_v0.milk (Domain III, Idea 8).")
default_dir = os.environ.get("KURAMOTO_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("KURAMOTO_OUT_NAME", "nx1_kuramoto_chimera_v0.milk")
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
#   400..655   : theta_i  (256 coupled Kuramoto-Sakaguchi oscillator phases)
#   700..955   : R_local_i (256 local spatial coherence order parameters in [0, 1])
#   1000..1255 : slip_i   (256 neighbor phase-slip magnitude |wrap(theta_{i+1}-theta_i)| / pi)
#   1300..1555 : cos(phi_i) precomputed ring geometry
#   1600..1855 : sin(phi_i) precomputed ring geometry
#   2000..2511 : Stage 0 measured FFT inverse-gain table (48 kHz)
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Wave 0: Twin Braided 3D Kuramoto-Sakaguchi Chimera Phase Ribbons (2 x 256 = 512 pts)
#   pts 0..255   : Primary phase-wave crest around the 3D tilting torus-ribbon
#   pts 256..511 : Conjugate inverted phase-wave ribbon (with a=0 jump break at 255/256)
#   Coherent locked arc (high R_local) glides in eerie cold dark-teal / arctic-cyan;
#   Incoherent chaotic arc (low R_local) boils in jagged smoldering crimson-oxblood!
# ---------------------------------------------------------------------------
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
    "wavecode_0_g=0.800",
    "wavecode_0_b=0.820",
    "wavecode_0_a=0.920",
]
wave0_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "is_b = above(idx, 255);",
    "k = idx - is_b * 256;",
    # Map k = 1..254 cleanly around the 256-oscillator ring (k=0 and k=255 are a=0 jump breaks)
    "oi = int((k / 254.0) * 255.0 + 0.5);",
    "oi = oi - int(oi / 256) * 256;",
    "th = gmegabuf(400 + oi);",
    "rloc = gmegabuf(700 + oi);",
    "slip = gmegabuf(1000 + oi);",
    "cphi = gmegabuf(1300 + oi); sphi = gmegabuf(1600 + oi);",
    "sgn = if(is_b, -1.0, 1.0);",
    # 3D phase-helix displacement: coherent arc forms a silky wave, chaotic arc erupts radially & vertically!
    "amp_r = (0.14 + 0.14 * (1.0 - rloc)) * (1.0 + 0.35 * q1 + 0.20 * q24);",
    "amp_z = (0.20 + 0.18 * (1.0 - rloc)) * (1.0 + 0.40 * q2);",
    "rad3 = 0.72 + sgn * amp_r * cos(th);",
    "x0 = rad3 * cphi; y0 = rad3 * sphi;",
    "z0 = sgn * amp_z * sin(th) + 0.08 * sin(2.0 * th) * (1.0 - rloc);",
    # 3D camera yaw (q17,q18) + 64-beat inclination pitch (q19,q20) -> perspective projection
    "x1 = x0 * q17 - y0 * q18; y1 = x0 * q18 + y0 * q17;",
    "y2 = y1 * q19 - z0 * q20; z2 = y1 * q20 + z0 * q19;",
    "sc = q16;",
    "persp = 3.2 / max(1.2, 3.2 - z2 * sc);",
    "sx_p = x1 * sc * persp; sy_p = y2 * sc * persp;",
    # Exact verified Trap #13 mapping (16:9, 4:3, 1:1)
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    # Chimera dual palette: coherent locked half = cold deep-teal/cyan; incoherent chaotic half = smoldering crimson-ember!
    "coh = max(0.0, min(1.0, (rloc - 0.30) / 0.50));",
    "depth = 0.44 + 0.56 * max(0.0, min(1.0, (z2 + 0.8) / 1.6));",
    "sp_g = max(0.0, min(1.0, (slip - 0.62) * 2.8)) * (0.25 + 0.75 * q4);",
    "cr = (0.90 * (1.0 - coh) + 0.04 * coh + 0.30 * sp_g) * depth;",
    "cg = (0.07 * (1.0 - coh) + 0.74 * coh + 0.16 * sp_g) * depth;",
    "cb = (0.09 * (1.0 - coh) + 0.84 * coh + 0.03 * sp_g) * depth;",
    "r = min(0.96, max(0.0, cr));",
    "g = min(0.96, max(0.0, cg));",
    "b = min(0.96, max(0.0, cb));",
    "vis = band(above(k, 0), below(k, 255));",
    "a = min(0.84, max(0.0, vis * (0.34 + 0.32 * coh + 0.22 * q2 + 0.24 * sp_g) * depth));",
]

# ---------------------------------------------------------------------------
# Wave 1: 256 Phase-Oscillator Vector Nodes + 256 Treble Phase-Slip Sparks (512 pts, dots)
#   0..255   : Glowing oscillator phase beads tracing the local coherence ring
#   256..511 : Crisp phase-slip sparks firing STRICTLY where |theta_{i+1} - theta_i| crosses pi!
# ---------------------------------------------------------------------------
wave1_cfg = [
    "wavecode_1_enabled=1",
    "wavecode_1_samples=512",
    "wavecode_1_sep=0",
    "wavecode_1_bSpectrum=0",
    "wavecode_1_bUseDots=1",
    "wavecode_1_bDrawThick=1",
    "wavecode_1_bAdditive=1",
    "wavecode_1_scaling=1.00000",
    "wavecode_1_smoothing=0.00000",
    "wavecode_1_r=0.900",
    "wavecode_1_g=0.400",
    "wavecode_1_b=0.300",
    "wavecode_1_a=0.900",
]
wave1_pts = [
    "idx = int(sample * 511.0 + 0.5);",
    "is_sp = above(idx, 255);",
    "oi = idx - is_sp * 256;",
    "th = gmegabuf(400 + oi);",
    "rloc = gmegabuf(700 + oi);",
    "slip = gmegabuf(1000 + oi);",
    "cphi = gmegabuf(1300 + oi); sphi = gmegabuf(1600 + oi);",
    # Oscillator bead sits on mid-ring; phase-slip spark erupts outward radially at slip seams!
    "sp_burst = (0.08 + 0.26 * q4) * sin(oi * 3.7 + q11 * 14.0);",
    "rad3 = if(is_sp, 0.72 + sp_burst, 0.72 + 0.08 * cos(th));",
    "x0 = rad3 * cphi; y0 = rad3 * sphi;",
    "z0 = if(is_sp, 0.24 * cos(oi * 2.3 + q11 * 12.0) * (0.4 + q4), 0.10 * sin(th));",
    "x1 = x0 * q17 - y0 * q18; y1 = x0 * q18 + y0 * q17;",
    "y2 = y1 * q19 - z0 * q20; z2 = y1 * q20 + z0 * q19;",
    "sc = q16;",
    "persp = 3.2 / max(1.2, 3.2 - z2 * sc);",
    "sx_p = x1 * sc * persp; sy_p = y2 * sc * persp;",
    "u = 0.5 + 0.5 * sx_p / max(0.25, q29);",
    "v = 0.5 - 0.5 * sy_p;",
    "x = 0.5 + (u - 0.5) / max(0.25, q30);",
    "y = 0.5 - (v - 0.5) / max(0.25, q31);",
    "coh = max(0.0, min(1.0, (rloc - 0.25) / 0.55));",
    "depth = 0.40 + 0.60 * max(0.0, min(1.0, (z2 + 0.8) / 1.6));",
    "is_slip = above(slip, 0.72);",
    "r = min(0.96, max(0.0, if(is_sp, 0.96, 0.90 * (1.0 - coh) + 0.06 * coh) * depth));",
    "g = min(0.96, max(0.0, if(is_sp, 0.38 + 0.26 * q4, 0.09 * (1.0 - coh) + 0.80 * coh) * depth));",
    "b = min(0.96, max(0.0, if(is_sp, 0.08 + 0.14 * q4, 0.11 * (1.0 - coh) + 0.88 * coh) * depth));",
    "a_node = (0.34 + 0.35 * (1.0 - coh) + 0.22 * q1) * depth;",
    "a_spark = is_slip * (0.28 + 0.68 * q4) * depth;",
    "a = min(0.95, max(0.0, if(is_sp, a_spark, a_node)));",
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
    # Classic Abrams-Strogatz chimera initial condition: half smooth coherent arc, half scrambled phases!
    "i = 0;",
    "loop(256, "
    "phi = i * 6.2831853 / 256.0; "
    "gmegabuf(1300 + i) = cos(phi); gmegabuf(1600 + i) = sin(phi); "
    "scram = 6.2831853 * (0.5 + 0.5 * sin(i * 12.9898 + 4.1414) * cos(i * 78.233)); "
    "th0 = if(below(i, 128), 0.35 * sin(phi), scram); "
    "gmegabuf(400 + i) = th0; "
    "gmegabuf(700 + i) = if(below(i, 128), 0.9, 0.2); "
    "gmegabuf(1000 + i) = 0.0; "
    "i = i + 1;);",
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
    "q30 = aspectx; q31 = aspecty; q29 = pixelsx / max(1.0, pixelsy);",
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
    # 4. Restrained DARK forest-green & midnight-blue washes (<= 0.10 luma, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. 64-beat Kuramoto-Sakaguchi Regimes:
    #    Beats 0..48 (sustained precessing chimera split!), Beats 48..58 (global lock surge!), Beats 58..64 (re-shatter!)
    "is_lock = band(above(beat64, 48.0), below(beat64, 58.0));",
    "A_kern = if(is_lock, 0.20, 0.995);",
    #    Finite-N Abrams-Strogatz critical phase lag alpha ~ 1.495 rad keeps coherent/chaotic halves cleanly coexisting!
    "alpha = if(is_lock, 0.35, 1.495 + 0.055 * (sm1 - 0.35) + 0.03 * sin(beat64 * 0.19635));",
    #    Low drives coupling strength K across synchronization threshold
    "K_cpl = (2.6 + 2.4 * sm0 + 1.6 * kick_env);",
    "w_nat = 1.45 + 1.15 * sm2;",
    #    Slowly precessing chimera frustration angle keeps the antipodal incoherent arc boiling through beats 0..48!
    "ch_ang = beat64 * 0.19635;",
    "ch_c = cos(ch_ang); ch_s = sin(ch_ang);",
    #    Exact O(N) Order Parameter Sum over all 256 oscillators (Z0, Zc, Zs)
    "c0 = 0; s0 = 0; cc = 0; sc_s = 0; cs = 0; ss = 0; i = 0;",
    "loop(256, "
    "th = gmegabuf(400 + i); ct = cos(th); st = sin(th); "
    "cp = gmegabuf(1300 + i); sp = gmegabuf(1600 + i); "
    "c0 = c0 + ct; s0 = s0 + st; "
    "cc = cc + cp * ct; sc_s = sc_s + cp * st; "
    "cs = cs + sp * ct; ss = ss + sp * st; "
    "i = i + 1;);",
    "invN = 1.0 / 256.0;",
    "c0 = c0 * invN; s0 = s0 * invN; cc = cc * invN; sc_s = sc_s * invN; cs = cs * invN; ss = ss * invN;",
    #    Integrate exact Kuramoto-Sakaguchi ODE for all 256 oscillators + antipodal chimera frustration
    "h_dt = dt * (0.85 + 0.75 * sm2);",
    "i = 0;",
    "loop(256, "
    "th = gmegabuf(400 + i); cp = gmegabuf(1300 + i); sp = gmegabuf(1600 + i); "
    "rx = c0 + A_kern * (cp * cc + sp * cs); "
    "ry = s0 + A_kern * (cp * sc_s + sp * ss); "
    "rloc = sqrt(rx * rx + ry * ry); "
    "psi = atan2(ry, rx); "
    "anti = max(0.0, -(cp * ch_c + sp * ch_s)); "
    "incoh = max(0.0, 0.72 - rloc) + 0.55 * anti; "
    "turb = if(is_lock, 0.0, incoh * (4.2 + 5.5 * sm3) * sin(i * 17.3 + t_elap * 13.5)); "
    "dth = w_nat + K_cpl * rloc * sin(psi - th - alpha) + turb; "
    "th = th + dth * h_dt; "
    # Keep theta in [-pi, pi]
    "th = th - 6.2831853 * int((th + 3.14159265) / 6.2831853 - if(below(th, -3.14159265), 1, 0)); "
    "gmegabuf(400 + i) = th; "
    "gmegabuf(700 + i) = min(1.0, rloc); "
    "i = i + 1;);",
    #    Compute exact neighbor phase-slip |wrap(theta_{i+1} - theta_i)| / pi for Treble phase-slip sparks!
    "i = 0;",
    "loop(256, "
    "j = i + 1; j = if(equal(j, 256), 0, j); "
    "dd = gmegabuf(400 + j) - gmegabuf(400 + i); "
    "dd = atan2(sin(dd), cos(dd)); "
    "gmegabuf(1000 + i) = abs(dd) / 3.14159265; "
    "i = i + 1;);",
    # 6. 3D camera choreography & global order parameter handoff to comp
    "cam_y = beat64 * 0.09817477;",
    "cam_p = 0.28 + 0.72 * 0.5 * (1.0 - cos(beat64 * 0.09817477));",
    "q11 = t_elap; q12 = beat64;",
    "q13 = sqrt(c0 * c0 + s0 * s0);",  # global order parameter R_global
    "q14 = atan2(cc * cc + sc_s * sc_s - cs * cs - ss * ss, 2.0 * (cc * cs + sc_s * ss)) * 0.5;",  # chimera axis!
    "q16 = 0.82 * (1.0 + 0.08 * sm0 + 0.04 * kick_env);",
    "q17 = cos(cam_y); q18 = sin(cam_y);",
    "q19 = cos(cam_p); q20 = sin(cam_p);",
]

# warp: silky 4-tap GetPixel micro-diffusion + gentle phase-curl wake (ZERO b1n fog!)
warp = [
    "shader_body",
    "{",
    "    float2 ctr = uv - 0.5;",
    "    float r = length(ctr) + 0.0001;",
    "    float2 rdir = ctr / r;",
    "    float2 tdir = float2(-rdir.y, rdir.x);",
    "    float2 n2 = tex2D(sampler_noise_mq, uv * 2.6 + float2(q11 * 0.035, -q11 * 0.025)).xy - 0.5;",
    "    float2 duv = -tdir * (0.0014 + 0.0026 * q3) * smoothstep(0.04, 0.35, r) + n2 * (0.0007 + 0.0015 * q2);",
    "    float2 u1 = uv + duv;",
    "    float2 px1 = texsize.zw * 1.4;",
    "    float3 p0 = GetPixel(u1);",
    "    float3 p4 = 0.25 * (GetPixel(u1 + float2(px1.x, px1.y)) + GetPixel(u1 + float2(-px1.x, px1.y)) + GetPixel(u1 + float2(px1.x, -px1.y)) + GetPixel(u1 + float2(-px1.x, -px1.y)));",
    "    float3 prev = lerp(p0, p4, 0.40);",
    "    float dec = 0.84 + 0.06 * q1;",
    "    ret = max(float3(0.0, 0.0, 0.0), prev * dec - (2.2 / 255.0));",
    "}",
]

# comp: Kuramoto synchronization tension field (subtle dark-teal coherent pole vs smoldering crimson chaotic pole)
#       + blur-gradient refraction of the 3D braided chimera ribbons & Treble phase-slip sparks!
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p);",
    "    // 1. Short rapid DARK atmospheric washes (deep forest green / midnight blue, <= 0.10 luma, 0.0 in silence)",
    "    float3 wCol0 = float3(0.008, 0.068, 0.048);",
    "    float3 wCol1 = float3(0.010, 0.030, 0.098);",
    "    float3 wCol2 = float3(0.088, 0.014, 0.022);",
    "    float3 wCol3 = float3(0.028, 0.042, 0.058);",
    "    float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "    float wVig = 0.45 + 0.55 * (1.0 - smoothstep(0.25, 1.50, p_rad));",
    "    float3 col = washCol * q25 * wVig;",
    "    // 2. Subtle Kuramoto Coupling Field Aura: cool dark-teal on coherent side, smoldering oxblood on chaotic side!",
    "    float angP = atan2(p.y, p.x);",
    "    float splitW = 0.5 + 0.5 * cos(angP - q14 - q12 * 0.09817);",
    "    float ringAura = exp(-pow((p_rad - 0.62 * q16) * 4.2, 2.0)) * (1.0 - smoothstep(0.85, 1.35, p_rad));",
    "    float3 nField = tex3D(sampler_noisevol_hq, float3(p * 0.55 + float2(q11 * 0.02, -q11 * 0.015), q11 * 0.03)).xyz;",
    "    float fFil = smoothstep(0.38, 0.86, nField.x);",
    "    float3 chCol = lerp(float3(0.26, 0.03, 0.04), float3(0.02, 0.22, 0.26), splitW);",
    "    col += chCol * ringAura * fFil * (0.28 + 0.38 * q1 + 0.25 * q24);",
    "    // 3. Blur-gradient liquid refraction of the 3D Kuramoto-Sakaguchi Chimera ribbons & slip sparks!",
    "    float2 dB = texsize.zw * 5.0;",
    "    float3 b_dx = GetBlur1(uv + float2(1.0, 0.0) * dB) - GetBlur1(uv - float2(1.0, 0.0) * dB);",
    "    float3 b_dy = GetBlur1(uv + float2(0.0, 1.0) * dB) - GetBlur1(uv - float2(0.0, 1.0) * dB);",
    "    float2 uv_ref = uv - float2(lum(b_dx), lum(b_dy)) * (0.030 + 0.044 * q3);",
    "    float3 crisp = GetPixel(uv_ref);",
    "    float3 bloom = max(float3(0.0, 0.0, 0.0), GetBlur1(uv_ref) - blur1_min);",
    "    float outerFade = 1.0 - smoothstep(1.05, 1.65, p_rad);",
    "    col += (crisp * (1.24 + 0.30 * q1) + bloom * (0.58 + 0.36 * q2)) * outerFade;",
    "    col = max(float3(0.0, 0.0, 0.0), col - (1.4 / 255.0));",
    "    ret = 1.0 - exp(-col * 1.30);",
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
print(f"Wrote {out_path} ({len(parts)} lines)")
