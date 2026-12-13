# -*- coding: utf-8 -*-
"""Kaktushörnans saker."""
from parts import *

CX, BY = 48, 90
CG = ['g2', 'g3', 'g4', 'g5']
BLUEG = [mix('g1', 'b1', 0.4), mix('g2', 'b2', 0.4), mix('g4', 'b4', 0.35), mix('g5', 'b5', 0.35)]
ADOBE = ['t1', 't2', 't3', 't4', 't5']


def pane():
    return 'raw', glass_pane(20, 24, False)


def pane_old():
    return 'raw', glass_pane(20, 24, True)


def cact_limb(im, pts, r, spines=True, ramp=CG, oc=OC):
    """Kaktusstam längs en polylinje: rund, med åsar och taggar."""
    lay = layer(im)
    dense = []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = int(max(abs(c - a), abs(d - b))) + 1
        for i in range(n + 1):
            dense.append((a + (c - a) * i / float(n), b + (d - b) * i / float(n)))
    stroke(lay, dense, r, r, ramp[3])
    stroke(lay, [(x - 0.5, y - 0.3) for x, y in dense], r - 0.6, r - 0.6, ramp[2])
    stroke(lay, [(x - r * 0.38, y - 0.4) for x, y in dense], r * 0.5, r * 0.5, ramp[1])
    stroke(lay, [(x - r * 0.55, y - 0.5) for x, y in dense[1:-1]], 0.5, 0.5, ramp[0])
    if spines:
        for i, (x, y) in enumerate(dense):
            if i % 4 == 2:
                px(lay, int(round(x + r * 0.25)), int(round(y)), 'c1')
            if i % 4 == 0:
                px(lay, int(round(x - r * 0.1)), int(round(y)), ramp[3])
    outline(lay, oc); im.alpha_composite(lay)


def saguaro():
    im = cv(96, 120)
    by = 112
    cact_limb(im, [(36, 84), (36, 68)], 3.2)
    cact_limb(im, [(47, 86), (37, 86)], 3.0)
    cact_limb(im, [(61, 76), (61, 58)], 3.2)
    cact_limb(im, [(49, 78), (60, 78)], 3.0)
    cact_limb(im, [(48, 100), (48, 52)], 5.4)
    P_pot(im, 48, by, 23, 16, 14, TERRA)
    hl(im, 40, 56, by - 8, 't1'); hl(im, 41, 56, by - 7, 't5')
    # blommor
    for (x, y) in ((48, 46), (61, 53)):
        lay = layer(im)
        for (dx, dy, c) in ((0, -1, 'p1'), (-1, 0, 'p2'), (0, 0, 'y2'), (1, 0, 'p2'), (-2, 0, 'p1'), (2, 0, 'p3'), (0, 1, 'p3'), (-1, -1, 'c1'), (1, -1, 'p2')):
            px(lay, x + dx, y + dy, c)
        outline(lay, 'p4'); im.alpha_composite(lay)
    return fin(im), 48


