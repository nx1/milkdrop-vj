import pathlib
import struct
import zlib

def read_png_rgb(path: pathlib.Path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    idat = bytearray()
    w = h = 0
    while pos < len(data):
        length = struct.unpack("!I", data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bd, ct, comp, flt, il = struct.unpack("!IIBBBBB", chunk)
            assert bd == 8 and ct == 2
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    stride = w * 3
    out = bytearray(w * h * 3)
    for y in range(h):
        ftype = raw[y * (stride + 1)]
        assert ftype == 0, f"Unexpected PNG filter {ftype}"
        row_start = y * (stride + 1) + 1
        out[y * stride : (y + 1) * stride] = raw[row_start : row_start + stride]
    return w, h, bytes(out)

def write_png_rgb_topdown(path: pathlib.Path, w: int, h: int, rgb: bytes):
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

base = pathlib.Path(r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen")
w1, h1, a = read_png_rgb(base / "step4_black_gate.png")
w2, h2, b = read_png_rgb(base / "step5_hygiene.png")
assert (w1, h1) == (w2, h2)

diff_raw = bytearray(w1 * h1 * 3)
diff_16x = bytearray(w1 * h1 * 3)
nonzero_pixels = 0
max_abs = 0
sum_abs = 0
for i in range(0, len(a), 3):
    dr = abs(a[i] - b[i])
    dg = abs(a[i+1] - b[i+1])
    db = abs(a[i+2] - b[i+2])
    m = max(dr, dg, db)
    if m > 0:
        nonzero_pixels += 1
        if m > max_abs:
            max_abs = m
    sum_abs += dr + dg + db
    diff_raw[i] = dr
    diff_raw[i+1] = dg
    diff_raw[i+2] = db
    diff_16x[i] = min(255, dr * 16)
    diff_16x[i+1] = min(255, dg * 16)
    diff_16x[i+2] = min(255, db * 16)

total_px = w1 * h1
print(f"Step 4 vs Step 5 ({w1}x{h1}):")
print(f"  differing pixels : {nonzero_pixels} / {total_px} ({100.0*nonzero_pixels/total_px:.4f}%)")
print(f"  max abs channel  : {max_abs}")
print(f"  mean abs channel : {sum_abs / (total_px * 3):.6f}")
write_png_rgb_topdown(base / "step4_vs_step5_diff_16x.png", w1, h1, bytes(diff_16x))
print("Saved:", base / "step4_vs_step5_diff_16x.png")
