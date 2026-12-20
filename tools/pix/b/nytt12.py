# -*- coding: utf-8 -*-
"""Nytt i 1.2: murgröna och pumpa (remsor 16 rutor à 24x32, ikon 16x16, fröpåse 20x24), fyra märkpinnar 24x24,
växthuskatten Morris, herbariekort och snöflingan. Rör inga befintliga bilder; lägger till i manifest-b.json.
    python tools/pix/b/nytt12.py
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import plants as PL
import extras

CX = 12
# pumpans orange (mellantoner mellan gult och terrakotta)
O1, O2, O3, O4, O5 = '#fbc56e', '#f5a544', '#ea8730', '#c9661f', '#9a4a1a'


def stamp(im, rows, x, y, leg, flip=False):
    for j, row in enumerate(rows):
        r = row[::-1] if flip else row
        for i, ch in enumerate(r):
            if ch in '. ':
                continue
            px(im, x + i, y + j, leg[ch])


# ------------------------------------------------------------------ PUMPA
def pumpkin(sq=0.0, mood='smile', stage=5, hx=0, lf=0.0, tear=False, look=0, icon=False, tilt=0):
    im = L()
    sc = 1.0 if stage >= 4 else (0.7 if stage == 3 else 0.45)
    if icon:
        sc = 0.8
    rx, ry = 8.3 * sc + sq, 6.6 * sc - sq * 0.8
    cx = CX - 0.5 + hx
    cy = FOOT - ry + 0.4
    top = int(round(cy - ry))
    # stjälk, blad och klänge (bakom kroppen)
    bk = L()
    sx = int(round(cx)) + tilt
    if stage >= 3:
        pts(bk, [(sx, top - 1), (sx, top - 2), (sx + 1, top - 3), (sx, top), (sx + 1, top)], 'g4')
        pts(bk, [(sx + 1, top - 1), (sx + 1, top - 2), (sx + 2, top - 3)], 'g5')
        pts(bk, [(sx, top - 2), (sx + 1, top - 3)], 'g3')
    else:
        pts(bk, [(sx, top - 1), (sx, top)], 'g4')
    if stage >= 4 and not icon:
        lv = L()
        ly = top + 1 - int(round(lf * 2))
        leaf(lv, (sx + 1, top), (sx + 5, ly - 3), (sx + 9, ly + (2 if lf < 0 else 0)), 2.3, 'g2', 'g4', 'g3')
        comp(im, lv)
        # klänge åt vänster
        tx, ty = sx - 2, top - 1
        cur = [(tx, ty), (tx - 1, ty - 1), (tx - 2, ty - 1), (tx - 3, ty), (tx - 3, ty + 1)] if lf >= 0 else [(tx, ty), (tx - 1, ty), (tx - 2, ty + 1), (tx - 3, ty + 2)]
        pts(bk, cur, 'g3')
    comp(im, bk)
    bd = L()
    if stage == 2:
        ball(bd, cx, cy, rx, ry, 'g1', 'g3', 'g4')
    else:
        for y in range(top - 1, FOOT + 1):
            for x in range(24):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                if abs(dx) ** 2.3 + abs(dy) ** 2.3 <= 1.0:
                    c = O3
                    if dx < -0.55:
                        c = O2
                    if dx > 0.5:
                        c = O4
                    if dy > 0.72:
                        c = O4
                    if dx > 0.5 and dy > 0.45:
                        c = O5
                    px(bd, x, y, c)
        # räfflor: två mörka bågar och ett ljust band till vänster
        for y in range(top, FOOT + 1):
            dy = (y - cy) / ry
            if abs(dy) > 0.93:
                continue
            bow = (1 - dy * dy) ** 0.5
            for k, c in ((-0.36, O4), (0.36, O4)):
                x = int(round(cx + k * rx * (0.55 + 0.45 * bow)))
                if bd.getpixel((x, y))[3] and abs(dy) < 0.88:
                    px(bd, x, y, c if stage >= 4 or abs(dy) < 0.5 else O3)
            xh = int(round(cx - 0.68 * rx * (0.55 + 0.45 * bow)))
            if bd.getpixel((xh, y))[3] and -0.75 < dy < 0.1:
                px(bd, xh, y, O1)
        # ansiktsytan hålls ren från räfflor
    comp(im, bd, ink='inkwarm')
    if stage == 3:
        face(im, int(round(cx)), int(cy - 1), 2, 'sleep', eh=1)
    elif stage >= 4:
        fcx = int(round(cx + 0.5))
        ey = int(round(cy - 2))
        # rensa räfflorna bakom ögon och mun
        for yy in range(ey, ey + 5):
            for xx in range(fcx - 2, fcx + 3):
                px(im, xx, yy, O3)
        if mood == 'sad':
            face(im, fcx, ey, 3, 'sad', eh=2, wide=False, my=ey + 3, tear=tear, slant=True)
        else:
            face(im, fcx, ey, 3, mood, eh=2, wide=mood in ('open', 'joy'), my=ey + 3, blush=O1 if mood != 'sleep' else None, bx=5, look=look)
    return im


def pumpkin_frames():
    f = [PL.seed_frame(('c2', 'c4')), PL.sprout_frame(), PL._with_mound(pumpkin(stage=2), small=True), pumpkin(stage=3),
         pumpkin(sq=-0.7, mood='open', lf=1.0)]
    f += [pumpkin(), pumpkin(sq=0.35, tilt=0), pumpkin(mood='blink'), pumpkin(sq=-0.3, look=0)]
    f += [pumpkin(sq=-0.5, mood='open', lf=0.8, hx=0), pumpkin(sq=0.5, mood='joy', lf=1.0), pumpkin(sq=-0.5, mood='open', lf=0.8), pumpkin(sq=0.7, mood='joy', lf=1.0)]
    f += [pumpkin(sq=0.6, mood='sad', lf=-1.0), pumpkin(sq=0.8, mood='sad', lf=-1.0, tear=True)]
    f += [pumpkin(sq=0.5, mood='sleep', lf=-0.6)]
    return f


# ------------------------------------------------------------------ MURGRÖNA
IVY_BIG = [".......H.......",
           "......HMM......",
           ".H....HMM....D.",
           "HMM..HMMMM..MDD",
           "HMMMHMMMMMMMMDD",
           "HMMMMMMMMMMMMDD",
           ".HMMMMMMMMMMMD.",
           ".HMMMMMMMMMMDD.",
           "..MMMMMMMMMMD..",
           "..HMMMMMMMMDD..",
           "...MMMMMMMDD...",
           "....MMMMMDD....",
           "......MDD......"]
IVY_MID = ["...H...",
           "H.HMM.D",
           "HMMMMDD",
           "HMMVMDD",
           ".MMVMD.",
           "..MVD..",
           "...D..."]
IVY_SM = [".H.D.",
          "HMVMD",
          "HMVDD",
          ".MDD.",
          "..D.."]
LEG_BIG = {'H': 'g2', 'M': 'g3', 'D': 'g4', 'V': 'g1'}
LEG_DARK = {'H': 'g4', 'M': 'g5', 'D': 'g6', 'V': 'g3'}


def ivy(sway=0, mood='smile', stage=5, up=0.0, tear=False, look=0, icon=False, bob=0):
    """Murgrönan klättrar på en pinne: mörka flikiga småblad uppåt, ett stort ljusare blad med ansiktet."""
    im = L()
    if icon:
        b = L(); stamp(b, IVY_BIG, 4, 9, LEG_BIG); comp(im, b)
        face(im, 11, 15, 2, 'smile', eh=2, my=18, blush='g1', bx=4)
        px(im, 11, 10, 'g1'); px(im, 11, 11, 'g1'); px(im, 11, 12, 'g1')
        return im
    top = 5 if stage >= 4 else (14 if stage == 3 else 20)
    # pinnen
    st = L()
    if stage >= 3:
        for y in range(top, FOOT + 1):
            px(st, 18, y, 'e2'); px(st, 19, y, 'e4')
        px(st, 18, top, 'e1')
        comp(im, st, ink='inkwarm')
    # rankan slingrar sig runt pinnen
    vn = L()
    if stage >= 4:
        for (a, b, c) in (((13, FOOT), (16, 26), (19, 23)), ((19, 23), (22, 18), (18, 14)), ((18, 14), (14, 10), (18 + sway, 6))):
            for x, y, t in bez(a, b, c, 30):
                px(vn, int(round(x)), int(round(y)), 'g5')
    elif stage == 3:
        for x, y, t in bez((12, FOOT), (14, 24), (17, 19), 30):
            px(vn, int(round(x)), int(round(y)), 'g5')
    else:
        pts(vn, [(11, FOOT), (11, FOOT - 1), (11, FOOT - 2), (12, FOOT - 3)], 'g4')
    comp(im, vn)
    d = -int(round(up * 2))          # glada blad lyfter, ledsna slokar
    sm = L()
    if stage >= 4:
        stamp(sm, IVY_MID, 14 + sway, 2 + d, LEG_DARK)
        stamp(sm, IVY_SM, 19, 10 + d, LEG_DARK, flip=True)
        stamp(sm, IVY_SM, 11 + sway, 7 + d, LEG_DARK)
        stamp(sm, IVY_SM, 19, 19 + (1 if up < 0 else 0), LEG_DARK, flip=True)
    elif stage == 3:
        stamp(sm, IVY_SM, 14, 13, LEG_DARK)
        stamp(sm, IVY_SM, 18, 18, LEG_DARK, flip=True)
    else:
        stamp(sm, IVY_SM, 10, 20, LEG_BIG)
    comp_soft(im, [sm], inner='g6')
    if stage >= 3:
        bg_ = L()
        bx, by = (2 + (sway if sway > 0 else 0), 14 + bob + (1 if up < 0 else 0)) if stage >= 4 else (5, 18)
        if stage >= 4:
            stamp(bg_, IVY_BIG, bx, by, LEG_BIG)
        else:
            stamp(bg_, IVY_MID, bx + 2, by + 2, LEG_BIG)
        comp(im, bg_)
        if stage >= 4:
            fcx, ey = bx + 7, by + 5
            px(im, fcx, by + 1, 'g1'); px(im, fcx, by + 2, 'g1'); px(im, fcx, by + 3, 'g1')
            if mood == 'sad':
                face(im, fcx, ey, 3, 'sad', eh=2, my=ey + 3, tear=tear, slant=True)
            else:
                face(im, fcx, ey, 3, mood, eh=2, wide=mood in ('open', 'joy'), my=ey + 3, blush='g1' if mood != 'sleep' else None, bx=5, look=look)
        else:
            face(im, bx + 5, by + 5, 1, 'sleep', eh=1)
    return im


def ivy_frames():
    f = [PL.seed_frame(('e2', 'e4')), PL.sprout_frame(), PL._with_mound(ivy(stage=2), small=True), ivy(stage=3),
         ivy(mood='open', up=1.0, bob=-1)]
    f += [ivy(), ivy(sway=1, look=1), ivy(mood='blink'), ivy(sway=-1, look=-1)]
    f += [ivy(mood='open', up=0.6, sway=1), ivy(mood='joy', up=1.0, bob=-1), ivy(mood='open', up=0.6, sway=-1), ivy(mood='joy', up=1.0, bob=-1)]
    f += [ivy(mood='sad', up=-1.0), ivy(mood='sad', up=-1.0, tear=True, sway=-1)]
    f += [ivy(mood='sleep', up=-0.6)]
    return f


NEW_PLANTS = [('ivy', ivy_frames, ('g5', 'g6')), ('pumpkin', pumpkin_frames, (O3, O5))]


def plant_icon(name):
    if name == 'ivy':
        return extras._fit(ivy(icon=True))
    return extras._fit(pumpkin(icon=True))


# ------------------------------------------------------------------ MÄRKPINNAR (24x24, som board/mark_x)
SH = (0x36, 0x23, 0x1a, 70)


def _shadow(im, lst):
    for x, y in lst:
        if im.getpixel((x, y))[3] == 0:
            im.putpixel((x, y), SH)


def mark_bamboo():
    # ett rakt bamburör med två knutar och ett blad. Sedan 1.2.7 inget kryss (Carl 20 dec: «ta bort kryssen»).
    im = new(24, 24); b = new(24, 24)
    cane = ['.ab.....',
            'abc..lL.',
            'abc.lLM.',
            'abcLM...',
            'deec....',
            'abc.....',
            'abc.....',
            'abc.....',
            'abc.....',
            'deec....',
            'abc.....',
            'abc.....',
            'abc.....',
            'abc.....']
    stamp(b, cane, 10, 5, {'a': 'g1', 'b': 'g3', 'c': 'g4', 'd': 'g2', 'e': 'g5', 'l': 'g2', 'L': 'g3', 'M': 'g4'})
    outline(b, 'ink'); im.alpha_composite(b)
    _shadow(im, [(14, 18), (15, 18), (16, 17), (14, 19), (13, 19), (17, 17)])
    return im


def _stick(b, x, y0, y1, c1='e2', c2='e4'):
    for y in range(y0, y1 + 1):
        px(b, x, y, c1); px(b, x + 1, y, c2)


def mark_gold():
    im = new(24, 24); b = new(24, 24)
    _stick(b, 11, 11, 18, 'y3', 'y5')
    star = ["..H..", "..YY.", "HYYYD", ".YYD.", ".Y.D."]
    stamp(b, star, 9, 5, {'H': 'y1', 'Y': 'y2', 'D': 'y4'})
    px(b, 11, 7, 'y1')
    outline(b, 'inkwarm'); im.alpha_composite(b)
    _shadow(im, [(14, 18), (15, 17), (16, 16), (14, 19), (13, 19)])
    px(im, 15, 4, 'c1'); px(im, 7, 9, 'y1')     # gnistor
    return im


def mark_pumpkin():
    im = new(24, 24); b = new(24, 24)
    _stick(b, 11, 13, 18)
    sign = ["HHHHHHHHH", "HCCCCCCCD", "HCCCCCCCD", "HCCCCCCCD", "HCCCCCCCD", "HCCCCCCCD", "DDDDDDDDD"]
    stamp(b, sign, 7, 6, {'H': 'e1', 'C': 'c2', 'D': 'e3'})
    pk = [".G...", "HOOD.", "OOODD", ".ODD."]
    stamp(b, pk, 9, 8, {'G': 'g4', 'H': O1, 'O': O3, 'D': O4})
    outline(b, 'inkwarm'); im.alpha_composite(b)
    _shadow(im, [(14, 18), (15, 17), (14, 19), (13, 19), (16, 16)])
    return im


def mark_flamingo():
    im = new(24, 24); b = new(24, 24)
    px(b, 11, 14, 'p4'); px(b, 11, 15, 'p4'); px(b, 11, 16, 'p4'); px(b, 11, 17, 'p4'); px(b, 11, 18, 'p4')   # benet
    body = ["..HPP..", ".HPPPD.", "HPPPPDD", ".PPPDD.", "..DDD.."]
    stamp(b, body, 8, 9, {'H': 'p1', 'P': 'p2', 'D': 'p3'})
    neck = [(14, 9), (15, 8), (15, 7), (15, 6), (14, 5), (13, 5)]
    pts(b, neck, 'p2'); px(b, 15, 7, 'p3')
    pts(b, [(12, 5), (12, 6)], 'c1'); px(b, 11, 6, 'ink2')       # näbb
    outline(b, 'ink'); im.alpha_composite(b)
    px(im, 14, 5, 'ink2')                                         # öga
    _shadow(im, [(13, 18), (14, 18), (15, 17), (16, 16), (12, 19), (13, 19)])
    return im


# ------------------------------------------------------------------ MORRIS (växthuskatten), ruta 26x22, fot rad 20
CW, CH, CF = 26, 22, 20
K1, K2, K3, K4 = '#fbd08c', O2, O3, O4       # ljus mage, päls, skugga


def _ear(b, x, y, flip=False):
    e = ["..K", ".KK", "KKP", "KKK"]
    stamp(b, e, x, y, {'K': K3, 'P': 'p2'}, flip=flip)


def cat_sleep(breath=0):
    im = new(CW, CH)
    tail = new(CW, CH); body = new(CW, CH); head = new(CW, CH)
    ry = 4.2 + breath * 0.7
    cy = CF - ry + 0.5
    ball(body, 14.5, cy, 8.6, ry, K2, K3, K4)
    # ränder på ryggen
    for x in (12, 15, 18):
        for y in range(int(cy - ry) + 1, int(cy - ry) + 3):
            if body.getpixel((x, y))[3]:
                px(body, x, y, K4)
    comp(im, body, ink='inkwarm')
    # svansen ligger runt framför kroppen
    for x in range(9, 23):
        px(tail, x, CF, K3); px(tail, x, CF - 1, K2 if x < 20 else K3)
    pts(tail, [(22, CF - 2), (23, CF - 2), (23, CF - 3)], K3)
    pts(tail, [(9, CF - 1), (9, CF), (10, CF)], K1)
    comp(im, tail, ink='inkwarm')
    hy = CF - 4.2 + (0 if breath else 0)
    _ear(head, 2, int(hy - 6)); _ear(head, 8, int(hy - 6), flip=True)
    ball(head, 6.5, hy, 4.8, 3.9, K2, K3, K4)
    comp(im, head, ink='inkwarm')
    y = int(hy)
    pts(im, [(4, y), (5, y), (8, y), (9, y)], 'ink2')          # slutna ögon
    px(im, 6, y + 1, 'p3'); px(im, 7, y + 1, 'p3')              # nos
    pts(im, [(5, y + 2), (6, y + 2), (7, y + 2), (8, y + 2)], K1)
    return im


def cat_sit(tail=0):
    im = new(CW, CH)
    tl = new(CW, CH); body = new(CW, CH); head = new(CW, CH)
    # svansen sticker ut åt höger och rör sig
    if tail == 0:
        tp = [(18, CF), (19, CF), (20, CF), (21, CF - 1), (22, CF - 2), (22, CF - 3), (21, CF - 4)]
    else:
        tp = [(18, CF), (19, CF), (20, CF), (21, CF), (22, CF - 1), (23, CF - 2), (23, CF - 3)]
    for x, y in tp:
        px(tl, x, y, K3); px(tl, x, y - 1, K2)
    px(tl, tp[-1][0], tp[-1][1] - 1, K1)
    comp(im, tl, ink='inkwarm')
    ball(body, 13.5, CF - 5.2, 5.6, 5.8, K2, K3, K4)
    # ljus bröstfläck och tassar
    for yy in range(CF - 7, CF - 1):
        for xx in range(11, 14):
            if body.getpixel((xx, yy))[3]:
                px(body, xx, yy, K1)
    pts(body, [(10, CF), (11, CF), (13, CF), (14, CF)], K1)
    pts(body, [(17, CF - 7), (17, CF - 5), (18, CF - 6)], K4)
    comp(im, body, ink='inkwarm')
    hy = CF - 13.0
    _ear(head, 7, int(hy - 6)); _ear(head, 14, int(hy - 6), flip=True)
    ball(head, 12.0, hy, 5.2, 4.2, K2, K3, K4)
    comp(im, head, ink='inkwarm')
    y = int(hy)
    for x in (10, 14):
        px(im, x, y - 1, 'ink2'); px(im, x, y, 'ink2')
    px(im, 12, y + 1, 'p3')
    pts(im, [(11, y + 2), (13, y + 2)], 'ink2')
    pts(im, [(11, y + 1), (13, y + 1)], K1)
    pts(im, [(12, y - 4), (11, y - 3), (13, y - 3)], K4)       # ränder i pannan
    return im


# ------------------------------------------------------------------ HERBARIEKORT 30x38
def herb_card(empty=False):
    im = new(30, 38); b = new(30, 38)
    base, edge, hi = ('c3', 'c4', 'c2') if empty else ('c2', 'c3', 'c1')
    for y in range(1, 37):
        for x in range(1, 29):
            c = base
            if x >= 27 or y >= 35:
                c = edge
            if x == 1 or y == 1:
                c = hi
            px(b, x, y, c)
    pts(b, [(1, 1), (28, 1), (1, 36), (28, 36)], CLEAR)
    outline(b, 'inkwarm'); im.alpha_composite(b)
    # fönstret för växtikonen: 18x18 med ikonen 16x16 på (7, 5)
    fr = 'c4' if empty else 'e2'
    for x in range(6, 24):
        for y in range(4, 22):
            on_edge = x in (6, 23) or y in (4, 21)
            if on_edge:
                if not empty or (x + y) % 2 == 0:
                    px(im, x, y, fr)
            else:
                px(im, x, y, 'c3' if empty else 'c1')
    if empty:
        q = [".CCC.", "C...C", "....C", "...C.", "..C..", ".....", "..C.."]
        stamp(im, q, 12, 9, {'C': 'c5'})
    else:
        pts(im, [(7, 20), (8, 20), (7, 19)], 'c3')              # liten skugga i hörnet (pressat ark)
    # namnremsan nedtill (spelet skriver namnet eller räknaren här: yta 22x9 på (4, 25))
    for x in range(4, 26):
        px(im, x, 24, 'c4' if not empty or x % 2 == 0 else base)
    if not empty:
        pts(im, [(13, 33), (14, 32), (15, 32), (16, 33)], 'g3'); pts(im, [(14, 33), (15, 33)], 'g4')   # litet blad som sigill
    return im


# ------------------------------------------------------------------ SNÖFLINGA (remsa 2 rutor à 4x4)
def snow_frames():
    a = new(4, 4); b = new(4, 4)
    pts(a, [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)], 'c1'); px(a, 1, 1, 'white'); px(a, 2, 2, 'b2')
    pts(b, [(1, 1), (2, 1), (1, 2), (2, 2)], 'c1'); px(b, 1, 1, 'white'); px(b, 2, 2, 'b2')
    return [a, b]


# ------------------------------------------------------------------ bygg
def build():
    mp = os.path.join(ASSETS, 'manifest-b.json')
    MAN = json.load(open(mp, encoding='utf-8'))

    def add(name, rel, w, hh, **kw):
        d = {'file': rel, 'w': w, 'h': hh}; d.update(kw)
        MAN['sprites'][name] = d

    allfr = {}
    for name, fn, band in NEW_PLANTS:
        fr = fn()
        assert len(fr) == 16 and all(f.size == (24, 32) for f in fr), name
        im = strip(fr); check_alpha(im, name)
        add('plant_' + name, save(im, 'plants/plant_%s.png' % name), 24, 32, frames=16,
            anims={'grow': [0, 5, 10], 'idle': [5, 4, 4], 'happy': [9, 4, 8], 'sad': [13, 2, 3], 'sleep': [15, 1, 1]})
        strip_preview('b_plant_%s' % name, fr, scale=6, perrow=8)
        gif('b_plant_%s_idle' % name, fr[5:9], fps=4); gif('b_plant_%s_happy' % name, fr[9:13], fps=8, bg='#5d7f96')
        allfr[name] = fr
        ic = plant_icon(name); assert ic.size == (16, 16)
        add('icon_' + name, save(ic, 'plants/icon_%s.png' % name), 16, 16)
        extras.BAND[name] = band
        bag = extras.seedbag(name, ic); assert bag.size == (20, 24)
        add('seedbag_' + name, save(bag, 'plants/seedbag_%s.png' % name), 20, 24)
    # jämförelse sida vid sida med de sju befintliga (ruta 5 = vila, 10 = glad, 13 = ledsen)
    old = {}
    for n in ('sunflower', 'fern', 'mushroom', 'cactus', 'tulip'):
        s = Image.open(os.path.join(ASSETS, 'plants/plant_%s.png' % n)).convert('RGBA')
        old[n] = [s.crop((i * 24, 0, i * 24 + 24, 32)) for i in range(16)]
    row = [old['sunflower'][5], allfr['ivy'][5], old['cactus'][5], allfr['pumpkin'][5], old['mushroom'][5], allfr['ivy'][10], allfr['pumpkin'][10], old['tulip'][5],
           allfr['ivy'][13], allfr['pumpkin'][13], allfr['ivy'][15], allfr['pumpkin'][15], allfr['ivy'][3], allfr['pumpkin'][3], allfr['ivy'][2], allfr['pumpkin'][2]]
    strip_preview('nytt12_jamfor', row, scale=7, perrow=8)
    names = ['sunflower', 'fern', 'mushroom', 'lily', 'orchid', 'cactus', 'tulip', 'ivy', 'pumpkin']
    ex = [Image.open(os.path.join(ASSETS, 'plants/icon_%s.png' % n)) for n in names] + [Image.open(os.path.join(ASSETS, 'plants/seedbag_%s.png' % n)) for n in names]
    preview('nytt12_ikoner', ex, scale=6, cols=9, bg='#c9bf9d')

    # märkpinnar
    marks = [('mark_bamboo', mark_bamboo()), ('mark_gold', mark_gold()), ('mark_pumpkin', mark_pumpkin()), ('mark_flamingo', mark_flamingo())]
    soil = Image.open(os.path.join(ASSETS, 'board/soil_sun_a.png')).convert('RGBA')
    shade = Image.open(os.path.join(ASSETS, 'board/soil_shade_a.png')).convert('RGBA')
    mx = Image.open(os.path.join(ASSETS, 'board/mark_x.png')).convert('RGBA')
    tiles = []
    for i, (name, im) in enumerate([('mark_x', mx)] + marks):
        assert im.size == (24, 24)
        if name != 'mark_x':
            add(name, save(im, 'board/%s.png' % name), 24, 24)
        for bgt in (soil, shade):
            t = bgt.copy(); t.alpha_composite(im); tiles.append(t)
    preview('nytt12_pinnar', tiles, scale=7, cols=10, bg='#6a9a5b', pad=1)

    # Morris
    cf = [cat_sleep(0), cat_sleep(1), cat_sit(0), cat_sit(1)]
    assert all(f.size == (CW, CH) for f in cf)
    im = strip(cf); check_alpha(im, 'cat_morris')
    add('cat_morris', save(im, 'chars/cat_morris.png'), CW, CH, frames=4, anims={'sleep': [0, 2, 1], 'sit': [2, 2, 2]})
    strip_preview('nytt12_morris', cf, scale=8, perrow=4, bg=('#b7b0a2', '#8cbf5f'))
    gif('nytt12_morris_sleep', cf[0:2], scale=8, fps=1, bg='#b7b0a2'); gif('nytt12_morris_sit', cf[2:4], scale=8, fps=2, bg='#b7b0a2')

    # herbariekort
    hc, he = herb_card(), herb_card(True)
    check_alpha(hc, 'herb_card'); check_alpha(he, 'herb_card_empty')
    add('herb_card', save(hc, 'board/herb_card.png'), 30, 38)
    add('herb_card_empty', save(he, 'board/herb_card_empty.png'), 30, 38)
    demo = []
    for n in ('sunflower', 'ivy', 'pumpkin'):
        d = hc.copy(); d.alpha_composite(Image.open(os.path.join(ASSETS, 'plants/icon_%s.png' % n)).convert('RGBA'), (7, 5)); demo.append(d)
    preview('nytt12_herbarium', demo + [he], scale=7, cols=4, bg='#94683f')

    # snö
    sf = snow_frames()
    add('fx_snow', save(strip(sf), 'fx/fx_snow.png'), 4, 4, frames=2, fps=2)
    preview('nytt12_sno', sf, scale=16, cols=2, bg='#27364f')

    with open(mp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(MAN, f, ensure_ascii=False, indent=1)
    print('manifest-b.json:', len(MAN['sprites']), 'bilder')


if __name__ == '__main__':
    build()