def table(old=False):
    im = cv()
    W_ = ['e1', 'e2', 'e3', 'e4']
    if not old:
        lay = layer(im)
        for x in (26, 67):
            cyl(lay, x, 66, 4, 25, W_[1:] + ['e5'])
        rect(lay, 30, 80, 37, 2, 'e3'); hl(lay, 30, 66, 80, 'e2')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        lay = layer(im)
        rect(lay, 23, 62, 51, 4, 'e2'); hl(lay, 23, 73, 62, 'e1'); hl(lay, 23, 73, 65, 'e4')
        for x in (39, 56):
            px(lay, x, 63, 'e3'); px(lay, x, 64, 'e3')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # echeveria
        P_pot(im, 33, 61, 10, 8, 6, ['c1', 'c2', 'c3', 'c4'], rim=2)
        for (tx, ty) in ((-5, -1), (5, -1), (-4, -4), (4, -4), (-2, -6), (2, -6), (0, -7)):
            P_leaf(im, 33, 55, 33 + tx, 55 + ty, 1.5, BLUEG[0] if ty < -3 else BLUEG[1], BLUEG[2])
        px(im, 33, 52, 'p1')
        # månkaktus
        P_pot(im, 48, 61, 9, 7, 6, TERRA, rim=2)
        cact_limb(im, [(48, 54), (48, 51)], 2.2, False)
        P_blob(im, 48, 46.5, 3.6, 3.2, ['t1', 'r1', 'r2', 'r3'], 'inkwarm', 0.3)
        px(im, 46, 45, 'c1')
        # aloe
        P_pot(im, 63, 61, 11, 8, 7, ['b2', 'b3', 'b4', 'b5'], rim=2, oc='inkblue')
        for (tx, ty) in ((-7, -6), (7, -7), (-4, -11), (4, -12), (0, -13)):
            frond(im, [(63, 55), (63 + tx * 0.5, 55 + ty * 0.6), (63 + tx, 55 + ty)], 1.5, 0.3, 'g2', 'g4', steps=10)
        return fin(im), 48
    lay = layer(im)          # vänster ben står, höger har gått av
    cyl(lay, 26, 70, 4, 21, W_[1:] + ['e5'])
    line(lay, 58, 88, 74, 90, 'e3', 3)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    for x in range(23, 74):
        y = 66 + int(round((x - 23) * 0.42))
        for k, c in enumerate(('e1', 'e2', 'e2', 'e4')):
            px(lay, x, y + k, c)
    for (x, y) in ((49, 77), (50, 79), (49, 80)):
        px(lay, x, y, 'inkwarm')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    # krukskärvor och utspilld jord
    lay = layer(im)
    for x in range(34, 54):
        t = (x - 44) / 10.0
        if abs(t) < 1:
            for y in range(90 - int(round(3 * (1 - t * t))), 91):
                px(lay, x, y, 'e4' if (x + y) % 3 else 'e5')
    for (x, y, c) in ((37, 87, 't2'), (38, 87, 't3'), (38, 88, 't4'), (39, 88, 't3'), (47, 86, 't2'), (48, 86, 't3'), (48, 87, 't4'), (49, 87, 't4'), (47, 87, 't3'), (52, 89, 't3'), (53, 89, 't4')):
        px(lay, x, y, c)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    P_leaf(im, 44, 86, 41, 81, 1.3, 'g3', 'g5')
    return fin(im), 48


def table_old():
    return table(True)


def barrel():
    im = cv()
    P_pot(im, CX, BY, 14, 11, 7, TERRA, rim=2)
    lay = layer(im)
    ball(lay, CX, 77, 8.6, 7.6, CG, dith=0.4)
    for k in (-2, -1, 0, 1, 2):
        for y in range(70, 85):
            ny = (y - 77) / 7.6
            x = CX + k * 3.4 * math.sqrt(max(0, 1 - ny * ny))
            if abs(ny) < 0.96:
                px(lay, int(round(x)), y, 'g5' if (y % 3) else 'y1')
    outline(lay, OC); im.alpha_composite(lay)
    for (x, y) in ((45, 70), (49, 69), (52, 71)):
        P_flower(im, x, y, 'y2', 'y4', oc='inkwarm')
    return fin(im), CX


def box():
    im = cv()
    # små kaktusar på rad
    cact_limb(im, [(31, 80), (31, 70)], 2.6)
    cact_limb(im, [(34, 75), (36, 75), (36, 72)], 1.3, False)
    P_blob(im, 40, 76.5, 4.2, 3.8, CG, OC, 0.4)
    for (x, y) in ((38, 75), (41, 77), (42, 74)):
        px(im, x, y, 'c1')
    P_flower(im, 40, 72, 'p2', 'y1', oc='p4')
    P_blob(im, 49, 75, 2.6, 4.2, CG, OC, 0.3); P_blob(im, 46, 69, 2.2, 3, CG, OC, 0.3); P_blob(im, 52, 68.5, 2.2, 3.2, CG, OC, 0.3)
    for (x, y) in ((46, 67), (52, 66)):
        px(im, x, y, 'r1')
    cact_limb(im, [(59, 80), (59, 66)], 2.0)
    P_flower(im, 59, 63, 'c1', 'y2', oc='inkwarm')
    P_blob(im, 66.5, 77, 3.6, 3.2, BLUEG, OC, 0.3)
    px(im, 65, 76, 'c1'); px(im, 68, 77, 'c1'); px(im, 66, 74, 'y2')
    lay = layer(im)
    rect(lay, 25, 80, 47, 10, 't2'); hl(lay, 25, 71, 80, 't1'); hl(lay, 25, 71, 81, 't1'); hl(lay, 25, 71, 82, 't4')
    hl(lay, 25, 71, 89, 't4'); vl(lay, 71, 80, 89, 't4')
    for x in range(29, 70, 6):            # enkelt mönster: romber
        px(lay, x, 85, 'c2'); px(lay, x - 1, 86, 'c2'); px(lay, x + 1, 86, 'c2'); px(lay, x, 87, 'c2'); px(lay, x, 86, 't4')
    hl(lay, 27, 69, 80, 'c3') if False else None
    rect(lay, 27, 90, 4, 1, 't5'); rect(lay, 66, 90, 4, 1, 't5')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    for x in range(27, 70, 2):
        px(im, x, 79, 'e1' if x % 4 else 'c3')
    return fin(im), CX


