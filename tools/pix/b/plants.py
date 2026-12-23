# -*- coding: utf-8 -*-
"""B1. De sju växterna: remsor 16 rutor à 24x32, ikoner 16x16 och fröpåsar 20x24."""
from lib import *

CX = 12


# ------------------------------------------------------------------ frö och grodd (gemensamt)
def mound(im, small=False):
    m = L()
    rx = 4.2 if small else 6.2
    ry = 2.2 if small else 3.4
    ell(m, CX - 0.5, FOOT + 0.6, rx, ry, 'e3', clip=(0, 0, 23, FOOT))
    ell(m, CX - 1.2, FOOT - 0.2, rx - 1.6, ry - 1.2, 'e2', clip=(0, 0, 23, FOOT - 1))
    for x in range(24):
        if m.getpixel((x, FOOT))[3]:
            px(m, x, FOOT, 'e4')
    if not small:
        pts(m, [(8, 27), (14, 26), (16, 27)], 'e4'); pts(m, [(10, 26)], 'e1')
    comp(im, m, ink='inkwarm')


def seed_frame(seedc=('c2', 'c4')):
    im = L()
    s = L()
    pts(s, [(11, 23), (12, 23), (11, 24), (12, 24), (11, 22)], seedc[0])
    pts(s, [(12, 24), (12, 23)], seedc[1])
    comp(im, s, ink='inkwarm')
    mound(im)
    return im


def sprout_frame(dy=0):
    im = L()
    s = L()
    pts(s, [(11, 24), (11, 23), (11, 22), (11, 21)], 'g3')
    pts(s, [(12, 24), (12, 23)], 'g4')
    # två hjärtblad
    pts(s, [(9, 19), (10, 19), (8, 20), (9, 20), (10, 20), (10, 21)], 'g2')
    pts(s, [(8, 19)], 'g1')
    pts(s, [(13, 19), (14, 19), (13, 20), (14, 20), (15, 20), (12, 21), (12, 20)], 'g3')
    pts(s, [(13, 18)], 'g2')
    comp(im, s)
    mound(im)
    return im


def petal(im, cx, cy, a, r0, r1, wd, hi, mid, lo):
    """Kronblad riktat utåt i vinkeln a, från radie r0 till r1, halv bredd wd."""
    ca, sa = math.cos(a), math.sin(a)
    rm, hl = (r0 + r1) / 2, (r1 - r0) / 2
    for y in range(int(cy - r1 - 2), int(cy + r1 + 3)):
        for x in range(int(cx - r1 - 2), int(cx + r1 + 3)):
            u = (x - cx) * ca + (y - cy) * sa
            v = -(x - cx) * sa + (y - cy) * ca
            if ((u - rm) / hl) ** 2 + (v / wd) ** 2 <= 1.0:
                # ljus sida = den som vetter uppåt vänster
                side = -(v * -sa) - (v * ca)
                c = mid
                if side > 0.7:
                    c = hi
                elif side < -0.7:
                    c = lo
                px(im, x, y, c)


# ------------------------------------------------------------------ SOLROS
def sunflower(hx=0, hy=10, R=6.5, pr=2.1, ph=0.0, mood='smile', lf=0.0, fr=5.3, stage=5, lean=0, look=0, n=12, tear=False, headonly=False, ring=0.9):
    im = L()
    back = L()
    hcx, hcy = CX + hx, hy
    stem(back, (11, FOOT), (11, (FOOT + hcy) / 2 + 2), (hcx - 0.5 + lean, hcy + 3))
    # blad (lf: -1 slokar, 0 vanligt, 1 uppåt)
    ly = 23 if stage >= 4 else 24
    sc = 1.0 if stage >= 4 else 0.6
    lt = (11 - 7.5 * sc, ly - 3 - lf * 4.5 if lf >= 0 else ly - 3 - lf * 6.5)
    rt = (12 + 7.5 * sc, ly - 5 - lf * 4.5 if lf >= 0 else ly - 5 - lf * 6.5)
    lv = L()
    leaf(lv, (11, ly), (11 - 3.5 * sc, ly - 4 * sc + min(lf, 0) * -1), lt, 2.2 * sc + 0.3, 'g2', 'g4', 'g3')
    lv2 = L()
    leaf(lv2, (12, ly - 2), (12 + 3.5 * sc, ly - 6 * sc + min(lf, 0) * -1), rt, 2.2 * sc + 0.3, 'g3', 'g5', 'g4')
    if not headonly:
        comp(im, lv2, back, lv)
    if stage >= 4:      # blomman är större sedan omritningen: håll den innanför bilden
        hcy = max(10, hcy); R = min(R, 7.0)
    hd = L()
    if stage == 2:      # liten planta: grön knopp utan ansikte
        ball(hd, hcx - 0.5, hcy, 2.2, 2.4, 'g1', 'g3', 'g4')
    elif stage == 3:    # knopp: gröna foderblad med gult i toppen
        ball(hd, hcx, hcy, 3.6, 4.0, 'g1', 'g3', 'g4')
        pts(hd, [(hcx - 1, hcy - 4), (hcx, hcy - 4), (hcx + 1, hcy - 4), (hcx, hcy - 5), (hcx - 2, hcy - 3), (hcx + 2, hcy - 3)], 'y3')
        pts(hd, [(hcx - 1, hcy - 4), (hcx - 2, hcy - 3)], 'y2')
        pts(hd, [(hcx - 3, hcy + 1), (hcx - 2, hcy + 2), (hcx + 3, hcy + 1), (hcx + 2, hcy + 2)], 'g4')
        face(hd, hcx, hcy - 1, 2, 'sleep', eh=1, my=hcy + 1)
    else:
        for k in range(8):          # bakre kronblad (mörkare, kortare)
            petal(hd, hcx, hcy, ph + math.pi / 8 + k * math.pi / 4, 3.6, R + 1.6, pr - 0.3, 'y4', 'y4', 'y5')
        for k in range(8):          # främre kronblad
            a = ph + k * math.pi / 4
            dot = -math.cos(a) - math.sin(a)
            petal(hd, hcx, hcy, a, 3.6, R + 2.6, pr, 'y1' if dot > 0.5 else 'y2', 'y2' if dot > -0.5 else 'y3', 'y3' if dot > -0.5 else 'y4')
        ell(hd, hcx, hcy, fr + ring, fr + ring, 'e4')
        ball(hd, hcx, hcy, fr, fr, 'e1', 'e2', 'e3')
        # frörutmönster i ansiktets kant
        face(hd, hcx, hcy - 2, 2, mood, eh=2, wide=True, my=hcy + 1, tongue='r1', look=look, tear=tear,
             blush='t2', bx=4)
    comp(im, hd)
    return im


