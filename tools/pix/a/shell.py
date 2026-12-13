# -*- coding: utf-8 -*-
"""A3 – rummens bakgrunder (264×220): glasgavel med himmel bakom, sockel, golv i perspektiv, fasta möbler."""
from lib import *
import bg as BG

W, H = 264, 220
CXF = 131.5
FLOOR_Y = 150
VPY = 104
OC = '#2a5239'

THEMES = {
    'orangery': dict(
        sky=[mix('b4', 'b3', 0.5), 'b3', 'b2', 'b1', 'c1'], iron=['g4', 'g5', 'g6', 'ink'],
        hill=[mix('b2', 'g3', 0.35), mix('b3', 'g4', 0.5), mix('g3', 'b3', 0.25), mix('g4', 'b4', 0.3)],
        tint=('#d6f0ee', 40), plinth='brick'),
    'pond': dict(
        sky=['b3', mix('b3', 'b2', 0.5), 'b2', 'b1', '#eef7ee'], iron=['i2', 'i3', 'i4', 'i5'],
        hill=[mix('b2', 'g3', 0.25), mix('b3', 'g4', 0.4), mix('g4', 'b3', 0.35), mix('g5', 'b4', 0.35)],
        tint=('#bfe6dc', 64), plinth='stone'),
    'orchid': dict(
        sky=['v1', mix('v1', 'p1', 0.5), 'p1', mix('p1', 'y1', 0.5), 'y1', 'c1'], iron=['e2', 'e3', 'e4', 'e6'],
        hill=[mix('v1', 'p2', 0.3), mix('v2', 'p3', 0.4), mix('v2', 'g4', 0.5), mix('v3', 'g5', 0.5)],
        tint=('#fbe3ea', 44), plinth='wood'),
    'cactus': dict(
        sky=[mix('b3', 'b2', 0.5), 'b2', mix('b1', 'y1', 0.4), 'y1', mix('y1', 'y2', 0.5)], iron=['t2', mix('t4', 'e3', 0.5), mix('t5', 'e4', 0.5), 'inkwarm'],
        hill=[mix('y2', 't2', 0.35), mix('t2', 'e2', 0.4), mix('e1', 'y3', 0.3), mix('e2', 't3', 0.4)],
        tint=('#fff0c4', 46), plinth='adobe'),
}


def gy(x):
    return 12 + abs(x - CXF) * 0.265


def floor_uv(x, y, c=0.415, zs=560.0):
    d = float(y - VPY)
    return (x - CXF) / (d * c), zs / d, d


def member_h(im, x0, x1, y, R):
    for i, c in enumerate(R):
        hl(im, x0, x1, y + i, c)


def member_v(im, x, y0, y1, R):
    order = [R[1], R[0], R[2], R[3]]
    for i, c in enumerate(order):
        vl(im, x + i, y0, y1, c)


def arc(im, cx, cy, r, R, thick=3, a0=0, a1=180):
    for k in range(thick):
        c = R[min(k, len(R) - 2)] if thick < 4 else R[k]
        rr = r - k
        for i in range(a0 * 6, a1 * 6 + 1):
            t = math.radians(i / 6.0)
            px(im, int(round(cx - math.cos(t) * rr)), int(round(cy - math.sin(t) * rr)), c)


def outside(im, th, seed):
    sky = smooth_ramp(th['sky'], 13)
    dgrad(im, 0, 0, W, 132, sky)
    c1 = BG.cloud(48, 16, [(24, 11, 22, 4.6), (15, 8, 8, 6), (27, 6.5, 9, 6.5), (37, 9, 7, 5)])
    c2 = BG.cloud(32, 12, [(16, 8.5, 15, 3.4), (11, 6, 6, 4.6), (20, 5, 6.5, 5)])
    if seed % 2 == 0:
        paste(im, c1, 150, 62); paste(im, c2, 52, 74)
    else:
        paste(im, c2, 170, 70); paste(im, c1, 30, 60)
    hc = th['hill']
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6)
    for x in range(W):
        a = x / 132.0 * math.pi
        y1 = 104 + 7 * math.sin(a * 0.8 + ph) + 3 * math.sin(a * 2.1 + ph * 2)
        y2 = 117 + 4 * math.sin(a * 1.3 + ph + 2) + 2 * math.sin(a * 3.3)
        for y in range(int(y1), 136):
            px(im, x, y, hc[1] if y >= y2 else hc[0])
    for x in range(-3, W + 6, 10):
        a = x / 132.0 * math.pi
        y2 = 117 + 4 * math.sin(a * 1.3 + ph + 2) + 2 * math.sin(a * 3.3)
        r = rnd.uniform(3, 5.5); xx = x + rnd.randint(-2, 2)
        if rnd.random() < 0.22:
            ell(im, xx, y2 - 5, 1.8, 7, hc[3])
        else:
            ell(im, xx, y2 - r + 2, r, r, hc[3]); ell(im, xx - 1, y2 - r + 1, r * 0.65, r * 0.65, hc[2])
    for x in range(-4, W + 8, 12):
        r = rnd.uniform(8, 11)
        ell(im, x + rnd.randint(-2, 2), 134 - r * 0.2, r, r * 0.8, hc[2])
        ell(im, x + rnd.randint(-2, 2) - 2, 132 - r * 0.3, r * 0.6, r * 0.45, mix(hc[2], hc[0], 0.5))


