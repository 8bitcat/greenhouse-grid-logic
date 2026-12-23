# -*- coding: utf-8 -*-
"""A1 – rabatten (pusslets rutor och föremål)."""
from lib import *

T = 24

# Omritningen: varje ruta är en egen upphöjd bädd med rundade hörn, ljus överkant och skuggad underkant. Få, tydliga
# jordklumpar i stället för brus. Solrutan är honungsgul med breda ljusstrålar, skuggrutan blåviolett med bladskuggor.
SUNC = dict(base='#e3b06e', lite='#f3cc8a', dark='#c98f52', deep='#a8713f', gap='#8a5733', stone='#f4dfb0')
SHDC = dict(base='#666b9c', lite='#8389b8', dark='#51568a', deep='#414574', gap='#343660', stone='#a9b6da')


def jordruta(C_, seed):
    rnd = random.Random(seed)
    im = new(T, T, col(C_['gap']))
    rrect(im, 0, 0, T - 1, T - 1, C_['base'], 1)
    for (x, y) in ((0, 0), (T - 2, 0), (0, T - 2), (T - 2, T - 2)):
        px(im, x, y, C_['gap'])
    hl(im, 1, T - 3, 0, C_['lite']); vl(im, 0, 1, T - 3, C_['lite'])
    hl(im, 1, T - 3, T - 2, C_['dark']); vl(im, T - 2, 1, T - 3, C_['dark'])
    # klumpar i ett förskjutet mönster: ljus hätta, skugga under
    platser = [(4, 4), (14, 3), (9, 9), (18, 10), (3, 14), (13, 16), (7, 19)]
    for i, (x, y) in enumerate(platser):
        x += rnd.randint(-1, 1); y += rnd.randint(-1, 1)
        k = (i + seed) % 4
        if k == 0:      # stor klump
            hl(im, x, x + 2, y, C_['lite']); hl(im, x - 1, x + 3, y + 1, C_['dark']); hl(im, x + 1, x + 3, y + 2, C_['deep'])
            px(im, x - 1, y + 1, C_['lite'])
        elif k == 1:    # liten klump
            hl(im, x, x + 1, y, C_['lite']); hl(im, x, x + 2, y + 1, C_['dark'])
        elif k == 2:    # fåra
            hl(im, x, x + 3, y, C_['dark']); hl(im, x + 1, x + 4, y + 1, C_['lite'])
        elif i % 2:     # småsten
            hl(im, x, x + 1, y, C_['stone']); hl(im, x, x + 1, y + 1, C_['deep'])
    return im


def soil_sun(seed):
    return jordruta(SUNC, seed)


def soil_shade(seed):
    return jordruta(SHDC, seed)


def sunray():
    """Breda ljusstrålar snett över rutan. De ligger still och andas, så att brädet är lugnt att läsa."""
    fr = []
    for f, m in enumerate((1.0, 1.15, 1.3, 1.15)):
        im = new(T, T)
        for y in range(T - 1):
            for x in range(T - 1):
                k = (x + y) % 24
                a = 74 if 2 <= k <= 8 else (46 if k in (11, 12) else 0)
                if a:
                    im.putpixel((x, y), A('#fff0a0', int(a * m)))
        gx, gy = ((5, 1), (1, 6), (13, 15), (17, 11))[f]
        for (dx, dy, a) in ((0, 0, 230), (-1, 0, 120), (1, 0, 120), (0, -1, 120), (0, 1, 120)):
            if 0 <= gx + dx < T and 0 <= gy + dy < T:
                im.putpixel((gx + dx, gy + dy), A('c1', a))
        fr.append(im)
    return strip(fr)


BLADSKUGGA = ['...##...', '..####..', '.######.', '.#######', '..######', '....###.', '......##']


