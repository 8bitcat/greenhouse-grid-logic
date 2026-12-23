# -*- coding: utf-8 -*-
"""A2 – startskärmens stora bild: växthuset utifrån i morgonsol (264×460)."""
from lib import *
import bg as BG

W, H = 264, 460
CX = 132
GROUND = 330
OC = '#2a5239'
GL = ['c1', 'b1', 'b2', 'b3', 'b4', 'b5']
HAZE = [mix('g3', 'b2', 0.35), mix('g4', 'b3', 0.3), mix('g5', 'b3', 0.3), mix('g5', 'b4', 0.4), mix('g6', 'b4', 0.4)]
FAR = [mix('g2', 'b2', 0.45), mix('g3', 'b2', 0.4), mix('g4', 'b3', 0.4), mix('g5', 'b3', 0.45), mix('g5', 'b4', 0.5)]
LAWN_FAR = mix('g2', 'g3', 0.45); LAWN = col('g3'); LAWN_LO = mix('g3', 'g4', 0.5)
GRAVEL = '#f2deb0'; GRAVEL_HI = '#fbefcf'; GRAVEL_LO = '#dfc38c'; GRAVEL_DK = '#b98f5a'


def glass_col(x, y, y0, y1, dark=0.0):
    t = (y - y0) / float(max(1, y1 - y0))
    v = 0.9 + t * 2.0 + dark
    k = int(v + (bay(x, y) - 0.5) * 0.35)
    return GL[max(0, min(len(GL) - 1, k))]


def glints(im, mask, period=31, wd=3, amt=0.55):
    """Diagonala blänk över glaset (bara där mask är satt)."""
    p = im.load(); m = mask.load()
    for y in range(im.height):
        for x in range(im.width):
            if not m[x, y][3]:
                continue
            k = (x + y) % period
            if k < wd:
                p[x, y] = mix(p[x, y], 'white', amt)
            elif k == wd + 1:
                p[x, y] = mix(p[x, y], 'white', amt * 0.5)


def arch(im, cx, cy, r, c, c2=None, a0=0, a1=180, ry=None):
    ry = ry or r
    for i in range(a0 * 4, a1 * 4 + 1):
        t = math.radians(i / 4.0)
        x = int(round(cx - math.cos(t) * r)); y = int(round(cy - math.sin(t) * ry))
        px(im, x, y, c)
        if c2:
            px(im, x, y + 1, c2)


def tree(im, cx, base, th, lobes, seed, ramp=LEAF, trunk_w=7):
    """Lövträd: stam + krona av flera lövmoln. lobes = [(dx, dy, rx, ry)] relativt kronans mitt (cx, base - th)."""
    rnd = random.Random(seed)
    lay = layer(im)
    top = base - th
    # stam som smalnar, med grenar
    for y in range(top, base + 1):
        t = (y - top) / float(th)
        w = trunk_w * (0.55 + 0.45 * t ** 2) + (2.5 if t > 0.93 else 0)
        x0 = int(round(cx - w / 2.0))
        for i in range(int(round(w))):
            u = i / max(1.0, w - 1)
            c = 'e3' if u < 0.25 else ('e4' if u < 0.6 else 'e5')
            if t < 0.72:
                c = 'e5' if u < 0.6 else 'e6'
            px(lay, x0 + i, y, c)
    line(lay, cx - 1, top + th * 0.35, cx - 12, top - 4, 'e4', 2)
    line(lay, cx + 1, top + th * 0.3, cx + 13, top - 6, 'e5', 2)
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    lay = layer(im)
    for (dx, dy, rx, ry) in lobes:
        n = int(rx * ry / 9)
        bush(lay, cx + dx, top + dy, rx, ry, ramp, rnd, n=int(n * 0.7), rmin=4.6, rmax=7.4)
    outline(lay, OC)
    im.alpha_composite(lay)


