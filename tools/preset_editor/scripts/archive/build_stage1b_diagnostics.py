import pathlib
import struct
import zlib

# Minimal 5x7 uppercase/digit/punctuation bitmap font (each char is 7 rows of 5 bits)
FONT_5X7 = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 12, 12],
    ":": [0, 12, 12, 0, 12, 12, 0],
    "=": [0, 0, 31, 0, 31, 0, 0],
    "%": [25, 25, 2, 4, 8, 19, 19],
    "-": [0, 0, 0, 31, 0, 0, 0],
    "/": [1, 2, 2, 4, 8, 8, 16],
    "(": [2, 4, 8, 8, 8, 4, 2],
    ")": [8, 4, 2, 2, 2, 4, 8],
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 2, 4, 8, 31],
    "3": [31, 2, 4, 2, 1, 17, 14],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 2, 12],
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "D": [28, 18, 17, 17, 17, 18, 28],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 15],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "V": [17, 17, 17, 17, 17, 10, 4],
    "W": [17, 17, 17, 21, 21, 27, 17],
    "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4],
    "Z": [31, 1, 2, 4, 8, 16, 31],
}


def read_png_rgb(path: pathlib.Path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    idat = bytearray()
    w = h = 0
    while pos < len(data):
        length = struct.unpack("!I", data[pos : pos + 4])[0]
        ctype = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bd, ct, *_ = struct.unpack("!IIBBBBB", chunk)
            assert bd == 8 and ct == 2
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    stride = w * 3
    out = bytearray(w * h * 3)
    for y in range(h):
        row_start = y * (stride + 1) + 1
        out[y * stride : (y + 1) * stride] = raw[row_start : row_start + stride]
    return w, h, bytes(out)


def write_png_rgb(path: pathlib.Path, w: int, h: int, rgb: bytes):
    stride = w * 3
    scan = bytearray()
    for y in range(h):
        scan.append(0)
        scan.extend(rgb[y * stride : (y + 1) * stride])

    def chunk(ct: bytes, d: bytes) -> bytes:
        return struct.pack("!I", len(d)) + ct + d + struct.pack("!I", zlib.crc32(ct + d) & 0xFFFFFFFF)

    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(scan), 6)) + chunk(b"IEND", b"")
    path.write_bytes(out)


def pure_black_pct(rgb: bytes, w: int, h: int) -> float:
    mv = memoryview(rgb)
    pb = sum(1 for r, g, b in zip(mv[0::3], mv[1::3], mv[2::3]) if r == 0 and g == 0 and b == 0)
    return 100.0 * pb / (w * h)


def boost_16x(rgb: bytes) -> bytes:
    return bytes(min(255, b * 16) for b in rgb)


def nonzero_mask(rgb: bytes) -> bytes:
    out = bytearray(len(rgb))
    for i in range(0, len(rgb), 3):
        if rgb[i] or rgb[i + 1] or rgb[i + 2]:
            out[i] = 255
            out[i + 1] = 255
            out[i + 2] = 255
    return bytes(out)


def downsample_box(rgb: bytes, w: int, h: int, factor: int) -> tuple[int, int, bytes]:
    nw, nh = w // factor, h // factor
    out = bytearray(nw * nh * 3)
    inv = 1.0 / (factor * factor)
    for ny in range(nh):
        y0 = ny * factor
        for nx in range(nw):
            x0 = nx * factor
            sr = sg = sb = 0
            for dy in range(factor):
                row = (y0 + dy) * w * 3
                for dx in range(factor):
                    off = row + (x0 + dx) * 3
                    sr += rgb[off]
                    sg += rgb[off + 1]
                    sb += rgb[off + 2]
            dst = (ny * nw + nx) * 3
            out[dst] = int(round(sr * inv))
            out[dst + 1] = int(round(sg * inv))
            out[dst + 2] = int(round(sb * inv))
    return nw, nh, bytes(out)


def downsample_max(rgb: bytes, w: int, h: int, factor: int) -> tuple[int, int, bytes]:
    """Max-pool downsample so no single non-zero pixel is hidden by averaging."""
    nw, nh = w // factor, h // factor
    out = bytearray(nw * nh * 3)
    for ny in range(nh):
        y0 = ny * factor
        for nx in range(nw):
            x0 = nx * factor
            mr = mg = mb = 0
            for dy in range(factor):
                row = (y0 + dy) * w * 3
                for dx in range(factor):
                    off = row + (x0 + dx) * 3
                    if rgb[off] > mr: mr = rgb[off]
                    if rgb[off + 1] > mg: mg = rgb[off + 1]
                    if rgb[off + 2] > mb: mb = rgb[off + 2]
            dst = (ny * nw + nx) * 3
            out[dst] = mr
            out[dst + 1] = mg
            out[dst + 2] = mb
    return nw, nh, bytes(out)