def sunflower_frames():
    f = [seed_frame(('e5', 'c2')), sprout_frame()]
    f.append(_with_mound(sunflower(hy=19, stage=2), small=True))
    f.append(sunflower(hy=13, stage=3))
    f.append(sunflower(hy=9, R=6.0, pr=1.9, mood='open', lf=0.8))            # pop
    f += [sunflower(hx=0, ph=0.0),                                            # idle
          sunflower(hx=1, ph=0.06, lf=0.15),
          sunflower(hx=0, ph=0.0, mood='blink'),
          sunflower(hx=-1, ph=-0.06, lf=0.15)]
    f += [sunflower(hy=9, mood='open', lf=0.7, ph=0.26),                      # happy
          sunflower(hy=8, R=5.9, pr=1.9, mood='joy', lf=1.0, ph=0.0, hx=1),
          sunflower(hy=9, mood='open', lf=0.7, ph=-0.26),
          sunflower(hy=8, R=5.9, pr=1.9, mood='joy', lf=1.0, ph=0.0, hx=-1)]
    f += [sunflower(hy=13, hx=-2, mood='sad', lf=-0.8, lean=1),              # sad
          sunflower(hy=14, hx=-2, mood='sad', lf=-1.0, lean=1, tear=True)]
    f += [sunflower(hy=12, hx=1, mood='sleep', lf=-0.5, R=5.0, pr=1.7)]      # sleep
    return f


def _with_mound(im, small=False):
    mound(im, small)
    return im


# ------------------------------------------------------------------ ORMBUNKE
def frond(im, p0, p1, p2, wmax, hi, mid, lo, curl=0):
    """Ormbunksblad: mittnerv med småblad på varannan pixel, smalnar mot spetsen."""
    P_ = bez(p0, p1, p2, 90)
    seen = set(); k = 0
    for i, (x, y, t) in enumerate(P_):
        xi, yi = int(round(x)), int(round(y))
        if (xi, yi) in seen:
            continue
        seen.add((xi, yi)); k += 1
        px(im, xi, yi, mid)
        if t < 0.1:
            continue
        r = wmax * (1 - t) ** 0.7 + (1.3 if k % 3 else 0.2)
        nx_, ny_, _ = P_[min(len(P_) - 1, i + 4)]
        tx, ty = nx_ - x, ny_ - y
        ln = math.hypot(tx, ty) or 1
        tx, ty = tx / ln, ty / ln
        ox, oy = -ty, tx
        for sgn in (-1, 1):
            s_ = 0.0
            while s_ <= r + 0.01:
                # småbladen pekar lite framåt mot spetsen
                qx = int(round(x + ox * s_ * sgn + tx * s_ * 0.45))
                qy = int(round(y + oy * s_ * sgn + ty * s_ * 0.45))
                last = s_ + 0.5 > r + 0.01
                side = (qx - x) + (qy - y) * 1.3
                px(im, qx, qy, hi if (last and side < 0.2 and r > 1.3) else mid)
                s_ += 0.5
    for x, y, t in P_:
        if 0.0 < t < 0.8:
            px(im, int(round(x)), int(round(y)), lo)
    if curl:
        x, y, _ = P_[-1]
        xi, yi = int(round(x)), int(round(y))
        pts(im, [(xi, yi - 1), (xi + curl, yi - 1), (xi + 2 * curl, yi), (xi + 2 * curl, yi + 1), (xi + curl, yi + 1)], mid)
        px(im, xi + curl, yi - 1, hi)


