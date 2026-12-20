import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_stage1b_diagnostics import (
    build_contact_sheet,
    downsample_box,
    pure_black_pct,
    read_png_rgb,
)


def main():
    base = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen")

    # 1. 30 / 60 / 144 FPS wall-clock phase independence sheet (t=8.0s)
    fdir = base / "stage1d_fps"
    fps_tiles = []
    for fps in (30, 60, 144):
        p = fdir / f"t8s_{fps}fps.png"
        w, h, rgb = read_png_rgb(p)
        pb = pure_black_pct(rgb, w, h)
        tw, th, small = downsample_box(rgb, w, h, 3)
        fps_tiles.append((f"{fps} FPS T=8.0S  BLK={pb:.1f}%", tw, th, small))
    build_contact_sheet(fps_tiles, base / "stage1d_fps_independence_30_60_144.png", cols=3)

    # 2. Valid real-time-fed 12.2s music contact sheet
    rdir = base / "stage1d_reactivity"
    mdir = rdir / "music_frames"
    music_tiles = []
    for p in sorted(mdir.glob("cycle_*.png")):
        w, h, rgb = read_png_rgb(p)
        pb = pure_black_pct(rgb, w, h)
        t_str = p.stem.split("_t", 1)[1]
        tw, th, small = downsample_box(rgb, w, h, 3)
        music_tiles.append((f"MUSIC T={t_str} BLK={pb:.1f}%", tw, th, small))
    if music_tiles:
        build_contact_sheet(music_tiles, base / "stage1d_music_contact_sheet_realtime.png", cols=4)

    # 3. 2x2 Low vs High bass_att comparison: Current (top) vs Stronger proposal (bottom)
    # Read extrema metadata from CSVs to label exact bass_att and nonzero_mask_pct
    def load_extrema_label(csv_path: pathlib.Path, mode: str, prefix: str) -> str:
        best = None
        for line in csv_path.read_text(encoding="utf-8").splitlines()[1:]:
            parts = line.split(",")
            t_s = float(parts[1])
            if not (6.5 <= t_s <= 10.0):
                continue
            ba = float(parts[2])
            nz = float(parts[6])
            if best is None or (mode == "low" and ba < best[0]) or (mode == "high" and ba > best[0]):
                best = (ba, t_s, nz)
        assert best is not None
        return f"{prefix} {mode.upper()} BA={best[0]:.2f} NZ={best[2]:.1f}%"

    comp_tiles = []
    for prefix, folder, csv_name in [
        ("CUR", rdir / "extrema_current", rdir / "current_music.csv"),
        ("STR", rdir / "extrema_stronger", rdir / "stronger_music.csv"),
    ]:
        for mode, fn in (("low", "low_bass.png"), ("high", "high_bass.png")):
            p = folder / fn
            w, h, rgb = read_png_rgb(p)
            tw, th, small = downsample_box(rgb, w, h, 2)  # 640x360 crisp tiles
            lbl = load_extrema_label(csv_name, mode, prefix)
            comp_tiles.append((lbl, tw, th, small))
    build_contact_sheet(comp_tiles, base / "stage1d_reactivity_low_high_compare.png", cols=2)


if __name__ == "__main__":
    main()
