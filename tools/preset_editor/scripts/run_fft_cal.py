import os
import pathlib
import re
import subprocess
import sys

PY = sys.executable
TOOLS_DIR = pathlib.Path(__file__).resolve().parents[1]
ED = os.environ.get("MILKDROP_EDITOR_PY", str(TOOLS_DIR / "milkdrop_editor.py"))
PROBE = str(TOOLS_DIR / "fixtures" / "fft_probe.milk")

STIMS = [
    "silence",
    "tone:50:1.0",
    "tone:80:1.0",
    "tone:100:1.0",
    "tone:150:1.0",
    "tone:200:1.0",
    "tone:300:1.0",
    "tone:440:1.0",
    "tone:1000:1.0",
    "tone:2000:1.0",
    "tone:4000:1.0",
    "tone:8000:1.0",
    "tone:12000:1.0",
    "tone:16000:1.0",
    "tone:20000:1.0",
    "tone:1000:0.1",
    "tone:1000:0.01",
    "tone:1000:0.001",
    "tone:100:0.1",
    "tone:100:0.01",
]

print(
    f"{'Stimulus':16s} | {'SentB':5s} | {'Calls':5s} | {'PkBin':5s} | "
    f"{'PkVal':8s} | {'RMS':8s} | {'FWHM':5s} | {'-20dB':5s} | {'PkHi':8s} | {'RMSHi':9s}"
)
print("-" * 105)
for s in STIMS:
    r = subprocess.run(
        [PY, ED, PROBE, "--audio-stimulus", s, "--verify-seconds", "0.35", "--vsync", "0", "--read-bands", "8"],
        capture_output=True,
        text=True,
    )
    m = re.search(r"BANDS\(8, sentinel_b=(\d+)\): (.*)", r.stdout)
    if not m:
        print(f"{s:16s} | FAILED: {r.stdout.strip()} {r.stderr.strip()}")
        continue
    sb = int(m.group(1))
    vals = [float(x.split("=")[1]) for x in m.group(2).split(", ")]
    calls = vals[0] * 1000.0
    pbin = vals[1] * 512.0
    pval = vals[2] * 4.0
    rms = vals[3] * 2.0
    fwhm = vals[4] * 64.0
    skirt = vals[5] * 128.0
    pk_hi = vals[6] / 100.0
    rms_hi = vals[7] / 1000.0
    print(
        f"{s:16s} | {sb:5d} | {calls:5.1f} | {pbin:5.1f} | "
        f"{pval:8.5f} | {rms:8.5f} | {fwhm:5.1f} | {skirt:5.1f} | {pk_hi:8.6f} | {rms_hi:9.7f}",
        flush=True,
    )