def fern(sway=0, droop=0.0, mood='sleepy', up=0.0, stage=5, bob=0, tear=False, scale=None):
    im = L()
    b = (CX, 23)
    s = 1.0 if stage >= 4 else (0.72 if stage == 3 else 0.45)
    if scale:
        s = scale
    d = droop
    def T(x, y):
        return (CX + (x - CX) * s, 23 + (y - 23) * s)
    # yttre blad (mörkare), sedan mittbladet, sist mellanbladen – en gemensam kontur
    outer = [((2.4 - up * 0.4, 20 + d * 5 - up * 5), (3, 12 + d * 2)), ((21.0 + up * 0.3, 20 + d * 5 - up * 5), (20.5, 12 + d * 2))]
    midf = [((4 + sway - up * 0.6, 8 + d * 8 - up * 2), (6, 9 + d * 3)), ((20 + sway + up * 0.6, 8 + d * 8 - up * 2), (18, 9 + d * 3))]
    cen = ((12 + sway * 1.5 + d * 6, 4 + d * 7 - up * 1), (12 - d * 3, 10))
    ls = []
    for tip, ctl in outer:
        l = L(); frond(l, b, T(*ctl), T(*tip), 2.0 * s, 'g3', 'g4', 'g5'); ls.append(l)
    if stage >= 3:
        l = L(); frond(l, b, T(*cen[1]), T(*cen[0]), 2.3 * s, 'g1', 'g2', 'g3', curl=(1 if stage >= 4 and d < 0.5 else 0)); ls.append(l)
    for tip, ctl in midf:
        l = L(); frond(l, b, T(*ctl), T(*tip), 2.1 * s, 'g2', 'g3', 'g4'); ls.append(l)
    comp_soft(im, ls, inner='g5')
    # huvudet (en rund ljusgrön knöl i rosettens mitt)
    hd = L()
    if stage == 2:
        ball(hd, CX, 25.5, 3.2, 2.8, 'g1', 'g2', 'g3', clip=(0, 0, 23, FOOT))
    else:
        cy = 24 + bob
        ball(hd, CX, cy, 5.8, 4.8, 'c1', 'g1', 'g2', clip=(0, 0, 23, FOOT))
        pts(hd, [(x, FOOT) for x in range(9, 16)], 'g3')
        ey = cy - 1
        if mood == 'sleepy':
            pts(hd, [(9, ey - 1), (10, ey - 1), (14, ey - 1), (15, ey - 1)], 'g4')
            pts(hd, [(9, ey), (10, ey), (14, ey), (15, ey), (9, ey + 1), (10, ey + 1), (14, ey + 1), (15, ey + 1)], 'ink2')
            pts(hd, [(9, ey), (14, ey)], 'white')
            pts(hd, [(11, ey + 3), (12, ey + 3)], 'ink2')
            pts(hd, [(7, ey + 2), (8, ey + 2), (16, ey + 2), (17, ey + 2)], 't1')
        elif mood == 'sleepy2':     # tittar upp lite mer
            pts(hd, [(9, ey - 1), (10, ey - 1), (14, ey - 1), (15, ey - 1)], 'g4')
            pts(hd, [(9, ey), (10, ey), (14, ey), (15, ey), (9, ey + 1), (10, ey + 1), (14, ey + 1), (15, ey + 1)], 'ink2'); pts(hd, [(10, ey), (15, ey)], 'white')
            pts(hd, [(11, ey + 3), (12, ey + 3), (13, ey + 2)], 'ink2')
        elif mood == 'yawn':
            pts(hd, [(9, ey), (10, ey), (14, ey), (15, ey)], 'ink2')
            pts(hd, [(8, ey - 1), (16, ey - 1)], 'ink2')
            pts(hd, [(11, ey + 1), (12, ey + 1), (13, ey + 1), (11, ey + 2), (13, ey + 2), (11, ey + 3), (12, ey + 3), (13, ey + 3)], 'ink2')
            pts(hd, [(12, ey + 2)], 'r1')
        elif mood == 'sleep':
            pts(hd, [(8, ey), (9, ey + 1), (10, ey + 1), (11, ey), (13, ey), (14, ey + 1), (15, ey + 1), (16, ey)], 'ink2')
            pts(hd, [(12, ey + 3)], 'ink2')
            pts(hd, [(8, ey + 2), (16, ey + 2)], 'g3')
        elif mood == 'joy':
            face(hd, CX, ey - 1, 3, 'joy', eh=2, my=ey + 2, blush='g3', bx=4)
        elif mood == 'open':
            face(hd, CX, ey - 1, 2, 'open', eh=2, my=ey + 2)
        else:
            face(hd, CX, ey - 1, 2, mood, eh=2, my=ey + 2, tear=tear, brow='g5')
    comp(im, hd)
    return im


def fern_frames():
    f = [seed_frame(('e4', 'e2')), sprout_frame()]
    f.append(_with_mound(fern(stage=2), small=True))
    f.append(fern(stage=3, mood='sleep'))
    f.append(fern(up=1.0, mood='open', bob=-1))
    f += [fern(sway=0), fern(sway=1, mood='sleepy'), fern(sway=0, mood='yawn', up=0.4), fern(sway=-1, mood='sleepy2')]
    f += [fern(up=0.8, mood='open', sway=1), fern(up=1.4, mood='joy', bob=-1), fern(up=0.8, mood='open', sway=-1), fern(up=1.4, mood='joy', bob=-1)]
    f += [fern(droop=0.8, mood='sad', sway=-1), fern(droop=1.0, mood='sad', tear=True)]
    f += [fern(droop=0.55, mood='sleep', bob=0)]
    return f


# ------------------------------------------------------------------ FLUGSVAMP
def mushroom(cap=0, dy=0, mood='shy', look=0, sq=0, stage=5, tear=False, tilt=0, icon=False):
    """cap = hattens förskjutning i y (minus = lyfter), dy = hela svampen, sq = hatten bredare/plattare."""
    im = L()
    st = L()
    s = 1.0 if stage >= 4 else (0.75 if stage == 3 else 0.5)
    top = int(round(FOOT - (8 if icon else 10) * s)) + dy
    hw = 4 if stage >= 4 else (3 if stage == 3 else 2)
    for y in range(top, FOOT + 1 + min(dy, 0)):
        w = hw + (1 if y >= FOOT + min(dy, 0) - 2 * s else 0)
        for x in range(CX - w, CX + w + 1):
            c = 'c2'
            if x >= CX + w - 1:
                c = 'c4' if x == CX + w else 'c3'
            if x == CX - w + 1 and y > top + 1:
                c = 'c1'
            px(st, x, y, c)
    yb = FOOT + min(dy, 0)
    px(st, CX - hw - 1, yb, CLEAR); px(st, CX + hw + 1, yb, CLEAR)
    for x in range(CX - hw, CX + hw + 1):
        px(st, x, yb, 'c3' if x < CX + hw - 1 else 'c4')
    # skuggan under hatten
    for x in range(CX - hw, CX + hw + 1):
        px(st, x, top, 'c4'); px(st, x, top + 1, 'c3' if x < CX + hw - 1 else 'c4')
    if stage >= 3:
        ey = top + (4 if stage >= 4 else 2)
        if stage == 3:
            face(st, CX, ey, 1, 'sleep', eh=1, ink='inkwarm')
        elif mood == 'shy':
            face(st, CX, ey, 2, 'smile', eh=2, ink='inkwarm', look=look, my=ey + 3)
            pts(st, [(CX - 4, ey + 2), (CX - 3, ey + 2), (CX + 3, ey + 2), (CX + 4, ey + 2)], 'p2')
        elif mood == 'peek':
            face(st, CX, ey, 2, 'o', eh=2, ink='inkwarm', look=look, my=ey + 3)
            pts(st, [(CX - 4, ey + 2), (CX - 3, ey + 2), (CX + 3, ey + 2), (CX + 4, ey + 2)], 'p2')
        else:
            face(st, CX, ey, 2, mood, eh=2, ink='inkwarm', look=look, my=ey + 3, tear=tear)
            pts(st, [(CX - 4, ey + 2), (CX - 3, ey + 2), (CX + 3, ey + 2), (CX + 4, ey + 2)], 'p2')
    comp(im, st, ink='inkwarm')
    # hatten
    hc = L()
    rx = (8.4 if stage >= 4 else (6.2 if stage == 3 else 4.0)) + sq
    ry = (7.6 if stage >= 4 else (5.6 if stage == 3 else 3.6)) - sq
    if icon:
        rx, ry = 6.6, 5.0
    by = top + cap               # hattens nedersta rad
    cy = by - 1.2
    for y in range(int(cy - ry - 1), by + 1):
        for x in range(0, 24):
            if y <= by - 1:
                ins = inell(x, y, CX + tilt * (by - y) * 0.12, cy, rx, ry)
            else:
                ins = abs(x - CX) <= rx - 1.4
            if not ins:
                continue
            ddx, ddy = (x - CX) / rx, (y - cy) / ry
            c = 'r1' if ddx + ddy * 1.2 > -0.75 else '#ff9a7c'
            if y >= by - 1 or ddx > 0.5 - (ddy + 1) * 0.25:
                c = 'r2'
            if y == by or ddx > 0.86 - (ddy + 1) * 0.2:
                c = 'r3'
            px(hc, x, y, c)
    if stage >= 4 and not icon:
        hl = [(7, -6), (8, -7), (9, -8), (6, -5), (6, -4), (7, -7)]
        dots = [(10, -6, 2, 2), (14, -8, 3, 2), (17, -4, 2, 2), (6, -3, 2, 2), (12, -3, 3, 2), (19, -2, 1, 1), (4, -1, 1, 1)]
    elif stage == 3 or icon:
        hl = [(8, -4), (9, -5)]
        dots = [(11, -5, 2, 2), (14, -3, 2, 1), (8, -2, 1, 1)]
    else:
        hl = [(10, -3)]
        dots = [(12, -3, 1, 1), (10, -1, 1, 1), (13, -1, 1, 1)]
    for x, y in hl:
        if 0 <= by + y < 32 and hc.getpixel((x, by + y))[3]:
            px(hc, x, by + y, 't1')
    for (x, y, w_, h_) in dots:
        for j in range(h_):
            for i in range(w_):
                xx, yy = x + i, by + y + j
                if 0 <= yy < 32 and hc.getpixel((xx, yy))[3]:
                    px(hc, xx, yy, 'c3' if (w_ > 1 and i == w_ - 1 and j == h_ - 1) else 'c1')
    comp(im, hc, ink='inkwarm')
    return im