def lawn_pass(im):
    rnd = random.Random(77)
    for y in range(312, H):
        t = (y - 312) / float(H - 312)
        for x in range(W):
            v = t * 2.2 + (bay(x, y) - 0.5) * 0.7
            c = LAWN_FAR if v < 0.55 else (LAWN if v < 1.75 else LAWN_LO if v > 2.4 else LAWN)
            px(im, x, y, c)
    # grästuvor: glesa långt bort, större nära
    for i in range(150):
        y = int(318 + (H - 318) * rnd.random() ** 0.8)
        x = rnd.randint(0, W - 1)
        t = (y - 312) / float(H - 312)
        if t < 0.25:
            px(im, x, y, 'g4'); px(im, x + 1, y, LAWN_FAR)
        elif t < 0.6:
            px(im, x, y, 'g4'); px(im, x + 1, y - 1, 'g4'); px(im, x + 2, y, 'g2')
        else:
            px(im, x, y, 'g4'); px(im, x + 1, y - 1, 'g4'); px(im, x + 2, y - 2, 'g2'); px(im, x + 3, y, 'g4'); px(im, x + 3, y - 1, 'g2')
    # små tusenskönor
    for i in range(34):
        y = int(340 + (H - 340) * rnd.random()); x = rnd.randint(0, W - 1)
        px(im, x, y, 'c1')
        if y > 400:
            px(im, x + 1, y, 'c1'); px(im, x, y - 1, 'c1'); px(im, x + 1, y - 1, 'y2')


def path_hw(y):
    t = max(0.0, (y - GROUND) / float(H - GROUND))
    return 10.5 + t ** 1.25 * 62


def path_pass(im):
    rnd = random.Random(5)
    for y in range(GROUND - 1, H):
        hw = path_hw(y)
        x0 = int(round(CX - hw)); x1 = int(round(CX + hw)) - 1
        t = (y - GROUND) / float(H - GROUND)
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1.0, x1 - x0)
            c = GRAVEL
            if u < 0.10 + bay(x, y) * 0.06:
                c = GRAVEL_HI if False else GRAVEL_LO      # skugga från kantväxterna till vänster
            elif u > 0.93:
                c = GRAVEL_LO
            elif 0.3 < u < 0.62 and bay(x, y) < 0.3:
                c = GRAVEL_HI
            px(im, x, y, c)
        px(im, x0, y, GRAVEL_DK); px(im, x1, y, GRAVEL_DK)
    # grus: små prickar, större nära
    for i in range(90):
        y = int(GROUND + (H - GROUND) * rnd.random() ** 0.75)
        hw = path_hw(y) - 3
        x = int(CX + rnd.uniform(-hw, hw))
        t = (y - GROUND) / float(H - GROUND)
        c = rnd.choice([GRAVEL_LO, GRAVEL_LO, GRAVEL_HI, GRAVEL_DK])
        px(im, x, y, c)
        if t > 0.45 and c != GRAVEL_HI:
            px(im, x + 1, y, c); px(im, x, y - 1, GRAVEL_HI)


def mound(im, cx, cy, r, flowerc, rnd, spikes=True):
    """Liten blommande kantväxt (lavendel o.d.)."""
    lay = layer(im)
    ell(lay, cx, cy, r, r * 0.62, 'g5')
    ell(lay, cx - r * 0.2, cy - r * 0.15, r * 0.75, r * 0.45, 'g4')
    ell(lay, cx - r * 0.4, cy - r * 0.25, r * 0.4, r * 0.22, 'g3')
    n = max(2, int(r * 1.3))
    for i in range(n):
        x = cx - r * 0.8 + (i + 0.5) * (r * 1.6 / n) + rnd.uniform(-0.5, 0.5)
        hgt = r * rnd.uniform(0.6, 1.0)
        y = cy - r * 0.35 - rnd.uniform(0, r * 0.25)
        if spikes:
            for k in range(int(hgt) + 1):
                px(lay, int(round(x)), int(round(y - k)), flowerc[0] if k % 2 == 0 else flowerc[1])
            if r > 4:
                px(lay, int(round(x)) + 1, int(round(y - int(hgt) * 0.5)), flowerc[1])
        else:
            flower(lay, int(round(x)), int(round(y)), flowerc[0], flowerc[1], big=r > 5)
    outline(lay, OC)
    im.alpha_composite(lay)


