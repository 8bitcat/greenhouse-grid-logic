# -*- coding: utf-8 -*-
"""A1 – rabatten (pusslets rutor och föremål)."""
from lib import *

T = 24

SUNC = dict(base='#dcb07c', lite='#efcf9c', dark='#bf9363', deep='#a2764b', stripe='#f3d58c', stripe2='#e8c283',
            joint='#a57a4f', edge='#e6bf8c')
SHDC = dict(base='#605c7e', lite='#7b779c', dark='#4c486a', deep='#3d3a59', joint='#383554', edge='#6b678a',
            dew='#a7b4d6', dew2='b1')


def soil_sun(seed):
    rnd = random.Random(seed)
    im = new(T, T, col(SUNC['base']))
    # gula ljusränder snett över rutan (går ihop över rutgränserna: period 12)
    for y in range(T):
        for x in range(T):
            k = (x - y) % 12
            if k in (0, 1):
                px(im, x, y, SUNC['stripe'])
            elif k in (2, 11) and (x + y) % 2 == 0:
                px(im, x, y, SUNC['stripe2'])
    # jordklumpar (ljus topp, mörk skugga nere till höger)
    used = []
    def free(x, y):
        return all(abs(x - a) > 3 or abs(y - b) > 3 for a, b in used)
    n = 0
    while n < 7:
        x = rnd.randint(2, 19); y = rnd.randint(2, 19)
        if not free(x, y):
            continue
        used.append((x, y)); n += 1
        kind = rnd.choice('AABBC')
        if kind == 'A':
            px(im, x, y, SUNC['lite']); px(im, x + 1, y, SUNC['lite'])
            px(im, x, y + 1, SUNC['dark']); px(im, x + 1, y + 1, SUNC['dark']); px(im, x + 2, y + 1, SUNC['deep'])
        elif kind == 'B':
            px(im, x, y, SUNC['lite']); px(im, x + 1, y + 1, SUNC['dark'])
        else:   # småsten
            px(im, x, y, 's1'); px(im, x + 1, y, 's2'); px(im, x + 1, y + 1, SUNC['deep']); px(im, x, y + 1, 's2')
    for i in range(5):
        px(im, rnd.randint(1, 21), rnd.randint(1, 21), SUNC['dark'])
    # fog och ljus kant
    for i in range(T):
        px(im, i, 0, SUNC['edge']); px(im, 0, i, SUNC['edge'])
    for i in range(T):
        px(im, i, T - 1, SUNC['joint']); px(im, T - 1, i, SUNC['joint'])
    return im


def soil_shade(seed):
    rnd = random.Random(seed)
    im = new(T, T, col(SHDC['base']))
    used = []
    def free(x, y, d=3):
        return all(abs(x - a) > d or abs(y - b) > d for a, b in used)
    # daggprickar i ett glest, förskjutet mönster (läsbart även utan färg)
    for (x, y) in ((4, 4), (16, 3), (10, 9), (21, 11), (5, 15), (15, 17), (10, 21)):
        x += rnd.randint(-1, 1); y += rnd.randint(-1, 1)
        used.append((x, y))
        px(im, x, y, SHDC['dew']); px(im, x + 1, y + 1, SHDC['deep'])
        px(im, x, y + 1, SHDC['dark'])
    n = 0
    while n < 5:
        x = rnd.randint(2, 19); y = rnd.randint(2, 19)
        if not free(x, y):
            continue
        used.append((x, y)); n += 1
        if rnd.random() < 0.6:
            px(im, x, y, SHDC['lite']); px(im, x + 1, y, SHDC['lite'])
            px(im, x, y + 1, SHDC['dark']); px(im, x + 1, y + 1, SHDC['dark']); px(im, x + 2, y + 1, SHDC['deep'])
        else:
            px(im, x, y, SHDC['lite']); px(im, x + 1, y + 1, SHDC['dark'])
    for i in range(4):
        px(im, rnd.randint(1, 21), rnd.randint(1, 21), SHDC['dark'])
    for i in range(T):
        px(im, i, 0, SHDC['edge']); px(im, 0, i, SHDC['edge'])
    for i in range(T):
        px(im, i, T - 1, SHDC['joint']); px(im, T - 1, i, SHDC['joint'])
    return im


