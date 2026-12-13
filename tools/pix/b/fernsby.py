# -*- coding: utf-8 -*-
"""B2. Fru Fernsby: remsa 32x48 (idle talk water cheer think walk) och fyra porträtt 40x40."""
from lib import *

FW, FH = 32, 48
X0 = 13          # figurens mittkolumn (kannan hänger till höger om henne)
GY = 46          # nedersta fyllda raden; konturen hamnar på rad 47

CAN_LEVEL = ["...hhh....",
             "..h...h...",
             "..h...h..r",
             ".lBBBBd.rr",
             ".lBBBBdss.",
             ".lBBBBds..",
             ".lBBBBd...",
             ".lBBBBd...",
             "..bbbb...."]
CAN_T1 = ["....hh....",
          "..hh..h...",
          ".lB...h...",
          ".lBBBBh...",
          "lBBBBBd...",
          ".BBBBBds..",
          ".bBBBBdss.",
          "..bBBd..sr",
          "...bb...rr"]
CAN_T2 = [".....hh...",
          "...hh..h..",
          "..lB...h..",
          ".lBBB.h...",
          ".lBBBBd...",
          ".lBBBBd...",
          "..BBBBds..",
          "..bBBBds..",
          "...bbd.sr.",
          ".......rr."]
CANS = {'level': (CAN_LEVEL, 4, 0), 't1': (CAN_T1, 5, 0), 't2': (CAN_T2, 6, 0)}   # (rutnät, greppets x, y)
CLEG = {'h': 'b5', 'l': 'b2', 'B': 'b3', 'd': 'b5', 'b': 'b4', 's': 'b4', 'r': 'i2'}

BOOT_F = [".444.", ".434.", "44344", "43444", "55555"]
BOOT_S = [".444..", ".434..", ".4444.", "434444", "555555"]
BLEG = {'3': 'e3', '4': 'e4', '5': 'e5'}


def arm(l, sx, sy, hx, hy, bend=None):
    """Ärm (kräm) från axeln till handen, och en liten hand."""
    P_ = bez((sx, sy), bend or ((sx + hx) / 2, (sy + hy) / 2), (hx, hy), 24)
    for x, y, t in P_[:-3]:
        xi, yi = int(round(x)), int(round(y))
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            px(l, xi + dx, yi + dy, 'c2')
    for x, y, t in P_[:-3]:
        xi, yi = int(round(x)), int(round(y))
        px(l, xi + 1, yi + 1, 'c4') if False else None
        px(l, xi, yi + 1, 'c3')
    hxi, hyi = int(round(hx)), int(round(hy))
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        px(l, hxi + dx, hyi + dy, 'k2')
    px(l, hxi, hyi, 'k1'); px(l, hxi - 1, hyi, 'k1')


