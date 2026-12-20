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

parser = argparse.ArgumentParser(description="Generate nx1_photon_ring_v0.milk (Domain I, Idea 3).")
default_dir = os.environ.get("PHOTON_RING_OUT_DIR", str(pathlib.Path(__file__).resolve().parents[1] / "wip"))
default_name = os.environ.get("PHOTON_RING_OUT_NAME", "nx1_photon_ring_v0.milk")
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

# ---------------------------------------------------------------------------
# gmegabuf layout:
#   500..627   : 128-slot Treble Shapiro-echo delay ring buffer (20 ms/slot -> 2.56 s history)
#   2000..2511 : Stage 0 measured FFT inverse-gain table (48 kHz)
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
    "beat_period = 0.46875; beat_phase = 0.0; last_onset_t = -1.0; prev_bar16 = -1;",
    "wash_env = 0.0; wash_hue_idx = 0; kick_env = 0.0;",
    "disk_rot = 0.0; spot1 = 0.4; spot2 = 2.6; spot3 = 4.9;",
    "flare_now = 0.0; buf_acc = 0.0; buf_head = 0;",
    "i = 0; loop(128, gmegabuf(500 + i) = 0.0; i = i + 1;);",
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
    # 4. Restrained DARK atmospheric wash (oxblood crimson / deep slate-blue / abyssal charcoal, 0.0 in silence)
    "wash_trig = band(is_active, bor(new_bar16, band(is_onset, above(kick_ratio, 1.72))));",
    "wash_env = if(wash_trig, 1.0, wash_env * exp(-dt * 9.5));",
    "wash_env = if(is_active, wash_env, 0.0);",
    "wash_hue_idx = bar16;",
    "q25 = wash_env; q26 = wash_hue_idx;",
    # 5. 64-beat inclination sweep (8 deg = 0.14 rad face-on -> 84 deg = 1.466 rad near edge-on -> 8 deg)
    #    Start near 68 deg (offset +22 beats) so the iconic warped Einstein ring & Doppler disk greet you immediately,
    #    then sweep cleanly through edge-on (84 deg) and face-on (8 deg) over 64 beats!
    "inc_phase = (beat64 + 22.0) * 0.09817477;",
    "cam_inc = 0.14 + 1.326 * 0.5 * (1.0 - cos(inc_phase));",
    #    32-beat gentle camera roll (+/- 13 deg)
    "cam_roll = 0.22 * sin(beat64 * 0.19634954);",
    "q11 = t_elap; q12 = beat64;",
    "q13 = cos(cam_inc); q14 = sin(cam_inc);",
    "q27 = cos(cam_roll); q28 = sin(cam_roll);",
    # 6. Differential Keplerian rotation + 3 orbiting Shapiro-echo hot-spots (Omega ~ r^-3/2)
    "mid_drv = 0.5 * sm1 + 0.5 * sm2;",
    "disk_rot = disk_rot + dt * (0.42 + 0.95 * mid_drv);",
    "q15 = disk_rot;",
    "q16 = 0.30 * sm0 + 0.70 * kick_env;",
    "om1 = 0.88; om2 = 0.62; om3 = 0.41;",
    "spot1 = spot1 + dt * om1 * (0.75 + 0.85 * sm2);",
    "spot2 = spot2 + dt * om2 * (0.75 + 0.85 * sm2);",
    "spot3 = spot3 + dt * om3 * (0.75 + 0.85 * sm2);",
    "q17 = spot1; q18 = spot2; q19 = spot3;",
    # 7. Real half-beat Shapiro echo ring buffer (20 ms slots in gmegabuf(500..627))
    "treb_trig = above(sm3, 0.42);",
    "flare_now = if(treb_trig, max(flare_now, sm3), flare_now * exp(-dt * 9.0));",
    "flare_now = if(is_active, flare_now, 0.0);",
    "buf_acc = buf_acc + dt;",
    "steps_b = min(4, int(buf_acc / 0.020));",
    "buf_acc = buf_acc - steps_b * 0.020;",
    "loop(steps_b, buf_head = buf_head + 1; buf_head = buf_head - int(buf_head / 128) * 128; gmegabuf(500 + buf_head) = flare_now;);",
    "half_beat = 0.5 * max(0.35, beat_period);",
    "delay_slots = min(120, max(1, int(half_beat / 0.020 + 0.5)));",
    "read_idx = buf_head - delay_slots;",
    "read_idx = read_idx + if(below(read_idx, 0), 128, 0);",
    "q20 = flare_now;",
    "q21 = if(is_active, gmegabuf(500 + read_idx), 0.0);",
    "q22 = half_beat;",
]

