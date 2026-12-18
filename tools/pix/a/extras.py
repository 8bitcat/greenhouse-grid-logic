# -*- coding: utf-8 -*-
"""Sällsynta krukor (rare_1..6) och miniatyrer till rumslistan."""
from parts import *
import it_orchid as OR
import it_orangery as OG

F = 'rooms'
RW, RH = 24, 32
BYR = 30


def rc():
    return new(RW, RH)


def rare_bonsai():
    im = rc()
    lay = layer(im)          # guldkantad kruka
    rect(lay, 5, 25, 14, 5, 'b5'); hl(lay, 5, 18, 25, 'b4'); vl(lay, 5, 25, 29, 'b4'); vl(lay, 18, 25, 29, 'b6'); hl(lay, 6, 18, 29, 'b6')
    hl(lay, 4, 19, 24, 'y2'); px(lay, 5, 24, 'y1'); px(lay, 6, 24, 'y1'); hl(lay, 14, 19, 24, 'y3')
    px(lay, 6, 30, 'y3'); px(lay, 7, 30, 'y4'); px(lay, 16, 30, 'y3'); px(lay, 17, 30, 'y4')
    px(lay, 9, 27, 'y2'); px(lay, 12, 27, 'y2'); px(lay, 15, 27, 'y2')
    outline(lay, 'inkblue'); im.alpha_composite(lay)
    lay = layer(im)          # vriden stam
    for (x, y, c) in ((12, 23, 'e3'), (13, 23, 'e5'), (12, 22, 'e3'), (13, 22, 'e5'), (11, 21, 'e3'), (12, 21, 'e4'), (10, 20, 'e3'), (11, 20, 'e4'), (10, 19, 'e3'), (11, 19, 'e5'),
                      (11, 18, 'e3'), (12, 18, 'e4'), (12, 17, 'e3'), (13, 17, 'e5'), (13, 16, 'e4'), (14, 16, 'e5'), (12, 16, 'e3'), (12, 15, 'e3'), (12, 14, 'e4'), (11, 13, 'e3'), (12, 13, 'e4'),
                      (9, 18, 'e4'), (8, 17, 'e4'), (15, 17, 'e4'), (11, 12, 'e4')):
        px(lay, x, y, c)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    P_bush(im, 7, 14, 5.4, 3, LEAF, 3, n=4, rmin=1.8, rmax=2.6)
    P_bush(im, 17, 15.5, 5, 2.6, LEAF, 5, n=4, rmin=1.8, rmax=2.4)
    P_bush(im, 12, 8, 6, 3.4, LEAF, 8, n=5, rmin=2, rmax=2.8)
    return fin(im)


def rare_rainbow():
    im = rc()
    cx = 11
    P_stem(im, [(cx - 1, 23), (cx - 1, 6)], 'e2', 1, 'inkwarm')
    P_pot(im, cx, BYR, 11, 8, 7, ['white', 'c1', 'c2', 'c4'], rim=2)
    for i, c in enumerate(('r1', 'y2', 'g3', 'b4', 'v2')):
        px(im, cx - 3 + i, 27, c); px(im, cx - 3 + i, 28, c)
    for (tx, ty) in ((-8, -8), (8, -9), (-5, -11), (5, -12)):
        frond(im, [(cx, 24), (cx + tx * 0.6, BYR + ty - 3), (cx + tx, BYR + ty + 2)], 1.7, 0.5, 'g4', 'g6', steps=10)
    b = P_stem(im, [(cx - 1, 23), (cx - 3, 0), (cx + 10, 8)], 'g4')
    sets = [('t1', 'r1', 'r2', 'y1'), ('y1', 'y2', 'y4', 'r1'), ('g1', 'g2', 'g4', 'y1'), ('b2', 'b3', 'b5', 'y1'), ('v1', 'v2', 'v3', 'y1')]
    for k, i in enumerate((8, 11, 14, 17, 20)):
        x, y = b[i]
        OR.orchid_bloom(im, x + (1 if k % 2 else -1), y + (2 if k % 2 else 0), sets[k], 'inkwarm')
    return fin(im)