def mushroom_frames():
    f = [seed_frame(('c2', 'c4')), sprout_frame()]
    f[1] = _with_mound(mushroom(stage=2), small=False)
    f[0] = seed_frame(('c1', 'c3'))
    f2 = _with_mound(mushroom(stage=3), small=True)
    f3 = mushroom(cap=1, sq=0.6, mood='blink')
    f4 = mushroom(cap=-2, dy=-1, sq=-0.5, mood='open')
    f = [f[0], f[1], f2, f3, f4]
    f += [mushroom(), mushroom(cap=1, sq=0.3, look=0), mushroom(mood='blink'), mushroom(cap=-1, mood='peek', look=1)]
    f += [mushroom(cap=-1, dy=-1, mood='open'), mushroom(cap=-2, dy=-3, sq=-0.4, mood='joy'),
          mushroom(cap=-1, dy=-1, mood='open'), mushroom(cap=0, dy=1, sq=0.8, mood='joy')]
    f += [mushroom(cap=0, dy=1, sq=0.3, mood='sad'), mushroom(cap=0, dy=2, sq=0.5, mood='sad', tear=True)]
    f += [mushroom(cap=0, dy=2, sq=0.6, mood='sleep')]
    return f


# ------------------------------------------------------------------ NÄCKROS
def lilypad(im, rx=9.6, seedling=False):
    pad = L()
    ell(pad, 11.5, 26.3, rx, 2.7 if rx > 6 else 2.0, 'g4', clip=(0, 0, 23, FOOT))
    ell(pad, 11.0, 25.6, rx - 1.6, 1.5 if rx > 6 else 1.0, 'g3', clip=(0, 0, 23, FOOT))
    for x in range(24):
        if pad.getpixel((x, FOOT))[3]:
            px(pad, x, FOOT, 'g5')
        if pad.getpixel((x, FOOT - 1))[3] and x > 11 + rx * 0.55:
            px(pad, x, FOOT - 1, 'g5')
    if rx > 6:
        # hack i bladet (näckrosbladets skåra) och ett par nerver
        pts(pad, [(18, 28), (17, 28), (18, 27)], CLEAR)
        pts(pad, [(5, 26), (6, 26), (16, 25), (17, 25)], 'g5')
        pts(pad, [(4, 25), (5, 25), (7, 24)], 'g2')
    comp(im, pad)


def lily(op=1.0, bob=0, mood='smile', stage=5, sway=0, tear=False, stam=False, look=0, nopad=False):
    im = L()
    if not nopad:
        lilypad(im, 9.6 if stage >= 4 else (7.5 if stage == 3 else 5.0))
    if stage == 2:
        b = L()
        ball(b, 11.5, 22.5, 2.2, 2.8, 'p1', 'g2', 'g3')
        pts(b, [(11, 19), (12, 19), (11, 20)], 'p2')
        comp(im, b)
        return im
    sc = 1.0 if stage >= 4 else 0.8
    bx, by = CX, 24 + bob
    ls = []
    def P(ang, ln, wd, hi, lo):
        a = math.radians(ang) * op + sway * 0.05
        tip = (bx + math.sin(a) * ln * sc, by - 1 - math.cos(a) * ln * sc)
        ctl = (bx + math.sin(a) * ln * sc * 0.55 + math.cos(a) * 0.0, by - 1 - math.cos(a) * ln * sc * 0.45)
        l = L(); leaf(l, (bx, by - 1), ctl, tip, wd * sc, hi, lo, taper=0.9); ls.append(l)
    P(-78, 10.5, 2.4, 'p3', 'p3'); P(78, 10.5, 2.4, 'p4', 'p4')
    P(-40, 12, 2.5, 'p2', 'p2'); P(40, 12, 2.5, 'p3', 'p3')
    P(0, 13, 2.5, 'p2', 'p2')
    P(-58, 9, 2.3, 'p1', 'p1'); P(58, 9, 2.3, 'p2', 'p2')
    hd = L()
    cy = by - 4.2
    ball(hd, bx, cy, 5.4 * sc, 4.6 * sc, 'c1', 'p1', 'p2', clip=(0, 0, 23, by))
    if stage >= 4:
        pts(hd, [(bx, int(cy - 5)), (bx - 1, int(cy - 4)), (bx, int(cy - 4)), (bx + 1, int(cy - 4))], 'p1')
    ls.append(hd)
    comp_soft(im, ls, inner='p4')
    ey = int(round(cy - 1.2))
    if stage == 3:
        face(im, bx, ey + 1, 2, 'sleep', eh=1, ink='inkwarm')
    else:
        face(im, bx, ey, 2, mood, eh=2, ink='inkwarm', my=ey + 3, tear=tear, blush='p3', bx=4, look=look, brow='p4')
    if stam:
        pts(im, [(bx - 6, int(cy - 9)), (bx + 6, int(cy - 9)), (bx, int(cy - 11)), (bx - 9, int(cy - 4)), (bx + 9, int(cy - 4))], 'y2')
    return im