# Pure analytical comp shader: warp clears cleanly to exact #000000 (0 feedback clutter, zero b1n fog)
warp = [
    "shader_body",
    "{",
    "    ret = float3(0.0, 0.0, 0.0);",
    "}",
]

# ---------------------------------------------------------------------------
# comp: Exact Cartesian Schwarzschild Null-Geodesic Ray Tracer (M = 1, r_s = 2, r_ph = 3, b_c = 5.19615)
#   Equation of motion: d^2 x / dlambda^2 = -3 * h^2 * x / |x|^5  (exact GR Binet geodesic!)
#   Integrates 44 adaptive velocity-Verlet steps per pixel:
#     - Exact #000000 event horizon shadow (captured rays inside r <= 2.05)
#     - Exact n=0 primary accretion sheet + n=1 gravitationally lensed photon ring & back-side arch
#     - Relativistic Doppler beaming: cold deep-slate blue (approaching) vs dark smoldering oxblood (receding)
#     - Seamless 3D volumetric Keplerian spiral shear (sampler_noisevol_hq in sin/cos coords, zero seam)
#     - True half-beat delayed Shapiro echoes on the n=1 crossing
#     - Deflected deep-space lensed starfield + restrained dark washes (<= 0.12 luma, 0.0 in silence)
# ---------------------------------------------------------------------------
comp = [
    "shader_body",
    "{",
    "    float asp = texsize.x * texsize.w;",
    "    float2 p0 = float2((uv.x - 0.5) * 2.0 * asp, (0.5 - uv.y) * 2.0);",
    "    float p_rad = length(p0);",
    "    // Apply 32-beat camera roll (q27=cos, q28=sin)",
    "    float2 p = float2(p0.x * q27 - p0.y * q28, p0.x * q28 + p0.y * q27);",
    "    // 1. Camera ray setup at R_cam = 23.0, inclination cam_inc (q13=cos(inc), q14=sin(inc))",
    "    //    inc = 0 -> pole (+Y, face-on); inc = pi/2 -> equator (+Z, edge-on)",
    "    float Rcam = 23.0;",
    "    float3 camPos = float3(0.0, Rcam * q13, Rcam * q14);",
    "    float3 fwd = normalize(-camPos);",
    "    float3 right = float3(1.0, 0.0, 0.0);",
    "    float3 up = cross(right, fwd);",
    "    // Scale FOV so critical shadow b_c=5.196 sits at ~0.35 and outer disk (r=16.5) fits cleanly inside 16:9",
    "    float fovScale = 0.62 * (1.0 - 0.035 * q1);",
    "    float3 vel = normalize(fwd + right * (p.x * fovScale) + up * (p.y * fovScale));",
    "    float3 pos = camPos;",
    "    // Exact conserved specific angular momentum h^2 = |pos x vel|^2 (defines impact parameter b = sqrt(h^2))",
    "    float3 Lvec = cross(pos, vel);",
    "    float h2 = dot(Lvec, Lvec);",
    "    float b_imp = sqrt(h2);",
    "    // 2. Integrate exact Schwarzschild null geodesic (48 adaptive steps, un-normalized vel conserves h exactly!)",
    "    float3 diskCol = float3(0.0, 0.0, 0.0);",
    "    float alive = 1.0;",
    "    float captured = 0.0;",
    "    float crossCount = 0.0;",
    "    float3 prevPos = pos;",
    "    for (int i = 0; i < 48; i++)",
    "    {",
    "        if (alive > 0.5)",
    "        {",
    "            float r2 = dot(pos, pos);",
    "            float r = sqrt(r2);",
    "            if (r < 2.12)",
    "            {",
    "                captured = 1.0;",
    "                alive = 0.0;",
    "            }",
    "            else if (r > 27.0 && i > 8)",
    "            {",
    "                alive = 0.0;",
    "            }",
    "            else",
    "            {",
    "                // Velocity-scaled adaptive step: razor-sharp at photon sphere r=3, fast at r=23",
    "                float vm = max(1.0, length(vel));",
    "                float ds = clamp(r * 0.145 / vm, 0.10, 1.65);",
    "                // Symplectic velocity-Verlet step with exact GR force a = -3 * h^2 * pos / r^5 (exact b_c = 3*sqrt(3)!)",
    "                float inv_r5 = 1.0 / (r2 * r2 * r);",
    "                float3 acc = pos * (-3.0 * h2 * inv_r5);",
    "                float3 velMid = vel + acc * (0.5 * ds);",
    "                prevPos = pos;",
    "                pos = pos + velMid * ds;",
    "                float r2n = dot(pos, pos);",
    "                float rn = sqrt(r2n);",
    "                float inv_r5n = 1.0 / (r2n * r2n * rn + 1e-5);",
    "                float3 accn = pos * (-3.0 * h2 * inv_r5n);",
    "                vel = velMid + accn * (0.5 * ds);",
    "                // Exact equatorial plane (y = 0) crossing test!",
    "                if (prevPos.y * pos.y <= 0.0)",
    "                {",
    "                    float ft = abs(prevPos.y) / (abs(prevPos.y) + abs(pos.y) + 1e-5);",
    "                    float3 hit = lerp(prevPos, pos, ft);",
    "                    float rh = length(hit.xz);",
    "                    if (rh > 5.4 && rh < 16.5)",
    "                    {",
    "                        float rIn  = smoothstep(5.4, 6.55, rh);",
    "                        float rOut = 1.0 - smoothstep(10.2, 16.2, rh);",
    "                        float radProf = rIn * rOut * rOut * pow(6.5 / rh, 0.85);",
    "                        // Differential Keplerian shear Omega ~ r^-3/2 (seam-free cos/sin 3D noise lookup!)",
    "                        float phi = atan2(hit.z, hit.x);",
    "                        float omK = 16.0 / (rh * sqrt(rh));",
    "                        float shearA = phi - 12.5 / sqrt(rh) + q15 * omK;",
    "                        float3 nc1 = float3(cos(shearA) * (rh * 0.075), sin(shearA) * (rh * 0.075), rh * 0.09 + q11 * 0.025);",
    "                        float3 nc2 = float3(cos(shearA * 2.0 + 1.2) * (rh * 0.12), sin(shearA * 2.0 + 1.2) * (rh * 0.12), rh * 0.15 - q11 * 0.04);",
    "                        float n1 = tex3D(sampler_noisevol_hq, nc1).x;",
    "                        float n2 = tex3D(sampler_noisevol_hq, nc2).x;",
    "                        float streak = smoothstep(0.24, 0.80, n1 * 0.65 + n2 * 0.35);",
    "                        float ringlets = 0.78 + 0.22 * sin(rh * 3.8 - q15 * 1.4 + n1 * 3.0);",
    "                        float dens = radProf * (0.30 + 0.92 * streak) * ringlets;",
    "                        // Relativistic Doppler beaming: prograde orbit approaching on LEFT (-x), receding on RIGHT (+x)",
    "                        float vMag = min(0.50, 1.0 / sqrt(max(2.5, rh - 2.0)));",
    "                        float3 tang = normalize(float3(hit.z, 0.0, -hit.x));",
    "                        float3 vHat = normalize(vel);",
    "                        float cosPsi = dot(tang, -vHat);",
    "                        float dopp = clamp((1.0 + vMag * cosPsi) / max(0.35, 1.0 - vMag * cosPsi), 0.34, 2.75);",
    "                        float beam = pow(dopp, 1.42);",
    "                        // Minimalist Doppler spectrum: cold deep-slate blue (approaching left) <-> dark smoldering oxblood (receding right)",
    "                        float blueMix = smoothstep(0.66, 1.65, dopp);",
    "                        float3 recCol = float3(0.62, 0.10, 0.08) * (1.0 + 0.45 * q1 + 0.32 * q24);",
    "                        float3 appCol = float3(0.14, 0.44, 0.82) * (1.0 + 0.35 * q2 + 0.25 * q3);",
    "                        float3 hotRim = float3(0.40, 0.68, 0.94) * smoothstep(1.35, 2.25, dopp) * (0.24 + 0.34 * q3);",
    "                        float3 baseCol = lerp(recCol, appCol, blueMix) + hotRim;",
    "                        // Discrete orbiting Shapiro-echo hot-spots (Treble q20 on primary n=0, half-beat delayed q21 on lensed n=1!)",
    "                        float isEcho = step(0.5, crossCount);",
    "                        float flAmp = lerp(q20, q21, isEcho);",
    "                        float dT = isEcho * q22;",
    "                        float a1 = -(q17 - 0.88 * dT); float a2 = -(q18 - 0.62 * dT); float a3 = -(q19 - 0.41 * dT);",
    "                        float2 pS1 = float2(cos(a1), sin(a1)) * 7.2;",
    "                        float2 pS2 = float2(cos(a2), sin(a2)) * 9.4;",
    "                        float2 pS3 = float2(cos(a3), sin(a3)) * 12.0;",
    "                        float sp1 = exp(-dot(hit.xz - pS1, hit.xz - pS1) * 1.45);",
    "                        float sp2 = exp(-dot(hit.xz - pS2, hit.xz - pS2) * 1.10);",
    "                        float sp3 = exp(-dot(hit.xz - pS3, hit.xz - pS3) * 0.85);",
    "                        float spotSum = (sp1 + sp2 * 0.85 + sp3 * 0.70) * (0.14 + 1.25 * flAmp);",
    "                        float3 spotCol = lerp(float3(0.45, 0.78, 0.98), float3(0.85, 0.42, 0.28), isEcho * 0.45);",
    "                        float orderW = (crossCount < 0.5) ? 1.0 : (1.15 + 0.35 * q1);",
    "                        diskCol += (baseCol * dens * beam + spotCol * spotSum * beam) * orderW * (0.72 + 0.25 * q2);",
    "                    }",
    "                    crossCount += 1.0;",
    "                }",
    "            }",
    "        }",
    "    }",
    "    if (dot(pos, pos) < 13.0) { captured = 1.0; }",
    "    float3 vOut = normalize(vel);",
    "    // 3. Razor-sharp analytical n=1 / n=2 Schwarzschild photon-ring caustic at exact b_c = 3*sqrt(3) = 5.19615",
    "    //    Adds crisp sub-pixel precision right at the shadow rim + Low-band gravitational lensing shimmer!",
    "    float bc = 5.19615;",
    "    float phiScr = atan2(p.y, p.x);",
    "    float shim = 1.0 + 0.010 * q16 * sin(phiScr * 3.0 - q11 * 4.5) + 0.007 * q1 * cos(phiScr * 5.0 + q11 * 3.2);",
    "    float db = (b_imp - bc * shim);",
    "    float prSharp = exp(-db * db * 55.0);",
    "    float prGlow  = exp(-abs(db) * 5.5) * step(0.0, db) * (0.20 + 0.24 * q16);",
    "    // Doppler asymmetry locked to disk: cold slate-blue LEFT (-x), smoldering oxblood RIGHT (+x)",
    "    float prAsym = smoothstep(-0.75, 0.75, -p.x / max(0.15, p_rad));",
    "    float3 prCol = lerp(float3(0.65, 0.14, 0.12), float3(0.32, 0.64, 0.95), prAsym);",
    "    float echoArc = pow(max(0.0, cos(phiScr + q17 + 3.14159)), 12.0) * q21;",
    "    float3 photonRing = prCol * (prSharp * (0.64 + 0.42 * q1 + 0.32 * q24) + prGlow) + float3(0.55, 0.84, 0.98) * prSharp * echoArc * 0.95;",
    "    // 4. Gravitationally lensed deep-space background (ONLY for escaping rays: shadow stays absolute #000000!)",
    "    float3 bgCol = float3(0.0, 0.0, 0.0);",
    "    if (captured < 0.5)",
    "    {",
    "        // Exact deflected spherical direction -> crisp Einstein-ring lensed stars!",
    "        float2 sUV = float2(atan2(vOut.x, vOut.z) * 3.1831, asin(clamp(vOut.y, -1.0, 1.0)) * 3.1831);",
    "        float2 sc1 = floor(sUV * 9.0); float2 sf1 = frac(sUV * 9.0) - 0.5;",
    "        float h1 = frac(sin(dot(sc1, float2(127.1, 311.7))) * 43758.5453);",
    "        float2 o1 = float2(frac(h1 * 17.3) - 0.5, frac(h1 * 31.7) - 0.5) * 0.62;",
    "        float st1 = exp(-dot(sf1 - o1, sf1 - o1) * 340.0) * step(0.86, h1);",
    "        float tw1 = 0.45 + 0.55 * pow(0.5 + 0.5 * sin(q11 * 2.8 + h1 * 62.8), 2.0);",
    "        float3 stCol = lerp(float3(0.24, 0.44, 0.78), float3(0.65, 0.26, 0.22), frac(h1 * 7.3));",
    "        float einMag = 1.0 + 1.8 * exp(-abs(b_imp - 6.2) * 0.85);",
    "        float edgeFade = 1.0 - smoothstep(1.25, 1.92, p_rad);",
    "        bgCol += stCol * st1 * tw1 * (0.28 + 0.65 * q4) * einMag * edgeFade;",
    "        // Restrained DARK atmospheric wash on beat-1 of 16 / heavy drops (<= 0.11 luma, 0.0 in silence, zero white/pink)",
    "        float3 wCol0 = float3(0.095, 0.014, 0.020);",  # dark oxblood crimson
    "        float3 wCol1 = float3(0.012, 0.036, 0.098);",  # deep midnight slate-blue
    "        float3 wCol2 = float3(0.068, 0.014, 0.028);",  # deep iron-burgundy
    "        float3 wCol3 = float3(0.036, 0.048, 0.068);",  # cold abyssal slate grey
    "        float3 washCol = (q26 < 0.5) ? wCol0 : ((q26 < 1.5) ? wCol1 : ((q26 < 2.5) ? wCol2 : wCol3));",
    "        float wVig = (0.45 + 0.55 * (1.0 - smoothstep(0.25, 1.50, p_rad))) * smoothstep(bc * 0.98, bc * 1.15, b_imp);",
    "        bgCol += washCol * q25 * wVig;",
    "    }",
    "    // Combine while keeping the event horizon shadow (captured == 1 && b < bc) strictly pure #000000!",
    "    float shadowCut = smoothstep(bc * 0.94, bc * 1.01, b_imp);",
    "    float3 col = diskCol + photonRing * shadowCut + bgCol;",
    "    // Gentle outer radial soft fade to pure black at extreme viewport edge",
    "    col = max(float3(0.0, 0.0, 0.0), col - (0.8 / 255.0));",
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
