import csv, os, struct, zlib, time

base = r"%USERPROFILE%\Desktop\antigravity\notes\stage1_hydrogen"
s1d = os.path.join(base, "stage1d_reactivity")

def read_png_rgb(path):
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    idat = bytearray()
    w = h = ct = bd = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    bpp = 3 if ct == 2 else 4
    stride = w * bpp
    # unfilter first 6 rows only for corner check
    prev = bytearray(stride)
    rows = []
    idx = 0
    for y in range(min(6, h)):
        ftype = raw[idx]; idx += 1
        row = bytearray(raw[idx:idx+stride]); idx += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i-bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                a = row[i-bpp] if i >= bpp else 0
                b = prev[i]
                row[i] = (row[i] + ((a + b) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = row[i-bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i-bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        rows.append(bytes(row))
        prev = row
    return w, h, bpp, rows

print("=== CORNER PIXELS IN music_frames/*.png ===")
mf_dir = os.path.join(s1d, "music_frames")
if os.path.isdir(mf_dir):
    for fn in sorted(os.listdir(mf_dir)):
        if not fn.endswith(".png"):
            continue
        p = os.path.join(mf_dir, fn)
        w, h, bpp, rows = read_png_rgb(p)
        pts = [(0,0), (1,0), (4,0), (8,0), (11,0), (12,0), (0,3), (0,4)]
        vals = []
        for x, y in pts:
            off = x * bpp
            rgb = tuple(rows[y][off:off+3])
            vals.append(f"({x},{y})={rgb}")
        print(f"{fn} ({w}x{h}): " + " ".join(vals))

print("\n=== CORNER PIXELS IN LOCKED stage1c_final_t28s.png ===")
for rel in ["stage1c/cycle_07_t28_0s.png", "stage1c_final_t28s.png"]:
    p = os.path.join(base, rel)
    if os.path.exists(p):
        w, h, bpp, rows = read_png_rgb(p)
        pts = [(0,0), (1,0), (4,0), (8,0), (11,0), (12,0), (0,3), (0,4)]
        vals = [f"({x},{y})={tuple(rows[y][x*bpp:x*bpp+3])}" for x, y in pts]
        print(f"{rel} ({w}x{h}): " + " ".join(vals))

print("\n=== CSV TELEMETRY STATS (current_music.csv & stronger_music.csv & current_silence.csv) ===")
def pct(sorted_vals, p):
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * p / 100.0
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = k - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac

for fn in ["current_silence.csv", "current_music.csv", "stronger_music.csv"]:
    p = os.path.join(s1d, fn)
    if not os.path.exists(p):
        print(f"MISSING: {p}")
        continue
    rows = []
    with open(p, "r", newline="") as f:
        r = csv.DictReader(f)
        cols = r.fieldnames
        for row in r:
            rows.append(row)
    print(f"\n--- {fn} (n={len(rows)}, cols={cols}) ---")
    t_col = "elapsed_s" if "elapsed_s" in cols else ("t" if "t" in cols else cols[1])
    f_col = "frame" if "frame" in cols else cols[0]
    post2 = [row for row in rows if float(row[t_col]) >= 2.0]
    print(f"Total frames={len(rows)}, post-2s frames={len(post2)}, t_range=[{float(rows[0][t_col]):.3f}, {float(rows[-1][t_col]):.3f}]")
    for col in ["bass_att", "mid_att", "treb_att"]:
        if col not in cols:
            continue
        all_v = [(int(r[f_col]), float(r[t_col]), float(r[col])) for r in rows]
        mx = max(v for _, _, v in all_v)
        mx_frames = [(fi, ti) for fi, ti, v in all_v if v >= mx - 1e-6]
        ge39_all = [fi for fi, _, v in all_v if v >= 3.9]
        post_v = sorted(float(r[col]) for r in post2)
        ge39_post = [v for v in post_v if v >= 3.9]
        print(f"  {col}: max={mx:.4f} first_at_frame={mx_frames[0][0]} (t={mx_frames[0][1]:.3f}s) count_at_max={len(mx_frames)} "
              f"ge3.9_all={len(ge39_all)}/{len(all_v)} ({100*len(ge39_all)/len(all_v):.2f}%) "
              f"ge3.9_post2s={len(ge39_post)}/{len(post_v)} ({100*len(ge39_post)/len(post_v):.2f}%) "
              f"post2s: p50={pct(post_v,50):.4f} p90={pct(post_v,90):.4f} p99={pct(post_v,99):.4f} max_post2s={post_v[-1]:.4f}")

print("\n=== BENCHMARK bytes.count(b'\\x00\\x00\\x00\\xff') vs exact loop on 1280x720 RGBA ===")
w, h = 1280, 720
n_px = w * h
buf = bytearray(n_px * 4)
# fill A=255 everywhere, and set 20% pixels non-black including edge patterns like (0,0,0) vs (1,0,0) vs (0,0,1)
for i in range(n_px):
    o = i * 4
    buf[o+3] = 255
    if i % 5 == 0:
        buf[o] = (i & 0xFF) or 1
        buf[o+1] = (i >> 8) & 0xFF
        buf[o+2] = 0
raw = bytes(buf)
t0 = time.perf_counter()
c_fast = raw.count(b"\x00\x00\x00\xff")
t1 = time.perf_counter()
# verify exact count
c_exact = sum(1 for i in range(0, len(raw), 4) if raw[i] == 0 and raw[i+1] == 0 and raw[i+2] == 0)
t2 = time.perf_counter()
print(f"fast_count={c_fast}, exact_count={c_exact}, match={c_fast==c_exact}, fast_ms={(t1-t0)*1000:.3f}, exact_ms={(t2-t1)*1000:.1f}")