def rare_moon():
    im = rc()
    cx = 12
    P_pot(im, cx, BYR, 12, 9, 8, ['b4', 'b5', 'b6', 'b7'], rim=2, oc='ink2')
    for (x, y) in ((9, 26), (14, 27), (11, 29), (15, 25)):
        px(im, x, y, 'y1')
    px(im, 8, 23, 'y2'); px(im, 9, 23, 'y2')
    P_stem(im, [(cx, 22), (cx - 2, 17), (cx, 12)], 'g5')
    P_leaf(im, cx - 1, 20, cx - 7, 17, 1.8, mix('g3', 'b3', 0.4), mix('g5', 'b5', 0.4), 'ink')
    P_leaf(im, cx, 19, cx + 7, 16, 1.8, mix('g3', 'b3', 0.4), mix('g5', 'b5', 0.4), 'ink')
    lay = layer(im)
    for a in range(0, 360, 60):
        t = math.radians(a - 90)
        ell(lay, cx + math.cos(t) * 3.2, 9 + math.sin(t) * 3.2, 2.2, 2.2, 'b1')
    for a in range(0, 360, 60):
        t = math.radians(a - 90)
        ell(lay, cx + math.cos(t) * 2.6 - 0.4, 9 + math.sin(t) * 2.6 - 0.4, 1.3, 1.3, 'white')
    ell(lay, cx, 9, 1.6, 1.6, 'y1'); px(lay, cx, 9, 'y2')
    outline(lay, 'b4')
    glowdot(lay, cx, 9, 10, 'b1', 150)
    im2 = new(RW, RH); im2.alpha_composite(lay); im2.alpha_composite(im)
    # blomman överst igen (stjälken ska inte täcka den)
    top = layer(im)
    for y in range(0, 16):
        for x in range(RW):
            p = lay.getpixel((x, y))
            if p[3] == 255:
                top.putpixel((x, y), p)
    im2.alpha_composite(top)
    px(im2, 4, 4, 'white'); px(im2, 20, 13, 'white'); px(im2, 19, 3, 'y1')
    return im2


def rare_crystal():
    im = rc()
    cx = 12
    lay = layer(im)          # fasetterad kristallkruka
    top, bot = 20, 30
    for y in range(top, bot + 1):
        t = (y - top) / float(bot - top)
        hw = 8.5 - 4.5 * t ** 1.4 if y > top + 1 else 8.5 - (top + 1 - y) * 1.5
        xa = int(round(cx - hw)); xb = int(round(cx + hw)) - 1
        for x in range(xa, xb + 1):
            u = (x - xa) / float(max(1, xb - xa))
            k = (x - cx) * 0.9 + (y - top) * (1 if x < cx else -1) * 0.6
            fac = int(math.floor((x - xa + (y - top) * 0.5) / 3.0))
            c = ['white', 'b1', 'b2', 'v1', 'b3', 'b2', 'b4'][min(6, max(0, int(u * 6.99)))]
            if (x + y) % 5 == 0 and u < 0.6:
                c = 'white'
            px(lay, x, y, c)
    for (x0, y0, x1, y1) in ((8, 21, 10, 30), (15, 21, 13, 30), (4, 22, 8, 21), (19, 22, 15, 21)):
        line(lay, x0, y0, x1, y1, 'b4')
    hl(lay, 5, 18, 20, 'b1'); px(lay, 6, 20, 'white'); px(lay, 7, 20, 'white')
    outline(lay, 'inkblue'); im.alpha_composite(lay)
    # hjärtbladig planta
    for (x0, y0, x1, y1, w) in ((cx, 19, cx - 6, 12, 2.4), (cx, 19, cx + 6, 11, 2.4), (cx, 18, cx - 2, 6, 2.2), (cx + 1, 18, cx + 4, 5, 1.8)):
        P_stem(im, [(cx, 20), (x1, y1 + 3)], 'g5')
        P_leaf(im, x1, y1 + 4, x1 + (x1 - cx) * 0.25, y1 - 1, w, 'g2', 'g4')
    for (x, y) in ((3, 16), (21, 9), (17, 26)):
        px(im, x, y, 'white'); px(im, x - 1, y, 'b1'); px(im, x + 1, y, 'b1'); px(im, x, y - 1, 'b1'); px(im, x, y + 1, 'b1')
    return fin(im)


CATPOT = [
    "..C........t..",
    ".CpC......tot.",
    ".CpCCCCCCCtot.",
    "CCCCCCCCCCtttO",
    "CCCCCCCCCCCttO",
    "CxxCCCCCCxxCcO",
    "CCCCCCnCCCCCco",
    "CpCCwCnCwCCpco",
    "CCCCCwwwCCCCco",
    ".CCCCCCCCCCcc.",
    ".CCCCCCCCCccc.",
    "..cCCCCCCccc..",
    "...cccccccc...",
]