def sunray():
    fr = []
    for f in range(4):
        im = new(T, T)
        for y in range(T):
            for x in range(T):
                k = (x - y - 3 * f) % 12
                a = {0: 26, 1: 58, 2: 58, 3: 26}.get(k, 0)
                if a:
                    im.putpixel((x, y), A('y1', a))
        # glitter som vandrar längs ränderna
        for (gx, gy) in ((5, 4), (15, 14), (19, 6), (8, 17)):
            x = (gx + 3 * f) % T; y = gy
            if (x - y - 3 * f) % 12 in (1, 2):
                im.putpixel((x, y), A('c1', 150))
        fr.append(im)
    return strip(fr)


def shade_fx():
    fr = []
    blobs = [(6, 5, 4, 2, 0), (17, 8, 3, 2, 1), (9, 15, 4, 2.2, 2), (19, 18, 3, 1.8, 3), (3, 20, 2.5, 1.5, 1)]
    sway = [0, 1, 0, -1]
    for f in range(4):
        im = new(T, T)
        for (cx, cy, rx, ry, ph) in blobs:
            ox = sway[(f + ph) % 4]; oy = sway[(f + ph + 1) % 4] if ph % 2 else 0
            for y in range(T):
                for x in range(T):
                    # bladform: ellips som smalnar åt höger
                    nx = (x - cx - ox) / rx; ny = (y - cy - oy) / ry
                    if nx * nx + ny * ny * (1 + 0.5 * nx) <= 1:
                        im.putpixel((x, y), A('b7', 52))
        fr.append(im)
    return strip(fr)


def log_a():
    im = new(24, 32)
    lay = layer(im)
    rnd = random.Random(5)
    # stam
    cyl(lay, 5, 14, 14, 15, ['e3', 'e4', 'e4', 'e5', 'e5', 'e6'])
    # rötter som breder ut sig
    for (x, y, c) in ((4, 27, 'e4'), (4, 28, 'e4'), (3, 28, 'e3'), (3, 29, 'e4'), (4, 29, 'e4'), (2, 30, 'e4'), (3, 30, 'e4'), (4, 30, 'e5'),
                      (19, 27, 'e5'), (19, 28, 'e5'), (20, 29, 'e5'), (19, 29, 'e5'), (20, 30, 'e6'), (21, 30, 'e6'), (19, 30, 'e5')):
        px(lay, x, y, c)
    hl(lay, 5, 18, 29, 'e5'); hl(lay, 5, 18, 30, 'e5')
    for x in (5, 6, 7):
        px(lay, x, 29, 'e4'); px(lay, x, 30, 'e4')
    hl(lay, 9, 12, 30, 'e6'); px(lay, 14, 29, 'e6'); px(lay, 15, 30, 'e6')
    # barkfåror
    for x in (8, 11, 14, 16):
        y = 17 + rnd.randint(0, 2)
        while y < 28:
            ln = rnd.randint(2, 4)
            vl(lay, x, y, min(28, y + ln), 'e6' if x > 9 else 'e5')
            y += ln + rnd.randint(2, 3)
    vl(lay, 7, 18, 22, 'e2'); vl(lay, 7, 25, 26, 'e2'); px(lay, 6, 20, 'e2')
    # snittyta
    ell(lay, 11.5, 13.5, 7.2, 3.6, 'e2')
    ell(lay, 11.5, 13.2, 6.3, 2.9, 'e1')
    for (x, y) in ((8, 12), (9, 11), (10, 11), (11, 11), (12, 11), (13, 11), (14, 12), (15, 13), (14, 14), (13, 15), (12, 15), (11, 15), (10, 15), (9, 15), (8, 14), (7, 13)):
        px(lay, x, y, 'e2')
    px(lay, 11, 13, 'e3'); px(lay, 12, 13, 'e3'); px(lay, 10, 13, 'e2'); px(lay, 13, 13, 'e2')
    hl(lay, 6, 17, 17, 'e5'); px(lay, 5, 16, 'e5'); px(lay, 18, 16, 'e5')      # skugga under kanten
    # mossa över vänstra kanten
    for (x, y, c) in ((4, 13, 'g4'), (5, 12, 'g3'), (6, 11, 'g3'), (7, 11, 'g2'), (5, 13, 'g3'), (6, 12, 'g2'), (7, 12, 'g3'), (8, 11, 'g3'), (4, 14, 'g4'), (5, 14, 'g4'),
                      (6, 13, 'g3'), (5, 15, 'g4'), (6, 14, 'g4'), (4, 15, 'g5'), (5, 16, 'g5'), (6, 15, 'g5'), (7, 13, 'g4'), (4, 16, 'g5'), (6, 16, 'g4'), (6, 17, 'g5'),
                      (5, 17, 'g5'), (7, 16, 'g5'), (5, 18, 'g5'), (16, 12, 'g3'), (17, 13, 'g4'), (17, 12, 'g3'), (18, 14, 'g4'), (18, 15, 'g5'), (17, 16, 'g5')):
        px(lay, x, y, c)
    # kvist med blad
    px(lay, 19, 20, 'e4'); px(lay, 20, 19, 'e4'); px(lay, 21, 18, 'e3')
    px(lay, 21, 17, 'g3'); px(lay, 22, 17, 'g4'); px(lay, 22, 16, 'g3')
    commit(im, lay, 'inkwarm')
    return im