def picket(im, x0, x1, base, hh=12):
    lay = layer(im)
    for x in range(x0, x1, 4):
        vl(lay, x, base - hh + 1, base, 'c1'); vl(lay, x + 1, base - hh, base, 'c2'); vl(lay, x + 2, base - hh + 1, base, 'c3')
    hl(lay, x0, x1 - 1, base - hh + 4, 'c2'); hl(lay, x0, x1 - 1, base - hh + 5, 'c4')
    hl(lay, x0, x1 - 1, base - 3, 'c2'); hl(lay, x0, x1 - 1, base - 2, 'c4')
    for x in range(x0, x1, 4):
        vl(lay, x + 1, base - hh, base, 'c2'); px(lay, x + 1, base - hh, 'c1'); vl(lay, x, base - hh + 1, base, 'c1')
    outline(lay, 'c5')
    im.alpha_composite(lay)


def greenhouse(im):
    g = new(W, H)          # glas
    f = new(W, H)          # stomme
    G5, G6, G4 = 'g5', 'g6', 'g4'
    # ---------- glasytor ----------
    # flyglar: vägg
    for (x0, x1, dk) in ((44, 98, -0.1), (166, 220, 0.5)):
        for y in range(272, 321):
            for x in range(x0, x1 + 1):
                px(g, x, y, glass_col(x, y, 262, 322, dk))
    # mittparti: vägg
    for y in range(238, 321):
        for x in range(98, 167):
            px(g, x, y, glass_col(x, y, 232, 324, 0.2 + (x - 98) / 150.0))
    # flyglarnas tak (ljusare: speglar himlen)
    def roof_l(x, y):
        if not (250 <= y <= 272):
            return False
        xl = 58 - (y - 250) * 16 / 22.0
        return xl <= x <= 99
    for y in range(250, 273):
        for x in range(40, 100):
            if roof_l(x, y):
                px(g, x, y, glass_col(x, y, 238, 300, -0.5))
                xm = W - 1 - x
                px(g, xm, y, glass_col(xm, y, 238, 300, 0.2))
    # kupol
    DCY, DRX, DRY = 238, 31, 44
    for y in range(DCY - DRY, DCY + 1):
        for x in range(CX - DRX - 1, CX + DRX + 2):
            nx = (x - CX) / float(DRX); ny = (y - DCY) / float(DRY)
            if nx * nx + ny * ny <= 1.0:
                v = 1.5 + nx * 1.5 + (1 + ny) * 0.9
                if -0.78 < nx < -0.42 and -0.88 < ny < -0.22 and (nx * nx + ny * ny) < 0.88:
                    v -= 1.4                       # stort blänk uppe till vänster
                k = int(v + (bay(x, y) - 0.5) * 0.4)
                px(g, x, y, GL[max(0, min(4, k))])
    # lanternin
    for y in range(184, 197):
        for x in range(126, 139):
            px(g, x, y, GL[1 if x < 130 else (2 if x < 135 else 3)])
    # ---------- växter som skymtar innanför ----------
    rnd = random.Random(19)
    pl = new(W, H)
    for (cx, cy, rx, ry) in ((54, 312, 9, 9), (70, 308, 8, 13), (86, 313, 9, 8), (108, 306, 8, 14), (156, 306, 8, 14), (178, 313, 9, 8), (194, 308, 8, 13), (210, 312, 8, 9)):
        bush(pl, cx, cy, rx, ry, HAZE, rnd, n=7, rmin=2.5, rmax=4)
    # palm under kupolen
    for a in (-155, -130, -108, -90, -72, -50, -25):
        t = math.radians(a)
        x1 = CX + math.cos(t) * 24; y1 = 226 + math.sin(t) * 22
        pts = bez([(CX, 236), (CX + math.cos(t) * 16, 222 + math.sin(t) * 26), (x1, y1 + 10)], 16)
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            line(pl, a0, b0, a1, b1, HAZE[2], 2)
        for (a0, b0) in pts[4::3]:
            px(pl, int(a0), int(b0) + 2, HAZE[3]); px(pl, int(a0) + 1, int(b0) + 3, HAZE[3])
    for (x, y, c) in ((60, 306, 'p1'), (72, 300, 'y1'), (88, 310, 't1'), (106, 298, 'p1'), (160, 300, 'y1'), (182, 309, 'p1'), (196, 302, 't1'), (208, 308, 'y1'), (66, 314, 't1'), (190, 314, 'p1')):
        px(pl, x, y, c); px(pl, x + 1, y, c)
    # klipp växterna mot glaset
    gp = g.load(); pp = pl.load()
    for y in range(H):
        for x in range(W):
            if pp[x, y][3] and gp[x, y][3]:
                gp[x, y] = pp[x, y]
    glints(g, g, 37, 3, 0.5)
    gp = g.load()
    for y in range(250, 321):
        for x in range(167, 176):
            if gp[x, y][3] and (x < 172 or bay(x, y) > 0.5):
                gp[x, y] = mix(gp[x, y], 'b5', 0.32)
    for y in range(274, 277):
        for x in range(44, 221):
            if gp[x, y][3] and not (98 <= x <= 166):
                gp[x, y] = mix(gp[x, y], 'b5', 0.3)
    for y in range(240, 243):
        for x in range(98, 167):
            gp[x, y] = mix(gp[x, y], 'b5', 0.3)
    # ---------- stomme ----------
    def vpost(x, y0, y1, w=2):
        cols = [G5, G6] if w == 2 else ([G4, G5, G6] if w == 3 else [G5])
        for i, c in enumerate(cols):
            vl(f, x + i, y0, y1, c)
    def hrail(x0, x1, y, cols):
        for i, c in enumerate(cols):
            hl(f, x0, x1, y + i, c)
    # flyglar
    for (x0, x1, s) in ((44, 98, 1), (166, 220, -1)):
        bays = [x0 + int(round(i * (x1 - x0) / 4.0)) for i in range(5)]
        for bx in bays:
            vpost(bx - 1 if bx != x0 else bx, 272, 320, 2)
        for a, b in zip(bays, bays[1:]):
            m = (a + b) // 2
            vl(f, m, 288, 320, G5)                                   # spröjs
            arch(f, (a + b) / 2.0 - 0.5, 287, (b - a) / 2.0 - 2.0, G5, None, 0, 180, 6)   # valv i varje fack
            hl(f, a, b, 288, G5); hl(f, a, b, 304, G5)
        hrail(x0 - 2, x1 + 2, 270, [G4, G5, G6])                      # takfot
        hl(f, x0, x1, 273, 'ink')
        # tak: sparrar och nock
        ridge0 = 58 if s == 1 else W - 1 - 58
        for i in range(0, 9):
            ex = (42 + i * 7) if s == 1 else W - 1 - (42 + i * 7)
            rx_ = (58 + i * 5.1) if s == 1 else W - 1 - (58 + i * 5.1)
            line(f, ex, 270, rx_, 251, G5)
        hl(f, min(ridge0, 99 if s == 1 else 164), max(ridge0, 99 if s == 1 else 164), 260, mix('g5', 'b2', 0.3))
        hrail(min(ridge0, 100 if s == 1 else 163), max(ridge0, 100 if s == 1 else 163), 249, [G5, G6])
        line(f, 41 if s == 1 else W - 42, 270, ridge0, 250, G6)
        line(f, 42 if s == 1 else W - 43, 270, ridge0 + s, 250, G5)
        # nockkam och spira
        xs = range(ridge0, 100, 4) if s == 1 else range(ridge0, 163, -4)
        for x in xs:
            px(f, x, 248, G6); px(f, x, 247, G5)
        vl(f, ridge0, 243, 248, G6); px(f, ridge0, 242, 'y3'); px(f, ridge0, 241, 'y2')
    # mittparti
    for x in (98, 164):
        vpost(x, 238, 320, 3)
    for x in (120, 142):
        vpost(x, 240, 320, 2)
    # sidofack: höga valvfönster
    for (a, b) in ((101, 119), (144, 163)):
        m = (a + b) // 2
        arch(f, (a + b) / 2.0, 258, (b - a) / 2.0 - 1.5, G5, G6, 0, 180, 11)
        vl(f, m, 259, 320, G5)
        hl(f, a, b, 259, G5)
        for y in (279, 300):
            hl(f, a, b, y, G5)
        # liten ros i valvets topp
    # över dörren: runt fönster och solfjädersfönster
    for i in range(0, 360, 4):
        t = math.radians(i)
        px(f, int(round(131.5 + math.cos(t) * 7)), int(round(255 + math.sin(t) * 7)), G5)
    for i in range(0, 360, 45):
        t = math.radians(i)
        line(f, 131.5 + math.cos(t) * 2, 255 + math.sin(t) * 2, 131.5 + math.cos(t) * 6, 255 + math.sin(t) * 6, G5)
    ell(f, 131.5, 255, 1.6, 1.6, 'y3')
    hrail(122, 141, 266, [G5, G6])
    arch(f, 131.5, 283, 9.5, G6, None)
    arch(f, 131.5, 283, 8.5, G5, None)
    for i in (30, 60, 90, 120, 150):
        t = math.radians(i)
        line(f, 131.5, 283, 131.5 - math.cos(t) * 8, 283 - math.sin(t) * 8, G5)
    hrail(122, 141, 283, [G5, G6])
    # dörr: två blad, glas upptill, fyllning nertill
    rect(f, 122, 285, 20, 36, G5)
    for (dx0) in (123, 133):
        rect(f, dx0, 286, 8, 20, 'b2')
        for y in range(286, 306):
            for x in range(dx0, dx0 + 8):
                if (x + y) % 9 < 2:
                    px(f, x, y, 'b1')
                elif y > 298 and bay(x, y) > 0.4:
                    px(f, x, y, HAZE[1])
        hl(f, dx0, dx0 + 7, 295, G5); vl(f, dx0 + 4, 286, 305, G5) if False else None
        rect(f, dx0, 309, 8, 9, G6); hl(f, dx0, dx0 + 7, 309, 'ink'); vl(f, dx0, 309, 317, 'ink')
        hl(f, dx0 + 1, dx0 + 7, 317, G4); vl(f, dx0 + 7, 310, 317, G4)
    vl(f, 131, 285, 320, 'ink'); vl(f, 132, 285, 320, G4)
    vl(f, 122, 285, 320, G6); vl(f, 141, 285, 320, G6)
    px(f, 130, 307, 'y2'); px(f, 133, 307, 'y3')
    # kornisch mellan vägg och kupol
    hrail(95, 168, 234, [G4, G5, G5, G6])
    hl(f, 96, 167, 238, 'ink')
    for x in range(97, 167, 3):
        px(f, x, 239, G6)
    hrail(99, 164, 231, [G4, G5, G6])
    # kupolens ribbor och ringar
    for s_ in (-1.0, -0.74, -0.4, 0.0, 0.4, 0.74, 1.0):
        prev = None
        for y in range(DCY - DRY, 232):
            ny = (y - DCY) / float(DRY)
            x = CX + s_ * DRX * math.sqrt(max(0, 1 - ny * ny))
            xi = int(round(x - (0.5 if s_ > 0 else 0)))
            if prev is not None and abs(xi - prev) > 1:
                hl(f, min(prev, xi), max(prev, xi), y, G6 if abs(s_) == 1 else G5)
            px(f, xi, y, G6 if abs(s_) == 1 else G5)
            if abs(s_) == 1:
                px(f, xi - int(s_), y, G5 if s_ < 0 else G6)
            prev = xi
    for (a, bow) in ((22, 1.5), (45, 2.5), (66, 2)):
        t = math.radians(a)
        y0 = DCY - DRY * math.sin(t); hw = DRX * math.cos(t)
        for x in range(int(CX - hw), int(CX + hw) + 1):
            y = y0 - bow * (1 - ((x - CX) / hw) ** 2)
            px(f, x, int(round(y)), G5)
    # lanternin, huv och spira
    hrail(123, 140, 196, [G4, G5, G6])
    for x in (125, 129, 134, 138):
        vl(f, x, 184, 196, G6 if x in (125, 138) else G5)
    hl(f, 125, 138, 190, G5)
    hrail(123, 140, 182, [G4, G6])
    for y in range(174, 182):
        ny = (182 - y) / 8.0
        hw = 8.5 * math.sqrt(max(0, 1 - ny * ny))
        for x in range(int(round(131.5 - hw)), int(round(131.5 + hw)) + 1):
            u = (x - (131.5 - hw)) / max(1.0, 2 * hw)
            px(f, x, y, 'g3' if u < 0.3 else (G4 if u < 0.55 else (G5 if u < 0.8 else G6)))
    vl(f, 131, 164, 173, G6); vl(f, 132, 166, 173, 'ink')
    ell(f, 131.5, 171.5, 1.6, 1.6, 'y3'); px(f, 131, 171, 'y1')
    # vindflöjel
    hl(f, 127, 136, 166, 'y4'); px(f, 137, 166, 'y3'); px(f, 136, 165, 'y3'); px(f, 136, 167, 'y3')
    px(f, 127, 165, 'y3'); px(f, 127, 167, 'y3'); px(f, 126, 165, 'y4'); px(f, 126, 167, 'y4')
    px(f, 131, 163, 'y2')
    # sockel: tegel med ljus stenkant, trappsteg framför dörren
    for (x0, x1) in ((42, 121), (143, 222)):
        hl(f, x0, x1, 320, 'c1'); hl(f, x0, x1, 321, 'c3'); hl(f, x0, x1, 322, 'c5')
        for y in range(323, 331):
            for x in range(x0 + 1, x1):
                row = (y - 323) // 3; k = (x + row * 4) % 8
                c = 't3' if (x // 8 + row) % 3 else 't2'
                if (y - 323) % 3 == 2 or k == 7:
                    c = 't5' if (y - 323) % 3 == 2 else 't4'
                if x > 166:
                    c = mix(c, 't5', 0.25)
                px(f, x, y, c)
    for i, (x0, x1) in enumerate(((119, 144), (116, 147), (113, 150))):
        y = 321 + i * 3
        hl(f, x0, x1, y, 'c1'); hl(f, x0, x1, y + 1, 's1'); hl(f, x0, x1, y + 2, 's3')
        px(f, x1, y, 's1'); px(f, x1, y + 1, 's2')
    # sätt ihop: glas, stomme, kontur
    lay = new(W, H)
    lay.alpha_composite(g); lay.alpha_composite(f)
    outline(lay, 'ink')
    im.alpha_composite(lay)


def title_bg():
    im = new(W, H)
    # ---------- himmel ----------
    # sju rena toner med mjukt buckliga gränser, varmast vid horisonten
    toner = [mix('b4', 'b3', 0.35), mix('b4', 'b3', 0.75), 'b3', mix('b3', 'b2', 0.55), 'b2', 'b1', '#fff3cf']
    rect(im, 0, 0, W, 240, toner[0])
    for k, y0 in enumerate((26, 62, 98, 132, 164, 194)):
        for x in range(W):
            a = math.tau * x / W
            y = y0 + 4 * math.sin(a * 2 + k * 1.9) + 2 * math.sin(a * 5 + k)
            rect(im, x, int(round(y)), 1, 240, toner[k + 1])
    reg_cloud = [
        (BG.cloud(48, 16, [(24, 11, 22, 4.6), (15, 8, 8, 6), (27, 6.5, 9, 6.5), (37, 9, 7, 5)]), 196, 128),
        (BG.cloud(32, 12, [(16, 8.5, 15, 3.4), (11, 6, 6, 4.6), (20, 5, 6.5, 5)]), 70, 146),
        (BG.cloud(24, 10, [(12, 7, 11, 2.8), (9, 5, 5, 4), (15, 4.5, 4.5, 4)]), 14, 108),
        (BG.cloud(24, 10, [(12, 7, 11, 2.8), (9, 5, 5, 4), (15, 4.5, 4.5, 4)]), 168, 172),
    ]
    for (c, x, y) in reg_cloud:
        paste(im, c, x, y)
    # ett par fåglar långt borta
    for (x, y) in ((206, 104), (218, 110), (48, 132)):
        for (dx, dy) in ((-2, -1), (-1, 0), (0, 1), (1, 0), (2, -1)):
            px(im, x + dx, y + dy, 'b5')
    # ---------- avlägsna kullar ----------
    far = mix('b2', 'g3', 0.3); far_hi = mix('b1', 'g2', 0.3)
    mid = mix('b3', 'g4', 0.5); mid_hi = mix('b2', 'g3', 0.6)
    for x in range(W):
        a = x / 264.0 * math.tau
        y1 = 214 + 9 * math.sin(a * 0.9 + 0.3) + 4 * math.sin(a * 2.3 + 1.2)
        y2 = 232 + 6 * math.sin(a * 1.2 + 2.6) + 3 * math.sin(a * 3.1)
        for y in range(int(y1), 320):
            if y >= y2:
                c = mid if y - y2 > 1.5 else mid_hi
            else:
                c = far if y - y1 > 1.5 else far_hi
            px(im, x, y, c)
    rnd = random.Random(4)
    # trädrad i fjärran
    for x in range(-4, W + 6, 9):
        a = x / 264.0 * math.tau
        y2 = 232 + 6 * math.sin(a * 1.2 + 2.6) + 3 * math.sin(a * 3.1)
        r = rnd.uniform(3.5, 6)
        xx = x + rnd.randint(-2, 2)
        if rnd.random() < 0.2:
            ell(im, xx, y2 - 6, 2, 8, FAR[3]); vl(im, xx - 1, int(y2 - 12), int(y2), FAR[2])
        else:
            ell(im, xx, y2 - r + 2, r, r, FAR[3])
            ell(im, xx - 1, y2 - r + 1, r * 0.7, r * 0.7, FAR[2])
            ell(im, xx - 1.5, y2 - r, r * 0.35, r * 0.3, FAR[1])
    # häck/skogsbryn närmare (bakom växthuset)
    hedge = layer(im)
    for x in range(-6, W + 8, 11):
        r = rnd.uniform(9, 13)
        bush(hedge, x + rnd.randint(-2, 2), 300 - r * 0.2 + rnd.randint(-3, 3), r, r * 0.95, FAR, rnd, n=7, rmin=3, rmax=5)
    rect(hedge, 0, 304, W, 20, FAR[3])
    im.alpha_composite(hedge)
    # ---------- gräsmatta ----------
    lawn_pass(im)
    # ---------- stora träd ----------
    tree(im, 30, 324, 78, [(0, 0, 30, 26), (-16, 14, 20, 18), (20, 12, 22, 18), (4, -22, 22, 18), (-10, -8, 22, 20), (22, -8, 16, 14)], 3, LEAF, 9)
    tree(im, 236, 324, 70, [(0, 0, 26, 22), (14, 12, 20, 16), (-18, 10, 18, 15), (-2, -20, 19, 16), (12, -6, 20, 16)], 9, ['g2', 'g3', 'g4', 'g5', 'g6'], 8)
    # trädens skuggor på gräset (ljus från vänster → skuggan faller åt höger)
    for (cx, cy, rx, ry) in ((52, 328, 26, 4), (252, 328, 20, 4)):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1 and (d < 0.6 or bay(x, y) > 0.5):
                    px(im, x, y, 'g4')
    # ---------- staket ----------
    picket(im, 0, 44, 326); picket(im, 222, W, 326)
    # ---------- växthuset ----------
    # skugga på marken till höger om huset
    for y in range(326, 336):
        for x in range(150, 236):
            if (y - 326) < 7 - (x - 222) * 0.5 and (bay(x, y) > 0.3 or y < 332):
                px(im, x, y, 'g4')
    greenhouse(im)
    # ---------- grusgång ----------
    path_pass(im)
    # rabatter framför flyglarna
    for (x0, x1, seed) in ((40, 112, 2), (152, 226, 6)):
        r2 = random.Random(seed)
        bed = layer(im)
        for x in range(x0, x1):
            for y in range(331, 339):
                e = 2.5 + 2 * abs((x - (x0 + x1) / 2.0) / ((x1 - x0) / 2.0)) ** 6
                if y < 339 - (e - 2.5):
                    px(bed, x, y, 'e4' if y < 337 else 'e5')
        outline(bed, 'inkwarm'); im.alpha_composite(bed)
        pl = layer(im)
        xs = list(range(x0 + 5, x1 - 3, 9))
        for i, x in enumerate(xs):
            rr = r2.uniform(4.5, 6.5)
            bush(pl, x + r2.randint(-1, 1), 330 - rr * 0.3, rr, rr * 0.8, LEAF, r2, n=4, rmin=2.2, rmax=3.4)
        outline(pl, OC); im.alpha_composite(pl)
        fl = layer(im)
        for i, x in enumerate(xs):
            cset = [('r1', 'y1'), ('y2', 'y4'), ('p2', 'c1'), ('c1', 'y3'), ('t2', 'y1')][(i + seed) % 5]
            for k in range(3):
                flower(fl, x + r2.randint(-4, 4), 328 + r2.randint(-4, 3), cset[0], cset[1])
        im.alpha_composite(fl)
    # klippta buxbomsklot i krukor vid trappan
    for x in (108, 155):
        lay = layer(im)
        pot(lay, x, 338, 11, 8, 8, TERRA, rim=2, soil=False)
        outline(lay, 'inkwarm'); im.alpha_composite(lay)
        lay = layer(im)
        ball(lay, x - 0.5, 324, 6.6, 6.6, ['g2', 'g3', 'g4', 'g5', 'g6'], dith=1.0)
        vl(lay, x - 1, 329, 331, 'e4')
        outline(lay, OC); im.alpha_composite(lay)
    # kantväxter längs gången (lavendel till vänster, gult/rosa till höger), större ju närmare
    r3 = random.Random(21)
    y = 347.0
    while y < H + 10:
        t = (y - GROUND) / float(H - GROUND)
        r = 3.2 + t * 7.5
        hw = path_hw(y)
        mound(im, CX - hw - r * 0.55, y, r, ('v2', 'v1'), r3)
        mound(im, CX + hw + r * 0.55, y, r, ('v2', 'v1'), r3)
        y += r * 1.55
    # ---------- förgrund i nedre hörnen (beskärs på smala telefoner) ----------
    r4 = random.Random(8)
    for side in (0, 1):
        X = (lambda v: v) if side == 0 else (lambda v: W - 1 - v)
        lay = layer(im)
        bush(lay, X(6), 448, 26, 22, LEAF, r4, n=22, rmin=4, rmax=6.5)
        bush(lay, X(30), 462, 22, 14, LEAF, r4, n=12, rmin=4, rmax=6)
        outline(lay, 'ink'); im.alpha_composite(lay)
        cols = ('p2', 'p1') if side == 0 else ('y2', 'y1')
        for i in range(9):
            fx = X(r4.randint(0, 34)); fy = r4.randint(428, 456)
            l2 = layer(im)
            ell(l2, fx, fy, 2.6, 2.4, cols[0]); ell(l2, fx - 0.6, fy - 0.6, 1.4, 1.2, cols[1]); px(l2, fx, fy, 'y3' if side == 0 else 'y5')
            outline(l2, 'ink'); im.alpha_composite(l2)
    BG.tint_ink(im, OC)
    return im


def build(reg):
    reg.add('title_bg', title_bg(), 'bg')


def previews(reg):
    im = reg.images['title_bg']
    save_prev('a_title_bg', im, 3)
    save_prev('a_title_bg_house', im.crop((30, 150, 234, 350)), 5)
    # med ungefärliga zoner för logotyp och knappar + beskärning till 187 px
    z = im.copy()
    for x in range(W):
        if x % 2 == 0:
            px(z, x, 153, 'r1'); px(z, x, 350, 'r1')
    for y in range(H):
        if y % 2 == 0:
            px(z, 38, y, 'r1'); px(z, 225, y, 'r1')
    save_prev('a_title_bg_zoner', z, 2)