def rare_cat():
    im = rc()
    lay = layer(im)
    grid(lay, 5, 18, CATPOT, {'C': 'c1', 'c': 'c3', 'p': 'p1', 't': OG.CAT[1], 'o': OG.CAT[2], 'O': OG.CAT[2], 'x': 'inkwarm', 'n': 'p3', 'w': 'inkwarm'})
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    for (dx, tip, hgt) in ((-4, -7, 9), (-2, -3, 13), (0, 0, 11), (2, 3, 14), (4, 6, 9), (1, -1, 7), (-1, 2, 8)):
        frond(im, [(12 + dx * 0.6, 20), (12 + dx, 20 - hgt * 0.6), (12 + tip, 20 - hgt)], 1.0, 0.3, 'g2', 'g4', steps=9)
    return fin(im)


def rare_pumpkin():
    im = rc()
    cx, cy = 11.5, 21.5
    lay = layer(im)
    ball(lay, cx, cy, 10.6, 8.4, ['y2', '#f5a94a', '#ee8a34', '#d76b2b', 't5'], dith=0.5)
    for k in (-2, -1, 1, 2):
        for y in range(14, 30):
            ny = (y - cy) / 8.4
            if abs(ny) < 0.97:
                x = cx + k * 4.1 * math.sqrt(1 - ny * ny) * (1.0 if abs(k) == 1 else 1.05)
                px(lay, int(round(x)), y, '#d76b2b' if k < 0 else 't5')
    for (x, y) in ((5, 17), (6, 16), (5, 18), (9, 15)):
        px(lay, x, y, 'y1')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)          # skaft
    for (x, y, c) in ((11, 13, 'g4'), (12, 13, 'g5'), (11, 12, 'g4'), (12, 12, 'g5'), (12, 11, 'g4'), (13, 11, 'g5'), (13, 10, 'g4'), (14, 10, 'g5')):
        px(lay, x, y, c)
    outline(lay, OC); im.alpha_composite(lay)
    P_stem(im, [(11, 13), (5, 8), (3, 12)], 'g4')
    P_leaf(im, 12, 12, 20, 7, 3, 'g2', 'g4', vein='g5')
    px(im, 2, 13, 'g4'); px(im, 3, 14, 'g4')
    return fin(im)


# ------------------------------------------------------------------ miniatyrer

def palette_rgb():
    cols = [col(v)[:3] for v in P.values()]
    extra = []
    for a, b in (('b2', 'g3'), ('b3', 'g4'), ('v1', 'p1'), ('p1', 'y1'), ('t2', 'e1'), ('t2', 'c3'), ('y1', 'c1'), ('b1', 'y1'), ('v2', 'p3'), ('s2', 'b3'), ('g3', 'b3')):
        extra.append(mix(a, b, 0.5)[:3])
    return cols + extra


def quantize(im):
    pal = palette_rgb()
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = p[x, y][:3]
            best = min(pal, key=lambda c: (c[0] - r) ** 2 * 0.3 + (c[1] - g) ** 2 * 0.59 + (c[2] - b) ** 2 * 0.11)
            p[x, y] = (best[0], best[1], best[2], 255)
    return im


def frame(im):
    """Järnram 72×44 med rundade hörn runt en bild 66×38."""
    out = new(72, 44)
    out.alpha_composite(im, (3, 3))
    for i in range(72):
        for k, c in enumerate(('ink', 'g5', 'g6')):
            px(out, i, k, c); px(out, i, 43 - k, ('ink', 'g6', 'g5')[k] if k else 'ink')
    for i in range(44):
        for k, c in enumerate(('ink', 'g5', 'g6')):
            px(out, k, i, c); px(out, 71 - k, i, ('ink', 'g6', 'g6')[k])
    for i in range(1, 71):
        px(out, i, 1, 'g4' if 2 < i < 69 else 'g5')
    for i in range(1, 43):
        px(out, 1, i, 'g4' if 2 < i < 41 else 'g5')
    for i in range(72):
        px(out, i, 0, 'ink'); px(out, i, 43, 'ink')
    for i in range(44):
        px(out, 0, i, 'ink'); px(out, 71, i, 'ink')
    # inre skugglinje och rundade hörn
    for i in range(3, 69):
        px(out, i, 3, mix(out.getpixel((i, 3)), 'ink', 0.45))
    for i in range(3, 41):
        px(out, 3, i, mix(out.getpixel((3, i)), 'ink', 0.45))
    for (x, y) in ((0, 0), (71, 0), (0, 43), (71, 43)):
        out.putpixel((x, y), CLEAR)
    for (x, y) in ((1, 1), (70, 1), (1, 42), (70, 42)):
        px(out, x, y, 'ink')
    for (x, y) in ((2, 2), (69, 2), (2, 41), (69, 41)):
        px(out, x, y, 'y3')          # små mässingsnitar
    return out