def lily_frames():
    f0 = L(); lilypad(f0, 4.0)
    s_ = L(); pts(s_, [(11, 24), (12, 24), (11, 25), (12, 25), (11, 23)], 'e3'); pts(s_, [(11, 24)], 'e1'); comp(f0, s_, ink='inkwarm')
    f1 = L(); lilypad(f1, 5.0)
    s_ = L(); pts(s_, [(11, 25), (11, 24), (11, 23), (12, 25)], 'g3'); pts(s_, [(9, 21), (10, 21), (9, 22), (10, 22), (10, 23)], 'g2')
    pts(s_, [(13, 21), (14, 21), (12, 22), (13, 22), (14, 22)], 'g3'); comp(f1, s_)
    f = [f0, f1, lily(stage=2), lily(stage=3, op=0.35), lily(op=1.3, bob=-2, mood='open')]
    f += [lily(op=1.0), lily(op=1.08, sway=1), lily(op=1.0, mood='blink'), lily(op=0.92, sway=-1)]
    f += [lily(op=1.2, bob=-1, mood='open'), lily(op=1.32, bob=-2, mood='joy', stam=True), lily(op=1.2, bob=-1, mood='open'), lily(op=1.05, bob=0, mood='joy', stam=True)]
    f += [lily(op=1.3, bob=1, mood='sad'), lily(op=1.38, bob=1, mood='sad', tear=True)]
    f += [lily(op=0.45, bob=0, mood='sleep')]
    return f


# ------------------------------------------------------------------ ORKIDÉ
def orchid_bloom(im, cx, cy, mood='prim', spread=0.0, look=0, tear=False, closed=False):
    ls = []
    if closed:
        l = L(); ball(l, cx, cy, 2.8, 3.8, 'v1', 'v2', 'v3'); pts(l, [(cx, cy - 4)], 'v1'); ls.append(l)
        comp_soft(im, ls, inner='v3')
        face(im, cx, cy, 1, 'sleep', eh=1, ink='ink2', my=cy + 2)
        return
    sp = spread
    l = L(); ball(l, cx, cy - 4.8 - sp, 2.3, 3.0, 'v1', 'v2', 'v3'); ls.append(l)
    l = L(); ball(l, cx - 3.4 - sp, cy + 3.8 + sp * 0.5, 2.3, 2.6, 'v1', 'v2', 'v3'); ls.append(l)
    l = L(); ball(l, cx + 3.4 + sp, cy + 3.8 + sp * 0.5, 2.3, 2.6, 'v2', 'v2', 'v3'); ls.append(l)
    l = L(); ball(l, cx - 4.6 - sp, cy - 0.8, 3.6, 3.4, 'white', 'p1', 'p2'); ls.append(l)
    l = L(); ball(l, cx + 4.6 + sp, cy - 0.8, 3.6, 3.4, 'p1', 'p1', 'p2'); ls.append(l)
    l = L(); pts(l, [(cx - 1, cy + 4), (cx, cy + 4), (cx + 1, cy + 4), (cx, cy + 5), (cx - 1, cy + 3), (cx + 1, cy + 3), (cx, cy + 3)], 'p3')
    px(l, cx, cy + 4, 'y3'); ls.append(l)
    l = L(); ball(l, cx, cy, 4.2, 3.8, 'white', 'c1', 'p1', hl=False); ls.append(l)
    comp_soft(im, ls, inner='p4')
    ey = cy - 1
    ink = 'inkblue'
    if mood == 'prim':          # fin i kanten: ögonfransar och liten snörpt mun
        face(im, cx, ey, 2, 'sleep', eh=2, ink=ink, look=look)
        pts(im, [(cx + d_ + look, ey + e_) for d_ in (-3, -2, 2, 3) for e_ in (0, 1)], ink)
        pts(im, [(cx - 3 + look, ey), (cx + 2 + look, ey)], 'white')
        pts(im, [(cx - 4 + look, ey - 1), (cx + 4 + look, ey - 1)], ink)
        px(im, cx, ey + 3, 'r2')
    elif mood == 'blink':
        pts(im, [(cx - 3, ey + 1), (cx - 2, ey + 1), (cx + 2, ey + 1), (cx + 3, ey + 1), (cx - 3, ey), (cx + 3, ey)], ink)
        px(im, cx, ey + 3, 'r2')
    elif mood == 'sleep':
        pts(im, [(cx - 3, ey + 1), (cx - 2, ey + 1), (cx + 2, ey + 1), (cx + 3, ey + 1), (cx - 3, ey + 2), (cx + 3, ey + 2)], ink)
        px(im, cx, ey + 3, ink)
    elif mood in ('open', 'joy'):
        if mood == 'joy':
            pts(im, [(cx - 3, ey + 1), (cx - 2, ey), (cx - 1, ey + 1), (cx + 1, ey + 1), (cx + 2, ey), (cx + 3, ey + 1)], ink)
        else:
            pts(im, [(cx - 2, ey), (cx - 2, ey + 1), (cx + 2, ey), (cx + 2, ey + 1), (cx - 3, ey - 1), (cx + 3, ey - 1)], ink)
        pts(im, [(cx - 1, ey + 3), (cx, ey + 3), (cx + 1, ey + 3)], ink); px(im, cx, ey + 4, 'r1')
    elif mood == 'sad':
        pts(im, [(cx - 3, ey), (cx - 2, ey + 1), (cx + 3, ey), (cx + 2, ey + 1)], ink)
        pts(im, [(cx - 1, ey + 4), (cx, ey + 3), (cx + 1, ey + 4)], ink)
        if tear:
            pts(im, [(cx + 3, ey + 2)], 'b4')