def glass_and_frame(im, th):
    R = th['iron']
    tint, ta = th['tint']
    p = im.load()
    # glasets ton + blänk
    for y in range(0, 134):
        for x in range(W):
            c = mix(p[x, y], tint, ta / 255.0)
            if y < gy(x):
                c = mix(c, 'white', 0.22)       # takglaset är ljusare
            k = (x + y) % 47
            if y >= gy(x) + 4 and (k < 4 or k == 6):
                c = mix(c, 'white', 0.3 if k < 4 else 0.16)
            p[x, y] = c
    thin = R[1]
    # ---- taket ovanför gaveln: åsar mot betraktaren ----
    for s in (1.2, 1.48, 1.9):
        for x in range(W):
            y = VPY - (VPY - 12) * s + abs(x - CXF) * 0.265 * s
            if 0 <= y < gy(x) - 2:
                px(im, x, int(round(y)), thin); px(im, x, int(round(y)) + 1, R[2])
    vl(im, 131, 0, 12, R[1]); vl(im, 132, 0, 12, R[2])
    # ---- glasspröjsar (tunna) ----
    # mittvalv: solfjäder
    for a in range(30, 151, 30):
        t = math.radians(a)
        line(im, CXF - math.cos(t) * 14, 100 - math.sin(t) * 14, CXF - math.cos(t) * 40, 100 - math.sin(t) * 40, thin)
    arc(im, CXF, 100, 14, [thin, thin], 1)
    for x in (110, 153):
        vl(im, x, 101, 133, thin)
    vl(im, 131, 101, 133, thin)
    hl(im, 90, 173, 118, thin)
    # sidofack
    for (a, b) in ((2, 41), (46, 85), (178, 217), (222, 261)):
        m = (a + b) // 2
        vl(im, m, 60, 133, thin)
        hl(im, a, b, 106, thin)
        arc(im, (a + b) / 2.0, 80, 12, [thin, thin], 1)
    # gavelfältet: stag och ring
    for x in (66, 99, 164, 197):
        vl(im, x, int(gy(x)), 46, thin)
    for i in range(0, 360, 3):
        t = math.radians(i)
        px(im, int(round(CXF + math.cos(t) * 9)), int(round(31 + math.sin(t) * 9)), thin)
    for a in range(0, 360, 45):
        t = math.radians(a)
        line(im, CXF + math.cos(t) * 3, 31 + math.sin(t) * 3, CXF + math.cos(t) * 8, 31 + math.sin(t) * 8, thin)
    # ---- bärande delar ----
    # valv
    arc(im, CXF, 100, 42, R, 3)
    for (a, b) in ((2, 41), (46, 85), (178, 217), (222, 261)):
        arc(im, (a + b) / 2.0, 80, 19.5, R, 2)
        member_h(im, a, b, 80, [R[1], R[2]])
    member_h(im, 90, 173, 100, [R[0], R[1], R[2]])
    # stolpar
    for x in (-2, 42, 86, 174, 218, 262):
        member_v(im, x, 50, 133, R)
    # gavelbalk och bindbjälke
    for x in range(W):
        y = int(round(gy(x)))
        for i, c in enumerate([R[0], R[1], R[2], R[3]]):
            px(im, x, y - 1 + i, c)
    member_h(im, 0, W - 1, 46, R)
    for x in (44, 88, 176, 220, 132):      # knoppar i knutpunkterna
        px(im, x - 1, 46, 'c1' if R[0] != 'c1' else 'white')
    # liten sol/ros i gavelns ring
    ell(im, CXF, 31, 2.2, 2.2, 'y3'); px(im, 131, 30, 'y1')