def shade_fx():
    """Skuggan av ett bladverk: tre tydliga blad som gungar en bildpunkt."""
    fr = []
    for f, s in enumerate((0, 1, 0, -1)):
        im = new(T, T)
        for i, (bx, by, spegel) in enumerate(((2, 3, 0), (13, 1, 1), (12, 14, 0))):
            ox = s if i != 1 else -s
            for j, rad in enumerate(BLADSKUGGA):
                for k, ch in enumerate(rad[::-1] if spegel else rad):
                    if ch == '#' and 0 <= bx + k + ox < T - 1 and by + j < T - 1:
                        im.putpixel((bx + k + ox, by + j), A('#2c2f5c', 74))
        fr.append(im)
    return strip(fr)


def log_a():
    """Stubbe: tjock stam, stor ljus snittyta med årsringar, rötter och en mosshätta."""
    im = new(24, 32)
    lay = layer(im)
    for y in range(17, 31):
        ut = max(0, y - 27)
        for x in range(4 - ut, 20 + ut):
            u = (x - 4) / 15.0
            px(lay, x, y, 'e2' if u < 0.12 else 'e3' if u < 0.45 else 'e4' if u < 0.8 else 'e5')
    for (x, y0, y1) in ((7, 20, 25), (10, 22, 28), (13, 20, 24), (16, 22, 27)):
        vl(lay, x, y0, y1, 'e5')
        px(lay, x + 1, y0, 'e2')
    for x in (4, 9, 15):                    # skåror mellan rötterna
        px(lay, x + 1, 30, 'e6'); px(lay, x + 1, 29, 'e5')
    hl(lay, 4, 19, 18, 'e5')
    ell(lay, 11.5, 14.5, 8.2, 4.2, 'e2')
    ell(lay, 11.3, 14.1, 7.2, 3.4, 'e1')
    for (rx, ry, c) in ((5, 2.3, 'e2'), (2.4, 1, 'e2')):
        for a in range(0, 360, 6):
            px(lay, int(round(11.3 + math.cos(math.radians(a)) * rx)), int(round(14.1 + math.sin(math.radians(a)) * ry)), c)
    px(lay, 11, 14, 'e3'); hl(lay, 6, 9, 12, 'c2')
    commit(im, lay, 'inkwarm')
    for (x0, x1, y, c) in ((3, 6, 12, 'g3'), (2, 6, 13, 'g3'), (2, 5, 14, 'g4'), (2, 4, 15, 'g4'), (3, 5, 16, 'g4'), (3, 4, 17, 'g5'), (3, 3, 18, 'g5')):
        hl(im, x0, x1, y, c)
    hl(im, 3, 5, 12, 'g2'); px(im, 2, 13, 'g2')
    lay = layer(im)
    vl(lay, 19, 14, 19, 'g4'); leaf(lay, 19, 14, 22, 10, 1.7, 'g2', 'g4'); leaf(lay, 19, 15, 16, 12, 1.4, 'g2', 'g3')
    commit(im, lay, 'ink')
    return im


