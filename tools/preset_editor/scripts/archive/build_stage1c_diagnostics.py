import pathlib
import struct
import wave
import zlib

# Import helpers from build_stage1b_diagnostics.py in the same scratch folder
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_stage1b_diagnostics import (
    boost_16x,
    build_contact_sheet,
    downsample_box,
    downsample_max,
    draw_text,
    nonzero_mask,
    pure_black_pct,
    read_png_rgb,
    write_png_rgb,
)


def center_crop_zoom2x(rgb: bytes, w: int, h: int, crop_w: int = 300, crop_h: int = 300) -> tuple[int, int, bytes]:
    x0 = (w - crop_w) // 2
    y0 = (h - crop_h) // 2
    ow, oh = crop_w * 2, crop_h * 2
    out = bytearray(ow * oh * 3)
    for cy in range(crop_h):
        src_row = (y0 + cy) * w * 3
        for cx in range(crop_w):
            off = src_row + (x0 + cx) * 3
            r, g, b = rgb[off], rgb[off + 1], rgb[off + 2]
            for dy in (0, 1):
                dst_row = (cy * 2 + dy) * ow * 3
                for dx in (0, 1):
                    doff = dst_row + (cx * 2 + dx) * 3
                    out[doff] = r
                    out[doff + 1] = g
                    out[doff + 2] = b
    return ow, oh, bytes(out)


def compare_two_pngs(p1: pathlib.Path, p2: pathlib.Path) -> tuple[float, int, float]:
    w1, h1, a = read_png_rgb(p1)
    w2, h2, b = read_png_rgb(p2)
    assert (w1, h1) == (w2, h2)
    diff_px = 0
    max_abs = 0
    sum_abs = 0
    for i in range(0, len(a), 3):
        m = max(abs(a[i] - b[i]), abs(a[i + 1] - b[i + 1]), abs(a[i + 2] - b[i + 2]))
        if m > 0:
            diff_px += 1
            if m > max_abs:
                max_abs = m
        sum_abs += abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2])
    total = w1 * h1
    return 100.0 * diff_px / total, max_abs, sum_abs / (total * 3.0)


def main():
    base = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen")

    # 1. Stage 1c full-res 16x boost & nonzero mask (t=28.5s final)
    src_final = base / "stage1c_final_t28s.png"
    w, h, rgb_final = read_png_rgb(src_final)
    pb_final = pure_black_pct(rgb_final, w, h)
    write_png_rgb(base / "stage1c_final_16x_boost.png", w, h, boost_16x(rgb_final))
    write_png_rgb(base / "stage1c_final_nonzero_mask.png", w, h, nonzero_mask(rgb_final))
    print(f"Final t28s: pure_black={pb_final:.2f}% -> saved 16x boost & nonzero mask")

    # 2. Stage 1c 8-frame full-cycle contact sheets (normal, 16x boost, nonzero mask)
    cdir = base / "stage1c_cycle"
    normal_tiles, boost_tiles, mask_tiles = [], [], []
    for p in sorted(cdir.glob("cycle_*.png")):
        w, h, rgb = read_png_rgb(p)
        pb = pure_black_pct(rgb, w, h)
        t_str = p.stem.split("_t", 1)[1]
        label = f"T={t_str}  BLK={pb:.1f}%"
        tw, th, sn = downsample_box(rgb, w, h, 3)
        _, _, sb = downsample_max(boost_16x(rgb), w, h, 3)
        _, _, sm = downsample_max(nonzero_mask(rgb), w, h, 3)
        normal_tiles.append((label, tw, th, sn))
        boost_tiles.append((label, tw, th, sb))
        mask_tiles.append((label, tw, th, sm))
    build_contact_sheet(normal_tiles, base / "stage1c_cycle_contact_sheet.png", cols=4)
    build_contact_sheet(boost_tiles, base / "stage1c_cycle_16x_boost.png", cols=4)
    build_contact_sheet(mask_tiles, base / "stage1c_cycle_nonzero_mask.png", cols=4)

    # 3. Before / After nucleus center crops at t=2s and t=28s (2x zoom of 300x300 center -> 600x600 tiles)
    for label_t, before_p, after_p, out_name in [
        (
            "2S",
            base / "step6_final_t2s.png",
            base / "stage1c_check" / "cycle_00_t02.0s.png",
            "stage1c_nucleus_before_after_2s.png",
        ),
        (
            "28S",
            base / "step6_final.png",
            base / "stage1c_final_t28s.png",
            "stage1c_nucleus_before_after_28s.png",
        ),
    ]:
        wb, hb, rb = read_png_rgb(before_p)
        wa, ha, ra = read_png_rgb(after_p)
        cw, ch, crop_b = center_crop_zoom2x(rb, wb, hb, 300, 300)
        _, _, crop_a = center_crop_zoom2x(ra, wa, ha, 300, 300)
        build_contact_sheet(
            [
                (f"BEFORE (1B) T={label_t}", cw, ch, crop_b),
                (f"AFTER (-25% NUC) T={label_t}", cw, ch, crop_a),
            ],
            base / out_name,
            cols=2,
        )

    # 4. Real-music 8-frame contact sheet + quantitative silence vs music diff at matched timestamps
    mdir = base / "stage1c_music"
    music_tiles = []
    for p in sorted(mdir.glob("cycle_*.png")):
        w, h, rgb = read_png_rgb(p)
        pb = pure_black_pct(rgb, w, h)
        t_str = p.stem.split("_t", 1)[1]
        label = f"MUSIC T={t_str} BLK={pb:.1f}%"
        tw, th, sn = downsample_box(rgb, w, h, 3)
        music_tiles.append((label, tw, th, sn))
    build_contact_sheet(music_tiles, base / "stage1c_music_contact_sheet.png", cols=4)

    print("\n=== Silence vs Real-Music Matched-Time Frame Diffs ===")
    pairs = [
        ("t=4.0s", cdir / "cycle_01_t04.0s.png", mdir / "cycle_02_t04.0s.png"),
        ("t=8.0s", cdir / "cycle_02_t08.0s.png", mdir / "cycle_05_t08.0s.png"),
        ("t=12.0s", cdir / "cycle_03_t12.0s.png", mdir / "cycle_07_t12.0s.png"),
    ]
    for lbl, sp, mp in pairs:
        if sp.is_file() and mp.is_file():
            dpct, mx, mn = compare_two_pngs(sp, mp)
            print(f"  {lbl}: differing_pixels={dpct:.2f}%, max_abs_diff={mx}, mean_abs_diff={mn:.3f}")

    # Report WAV clip metadata
    wav_p = pathlib.Path(r"%USERPROFILE%\Music\Jamida\Jamida - Shelter EP (2018)\Shelter_MASTER_Digital_4424.wav")
    with wave.open(str(wav_p), "rb") as wf:
        print(
            f"\nWAV info: {wav_p.name} | {wf.getnchannels()}ch | {wf.getsampwidth()*8}-bit | "
            f"{wf.getframerate()} Hz | total={wf.getnframes()/wf.getframerate():.1f}s | excerpt=60.0s..72.2s (12.2s)"
        )


if __name__ == "__main__":
    main()
