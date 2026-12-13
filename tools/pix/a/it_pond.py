# -*- coding: utf-8 -*-
"""Dammrummets saker."""
from parts import *

CX, BY = 48, 90
KOI = ['#f7c27a', '#f0913a', '#d9652f']


def water_mask(x, y):
    return ((x - 59.5) / 59.0) ** 2 + ((y - 16) / 15.5) ** 2 <= 1.0


def water():
    fr = []
    glints = [(22, 8, 7), (44, 5, 5), (70, 9, 8), (92, 13, 6), (30, 20, 9), (56, 24, 7), (80, 22, 6), (14, 15, 5), (102, 19, 5), (60, 14, 6)]
    for f in range(4):
        im = new(120, 33)
        for y in range(33):
            for x in range(120):
                if water_mask(x, y):
                    im.putpixel((x, y), A('b2', 70 if y > 6 else 30))
        for i, (gx, gy, gl) in enumerate(glints):
            ph = (f + i) % 4
            if ph == 3:
                continue
            x = gx + ph
            l = gl - (2 if ph == 2 else 0)
            for k in range(l):
                if water_mask(x + k, gy):
                    px(im, x + k, gy, 'b1' if ph != 1 or k not in (l // 2, l // 2 - 1) else 'white')
        # en ring som vidgas
        r = 3 + f * 2.2
        for a in range(0, 360, 8):
            t = math.radians(a)
            x = int(round(84 + math.cos(t) * r * 2)); y = int(round(17 + math.sin(t) * r * 0.7))
            if water_mask(x, y) and (a // 8 + f) % 3:
                bl(im, x, y, 'white', 150 - f * 30)
        fr.append(im)
    return 'raw', fr


def water_old():
    im = new(120, 33)
    rnd = random.Random(3)
    scum = mix('g5', 'e4', 0.35); scum2 = mix('g4', 'e3', 0.3); dark = mix('g6', 'e5', 0.4)
    for y in range(33):
        for x in range(120):
            if water_mask(x, y):
                v = math.sin(x * 0.21 + y * 0.5) + math.sin(x * 0.09 - y * 0.8 + 2)
                c = scum2 if v > 0.9 else (dark if v < -1.0 or y < 5 else scum)
                im.putpixel((x, y), c)
    for i in range(14):                       # vissna löv och pinnar
        x = rnd.randint(10, 108); y = rnd.randint(6, 28)
        if water_mask(x, y) and water_mask(x + 3, y + 1):
            c = rnd.choice(['y4', 'e2', 'e3', 't4'])
            px(im, x, y, c); px(im, x + 1, y, c); px(im, x + 1, y + 1, 'e5'); px(im, x + 2, y, 'e5') if i % 2 else px(im, x, y + 1, c)
    for (x0, y0, x1, y1) in ((30, 12, 42, 15), (70, 22, 84, 20), (90, 10, 97, 13)):
        line(im, x0, y0, x1, y1, 'e5'); line(im, x0, y0 - 1, x1, y1 - 1, 'e3')
    for (x, y) in ((50, 9), (20, 18), (100, 17), (64, 27)):   # bubblor
        px(im, x, y, 'g2'); px(im, x + 1, y + 1, 'g3')
    return 'raw', im


def bowl(lay, cx, top, widths, ramp=STONE, waterc='b3'):
    for j, w in enumerate(widths):
        xa = int(round(cx - w / 2.0)); xb = xa + w - 1
        for x in range(xa, xb + 1):
            u = (x - xa) / float(max(1, w - 1))
            k = 0 if u < 0.18 else (1 if u < 0.55 else (2 if u < 0.85 else 3))
            if j == 0:
                k = max(0, k - 1)
            px(lay, x, top + j, ramp[k])
    if waterc:
        w = widths[0]
        hl(lay, int(round(cx - w / 2.0)) + 2, int(round(cx + w / 2.0)) - 3, top, waterc)
        px(lay, int(cx - w / 4), top, 'b1'); px(lay, int(cx + w / 5), top, 'b1')


def fountain():
    fr = []
    for f in range(4):
        im = cv()
        lay = layer(im)
        cyl(lay, 45, 71, 7, 20, STONE)
        hl(lay, 43, 53, 89, 's3'); hl(lay, 43, 53, 90, 's4'); hl(lay, 44, 52, 88, 's2')
        cyl(lay, 46, 55, 5, 12, STONE)
        bowl(lay, CX + 0.5, 66, [30, 30, 28, 24, 18, 10])
        bowl(lay, CX + 0.5, 52, [16, 16, 14, 10])
        ell(lay, 48.5, 48.5, 2.4, 2.4, 's2'); px(lay, 48, 47, 'c1'); px(lay, 49, 50, 's3')
        outline(lay, 'i5'); im.alpha_composite(lay)
        # vatten: stråle, fall och plask
        jet = [(48, 44), (48, 43), (49, 45), (48, 42)] if f % 2 == 0 else [(49, 44), (48, 45), (48, 43), (49, 42)]
        for (x, y) in jet:
            px(im, x, y, 'white' if y < 44 else 'b1')
        px(im, 46, 45 + f % 2, 'b1'); px(im, 51, 46 - f % 2, 'b1')
        for (x, y0, y1) in ((41, 53, 65), (56, 53, 65), (34, 67, 89), (63, 67, 89), (48, 56, 65)):
            for y in range(y0, y1 + 1):
                k = (y + f) % 4
                if k == 3:
                    continue
                px(im, x, y, 'b1' if k == 0 else ('white' if k == 1 else 'b2'))
        for (x) in (34, 63):
            a = [0, 1, 2, 1][f]
            px(im, x - 1 - a, 90, 'white'); px(im, x + 1 + a, 90, 'white'); px(im, x, 90, 'b1')
            if a:
                px(im, x - a, 89, 'b1'); px(im, x + a, 89, 'b1')
        fr.append(im)
    return fr, CX


def fountain_old():
    im = cv()
    lay = layer(im)
    cyl(lay, 45, 71, 7, 20, STONE)
    hl(lay, 43, 53, 89, 's3'); hl(lay, 43, 53, 90, 's4'); hl(lay, 44, 52, 88, 's2')
    bowl(lay, CX + 0.5, 66, [30, 30, 28, 24, 18, 10], STONE, None)
    # avslagen bit till höger
    for (x, y) in ((63, 66), (62, 66), (61, 66), (60, 66), (59, 66), (63, 67), (62, 67), (61, 67), (60, 67), (62, 68), (61, 68), (58, 66)):
        lay.putpixel((x, y), CLEAR)
    cyl(lay, 46, 61, 5, 6, STONE)
    for (x, y) in ((46, 61), (47, 61), (50, 61), (48, 62), (50, 62)):
        lay.putpixel((x, y), CLEAR)
    outline(lay, 'i5'); im.alpha_composite(lay)
    for (x0, y0, x1, y1) in ((40, 67, 44, 71), (44, 71, 43, 74), (52, 67, 54, 70)):   # sprickor
        line(im, x0, y0, x1, y1, 's4')
    # övre skålen ligger nedfallen
    lay = layer(im)
    for j, (xa, xb) in enumerate(((60, 71), (59, 73), (60, 73), (62, 72), (64, 70))):
        for x in range(xa, xb + 1):
            px(lay, x, 85 + j, 's1' if j == 0 else ('s2' if x < 67 else 's3'))
    hl(lay, 62, 70, 86, 's4')
    outline(lay, 'i5'); im.alpha_composite(lay)
    for (x, y, c) in ((36, 65, 'g4'), (37, 65, 'g3'), (38, 65, 'g4'), (36, 66, 'g5'), (45, 72, 'g4'), (46, 73, 'g5'), (45, 73, 'g4'), (50, 80, 'g4'), (51, 81, 'g5'), (47, 60, 'g4'),
                      (48, 60, 'g3'), (66, 84, 'g4'), (67, 84, 'g3'), (44, 88, 'g5'), (45, 87, 'g4'), (54, 66, 'g4'), (55, 66, 'g5')):
        px(im, x, y, c)
    return im, CX


def iris():
    im = cv()
    for i, (dx, tip, hgt) in enumerate(((-9, -12, 24), (-5, -6, 31), (-1, -2, 27), (3, 5, 32), (7, 11, 23), (-7, -14, 15), (5, 13, 16), (0, 1, 20))):
        frond(im, [(CX + dx * 0.5, BY), (CX + dx, BY - hgt * 0.6), (CX + tip, BY - hgt)], 1.7, 0.4, 'g3' if i % 2 else 'g2', 'g4' if i % 2 else 'g5')
    for (x, y) in ((40, 60), (48, 54), (56, 58), (44, 66)):
        P_stem(im, [(x, y + 3), (x, y + 14)], 'g4')
        lay = layer(im)
        for (dx, dy, c) in ((0, -3, 'v1'), (-1, -2, 'v1'), (0, -2, 'v2'), (1, -2, 'v2'), (-2, 0, 'v2'), (-1, -1, 'v2'), (0, -1, 'v2'), (1, -1, 'v3'), (2, 0, 'v3'), (-2, 1, 'v1'), (-1, 0, 'v2'),
                            (0, 0, 'y2'), (1, 0, 'v2'), (2, 1, 'v2'), (-1, 1, 'v2'), (0, 1, 'y3'), (1, 1, 'v3'), (0, 2, 'v3'), (-3, 1, 'v2'), (3, 1, 'v3')):
            px(lay, x + dx, y + dy, c)
        outline(lay, 'inkblue'); im.alpha_composite(lay)
    lay = layer(im)
    for x in range(38, 59):
        px(lay, x, BY, 's3' if x % 3 else 's4'); px(lay, x, BY - 1, 's2' if (x // 2) % 2 else 'g4') if 40 < x < 57 else None
    outline(lay, 'i5'); im.alpha_composite(lay)
    return fin(im), CX


def iris_old():
    return weeds(seed=14, w=34, hmax=16, cols=('g5', 'g4', 'e2', 'g5', 'y4')), CX


def lilies():
    im = cv()
    for (x, y, rx, ry, notch) in ((36, 84, 7, 3, 1), (52, 87, 8, 3.2, -1), (62, 82, 5.5, 2.4, 1), (45, 80, 4.5, 2, -1)):
        lay = layer(im)
        ell(lay, x, y, rx, ry, 'g4'); ell(lay, x - 0.6, y - 0.5, rx - 1.2, ry - 0.9, 'g3')
        ell(lay, x - rx * 0.35, y - ry * 0.3, rx * 0.35, ry * 0.3, 'g2')
        for k in range(int(rx)):
            lay.putpixel((int(x + notch * k), int(y + (k // 3))), CLEAR) if k > 1 else None
        outline(lay, OC); im.alpha_composite(lay)
    for (x, y) in ((38, 81), (55, 84)):
        lay = layer(im)
        for (dx, dy, c) in ((0, -3, 'p1'), (-1, -2, 'p1'), (0, -2, 'c1'), (1, -2, 'p2'), (-3, -1, 'p2'), (-2, -1, 'p1'), (-1, -1, 'p1'), (0, -1, 'y2'), (1, -1, 'p2'), (2, -1, 'p2'), (3, -1, 'p3'),
                            (-2, 0, 'p2'), (-1, 0, 'p2'), (0, 0, 'y3'), (1, 0, 'p3'), (2, 0, 'p3'), (-2, -2, 'p2'), (2, -2, 'p3')):
            px(lay, x + dx, y + dy, c)
        outline(lay, 'p4'); im.alpha_composite(lay)
    return fin(im), 49


def frog():
    fr = []
    for f in range(4):
        im = cv()
        lay = layer(im)
        ball(lay, 48, 85.5, 6.2, 4.6, ['g2', 'g3', 'g4', 'g5'], dith=0.4)
        # bakben
        ell(lay, 53, 88, 3.2, 2.2, 'g4'); ell(lay, 52.6, 87.6, 2.2, 1.4, 'g3')
        hl(lay, 54, 57, 90, 'g4'); hl(lay, 41, 44, 90, 'g3'); px(lay, 44, 89, 'g3')
        # ögon
        for ex in (43, 48):
            ell(lay, ex + 0.5, 80.6, 1.6, 1.6, 'g3')
        # mage/strupe
        hl(lay, 42, 47, 87, 'c1'); hl(lay, 43, 46, 88, 'c2')
        if f == 1:
            ell(lay, 42.5, 86.5, 2.6, 2.4, 'c1'); px(lay, 41, 86, 'white')
        outline(lay, OC)
        for ex in (43, 48):
            if f == 3:
                hl(lay, ex, ex + 1, 81, OC)
            else:
                px(lay, ex + 1, 81, 'ink'); px(lay, ex, 80, 'white') if False else px(lay, ex, 81, 'y2')
        hl(lay, 42, 46, 84, OC)
        px(lay, 50, 84, 'g2'); px(lay, 52, 83, 'g5')
        im.alpha_composite(lay)
        fr.append(fin(im))
    return fr, CX


def fern():
    im = cv()
    for i, (tipx, tipy, mx, my) in enumerate(((-19, 82, -14, 62), (19, 80, 15, 60), (-16, 68, -9, 54), (16, 66, 10, 52), (-9, 56, -5, 50), (9, 55, 5, 49), (0, 50, 0, 56), (-20, 74, -12, 58), (20, 73, 13, 57))):
        b = bez([(CX, 76), (CX + mx, my), (CX + tipx, tipy)], 16)
        lay = layer(im)
        for k, (x, y) in enumerate(b):
            w = 2.6 * math.sin(math.pi * (k + 1) / 18.0) + 0.5
            for s in (-1, 1):
                px(lay, int(round(x)), int(round(y + s * w)), 'g3' if s < 0 else 'g4')
                px(lay, int(round(x)), int(round(y + s * w * 0.5)), 'g3' if s < 0 else 'g4')
            px(lay, int(round(x)), int(round(y)), 'g2' if i % 2 else 'g3')
        outline(lay, OC); im.alpha_composite(lay)
    stone_shape(im, [9, 9, 8, 8, 7.5, 7, 7, 6.5, 6, 6, 5.5, 5.5, 6, 6.5], CX, 77)
    hl(im, 40, 56, 78, 's4')
    return fin(im), CX


def koi():
    fr = []
    for f in range(4):
        im = new(34, 16)
        w = [0, 1, 0, -1][f]
        for (x0, y0, cols, d, ph) in ((4 + (f % 2), 3, KOI, 1, 0), (16 - (f // 2), 10, ['c1', 'c2', 'c4'], 1, 1)):
            lay = layer(im)
            ww = [0, 1, 0, -1][(f + ph) % 4]
            ell(lay, x0 + 6, y0 + 2, 5, 2, cols[1]); ell(lay, x0 + 5, y0 + 1.6, 3.4, 1.2, cols[0])
            # stjärtfena som viftar
            px(lay, x0 + 12, y0 + 2 + ww, cols[1]); px(lay, x0 + 13, y0 + 1 + ww, cols[1]); px(lay, x0 + 13, y0 + 3 + ww, cols[1]); px(lay, x0 + 14, y0 + ww, cols[0]); px(lay, x0 + 14, y0 + 4 + ww, cols[2])
            px(lay, x0 + 5, y0, cols[1]); px(lay, x0 + 6, y0 + 4, cols[2])           # sidofenor
            if cols[0] == 'c1':
                px(lay, x0 + 5, y0 + 2, 'r1'); px(lay, x0 + 6, y0 + 2, 'r1'); px(lay, x0 + 6, y0 + 1, 'r1'); px(lay, x0 + 9, y0 + 2, 'r1')
            else:
                px(lay, x0 + 7, y0 + 2, 'c1'); px(lay, x0 + 8, y0 + 1, 'c1'); px(lay, x0 + 4, y0 + 2, 'c1')
            px(lay, x0 + 2, y0 + 1, 'ink')
            outline(lay, 'b6'); im.alpha_composite(lay)
        fr.append(im)
    return 'raw', fr


def lantern():
    fr = []
    for f in range(3):
        im = cv()
        stone_shape(im, [8, 8, 7], CX + 0.5, 88)                       # fot
        stone_shape(im, [2.5] * 12, CX + 0.5, 76)                      # pelare
        stone_shape(im, [6, 6], CX + 0.5, 74)
        lay = layer(im)                                                 # ljushus
        rect(lay, 43, 64, 11, 10, 's2'); vl(lay, 43, 64, 73, 's1'); vl(lay, 53, 64, 73, 's3')
        rect(lay, 46, 66, 5, 6, ['y1', 'y2', 'y1'][f])
        px(lay, 48, 69 - (f == 2), 'white'); px(lay, 48, 70, 't2'); px(lay, 48, 71, 'c1')
        vl(lay, 48, 66, 67 - (f == 2), ['y1', 'y2', 'y1'][f])
        outline(lay, 'i5'); im.alpha_composite(lay)
        lay = layer(im)                                                 # tak med uppsvängda hörn
        for j, hw in enumerate((3, 5, 8, 11)):
            for x in range(int(CX - hw), int(CX + hw) + 2):
                u = (x - (CX - hw)) / float(2 * hw + 1)
                px(lay, x, 60 + j, 's1' if u < 0.3 else ('s2' if u < 0.7 else 's3'))
        px(lay, 36, 62, 's1'); px(lay, 61, 62, 's3'); px(lay, 35, 61, 's1'); px(lay, 62, 61, 's3')
        ell(lay, 48.5, 57.5, 2, 2, 's2'); px(lay, 48, 56, 'c1'); px(lay, 48, 54, 's2'); px(lay, 49, 54, 's3'); px(lay, 48, 55, 's2'); px(lay, 49, 55, 's3')
        outline(lay, 'i5')
        for (x, y, c) in ((40, 61, 'g4'), (41, 60, 'g3'), (42, 60, 'g4'), (43, 61, 'g4'), (39, 62, 'g5'), (55, 62, 'g4'), (56, 63, 'g5'), (41, 88, 'g4'), (42, 88, 'g5')):
            px(lay, x, y, c)
        im.alpha_composite(lay)
        g = layer(im)
        glowdot(g, 48, 69, [8, 9.5, 7.5][f], 'y1', [90, 110, 80][f])
        out = layer(im); out.alpha_composite(g); out.alpha_composite(im)
        # glöden får bara synas utanför stenen
        fr.append(out)
    return fr, CX


def reeds():
    fr = []
    pos = [(58, 54), (59, 53), (58, 52), (57, 53)]
    for f in range(4):
        im = cv()
        for i, (dx, tip, hgt) in enumerate(((-7, -11, 26), (-3, -5, 34), (2, 4, 30), (6, 10, 24), (0, -1, 20))):
            frond(im, [(CX + dx * 0.5, BY), (CX + dx, BY - hgt * 0.6), (CX + tip, BY - hgt)], 1.3, 0.3, 'g3', 'g5')
        for (x, top) in ((44, 52), (50, 47), (54, 56)):
            P_stem(im, [(x, top + 6), (x, BY - 1)], 'g4')
            lay = layer(im)
            rect(lay, x - 1, top, 3, 7, 'e4'); vl(lay, x - 1, top, top + 6, 'e3'); vl(lay, x + 1, top + 1, top + 6, 'e5'); px(lay, x, top - 1, 'e2'); px(lay, x, top - 2, 'y4')
            outline(lay, 'inkwarm'); im.alpha_composite(lay)
        fin(im)
        # trollslända
        x, y = pos[f]
        lay = layer(im)
        hl(lay, x - 2, x + 3, y, 'b4'); px(lay, x - 3, y, 'b5'); px(lay, x + 3, y, 'b3')
        if f % 2 == 0:
            for (dx, dy) in ((-1, -1), (0, -2), (1, -1), (1, -3), (0, 1), (1, 2)):
                px(lay, x + dx, y + dy, 'white' if dy < 0 else 'b1')
        else:
            for (dx, dy) in ((-1, -1), (0, -1), (1, -1), (2, -2), (0, 1), (1, 1)):
                px(lay, x + dx, y + dy, 'white' if dy < 0 else 'b1')
        outline(lay, 'inkblue'); im.alpha_composite(lay)
        fr.append(im)
    return fr, CX


def birdbath():
    im = cv()
    stone_shape(im, [7, 7.5, 6], CX + 0.5, 88)
    stone_shape(im, [2, 2, 2, 2.5, 3, 2.5, 2, 2, 2, 2, 2.5, 3.5], CX + 0.5, 76)
    lay = layer(im)
    bowl(lay, CX + 0.5, 70, [24, 24, 22, 18, 12, 6])
    outline(lay, 'i5'); im.alpha_composite(lay)
    px(im, 40, 70, 'white'); px(im, 53, 70, 'white')
    # liten blåmes på kanten
    lay = layer(im)
    ell(lay, 56, 66.5, 2.6, 2.4, 'b4'); ell(lay, 55.4, 67.2, 1.6, 1.4, 'y2'); px(lay, 58, 68, 'b5'); px(lay, 59, 68, 'b5'); px(lay, 54, 65, 'c1')
    px(lay, 53, 66, 'y4')
    outline(lay, 'inkblue'); px(lay, 55, 65, 'ink')
    im.alpha_composite(lay)
    for (x, y, c) in ((42, 89, 'g4'), (43, 89, 'g5'), (47, 80, 'g4'), (47, 81, 'g5'), (38, 72, 'g4')):
        px(im, x, y, c)
    return im, CX


def shelfpots():
    im = cv()
    # mossklädd skål med litet träd
    lay = layer(im)
    bowl(lay, 34.5, 86, [16, 16, 14, 10, 8], ['b3', 'b4', 'b5', 'b6'], None)
    outline(lay, 'inkblue'); im.alpha_composite(lay)
    P_stem(im, [(34, 85), (32, 80), (36, 75)], 'e4', 2, 'inkwarm')
    P_bush(im, 30, 77, 5, 2.6, LEAF, 2, n=3, rmin=1.8, rmax=2.4)
    P_bush(im, 38, 73, 5.5, 2.8, LEAF, 5, n=3, rmin=1.8, rmax=2.6)
    P_bush(im, 34.5, 85, 6.5, 1.4, LEAFL, 3, n=3, rmin=1.2, rmax=1.6)
    # liten ormbunke i kruka
    P_pot(im, 52, BY, 9, 7, 7, ['s1', 's2', 's3', 's4'], rim=2, oc='i5')
    for (tx, ty) in ((-6, 78), (6, 77), (-3, 74), (3, 73), (0, 72)):
        frond(im, [(52, 84), (52 + tx * 0.6, ty), (52 + tx, ty + 2)], 1.2, 0.4, 'g2', 'g4', steps=10)
    # stenröse
    for (y, hw, r) in ((86, 5, ['s1', 's2', 's3', 's4']), (82, 3.6, ['s2', 's2', 's3', 's4']), (79, 2.4, ['s1', 's2', 's3'])):
        P_blob(im, 66.5, y + 2, hw, 2.2, r, 'i5', 0.3)
    return fin(im), 50


def kokedama():
    im = cv()
    hook_chain(im, CX, 20, 40)
    for (tx, ty, mx, my) in ((-9, 34, -7, 42), (9, 33, 7, 40), (-3, 28, -3, 38), (4, 27, 3, 37)):
        frond(im, [(CX, 44), (CX + mx, my), (CX + tx, ty)], 1.4, 0.4, 'g2', 'g4', steps=12)
    lay = layer(im)
    ball(lay, CX, 48, 6.3, 6, ['g3', 'g4', 'g5', 'g6'], dith=1.0)
    for a in (-0.5, 0.2, 0.9):
        for i in range(-6, 7):
            y = 48 + int(round(i * a * 0.5 + math.sin(i * 0.5) * 1.2))
            if ((i) ** 2 / 40.0 + (y - 48) ** 2 / 36.0) < 0.95:
                px(lay, CX + i, y, 'e3' if i < 2 else 'e4')
    outline(lay, OC); im.alpha_composite(lay)
    frond(im, [(CX + 3, 52), (CX + 9, 56), (CX + 8, 63)], 1.2, 0.4, 'g3', 'g5', steps=12)
    fin(im)
    return sway(im, 20, 1.5), CX


ITEMS = [
    dict(id='water', fn=water, before=water_old, x=132, y=205, fps=4, sv='Klart vatten', en='Clear water'),
    dict(id='fountain', fn=fountain, before=fountain_old, x=132, y=192, fps=8, sv='Lagad fontän', en='Mended fountain'),
    dict(id='iris', fn=iris, before=iris_old, x=62, y=174, sv='Svärdsliljor', en='Irises'),
    dict(id='lilies', fn=lilies, x=164, y=200, sv='Näckrosblad', en='Lily pads'),
    dict(id='frog', fn=frog, x=99, y=209, fps=2, sv='Groda', en='Frog'),
    dict(id='fern', fn=fern, x=205, y=178, sv='Stor ormbunke', en='Big fern'),
    dict(id='koi', fn=koi, x=110, y=200, fps=4, sv='Koikarpar', en='Koi'),
    dict(id='lantern', fn=lantern, x=52, y=200, fps=5, sv='Stenlykta', en='Stone lantern'),
    dict(id='reeds', fn=reeds, x=192, y=204, fps=6, sv='Kaveldun med trollslända', en='Reeds and dragonfly'),
    dict(id='birdbath', fn=birdbath, x=215, y=214, sv='Fågelbad', en='Bird bath'),
    dict(id='shelfpots', fn=shelfpots, x=200, y=126, sv='Mossträd och stenröse', en='Moss tree and cairn'),
    dict(id='kokedama', fn=kokedama, hang=50, x=88, fps=3, sv='Mossboll', en='Kokedama'),
]
PREFIX = 'pd'
