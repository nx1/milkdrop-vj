import os
import pathlib
import subprocess
import sys

PY = sys.executable
TOOLS_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = TOOLS_DIR.parents[1]
ED = os.environ.get("MILKDROP_EDITOR_PY", str(TOOLS_DIR / "milkdrop_editor.py"))
SCRATCH = pathlib.Path(os.environ.get("PRESET_EDITOR_OUT", str(TOOLS_DIR / "out" / "trap_retest")))
SCRATCH.mkdir(parents=True, exist_ok=True)

# Trap #2: missing backticks vs leading backticks on warp_N / comp_N
t2_no_bt = SCRATCH / "trap2_no_backtick.milk"
t2_no_bt.write_text(
    "MILKDROP_PRESET_VERSION=201\nPSVERSION=2\nPSVERSION_WARP=2\nPSVERSION_COMP=2\n[preset00]\n"
    "fDecay=0.000\nfWaveAlpha=0.000\n"
    "warp_1=shader_body\nwarp_2={\nwarp_3=ret = float3(0.0, 0.0, 0.0);\nwarp_4=}\n"
    "comp_1=shader_body\ncomp_2={\ncomp_3=ret = float3(0.0, 1.0, 0.0);\ncomp_4=}\n",
    encoding="ascii",
)
t2_with_bt = SCRATCH / "trap2_with_backtick.milk"
t2_with_bt.write_text(
    "MILKDROP_PRESET_VERSION=201\nPSVERSION=2\nPSVERSION_WARP=2\nPSVERSION_COMP=2\n[preset00]\n"
    "fDecay=0.000\nfWaveAlpha=0.000\n"
    "warp_1=`shader_body\nwarp_2=`{\nwarp_3=`ret = float3(0.0, 0.0, 0.0);\nwarp_4=`}\n"
    "comp_1=`shader_body\ncomp_2=`{\ncomp_3=`ret = float3(0.0, 1.0, 0.0);\ncomp_4=`}\n",
    encoding="ascii",
)

# Trap #3: line number gap (skipping comp_3) vs contiguous 1..4
t3_gap = SCRATCH / "trap3_line_gap.milk"
t3_gap.write_text(
    "MILKDROP_PRESET_VERSION=201\nPSVERSION=2\nPSVERSION_WARP=2\nPSVERSION_COMP=2\n[preset00]\n"
    "fDecay=0.000\nfWaveAlpha=0.000\n"
    "warp_1=`shader_body\nwarp_2=`{\nwarp_3=`ret = float3(0.0, 0.0, 0.0);\nwarp_4=`}\n"
    "comp_1=`shader_body\ncomp_2=`{\ncomp_4=`ret = float3(0.0, 1.0, 0.0);\ncomp_5=`}\n",
    encoding="ascii",
)
t3_fixed = t2_with_bt

# Trap #6: aspectx inside wave_per_point (undefined -> 0 -> div by 0 -> blank) vs q30=aspectx
t6_broken = SCRATCH / "trap6_aspectx_broken.milk"
t6_broken.write_text(
    "MILKDROP_PRESET_VERSION=201\nPSVERSION=2\nPSVERSION_WARP=2\nPSVERSION_COMP=2\n[preset00]\n"
    "fDecay=0.000\nfWaveAlpha=0.000\nfWaveScale=1.000\n"
    "wavecode_0_enabled=1\nwavecode_0_samples=256\nwavecode_0_bUseDots=0\nwavecode_0_bDrawThick=1\n"
    "wavecode_0_r=1.0\nwavecode_0_g=1.0\nwavecode_0_b=1.0\nwavecode_0_a=1.0\n"
    "wave_0_per_point1=ang = sample * 6.2831853;\n"
    "wave_0_per_point2=x = 0.5 + 0.3 * cos(ang) / aspectx;\n"
    "wave_0_per_point3=y = 0.5 + 0.3 * sin(ang) / aspecty;\n"
    "warp_1=`shader_body\nwarp_2=`{\nwarp_3=`ret = float3(0.0, 0.0, 0.0);\nwarp_4=`}\n"
    "comp_1=`shader_body\ncomp_2=`{\ncomp_3=`ret = GetPixel(uv);\ncomp_4=`}\n",
    encoding="ascii",
)
t6_fixed = SCRATCH / "trap6_aspectx_fixed.milk"
t6_fixed.write_text(
    "MILKDROP_PRESET_VERSION=201\nPSVERSION=2\nPSVERSION_WARP=2\nPSVERSION_COMP=2\n[preset00]\n"
    "fDecay=0.000\nfWaveAlpha=0.000\nfWaveScale=1.000\n"
    "per_frame_1=q30 = aspectx;\nper_frame_2=q31 = aspecty;\n"
    "wavecode_0_enabled=1\nwavecode_0_samples=256\nwavecode_0_bUseDots=0\nwavecode_0_bDrawThick=1\n"
    "wavecode_0_r=1.0\nwavecode_0_g=1.0\nwavecode_0_b=1.0\nwavecode_0_a=1.0\n"
    "wave_0_per_point1=ang = sample * 6.2831853;\n"
    "wave_0_per_point2=x = 0.5 + 0.3 * cos(ang) / q30;\n"
    "wave_0_per_point3=y = 0.5 + 0.3 * sin(ang) / q31;\n"
    "warp_1=`shader_body\nwarp_2=`{\nwarp_3=`ret = float3(0.0, 0.0, 0.0);\nwarp_4=`}\n"
    "comp_1=`shader_body\ncomp_2=`{\ncomp_3=`ret = GetPixel(uv);\ncomp_4=`}\n",
    encoding="ascii",
)