def plinth(im, th):
    kind = th['plinth']
    hl(im, 0, W - 1, 134, 'c1'); hl(im, 0, W - 1, 135, 'c3'); hl(im, 0, W - 1, 136, 'c5')
    rnd = random.Random(3)
    for y in range(137, FLOOR_Y):
        row = (y - 137) // 4; ry = (y - 137) % 4
        for x in range(W):
            if kind == 'brick':
                k = (x + row * 7) % 14
                bi = ((x + row * 7) // 14 * 3 + row) % 5
                base = ['t3', 't4', 't3', 't2', 't3'][bi]
                c = 'c5' if (ry == 3 or k == 13) else (mix(base, 't1', 0.4) if ry == 0 else base)
            elif kind == 'stone':
                k = (x + row * 11) % 22
                bi = ((x + row * 11) // 22 + row) % 3
                base = ['s2', 's1', mix('s2', 'b3', 0.3)][bi]
                c = 's4' if (ry == 3 or k == 21) else (mix(base, 'white', 0.3) if ry == 0 else base)
            elif kind == 'wood':
                k = x % 11
                c = 'e5' if k == 10 else ('e2' if k == 0 else ('e3' if (x // 11) % 2 else mix('e3', 'e2', 0.5)))
                if y == 137:
                    c = 'e4'
            else:  # adobe
                k = (x + row * 9) % 18
                c = mix('t2', 'e1', 0.45) if not (ry == 3 or k == 17) else mix('t3', 'e2', 0.5)
                if ry == 0 and k != 17:
                    c = mix('t1', 'c2', 0.4)
            px(im, x, y, c)
    if kind == 'stone':
        for i in range(26):
            x = rnd.randint(0, W - 1); y = rnd.randint(140, 149)
            px(im, x, y, 'g5'); px(im, x + 1, y, 'g4'); px(im, x, y + 1, 'g5') if y < 149 else None
    if kind == 'wood':
        hl(im, 0, W - 1, 137, 'e2'); hl(im, 0, W - 1, 138, 'e4'); hl(im, 0, W - 1, 148, 'e4'); hl(im, 0, W - 1, 149, 'e5')


def hsh(a, b, m=97):
    return ((a * 73856093) ^ (b * 19349663)) % m


def floor(im, kind):
    for y in range(FLOOR_Y, H):
        for x in range(W):
            u, z, d = floor_uv(x, y)
            # solfläckar från fönstren (ljus uppifrån vänster)
            wx = (x - CXF) / d
            sd = ((x - 118) / 78.0) ** 2 + ((y - 184) / 17.0) ** 2
            sun = sd < 0.75 or (sd < 1.0 and bay(x, y) > (sd - 0.75) * 4)
            if kind == 'checker':
                iu = math.floor(u); iv = math.floor(z)
                fu = u - iu; fz = z - iv
                dark = (iu + iv) % 2 == 0
                c = mix('t2', 'c3', 0.42) if dark else col('c2')
                edge = (fu * d * 0.415 < 1.0) or (fz < 0.06 + 0.25 / d * 6)
                if edge and d > 52:
                    c = mix(c, 'e3', 0.3)
                elif not dark and hsh(iu, iv) % 5 == 0:
                    c = col('c3')
                if sun:
                    c = mix(c, 'c1', 0.3)
            elif kind == 'slabs':
                iv = math.floor(z)
                uu = u * 0.8 + (0.5 if iv % 2 else 0)
                iu = math.floor(uu)
                fu = uu - iu; fz = z - iv
                k = hsh(iu, iv)
                c = [col('s1'), col('s2'), mix('s2', 'b3', 0.35), mix('s1', 'g3', 0.2), mix('s2', 's1', 0.5)][k % 5]
                edge = (fu * d * 0.52 < 1.0) or (fz < 0.05 + 1.5 / d)
                if edge:
                    c = col('g5') if (k + x + y) % 7 == 0 else col('s3')
            elif kind == 'planks':
                uu = u * 2.6
                iu = math.floor(uu); fu = uu - iu
                zz = z * 0.5 + (hsh(iu, 7) % 10) / 10.0
                iv = math.floor(zz); fz = zz - iv
                k = hsh(iu, iv)
                c = [col('e2'), mix('e2', 'e1', 0.4), mix('e2', 'e3', 0.35), col('e2')][k % 4]
                if fu * d * 0.16 < 1.0:
                    c = col('e4')
                elif fz < 0.03 + 0.9 / d:
                    c = col('e3')
                elif sun:
                    c = mix(c, 'y1', 0.22)
                elif (hsh(iu, int(z * 9)) % 23 == 0):
                    c = mix(c, 'e3', 0.5)
            else:   # sand med saltillo-plattor
                iu = math.floor(u * 0.9 + 0.5); iv = math.floor(z)
                fu = u * 0.9 + 0.5 - iu; fz = z - iv
                k = hsh(iu, iv)
                gap = (fu * d * 0.46 < 2.2) or (fz < 0.1 + 2.0 / d)
                if gap:
                    c = mix('e1', 'c3', 0.6) if (x + y * 3) % 5 else col('c3')
                else:
                    c = [mix('t2', 'e1', 0.45), mix('t3', 'e1', 0.4), mix('t2', 'e1', 0.3), mix('t2', 'y2', 0.35)][k % 4]
                    if fz > 0.92 or fu > 0.95:
                        c = mix(c, 't5', 0.25)
                if sun:
                    c = mix(c, 'y1', 0.22)
            px(im, x, y, c)
    # skugga längs väggen
    p = im.load()
    for x in range(W):
        for k, a in enumerate((0.42, 0.26, 0.12)):
            p[x, FLOOR_Y + k] = mix(p[x, FLOOR_Y + k], 'e6', a)


# ------------------------------------------------------------------ fasta möbler

def etagere(im, x0, x1, ys, base, R=('g4', 'g5', 'g6')):
    """Blomtrappa/hylla i järn med ljusa hyllplan. ys = hyllplanens överkant."""
    lay = layer(im)
    top = ys[0] - 36
    for x in (x0, x1 - 2):
        vl(lay, x, top + 4, base, R[1]); vl(lay, x + 1, top + 4, base, R[2])
        ell(lay, x + 0.5, top + 2.5, 1.6, 1.6, 'y3'); px(lay, x, top + 2, 'y1')
    # kryss i nederdelen
    line(lay, x0 + 2, ys[-1] + 5, x1 - 3, base - 2, R[1]); line(lay, x1 - 3, ys[-1] + 5, x0 + 2, base - 2, R[1])
    hl(lay, x0, x1 - 1, top + 6, R[1]); hl(lay, x0, x1 - 1, top + 7, R[2])
    for x in range(x0 + 6, x1 - 4, 6):
        px(lay, x, top + 5, R[1]); px(lay, x, top + 4, R[0])
    outline(lay, 'ink'); im.alpha_composite(lay)
    for y in ys:
        lay = layer(im)
        rect(lay, x0 - 2, y, x1 - x0 + 4, 3, 'c2'); hl(lay, x0 - 2, x1 + 1, y, 'c1'); hl(lay, x0 - 2, x1 + 1, y + 2, 'c4')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # konsoler
        for x in (x0 + 2, x1 - 4):
            px(im, x, y + 4, R[2]); px(im, x + 1, y + 4, R[2]); px(im, x if x < (x0 + x1) / 2 else x + 1, y + 5, R[2])


def table(im, x0, x1, top, base, ramp=WOOD, shelf=None):
    lay = layer(im)
    for x in (x0 + 2, x1 - 4):
        cyl(lay, x, top + 3, 3, base - top - 2, [ramp[1], ramp[2], ramp[3]])
    if shelf:
        rect(lay, x0 + 4, shelf, x1 - x0 - 7, 2, ramp[2]); hl(lay, x0 + 4, x1 - 4, shelf, ramp[1])
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    rect(lay, x0, top, x1 - x0 + 1, 3, ramp[1]); hl(lay, x0, x1, top, ramp[0]); hl(lay, x0, x1, top + 2, ramp[3])
    outline(lay, 'inkwarm'); im.alpha_composite(lay)


def wall_shelf(im, x0, x1, y, ramp=WOOD):
    lay = layer(im)
    for x in (x0 + 3, x1 - 4):
        for k in range(5):
            hl(lay, x, x + 1 + (4 - k) // 2 * (1 if x < (x0 + x1) / 2 else 0), y + 3 + k, ramp[3])
            px(lay, x - ((4 - k) // 2 if x > (x0 + x1) / 2 else 0), y + 3 + k, ramp[3])
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    rect(lay, x0, y, x1 - x0 + 1, 3, ramp[1]); hl(lay, x0, x1, y, ramp[0]); hl(lay, x0, x1, y + 2, ramp[3])
    outline(lay, 'inkwarm'); im.alpha_composite(lay)


def pond_basin(im):
    """Stensatt damm mitt i golvet."""
    cx, cy, rx, ry = 131.5, 188, 66, 21
    lay = layer(im)
    ell(lay, cx, cy, rx, ry, 's2')
    # stenar i kanten
    n = 34
    for i in range(n):
        t = math.tau * i / n + 0.05
        x = cx + math.cos(t) * (rx - 2.5); y = cy + math.sin(t) * (ry - 2.2)
        r = 3.6 if i % 3 else 4.3
        c = ['s1', 's2', mix('s2', 'b3', 0.3)][i % 3]
        ell(lay, x, y, r, r * 0.62, 's4')
        ell(lay, x - 0.3, y - 0.5, r - 0.9, r * 0.62 - 0.7, c)
        px(lay, int(x - 1), int(y - 1), 'c1')
    outline(lay, 'i5'); im.alpha_composite(lay)
    # vatten
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            nx = (x - cx) / (rx - 6.5); ny = (y - cy) / (ry - 5.0)
            d = nx * nx + ny * ny
            if d <= 1.0:
                v = 1.6 + ny * 0.9 + nx * 0.4 + (bay(x, y) - 0.5) * 0.5
                c = ['b5', 'b4', 'b4', 'b3'][max(0, min(3, int(v)))]
                if ny < -0.72 + 0.1 * math.sin(x * 0.7) or d > 0.93:
                    c = 'b6'                 # kantens skugga
                px(im, x, y, c)
    for (x, y, l) in ((100, 184, 6), (120, 192, 9), (150, 181, 7), (160, 194, 5), (138, 187, 4), (90, 191, 4), (172, 187, 5)):
        hl(im, x, x + l, y, 'b2'); px(im, x + l // 2, y, 'white')
    return (cx, cy, rx - 6.5, ry - 5.0)


def room_bg(rid, with_furniture=True):
    th = THEMES[rid]
    im = new(W, H)
    outside(im, th, {'orangery': 2, 'pond': 5, 'orchid': 8, 'cactus': 11}[rid])
    glass_and_frame(im, th)
    plinth(im, th)
    floor(im, {'orangery': 'checker', 'pond': 'slabs', 'orchid': 'planks', 'cactus': 'sand'}[rid])
    if not with_furniture:
        return im
    if rid == 'orangery':
        etagere(im, 150, 224, [88, 124], 158)
    elif rid == 'pond':
        pond_basin(im)
        # stenhylla längs bakväggen till höger
        lay = layer(im)
        rect(lay, 170, 126, 60, 4, 's1'); hl(lay, 170, 229, 129, 's3'); hl(lay, 170, 229, 126, 'c1')
        rect(lay, 174, 130, 5, 24, 's2'); rect(lay, 221, 130, 5, 24, 's2'); vl(lay, 178, 130, 153, 's3'); vl(lay, 225, 130, 153, 's3')
        outline(lay, 'i5'); im.alpha_composite(lay)
    elif rid == 'orchid':
        wall_shelf(im, 38, 112, 128)
        table(im, 176, 226, 134, 162, WOOD)
        # stång för hängande krukor
        lay = layer(im)
        rect(lay, 30, 55, 204, 2, 'e3'); hl(lay, 30, 233, 55, 'e2')
        for x in (44, 131, 219):
            vl(lay, x, 50, 54, 'e4')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
    else:
        # trappställning för kaktusar
        lay = layer(im)
        for i, (x0, y) in enumerate(((40, 116), (40, 134), (40, 152))):
            w = 31 + i * 22
            rect(lay, x0, y, w, 3, 'e2'); hl(lay, x0, x0 + w - 1, y, 'e1'); hl(lay, x0, x0 + w - 1, y + 2, 'e4')
        for x in (42, 68):
            vl(lay, x, 119, 165, 'e3'); vl(lay, x + 1, 119, 165, 'e4')
        vl(lay, 90, 137, 165, 'e3'); vl(lay, 91, 137, 165, 'e4'); vl(lay, 112, 155, 165, 'e3'); vl(lay, 113, 155, 165, 'e4')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        wall_shelf(im, 168, 228, 112, ['e1', 'e2', 'e3', 'e4', 'e5'])
    return im