def thumb(scene_im):
    crop = scene_im.crop((0, 44, 264, 196)).convert('RGB')
    small = crop.resize((66, 38), Image.BOX).convert('RGBA')
    return frame(quantize(small))


def thumb_locked():
    im = new(66, 38)
    rnd = random.Random(12)
    for y in range(38):
        for x in range(66):
            v = math.sin(x * 0.19 + y * 0.11) + math.sin(x * 0.07 - y * 0.23 + 1.3) + (bay(x, y) - 0.5) * 0.9
            px(im, x, y, 'b1' if v > 0.5 else ('c1' if v > -0.4 else 'b2'))
    # järnspröjs bakom imman och rinnande droppar
    for x in (21, 44):
        for y in range(38):
            px(im, x, y, mix('b2', 'g5', 0.35))
    for x in range(66):
        px(im, x, 18, mix('b2', 'g5', 0.35))
    for (x, y0, ln) in ((8, 3, 14), (15, 10, 20), (29, 2, 9), (52, 6, 22), (60, 14, 12), (37, 22, 12)):
        for y in range(y0, min(37, y0 + ln)):
            px(im, x, y, 'b3')
        px(im, x, min(37, y0 + ln), 'b4'); px(im, x + 1, min(37, y0 + ln), 'b3'); px(im, x, y0, 'white')
    out = frame(im)
    # hänglås
    lay = new(72, 44)
    cx = 36
    for a in range(180, 361, 6):
        t = math.radians(a)
        x = cx + math.cos(t) * 5; y = 19 + math.sin(t) * 6
        px(lay, int(round(x - 0.5)), int(round(y)), 'i2'); px(lay, int(round(x + 0.5)), int(round(y)), 'i3')
    vl(lay, cx - 6, 19, 22, 'i2'); vl(lay, cx - 5, 19, 22, 'i3'); vl(lay, cx + 4, 19, 22, 'i3'); vl(lay, cx + 5, 19, 22, 'i4')
    outline(lay, 'i5'); out.alpha_composite(lay)
    lay = new(72, 44)
    rrect(lay, cx - 9, 21, 18, 14, 'y3', 2)
    hl(lay, cx - 7, cx + 6, 21, 'y1'); hl(lay, cx - 8, cx + 7, 22, 'y2'); vl(lay, cx - 9, 23, 32, 'y2')
    hl(lay, cx - 7, cx + 6, 34, 'y5'); hl(lay, cx - 8, cx + 7, 33, 'y4'); vl(lay, cx + 8, 23, 32, 'y4')
    ell(lay, cx - 0.5, 27, 1.7, 1.7, 'inkwarm'); rect(lay, cx - 1, 28, 1, 3, 'inkwarm'); rect(lay, cx, 28, 1, 3, 'e5')
    outline(lay, 'inkwarm'); out.alpha_composite(lay)
    return out



# ---------- 1.2.4: veckans krukor (rare_7..9, en per hel vecka i Veckans trädgård) och mästarmärket ----------
def rare_sun():
    """Solkrukan: gulglaserad kruka med en stor solros."""
    im = rc()
    cx = 12
    P_pot(im, cx, BYR, 12, 9, 8, ['y1', 'y2', 'y3', 'y5'], rim=2)
    px(im, 9, 26, 'white'); px(im, 9, 27, 'y1')
    P_stem(im, [(cx, 22), (cx - 1, 16), (cx, 10)], 'g5')
    P_leaf(im, cx, 19, cx - 6, 16, 2.2, 'g2', 'g4')
    P_leaf(im, cx, 17, cx + 6, 14, 2.2, 'g3', 'g5')
    lay = layer(im)
    for (dx, dy) in ((0, -5), (3, -4), (5, -1), (4, 3), (0, 5), (-4, 3), (-5, -1), (-3, -4)):
        ell(lay, cx + dx, 7 + dy, 1.6, 1.6, 'y2' if dy <= 0 else 'y3')
    for (dx, dy) in ((0, -5), (3, -4), (-3, -4), (-5, -1)):
        px(lay, cx + dx, 7 + dy - 1, 'y1')
    ell(lay, cx, 7, 3.2, 3.2, 'e4'); ell(lay, cx - 0.6, 6.4, 1.6, 1.6, 'e3'); px(lay, cx - 1, 6, 'e2')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return fin(im)