def log_b():
    """Liggande stock med rund snittyta, barkådror, mosskudde och en liten kvist."""
    im = new(24, 32)
    lay = layer(im)
    for j in range(12):
        ins = {0: 1, 11: 1}.get(j, 0)
        hl(lay, 5, 21 - ins, 19 + j, ('e2', 'e2', 'e3', 'e3', 'e3', 'e4', 'e4', 'e4', 'e5', 'e5', 'e5', 'e6')[j])
    for (x0, x1, y, c) in ((11, 16, 21, 'e1'), (12, 15, 24, 'e5'), (16, 20, 23, 'e4'), (11, 13, 27, 'e6'), (16, 19, 26, 'e6'), (17, 19, 21, 'e4')):
        hl(lay, x0, x1, y, c)
    ell(lay, 5.6, 24.5, 4.4, 5.8, 'e2'); ell(lay, 5.4, 24.2, 3.5, 4.8, 'e1')
    for (rx, ry) in ((2.3, 3.2), (0.8, 1.2)):
        for a in range(0, 360, 10):
            px(lay, int(round(5.4 + math.cos(math.radians(a)) * rx)), int(round(24.2 + math.sin(math.radians(a)) * ry)), 'e2')
    px(lay, 5, 24, 'e3'); vl(lay, 3, 22, 24, 'c2')
    commit(im, lay, 'inkwarm')
    for (x0, x1, y, c) in ((9, 15, 17, 'g3'), (8, 17, 18, 'g3'), (8, 18, 19, 'g4'), (9, 11, 20, 'g4'), (14, 17, 20, 'g5'), (10, 10, 21, 'g5'), (15, 16, 21, 'g5')):
        hl(im, x0, x1, y, c)
    hl(im, 9, 12, 17, 'g2'); hl(im, 8, 10, 18, 'g2')
    lay = layer(im)
    line(lay, 18, 18, 19, 13, 'e3'); line(lay, 19, 18, 20, 13, 'e4')
    leaf(lay, 19, 13, 23, 9, 1.8, 'g2', 'g4'); leaf(lay, 19, 14, 15, 10, 1.7, 'g2', 'g3')
    commit(im, lay, 'ink')
    return im


def stone():
    """En rejäl sten med plana ytor: ljus topp, mellanton fram, mörk undersida. En mindre sten lutar mot den."""
    im = new(24, 32)
    lay = layer(im)
    poly(lay, [(4, 30), (2, 26), (3, 21), (7, 16), (13, 15), (18, 18), (20, 24), (20, 30)], 's2')
    poly(lay, [(4, 22), (7, 17), (13, 16), (16, 18), (11, 22)], 's1')
    poly(lay, [(12, 30), (12, 23), (17, 19), (20, 24), (20, 30)], 's3')
    line(lay, 11, 23, 16, 18, 's1'); hl(lay, 6, 10, 18, 'c1'); hl(lay, 7, 9, 17, 'c1')
    hl(lay, 4, 20, 30, 's4'); hl(lay, 3, 11, 29, 's3'); hl(lay, 13, 20, 29, 's4')
    for (x, y) in ((6, 24), (7, 25), (7, 26), (16, 24), (17, 25)):
        px(lay, x, y, 's4' if x > 12 else 's3')
    commit(im, lay, 'ink')
    lay = layer(im)
    ell(lay, 18.5, 28, 3.6, 2.6, 's2'); ell(lay, 17.8, 27.2, 2.2, 1.3, 's1'); hl(lay, 16, 21, 30, 's3')
    commit(im, lay, 'ink')
    # mossan ligger som en hätta och en tuva vid foten
    for (x0, x1, y, c) in ((8, 14, 14, 'g3'), (6, 15, 15, 'g3'), (5, 8, 16, 'g4'), (11, 13, 16, 'g4'), (16, 17, 16, 'g4'), (12, 12, 17, 'g5'), (2, 4, 29, 'g4'), (1, 5, 30, 'g5')):
        hl(im, x0, x1, y, c)
    hl(im, 8, 11, 14, 'g2'); px(im, 7, 15, 'g2')
    return im


