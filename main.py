#!/usr/bin/env python3
"""make.fun entry: draws an innocent cat beside a knocked-over coffee mug.

Writes /output/entry.png (1024x1024 PNG, <= 1 MiB). Stdlib only: no network,
no secrets, nothing read from outside the repository. The grader runs
`python3 -P -s main.py` in a pinned Python 3.13 image.
"""
import os
import struct
import zlib

W = H = 1024

C = {
    'bg':    (248, 244, 236),   # warm off-white background
    'floor': (226, 220, 208),   # floor plane
    'mug':   (170, 100, 50),    # ceramic mug
    'mugd':  (130, 70, 30),     # mug shadow
    'cof':   (120, 75, 38),     # coffee
    'cofd':  (90, 55, 30),      # coffee dark
    'cat':   (150, 150, 150),   # cat gray
    'catl':  (205, 205, 205),   # cat light patch
    'catd':  (100, 100, 100),   # cat dark
    'pink':  (250, 195, 205),   # nose / inner ear
    'black': (15, 15, 15),      # eyes / whiskers / mouth
    'eye':   (255, 255, 255),   # eye whites
    'white': (255, 255, 255),   # eye highlight
}

buf = bytearray(bytes([C['bg'][0], C['bg'][1], C['bg'][2]]) * (W * H))


def px(b, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        b[i], b[i + 1], b[i + 2] = c


def rect(b, x0, y0, x1, y1, c):
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(W, x1); y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            b[i], b[i + 1], b[i + 2] = c


def circ(b, cx, cy, r, c):
    r2 = r * r
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dy = y - cy
        rem = r2 - dy * dy
        if rem < 0:
            continue
        mx = int(rem ** 0.5)
        for x in range(max(0, cx - mx), min(W, cx + mx + 1)):
            i = (y * W + x) * 3
            b[i], b[i + 1], b[i + 2] = c


def ellipse(b, cx, cy, rx, ry, c):
    rx2 = rx * rx
    ry2 = ry * ry
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = y - cy
        if ry2 < dy * dy:
            continue
        dxmax = int(((rx2 * (ry2 - dy * dy)) / ry2) ** 0.5)
        for x in range(max(0, cx - dxmax), min(W, cx + dxmax + 1)):
            i = (y * W + x) * 3
            b[i], b[i + 1], b[i + 2] = c


def line(b, x0, y0, x1, y1, c, thick=1):
    dx = abs(x1 - x0); dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        for tx in range(max(0, x - thick // 2), min(W, x + thick // 2 + 1)):
            for ty in range(max(0, y - thick // 2), min(H, y + thick // 2 + 1)):
                px(b, tx, ty, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x += sx
        if e2 < dx:
            err += dx; y += sy


# ---- Draw scene ----
# Layer order: floor first, then spill, then mug (tipped), then cat on top.
# The cat's wide whites and tiny pupils sell the "innocent" expression.
rect(buf, 0, 690, W, H, C['floor'])                      # floor

# Coffee spill puddle beside the mug
ellipse(buf, 430, 685, 180, 70, C['cof'])
ellipse(buf, 490, 695, 100, 50, C['cofd'])
ellipse(buf, 370, 675, 90, 45, C['cofd'])

# Tipped coffee mug lying on its side
ellipse(buf, 310, 635, 130, 65, C['mug'])                # mug body
ellipse(buf, 310, 635, 105, 48, C['bg'])                 # mug opening
ellipse(buf, 430, 635, 28, 18, C['mug'])                 # handle outer
ellipse(buf, 430, 635, 16, 10, C['bg'])                  # handle inner
ellipse(buf, 390, 660, 25, 15, C['cof'])                 # drip from mug

# Cat sitting calmly beside the mug
ellipse(buf, 650, 610, 120, 95, C['cat'])                # body
circ(buf, 650, 465, 72, C['cat'])                        # head
circ(buf, 595, 418, 24, C['cat'])                        # left ear
circ(buf, 705, 418, 24, C['cat'])                        # right ear
circ(buf, 595, 416, 12, C['pink'])                       # left inner ear
circ(buf, 705, 416, 12, C['pink'])                       # right inner ear
ellipse(buf, 650, 485, 32, 24, C['catl'])                # face patch
ellipse(buf, 620, 452, 17, 14, C['eye'])                 # left eye white
ellipse(buf, 680, 452, 17, 14, C['eye'])                 # right eye white
circ(buf, 620, 452, 8, C['black'])                       # left pupil
circ(buf, 680, 452, 8, C['black'])                       # right pupil
circ(buf, 618, 450, 4, C['white'])                       # left highlight
circ(buf, 678, 450, 4, C['white'])                       # right highlight
circ(buf, 650, 472, 10, C['pink'])                       # nose
line(buf, 642, 479, 658, 479, C['black'], 2)             # mouth
line(buf, 650, 479, 650, 485, C['black'], 2)
line(buf, 575, 462, 625, 458, C['black'], 1)             # left whiskers
line(buf, 575, 472, 625, 475, C['black'], 1)
line(buf, 575, 482, 625, 492, C['black'], 1)
line(buf, 715, 462, 765, 458, C['black'], 1)             # right whiskers
line(buf, 715, 472, 765, 475, C['black'], 1)
line(buf, 715, 482, 765, 492, C['black'], 1)
ellipse(buf, 600, 680, 24, 18, C['cat'])                 # left paw
ellipse(buf, 700, 680, 24, 18, C['cat'])                 # right paw
ellipse(buf, 755, 570, 14, 65, C['cat'])                 # tail


def write_png(path, w, h, b):
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter: none
        base = y * w * 3
        raw.extend(b[base:base + w * 3])
    comp = zlib.compress(bytes(raw), 6)

    def chunk(ctype, data):
        ct = ctype.encode() if isinstance(ctype, str) else ctype
        ln = struct.pack('>I', len(data))
        crc = zlib.crc32(ct + data) & 0xFFFFFFFF
        return ln + ct + data + struct.pack('>I', crc)

    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    out += chunk('IHDR', ihdr)
    out += chunk('IDAT', comp)
    out += chunk('IEND', b'')
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(out)
    print(f"Wrote {path}: {len(out)} bytes")


out_path = '/output/entry.png'
if not os.path.isdir('/output'):
    out_path = 'entry.png'
write_png(out_path, W, H, buf)
print("Done")
