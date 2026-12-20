import os, pathlib, re, struct, subprocess, sys, zlib

PY = sys.executable
EDITOR = r"%USERPROFILE%\Desktop\antigravity\milkdrop_editor.py"
SCRATCH = pathlib.Path(r"%USERPROFILE%\.gemini\antigravity\brain\b3c79c8e-ea01-4202-839c-fa9ee8a11e67\scratch")
CTRL_DIR = SCRATCH / "ctrl_stills"
OUT_BASE = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen")
CLEAN_DIR = OUT_BASE / "stage1e_clean_music"

# Minimal 5x7 bitmap font for labels
FONT = {
    'A': [0x0E,0x11,0x11,0x1F,0x11,0x11,0x11], 'B': [0x1E,0x11,0x11,0x1E,0x11,0x11,0x1E],
    'C': [0x0E,0x11,0x10,0x10,0x10,0x11,0x0E], 'D': [0x1C,0x12,0x11,0x11,0x11,0x12,0x1C],
    'E': [0x1F,0x10,0x10,0x1E,0x10,0x10,0x1F], 'F': [0x1F,0x10,0x10,0x1E,0x10,0x10,0x10],
    'G': [0x0E,0x11,0x10,0x17,0x11,0x11,0x0F], 'H': [0x11,0x11,0x11,0x1F,0x11,0x11,0x11],
    'I': [0x0E,0x04,0x04,0x04,0x04,0x04,0x0E], 'J': [0x07,0x02,0x02,0x02,0x12,0x12,0x0C],
    'K': [0x11,0x12,0x14,0x18,0x14,0x12,0x11], 'L': [0x10,0x10,0x10,0x10,0x10,0x10,0x1F],
    'M': [0x11,0x1B,0x15,0x15,0x11,0x11,0x11], 'N': [0x11,0x19,0x15,0x13,0x11,0x11,0x11],
    'O': [0x0E,0x11,0x11,0x11,0x11,0x11,0x0E], 'P': [0x1E,0x11,0x11,0x1E,0x10,0x10,0x10],
    'Q': [0x0E,0x11,0x11,0x11,0x15,0x12,0x0D], 'R': [0x1E,0x11,0x11,0x1E,0x14,0x12,0x11],
    'S': [0x0F,0x10,0x10,0x0E,0x01,0x01,0x1E], 'T': [0x1F,0x04,0x04,0x04,0x04,0x04,0x04],
    'U': [0x11,0x11,0x11,0x11,0x11,0x11,0x0E], 'V': [0x11,0x11,0x11,0x11,0x11,0x0A,0x04],
    'W': [0x11,0x11,0x11,0x15,0x15,0x1B,0x11], 'X': [0x11,0x11,0x0A,0x04,0x0A,0x11,0x11],
    'Y': [0x11,0x11,0x0A,0x04,0x04,0x04,0x04], 'Z': [0x1F,0x01,0x02,0x04,0x08,0x10,0x1F],
    '0': [0x0E,0x11,0x13,0x15,0x19,0x11,0x0E], '1': [0x04,0x0C,0x04,0x04,0x04,0x04,0x0E],
    '2': [0x0E,0x11,0x01,0x02,0x04,0x08,0x1F], '3': [0x1E,0x01,0x01,0x0E,0x01,0x01,0x1E],
    '4': [0x02,0x06,0x0A,0x12,0x1F,0x02,0x02], '5': [0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E],
    '6': [0x06,0x08,0x10,0x1E,0x11,0x11,0x0E], '7': [0x1F,0x01,0x02,0x04,0x08,0x08,0x08],
    '8': [0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E], '9': [0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C],
    '.': [0x00,0x00,0x00,0x00,0x00,0x0C,0x0C], ':': [0x00,0x0C,0x0C,0x00,0x0C,0x0C,0x00],
    '=': [0x00,0x00,0x1F,0x00,0x1F,0x00,0x00], '%': [0x18,0x19,0x02,0x04,0x08,0x13,0x03],
    '-': [0x00,0x00,0x00,0x1F,0x00,0x00,0x00], '+': [0x00,0x04,0x04,0x1F,0x04,0x04,0x00],
    ' ': [0x00,0x00,0x00,0x00,0x00,0x00,0x00], '_': [0x00,0x00,0x00,0x00,0x00,0x00,0x1F],
    '/': [0x01,0x02,0x02,0x04,0x08,0x08,0x10], '(': [0x02,0x04,0x08,0x08,0x08,0x04,0x02],
    ')': [0x08,0x04,0x02,0x02,0x02,0x04,0x08],
}