def pond():
    """Dammruta: klart vatten med mörk kant uppe, ljus botten och runda stenar runt om."""
    fr = []
    for f in range(4):
        im = new(T, T, col(SHDC['gap']))
        rrect(im, 1, 1, 21, 21, 'b4', 2)
        rrect(im, 1, 1, 21, 21, 'b4', 1)
        rect(im, 2, 2, 19, 5, 'b5'); hl(im, 3, 20, 2, 'b6'); vl(im, 3, 3, 8, 'b5')
        for (x0, x1, y) in ((10, 19, 17), (7, 19, 18), (6, 19, 19)):
            hl(im, x0, x1, y, 'b3')
        for i, (gx, gy, gl) in enumerate(((6, 8, 5), (13, 12, 4), (6, 15, 3))):
            ph = (f + i) % 4
            if ph == 3:
                continue
            x = gx + (ph == 1) - (ph == 2)
            hl(im, x, x + gl - 1, gy, 'b2'); hl(im, x + 1, x + gl - 2, gy + 1, 'b3')
            if ph == 1:
                px(im, x + 1, gy, 'white')
        # kantstenar: rundade, ljus topp och skuggad undersida
        for (x, y, w, hh) in ((0, 0, 6, 4), (7, 0, 5, 3), (13, 0, 5, 3), (19, 0, 4, 5), (0, 5, 3, 5), (0, 11, 3, 5), (20, 6, 3, 5), (20, 12, 3, 5),
                              (0, 17, 4, 6), (5, 20, 5, 3), (11, 20, 6, 3), (18, 18, 5, 5)):
            rect(im, x, y, w, hh, 's2')
            hl(im, x, x + w - 1, y, 's1'); hl(im, x, x + w - 1, y + hh - 1, 's3'); vl(im, x + w - 1, y + 1, y + hh - 1, 's3')
            for (a, b) in ((x, y), (x + w - 1, y), (x, y + hh - 1), (x + w - 1, y + hh - 1)):
                px(im, a, b, 's4')
        for (x, y, c) in ((6, 1, 'g3'), (6, 2, 'g4'), (12, 1, 'g4'), (1, 10, 'g4'), (2, 10, 'g3'), (21, 11, 'g4'), (4, 21, 'g3'), (4, 20, 'g4'), (17, 21, 'g4'), (10, 21, 'g5')):
            px(im, x, y, c)
        fr.append(im)
    return strip(fr)


def mark_x():
    """Träpinnen (standardpinnen, id 'x'): en rak trästicka i en liten jordhög med ett blad. Sedan 1.2.7 inget kryss
    (Carl 20 dec: «ta bort kryssen, spelarna förstår inte varför de är där»). Id:t 'x' ligger kvar i sparfiler och köp."""
    im = new(T, T)
    # skuggan faller ner åt höger på jorden (ljuset uppifrån vänster)
    for (x, y) in ((14, 19), (15, 19), (16, 19), (15, 18), (16, 18), (17, 18), (17, 17), (18, 17)):
        bl(im, x, y, 'e6', 70)
    lay = layer(im)
    rows = ['.....A....',
            '....AAB...',
            '....ABC.lL',
            '....CDE.LM',
            '....ABCLM.',
            '....ABCM..',
            '....ABC...',
            '....ABC...',
            '....ABC...',
            '....BBC...',
            '....ABC...',
            '....ABC...',
            '..dcABCdd.',
            '.dccddddde',
            '..eeeeee..']
    leg = {'A': 'e1', 'B': 'e2', 'C': 'e3', 'D': 'e3', 'E': 'e4', 'c': 'e3', 'd': 'e4', 'e': 'e5',
           'l': 'g2', 'L': 'g3', 'M': 'g4'}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                px(lay, 6 + i, 5 + j, leg[ch])
    commit(im, lay, 'inkwarm')
    return im


def cursor():
    fr = []
    for f in range(2):
        im = new(28, 28)
        lay = layer(im)
        o = 1 + f          # pulserar: hörnen går in en pixel
        L = 7
        for (cx, cy, sx, sy) in ((o, o, 1, 1), (27 - o, o, -1, 1), (o, 27 - o, 1, -1), (27 - o, 27 - o, -1, -1)):
            for i in range(L):
                for t in range(2):
                    px(lay, cx + sx * i, cy + sy * t, 'y2' if f == 0 else 'c1')
                    px(lay, cx + sx * t, cy + sy * i, 'y2' if f == 0 else 'c1')
            # ljus ytterkant uppe/vänster, mörkare inre
            for i in range(L):
                px(lay, cx + sx * i, cy if sy == 1 else cy + sy, 'c1' if f == 0 else 'white')
                px(lay, cx if sx == 1 else cx + sx, cy + sy * i, 'c1' if f == 0 else 'white')
            for i in range(1, L):
                px(lay, cx + sx * i, cy + sy if sy == 1 else cy, 'y3' if f == 0 else 'y2')
                px(lay, cx + sx if sx == 1 else cx, cy + sy * i, 'y3' if f == 0 else 'y2')
        commit(im, lay, 'ink')
        fr.append(im)
    return strip(fr)


