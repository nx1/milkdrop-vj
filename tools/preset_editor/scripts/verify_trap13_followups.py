import pathlib, re, struct, subprocess, sys, tempfile, zlib

PY = sys.executable
TOOLS = pathlib.Path(r"C:\dev\vj\tools\preset_editor")
ED = TOOLS / "milkdrop_editor.py"

def read_png_centroid(path, chan_idx, thresh=100):
    data = pathlib.Path(path).read_bytes()
    pos = 8; idat = bytearray(); w = h = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ct = data[pos+4:pos+8]; ch = data[pos+8:pos+8+length]; pos += 12 + length
        if ct == b"IHDR": w, h = struct.unpack(">II", ch[:8])
        elif ct == b"IDAT": idat.extend(ch)
    raw = zlib.decompress(bytes(idat))
    stride = w * 3; idx = 0
    sx = sy = n = 0.0
    for y in range(h):
        idx += 1
        row = raw[idx:idx+stride]; idx += stride
        for x in range(w):
            o = x * 3
            val = row[o + chan_idx]
            other = max(row[o + (chan_idx + 1) % 3], row[o + (chan_idx + 2) % 3])
            if val >= thresh and val > other + 40:
                sx += x; sy += y; n += 1
    if n == 0:
        return None, 0
    return (sx / n, sy / n, (sx / n) / w, (sy / n) / h), int(n)

# 1. PSVERSION_COMP=0 test (wave at (0.30, 0.25) red, shape at (0.70, 0.25) blue, NO comp shader)
COMP0_MILK = """\
MILKDROP_PRESET_VERSION=201
PSVERSION=2
PSVERSION_WARP=2
PSVERSION_COMP=0
[preset00]
fRating=3.000000
fGammaAdj=1.000
fDecay=0.000
fVideoEchoAlpha=0.000
fWaveAlpha=0.000
fWaveScale=1.000
shapecode_0_enabled=1
shapecode_0_sides=16
shapecode_0_additive=0
shapecode_0_thickOutline=0
shapecode_0_textured=0
shapecode_0_num_inst=1
shapecode_0_x=0.700
shapecode_0_y=0.250
shapecode_0_rad=0.030
shapecode_0_r=0.000
shapecode_0_g=0.000
shapecode_0_b=1.000
shapecode_0_a=1.000
shapecode_0_r2=0.000
shapecode_0_g2=0.000
shapecode_0_b2=1.000
shapecode_0_a2=1.000
wavecode_0_enabled=1
wavecode_0_samples=64
wavecode_0_bUseDots=0
wavecode_0_bDrawThick=1
wavecode_0_bAdditive=0
wavecode_0_r=0.990
wavecode_0_g=0.000
wavecode_0_b=0.000
wavecode_0_a=0.990
wave_0_per_point1=x = 0.30 + (sample - 0.5) * 0.01; y = 0.25; r = 0.99; g = 0.0; b = 0.0; a = 0.99;
warp_1=`shader_body
warp_2=`{
warp_3=`    ret = float3(0.0, 0.0, 0.0);
warp_4=`}
"""

# 2. Warp feedback mapping test:
#    Frame N draws red wave at raw (0.30, 0.25) and blue shape at raw (0.70, 0.25).
#    On Frame N+1, warp shifts sampler_main by uv + float2(0.0, 0.15) into the GREEN channel!
#    Remember: in comp, uv.y=0 is TOP, uv.y=1 is BOTTOM.
#    If warp samples GetPixel(uv + float2(0, +0.15)), and the green copy appears ABOVE (smaller py) by 0.15*H,
#    then warp uv.y increases DOWNWARD (same as comp!); if it appears BELOW (larger py), warp uv.y increases UPWARD!
WARP_MAP_MILK = """\
MILKDROP_PRESET_VERSION=201
PSVERSION=2
PSVERSION_WARP=2
PSVERSION_COMP=2
[preset00]
fRating=3.000000
fGammaAdj=1.000
fDecay=0.000
fWaveAlpha=0.000
fWaveScale=1.000
shapecode_0_enabled=1
shapecode_0_sides=16
shapecode_0_additive=0
shapecode_0_num_inst=1
shapecode_0_x=0.700
shapecode_0_y=0.250
shapecode_0_rad=0.025
shapecode_0_r=0.000
shapecode_0_g=0.000
shapecode_0_b=1.000
shapecode_0_a=1.000
shapecode_0_r2=0.000
shapecode_0_g2=0.000
shapecode_0_b2=1.000
shapecode_0_a2=1.000
wavecode_0_enabled=1
wavecode_0_samples=64
wavecode_0_bUseDots=0
wavecode_0_bDrawThick=1
wavecode_0_bAdditive=0
wavecode_0_r=0.990
wavecode_0_g=0.000
wavecode_0_b=0.000
wavecode_0_a=0.990
wave_0_per_point1=x = 0.30 + (sample - 0.5) * 0.01; y = 0.25; r = 0.99; g = 0.0; b = 0.0; a = 0.99;
warp_1=`shader_body
warp_2=`{
warp_3=`    // Sample previous frame's shape (blue) at uv + (0, +0.15) and emit it in GREEN
warp_4=`    float3 prev = GetPixel(uv + float2(0.0, 0.15));
warp_5=`    ret = float3(0.0, max(prev.r, prev.b), 0.0);
warp_6=`}
comp_1=`shader_body
comp_2=`{
comp_3=`    ret = GetPixel(uv);
comp_4=`}
"""