def box_old():
    im = weeds(seed=31, w=40, hmax=10, cols=('y4', 'e2', 'e3', 'y3', 'e2'), heads=False)
    # ökenlöpare (torr buskboll)
    lay = layer(im)
    rnd = random.Random(2)
    cx, cy, r = 54, 77, 9
    for i in range(46):
        a0 = rnd.uniform(0, math.tau); rr = rnd.uniform(0.8, r)
        ex = rnd.uniform(0.6, 1.0)
        for k in range(0, 70, 4):
            t = a0 + math.radians(k)
            x = cx + math.cos(t) * rr; y = cy + math.sin(t) * rr * ex
            if math.hypot(x - cx, y - cy) <= r:
                px(lay, int(round(x)), int(round(y)), rnd.choice(['e2', 'y4', 'e3', 'e1']))
    for a in range(0, 360, 5):
        t = math.radians(a)
        if (a // 5) % 4:
            px(lay, int(round(cx + math.cos(t) * r)), int(round(cy + math.sin(t) * r)), 'e3')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return im, CX


def lizard():
    fr = []
    LZ = ['g1', 'g2', 'g4', 'g5']
    for f in range(4):
        im = cv()
        P_blob(im, 48, 87, 14, 3.6, ['s1', 's2', 's3', 's4'], 'i5', 0.5)
        px(im, 38, 85, 'c1'); px(im, 39, 85, 'c1')
        up = 1 if f in (1, 2) else 0
        tail = [(58, 84), (64, 86), (66, 82 - (1 if f == 3 else 0))]
        lay = layer(im)
        # svans, kropp, huvud
        stroke(lay, bez(tail, 12), 1.3, 0.4, LZ[2])
        stroke(lay, bez([(42, 82 - up), (50, 85), (58, 84)], 14), 2.1, 1.6, LZ[2])
        stroke(lay, bez([(42, 81.4 - up), (50, 84.2), (58, 83.4)], 14), 1.2, 0.8, LZ[1])
        ell(lay, 39.5, 81 - up, 2.6, 1.9, LZ[2]); ell(lay, 39, 80.6 - up, 1.8, 1.1, LZ[1]); px(lay, 37, 81 - up, LZ[1])
        # ben
        for (x, y) in ((45, 86), (44, 87), (55, 86), (56, 87), (46, 81), (54, 82)):
            px(lay, x, y, LZ[2])
        for x in (47, 50, 53):
            px(lay, x, 83, LZ[3])
        outline(lay, OC)
        if f == 3:
            hl(lay, 39, 40, 80, OC)
        else:
            px(lay, 40, 80 - up, 'ink'); px(lay, 39, 80 - up, 'y2')
        if f == 2:
            px(lay, 35, 81 - up, 'r1'); px(lay, 34, 82 - up, 'r1')
        im.alpha_composite(lay)
        fr.append(fin(im))
    return fr, CX


def opuntia():
    im = cv()
    P_pot(im, CX, BY, 14, 11, 8, TERRA, rim=2)
    pads = [(48, 76, 5, 6.5), (41, 65, 4.4, 5.6), (55, 64, 4.4, 5.8), (51, 54, 3.4, 4.4), (38, 56, 3, 3.8)]
    for i, (x, y, rx, ry) in enumerate(pads):
        P_blob(im, x, y, rx, ry, CG, OC, 0.4)
        for (dx, dy) in ((-1, -2), (2, 0), (-2, 2), (1, 3), (0, -4)):
            if abs(dx) < rx - 1 and abs(dy) < ry - 1:
                px(im, x + dx, y + dy, 'c1')
    for (x, y) in ((40, 59), (57, 58), (52, 49), (44, 60)):
        lay = layer(im)
        px(lay, x, y, 'r1'); px(lay, x, y - 1, 'r1'); px(lay, x + 1, y, 'r2'); px(lay, x + 1, y - 1, 't1')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return fin(im), CX


GNOME = [
    "......RR......",
    ".....RRr......",
    ".....Rrr......",
    "....RRrr......",
    "....RRrrr.....",
    "...RRRrrr.....",
    "...tRRrrrd....",
    "..tRRRrrrd....",
    "..RRRRrrrdd...",
    ".RRRRRrrrrdd..",
    "..kKKkkkkk....",
    "..kxkNNkxk....",
    ".WWkNNNnkWW...",
    ".WWWWnnWWWw...",
    "BWWWWWWWWWwB..",
    "BBWWWWWWWwwBB.",
    "BBbWWWWWwwbBB.",
    "kBbbWWWwwbbBk.",
    ".BbbyYyybbbB..",
    ".BbbbbbbbbbB..",
    "..BbbbbbbbB...",
    "..EEf..EEf....",
    ".EEEf.EEEf....",
    ".EEff.EEff....",
]


def gnome():
    im = cv()
    lay = layer(im)
    grid(lay, 41, 67, GNOME, {'R': 'r1', 'r': 'r2', 'd': 'r3', 't': 't1', 'k': 'k2', 'K': 'k1', 'x': 'ink', 'N': 't2', 'n': 't3', 'W': 'c1', 'w': 'c3',
                              'B': 'b4', 'b': 'b5', 'y': 'y3', 'Y': 'y1', 'E': 'e4', 'f': 'e5'})
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return im, 47


def pinwheel():
    fr = []
    cols = [('y1', 'y3'), ('t1', 't3'), ('b2', 'b4'), ('p1', 'p3')]
    for f in range(4):
        im = cv()
        P_stem(im, [(48, 62), (48, 84)], 'e2', 1, 'inkwarm')
        P_pot(im, CX, BY, 10, 8, 6, ADOBE, rim=2)
        hl(im, 45, 51, 85, 'e1')
        c0x, c0y = 48, 60
        for b in range(4):
            a = math.radians(b * 90 + f * 22.5 - 90)
            a2 = a + math.radians(62)
            tip = (c0x + math.cos(a) * 7.5, c0y + math.sin(a) * 7.5)
            side = (c0x + math.cos(a2) * 5.5, c0y + math.sin(a2) * 5.5)
            lay = layer(im)
            poly(lay, [(c0x, c0y), tip, side], cols[b][1])
            mid = ((tip[0] + c0x) / 2.0, (tip[1] + c0y) / 2.0)
            line(lay, c0x, c0y, tip[0], tip[1], cols[b][0])
            outline(lay, 'inkwarm'); im.alpha_composite(lay)
        lay = layer(im)
        px(lay, c0x, c0y, 'c1')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        fr.append(im)
    return fr, CX


def agave():
    im = cv()
    P_pot(im, CX, BY, 15, 12, 7, ['c1', 'c2', 'c3', 'c4', 'c5'], rim=2)
    for (tx, ty) in ((-12, -5), (12, -6), (-10, -12), (10, -13), (-5, -17), (5, -18), (0, -20)):
        frond(im, [(CX, 84), (CX + tx * 0.55, 84 + ty * 0.5), (CX + tx, 84 + ty)], 2.1, 0.3, BLUEG[1], BLUEG[3], steps=12)
        px(im, int(CX + tx), int(84 + ty), 'y4')
    hl(im, 43, 53, 88, 't3')
    return fin(im), CX


def lamp():
    fr = []
    rows = [1.5, 2.5, 4, 5.5, 6.5, 7, 7, 6.5, 5.5, 4.5, 3.5, 2.5, 1.5]
    for f in range(3):
        im = cv()
        hook_chain(im, CX, 20, 29)
        lay = layer(im)
        hl(lay, CX - 2, CX + 2, 30, 'y3'); hl(lay, CX - 3, CX + 3, 31, 'y4'); px(lay, CX - 2, 30, 'y1')
        for j, hw in enumerate(rows):
            xa = int(round(CX - hw)); xb = int(round(CX + hw))
            for x in range(xa, xb + 1):
                u = (x - xa) / float(max(1, xb - xa))
                c = 'y2' if u < 0.25 else ('y3' if u < 0.65 else 'y4')
                # genombrutet mönster som lyser
                if 1 <= j <= 10 and xa < x < xb and ((x + j * 2) % 4 == 0 or ((x - j) % 4 == 0 and j % 2 == 0)):
                    c = ['y1', 'white', 'y1'][f] if (x + j + f) % 3 else 'c1'
                px(lay, x, 32 + j, c)
        hl(lay, CX - 1, CX + 1, 45, 'y4'); px(lay, CX, 46, 'y5'); px(lay, CX, 47, 'p3'); px(lay, CX, 48, 'p3'); px(lay, CX - 1, 49, 'p2'); px(lay, CX, 49, 'p3'); px(lay, CX + 1, 49, 'p4')
        outline(lay, 'inkwarm')
        glowdot(lay, CX, 38, [11, 12.5, 10.5][f], 'y1', [95, 115, 85][f])
        im.alpha_composite(lay)
        fr.append(im)
    return fr, CX


def shelfpots():
    im = cv()
    # hög euforbia
    P_pot(im, 34, BY, 10, 8, 7, ['c1', 'c2', 'c3', 'c4'], rim=2)
    cact_limb(im, [(34, 82), (34, 66)], 2.0)
    cact_limb(im, [(31, 82), (30, 74)], 1.4, False); cact_limb(im, [(38, 82), (38, 71)], 1.5, False)
    # rund kaktus med blomkrans
    P_pot(im, 50, BY, 11, 9, 6, TERRA, rim=2)
    P_blob(im, 50, 79.5, 5.4, 5, CG, OC, 0.4)
    for (x, y) in ((48, 79), (52, 81), (50, 82), (53, 78)):
        px(im, x, y, 'c1')
    for (x, y) in ((46, 76), (50, 74), (54, 76)):
        P_flower(im, x, y, 'p2', 'y1', oc='p4')
    # randig haworthia
    P_pot(im, 65, BY, 10, 8, 6, ['b2', 'b3', 'b4', 'b5'], rim=2, oc='inkblue')
    for (tx, ty) in ((-6, -3), (6, -4), (-4, -8), (4, -9), (0, -10)):
        frond(im, [(65, 85), (65 + tx * 0.5, 85 + ty * 0.6), (65 + tx, 85 + ty)], 1.5, 0.3, 'g3', 'g5', steps=8)
    for (x, y) in ((62, 82), (68, 81), (64, 79), (66, 78), (65, 81)):
        px(im, x, y, 'c1')
    return fin(im), 50


ITEMS = [
    dict(id='pane', fn=pane, before=pane_old, x=76, y=106, sv='Lagad glasruta', en='Mended pane'),
    dict(id='saguaro', fn=saguaro, x=140, y=180, sv='Stor saguaro', en='Giant saguaro'),
    dict(id='table', fn=table, before=table_old, x=200, y=182, sv='Bord med suckulenter', en='Succulent table'),
    dict(id='barrel', fn=barrel, x=82, y=134, sv='Svärmorskudde', en='Golden barrel'),
    dict(id='box', fn=box, before=box_old, x=80, y=213, sv='Kaktuslåda', en='Cactus planter'),
    dict(id='lizard', fn=lizard, x=188, y=212, fps=2, sv='Ödla på en sten', en='Lizard on a rock'),
    dict(id='opuntia', fn=opuntia, x=55, y=116, sv='Fikonkaktus', en='Prickly pear'),
    dict(id='gnome', fn=gnome, x=128, y=210, sv='Trädgårdstomte', en='Garden gnome'),
    dict(id='pinwheel', fn=pinwheel, x=160, y=204, fps=8, sv='Vindsnurra', en='Pinwheel'),
    dict(id='agave', fn=agave, x=104, y=152, sv='Agave', en='Agave'),
    dict(id='lamp', fn=lamp, hang=50, x=132, fps=5, sv='Marockansk lykta', en='Moroccan lantern'),
    dict(id='shelfpots', fn=shelfpots, x=198, y=112, sv='Små kaktusar', en='Little cacti'),
]
PREFIX = 'ca'