tests = [
    ("Trap #2 NO backticks", t2_no_bt),
    ("Trap #2 WITH backticks", t2_with_bt),
    ("Trap #3 line gap (broken)", t3_gap),
    ("Trap #3 contiguous (fixed)", t3_fixed),
    ("Trap #6 aspectx in wave (broken)", t6_broken),
    ("Trap #6 q30/q31 in wave (fixed)", t6_fixed),
]

print("=== RE-TEST OF READBACK-DEPENDENT TRAPS (60 FPS VSync ON, FBO 0) ===")
for label, path in tests:
    r = subprocess.run([PY, ED, str(path), "--vsync", "1", "--verify-seconds", "0.6"], capture_output=True, text=True)
    line = next((l for l in r.stdout.splitlines() if l.startswith("VERIFY")), r.stdout.strip())
    print(f"{label:32s} -> {line}", flush=True)

print("\n=== 60 FPS VSync ON BASELINE SMOKE TABLE (FBO 0, silence PCM wall-clock paced) ===")
presets = [
    ("black.milk", str(TOOLS_DIR / "fixtures" / "black.milk")),
    ("nx1_lorentz_attractor.milk", str(REPO_ROOT / "presets" / "custom" / "nx1_lorentz_attractor.milk")),
    ("nx1_freq_percentile_32bpm.milk", os.environ.get("STAGE2_PRESET_PATH", str(TOOLS_DIR / "wip" / "nx1_freq_percentile_32bpm.milk"))),
    ("nx1_hydrogen_atom_orbitals.milk", str(REPO_ROOT / "presets" / "custom" / "nx1_hydrogen_atom_orbitals.milk")),
]
for label, path in presets:
    r = subprocess.run(
        [PY, ED, path, "--audio-stimulus", "silence", "--vsync", "1", "--verify-seconds", "2.0"],
        capture_output=True,
        text=True,
    )
    line = next((l for l in r.stdout.splitlines() if l.startswith("VERIFY")), r.stdout.strip())
    print(f"{label:28s} -> {line}", flush=True)

print("\n=== GRAY-SCOTT CPU CONTROL: float64 vs uint8 (same exact rule as pde_8bit_spike.milk) ===")
def run_gs_cpu(quantize_8bit: bool, steps: int = 400, n: int = 64):
    # Initialize U=1, V=0, seed circle radius ~3% of n (at least 2 cells) -> radius 2 in 64x64
    U = [[1.0] * n for _ in range(n)]
    V = [[0.0] * n for _ in range(n)]
    cx = cy = n // 2
    for y in range(n):
        for x in range(n):
            if (x - cx) ** 2 + (y - cy) ** 2 <= 4:
                U[y][x] = 0.5
                V[y][x] = 0.5
    def cov():
        return 100.0 * sum(1 for y in range(n) for x in range(n) if V[y][x] > 0.05) / (n * n)
    c0 = cov()
    c_mid = c0
    for s in range(1, steps + 1):
        Un = [[0.0] * n for _ in range(n)]
        Vn = [[0.0] * n for _ in range(n)]
        for y in range(n):
            ym = max(0, y - 1)
            yp = min(n - 1, y + 1)
            for x in range(n):
                xm = max(0, x - 1)
                xp = min(n - 1, x + 1)
                u = U[y][x]
                v = V[y][x]
                lap_u = 0.25 * (U[ym][x] + U[yp][x] + U[y][xm] + U[y][xp]) - u
                lap_v = 0.25 * (V[ym][x] + V[yp][x] + V[y][xm] + V[y][xp]) - v
                uvv = u * v * v
                un = max(0.0, min(1.0, u + 0.8 * lap_u - uvv + 0.037 * (1.0 - u)))
                vn = max(0.0, min(1.0, v + 0.4 * lap_v + uvv - 0.097 * v))
                if quantize_8bit:
                    un = round(un * 255.0) / 255.0
                    vn = round(vn * 255.0) / 255.0
                Un[y][x] = un
                Vn[y][x] = vn
        U, V = Un, Vn
        if s == steps // 4:
            c_mid = cov()
    return c0, c_mid, cov()

f_c0, f_cm, f_c1 = run_gs_cpu(False, steps=400, n=64)
q_c0, q_cm, q_c1 = run_gs_cpu(True, steps=400, n=64)
print(f"CPU float64 (64x64, 400 steps): V>0.05 coverage start={f_c0:.2f}%, step100={f_cm:.2f}%, step400={f_c1:.2f}%")
print(f"CPU uint8   (64x64, 400 steps): V>0.05 coverage start={q_c0:.2f}%, step100={q_cm:.2f}%, step400={q_c1:.2f}%")