def err():
    fr = []
    for f in range(2):
        im = new(T, T)
        for y in range(T):
            for x in range(T):
                d = min(x, y, T - 1 - x, T - 1 - y)
                corner = (x in (0, T - 1)) and (y in (0, T - 1))
                if corner:
                    continue
                if d == 0:
                    im.putpixel((x, y), col('r2') if f == 0 else col('r1'))
                elif d == 1:
                    im.putpixel((x, y), col('r1') if f == 0 else col('t1'))
                elif d == 2:
                    im.putpixel((x, y), A('r1', 120 if f == 0 else 170))
                elif d == 3:
                    im.putpixel((x, y), A('r1', 45 if f == 0 else 90))
                elif d == 4 and f == 1:
                    im.putpixel((x, y), A('r1', 36))
        fr.append(im)
    return strip(fr)


def glow(c_core, c_mid, c_out, sparkle=False):
    fr = []
    mul = [0.55, 0.8, 1.0, 0.8]
    for f in range(4):
        im = new(28, 28)
        for y in range(28):
            for x in range(28):
                # avstånd till rutans kant (rutan = 2..25), avrundade hörn
                dx = max(2 - x, 0, x - 25); dy = max(2 - y, 0, y - 25)
                if dx or dy:
                    d = math.hypot(dx, dy)                # utanför
                    a = {1: 150, 2: 70}.get(int(round(d)), 0)
                    c = c_mid if d < 1.5 else c_out
                else:
                    d = min(x - 2, y - 2, 25 - x, 25 - y)  # innanför
                    a = {0: 230, 1: 150, 2: 90, 3: 48, 4: 20}.get(d, 0)
                    c = c_core if d == 0 else (c_mid if d <= 2 else c_out)
                a = int(a * mul[f])
                if a > 8:
                    im.putpixel((x, y), A(c, a))
        if sparkle:
            pts = [(4, 4), (23, 6), (6, 22), (22, 23)]
            x, y = pts[f]
            for (dx, dy, a) in ((0, 0, 255), (-1, 0, 200), (1, 0, 200), (0, -1, 200), (0, 1, 200), (-2, 0, 90), (2, 0, 90), (0, -2, 90), (0, 2, 90)):
                bl(im, x + dx, y + dy, 'white', a)
        fr.append(im)
    return strip(fr)