def log_b():
    im = new(24, 32)
    lay = layer(im)
    rnd = random.Random(11)
    # liggande stock
    rows = ['e3', 'e3', 'e4', 'e4', 'e4', 'e4', 'e5', 'e5', 'e5', 'e6', 'e6']
    for j, c in enumerate(rows):
        y = 19 + j
        ins = 1 if j in (0, 10) else 0
        hl(lay, 5 + ins, 21 - ins - (1 if j in (0, 10) else 0), y, c)
    vl(lay, 22, 21, 27, 'e6')
    # bark: korta vågräta streck
    for (x, y, l, c) in ((9, 21, 4, 'e2'), (15, 20, 3, 'e2'), (11, 23, 5, 'e5'), (17, 24, 3, 'e5'), (9, 26, 3, 'e6'), (14, 27, 5, 'e4'), (18, 22, 2, 'e3'), (10, 28, 2, 'e5')):
        hl(lay, x, x + l - 1, y, c)
    # snittyta till vänster
    ell(lay, 5.5, 24, 3.6, 5.6, 'e2')
    ell(lay, 5.3, 23.8, 2.7, 4.7, 'e1')
    for (x, y) in ((5, 21), (4, 22), (4, 23), (4, 25), (5, 27), (6, 26), (7, 24), (7, 23), (6, 22)):
        px(lay, x, y, 'e2')
    px(lay, 5, 24, 'e3'); px(lay, 6, 24, 'e2')
    # grenstump och kvist som sticker upp
    vl(lay, 16, 15, 18, 'e4'); vl(lay, 17, 14, 18, 'e5'); px(lay, 16, 14, 'e3')
    px(lay, 17, 13, 'e4'); px(lay, 18, 12, 'e4'); px(lay, 18, 11, 'e3')
    leaf(lay, 18, 10, 21, 7, 1.3, 'g3', 'g4')
    leaf(lay, 17, 12, 13, 9, 1.2, 'g2', 'g4')
    # mossa ovanpå
    for (x, y, c) in ((7, 18, 'g3'), (8, 18, 'g2'), (9, 18, 'g3'), (10, 18, 'g3'), (11, 18, 'g4'), (8, 17, 'g3'), (9, 17, 'g2'), (10, 17, 'g3'),
                      (7, 19, 'g4'), (8, 19, 'g3'), (9, 19, 'g4'), (10, 19, 'g4'), (11, 19, 'g5'), (12, 19, 'g4'), (12, 18, 'g3'), (8, 20, 'g5'), (10, 20, 'g5'), (9, 21, 'g5'), (12, 20, 'g5'),
                      (19, 18, 'g3'), (20, 18, 'g4'), (20, 19, 'g4'), (21, 19, 'g5'), (19, 19, 'g3'), (20, 20, 'g5'), (13, 19, 'g5')):
        px(lay, x, y, c)
    hl(lay, 4, 21, 30, 'e6')
    commit(im, lay, 'inkwarm')
    return im