def fernsby(dy=0, hdx=0, hdy=0, eyes='open', mouth='smile', fdx=0, look=(0, 0),
            lh=None, rh=None, lbend=None, rbend=None, can='level', canoff=(0, 0), legs=((0, 0), (0, 0)), side=False,
            water=None, jump=0, hat_dy=0, squash=0, lfront=False):
    """En bildruta. dy = kroppen (plus = ner), jump = hela figuren upp, lh/rh = händernas läge (vänster/höger i bild)."""
    im = new(FW, FH)
    J = -jump
    by = dy + J          # kroppens förskjutning
    hy_ = by + hdy       # huvudets
    hx_ = X0 + hdx
    lh = lh or (X0 - 9, 33)
    rh = rh or (X0 + 10, 30)
    lhp = (lh[0], lh[1] + by); rhp = (rh[0], rh[1] + by)

    # --- hårknuten (bakom allt)
    bun = new(FW, FH)
    bxn = hx_ + (-8 if side else 8)
    ball(bun, bxn, 16.5 + hy_, 2.6, 2.6, 'h1', 'h2', 'h3')
    comp(im, bun, ink='inkwarm')

    # --- benen och stövlarna
    lg = new(FW, FH)
    for i, (ox, lift) in enumerate(legs):
        bx = X0 - 6 + i * 7 + ox
        yb = GY - lift + J
        grid(lg, bx, yb - 4, BOOT_S if side else BOOT_F, BLEG)
        for y in range(40 + by, yb - 4):
            pts(lg, [(bx + 1, y), (bx + 2, y), (bx + 3, y)], 'c3')
    comp(im, lg, ink='inkwarm')

    # --- kroppen: terrakottafärgad klänning, grönt förkläde
    bd = new(FW, FH)
    cy = 31.5 + by
    rx, ry = 8.3 + squash, 10.2 - squash
    top, bot = int(22 + by + squash), 41 + by
    for y in range(top, bot + 1):
        for x in range(FW):
            ddx, ddy = abs(x - X0) / rx, abs(y - cy) / ry
            if ddx ** 2.4 + ddy ** 2.4 > 1.0:
                continue
            sx = (x - X0) / rx
            c = 't3'
            if sx < -0.55:
                c = 't2'
            if sx > 0.5:
                c = 't4'
            if y >= bot - 1:
                c = 't4' if sx < 0.5 else 't5'
            px(bd, x, y, c)
    # förklädet
    for y in range(top + 1, bot - 1):
        t = y - (top + 1)
        hw = 3 if t < 5 else (6 if t < 14 else 5)
        if t == 5:
            hw = 5
        for x in range(X0 - hw, X0 + hw + 1):
            if not bd.getpixel((x, y))[3]:
                continue
            c = 'g4'
            if x == X0 - hw:
                c = 'g3'
            if x >= X0 + hw - 1:
                c = 'g5'
            if y == bot - 2:
                c = 'g5'
            px(bd, x, y, c)
    # midjeband, ficka med en liten grodd, krage
    wy = top + 6
    for x in range(X0 - 7, X0 + 8):
        if bd.getpixel((x, wy))[3]:
            px(bd, x, wy, 'g5' if abs(x - X0) <= 5 else 'g6')
    for x in range(X0 - 2, X0 + 3):
        px(bd, x, wy + 5, 'g5'); px(bd, x, wy + 9, 'g5')
    for y in range(wy + 5, wy + 10):
        px(bd, X0 - 3, y, 'g5'); px(bd, X0 + 3, y, 'g6')
    for x in range(X0 - 2, X0 + 3):
        for y in range(wy + 6, wy + 9):
            px(bd, x, y, 'g3')
    pts(bd, [(X0, wy + 4), (X0, wy + 3), (X0 + 1, wy + 2), (X0 - 1, wy + 3)], 'g1')
    pts(bd, [(X0 - 2, top), (X0 - 1, top), (X0, top), (X0 + 1, top), (X0 + 2, top), (X0 - 1, top + 1), (X0, top + 1), (X0 + 1, top + 1)], 'c1')
    pts(bd, [(X0 - 3, top + 1), (X0 + 3, top + 1), (X0 - 3, top), (X0 + 3, top)], 'g5')
    comp(im, bd, ink='inkwarm')

    # --- bakre armen (vänster i bild)
    al = new(FW, FH)
    arm(al, X0 - 6, 25 + by, lhp[0], lhp[1], lbend and (lbend[0], lbend[1] + by))
    if not lfront:
        comp(im, al, ink='inkwarm')

    # --- huvudet: hår, ansikte
    hr = new(FW, FH)
    hcy = 15.5 + hy_
    ball(hr, hx_, hcy - 0.5, 7.3, 6.2, 'h1', 'h1', 'h2')
    comp(im, hr, ink='inkwarm')
    hd = new(FW, FH)
    ball(hd, hx_ + fdx * 0.5, hcy + 1.2, 6.2, 5.6, 'k1', 'k1', 'k2')
    im.alpha_composite(hd)
    # hårtestar vid tinningarna
    pts(im, [(hx_ - 6, int(hcy) - 1), (hx_ - 6, int(hcy)), (hx_ + 6, int(hcy) - 1), (hx_ + 6, int(hcy))], 'h2')

    # --- glasögon, ögon, kinder, mun
    fx = hx_ + fdx
    g0 = int(hcy)                          # glasögonens övre rad
    for sgn in (-1, 1):
        x0 = fx + (-5 if sgn < 0 else 2)
        ring = [(x0 + 1, g0), (x0 + 2, g0), (x0, g0 + 1), (x0 + 3, g0 + 1), (x0, g0 + 2), (x0 + 3, g0 + 2), (x0 + 1, g0 + 3), (x0 + 2, g0 + 3)]
        for (x, y) in [(x0 + 1, g0 + 1), (x0 + 2, g0 + 1), (x0 + 1, g0 + 2), (x0 + 2, g0 + 2)]:
            px(im, x, y, 'b1')
        ex = x0 + (2 if sgn < 0 else 1) + look[0]
        ex = max(x0 + 1, min(x0 + 2, ex))
        if eyes == 'open':
            px(im, ex, g0 + 1 + max(0, look[1]), 'ink2'); px(im, ex, g0 + 2 if look[1] >= 0 else g0 + 1, 'ink2')
        elif eyes == 'blink':
            px(im, x0 + 1, g0 + 2, 'ink2'); px(im, x0 + 2, g0 + 2, 'ink2')
        elif eyes == 'happy':
            px(im, x0 + 1, g0 + 2, 'ink2'); px(im, x0 + 2, g0 + 2, 'ink2')
            px(im, x0 + 1, g0 + 1, 'k1'); px(im, x0 + 2, g0 + 1, 'k1')
            px(im, x0 + 1 if sgn > 0 else x0 + 2, g0 + 1, 'ink2')
        elif eyes == 'up':
            px(im, ex, g0 + 1, 'ink2')
        pts(im, ring, 'y5')
    pts(im, [(fx - 1, g0 + 1), (fx, g0 + 1), (fx + 1, g0 + 1)], 'y5')     # bågen över näsan
    px(im, fx, g0 + 3, 'k3'); px(im, fx, g0 + 2, 'k2')                         # näsan
    pts(im, [(fx - 5, g0 + 4), (fx - 4, g0 + 4), (fx + 4, g0 + 4), (fx + 5, g0 + 4)], 't1')   # kinder
    my = g0 + 5
    if mouth == 'smile':
        pts(im, [(fx - 1, my), (fx, my), (fx + 1, my), (fx - 2, my - 1), (fx + 2, my - 1)], 't5')
    elif mouth == 'open':
        pts(im, [(fx - 1, my - 1), (fx, my - 1), (fx + 1, my - 1), (fx - 1, my), (fx + 1, my), (fx, my + 1)], 't6'); px(im, fx, my, 'r1')
    elif mouth == 'small':
        pts(im, [(fx - 1, my), (fx, my)], 't5')
    elif mouth == 'o':
        pts(im, [(fx, my - 1), (fx, my)], 't6')
    elif mouth == 'big':
        pts(im, [(fx - 2, my - 1), (fx - 1, my - 1), (fx, my - 1), (fx + 1, my - 1), (fx + 2, my - 1), (fx - 1, my), (fx, my), (fx + 1, my)], 't6')
        pts(im, [(fx - 1, my), (fx, my), (fx + 1, my)], 'r1'); pts(im, [(fx - 1, my + 1), (fx, my + 1), (fx + 1, my + 1)], 't6')
    elif mouth == 'hm':
        pts(im, [(fx, my), (fx + 1, my), (fx + 2, my - 1)], 't5')

    # --- halmhatten
    ht = new(FW, FH)
    hty = hy_ + hat_dy - 1
    ell(ht, hx_, 11.2 + hty, 5.6, 4.6, 'y2', clip=(0, 0, FW - 1, int(11 + hty)))
    for y in range(int(5 + hty), int(12 + hty)):
        for x in range(FW):
            if ht.getpixel((x, y))[3]:
                if x - hx_ >= 3:
                    px(ht, x, y, 'y3')
                elif x - hx_ <= -3 and y < 9 + hty:
                    px(ht, x, y, 'y1')
    for x in range(hx_ - 5, hx_ + 6):          # hattband
        px(ht, x, int(10 + hty), 't3' if x < hx_ + 3 else 't4'); px(ht, x, int(11 + hty), 't4' if x < hx_ + 3 else 't5')
    ell(ht, hx_, 12.6 + hty, 9.6, 1.6, 'y3')
    for x in range(hx_ - 9, hx_ + 10):
        if ht.getpixel((x, int(12 + hty)))[3]:
            px(ht, x, int(12 + hty), 'y2' if x < hx_ + 5 else 'y3')
        if ht.getpixel((x, int(13 + hty)))[3]:
            px(ht, x, int(13 + hty), 'y4')
    pts(ht, [(hx_ - 2, int(7 + hty)), (hx_ + 1, int(8 + hty)), (hx_ - 6, int(12 + hty)), (hx_ + 2, int(12 + hty))], 'y3')
    # liten blomma i hattbandet
    pts(ht, [(hx_ - 5, int(10 + hty)), (hx_ - 4, int(9 + hty)), (hx_ - 3, int(10 + hty)), (hx_ - 4, int(11 + hty))], 'p2'); px(ht, hx_ - 4, int(10 + hty), 'y1')
    comp(im, ht, ink='inkwarm')

    # --- kannan och den främre armen (höger i bild)
    if can:
        rows, gx, gy = CANS[can]
        cn = new(FW, FH)
        grid(cn, rhp[0] - gx + canoff[0], rhp[1] - gy + canoff[1], rows, CLEG)
        comp(im, cn, ink='inkblue')
    if water:
        for (x, y, c) in water:
            px(im, x, y + by, c)
    if lfront:
        comp(im, al, ink='inkwarm')
    ar = new(FW, FH)
    arm(ar, X0 + 6, 25 + by, rhp[0], rhp[1], rbend and (rbend[0], rbend[1] + by))
    comp(im, ar, ink='inkwarm')
    return im


