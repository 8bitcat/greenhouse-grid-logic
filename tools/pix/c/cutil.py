# -*- coding: utf-8 -*-
"""Hjälpfunktioner för gränssnittsgrafiken (C)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *

# hörnrundningar: antal pixlar som skärs bort per rad, uppifrån
ROUND = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1], 6: [6, 4, 3, 2, 1, 1]}

# teckenförklaring för ikonrutnät
LEG = {
    'k': 'ink', 'K': 'ink2', 'w': 'inkwarm', 'n': 'inkblue',
    'a': 'g1', 'b': 'g2', 'c': 'g3', 'd': 'g4', 'e': 'g5', 'f': 'g6',
    'C': 'c1', 'D': 'c2', 'E': 'c3', 'F': 'c4', 'G': 'c5',
    'y': 'y1', 'Y': 'y2', 'o': 'y3', 'O': 'y4', 'u': 'y5',
    't': 't1', 'T': 't2', 'r': 't3', 'R': 't4', 's': 't5', 'S': 't6',
    'p': 'r1', 'P': 'r2', 'q': 'r3',
    'm': 'p1', 'M': 'p2', 'v': 'p3', 'V': 'p4',
    'h': 'e1', 'H': 'e2', 'i': 'e3', 'I': 'e4', 'z': 'e5', 'Z': 'e6',
    '1': 'b1', '2': 'b2', '3': 'b3', '4': 'b4', '5': 'b5', '6': 'b6', '7': 'b7',
    'A': 'i1', 'B': 'i2', 'x': 'i3', 'X': 'i4', 'J': 'i5',
    'g': 's1', 'N': 's2', 'Q': 's3', 'U': 's4',
    '8': 'k1', '9': 'k2', '0': 'k3',
    'W': 'white',
}


def rmask(x, y, w, hh, r=0, corners='tlrb'):
    """Mängd pixlar i en rundad rektangel. r = int eller (tl, tr, br, bl)."""
    if isinstance(r, int):
        r = (r, r, r, r)
    tl, tr, br, bl = [ROUND[k] for k in r]
    m = set()
    for j in range(hh):
        l = 0; rr = 0
        if j < len(tl): l = max(l, tl[j])
        if j < len(tr): rr = max(rr, tr[j])
        jb = hh - 1 - j
        if jb < len(bl): l = max(l, bl[jb])
        if jb < len(br): rr = max(rr, br[jb])
        for i in range(l, w - rr):
            m.add((x + i, y + j))
    return m


def circle(cx, cy, r):
    """Fylld cirkel; cx, cy får vara halvtal (mitt mellan pixlar)."""
    m = set()
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                m.add((x, y))
    return m


def erode(m, n=1):
    for _ in range(n):
        m = {(x, y) for (x, y) in m if (x + 1, y) in m and (x - 1, y) in m and (x, y + 1) in m and (x, y - 1) in m}
    return m


def edge(m, side):
    dx, dy = {'t': (0, -1), 'b': (0, 1), 'l': (-1, 0), 'r': (1, 0)}[side]
    return {(x, y) for (x, y) in m if (x + dx, y + dy) not in m}


def shift(m, dx, dy):
    return {(x + dx, y + dy) for (x, y) in m}


def paint(im, m, c):
    c = col(c)
    for (x, y) in m:
        if 0 <= x < im.width and 0 <= y < im.height:
            im.putpixel((x, y), c)


def blend(im, m, c, a):
    """Lägg färg c med alfa a (0–255) ovanpå det som finns (genomskinligt underlag får alfa a)."""
    c = col(c)
    for (x, y) in m:
        if not (0 <= x < im.width and 0 <= y < im.height):
            continue
        d = im.getpixel((x, y))
        if d[3] == 0:
            im.putpixel((x, y), (c[0], c[1], c[2], a))
        else:
            t = a / 255.0
            im.putpixel((x, y), (round(d[0] + (c[0] - d[0]) * t), round(d[1] + (c[1] - d[1]) * t),
                                 round(d[2] + (c[2] - d[2]) * t), d[3]))


def alpha(c, a):
    c = col(c)
    return (c[0], c[1], c[2], a)


def mix(c1, c2, t=0.5):
    a, b = col(c1), col(c2)
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def g(im, x, y, rows, extra=None):
    """Rita ett rutnät med den gemensamma teckenförklaringen LEG."""
    leg = LEG if not extra else dict(LEG, **extra)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in '. ':
                continue
            px(im, x + i, y + j, leg[ch])


def recolor(im, mp):
    """Byt färger: {från: till} (namn/hex)."""
    mp = {col(a)[:3]: col(b)[:3] for a, b in mp.items()}
    out = im.copy(); p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            c = p[x, y]
            if c[3] and c[:3] in mp:
                p[x, y] = mp[c[:3]] + (c[3],)
    return out


def nine(src, sl, w, hh, tile=False):
    """Dra ut en 9-slice till w×hh (som spelet gör). tile=True kaklar kanter och mitt i stället."""
    out = new(w, hh)
    sw, sh = src.size
    xs = [(0, sl, 0, sl), (sl, sw - sl, sl, w - sl), (sw - sl, sw, w - sl, w)]
    ys = [(0, sl, 0, sl), (sl, sh - sl, sl, hh - sl), (sh - sl, sh, hh - sl, hh)]
    for (sy0, sy1, dy0, dy1) in ys:
        for (sx0, sx1, dx0, dx1) in xs:
            if dx1 <= dx0 or dy1 <= dy0:
                continue
            part = src.crop((sx0, sy0, sx1, sy1))
            if tile:
                for yy in range(dy0, dy1, part.height):
                    for xx in range(dx0, dx1, part.width):
                        p = part.crop((0, 0, min(part.width, dx1 - xx), min(part.height, dy1 - yy)))
                        out.paste(p, (xx, yy))
            else:
                out.paste(part.resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out


def stretch_ok(src, sl):
    """Kontrollera att kanter och mitt tål att dras ut (samma pixlar längs utdragsriktningen)."""
    sw, sh = src.size; p = src.load(); bad = []
    for y in range(sh):
        if len({p[x, y] for x in range(sl, sw - sl)}) > 1:
            bad.append('rad %d' % y)
    for x in range(sw):
        if len({p[x, y] for y in range(sl, sh - sl)}) > 1:
            bad.append('kol %d' % x)
    return bad


def sheet(name, items, scale=4, cols=8, bgs=('#f4f1de', '#1f3a2d', '#6a9a5b'), pad=3):
    """Översiktsbild med samma bilder på flera bakgrunder (rad för rad)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in items) + pad; ch = max(i.height for i in items) + pad
    n = min(cols, len(items)); rows = (len(items) + cols - 1) // cols
    bw = cw * n + pad; bh = ch * rows + pad
    out = Image.new('RGBA', (bw, bh * len(bgs)))
    for b, bg in enumerate(bgs):
        blk = Image.new('RGBA', (bw, bh), h(bg))
        for k, im in enumerate(items):
            blk.alpha_composite(im, (pad + (k % cols) * cw, pad + (k // cols) * ch))
        out.paste(blk, (0, b * bh))
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    out.convert('RGB').save(p)
    return p