def rare_tulips():
    """Tulpankrukan: rosa randig kruka med tre tulpaner."""
    im = rc()
    cx = 12
    P_pot(im, cx, BYR, 13, 10, 8, ['p1', 'p2', 'p3', 'p4'], rim=2)
    for x in (8, 11, 14):
        px(im, x, 26, 'c1'); px(im, x, 27, 'c1'); px(im, x, 28, 'c2')
    for (bx, ty, ramp) in ((cx - 5, 9, ('t1', 'r1', 'r2')), (cx, 5, ('y1', 'y2', 'y4')), (cx + 5, 10, ('v1', 'v2', 'v3'))):
        P_stem(im, [(cx + (bx - cx) * 0.4, 22), (bx, ty + 5)], 'g5')
        P_leaf(im, cx + (bx - cx) * 0.4, 21, bx + (2 if bx <= cx else -2), ty + 9, 1.8, 'g2', 'g4')
        lay = layer(im)
        rect(lay, bx - 2, ty + 1, 5, 4, ramp[1]); hl(lay, bx - 1, bx + 1, ty + 5, ramp[2])
        px(lay, bx - 2, ty, ramp[1]); px(lay, bx, ty, ramp[0]); px(lay, bx + 2, ty, ramp[1])
        vl(lay, bx - 2, ty + 1, ty + 3, ramp[0]); vl(lay, bx + 2, ty + 2, ty + 4, ramp[2])
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return fin(im)


def rare_topiary():
    """Stjärnkrukan: terrakotta med guldstjärna och en klippt buxbomskula med små blommor."""
    im = rc()
    cx = 12
    P_pot(im, cx, BYR, 12, 9, 8, rim=2)
    for (x, y) in ((cx, 25), (cx - 1, 26), (cx, 26), (cx + 1, 26), (cx, 27), (cx - 1, 28), (cx + 1, 28)):
        px(im, x, y, 'y2')
    px(im, cx, 26, 'y1')
    P_stem(im, [(cx, 22), (cx, 15)], 'e3', 1, 'inkwarm')
    P_bush(im, cx, 9, 7.5, 7, LEAF, 21, n=8, rmin=2.4, rmax=3.4)
    for (x, y, c) in ((8, 6, 'p2'), (15, 5, 'white'), (12, 10, 'y2'), (7, 11, 'white'), (16, 11, 'p2')):
        P_flower(im, x, y, c, 'y1' if c != 'y2' else 't3')
    return fin(im)


def master_badge():
    """Mästarmärket: en guldrosett med stjärna och två band (hänger på bjälken i orangeriet)."""
    im = new(18, 24)
    lay = layer(im)
    for (x0, x1, y0) in ((4, 7, 13), (10, 13, 13)):
        for y in range(y0, 23):
            hl(lay, x0, x1, y, 't3' if x0 < 9 else 't4')
        px(lay, x0 + 1, 22, CLEAR); px(lay, x0 + 2, 22, CLEAR)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    ball(lay, 8.5, 8.5, 7.6, 7.6, ['y1', 'y2', 'y3', 'y4', 'y5'], dith=0.4)
    ell(lay, 8.5, 8.5, 4.6, 4.6, 'y2')
    for (x, y) in ((8, 5), (9, 5), (8, 6), (9, 6), (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7), (12, 7), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8), (11, 8),
                   (7, 9), (8, 9), (9, 9), (10, 9), (6, 10), (7, 10), (10, 10), (11, 10), (6, 11), (11, 11)):
        px(lay, x, y, 'c1')
    px(lay, 8, 5, 'white'); px(lay, 5, 4, 'white'); px(lay, 4, 5, 'white')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return fin(im)


def build(reg, rooms):
    import rooms as RM
    for i, fn in enumerate((rare_bonsai, rare_rainbow, rare_moon, rare_crystal, rare_cat, rare_pumpkin)):
        reg.add('rare_%d' % (i + 1), fn(), F)
    for i, fn in enumerate((rare_sun, rare_tulips, rare_topiary)):
        reg.add('rare_%d' % (i + 7), fn(), F)
    reg.add('master_badge', master_badge(), F)
    for rid in RM.ROOM_IDS:
        reg.add('thumb_' + rid, thumb(RM.scene(reg, rooms, rid)), F)
    reg.add('thumb_locked', thumb_locked(), F)


def previews(reg, rooms):
    I = reg.images
    preview('a_rare', [I['rare_%d' % i] for i in range(1, 7)], scale=8, cols=6, bg='#b7b0a2')
    preview('a_rare2', [I['rare_7'], I['rare_8'], I['rare_9'], I['master_badge'], I['rare_1'], I['rare_6']], scale=8, cols=6, bg='#b7b0a2')
    preview('a_thumbs', [I['thumb_' + r] for r in ('orangery', 'pond', 'orchid', 'cactus', 'locked')], scale=6, cols=3, bg='#f4f1de')