def stream(x, y0, y1, phase):
    out = []
    for y in range(y0, y1 + 1):
        k = (y + phase) % 3
        out.append((x, y, 'b2' if k else 'b1'))
        if (y + phase) % 4 == 0:
            out.append((x + 1, y, 'b3'))
        if (y + phase) % 5 == 2:
            out.append((x - 1, y, 'b3'))
    return out


def frames():
    F = []
    A = {}
    def anim(name, fr, fps):
        A[name] = [len(F), len(fr), fps]
        F.extend(fr)
    # idle: andas, blinkar
    anim('idle', [fernsby(), fernsby(eyes='blink'), fernsby(dy=1, hdy=0, hat_dy=0), fernsby(dy=1)], 4)
    # talk: pratar, gestikulerar med den fria handen
    anim('talk', [fernsby(mouth='open', lh=(X0 - 10, 28), lbend=(X0 - 10, 30)),
                  fernsby(mouth='small', lh=(X0 - 11, 25), lbend=(X0 - 10, 29), hdy=-1),
                  fernsby(mouth='open', lh=(X0 - 10, 23), lbend=(X0 - 11, 28), hdy=-1, eyes='happy'),
                  fernsby(mouth='smile', lh=(X0 - 11, 26), lbend=(X0 - 10, 30))], 6)
    # water: lyfter kannan, lutar, strålen rinner, rätar upp
    sx = 29
    anim('water', [fernsby(rh=(X0 + 10, 28), hdx=0),
                   fernsby(rh=(X0 + 10, 26), can='t1', hdx=1, look=(1, 0)),
                   fernsby(rh=(X0 + 9, 25), can='t2', hdx=1, look=(1, 1), water=stream(sx - 1, 36, 39, 0)),
                   fernsby(rh=(X0 + 9, 25), can='t2', hdx=1, look=(1, 1), water=stream(sx - 1, 36, 46, 1), mouth='open'),
                   fernsby(rh=(X0 + 9, 25), can='t2', hdx=1, look=(1, 1), water=stream(sx - 1, 36, 46, 2), mouth='open'),
                   fernsby(rh=(X0 + 10, 26), can='t1', hdx=1, look=(1, 0), water=stream(sx, 41, 46, 0)[::2])], 7)
    # cheer: armarna upp, hoppar
    up_l, up_r = (X0 - 10, 19), (X0 + 10, 18)
    anim('cheer', [fernsby(dy=1, squash=0.4, eyes='happy', mouth='open', lh=(X0 - 10, 27), rh=(X0 + 10, 26)),
                   fernsby(jump=2, eyes='happy', mouth='open', lh=up_l, rh=up_r, lbend=(X0 - 10, 25), rbend=(X0 + 10, 25), hat_dy=0, legs=((-1, 0), (1, 0))),
                   fernsby(jump=4, eyes='happy', mouth='open', lh=(X0 - 11, 18), rh=(X0 + 11, 17), lbend=(X0 - 10, 25), rbend=(X0 + 10, 25), hat_dy=-1, legs=((-1, 1), (1, 1))),
                   fernsby(jump=2, eyes='happy', mouth='open', lh=up_l, rh=up_r, lbend=(X0 - 10, 25), rbend=(X0 + 10, 25), hat_dy=-1)], 8)
    # think: handen mot hakan
    anim('think', [fernsby(lh=(X0 - 2, 23), lbend=(X0 - 10, 31), eyes='up', look=(1, -1), mouth='hm', lfront=True),
                   fernsby(lh=(X0 - 2, 23), lbend=(X0 - 10, 31), eyes='up', look=(-1, -1), mouth='hm', lfront=True, dy=1)], 2)
    # walk: går åt höger
    W = [dict(legs=((-2, 0), (3, 0)), dy=0, rh=(X0 + 9, 30), lh=(X0 - 8, 32)),
         dict(legs=((0, 2), (1, 0)), dy=-1, rh=(X0 + 10, 30), lh=(X0 - 9, 33)),
         dict(legs=((3, 1), (-1, 0)), dy=-1, rh=(X0 + 10, 31), lh=(X0 - 9, 32)),
         dict(legs=((4, 0), (-3, 0)), dy=0, rh=(X0 + 11, 30), lh=(X0 - 10, 32)),
         dict(legs=((2, 0), (-1, 2)), dy=-1, rh=(X0 + 10, 30), lh=(X0 - 9, 33)),
         dict(legs=((0, 0), (2, 1)), dy=-1, rh=(X0 + 10, 31), lh=(X0 - 9, 32))]
    anim('walk', [fernsby(side=True, fdx=1, **w) for w in W], 8)
    return F, A