def read_png(path):
    data = pathlib.Path(path).read_bytes()
    pos = 8; idat = bytearray(); w = h = ct = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, _, ct = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    bpp = 3 if ct == 2 else 4
    stride = w * bpp
    out = bytearray(w * h * 3)
    idx = 0
    for y in range(h):
        ftype = raw[idx]; idx += 1
        row = raw[idx:idx+stride]; idx += stride
        assert ftype == 0, f"Unexpected filter {ftype}"
        if bpp == 3:
            out[y*w*3:(y+1)*w*3] = row
        else:
            for x in range(w):
                out[(y*w+x)*3:(y*w+x)*3+3] = row[x*4:x*4+3]
    return w, h, out

def write_png_topdown(path, w, h, rgb):
    scan = bytearray()
    rb = w * 3
    for y in range(h):
        scan.append(0)
        scan.extend(rgb[y*rb:(y+1)*rb])
    def chunk(t, d):
        return struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(scan), 6)) + chunk(b"IEND", b"")
    pathlib.Path(path).write_bytes(png)

def downsample_2x(w, h, rgb):
    nw, nh = w // 2, h // 2
    out = bytearray(nw * nh * 3)
    for y in range(nh):
        r0 = (2 * y) * w * 3
        r1 = (2 * y + 1) * w * 3
        dst = y * nw * 3
        for x in range(nw):
            o0 = r0 + (2 * x) * 3
            o1 = r1 + (2 * x) * 3
            d = dst + x * 3
            for c in range(3):
                out[d + c] = (rgb[o0+c] + rgb[o0+3+c] + rgb[o1+c] + rgb[o1+3+c]) >> 2
    return nw, nh, out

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

# 1) Verify clean music frames have ZERO non-black pixels in 16px border & build clean contact sheet
music_files = sorted(CLEAN_DIR.glob("cycle_*.png"))
assert len(music_files) == 8, f"Expected 8 music frames, found {len(music_files)}"
tw, th = 640, 360
lbl_h = 28
gap = 6
cols, rows = 4, 2
cw = cols * tw + (cols + 1) * gap
ch = rows * (th + lbl_h) + (rows + 1) * gap
sheet = bytearray(cw * ch * 3)
for i in range(0, len(sheet), 3):
    sheet[i:i+3] = b"\x16\x18\x1e"

print("=== CLEAN MUSIC FRAME BORDER CHECK ===")
for idx, fp in enumerate(music_files):
    w, h, rgb = read_png(fp)
    # check all 4 corners and entire 16x16 top-left box
    tl_nonzero = 0
    for yy in range(16):
        for xx in range(16):
            o = (yy * w + xx) * 3
            if rgb[o] or rgb[o+1] or rgb[o+2]:
                tl_nonzero += 1
    # exact pure black %
    pb = sum(1 for k in range(0, len(rgb), 3) if rgb[k] == 0 and rgb[k+1] == 0 and rgb[k+2] == 0)
    pb_pct = 100.0 * pb / (w * h)
    print(f"  {fp.name}: tl_16x16_nonzero={tl_nonzero}, pure_black={pb_pct:.2f}%")
    assert tl_nonzero == 0, f"Stray pixel in {fp.name}!"
    dw, dh, drgb = downsample_2x(w, h, rgb)
    r_i, c_i = divmod(idx, cols)
    ox = gap + c_i * (tw + gap)
    oy = gap + r_i * (th + lbl_h + gap)
    for y in range(dh):
        src = y * dw * 3
        dst = ((oy + y) * cw + ox) * 3
        sheet[dst:dst+dw*3] = drgb[src:src+dw*3]
    m = re.search(r"t([0-9.]+)s", fp.name)
    ts = m.group(1) if m else "?"
    draw_text(sheet, cw, ch, ox + 8, oy + th + 6, f"T={ts}S  BLACK {pb_pct:.1f}%", scale=2)

