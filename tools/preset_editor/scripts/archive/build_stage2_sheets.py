import pathlib, re, struct, zlib

OUT = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage2_freq_percentile")

# Reuse minimal 5x7 font
FONT = {
    'A': [0x0E,0x11,0x11,0x1F,0x11,0x11,0x11], 'B': [0x1E,0x11,0x11,0x1E,0x11,0x11,0x1E],
    'C': [0x0E,0x11,0x10,0x10,0x10,0x11,0x0E], 'D': [0x1C,0x12,0x11,0x11,0x11,0x12,0x1C],
    'E': [0x1F,0x10,0x10,0x1E,0x10,0x10,0x1F], 'F': [0x1F,0x10,0x10,0x1E,0x10,0x10,0x10],
    'G': [0x0E,0x11,0x10,0x17,0x11,0x11,0x0F], 'H': [0x11,0x11,0x11,0x1F,0x11,0x11,0x11],
    'I': [0x0E,0x04,0x04,0x04,0x04,0x04,0x0E], 'K': [0x11,0x12,0x14,0x18,0x14,0x12,0x11],
    'L': [0x10,0x10,0x10,0x10,0x10,0x10,0x1F], 'M': [0x11,0x1B,0x15,0x15,0x11,0x11,0x11],
    'N': [0x11,0x19,0x15,0x13,0x11,0x11,0x11], 'O': [0x0E,0x11,0x11,0x11,0x11,0x11,0x0E],
    'P': [0x1E,0x11,0x11,0x1E,0x10,0x10,0x10], 'R': [0x1E,0x11,0x11,0x1E,0x14,0x12,0x11],
    'S': [0x0F,0x10,0x10,0x0E,0x01,0x01,0x1E], 'T': [0x1F,0x04,0x04,0x04,0x04,0x04,0x04],
    'U': [0x11,0x11,0x11,0x11,0x11,0x11,0x0E], 'V': [0x11,0x11,0x11,0x11,0x11,0x0A,0x04],
    'W': [0x11,0x11,0x11,0x15,0x15,0x1B,0x11],
    'Z': [0x1F,0x01,0x02,0x04,0x08,0x10,0x1F],
    '0': [0x0E,0x11,0x13,0x15,0x19,0x11,0x0E], '1': [0x04,0x0C,0x04,0x04,0x04,0x04,0x0E],
    '2': [0x0E,0x11,0x01,0x02,0x04,0x08,0x1F], '3': [0x1E,0x01,0x01,0x0E,0x01,0x01,0x1E],
    '4': [0x02,0x06,0x0A,0x12,0x1F,0x02,0x02], '5': [0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E],
    '6': [0x06,0x08,0x10,0x1E,0x11,0x11,0x0E], '7': [0x1F,0x01,0x02,0x04,0x08,0x08,0x08],
    '8': [0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E], '9': [0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C],
    '.': [0x00,0x00,0x00,0x00,0x00,0x0C,0x0C], '=': [0x00,0x00,0x1F,0x00,0x1F,0x00,0x00],
    '%': [0x18,0x19,0x02,0x04,0x08,0x13,0x03], ' ': [0x00,0x00,0x00,0x00,0x00,0x00,0x00],
    '(': [0x02,0x04,0x08,0x08,0x08,0x04,0x02], ')': [0x08,0x04,0x02,0x02,0x02,0x04,0x08],
}

def read_png(path):
    data = pathlib.Path(path).read_bytes()
    pos = 8; idat = bytearray(); w = h = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ct = data[pos+4:pos+8]; ch = data[pos+8:pos+8+length]; pos += 12 + length
        if ct == b"IHDR": w, h = struct.unpack(">II", ch[:8])
        elif ct == b"IDAT": idat.extend(ch)
    raw = zlib.decompress(bytes(idat))
    out = bytearray(w * h * 3)
    stride = w * 3
    idx = 0
    for y in range(h):
        idx += 1
        out[y*stride:(y+1)*stride] = raw[idx:idx+stride]
        idx += stride
    return w, h, out