# 3. Unified Trap #13 inverse-rule alignment test across 16:9, 4:3, and 1:1:
#    Target screen point: (u=0.25, v=0.20) for WAVE (red) + COMP marker (green)
#                         (u=0.75, v=0.20) for SHAPE (blue) + COMP marker (green)
ALIGN_MILK = """\
MILKDROP_PRESET_VERSION=201
PSVERSION=2
PSVERSION_WARP=2
PSVERSION_COMP=2
[preset00]
fRating=3.000000
fGammaAdj=1.000
fDecay=0.000
fWaveAlpha=0.000
fWaveScale=1.000
per_frame_1=q30 = aspectx;
per_frame_2=q31 = aspecty;
shapecode_0_enabled=1
shapecode_0_sides=16
shapecode_0_additive=0
shapecode_0_num_inst=1
shapecode_0_x=0.750
shapecode_0_y=0.800
shapecode_0_rad=0.025
shapecode_0_r=0.000
shapecode_0_g=0.000
shapecode_0_b=1.000
shapecode_0_a=1.000
shapecode_0_r2=0.000
shapecode_0_g2=0.000
shapecode_0_b2=1.000
shapecode_0_a2=1.000
wavecode_0_enabled=1
wavecode_0_samples=64
wavecode_0_bUseDots=0
wavecode_0_bDrawThick=1
wavecode_0_bAdditive=0
wavecode_0_r=0.990
wavecode_0_g=0.000
wavecode_0_b=0.000
wavecode_0_a=0.990
wave_0_per_point1=u = 0.25 + (sample - 0.5) * 0.01; v = 0.20;
wave_0_per_point2=x = 0.5 + (u - 0.5) / q30;
wave_0_per_point3=y = 0.5 - (v - 0.5) / q31;
wave_0_per_point4=r = 0.99; g = 0.0; b = 0.0; a = 0.99;
warp_1=`shader_body
warp_2=`{
warp_3=`    ret = float3(0.0, 0.0, 0.0);
warp_4=`}
comp_1=`shader_body
comp_2=`{
comp_3=`    float3 fb = GetPixel(uv);
comp_4=`    float g1 = step(length(uv - float2(0.25, 0.20)), 0.012);
comp_5=`    float g2 = step(length(uv - float2(0.75, 0.20)), 0.012);
comp_6=`    ret = float3(fb.r, max(g1, g2), fb.b);
comp_7=`}
"""