def bed():
    im = new(24, 24)
    I = col('inkwarm')
    # överkant och vänsterkant: plankans ovansida + skugga in mot jorden
    def top(x, y, c): px(im, x, y, c)
    cols_t = ['e5', 'e1', 'e1', 'e2', 'e2', 'e3', 'e6']
    for i in range(24):
        for k, c in enumerate(cols_t):
            px(im, i, k, c)                 # över
            px(im, k, i, c)                 # vänster
    # höger: ovansida
    cols_r = ['e6', 'e1', 'e2', 'e2', 'e3', 'e4', 'e5']
    for i in range(24):
        for k, c in enumerate(cols_r):
            px(im, 17 + k, i, c)
    # nederkant: ovansida (3 px) + framsida (3 px)
    cols_b = ['e6', 'e1', 'e2', 'e2', 'e4', 'e4', 'e5']
    for i in range(24):
        for k, c in enumerate(cols_b):
            px(im, i, 17 + k, c)
    # mitten genomskinlig + inre skuggor (ljus uppifrån vänster)
    for y in range(7, 17):
        for x in range(7, 17):
            im.putpixel((x, y), CLEAR)
    for i in range(7, 17):
        im.putpixel((i, 7), A('e6', 80)); im.putpixel((7, i), A('e6', 80))
    # hörn: gör om så att plankorna möts snyggt
    for k, c in enumerate(cols_t):          # övre vänstra: diagonal fog
        for i in range(k, 7):
            px(im, i, k, c); px(im, k, i, c)
    for k in range(7):                      # övre högra
        for i in range(7):
            x = 17 + i; y = k
            c = cols_t[k] if (6 - i) >= k else cols_r[i]
            px(im, x, y, c)
    for k in range(7):                      # nedre vänstra
        for i in range(7):
            x = i; y = 17 + k
            c = cols_t[i] if (6 - k) >= i else cols_b[k]
            px(im, x, y, c)
    for k in range(7):                      # nedre högra
        for i in range(7):
            x = 17 + i; y = 17 + k
            c = cols_b[k] if k >= i else cols_r[i]
            px(im, x, y, c)
    # ytterkontur runt om
    for i in range(24):
        px(im, i, 0, I); px(im, i, 23, I); px(im, 0, i, I); px(im, 23, i, I)
    # hörnbeslag i mässing
    def bracket(x0, y0, sx, sy):
        for i in range(6):
            for k in range(3):
                px(im, x0 + sx * i, y0 + sy * k, 'y4'); px(im, x0 + sx * k, y0 + sy * i, 'y4')
        for i in range(6):
            px(im, x0 + sx * i, y0 if sy == 1 else y0 + sy * 2, 'y3')
            px(im, x0 if sx == 1 else x0 + sx * 2, y0 + sy * i, 'y3')
        for i in range(6):
            px(im, x0 + sx * i, y0 + sy * 2 if sy == 1 else y0, 'y5')
            px(im, x0 + sx * 2 if sx == 1 else x0, y0 + sy * i, 'y5')
        ax = x0 + sx; ay = y0 + sy
        px(im, ax, ay, 'c1')                 # nit
        px(im, x0 + sx * 4, ay, 'c1'); px(im, ax, y0 + sy * 4, 'c1')
    bracket(1, 1, 1, 1); bracket(22, 1, -1, 1); bracket(1, 22, 1, -1); bracket(22, 22, -1, -1)
    # hörnen lätt rundade
    for (x, y) in ((0, 0), (23, 0), (0, 23), (23, 23)):
        im.putpixel((x, y), CLEAR)
    for (x, y) in ((1, 1), (22, 1), (1, 22), (22, 22)):
        px(im, x, y, I)
    return im


CLUE = {'': ('c1', 'white', 'c3'), '_ok': ('g2', 'g1', 'g3'), '_bad': ('#f8a48e', '#ffd0b8', 't3')}


def clue_top(kind):
    base, hi, lo = CLUE[kind]
    im = new(24, 16)
    lay = layer(im)
    rect(lay, 10, 12, 4, 3, 'e2'); vl(lay, 13, 12, 14, 'e3'); vl(lay, 10, 12, 14, 'e1')
    commit(im, lay, 'inkwarm')
    lay = layer(im)
    rrect(lay, 2, 1, 20, 11, base, 2)
    hl(lay, 4, 19, 1, hi); hl(lay, 3, 20, 2, hi)
    hl(lay, 4, 19, 11, 'e2'); vl(lay, 21, 3, 9, lo); hl(lay, 3, 20, 10, lo); px(lay, 2, 10, 'e2'); px(lay, 21, 10, 'e2'); px(lay, 3, 11, 'e2'); px(lay, 20, 11, 'e2')
    px(lay, 3, 2, 'white' if kind == '' else hi)
    if kind == '_ok':
        for (x, y) in ((17, 3), (18, 4), (19, 3), (20, 2)):
            px(lay, x, y, 'g6')
    if kind == '_bad':
        for (x, y) in ((18, 2), (20, 2), (19, 3), (18, 4), (20, 4)):
            px(lay, x, y, 'r3')
    commit(im, lay, 'inkwarm')
    return im