# ------------------------------------------------------------------ porträtt 40x40
def portrait(kind='neutral'):
    im = new(40, 40)
    cx = 20
    up = -1 if kind == 'wow' else 0
    # hårknut
    l = new(40, 40); ball(l, 34, 20, 4.0, 4.0, 'h1', 'h2', 'h3'); comp(im, l, ink='inkwarm')
    # axlar: klänning, förkläde, krage
    b = new(40, 40)
    ell(b, cx, 43, 17, 9.5, 't3')
    for y in range(33, 40):
        for x in range(40):
            if b.getpixel((x, y))[3]:
                if x < 9:
                    px(b, x, y, 't2')
                elif x > 30:
                    px(b, x, y, 't4')
    for y in range(35, 40):
        for x in range(13, 28):
            px(b, x, y, 'g3' if x == 13 else ('g5' if x >= 26 else 'g4'))
    for y in range(33, 36):
        pts(b, [(13, y), (14, y), (25, y), (26, y)], 'g5')
    pts(b, [(x, 33) for x in range(16, 25)] + [(x, 34) for x in range(17, 24)] + [(19, 35), (20, 35), (21, 35)], 'c1')
    pts(b, [(x, 35) for x in (17, 18, 22, 23)], 'c3')
    comp(im, b, ink='inkwarm')
    # hår
    l = new(40, 40); ball(l, cx, 20 + up, 14.2, 11.8, 'white', 'h1', 'h2'); comp(im, l, ink='inkwarm')
    # ansikte
    f = new(40, 40)
    ball(f, cx, 22.5 + up, 12.0, 10.2, 'k1', 'k1', 'k2')
    im.alpha_composite(f)
    y0 = 20 + up
    # hårfäste under hatten, lockar vid tinningarna
    pts(im, [(8, y0 - 2), (8, y0 - 1), (9, y0 - 3), (9, y0 - 2), (31, y0 - 2), (31, y0 - 1), (30, y0 - 3), (30, y0 - 2), (8, y0), (31, y0)], 'h1')
    pts(im, [(9, y0 - 1), (30, y0 - 1), (9, y0), (30, y0)], 'h2')
    # glasögon (runda bågar) och ögon
    for sgn in (-1, 1):
        ex = cx + sgn * 6
        for y in range(y0 - 5, y0 + 6):
            for x in range(ex - 5, ex + 6):
                d = math.hypot(x - ex, y - (y0 + 0.0))
                if d <= 4.3:
                    px(im, x, y, 'y5' if d > 3.2 else 'b1')
        pts(im, [(ex - 2, y0 - 2), (ex - 1, y0 - 2), (ex - 2, y0 - 1)], 'white')
        if kind == 'neutral':
            pts(im, [(ex, y0 - 1), (ex + 1, y0 - 1), (ex, y0), (ex + 1, y0), (ex, y0 + 1), (ex + 1, y0 + 1)], 'ink2'); px(im, ex, y0 - 1, 'white')
        elif kind == 'happy':
            pts(im, [(ex - 2, y0 + 1), (ex - 1, y0), (ex, y0 - 1), (ex + 1, y0), (ex + 2, y0 + 1)], 'ink2')
        elif kind == 'think':
            pts(im, [(ex + 1, y0 - 2), (ex + 2, y0 - 2), (ex + 1, y0 - 1), (ex + 2, y0 - 1), (ex + 1, y0), (ex + 2, y0)], 'ink2'); px(im, ex + 1, y0 - 2, 'white')
        elif kind == 'wow':
            pts(im, [(ex - 1, y0 - 1), (ex, y0 - 1), (ex + 1, y0 - 1), (ex - 1, y0), (ex, y0), (ex + 1, y0), (ex - 1, y0 + 1), (ex, y0 + 1), (ex + 1, y0 + 1), (ex, y0 - 2), (ex, y0 + 2)], 'ink2')
            pts(im, [(ex - 1, y0 - 1), (ex, y0 - 1)], 'white')
    pts(im, [(cx - 1, y0 - 1), (cx, y0 - 2), (cx + 1, y0 - 1)], 'y5')
    # ögonbryn (ovanför bågarna syns de inte under hatten) – näsa, kinder, skrattrynkor
    pts(im, [(cx, y0 + 3), (cx, y0 + 4), (cx + 1, y0 + 5), (cx, y0 + 5)], 'k3'); px(im, cx - 1, y0 + 4, 'k1')
    for sgn in (-1, 1):
        ell(im, cx + sgn * 8.5, y0 + 6.5, 2.2, 1.3, 't1')
    pts(im, [(cx - 5, y0 + 7), (cx + 5, y0 + 7)], 'k3')
    my = y0 + 8
    if kind == 'neutral':
        pts(im, [(cx - 3, my - 1), (cx - 2, my), (cx - 1, my), (cx, my), (cx + 1, my), (cx + 2, my), (cx + 3, my - 1)], 't5')
    elif kind == 'happy':
        pts(im, [(x, my - 1) for x in range(cx - 4, cx + 5)], 't6')
        pts(im, [(x, my) for x in range(cx - 3, cx + 4)], 'r1'); pts(im, [(cx - 3, my), (cx + 3, my)], 't6')
        pts(im, [(x, my + 1) for x in range(cx - 2, cx + 3)], 't6')
        pts(im, [(cx - 2, my), (cx - 1, my), (cx, my), (cx + 1, my), (cx + 2, my)], 'white') if False else None
        pts(im, [(cx - 1, my + 1), (cx, my + 1), (cx + 1, my + 1)], 't2')
        pts(im, [(x, my + 2) for x in range(cx - 1, cx + 2)], 't6')
    elif kind == 'think':
        pts(im, [(cx - 1, my), (cx, my), (cx + 1, my), (cx + 2, my), (cx + 3, my - 1)], 't5')
    elif kind == 'wow':
        pts(im, [(cx - 1, my - 1), (cx, my - 1), (cx + 1, my - 1), (cx - 2, my), (cx + 2, my), (cx - 2, my + 1), (cx + 2, my + 1), (cx - 1, my + 2), (cx, my + 2), (cx + 1, my + 2)], 't6')
        pts(im, [(cx - 1, my), (cx, my), (cx + 1, my), (cx - 1, my + 1), (cx, my + 1), (cx + 1, my + 1)], 't5'); px(im, cx, my + 1, 'r1')
    # hatten
    hy = up + (-1 if kind == 'wow' else 0)
    ht = new(40, 40)
    ell(ht, cx, 12 + hy, 10.5, 9.5, 'y2', clip=(0, 0, 39, 12 + hy))
    for y in range(0, 13 + hy):
        for x in range(40):
            if ht.getpixel((x, y))[3]:
                if x - cx >= 5:
                    px(ht, x, y, 'y3')
                elif x - cx <= -4 and y < 8 + hy:
                    px(ht, x, y, 'y1')
                if (x + y * 2) % 7 == 0 and y > 4 + hy:
                    px(ht, x, y, 'y3' if x - cx < 5 else 'y4')
    for x in range(cx - 10, cx + 11):
        for k, c in enumerate(('t2', 't3', 't4')):
            if ht.getpixel((x, 10 + hy + k))[3] or k == 2:
                px(ht, x, 10 + hy + k, c if x < cx + 5 else ('t4' if k < 2 else 't5'))
    ell(ht, cx, 14.2 + hy, 18.6, 2.6, 'y3')
    for x in range(40):
        if ht.getpixel((x, 13 + hy))[3]:
            px(ht, x, 13 + hy, 'y2' if x < cx + 9 else 'y3')
        if ht.getpixel((x, 12 + hy))[3] and abs(x - cx) > 10:
            px(ht, x, 12 + hy, 'y2' if x < cx + 9 else 'y3')
        if ht.getpixel((x, 16 + hy))[3]:
            px(ht, x, 16 + hy, 'y4')
        if ht.getpixel((x, 15 + hy))[3] and x % 4 == 1:
            px(ht, x, 15 + hy, 'y4')
    # blomma i hattbandet
    fxx, fyy = cx - 8, 10 + hy
    pts(ht, [(fxx, fyy - 1), (fxx + 1, fyy - 1), (fxx - 1, fyy), (fxx + 2, fyy), (fxx - 1, fyy + 1), (fxx + 2, fyy + 1), (fxx, fyy + 2), (fxx + 1, fyy + 2)], 'p2')
    pts(ht, [(fxx, fyy), (fxx + 1, fyy), (fxx, fyy + 1), (fxx + 1, fyy + 1)], 'y1'); pts(ht, [(fxx, fyy - 1), (fxx - 1, fyy)], 'p1')
    pts(ht, [(fxx + 3, fyy + 2), (fxx + 4, fyy + 1), (fxx + 4, fyy + 2)], 'g3')
    comp(im, ht, ink='inkwarm')
    if kind == 'think':     # handen mot hakan
        hnd = new(40, 40)
        for y in range(36, 40):
            for x in range(9, 17):
                px(hnd, x, y, 'c2' if x < 15 else 'c3')
        ball(hnd, 14, 33.5, 3.2, 2.6, 'k1', 'k1', 'k2')
        pts(hnd, [(16, 29), (17, 29), (16, 30), (17, 30), (16, 31), (17, 31)], 'k1'); pts(hnd, [(17, 30), (17, 31)], 'k2')
        comp(im, hnd, ink='inkwarm')
    return im


def build(add):
    F, A = frames()
    assert all(f.size == (FW, FH) for f in F)
    im = strip(F); check_alpha(im, 'fernsby')
    add('fernsby', save(im, 'chars/fernsby.png'), FW, FH, frames=len(F), anims=A)
    strip_preview('b_fernsby', F, scale=5, perrow=9, bg=('#8cbf5f', '#b7b0a2'))
    strip_preview('b_fernsby_zoom', [F[i] for i in (0, 6, 11, 16, 18, 20, 23)], scale=8, perrow=7, bg=('#8cbf5f', '#b7b0a2'))
    for name, (a, n, fps) in A.items():
        gif('b_fernsby_' + name, F[a:a + n], scale=5, fps=fps, bg='#8cbf5f')
    ps = []
    for k in ('neutral', 'happy', 'think', 'wow'):
        p = portrait(k); assert p.size == (40, 40)
        check_alpha(p, k)
        add('fernsby_face_' + k, save(p, 'chars/fernsby_face_%s.png' % k), 40, 40)
        ps.append(p)
    strip_preview('b_fernsby_face', ps, scale=7, bg=('#f4f1de', '#e3dcc0'))


if __name__ == '__main__':
    build(lambda *a, **k: None)