def stone():
    im = new(24, 32)
    lay = layer(im)
    clipb = lambda x, y: y <= 30
    ball(lay, 11.5, 21.5, 10.2, 9.6, ['s1', 's2', 's2', 's3', 's4'], dith=0.9, clip=clipb)
    ball(lay, 15.5, 24, 6.5, 6.6, ['s2', 's2', 's3', 's3', 's4'], dith=0.9, clip=clipb)
    # plan ljus yta uppe till vänster och spricka
    for (x, y) in ((6, 17), (7, 16), (8, 16), (7, 17), (8, 17), (9, 16), (6, 18)):
        px(lay, x, y, 'c1')
    for (x, y) in ((13, 19), (14, 20), (14, 21), (15, 22), (15, 23), (16, 24), (13, 21)):
        px(lay, x, y, 's4')
    for (x, y) in ((12, 19), (13, 20), (14, 22), (15, 24)):
        px(lay, x, y, 's1')
    hl(lay, 4, 19, 30, 's4'); hl(lay, 3, 8, 29, 's3')
    # mossa på toppen
    for (x, y, c) in ((8, 12, 'g3'), (9, 12, 'g2'), (10, 12, 'g3'), (11, 12, 'g3'), (12, 12, 'g4'), (13, 12, 'g4'), (7, 13, 'g3'), (8, 13, 'g2'), (9, 13, 'g3'), (10, 13, 'g3'),
                      (11, 13, 'g4'), (12, 13, 'g4'), (13, 13, 'g4'), (14, 13, 'g5'), (15, 13, 'g4'), (6, 14, 'g4'), (7, 14, 'g3'), (8, 14, 'g4'), (9, 14, 'g4'), (10, 14, 'g5'), (11, 14, 'g4'),
                      (12, 14, 'g5'), (14, 14, 'g5'), (15, 14, 'g5'), (16, 14, 'g4'), (5, 15, 'g4'), (6, 15, 'g5'), (8, 15, 'g5'), (11, 15, 'g5'), (16, 15, 'g5'), (17, 15, 'g5'), (5, 16, 'g5'),
                      (17, 16, 'g5'), (11, 16, 'g5'), (18, 17, 'g5'),
                      (3, 27, 'g4'), (4, 28, 'g4'), (3, 28, 'g5'), (2, 28, 'g4'), (19, 28, 'g5'), (20, 27, 'g4'), (20, 28, 'g5')):
        px(lay, x, y, c)
    commit(im, lay, 'ink')
    return im