def clue_left(kind):
    base, hi, lo = CLUE[kind]
    im = new(16, 24)
    lay = layer(im)
    rect(lay, 12, 11, 3, 3, 'e2'); hl(lay, 12, 14, 13, 'e3'); hl(lay, 12, 14, 11, 'e1')
    commit(im, lay, 'inkwarm')
    lay = layer(im)
    rrect(lay, 1, 6, 12, 13, base, 2)
    hl(lay, 3, 10, 6, hi); hl(lay, 2, 11, 7, hi)
    hl(lay, 3, 10, 18, 'e2'); vl(lay, 12, 8, 16, lo); hl(lay, 2, 11, 17, lo); px(lay, 1, 17, 'e2'); px(lay, 12, 17, 'e2'); px(lay, 2, 18, 'e2'); px(lay, 11, 18, 'e2')
    px(lay, 2, 7, 'white' if kind == '' else hi)
    if kind == '_ok':
        for (x, y) in ((8, 8), (9, 9), (10, 8), (11, 7)):
            px(lay, x, y, 'g6')
    if kind == '_bad':
        for (x, y) in ((9, 7), (11, 7), (10, 8), (9, 9), (11, 9)):
            px(lay, x, y, 'r3')
    commit(im, lay, 'inkwarm')
    return im


def build(reg):
    F = 'board'
    for i, n in enumerate('abc'):
        reg.add('soil_sun_' + n, soil_sun(21 + i * 7), F)
        reg.add('soil_shade_' + n, soil_shade(40 + i * 5), F)
    reg.add('sunray', sunray(), F, 4, 3)
    reg.add('shade_fx', shade_fx(), F, 4, 2)
    reg.add('log_a', log_a(), F)
    reg.add('log_b', log_b(), F)
    reg.add('stone', stone(), F)
    reg.add('pond', pond(), F, 4, 4)
    reg.add('mark_x', mark_x(), F)
    reg.add('cursor', cursor(), F, 2, 3)
    reg.add('err', err(), F, 2, 3)
    reg.add('hint_glow', glow('c1', '#8fe0cf', '#4fb9b0'), F, 4, 5)
    reg.add('ok_glow', glow('y1', 'y2', 'y3', sparkle=True), F, 4, 6)
    reg.add('bed', bed(), F, slice=8)
    for k in ('', '_ok', '_bad'):
        reg.add('clue_top' + k, clue_top(k), F)
        reg.add('clue_left' + k, clue_left(k), F)


def nine(dst, im, s, x, y, w, hh):
    """Rita en 9-slice (kanter dras ut)."""
    W, H = im.size
    xs = [(0, s, x, s), (s, W - 2 * s, x + s, w - 2 * s), (W - s, s, x + w - s, s)]
    ys = [(0, s, y, s), (s, H - 2 * s, y + s, hh - 2 * s), (H - s, s, y + hh - s, s)]
    for (sx, sw, dx, dw) in xs:
        for (sy, sh, dy, dh) in ys:
            if dw <= 0 or dh <= 0:
                continue
            part = im.crop((sx, sy, sx + sw, sy + sh)).resize((dw, dh), Image.NEAREST)
            paste(dst, part, dx, dy)


