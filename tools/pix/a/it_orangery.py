# -*- coding: utf-8 -*-
"""Orangeriets saker. Varje funktion ger (bild eller lista av bildrutor, fot-x i arbetsytan) – eller ('raw', bild/rutor)."""
from parts import *

CX, BY = 48, 90
CAT = ['#f9cf8f', '#f0a653', '#d9822f', '#b0601f']


def pane(old=False):
    im = new(18, 27)
    if not old:
        for y in range(27):
            for x in range(18):
                im.putpixel((x, y), A('white', 30))
                k = (x + y)
                if 14 <= k <= 17:
                    im.putpixel((x, y), A('white', 130))
                elif k == 20:
                    im.putpixel((x, y), A('white', 90))
        for (dx, dy) in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
            px(im, 4 + dx, 5 + dy, 'white')
        px(im, 4, 5, 'c1')
        return 'raw', im
    rnd = random.Random(4)
    for y in range(27):
        for x in range(18):
            im.putpixel((x, y), A('#a9a58c', 96 if (x * 3 + y * 5) % 7 else 130))
    # sprickor från ett hål
    hole = [(8, 11), (9, 11), (10, 11), (7, 12), (8, 12), (9, 12), (10, 12), (11, 12), (8, 13), (9, 13), (10, 13), (9, 14), (11, 11), (7, 13)]
    for (x, y) in hole:
        px(im, x, y, 'i5')
    for (x1, y1) in ((0, 3), (4, 0), (14, 0), (17, 6), (17, 15), (13, 26), (4, 26), (0, 17)):
        line(im, 9, 12, x1, y1, 'i4')
    for (x1, y1) in ((0, 3), (14, 0), (17, 15), (4, 26)):
        line(im, 9, 11, x1, y1 - 1, 'c1')
    for (x, y) in hole:
        px(im, x, y, 'i5')
    # bräda spikad över
    lay = layer(im)
    for i in range(18):
        y = 22 - int(round(i * 0.35))
        for k in range(4):
            px(lay, i, y + k, ['e2', 'e3', 'e3', 'e4'][k])
    px(lay, 2, 23, 'i5'); px(lay, 15, 18, 'i5')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return 'raw', im


def pane_old():
    return pane(True)


def citrus(kind):
    im = cv()
    if kind == 'lemon':
        tub(im, CX, BY, 22, 15)
        seed, rx, ry, cy, fr = 5, 14, 12.5, 47, LEMON
    else:
        tub(im, CX, BY, 22, 15, ('g3', 'g4', 'g5', 'g6'))
        seed, rx, ry, cy, fr = 9, 12.5, 14.5, 45, ORANGE
    lay = layer(im)
    vl(lay, CX - 1, cy + 6, BY - 15, 'e3'); vl(lay, CX, cy + 6, BY - 15, 'e5')
    line(lay, CX, cy + 12, CX + 5, cy + 6, 'e5'); line(lay, CX - 1, cy + 14, CX - 6, cy + 8, 'e3')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    P_bush(im, CX, cy, rx, ry, LEAF, seed, n=13, rmin=3, rmax=4.6)
    rnd = random.Random(seed + 1)
    spots = [(-8, -3), (-2, 5), (6, -5), (9, 4), (-5, -9), (2, -2), (-10, 5), (4, 9)] if kind == 'lemon' else [(-7, -6), (-1, 3), (6, -8), (8, 5), (-4, 10), (2, -3), (-9, 2), (5, 11), (0, -11)]
    for (dx, dy) in spots:
        fruit(im, CX + dx, cy + dy, fr, 2)
    for (dx, dy) in ((-3, -6), (7, 0), (-7, 1), (1, 7)):
        px(im, CX + dx, cy + dy, 'c1'); px(im, CX + dx + 1, cy + dy, 'c1'); px(im, CX + dx, cy + dy + 1, 'c1'); px(im, CX + dx + 1, cy + dy + 1, 'y2')
    return fin(im), CX


def lemon():
    return citrus('lemon')