def orchid(hx=0, hy=0, mood='prim', stage=5, spread=0.0, look=0, tear=False, bud=0):
    im = L()
    SX = 17
    # stödpinne
    if stage >= 3:
        st = L()
        top = 4 if stage >= 4 else 9
        for y in range(top, FOOT + 1):
            px(st, SX, y, 'e2' if y % 5 else 'e3')
        px(st, SX, top, 'e1')
        comp(im, st, ink='inkwarm')
    # bladen vid foten
    sc = 1.0 if stage >= 3 else 0.7
    l1 = L(); leaf(l1, (14, FOOT), (10, FOOT - 6 * sc), (14 - 9 * sc, FOOT - 1.5 * sc), 1.9 * sc, 'g3', 'g5', 'g4')
    l2 = L(); leaf(l2, (16, FOOT), (19, FOOT - 6 * sc), (15 + 7.5 * sc, FOOT - 2 * sc), 1.8 * sc, 'g4', 'g6', 'g5')
    comp(im, l2, l1)
    if stage == 2:
        s_ = L(); stem(s_, (15, FOOT), (15, 24), (15, 21), w=1); pts(s_, [(15, 20), (14, 20), (15, 19)], 'g2'); comp(im, s_)
        return im
    bcx, bcy = 9 + hx, (11 if stage >= 4 else 15) + hy
    sl = L()
    if stage >= 4:
        stem(sl, (15, FOOT), (16, 16), (16, 7 + hy * 0.3), w=1, ca='g4')
        stem(sl, (16, 7 + hy * 0.3), (15, 2 + hy * 0.5), (bcx, bcy - 6), w=1, ca='g4')
        # liten knopp på en egen kvist
        stem(sl, (17, 17), (19, 16), (20, 14), w=1, ca='g4')
        if bud:
            pts(sl, [(20, 11), (21, 11), (19, 12), (20, 12), (21, 12), (22, 12), (20, 13), (21, 13)], 'p2'); pts(sl, [(20, 12)], 'y2'); pts(sl, [(19, 12), (20, 11)], 'p1')
        else:
            pts(sl, [(20, 11), (20, 12), (21, 12), (20, 13), (21, 13), (21, 11)], 'v2'); pts(sl, [(20, 11), (20, 12)], 'v1')
        # snöre runt pinnen
        comp(im, sl)
        pts(im, [(16, 15), (17, 15), (18, 15)], 'c2')
    else:
        stem(sl, (15, FOOT), (16, 20), (15, 13), w=1, ca='g4')
        stem(sl, (15, 13), (13, 10), (bcx + 1, bcy - 3), w=1, ca='g4')
        comp(im, sl)
        pts(im, [(16, 18), (17, 18), (18, 18)], 'c2')
    orchid_bloom(im, bcx, bcy, mood, spread, look, tear, closed=(stage == 3))
    return im


def orchid_frames():
    f = [seed_frame(('e2', 'e4')), sprout_frame(), _with_mound(orchid(stage=2), small=True), orchid(stage=3),
         orchid(hy=-1, spread=0.5, mood='open', bud=1)]
    f += [orchid(), orchid(hy=1), orchid(mood='blink'), orchid(hy=0, hx=1, look=0)]
    f += [orchid(hy=-1, spread=0.4, mood='open', bud=1), orchid(hy=-2, spread=0.5, mood='joy', bud=1),
          orchid(hy=-1, spread=0.4, mood='open', bud=1), orchid(hy=0, spread=0.5, mood='joy', bud=1)]
    f += [orchid(hy=3, hx=1, mood='sad'), orchid(hy=4, hx=1, mood='sad', tear=True)]
    f += [orchid(hy=2, mood='sleep')]
    return f


