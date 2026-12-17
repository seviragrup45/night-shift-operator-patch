"""Night Shift Operator: Retro-Futuristic Mission Patch.

One 1024x1024 illustration card, drawn by a deterministic
stdlib-only program: a stitched circular mission patch for an
autonomous night-shift AI operator - cream robot head with a star
eye cradled by an orange crescent moon, teal orbit ring with a
satellite, retro horizon stripes, curved NIGHT SHIFT / OPERATOR
lettering and a 03:00 stamp. Chosen from 3 concepts: one emblem,
high contrast, legible at sleeve-patch size.
Revision round: bottom arc lettering fixed to read left-to-right
with letter tops toward the centre, horizon stripes re-layered,
orbit shrunk so it never crosses the lettering.
"""
"""Tiny deterministic flat-illustration rasteriser, stdlib only.

Renders at 2x supersample with scanline polygon fills, downsamples to
1024x1024 and writes a PNG with a hand-rolled encoder. No network,
no fonts, no third-party code: every shape is authored coordinates.
"""
import math
import struct
import zlib

SS = 2
W = H = 1024
SW = SH = W * SS
px = bytearray(SW * SH * 3)


def C(hexs):
    return bytes.fromhex(hexs)


def fill_poly(pts, color):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(SH - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1e = pts[i]
            x2, y2e = pts[(i + 1) % n]
            if (y1e <= yc < y2e) or (y2e <= yc < y1e):
                xs.append(x1 + (yc - y1e) * (x2 - x1) / (y2e - y1e))
        xs.sort()
        row = y * SW * 3
        for i in range(0, len(xs) - 1, 2):
            a = max(0, int(math.ceil(xs[i] - 0.5)))
            b = min(SW - 1, int(math.floor(xs[i + 1] - 0.5)))
            if b >= a:
                s = row + a * 3
                px[s:s + (b - a + 1) * 3] = color * (b - a + 1)


def rect(x0, y0, x1, y1, color):
    fill_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color)


def ellipse(cx, cy, rx, ry, color, rot=0.0, a0=0.0, a1=360.0):
    steps = max(24, int(abs(a1 - a0) / 4))
    pts = []
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(steps + 1):
        t = math.radians(a0 + (a1 - a0) * i / steps)
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    if abs(a1 - a0) < 359:
        pts.append((cx, cy))
    fill_poly(pts, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def ring(cx, cy, r, width, color, a0=0.0, a1=360.0):
    steps = max(24, int(abs(a1 - a0) / 3))
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / steps)))
           for i in range(steps + 1)]
    thick_line(pts, width, color)