def orange():
    return citrus('orange')


def bench(old=False):
    im = cv()
    R = ['c1', 'c2', 'c3', 'c4'] if not old else ['c3', 'c4', 'c5', 's4']
    if not old:
        # ryggstöd
        lay = layer(im)
        for x in range(27, 70, 4):
            top = 66 - int(round(3 * (1 - ((x - 48) / 22.0) ** 2)))
            vl(lay, x, top, 77, R[1]); vl(lay, x + 1, top, 77, R[2])
        for x in range(25, 72):
            y = 65 - int(round(3 * (1 - ((x - 48) / 23.0) ** 2)))
            px(lay, x, y - 1, R[0]); px(lay, x, y, R[1]); px(lay, x, y + 1, R[3])
        for x in (25, 26, 70, 71):
            vl(lay, x, 64, 90, R[1] if x in (25, 70) else R[3])
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # ben
        lay = layer(im)
        for x in (28, 66):
            vl(lay, x, 81, 90, R[1]); vl(lay, x + 1, 81, 90, R[1]); vl(lay, x + 2, 81, 90, R[3])
        hl(lay, 30, 66, 85, R[3])
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # sits
        lay = layer(im)
        rect(lay, 24, 78, 49, 4, R[1]); hl(lay, 24, 72, 78, R[0]); hl(lay, 24, 72, 81, R[3])
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # armstöd
        lay = layer(im)
        for x0 in (23, 70):
            rect(lay, x0, 71, 4, 2, R[1]); hl(lay, x0, x0 + 3, 71, R[0])
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # kuddar
        for (x0, ramp, stripe) in ((28, ['y1', 'y2', 'y3', 'y4'], 'c1'), (49, ['t1', 't2', 't3', 't4'], 'c2')):
            lay = layer(im)
            rrect(lay, x0, 71, 19, 7, ramp[1], 2)
            hl(lay, x0 + 2, x0 + 16, 71, ramp[0]); hl(lay, x0 + 1, x0 + 17, 72, ramp[0])
            hl(lay, x0 + 2, x0 + 16, 77, ramp[3]); hl(lay, x0 + 1, x0 + 17, 76, ramp[2])
            for x in range(x0 + 4, x0 + 17, 4):
                vl(lay, x, 73, 75, stripe)
            outline(lay, 'inkwarm'); im.alpha_composite(lay)
        return im, CX
    # trasig: höger sida har rasat, ribbor saknas, sitsen knäckt
    lay = layer(im)
    for x in (27, 31, 43):
        vl(lay, x, 66, 77, R[1]); vl(lay, x + 1, 66, 77, R[2])
    line(lay, 52, 70, 58, 80, R[1], 2)        # lös ribba
    for x in range(25, 50):
        y = 64 + (x - 25) // 12
        px(lay, x, y - 1, R[0]); px(lay, x, y, R[1]); px(lay, x, y + 1, R[3])
    for x in (25, 26):
        vl(lay, x, 64, 90, R[1] if x == 25 else R[3])
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    vl(lay, 28, 81, 90, R[1]); vl(lay, 29, 81, 90, R[1]); vl(lay, 30, 81, 90, R[3])
    line(lay, 62, 88, 72, 90, R[2], 3)        # benet ligger på golvet
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    for x in range(24, 48):
        for k in range(4):
            px(lay, x, 78 + k, [R[0], R[1], R[1], R[3]][k])
    for x in range(48, 72):
        y = 79 + int(round((x - 48) * 0.36))
        for k in range(4):
            px(lay, x, y + k, [R[0], R[1], R[1], R[3]][k])
    for (x, y) in ((47, 78), (48, 79), (47, 80), (46, 81), (49, 80)):
        px(lay, x, y, 'inkwarm')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    # spindelväv och ogräs
    for (x0, y0, x1, y1) in ((27, 66, 36, 78), (30, 66, 36, 78), (27, 72, 36, 78), (27, 69, 33, 66)):
        line(im, x0, y0, x1, y1, 'i1')
    P_leaf(im, 38, 90, 35, 83, 1.3, 'g3', 'g5'); P_leaf(im, 39, 90, 43, 84, 1.3, 'g4', 'g5'); P_leaf(im, 60, 86, 63, 80, 1.2, 'g4', 'g5')
    return fin(im), CX