clean_sheet_path = OUT_BASE / "stage1e_music_clean_contact_sheet.png"
write_png_topdown(clean_sheet_path, cw, ch, sheet)
print(f"Saved clean music sheet: {clean_sheet_path}")

# 2) Render 9 controlled stills (3 variants x bass_att=1.0, 2.0, 3.0) at fixed t=8.0s
variants = [("current", "CURRENT"), ("half", "HALF (+12R/+25G)"), ("strong", "STRONG")]
bvals = [1, 2, 3]
results = {}
print("\n=== CONTROLLED STILLS (t=8.0s fixed, bass_att=1.0, 2.0, 3.0) ===")
for vkey, vlabel in variants:
    for b in bvals:
        preset = CTRL_DIR / f"ctrl_{vkey}_b{b}.milk"
        out_png = CTRL_DIR / f"ctrl_{vkey}_b{b}.png"
        cmd = [
            PY, EDITOR, str(preset),
            "--verify-seconds", "1.2",
            "--max-seconds", "20",
            "--audio-stimulus", "silence",
            "--save-png", str(out_png),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        out = proc.stdout
        m_pb = re.search(r"pure_black_pct=([0-9.]+)%", out)
        m_lu = re.search(r"mean_luma=([0-9.]+)", out)
        m_ram = re.search(r"peak_ram_mb=([0-9.]+)", out)
        m_gl = re.search(r"GL errors=(\d+)", out)
        pb = float(m_pb.group(1)) if m_pb else -1.0
        lu = float(m_lu.group(1)) if m_lu else -1.0
        ram = float(m_ram.group(1)) if m_ram else -1.0
        gl = int(m_gl.group(1)) if m_gl else -1
        print(f"  {vkey:7s} bass_att={b}.0 -> exit={proc.returncode}, GL_err={gl}, black={pb:.2f}%, luma={lu:.4f}, peak_ram={ram:.1f} MB")
        assert proc.returncode == 0 and gl == 0, f"Failed {vkey} b={b}: {out}\n{proc.stderr}"
        results[(vkey, b)] = (out_png, pb, lu)

# Assemble 3x3 contact sheet
g_cols, g_rows = 3, 3
gcw = g_cols * tw + (g_cols + 1) * gap
gch = g_rows * (th + lbl_h) + (g_rows + 1) * gap
grid = bytearray(gcw * gch * 3)
for i in range(0, len(grid), 3):
    grid[i:i+3] = b"\x16\x18\x1e"

for ri, (vkey, vlabel) in enumerate(variants):
    for ci, b in enumerate(bvals):
        fp, pb, lu = results[(vkey, b)]
        w, h, rgb = read_png(fp)
        dw, dh, drgb = downsample_2x(w, h, rgb)
        ox = gap + ci * (tw + gap)
        oy = gap + ri * (th + lbl_h + gap)
        for y in range(dh):
            src = y * dw * 3
            dst = ((oy + y) * gcw + ox) * 3
            grid[dst:dst+dw*3] = drgb[src:src+dw*3]
        draw_text(grid, gcw, gch, ox + 8, oy + th + 6, f"{vlabel} B={b}.0  BLK={pb:.1f}%  L={lu:.3f}", scale=2)

ctrl_sheet_path = OUT_BASE / "stage1e_controlled_bass_1_2_3.png"
write_png_topdown(ctrl_sheet_path, gcw, gch, grid)
print(f"Saved controlled 3x3 sheet: {ctrl_sheet_path}")