def thick_line(pts, width, color):
    r = width / 2.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * r, dx / L * r
        fill_poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                   (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    for x, y in pts:
        circle(x, y, r, color)


def bez(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def shape(segs, color):
    pts = []
    for s in segs:
        pts.extend(bez(*s)[:-1])
    fill_poly(pts, color)


def rrect(x0, y0, x1, y1, r, color, rot=0.0, cx=None, cy=None):
    pts = []
    for ccx, ccy, a0 in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                         (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for i in range(9):
            t = math.radians(a0 + 90 * i / 8)
            pts.append((ccx + r * math.cos(t), ccy + r * math.sin(t)))
    if rot:
        cx = (x0 + x1) / 2 if cx is None else cx
        cy = (y0 + y1) / 2 if cy is None else cy
        cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = [(cx + (x - cx) * cr - (y - cy) * sr,
                cy + (x - cx) * sr + (y - cy) * cr) for x, y in pts]
    fill_poly(pts, color)


def star(cx, cy, r, color, rot=-90.0, inner=0.45):
    pts = []
    for i in range(10):
        t = math.radians(rot + i * 36)
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    fill_poly(pts, color)


def heart(cx, cy, size, color, rot=0.0, left=1.0, right=1.0, ysquash=1.0):
    pts = []
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(72):
        t = 2 * math.pi * i / 72
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t) -
             2 * math.cos(3 * t) - math.cos(4 * t))
        x *= left if x < 0 else right
        x, y = x * size / 17.0, -y * size / 17.0 * ysquash
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    fill_poly(pts, color)


GLYPHS = {
    'A': [[(0, 1), (.35, 0), (.7, 1)], [(.16, .64), (.54, .64)]],
    'B': [[(0, 0), (0, 1)], [(0, 0), (.4, 0), (.58, .16), (.58, .34), (.4, .5), (0, .5)],
          [(0, .5), (.44, .5), (.62, .68), (.62, .84), (.44, 1), (0, 1)]],
    'C': [[(.62, .18), (.42, .02), (.18, .08), (.02, .3), (.02, .7), (.18, .92), (.42, .98), (.62, .82)]],
    'D': [[(0, 0), (0, 1)], [(0, 0), (.38, 0), (.64, .24), (.64, .76), (.38, 1), (0, 1)]],
    'E': [[(.6, 0), (0, 0), (0, 1), (.6, 1)], [(0, .5), (.48, .5)]],
    'F': [[(.6, 0), (0, 0), (0, 1)], [(0, .5), (.46, .5)]],
    'G': [[(.64, .2), (.44, .02), (.18, .08), (.02, .3), (.02, .72), (.2, .94), (.46, .98), (.66, .84), (.66, .58), (.42, .58)]],
    'H': [[(0, 0), (0, 1)], [(.66, 0), (.66, 1)], [(0, .5), (.66, .5)]],
    'I': [[(.33, 0), (.33, 1)], [(.08, 0), (.58, 0)], [(.08, 1), (.58, 1)]],
    'K': [[(0, 0), (0, 1)], [(.62, 0), (.02, .54)], [(.2, .38), (.64, 1)]],
    'L': [[(0, 0), (0, 1), (.6, 1)]],
    'M': [[(0, 1), (0, 0), (.35, .55), (.7, 0), (.7, 1)]],
    'N': [[(0, 1), (0, 0), (.68, 1), (.68, 0)]],
    'O': [[(.35, 0), (.58, .08), (.7, .3), (.7, .7), (.58, .92), (.35, 1), (.12, .92), (0, .7), (0, .3), (.12, .08), (.35, 0)]],
    'P': [[(0, 1), (0, 0), (.44, 0), (.64, .16), (.64, .38), (.44, .54), (0, .54)]],
    'R': [[(0, 1), (0, 0), (.44, 0), (.64, .16), (.64, .38), (.44, .54), (0, .54)], [(.4, .54), (.66, 1)]],
    'S': [[(.62, .16), (.42, .02), (.16, .08), (.02, .28), (.14, .46), (.52, .56), (.68, .72), (.56, .94), (.3, .98), (.06, .86)]],
    'T': [[(0, 0), (.7, 0)], [(.35, 0), (.35, 1)]],
    'U': [[(0, 0), (0, .72), (.16, .94), (.38, .98), (.56, .9), (.68, .7), (.68, 0)]],
    'V': [[(0, 0), (.35, 1), (.7, 0)]],
    'W': [[(0, 0), (.16, 1), (.35, .35), (.54, 1), (.7, 0)]],
    'Y': [[(0, 0), (.35, .48), (.7, 0)], [(.35, .48), (.35, 1)]],
    'Z': [[(0, 0), (.66, 0), (0, 1), (.66, 1)]],
    '0': [[(.35, 0), (.58, .08), (.7, .3), (.7, .7), (.58, .92), (.35, 1), (.12, .92), (0, .7), (0, .3), (.12, .08), (.35, 0)]],
    '3': [[(.08, .12), (.34, .02), (.56, .14), (.52, .38), (.3, .5)], [(.3, .5), (.56, .56), (.62, .8), (.42, .98), (.12, .9)]],
}
ADV = {' ': 0.52, 'I': 0.66, '.': 0.42, ':': 0.42, "'": 0.34}


def _adv(ch):
    return ADV.get(ch, 0.86)


def draw_glyph(ch, origin, size, color, width, rot=0.0):
    """origin = top-left of glyph box; rot degrees clockwise about origin."""
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def tr(p):
        x, y = p[0] * size, p[1] * size
        return (origin[0] + x * cr - y * sr, origin[1] + x * sr + y * cr)

    if ch == '.':
        circle(*tr((0.14, 0.94)), width * 0.62, color)
        return
    if ch == ':':
        circle(*tr((0.14, 0.3)), width * 0.62, color)
        circle(*tr((0.14, 0.72)), width * 0.62, color)
        return
    if ch == "'":
        thick_line([tr((0.16, 0.02)), tr((0.1, 0.3))], width, color)
        return
    for line in GLYPHS[ch]:
        thick_line([tr(p) for p in line], width, color)


def text(s, cx, top, size, color, width=None, tracking=0.0):
    width = width or size * 0.17
    total = (sum(_adv(ch) for ch in s) + tracking * (len(s) - 1)) * size
    x = cx - total / 2
    for ch in s:
        if ch != ' ':
            draw_glyph(ch, (x, top), size, color, width)
        x += (_adv(ch) + tracking) * size
    return total


def text_arc(s, cx, cy, radius, size, color, width=None, flip=False,
             spread=None):
    """Letters along a circular arc, centred at top (or bottom if flip)."""
    width = width or size * 0.17
    total = sum(_adv(ch) for ch in s) * size
    span = spread if spread is not None else total / radius
    cursor = -span / 2
    for ch in s:
        adv = _adv(ch) * size
        mid = cursor + adv / 2 / radius
        if flip:
            ang = math.pi / 2 - mid
            rot = math.degrees(-mid)
            # glyph top points toward centre: origin offset tangentially
            gx = cx + radius * math.cos(ang)
            gy = cy + radius * math.sin(ang)
            # place so glyph box centre sits on arc, rotated to read L->R
            ox = gx - math.cos(math.radians(rot)) * 0.35 * size \
                + math.sin(math.radians(rot)) * 0.5 * size
            oy = gy - math.sin(math.radians(rot)) * 0.35 * size \
                - math.cos(math.radians(rot)) * 0.5 * size
        else:
            ang = -math.pi / 2 + mid
            rot = math.degrees(mid)
            gx = cx + radius * math.cos(ang)
            gy = cy + radius * math.sin(ang)
            ox = gx - math.cos(math.radians(rot)) * 0.35 * size \
                + math.sin(math.radians(rot)) * 0.5 * size
            oy = gy - math.sin(math.radians(rot)) * 0.35 * size \
                - math.cos(math.radians(rot)) * 0.5 * size
        if ch != ' ':
            draw_glyph(ch, (ox, oy), size, color, width, rot=rot)
        cursor += adv / radius


def save(path="/output/entry.png"):
    rows = []
    for y in range(H):
        row = bytearray(W * 3)
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i = x * 6
            o = x * 3
            row[o] = (px[r0 + i] + px[r0 + i + 3] +
                      px[r1 + i] + px[r1 + i + 3]) >> 2
            row[o + 1] = (px[r0 + i + 1] + px[r0 + i + 4] +
                          px[r1 + i + 1] + px[r1 + i + 4]) >> 2
            row[o + 2] = (px[r0 + i + 2] + px[r0 + i + 5] +
                          px[r1 + i + 2] + px[r1 + i + 5]) >> 2
        rows.append(b"\x00" + bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    try:
        with open(path, "wb") as f:
            f.write(png)
    except OSError:
        with open("entry.png", "wb") as f:
            f.write(png)
    print("entry.png", W, H, len(png), "bytes")
    return png



NAVY=C('101E3C'); NAVY_D=C('0A1428'); CREAM=C('F6E7C8'); ORANGE=C('F07F2E')
TEAL=C('2EC4B6'); PINK=C('EF6F9C'); INK=C('101E3C'); GOLD=C('FFC53D')

# card ground
rect(0,0,1024,1024,NAVY_D)
for x,y,r in [(90,120,5),(940,90,6),(120,920,5),(920,930,6),(60,512,4),(964,512,4)]:
    star(x,y,r*3,CREAM)

CX=CY=512
# patch disc: cream merrowed edge, navy field
circle(CX,CY,478,CREAM)
circle(CX,CY,448,NAVY)
# stitched border (dashed ring)
for a in range(0,360,9):
    ring(CX,CY,462,9,ORANGE,a0=a,a1=a+5)
ring(CX,CY,448,6,TEAL)

# stars in the field
for x,y,r in [(250,300,16),(790,270,20),(860,430,14),(190,470,13),
              (700,180,12),(330,190,11),(880,600,12),(150,620,11)]:
    star(x,y,r,CREAM)
for x,y in [(300,420),(760,520),(220,560),(830,330)]:
    circle(x,y,6,TEAL)

# ---- big crescent moon cradling the operator (left) ----
circle(430,500,265,ORANGE)
circle(512,452,238,NAVY)      # cut-out -> crescent
# crater dots on crescent
for x,y,r in [(268,430,20),(300,560,15),(255,640,12)]:
    circle(x,y,r,C('D96A1E'))

# retro horizon stripes across the lower field
for y,col in [(700,PINK),(742,ORANGE),(784,GOLD)]:
    dy=y-CY; half=math.sqrt(max(0,448**2-dy**2))-8
    rect(CX-half,y,CX+half,y+26,col)

# ---- robot operator head, cream on navy, inside the crescent ----
rrect(392,352,692,652,92,CREAM)
rrect(392,352,692,652,92,CREAM)
ellipse(542,508,118,96,NAVY)               # face screen
circle(492,482,30,TEAL)                    # awake eye
circle(492,482,13,NAVY)
circle(502,472,8,CREAM)
star(600,482,34,GOLD)                      # star eye
thick_line(bez((492,552),(525,584),(562,584),(595,552)),13,CREAM)  # calm grin
ellipse(448,548,24,15,PINK)
ellipse(640,548,24,15,PINK)
circle(388,508,32,ORANGE); circle(388,508,15,NAVY)   # ear dials
circle(696,508,32,ORANGE); circle(696,508,15,NAVY)
# antenna + beacon
thick_line([(542,352),(542,292)],14,CREAM)
star(542,262,34,GOLD)
# collar / shoulders
fill_poly([(452,640),(632,640),(668,762),(416,762)],TEAL)
circle(542,706,17,GOLD)
ring(542,706,17,5,NAVY)

# ---- orbit ring sweeping diagonally across the patch ----
# ellipse arc segments in front, with a small satellite
for a0 in range(-160,200,4):
    t1=math.radians(a0); t2=math.radians(a0+4)
    def op(t):
        x,y=385*math.cos(t),132*math.sin(t)
        cr,sr=math.cos(math.radians(-24)),math.sin(math.radians(-24))
        return (CX+x*cr-y*sr, CY+6+x*sr+y*cr)
    if math.sin(t1)>-0.25:   # front half only, passes before the robot
        thick_line([op(t1),op(t2)],11,TEAL)
sx,sy=op(math.radians(38))
rrect(sx-30,sy-20,sx+30,sy+20,8,GOLD,rot=-24)
rect(sx-78,sy-12,sx-34,sy+12,TEAL)
rect(sx+34,sy-12,sx+78,sy+12,TEAL)
for dx in (-64,-50,50,64):   # solar-panel cell lines
    thick_line([(sx+dx,sy-12),(sx+dx,sy+12)],4,NAVY)

# ---- lettering: curved, big, correctly spelled ----
text_arc('NIGHT SHIFT',CX,CY,392,74,CREAM,flip=False)
text_arc('OPERATOR',CX,CY,392,74,CREAM,flip=True)
# side stars separating the two arcs
star(CX-392,CY,26,ORANGE)
star(CX+392,CY,26,ORANGE)
# small time stamp under the robot, on the stripes
rrect(432,742,592,800,29,NAVY)
text('03:00',512,752,40,GOLD)

# re-stroke patch edge over stripe ends
ring(CX,CY,448,7,TEAL)

save()