def pond():
    fr = []
    # stenar runt kanten: (x, y, w, h)
    stones = [(0, 0, 5, 3), (6, 0, 6, 2), (13, 0, 4, 3), (18, 0, 6, 2),
              (0, 4, 2, 5), (0, 10, 3, 4), (0, 15, 2, 5),
              (22, 3, 2, 5), (21, 9, 3, 5), (22, 15, 2, 5),
              (0, 21, 6, 3), (7, 22, 5, 2), (13, 21, 5, 3), (19, 21, 5, 3)]
    glints = [(6, 7, 3), (14, 6, 2), (10, 12, 4), (16, 15, 3), (7, 17, 2), (13, 18, 2)]
    for f in range(4):
        im = new(T, T, col('#4f5a5c'))
        # vatten
        rect(im, 2, 2, 20, 20, 'b4')
        for y in range(2, 22):
            for x in range(2, 22):
                d = (x - 2) + (y - 2)
                if d < 9 + (bay(x, y) * 4):
                    px(im, x, y, 'b5')         # skugga under kanten uppe till vänster
                elif d > 27 - bay(x, y) * 4:
                    px(im, x, y, 'b3')         # ljusare, grundare nere till höger
        hl(im, 2, 21, 2, 'b6'); hl(im, 2, 21, 3, 'b6'); vl(im, 2, 2, 21, 'b6'); vl(im, 3, 3, 20, 'b6')
        # glitter som rör sig
        for i, (gx, gy, gl) in enumerate(glints):
            ph = (f + i) % 4
            if ph == 3:
                continue
            x = gx + (1 if ph == 1 else 0)
            l = gl if ph != 2 else max(1, gl - 1)
            hl(im, x, x + l - 1, gy, 'b2')
            if ph == 1:
                px(im, x + l // 2, gy, 'white')
        # stenkant
        for (x, y, w, hh) in stones:
            rect(im, x, y, w, hh, 's2')
            hl(im, x, x + w - 1, y, 's1'); vl(im, x, y, y + hh - 1, 's1')
            hl(im, x, x + w - 1, y + hh - 1, 's3'); vl(im, x + w - 1, y, y + hh - 1, 's3')
            px(im, x + w - 1, y, 's2'); px(im, x, y + hh - 1, 's2')
        for (x, y, c) in ((5, 1, 'g4'), (5, 2, 'g5'), (12, 1, 'g4'), (2, 9, 'g4'), (1, 9, 'g5'), (20, 20, 'g4'), (21, 20, 'g5'), (12, 22, 'g5'), (6, 22, 'g4'), (22, 8, 'g4')):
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
    cols_t = ['inkwarm', 'e1', 'e2', 'e2', 'e3', 'e4', 'inkwarm']
    for i in range(24):
        for k, c in enumerate(cols_t):
            px(im, i, k, c)                 # över
            px(im, k, i, c)                 # vänster
    # höger: ovansida
    cols_r = ['inkwarm', 'e2', 'e2', 'e3', 'e3', 'e4', 'inkwarm']
    for i in range(24):
        for k, c in enumerate(cols_r):
            px(im, 17 + k, i, c)
    # nederkant: ovansida (3 px) + framsida (3 px)
    cols_b = ['inkwarm', 'e1', 'e2', 'e3', 'e4', 'e5', 'inkwarm']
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
    # hörnbeslag i järn
    def bracket(x0, y0, sx, sy):
        for i in range(6):
            for k in range(3):
                px(im, x0 + sx * i, y0 + sy * k, 'i3'); px(im, x0 + sx * k, y0 + sy * i, 'i3')
        for i in range(6):
            px(im, x0 + sx * i, y0 if sy == 1 else y0 + sy * 2, 'i2')
            px(im, x0 if sx == 1 else x0 + sx * 2, y0 + sy * i, 'i2')
        for i in range(6):
            px(im, x0 + sx * i, y0 + sy * 2 if sy == 1 else y0, 'i4')
            px(im, x0 + sx * 2 if sx == 1 else x0, y0 + sy * i, 'i4')
        ax = x0 + sx; ay = y0 + sy
        px(im, ax, ay, 'i1')                 # nit
        px(im, x0 + sx * 4, ay, 'i1'); px(im, ax, y0 + sy * 4, 'i1')
    bracket(1, 1, 1, 1); bracket(22, 1, -1, 1); bracket(1, 22, 1, -1); bracket(22, 22, -1, -1)
    # hörnen lätt rundade
    for (x, y) in ((0, 0), (23, 0), (0, 23), (23, 23)):
        im.putpixel((x, y), CLEAR)
    for (x, y) in ((1, 1), (22, 1), (1, 22), (22, 22)):
        px(im, x, y, I)
    return im


CLUE = {'': ('c2', 'c1', 'c3'), '_ok': ('g2', 'g1', 'g3'), '_bad': ('#f4a48e', 't1', 't3')}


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