def downsample_2x(w, h, rgb):
    nw, nh = w // 2, h // 2
    out = bytearray(nw * nh * 3)
    for y in range(nh):
        r0 = (2*y)*w*3; r1 = (2*y+1)*w*3; dst = y*nw*3
        for x in range(nw):
            o0 = r0 + 2*x*3; o1 = r1 + 2*x*3; d = dst + x*3
            for c in range(3):
                out[d+c] = (rgb[o0+c] + rgb[o0+3+c] + rgb[o1+c] + rgb[o1+3+c]) >> 2
    return nw, nh, out

def write_png(path, w, h, rgb):
    scan = bytearray(); rb = w * 3
    for y in range(h):
        scan.append(0); scan.extend(rgb[y*rb:(y+1)*rb])
    def chunk(t, d):
        return struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    pathlib.Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(scan), 6)) + chunk(b"IEND", b""))

def draw_text(buf, bw, bh, x0, y0, text, color=(235, 240, 245), scale=2):
    cx = x0
    for ch in text.upper():
        g = FONT.get(ch, FONT[' '])
        for ry, bits in enumerate(g):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    for sy in range(scale):
                        py = y0 + ry * scale + sy
                        if 0 <= py < bh:
                            for sx in range(scale):
                                px = cx + rx * scale + sx
                                if 0 <= px < bw:
                                    off = (py * bw + px) * 3
                                    buf[off:off+3] = bytes(color)
        cx += 6 * scale

def build_sheet(frame_dir, out_png, extra_labels=None):
    files = sorted(frame_dir.glob("cycle_*.png"))
    tw, th, lbl_h, gap, cols, rows = 640, 360, 28, 6, 4, 2
    cw = cols * tw + (cols + 1) * gap
    ch = rows * (th + lbl_h) + (rows + 1) * gap
    sheet = bytearray(cw * ch * 3)
    for i in range(0, len(sheet), 3): sheet[i:i+3] = b"\x16\x18\x1e"
    for idx, fp in enumerate(files[:8]):
        w, h, rgb = read_png(fp)
        tl_nz = sum(1 for yy in range(16) for xx in range(16) if rgb[(yy*w+xx)*3] or rgb[(yy*w+xx)*3+1] or rgb[(yy*w+xx)*3+2])
        assert tl_nz == 0, f"Stray top-left pixel in {fp}!"
        pb = sum(1 for k in range(0, len(rgb), 3) if rgb[k] == 0 and rgb[k+1] == 0 and rgb[k+2] == 0)
        pb_pct = 100.0 * pb / (w * h)
        dw, dh, drgb = downsample_2x(w, h, rgb)
        ri, ci = divmod(idx, cols)
        ox = gap + ci * (tw + gap); oy = gap + ri * (th + lbl_h + gap)
        for y in range(dh):
            sheet[((oy+y)*cw+ox)*3 : ((oy+y)*cw+ox+dw)*3] = drgb[y*dw*3 : (y+1)*dw*3]
        m = re.search(r"t([0-9.]+)s", fp.name)
        ts = m.group(1) if m else "?"
        lbl = f"T={ts}S  BLK={pb_pct:.1f}%"
        if extra_labels and idx < len(extra_labels):
            lbl += f"  {extra_labels[idx]}"
        draw_text(sheet, cw, ch, ox + 8, oy + th + 6, lbl, scale=2)
    write_png(out_png, cw, ch, sheet)
    print(f"Built {out_png} (all 8 frames tl_16x16=0)")

am_pcts = ["B1=92%", "B1=82%", "B1=55%", "B1=29%", "B1=3%", "B1=18%", "B1=45%", "B1=68%"]
build_sheet(OUT / "am_frames", OUT / "stage2_am_sweep_contact_sheet.png", am_pcts)
build_sheet(OUT / "music_frames", OUT / "stage2_music_contact_sheet.png", ["WARMUP", "LIVE", "LIVE", "LIVE", "LIVE", "LIVE", "LIVE", "LIVE"])