# ------------------------------------------------------------------ KAKTUS
def cactus(arm=0.0, mood='tough', bob=0, fl=1.0, stage=5, sq=0.0, tear=False, look=0, arms=True):
    im = L()
    sc = 1.0 if stage >= 4 else (0.72 if stage == 3 else 0.5)
    rx, ry = 6.7 * sc + sq, 9.0 * sc - sq
    cy = FOOT - ry + 0.6 + bob * 0  # foten står kvar
    top = int(round(cy - ry))
    # armarna (bakom kroppen)
    if stage >= 3 and arms:
        ar = L()
        def arm_(side, ay, ln):
            x0 = CX + side * int(rx)
            x1 = x0 + side * 3
            for x in range(min(x0, x1), max(x0, x1) + 1):
                px(ar, x, ay, 'g4'); px(ar, x, ay + 1, 'g5')
            up = int(round(2 + ln)) if arm >= 0 else -2
            ys = range(ay - up, ay + 2) if up > 0 else range(ay, ay + 4)
            for y in ys:
                px(ar, x1, y, 'g3' if side < 0 else 'g5'); px(ar, x1 - side, y, 'g4')
            tipy = min(ys) if up > 0 else max(ys)
            px(ar, x1, tipy, 'g2' if side < 0 else 'g4')
            px(ar, x1 + (0 if side < 0 else 0), tipy + (1 if up > 0 else -1), 'c1')
        a = arm if stage >= 4 else 0
        arm_(-1, int(cy + 1 - (a > 0) * 1), 1 + a * 2)
        arm_(1, int(cy - 2 - (a > 0) * 1), 1 + a * 2)
        comp(im, ar)
    bd = L()
    for y in range(top - 1, FOOT + 1):
        for x in range(24):
            ddx, ddy = abs(x - CX) / rx, abs(y - cy) / ry
            if ddx ** 2.6 + ddy ** 2.6 <= 1.0:
                sx = (x - CX) / rx
                c = 'g4'
                if sx < -0.45:
                    c = 'g3'
                if sx > 0.5:
                    c = 'g5'
                if y == FOOT:
                    c = 'g5'
                px(bd, x, y, c)
    # blänk och åsar
    for y in range(top + 2, top + int(ry * 1.1)):
        if bd.getpixel((CX - int(rx) + 1, y))[3]:
            px(bd, CX - int(rx) + 1, y, 'g2')
    if stage >= 4:
        for y in list(range(top + 1, top + 4)) + list(range(FOOT - 3, FOOT)):
            for x in (CX - 2, CX + 2):
                if bd.getpixel((x, y))[3]:
                    px(bd, x, y, 'g5' if x > CX else 'g3')
        for x, y in [(CX - 4, top + 3), (CX + 4, top + 2), (CX - 4, FOOT - 3), (CX + 3, FOOT - 2), (CX, top + 1), (CX + 5, cy + 3)]:
            if bd.getpixel((int(x), int(y)))[3]:
                px(bd, int(x), int(y), 'c1')
    comp(im, bd)
    # blomman på huvudet
    if stage >= 3:
        fw = L()
        fx_, fy_ = CX + 1, top - 1
        if stage == 3:
            pts(fw, [(fx_, fy_), (fx_, fy_ - 1), (fx_ + 1, fy_)], 'p2'); px(fw, fx_, fy_ - 1, 'p1')
        elif fl < 0.6:      # slokar
            pts(fw, [(fx_ + 1, fy_), (fx_ + 2, fy_), (fx_ + 2, fy_ + 1), (fx_ + 3, fy_ + 1), (fx_ + 3, fy_ + 2)], 'p3'); pts(fw, [(fx_ + 1, fy_)], 'p2')
        else:
            r = 1 if fl <= 1.0 else 2
            pts(fw, [(fx_ - 2, fy_ - 1), (fx_ + 2, fy_ - 1), (fx_ - 1, fy_), (fx_, fy_), (fx_ + 1, fy_), (fx_ - 2, fy_), (fx_ + 2, fy_)], 'p2')
            pts(fw, [(fx_ - 1, fy_ - 2), (fx_, fy_ - 2), (fx_ + 1, fy_ - 2), (fx_ - 1, fy_ - 1), (fx_ + 1, fy_ - 1)], 'p2')
            pts(fw, [(fx_ - 2, fy_ - 1), (fx_ - 1, fy_ - 2)], 'p1'); pts(fw, [(fx_ + 2, fy_), (fx_ + 1, fy_)], 'p3')
            px(fw, fx_, fy_ - 1, 'y2')
            if r == 2:
                pts(fw, [(fx_ - 3, fy_ - 1), (fx_ + 3, fy_ - 1), (fx_, fy_ - 3), (fx_ - 2, fy_ - 2), (fx_ + 2, fy_ - 2)], 'p2')
                pts(fw, [(fx_ - 3, fy_ - 1), (fx_ - 2, fy_ - 2)], 'p1')
        comp(im, fw)
        # ansiktet
        ey = int(cy - 3) if stage >= 4 else int(cy - 1)
        if stage == 3:
            face(im, CX, ey, 2, 'sleep', eh=1)
        elif mood in ('tough', 'blink'):
            if mood == 'blink':
                pts(im, [(CX - 3, ey + 1), (CX - 2, ey + 1), (CX + 2, ey + 1), (CX + 3, ey + 1)], 'ink2')
            else:
                pts(im, [(CX + d_ + look, ey + e_) for d_ in (-3, -2, 2, 3) for e_ in (0, 1)], 'ink2'); pts(im, [(CX - 3 + look, ey), (CX + 2 + look, ey)], 'white')
            pts(im, [(CX - 3, ey - 2), (CX - 2, ey - 2), (CX + 3, ey - 2), (CX + 2, ey - 2)], 'ink2')   # raka, bestämda ögonbryn
            pts(im, [(CX - 1, ey + 3), (CX, ey + 4), (CX + 1, ey + 4), (CX + 2, ey + 3)], 'ink2')        # snett leende
            pts(im, [(CX - 4, ey + 2), (CX + 4, ey + 2)], 'g2')
        elif mood in ('open', 'joy'):
            face(im, CX, ey, 2, mood, eh=2, blush='g2', bx=4)
            pts(im, [(CX - 3, ey - 3), (CX - 2, ey - 3), (CX + 3, ey - 3), (CX + 2, ey - 3)], 'ink2')
        elif mood == 'sad':
            face(im, CX, ey, 2, 'sad', eh=2, tear=tear, slant=True)
        elif mood == 'sleep':
            face(im, CX, ey, 2, 'sleep', eh=2)
            pts(im, [(CX - 3, ey - 1), (CX - 2, ey - 1), (CX + 3, ey - 1), (CX + 2, ey - 1)], 'g5')
    return im


def cactus_frames():
    f = [seed_frame(('e1', 'e3')), sprout_frame(), _with_mound(cactus(stage=2), small=True), cactus(stage=3),
         cactus(arm=1, mood='open', sq=-0.5, fl=1.5)]
    f += [cactus(), cactus(sq=0.25), cactus(mood='blink'), cactus(sq=-0.25, look=0)]
    f += [cactus(arm=1, mood='open', fl=1.5), cactus(arm=1, mood='joy', sq=-0.5, fl=1.5), cactus(arm=1, mood='open', fl=1.5), cactus(arm=0.5, mood='joy', sq=0.5, fl=1.5)]
    f += [cactus(arm=-1, mood='sad', sq=0.3, fl=0.5), cactus(arm=-1, mood='sad', sq=0.5, fl=0.5, tear=True)]
    f += [cactus(arm=-1, mood='sleep', sq=0.4)]
    return f


# ------------------------------------------------------------------ TULPAN
TULIP = ["..L...R...D..",
         ".LRR.LRR.RDD.",
         "LLRRKRRRKRRDD",
         "LRRRKRRRKRRDD",
         "LRRRKRRRKRRDD",
         "LRRRRKRKRRRDD",
         "LRRRRRRRRRRDD",
         "LRRRRRRRRRDDD",
         ".RRRRRRRRRDD.",
         ".RRRRRRRRDDD.",
         "..RRRRRRDDD..",
         "...DDDDDDD..."]
TULIP_BUD = ["....L....",
             "...LRR...",
             "..LRRRD..",
             ".GLRRRDG.",
             ".GLRKRDH.",
             "GGLRKRDHH",
             "GGGRKRHHH",
             "GGGGRHHHH",
             ".GGGGHHH.",
             "..GGHHH.."]