def draw_text(canvas: bytearray, cw: int, ch: int, x: int, y: int, text: str, scale: int = 2, color=(235, 235, 235)):
    cx = x
    for ch_c in text.upper():
        glyph = FONT_5X7.get(ch_c, FONT_5X7[" "])
        for row_i, bits in enumerate(glyph):
            for col_i in range(5):
                if bits & (1 << (4 - col_i)):
                    for sy in range(scale):
                        py = y + row_i * scale + sy
                        if py < 0 or py >= ch:
                            continue
                        for sx in range(scale):
                            px = cx + col_i * scale + sx
                            if 0 <= px < cw:
                                off = (py * cw + px) * 3
                                canvas[off] = color[0]
                                canvas[off + 1] = color[1]
                                canvas[off + 2] = color[2]
        cx += 6 * scale


def build_contact_sheet(tiles: list[tuple[str, int, int, bytes]], out_path: pathlib.Path, cols: int = 4):
    assert tiles
    tw, th = tiles[0][1], tiles[0][2]
    rows = (len(tiles) + cols - 1) // cols
    pad = 12
    label_h = 30
    cw = cols * tw + (cols + 1) * pad
    ch = rows * (th + label_h) + (rows + 1) * pad
    canvas = bytearray([22, 24, 28] * (cw * ch))

    for idx, (label, w, h, rgb) in enumerate(tiles):
        r = idx // cols
        c = idx % cols
        ox = pad + c * (tw + pad)
        oy = pad + r * (th + label_h + pad)
        # 1 px border around tile
        for bx in range(ox - 1, ox + tw + 1):
            for by in (oy - 1, oy + th):
                off = (by * cw + bx) * 3
                canvas[off : off + 3] = bytes((65, 70, 80))
        for by in range(oy - 1, oy + th + 1):
            for bx in (ox - 1, ox + tw):
                off = (by * cw + bx) * 3
                canvas[off : off + 3] = bytes((65, 70, 80))
        # Blit tile
        for y in range(h):
            src0 = y * w * 3
            dst0 = ((oy + y) * cw + ox) * 3
            canvas[dst0 : dst0 + w * 3] = rgb[src0 : src0 + w * 3]
        # Draw label underneath
        draw_text(canvas, cw, ch, ox + 4, oy + th + 8, label, scale=2, color=(230, 235, 245))

    write_png_rgb(out_path, cw, ch, bytes(canvas))
    print(f"Saved contact sheet: {out_path} ({cw}x{ch})")


def main():
    base = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen")
    cdir = base / "cycle"

    # 1. Full-res 16x brightness copy and non-zero mask for the final result (step6_final.png AND step6_final_t2s.png)
    for stem in ("step6_final_t2s", "step6_final"):
        src = base / f"{stem}.png"
        if not src.is_file():
            continue
        w, h, rgb = read_png_rgb(src)
        pb = pure_black_pct(rgb, w, h)
        b16 = boost_16x(rgb)
        msk = nonzero_mask(rgb)
        write_png_rgb(base / f"{stem}_16x_boost.png", w, h, b16)
        write_png_rgb(base / f"{stem}_nonzero_mask.png", w, h, msk)
        print(f"Processed {src.name}: pure_black={pb:.2f}% -> saved 16x boost & nonzero mask")

    # 2. Full orbital cycle contact sheets (normal, 16x boost, nonzero mask)
    cycle_files = sorted(cdir.glob("cycle_*.png"))
    normal_tiles = []
    boost_tiles = []
    mask_tiles = []
    for p in cycle_files:
        w, h, rgb = read_png_rgb(p)
        pb = pure_black_pct(rgb, w, h)
        # Extract timestamp from filename cycle_00_t00.5s.png
        t_str = p.stem.split("_t", 1)[1]
        label = f"T={t_str}  BLK={pb:.1f}%"
        tw, th, small_norm = downsample_box(rgb, w, h, 3)  # 1280x720 -> 426x240
        _, _, small_b16 = downsample_max(boost_16x(rgb), w, h, 3)
        _, _, small_msk = downsample_max(nonzero_mask(rgb), w, h, 3)
        normal_tiles.append((label, tw, th, small_norm))
        boost_tiles.append((label, tw, th, small_b16))
        mask_tiles.append((label, tw, th, small_msk))

    build_contact_sheet(normal_tiles, base / "cycle_contact_sheet.png", cols=4)
    build_contact_sheet(boost_tiles, base / "cycle_contact_sheet_16x_boost.png", cols=4)
    build_contact_sheet(mask_tiles, base / "cycle_contact_sheet_nonzero_mask.png", cols=4)


if __name__ == "__main__":
    main()