with tempfile.TemporaryDirectory() as td:
    td_p = pathlib.Path(td)

    # Test 1: PSVERSION_COMP=0 at 1280x720
    p1 = td_p / "comp0.milk"; p1.write_text(COMP0_MILK, encoding="utf-8")
    png1 = td_p / "comp0.png"
    r1 = subprocess.run([PY, str(ED), str(p1), "--verify-seconds", "0.8", "--max-seconds", "15", "--save-png", str(png1)], capture_output=True, text=True)
    assert r1.returncode == 0, r1.stdout + r1.stderr
    rw, nw = read_png_centroid(png1, 0)
    bs, ns = read_png_centroid(png1, 2)
    print("=== 1. PSVERSION_COMP=0 (1280x720, raw wave=(0.30,0.25), raw shape=(0.70,0.25)) ===")
    print(f"  Red Wave  : {rw} (px={nw})")
    print(f"  Blue Shape: {bs} (px={ns})")

    # Test 2: Warp feedback sampling
    p2 = td_p / "warpmap.milk"; p2.write_text(WARP_MAP_MILK, encoding="utf-8")
    png2 = td_p / "warpmap.png"
    r2 = subprocess.run([PY, str(ED), str(p2), "--verify-seconds", "0.8", "--max-seconds", "15", "--save-png", str(png2)], capture_output=True, text=True)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    rw2, _ = read_png_centroid(png2, 0)
    bs2, _ = read_png_centroid(png2, 2)
    # Find green copies on left half (wave copy) and right half (shape copy)
    data = png2.read_bytes()
    pos = 8; idat = bytearray(); w = h = 0
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ct = data[pos+4:pos+8]; ch = data[pos+8:pos+8+length]; pos += 12 + length
        if ct == b"IHDR": w, h = struct.unpack(">II", ch[:8])
        elif ct == b"IDAT": idat.extend(ch)
    raw = zlib.decompress(bytes(idat))
    gl_x = gl_y = gl_n = gr_x = gr_y = gr_n = 0.0
    stride = w * 3; idx = 0
    for y in range(h):
        idx += 1; row = raw[idx:idx+stride]; idx += stride
        for x in range(w):
            o = x * 3
            if row[o+1] > 100 and row[o] < 40 and row[o+2] < 40:
                if x < w // 2: gl_x += x; gl_y += y; gl_n += 1
                else: gr_x += x; gr_y += y; gr_n += 1
    gw = (gl_x/gl_n, gl_y/gl_n, (gl_x/gl_n)/w, (gl_y/gl_n)/h) if gl_n else None
    gs = (gr_x/gr_n, gr_y/gr_n, (gr_x/gr_n)/w, (gr_y/gr_n)/h) if gr_n else None
    print("\n=== 2. WARP FEEDBACK MAPPING (warp samples GetPixel(uv + (0, +0.15)) -> GREEN) ===")
    print(f"  Original Red Wave  : {rw2}")
    print(f"  Shifted Green Wave : {gw} (dv = {gw[3]-rw2[3]:+.4f})" if gw and rw2 else f"  Shifted Green Wave: {gw}")
    print(f"  Original Blue Shape: {bs2}")
    print(f"  Shifted Green Shape: {gs} (dv = {gs[3]-bs2[3]:+.4f})" if gs and bs2 else f"  Shifted Green Shape: {gs}")

    # Test 3: Unified Trap #13 inverse formula at 16:9 (1280x720), 4:3 (960x720), 1:1 (720x720)
    p3 = td_p / "align.milk"; p3.write_text(ALIGN_MILK, encoding="utf-8")
    print("\n=== 3. UNIFIED TRAP #13 FORMULA ACROSS 16:9, 4:3, AND 1:1 (targets: wave=(0.25,0.20), shape=(0.75,0.20)) ===")
    for label, ww, hh in (("16:9", 1280, 720), ("4:3", 960, 720), ("1:1", 720, 720)):
        png3 = td_p / f"align_{ww}x{hh}.png"
        r3 = subprocess.run([PY, str(ED), str(p3), "--width", str(ww), "--height", str(hh),
                             "--verify-seconds", "0.8", "--max-seconds", "15", "--save-png", str(png3)], capture_output=True, text=True)
        assert r3.returncode == 0, r3.stdout + r3.stderr
        # Note: where red overlaps green (yellow) or blue overlaps green (cyan), detect red>100 and blue>100 independently!
        data = png3.read_bytes()
        pos = 8; idat = bytearray(); w = h = 0
        while pos < len(data):
            length = struct.unpack(">I", data[pos:pos+4])[0]
            ct = data[pos+4:pos+8]; ch = data[pos+8:pos+8+length]; pos += 12 + length
            if ct == b"IHDR": w, h = struct.unpack(">II", ch[:8])
            elif ct == b"IDAT": idat.extend(ch)
        raw = zlib.decompress(bytes(idat))
        rx=ry=rn=bx=by=bn=0.0; stride = w * 3; idx = 0
        for y in range(h):
            idx += 1; row = raw[idx:idx+stride]; idx += stride
            for x in range(w):
                o = x * 3
                if row[o] > 100: rx += x; ry += y; rn += 1
                if row[o+2] > 100: bx += x; by += y; bn += 1
        wu, wv = (rx/rn)/w, (ry/rn)/h
        su, sv = (bx/bn)/w, (by/bn)/h
        print(f"  {label} ({ww}x{hh}): Wave=({wu:.4f}, {wv:.4f}) [err=({wu-0.25:+.4f},{wv-0.20:+.4f})] | "
              f"Shape=({su:.4f}, {sv:.4f}) [err=({su-0.75:+.4f},{sv-0.20:+.4f})]")