def tulip(hx=0, hy=9, tilt=0, mood='curious', look=0, lf=0.0, stage=5, tear=False, wide=0):
    im = L()
    hcx = CX + hx
    sc = 1.0 if stage >= 4 else (0.8 if stage == 3 else 0.5)
    back = L()
    stem(back, (11, FOOT), (11, (FOOT + hy) / 2 + 3), (hcx - 0.5, hy + 4))
    l1 = L(); leaf(l1, (10, FOOT), (5 - lf * 2, FOOT - 6 * sc), (6 - lf * 5, FOOT - (13 - abs(lf) * 5) * sc), 1.8 * sc, 'g2', 'g4', 'g3')
    l2 = L(); leaf(l2, (13, FOOT), (19 + lf * 2, FOOT - 6 * sc), (18 + lf * 5, FOOT - (11.5 - abs(lf) * 5) * sc), 1.8 * sc, 'g3', 'g5', 'g4')
    comp(im, l2, back, l1)
    hd = L()
    leg = {'L': 't2', 'R': 'r1', 'D': 'r2', 'K': 'r2', 'G': 'g3', 'H': 'g4'}
    if stage == 2:
        ball(hd, hcx - 0.5, hy, 1.8, 2.4, 'g1', 'g3', 'g4')
    elif stage == 3:
        grid(hd, hcx - 4, hy - 5, TULIP_BUD, leg)
        comp(im, hd)
        face(im, hcx, hy + 1, 1, 'sleep', eh=1, my=hy + 3)
        return im
    else:
        rows = TULIP
        for j, row in enumerate(rows):
            sh = int(round(tilt * (6 - j) / 5.0))
            for i, ch in enumerate(row):
                if ch == '.':
                    continue
                x = hcx - 6 + i + sh
                if wide and j < 5:        # kronbladen slår ut lite
                    x += -1 if i < 4 else (1 if i > 8 else 0)
                px(hd, x, hy - 6 + j, leg[ch])
                if wide and j < 5 and i in (4, 8):
                    px(hd, x + (1 if i == 4 else -1), hy - 6 + j, 'r1')
        pts(hd, [(hcx - 4 + int(round(tilt * 0.6)), hy - 3), (hcx - 4 + int(round(tilt * 0.4)), hy - 2)], 'y1' if False else 't1')
    comp(im, hd)
    if stage >= 4:
        ey = hy - 1
        fx = hcx + int(round(tilt * 0.4))
        if mood == 'curious':       # stora nyfikna ögon med blänk
            for sx in (-3, 2):
                pts(im, [(fx + sx, ey), (fx + sx + 1, ey), (fx + sx, ey + 1), (fx + sx + 1, ey + 1)], 'ink2')
                px(im, fx + sx + (1 if look > 0 else 0), ey, 'white')
            if look:
                pts(im, [(fx, ey + 3), (fx, ey + 4)], 'ink2')
            else:
                pts(im, [(fx - 1, ey + 3), (fx, ey + 4), (fx + 1, ey + 3)], 'ink2')
        elif mood == 'blink':
            pts(im, [(fx - 3, ey + 1), (fx - 2, ey + 1), (fx + 2, ey + 1), (fx + 3, ey + 1), (fx - 1, ey + 3), (fx, ey + 4), (fx + 1, ey + 3)], 'ink2')
        elif mood in ('open', 'joy'):
            if mood == 'joy':
                pts(im, [(fx - 4, ey + 1), (fx - 3, ey), (fx - 2, ey + 1), (fx + 2, ey + 1), (fx + 3, ey), (fx + 4, ey + 1)], 'ink2')
            else:
                for sx in (-3, 2):
                    pts(im, [(fx + sx, ey), (fx + sx + 1, ey), (fx + sx, ey + 1), (fx + sx + 1, ey + 1)], 'ink2')
                    px(im, fx + sx, ey, 'white')
            pts(im, [(fx - 1, ey + 3), (fx, ey + 3), (fx + 1, ey + 3), (fx - 1, ey + 4), (fx + 1, ey + 4), (fx, ey + 5)], 'ink2')
            px(im, fx, ey + 4, 'y2')
        elif mood == 'sad':
            face(im, fx, ey, 2, 'sad', eh=2, tear=tear, my=ey + 3, slant=True)
        elif mood == 'sleep':
            pts(im, [(fx - 3, ey + 1), (fx - 2, ey + 1), (fx + 2, ey + 1), (fx + 3, ey + 1), (fx, ey + 3)], 'ink2')
    return im


def tulip_frames():
    f = [seed_frame(('e3', 'e5')), sprout_frame(), _with_mound(tulip(hy=20, stage=2), small=True), tulip(hy=13, stage=3),
         tulip(hy=7, mood='open', lf=-0.3, wide=1)]
    f += [tulip(), tulip(hx=1, tilt=1, look=1), tulip(mood='blink'), tulip(hx=-1, tilt=-1, look=-1)]
    f += [tulip(hy=8, mood='open', lf=-0.3, tilt=1), tulip(hy=7, mood='joy', lf=-0.5, wide=1), tulip(hy=8, mood='open', lf=-0.3, tilt=-1), tulip(hy=7, mood='joy', lf=-0.5, wide=1)]
    f += [tulip(hy=13, hx=2, tilt=0, mood='sad', lf=0.6), tulip(hy=14, hx=2, tilt=0, mood='sad', lf=0.8, tear=True)]
    f += [tulip(hy=12, hx=1, tilt=1, mood='sleep', lf=0.4)]
    return f


PLANTS = [('sunflower', sunflower_frames), ('fern', fern_frames), ('mushroom', mushroom_frames),
          ('lily', lily_frames), ('orchid', orchid_frames), ('cactus', cactus_frames), ('tulip', tulip_frames)]

if __name__ == '__main__':
    import sys
    only = sys.argv[1:]
    for name, fn in PLANTS:
        if only and name not in only:
            continue
        fr = fn()
        assert len(fr) == 16, (name, len(fr))
        for i_, f_ in enumerate(fr):
            assert f_.size == (24, 32)
        save(strip(fr), 'plants/plant_%s.png' % name)
        strip_preview('b_plant_%s' % name, fr, scale=6, perrow=8)
        strip_preview('b_zoom_%s' % name, [fr[i] for i in (4, 5, 6, 10, 13, 15)], scale=8, perrow=6)
        print(name, 'ok')