def bench_old():
    return bench(True)


def cat():
    fr = []
    for f in range(4):
        im = cv()
        k = [0, 1, 2, 1][f]
        # kudde
        lay = layer(im)
        ell(lay, 48, 87, 16, 4.2, 'v3'); ell(lay, 48, 86.3, 15.4, 3.6, 'v2'); ell(lay, 45, 85.2, 10, 1.8, 'v1')
        for x in (33, 63):
            px(lay, x, 88, 'y3'); px(lay, x, 89, 'y4')
        outline(lay, 'inkblue'); im.alpha_composite(lay)
        # kropp (andas)
        lay = layer(im)
        ry = 5.2 + k * 0.45; cy = 81.2 - k * 0.4
        ball(lay, 50, cy, 11, ry, CAT, dith=0.5)
        for (x, l) in ((48, 3), (52, 4), (56, 3)):       # ränder på ryggen
            for i in range(l):
                px(lay, x + (i // 2), int(round(cy - ry + 1 + i)), CAT[3])
        # svans runt framsidan
        b = bez([(60, 82), (60, 88), (47, 86.5)], 14)
        stroke(lay, b, 1.5, 1.1, CAT[2])
        stroke(lay, [(x, y - 0.6) for x, y in b[2:]], 0.8, 0.5, CAT[1])
        px(lay, 47, 86, 'c1'); px(lay, 46, 86, 'c1'); px(lay, 47, 87, 'c2')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # huvud på tassarna
        lay = layer(im)
        ball(lay, 40.5, 81.5, 5.4, 4.4, CAT[:3], dith=0.4)
        for (ex, s) in ((36, 1), (44, -1)):
            px(lay, ex, 77, CAT[1]); px(lay, ex + s, 77, CAT[2]); px(lay, ex, 76, CAT[1] if s == 1 else CAT[2]); px(lay, ex + s, 78, CAT[1])
        px(lay, 36, 77, 'p1')
        hl(lay, 38, 42, 84, 'c1'); hl(lay, 39, 41, 85, 'c1'); px(lay, 40, 83, 'p3')
        outline(lay, 'inkwarm')
        hl(lay, 37, 38, 81, 'inkwarm'); hl(lay, 42, 43, 81, 'inkwarm'); px(lay, 36, 80, 'inkwarm') if False else None
        px(lay, 40, 76, CAT[3]); px(lay, 40, 77, CAT[3]); px(lay, 38, 77, CAT[3]); px(lay, 42, 77, CAT[3])
        # tass
        hl(lay, 43, 46, 86, 'c1'); px(lay, 47, 86, 'inkwarm') if False else None
        im.alpha_composite(lay)
        fr.append(im)
    return fr, CX


def tulip(im, x, base, hgt, cset):
    P_stem(im, [(x, base), (x, base - hgt)], 'g4')
    P_leaf(im, x, base - 1, x - 3, base - hgt * 0.6, 1.2, 'g3', 'g4')
    P_leaf(im, x, base - 1, x + 3, base - hgt * 0.5, 1.2, 'g2', 'g4')
    lay = layer(im)
    y = base - hgt
    for (dx, dy, c) in ((-1, 0, 1), (0, 0, 1), (1, 0, 2), (-1, -1, 0), (0, -1, 1), (1, -1, 2), (-1, -2, 0), (0, -2, 1), (1, -2, 1), (-1, -3, 1), (1, -3, 2), (0, 1, 2)):
        px(lay, x + dx, y + dy, cset[c])
    outline(lay, 'inkwarm'); im.alpha_composite(lay)


def planter():
    im = cv()
    sets = [('r1', 'r1', 'r2'), ('y1', 'y2', 'y4'), ('p1', 'p2', 'p3'), ('t1', 't3', 't4'), ('c1', 'c2', 'c4')]
    for i, x in enumerate(range(29, 70, 6)):
        tulip(im, x, 80, 9 + (i * 5) % 4, sets[i % 5])
    P_bush(im, 48, 78.5, 21, 2.4, LEAF, 4, n=9, rmin=1.6, rmax=2.4)
    lay = layer(im)
    rect(lay, 25, 79, 47, 11, 'e2'); hl(lay, 25, 71, 79, 'e1'); hl(lay, 25, 71, 80, 'e1'); hl(lay, 25, 71, 84, 'e4'); hl(lay, 25, 71, 85, 'e3')
    hl(lay, 25, 71, 89, 'e4'); vl(lay, 71, 79, 89, 'e4'); vl(lay, 25, 79, 89, 'e1')
    for x in (30, 66):
        vl(lay, x, 81, 88, 'e4'); px(lay, x + 1, 82, 'i2'); px(lay, x + 1, 87, 'i2')
    rect(lay, 27, 90, 4, 1, 'e5'); rect(lay, 66, 90, 4, 1, 'e5')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return fin(im), CX


def planter_old():
    im = cv()
    lay = layer(im)
    for x in range(30, 67):                    # hög av vissna löv
        t = (x - 48) / 18.0
        top = 90 - int(round(6 * max(0, 1 - t * t)))
        for y in range(top, 91):
            px(lay, x, y, 'e3' if (x * 7 + y * 3) % 5 else 'e4')
        px(lay, x, top, 'e2')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    rnd = random.Random(6)
    for i in range(13):                        # torra strån
        x = 31 + i * 2.8 + rnd.uniform(-1, 1)
        hgt = rnd.uniform(6, 14)
        lean = rnd.uniform(-4, 4)
        c = rnd.choice(['y4', 'e2', 'g5', 'g4', 'y3'])
        P_stem(im, [(x, 87), (x + lean * 0.3, 87 - hgt * 0.6), (x + lean, 87 - hgt)], c, 1, 'inkwarm')
    # maskros och tistel
    P_blob(im, 40, 72, 2.4, 2.4, ['c1', 'c2', 'c3'], 'c5', 0)
    P_blob(im, 57, 74, 2.2, 2.2, ['v1', 'v2', 'v3'], 'inkwarm', 0)
    P_leaf(im, 44, 88, 36, 84, 2, 'g4', 'g5'); P_leaf(im, 52, 88, 61, 85, 2, 'g4', 'g5')
    # krukskärva
    lay = layer(im)
    for (x, y, c) in ((63, 88, 't3'), (64, 88, 't3'), (65, 89, 't4'), (63, 89, 't2'), (64, 89, 't3'), (66, 90, 't5'), (64, 90, 't4'), (65, 90, 't4'), (63, 90, 't3')):
        px(lay, x, y, c)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return fin(im), CX


def can():
    im = cv()
    G = ['g2', 'g3', 'g4', 'g5']
    lay = layer(im)          # pip och stril
    line(lay, 44, 86, 35, 78, 'g4', 2); line(lay, 44, 85, 36, 78, 'g3')
    outline(lay, 'ink'); im.alpha_composite(lay)
    lay = layer(im)
    ell(lay, 34.5, 76.5, 2.4, 2.8, 'y3'); px(lay, 34, 75, 'y1'); px(lay, 35, 77, 'y4'); px(lay, 33, 77, 'y4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)          # handtag
    for i in range(-80, 81, 4):
        t = math.radians(i)
        px(lay, int(round(56 + math.cos(t) * 5)), int(round(83 + math.sin(t) * 5)), 'g4')
    for i in range(180, 361, 4):
        t = math.radians(i)
        px(lay, int(round(49 + math.cos(t) * 5)), int(round(78 + math.sin(t) * 5)), 'g3')
    outline(lay, 'ink'); im.alpha_composite(lay)
    lay = layer(im)          # kropp
    cyl(lay, 43, 78, 13, 13, G)
    hl(lay, 43, 55, 78, 'g2'); hl(lay, 44, 54, 79, 'ink'); hl(lay, 43, 55, 82, 'c2'); hl(lay, 43, 55, 83, 'c3'); px(lay, 54, 82, 'c4'); px(lay, 55, 82, 'c4'); px(lay, 55, 83, 'c4')
    hl(lay, 43, 55, 90, 'g6')
    outline(lay, 'ink'); im.alpha_composite(lay)
    return im, 46


def lantern():
    fr = []
    for f in range(3):
        im = cv()
        hook_chain(im, CX, 20, 30)
        lay = layer(im)
        # tak
        for j, hw in enumerate((1, 3, 5, 6)):
            hl(lay, CX - hw, CX + hw, 31 + j, 'i3' if j < 3 else 'i4')
            px(lay, CX - hw, 31 + j, 'i2')
        # glas med ljus
        glass = ['y1', 'y2', 'y1'][f]
        rect(lay, CX - 5, 35, 11, 12, glass)
        for y in range(35, 47):
            px(lay, CX - 5, y, 'i4'); px(lay, CX + 5, y, 'i5'); px(lay, CX, y, 'i4')
        rect(lay, CX - 3, 40, 2, 5, 'c1') if False else None
        # ljus och låga
        vl(lay, CX - 3, 43, 46, 'c1'); vl(lay, CX - 2, 43, 46, 'c3')
        fl = [((-3, 42), (-3, 41), (-2, 42), (-3, 40)), ((-3, 42), (-2, 41), (-2, 42), (-2, 40)), ((-3, 42), (-3, 41), (-2, 42), (-3, 39), (-3, 40))][f]
        for (dx, dy) in fl:
            px(lay, CX + dx, dy, 't2' if dy < 41 else 'white')
        px(lay, CX + 3, 37, 'white'); px(lay, CX + 2, 38, 'c1')
        hl(lay, CX - 6, CX + 6, 47, 'i3'); hl(lay, CX - 4, CX + 4, 48, 'i4'); px(lay, CX, 49, 'i4'); px(lay, CX, 50, 'i3')
        outline(lay, 'i5')
        glowdot(lay, CX, 41, [10, 11.5, 9.5][f], 'y1', [100, 120, 90][f])
        im.alpha_composite(lay)
        fr.append(im)
    return fr, CX


def basket():
    fr = BG.hang_basket(seed=23, flowers=(('p3', 'v1'), ('v2', 'p1'), ('p3', 'v1'), ('p2', 'c1'), ('v2', 'p1')), as_frames=True)
    return 'raw', fr


def pots():
    im = cv()
    # stor kruka med pelargon
    P_pot(im, 38, BY, 15, 11, 12)
    P_bush(im, 38, 71, 9, 6.5, LEAF, 3, n=7, rmin=2.4, rmax=3.6)
    for (x, y) in ((33, 66), (40, 64), (44, 69), (36, 71)):
        P_blob(im, x, y, 2.3, 2.1, ['r1', 'r1', 'r2', 'r3'], 'inkwarm', 0)
        px(im, x - 1, y - 1, 't1')
    # mellankruka med rosmarin
    P_pot(im, 54, BY, 11, 8, 9, ['t2', 't3', 't4', 't5', 't6'])
    for i, dx in enumerate((-4, -2, 0, 2, 4)):
        P_stem(im, [(54 + dx * 0.5, 81), (54 + dx, 75 - (i % 2) * 3), (54 + dx * 1.3, 70 - (i * 3) % 4)], 'g4')
    for (x, y) in ((50, 71), (54, 68), (58, 72), (56, 70)):
        px(im, x, y, 'v1')
    # liten kruka med grodd
    P_pot(im, 66, BY, 8, 6, 6)
    BG.sprout(im, 66, 84, 4)
    return fin(im), 51


def flutter():
    fr = []
    pos = [(56, 60), (57, 58), (56, 57), (55, 59)]
    for f in range(4):
        im = cv()
        P_pot(im, CX, BY, 13, 9, 10)
        for i, (dx, hgt) in enumerate(((-5, 14), (-2, 19), (1, 16), (4, 20), (6, 13))):
            P_stem(im, [(CX + dx * 0.5, 80), (CX + dx, 80 - hgt * 0.6), (CX + dx * 1.2, 80 - hgt)], 'g4')
            P_flower(im, CX + dx * 1.2, 80 - hgt, 'c1', 'y3', big=True, oc='inkwarm')
        P_bush(im, CX, 78, 7, 3, LEAF, 2, n=4, rmin=1.8, rmax=2.6)
        fin(im)
        butterfly(im, pos[f][0], pos[f][1], f, 'b3', 'b5')
        fr.append(im)
    return fr, CX


def lights():
    fr = []
    cols = [('y1', 'y3'), ('t1', 'r1'), ('b1', 'b3'), ('p1', 'p2'), ('g1', 'g3')]
    for f in range(2):
        im = new(176, 22)
        pts = []
        for seg in range(2):
            x0 = 2 + seg * 86; x1 = x0 + 86
            for x in range(x0, x1 + 1):
                t = (x - x0) / 86.0
                y = 1 + 9 * (1 - (2 * t - 1) ** 2)
                pts.append((x, y))
        lay = layer(im)
        for (x, y) in pts:
            px(lay, x, int(round(y)), 'i4')
        outline(lay, 'i5') if False else None
        im.alpha_composite(lay)
        for i, (x, y) in enumerate(pts[7::11]):
            lit = (i % 2) == f
            hi, lo = cols[i % 5]
            lay = layer(im)
            yy = int(round(y)) + 1
            px(lay, x, yy, 'i3')
            for (dx, dy) in ((-1, 1), (0, 1), (1, 1), (-1, 2), (0, 2), (1, 2), (0, 3)):
                px(lay, x + dx, yy + dy, (hi if lit else lo))
            if lit:
                px(lay, x, yy + 1, 'white'); px(lay, x + 1, yy + 2, lo)
            else:
                px(lay, x - 1, yy + 1, hi)
            outline(lay, 'ink')
            if lit:
                glowdot(lay, x, yy + 2, 5, hi, 90)
            im.alpha_composite(lay)
        fr.append(im)
    return 'raw', fr


ITEMS = [
    dict(id='pane', fn=pane, before=pane_old, x=56, y=134, sv='Lagad glasruta', en='Mended pane'),
    dict(id='lemon', fn=lemon, x=54, y=176, sv='Citronträd', en='Lemon tree'),
    dict(id='bench', fn=bench, before=bench_old, x=95, y=174, sv='Bänk med kuddar', en='Cushioned bench'),
    dict(id='cat', fn=cat, x=132, y=209, fps=2, sv='Sovande katt', en='Sleeping cat'),
    dict(id='planter', fn=planter, before=planter_old, x=76, y=213, sv='Blomlåda', en='Flower box'),
    dict(id='orange', fn=orange, x=134, y=176, sv='Apelsinträd', en='Orange tree'),
    dict(id='can', fn=can, x=164, y=205, sv='Vattenkanna', en='Watering can'),
    dict(id='lantern', fn=lantern, hang=50, x=132, fps=5, sv='Lykta', en='Lantern'),
    dict(id='basket', fn=basket, hang=50, x=88, fps=3, sv='Ampel', en='Hanging basket'),
    dict(id='pots', fn=pots, x=192, y=212, sv='Krukor', en='Pots'),
    dict(id='flutter', fn=flutter, x=213, y=205, fps=5, sv='Fjärilsblomma', en='Butterfly flower'),
    dict(id='lights', fn=lights, hang=51, x=132, fps=2, sv='Ljusslinga', en='String lights'),
]
RARE_SLOTS = [[163, 88], [187, 88], [211, 88], [163, 124], [187, 124], [211, 124]]
PREFIX = 'or'