def board_demo(reg, n=6, seed=3, with_fx=True):
    """Provrabatt n×n med sol/skugga, ram, skyltar och föremål. Ger (bild, origo-x, origo-y) utan bakgrund."""
    I = reg.images
    rnd = random.Random(seed)
    ox, oy = 16 + 8, 16 + 8
    W = ox + n * T + 8; H = oy + n * T + 8
    im = new(W, H)
    sun = [[(x + y * 2 + (x * y) % 3) % 5 < 3 for x in range(n)] for y in range(n)]
    for y in range(n):
        for x in range(n):
            v = 'abc'[rnd.randint(0, 2)]
            paste(im, I['soil_sun_' + v] if sun[y][x] else I['soil_shade_' + v], ox + x * T, oy + y * T)
            if with_fx:
                fx = I['sunray'] if sun[y][x] else I['shade_fx']
                paste(im, fx.crop((0, 0, T, T)), ox + x * T, oy + y * T)
    paste(im, I['pond'].crop((0, 0, T, T)), ox + 4 * T, oy + 1 * T)
    paste(im, I['pond'].crop((T, 0, 2 * T, T)), ox + 5 * T, oy + 1 * T) if n > 5 else None
    paste(im, I['pond'].crop((2 * T, 0, 3 * T, T)), ox + 1 * T, oy + 4 * T)
    paste(im, I['mark_x'], ox + 2 * T, oy + 2 * T)
    paste(im, I['mark_x'], ox + 0 * T, oy + 3 * T)
    paste(im, I['err'].crop((0, 0, T, T)), ox + 3 * T, oy + 3 * T)
    paste(im, I['hint_glow'].crop((56, 0, 84, 28)), ox + 2 * T - 2, oy + 4 * T - 2)
    paste(im, I['ok_glow'].crop((56, 0, 84, 28)), ox + 4 * T - 2, oy + 4 * T - 2) if n > 4 else None
    nine(im, I['bed'], 8, ox - 7, oy - 7, n * T + 14, n * T + 14)
    paste(im, I['log_a'], ox + 1 * T, oy + 1 * T - 8)
    paste(im, I['log_b'], ox + 3 * T, oy + 0 * T - 8)
    paste(im, I['stone'], ox + 0 * T, oy + 5 * T - 8) if n > 5 else None
    paste(im, I['stone'], ox + 3 * T, oy + 2 * T - 8)
    paste(im, I['cursor'].crop((0, 0, 28, 28)), ox + 5 * T - 2 if n > 5 else ox + 3 * T - 2, oy + 3 * T - 2)
    for x in range(n):
        k = ['', '_ok', '_bad'][(x * 2 + 1) % 3 if x else 0]
        paste(im, I['clue_top' + k], ox + x * T, oy - 8 - 16)
    for y in range(n):
        k = ['', '_ok', '', '_bad'][y % 4]
        paste(im, I['clue_left' + k], ox - 8 - 16, oy + y * T)
    return im


def previews(reg):
    I = reg.images
    names = ['soil_sun_a', 'soil_sun_b', 'soil_sun_c', 'soil_shade_a', 'soil_shade_b', 'soil_shade_c', 'log_a', 'log_b', 'stone', 'mark_x',
             'bed', 'clue_top', 'clue_top_ok', 'clue_top_bad', 'clue_left', 'clue_left_ok', 'clue_left_bad']
    preview('a_board', [I[n] for n in names], scale=6, cols=6, bg='#b7b0a2')
    preview('a_board_anim', [I[n] for n in ('sunray', 'shade_fx', 'pond', 'cursor', 'err', 'hint_glow', 'ok_glow')], scale=5, cols=2, bg='#8d877b')
    d = board_demo(reg)
    bgim = new(d.width + 8, d.height + 8, col('s2'))
    paste(bgim, d, 4, 4)
    save_prev('a_board_demo', bgim, 5)
    gif('a_pond', frames_of(I['pond'], 24), 6, 250)
    # sol-ruta med överlägget animerat
    fr = []
    for f in range(4):
        b = new(72, 48)
        for i in range(3):
            paste(b, I['soil_sun_' + 'abc'[i]], i * 24, 0); paste(b, I['sunray'].crop((f * 24, 0, f * 24 + 24, 24)), i * 24, 0)
            paste(b, I['soil_shade_' + 'abc'[i]], i * 24, 24); paste(b, I['shade_fx'].crop((f * 24, 0, f * 24 + 24, 24)), i * 24, 24)
        fr.append(b)
    gif('a_soil_fx', fr, 6, 330)
