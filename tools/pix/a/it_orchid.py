# -*- coding: utf-8 -*-
"""Orkidéloftets saker."""
from parts import *

CX, BY = 48, 90


def orchid_bloom(im, x, y, cset, oc='p4', small=False):
    """Orkidéblomma sedd framifrån: fem kronblad och en läpp. cset = (ljus, mellan, mörk, läpp)."""
    lay = layer(im)
    L, M, D, lip = cset
    if small:
        pts = ((0, -1, L), (-1, 0, M), (1, 0, D), (0, 0, lip), (0, 1, M))
    else:
        pts = ((0, -2, L), (-1, -1, L), (0, -1, M), (1, -1, M), (-2, 0, L), (-1, 0, M), (0, 0, lip), (1, 0, M), (2, 0, D), (-1, 1, M), (0, 1, lip), (1, 1, D), (-2, 1, M), (2, 1, D), (0, 2, D))
    for (dx, dy, c) in pts:
        px(lay, int(x) + dx, int(y) + dy, c)
    outline(lay, oc); im.alpha_composite(lay)


PINK = ('p1', 'p2', 'p3', 'y2')
WHITE = ('white', 'c1', 'c3', 'y3')
VIOLET = ('v1', 'v2', 'v3', 'y1')
YELLOW = ('y1', 'y2', 'y4', 'r1')


def orchid_plant(im, cx, by, hgt, cset, potramp, lean=1, n=5, pw=11, ph=8, oc='p4'):
    """Kruka + breda blad + bågböjd stängel med stödpinne och blommor."""
    P_stem(im, [(cx - lean, by - ph), (cx - lean, by - hgt + 3)], 'e2', 1, 'inkwarm')       # stödpinne
    P_pot(im, cx, by, pw, pw - 3, ph, potramp, rim=2, oc='inkwarm')
    for (tx, ty, s) in ((-pw * 0.9, -ph - 1, 1), (pw * 0.9, -ph - 2, -1), (-pw * 0.5, -ph - 5, 1), (pw * 0.55, -ph - 5, -1)):
        frond(im, [(cx, by - ph + 1), (cx + tx * 0.6, by + ty - 3), (cx + tx, by + ty + 2)], 1.9, 0.6, 'g4', 'g6', steps=12)
    b = P_stem(im, [(cx - lean, by - ph), (cx - lean * 2, by - hgt - 3), (cx + lean * (hgt * 0.42), by - hgt + 4)], 'g4')
    idx = [int(len(b) * (0.42 + 0.58 * i / float(n - 1))) - 1 for i in range(n)] if n > 1 else [len(b) - 1]
    for k, i in enumerate(idx):
        x, y = b[max(0, min(len(b) - 1, i))]
        orchid_bloom(im, x + (0 if k % 2 else lean), y + (2 if k % 2 == 0 else -1), cset, oc, small=False)
    return b


def shelf_canvas():
    return new(80, 50)


