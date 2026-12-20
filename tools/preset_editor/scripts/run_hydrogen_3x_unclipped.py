import os
import csv, math, pathlib, re, subprocess, sys

PY = sys.executable
TOOLS_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = TOOLS_DIR.parents[1]
EDITOR = os.environ.get("MILKDROP_EDITOR_PY", str(TOOLS_DIR / "milkdrop_editor.py"))
HYDROGEN = pathlib.Path(os.environ.get("HYDROGEN_PRESET_PATH", str(REPO_ROOT / "presets" / "custom" / "nx1_hydrogen_atom_orbitals.milk")))
SCRATCH = pathlib.Path(os.environ.get("PRESET_EDITOR_OUT", str(TOOLS_DIR / "out" / "hydro_repro_tmp")))
SCRATCH.mkdir(parents=True, exist_ok=True)
OUT_DIR = pathlib.Path(os.environ.get("HYDROGEN_OUT_DIR", str(TOOLS_DIR / "out" / "hydro_repro")))
OUT_DIR.mkdir(parents=True, exist_ok=True)
WAV_PATH = os.environ.get("MILKDROP_TEST_WAV", "")

# Create scratch telemetry copy with 0..16.0 range (tv = val * 0.0625; editor decodes * 4.0 -> multiply CSV by 4.0 for true value)
lines = HYDROGEN.read_text(encoding="utf-8").splitlines()
assert lines[-1].strip() == "comp_60=`}"
telem_16x = [
    "comp_60=`    if (uv.y < 0.0056 && uv.x < 0.0094)",
    "comp_61=`    {",
    "comp_62=`        float px_x = uv.x * texsize.x;",
    "comp_63=`        float tv = (px_x < 4.0) ? (bass_att * 0.0625) : ((px_x < 8.0) ? (mid_att * 0.0625) : (treb_att * 0.0625));",
    "comp_64=`        float sc = clamp(tv, 0.0, 0.99998) * 255.0;",
    "comp_65=`        ret = float3(floor(sc) / 255.0, frac(sc), 1.0);",
    "comp_66=`    }",
    "comp_67=`}",
]
telem_preset = SCRATCH / "hydrogen_telem_16x.milk"
telem_preset.write_text("\n".join(lines[:-1] + telem_16x) + "\n", encoding="utf-8")

def pct(sv, p):
    k = (len(sv) - 1) * p / 100.0
    lo = int(k); hi = min(lo + 1, len(sv) - 1)
    return sv[lo] * (1 - (k - lo)) + sv[hi] * (k - lo)

for run_idx in range(1, 4):
    raw_csv = SCRATCH / f"hydro_repro_raw_{run_idx}.csv"
    clean_csv = OUT_DIR / f"hydrogen_music_repro_run{run_idx}_unclipped.csv"
    cmd = [
        PY, EDITOR, str(telem_preset),
        "--verify-seconds", "12.2",
        "--max-seconds", "35",
        "--audio-stimulus", f"wav:{WAV_PATH}",
        "--telemetry-csv", str(raw_csv),
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    assert p.returncode == 0, f"Run {run_idx} failed: {p.stdout}\n{p.stderr}"
    m_v = re.search(r"VERIFY OK: (\d+) frames in ([0-9.]+)s \(([0-9.]+) FPS\), GL errors=(\d+), .*ratio=([0-9.]+)\)", p.stdout)
    m_r = re.search(r"RUN SUMMARY: exit_code=(\d+), wall_s=([0-9.]+)s, peak_ram_mb=([0-9.]+)", p.stdout)
    frames, elap, fps, gl_e, ratio = int(m_v.group(1)), float(m_v.group(2)), float(m_v.group(3)), int(m_v.group(4)), float(m_v.group(5))
    rc, wall, ram = int(m_r.group(1)), float(m_r.group(2)), float(m_r.group(3))

    # Rescale bass_att, mid_att, treb_att by 4.0 to recover exact 0..16.0 unclipped values
    rows = []
    with raw_csv.open("r", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append({
                "frame": int(r["frame"]),
                "elapsed_s": float(r["elapsed_s"]),
                "bass_att": float(r["bass_att"]) * 4.0,
                "mid_att": float(r["mid_att"]) * 4.0,
                "treb_att": float(r["treb_att"]) * 4.0,
                "nucleus_peak_luma": float(r["nucleus_peak_luma"]),
                "nonzero_mask_pct": float(r["nonzero_mask_pct"]),
            })
    with clean_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["frame", "elapsed_s", "bass_att", "mid_att", "treb_att", "nucleus_peak_luma", "nonzero_mask_pct"])
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})

    post2 = [r for r in rows if r["elapsed_s"] >= 2.0]
    print(f"\n=== RUN {run_idx}: frames={frames}, FPS={fps:.1f}, pcm_ratio={ratio:.4f}, GL_err={gl_e}, wall={wall:.2f}s, peak_ram={ram:.1f} MB, rc={rc} ===")
    for col in ("bass_att", "mid_att", "treb_att"):
        all_v = [(r["frame"], r["elapsed_s"], r[col]) for r in rows]
        mx_f, mx_t, mx_v = max(all_v, key=lambda x: x[2])
        pv = sorted(r[col] for r in post2)
        ge39 = sum(1 for v in pv if v >= 3.9)
        print(f"  {col:9s}: true_max={mx_v:.4f} (frame {mx_f}, t={mx_t:.2f}s) | post2s: p50={pct(pv,50):.4f}, p90={pct(pv,90):.4f}, p99={pct(pv,99):.4f}, max={pv[-1]:.4f}, >=3.9: {100*ge39/len(pv):.2f}%")
    for col in ("nucleus_peak_luma", "nonzero_mask_pct"):
        vs = [r[col] for r in rows]
        mn, mx, mean = min(vs), max(vs), sum(vs)/len(vs)
        sd = math.sqrt(sum((x - mean)**2 for x in vs)/len(vs))
        print(f"  {col:17s}: min={mn:.4f}, max={mx:.4f}, mean={mean:.4f}, std={sd:.4f}")