def shelf():
    im = shelf_canvas()
    # konsoler och hyllplan
    lay = layer(im)
    for x in (6, 70):
        for k in range(6):
            w = (6 - k) // 2 + 1
            hl(lay, x if x < 40 else x - w + 2, (x + w - 1) if x < 40 else x + 1, 25 + k, 'e4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    rect(lay, 2, 22, 76, 3, 'e2'); hl(lay, 2, 77, 22, 'e1'); hl(lay, 2, 77, 24, 'e4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    orchid_plant(im, 16, 21, 18, PINK, ['c1', 'c2', 'c3', 'c4'], 1, 3, 9, 6)
    orchid_plant(im, 40, 21, 19, YELLOW, ['b2', 'b3', 'b4', 'b5'], -1, 3, 9, 6, 'inkwarm')
    orchid_plant(im, 63, 21, 17, VIOLET, TERRA, 1, 3, 9, 6, 'v3')
    return 'raw', fin(im)


def shelf_old():
    im = shelf_canvas()
    lay = layer(im)          # kvarsittande konsol + stump
    for k in range(6):
        w = (6 - k) // 2 + 1
        hl(lay, 6, 6 + w - 1, 25 + k, 'e4')
        hl(lay, 70 - w + 2, 71, 25 + k, 'e4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)          # knäckt hyllplan: vänster del hänger snett, höger stump sitter kvar
    for x in range(2, 44):
        y = 22 + int(round((x - 2) * 0.52))
        for k, c in enumerate(('e2', 'e3', 'e5')):
            px(lay, x, y + k, c)
    for x in range(60, 78):
        for k, c in enumerate(('e2', 'e3', 'e5')):
            px(lay, x, 22 + k, c)
    for (x, y) in ((59, 22), (58, 23), (59, 24), (44, 44), (45, 45), (43, 46)):
        px(lay, x, y, 'e3')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    # spindelväv i hörnet under stumpen
    for (x1, y1) in ((60, 34), (66, 40), (74, 38)):
        line(im, 76, 26, x1, y1, 'c1')
    for r in (5, 9, 13):
        for a in range(100, 175, 6):
            t = math.radians(a)
            px(im, int(round(76 + math.cos(t) * r)), int(round(26 + math.sin(t) * r * 0.9)), 'c2')
    # tom, vält kruka
    lay = layer(im)
    for j, (xa, xb) in enumerate(((48, 55), (47, 56), (47, 56), (48, 55), (49, 54))):
        for x in range(xa, xb + 1):
            px(lay, x, 45 + j, 't2' if j < 2 else ('t3' if x < 53 else 't4'))
    px(lay, 47, 46, 'e5'); px(lay, 47, 47, 'e5'); px(lay, 48, 47, 'e5')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return 'raw', im


def web_basket():
    fr = BG.hang_basket(seed=41, flowers=(('p2', 'y1'), ('p1', 'p3'), ('p2', 'y1'), ('c1', 'y2'), ('p3', 'p1')), as_frames=True)
    return 'raw', fr


def web_old():
    im = new(34, 40)
    c = 'c1'
    for (x1, y1) in ((2, 6), (6, 18), (13, 26), (20, 27), (28, 18), (32, 6)):
        line(im, 17, 0, x1, y1, c)
    for r in (7, 13, 19, 25):
        prev = None
        for a in range(8, 173, 5):
            t = math.radians(a)
            rr = r * (1 - 0.12 * abs(math.sin(t * 3)))
            x = int(round(17 + math.cos(t) * rr * 0.62)); y = int(round(math.sin(t) * rr))
            if y <= 27 and (a // 5) % 4:
                px(im, x, y, 'c2' if r % 2 else c)
    hl(im, 0, 33, 0, 'c2')
    # spindel i en tråd
    vl(im, 17, 26, 33, 'c2')
    lay = layer(im)
    ell(lay, 17, 36, 2.2, 2.2, 'i4'); px(lay, 16, 35, 'i2')
    outline(lay, 'i5')
    for (dx, dy) in ((-3, -2), (3, -2), (-4, 0), (4, 0), (-3, 2), (3, 2)):
        px(lay, 17 + dx, 36 + dy, 'i5')
    im.alpha_composite(lay)
    return 'raw', im


def rug():
    im = new(96, 26)
    lay = layer(im)
    cx, cy = 47.5, 12.5
    for y in range(26):
        for x in range(96):
            d = ((x - cx) / 44.0) ** 2 + ((y - cy) / 11.5) ** 2
            if d <= 1.0:
                if d > 0.86:
                    c = 'p4'
                elif d > 0.72:
                    c = 'c2' if (int(math.degrees(math.atan2((y - cy) * 3.8, x - cx)) + 360) // 12) % 2 else 'p2'
                elif d > 0.6:
                    c = 'v2'
                elif d > 0.3:
                    c = 'p2' if bay(x, y) > 0.3 or d > 0.5 else 'p1'
                elif d > 0.22:
                    c = 'c2'
                else:
                    c = 'v1' if d > 0.08 else 'p3'
                px(lay, x, y, c)
    # ljus från vänster: en ljusare kant uppe till vänster
    for y in range(26):
        for x in range(48):
            d = ((x - cx) / 44.0) ** 2 + ((y - cy) / 11.5) ** 2
            if 0.3 < d <= 0.5 and y < 12 and (x + y) % 2 == 0:
                px(lay, x, y, 'p1')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return 'raw', im


def rug_old():
    im = new(96, 26)
    lay = layer(im)
    # hål i golvet med avbrutna brädor
    for y in range(4, 22):
        for x in range(18, 80):
            d = ((x - 48) / 30.0) ** 2 + ((y - 13) / 8.0) ** 2 + 0.12 * math.sin(x * 0.9) * math.sin(y * 1.3)
            if d <= 1.0:
                px(lay, x, y, 'e6' if d > 0.45 or y < 9 else 'ink2')
    im.alpha_composite(lay)
    for (x, top, hgt, c) in ((24, 4, 5, 'e2'), (33, 3, 7, 'e3'), (41, 4, 4, 'e2'), (52, 3, 6, 'e3'), (60, 4, 5, 'e2'), (69, 5, 4, 'e3')):   # sönderbrutna brädändar uppifrån
        lay = layer(im)
        for j in range(hgt):
            w = 5 - (j * 4) // hgt
            hl(lay, x, x + w, top + j, c); px(lay, x, top + j, 'e1')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)          # lös bräda tvärs över
    for i in range(46):
        y = 19 - int(round(i * 0.2))
        for k, c in enumerate(('e1', 'e2', 'e2', 'e4')):
            px(lay, 30 + i, y + k, c)
    px(lay, 33, 20, 'i4'); px(lay, 72, 12, 'i4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    for (x, y) in ((16, 20), (17, 21), (82, 8), (84, 16), (12, 12)):   # stickor
        px(im, x, y, 'e4'); px(im, x + 1, y, 'e2')
    return 'raw', im


def pink():
    im = cv()
    orchid_plant(im, CX, BY, 36, PINK, ['c1', 'c2', 'c3', 'c4'], 1, 6, 13, 10)
    hl(im, CX - 5, CX + 5, BY - 5, 'p2'); hl(im, CX - 5, CX + 4, BY - 4, 'p3')
    return fin(im), CX


def cage():
    im = cv(96, 120)
    by = 112
    lay = layer(im)          # stativ
    vl(lay, CX, 70, by - 3, 'i3'); vl(lay, CX + 1, 70, by - 3, 'i4')
    for s in (-1, 1):
        line(lay, CX + (0 if s < 0 else 1), by - 6, CX + s * 8, by, 'i3' if s < 0 else 'i4')
    px(lay, CX, by, 'i3'); px(lay, CX + 1, by, 'i4'); px(lay, CX, by - 1, 'i3'); px(lay, CX + 1, by - 1, 'i4')
    ell(lay, CX + 0.5, 86, 1.8, 1.8, 'i2')
    outline(lay, 'i5'); im.alpha_composite(lay)
    lay = layer(im)          # bur i mässing
    top, bot = 40, 68
    for x in range(CX - 10, CX + 12):
        px(lay, x, bot, 'y3'); px(lay, x, bot + 1, 'y4'); px(lay, x, bot + 2, 'y5') if abs(x - CX - 0.5) < 9 else None
    for i, bx in enumerate(range(CX - 10, CX + 12, 3)):
        nx = (bx - (CX + 0.5)) / 10.5
        ytop = top + int(round(12 * (1 - math.sqrt(max(0, 1 - nx * nx)))))
        vl(lay, bx, ytop, bot - 1, 'y2' if nx < -0.2 else ('y3' if nx < 0.5 else 'y4'))
    for a in range(0, 181, 3):
        t = math.radians(a)
        px(lay, int(round(CX + 0.5 - math.cos(t) * 10.5)), int(round(top + 12 - math.sin(t) * 12)), 'y3')
    hl(lay, CX - 10, CX + 11, 54, 'y3')
    ell(lay, CX + 0.5, top - 2.5, 2, 2, 'y3'); px(lay, CX, top - 3, 'y1'); lay.putpixel((CX, top - 2), CLEAR)
    hl(lay, CX - 5, CX + 6, 62, 'e3')       # pinne
    # öppen dörr som står utåt
    for (x, y0, y1) in ((CX + 12, 56, 66), (CX + 15, 57, 67), (CX + 18, 58, 68)):
        vl(lay, x, y0, y1, 'y3')
    line(lay, CX + 12, 56, CX + 18, 58, 'y2'); line(lay, CX + 12, 66, CX + 18, 68, 'y4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    # en fjäder på burens botten
    px(im, CX - 3, 67, 'b2'); px(im, CX - 2, 66, 'b3'); px(im, CX - 1, 66, 'b2')
    return im, CX


def ladder():
    im = cv(96, 120)
    by = 112
    lay = layer(im)          # bakre ben
    line(lay, 52, 62, 62, by, 'e4', 2)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    for (x0, x1) in ((44, 36), (53, 56)):
        line(lay, x0, 60, x1, by, 'e2', 2)
        line(lay, x0 + 1, 60, x1 + 1, by, 'e3')
    for i, y in enumerate((70, 81, 92, 103)):
        t = (y - 60) / float(by - 60)
        xa = 44 + (36 - 44) * t; xb = 54 + (57 - 54) * t
        rect(lay, int(xa) + 1, y, int(xb - xa), 3, 'e2'); hl(lay, int(xa) + 1, int(xb), y, 'e1'); hl(lay, int(xa) + 1, int(xb), y + 2, 'e4')
    rect(lay, 42, 58, 15, 3, 'e2'); hl(lay, 42, 56, 58, 'e1'); hl(lay, 42, 56, 60, 'e4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    # liten kruka på översta steget
    P_pot(im, 49, 57, 9, 7, 6, TERRA, rim=2)
    P_bush(im, 49, 49, 4.5, 3, LEAF, 4, n=3, rmin=1.8, rmax=2.4)
    P_flower(im, 47, 47, 'p2', 'y1'); P_flower(im, 52, 49, 'p1', 'y2')
    return fin(im), 48


def chime():
    im = cv()
    hook_chain(im, CX, 20, 26)
    lay = layer(im)
    hl(lay, CX - 6, CX + 6, 27, 'e2'); hl(lay, CX - 6, CX + 6, 28, 'e4'); hl(lay, CX - 5, CX + 5, 26, 'e1')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    for (dx, ln) in ((-5, 12), (-3, 16), (3, 14), (5, 10)):
        px(im, CX + dx, 29, 'c4'); px(im, CX + dx, 30, 'c4')
        lay = layer(im)
        vl(lay, CX + dx, 31, 31 + ln, 'i1' if dx < 0 else 'i2'); px(lay, CX + dx, 31, 'white')
        outline(lay, 'i4'); im.alpha_composite(lay)
    vl(im, CX, 29, 44, 'c4')
    lay = layer(im)
    ell(lay, CX, 40, 1.6, 1.6, 'e3')
    for (dx, dy, c) in ((0, 45, 'p2'), (-1, 46, 'p1'), (0, 46, 'p2'), (1, 46, 'p3'), (-1, 47, 'p2'), (0, 47, 'p2'), (1, 47, 'p3'), (0, 48, 'p3'), (-2, 47, 'p1'), (2, 47, 'p3'), (0, 49, 'p4')):
        px(lay, CX + dx, dy, c)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return sway(im, 20, 1.8), CX


def violet():
    im = cv()
    for x in (CX - 5, CX + 5):
        lay = layer(im); line(lay, CX, 20, x, 38, 'i3'); outline(lay, 'i5'); im.alpha_composite(lay)
    # luftrötter
    for (dx, ln, bend) in ((-4, 16, -2), (-1, 20, 1), (2, 14, 2), (5, 18, -1)):
        P_stem(im, [(CX + dx, 44), (CX + dx + bend, 44 + ln * 0.5), (CX + dx - bend * 0.5, 44 + ln)], 'c4', 1, 'c5')
    # blad i solfjäder
    for (tx, ty) in ((-12, 36), (12, 35), (-9, 30), (9, 29), (-4, 27), (4, 26)):
        frond(im, [(CX, 40), (CX + tx * 0.6, ty), (CX + tx, ty + 3)], 1.5, 0.5, 'g3', 'g5', steps=12)
    # blomstängel
    b = P_stem(im, [(CX, 38), (CX + 1, 26), (CX + 9, 22)], 'g4')
    for i in (10, 14, 18, 20):
        x, y = b[i]
        orchid_bloom(im, x + (1 if i % 4 else -1), y - 1, VIOLET, 'v3')
    # spjälkorg
    lay = layer(im)
    for j in range(6):
        hl(lay, CX - 6 + (j // 4), CX + 6 - (j // 4), 39 + j, 'e2' if j % 2 == 0 else 'e4')
    vl(lay, CX - 6, 39, 43, 'e1'); vl(lay, CX + 6, 39, 43, 'e4'); vl(lay, CX, 39, 44, 'e3')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return fin(im), CX


def seedbox():
    im = cv()
    packs = [('g4', 'r1'), ('t3', 'y3'), ('y3', 'p2'), ('p3', 'c1'), ('b4', 'y2')]
    for i, (band, pic) in enumerate(packs):
        BG.seed_packet(im, 37 + i * 4 + (1 if i > 2 else 0), 77 - (i % 2), band, pic, 1 if i < 4 else 0)
    lay = layer(im)
    rect(lay, 35, 84, 27, 7, 'e2'); hl(lay, 35, 61, 84, 'e1'); hl(lay, 35, 61, 90, 'e4'); vl(lay, 61, 84, 90, 'e4')
    rect(lay, 44, 86, 9, 3, 'c2'); hl(lay, 45, 51, 87, 'c4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return im, 48


def white():
    fr = []
    pos = [(60, 66), (61, 64), (60, 63), (59, 65)]
    for f in range(4):
        im = cv()
        orchid_plant(im, CX, BY, 24, WHITE, ['b2', 'b3', 'b4', 'b5'], 1, 3, 10, 7, 'c5')
        fin(im)
        butterfly(im, pos[f][0], pos[f][1], f, 'p2', 'p4')
        fr.append(im)
    return fr, CX


def tea():
    fr = []
    for f in range(3):
        im = cv()
        lay = layer(im)          # kanna
        ball(lay, 44, 84, 7, 5.6, ['c1', 'c2', 'c3', 'c4'], dith=0.3)
        hl(lay, 40, 48, 79, 'c2'); hl(lay, 41, 47, 78, 'c1'); ell(lay, 44, 76.5, 1.3, 1.3, 'p2')
        for (x, y) in ((36, 83), (35, 82), (34, 81), (34, 80), (36, 84), (35, 83)):     # pip
            px(lay, x, y, 'c2')
        for a in range(-70, 71, 8):             # handtag
            t = math.radians(a)
            px(lay, int(round(51 + math.cos(t) * 3.5)), int(round(84 + math.sin(t) * 4)), 'c3')
        hl(lay, 40, 48, 90, 'c4')
        for (x, y, c) in ((42, 84, 'p2'), (43, 83, 'p2'), (44, 84, 'p3'), (43, 85, 'p2'), (43, 84, 'y2'), (46, 86, 'g4'), (41, 86, 'g4'), (47, 83, 'p1')):
            px(lay, x, y, c)
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        lay = layer(im)          # kopp på fat
        rect(lay, 57, 85, 7, 5, 'c2'); hl(lay, 57, 63, 85, 'c1'); vl(lay, 63, 86, 89, 'c4'); hl(lay, 58, 62, 86, 'e3')
        px(lay, 65, 87, 'c3'); px(lay, 65, 88, 'c3'); hl(lay, 57, 63, 87, 'p2') if False else None
        hl(lay, 55, 65, 90, 'c2'); px(lay, 60, 88, 'p2')
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        # ånga
        for (x0, y0) in ((60, 82), (34, 78)):
            for k in range(5):
                y = y0 - k - f
                x = x0 + [0, 1, 1, 0, -1, -1][(k + f * 2) % 6]
                if k + f < 6:
                    px(im, x, y, 'white' if k < 3 else 'c2')
        fr.append(im)
    return fr, 50


def chair():
    im = cv()
    W_ = ['e1', 'e2', 'e3', 'e4']
    lay = layer(im)          # rygg: rundad korgstol
    for y in range(52, 80):
        for x in range(32, 65):
            nx = (x - 48) / 15.5; ny = (y - 70) / 18.0
            if nx * nx + ny * ny <= 1.0 and y < 79:
                weave = ((x + y) % 4 < 2) ^ ((x - y) % 4 < 2)
                c = 'e2' if weave else 'e3'
                if nx < -0.5:
                    c = 'e1' if weave else 'e2'
                if nx > 0.55:
                    c = 'e3' if weave else 'e4'
                px(lay, x, y, c)
    for a in range(180, 361, 2):
        t = math.radians(a)
        px(lay, int(round(48 + math.cos(t) * 15.5)), int(round(70 + math.sin(t) * 18)), 'e1' if a < 270 else 'e3')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)          # ben
    for x in (35, 59):
        vl(lay, x, 82, 90, 'e2'); vl(lay, x + 1, 82, 90, 'e4')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)          # sarg + armstöd
    rect(lay, 32, 78, 33, 5, 'e2'); hl(lay, 32, 64, 78, 'e1'); hl(lay, 32, 64, 82, 'e4')
    for x in range(33, 64, 3):
        vl(lay, x, 79, 81, 'e3')
    for x0 in (30, 62):
        rect(lay, x0, 68, 4, 11, 'e2'); vl(lay, x0, 68, 78, 'e1'); vl(lay, x0 + 3, 68, 78, 'e4'); hl(lay, x0, x0 + 3, 67, 'e1')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)          # kuddar
    rrect(lay, 35, 73, 27, 6, 'p2', 2); hl(lay, 37, 59, 73, 'p1'); hl(lay, 36, 60, 78, 'p3')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    rrect(lay, 41, 61, 15, 12, 'v1', 2); hl(lay, 43, 53, 61, 'c1'); hl(lay, 42, 54, 72, 'v2'); vl(lay, 55, 63, 70, 'v2')
    for (x, y) in ((45, 65), (51, 65), (48, 68), (45, 70), (51, 70)):
        px(lay, x, y, 'p2')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return im, 48


ITEMS = [
    dict(id='shelf', fn=shelf, before=shelf_old, x=75, y=124, sv='Lagad hylla med orkidéer', en='Mended orchid shelf'),
    dict(id='web', fn=web_basket, before=web_old, hang=57, x=150, fps=3, sv='Ampel', en='Hanging basket'),
    dict(id='rug', fn=rug, before=rug_old, x=124, y=216, sv='Lagat golv med matta', en='Mended floor and rug'),
    dict(id='pink', fn=pink, x=190, y=134, sv='Rosa orkidé', en='Pink orchid'),
    dict(id='cage', fn=cage, x=150, y=184, sv='Fågelbur', en='Bird cage'),
    dict(id='ladder', fn=ladder, x=54, y=208, sv='Trappstege', en='Stepladder'),
    dict(id='chime', fn=chime, hang=57, x=122, fps=3, sv='Vindspel', en='Wind chime'),
    dict(id='violet', fn=violet, hang=57, x=214, sv='Hängande orkidé', en='Hanging orchid'),
    dict(id='seedbox', fn=seedbox, x=58, y=128, sv='Fröpåsar', en='Seed packets'),
    dict(id='white', fn=white, x=94, y=128, fps=5, sv='Vit orkidé med fjäril', en='White orchid and butterfly'),
    dict(id='tea', fn=tea, x=212, y=134, fps=3, sv='Tekanna', en='Teapot'),
    dict(id='chair', fn=chair, x=98, y=202, sv='Korgstol', en='Wicker chair'),
]
PREFIX = 'oc'
