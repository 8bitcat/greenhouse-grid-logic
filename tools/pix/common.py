# -*- coding: utf-8 -*-
"""Gemensamma hjälpmedel för pixelgrafiken i Greenhouse Grid Logic (alla tre grafiker importerar den här).
Paletten och konturen gäller alla tre grafikerna. Lägg egna hjälpfunktioner i din egen mapp (tools/pix/a|b|c).

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from common import *
"""
import os, json
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ASSETS = os.path.join(ROOT, 'assets')
PREV = os.path.join(ASSETS, '_preview')


def h(s, a=255):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


# ---------- paletten (håll dig till den; enstaka mellantoner får läggas till) ----------
P = {
    # Omritningen 23 dec 2026 (Opus 5.6): varmare ramper med färgskiftning – ljuset drar åt gult, skuggan åt brunt/blåviolett.
    # konturer (aldrig svart; själva konturen räknas ur grannfärgen i outline())
    'ink': '#263a2a', 'ink2': '#1f2a20', 'inkwarm': '#4a2a22', 'inkblue': '#2c3558',
    # grönt (blad)
    'g1': '#eef4a6', 'g2': '#c2de68', 'g3': '#8fc64c', 'g4': '#5fa145', 'g5': '#3f7d42', 'g6': '#2b5a3e',
    # kräm / papper / glasblänk
    'c1': '#fff8ec', 'c2': '#f8edd2', 'c3': '#e8d6b0', 'c4': '#cdb68c', 'c5': '#a48c68',
    # solgult
    'y1': '#fff2a4', 'y2': '#fcd95e', 'y3': '#f4b93c', 'y4': '#d98c2c', 'y5': '#a5602a',
    # terrakotta / rött
    't1': '#fbc49a', 't2': '#f0a072', 't3': '#e07c50', 't4': '#c0573c', 't5': '#923d32', 't6': '#66292c',
    'r1': '#f4705a', 'r2': '#d44446', 'r3': '#982c40',
    # rosa / lila (orkidé, tulpan)
    'p1': '#ffd9de', 'p2': '#f7a3bd', 'p3': '#de6a9a', 'p4': '#a64b86', 'v1': '#dcbcf4', 'v2': '#a880da', 'v3': '#6f52a6',
    # jord / trä
    'e1': '#ecc088', 'e2': '#cd955a', 'e3': '#a66f3f', 'e4': '#7c4d2e', 'e5': '#583524', 'e6': '#3c241e',
    # skugga / blått (skuggrutor, vatten, glas, himmel)
    'b1': '#eaf8ee', 'b2': '#c0e8e6', 'b3': '#8bcfdc', 'b4': '#52a2cc', 'b5': '#3b77ac', 'b6': '#325186', 'b7': '#2a3763',
    # järn (växthusets stomme) och sten
    'i1': '#d6dcc4', 'i2': '#a3b298', 'i3': '#6e826c', 'i4': '#475a4a', 'i5': '#2e3c33',
    's1': '#eaddc2', 's2': '#c9b89a', 's3': '#998771', 's4': '#6c5b51',
    # hud (fru Fernsby) och hår
    'k1': '#ffdfbe', 'k2': '#f5be94', 'k3': '#da9672', 'k4': '#ad6a56', 'h1': '#f8f0e2', 'h2': '#d8ccba', 'h3': '#a6968a',
    'white': '#fffdf6',
}
C = {k: h(v) for k, v in P.items()}
CLEAR = (0, 0, 0, 0)


def new(w, hh, fill=CLEAR):
    return Image.new('RGBA', (w, hh), fill)


def px(im, x, y, c):
    """Sätt en pixel (c = färgnamn ur P, hexsträng eller tuple). Utanför bilden = ingenting."""
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col(c))


def col(c):
    if isinstance(c, tuple):
        return c
    if c in C:
        return C[c]
    return h(c)


def rect(im, x, y, w, hh, c):
    c = col(c)
    for yy in range(max(0, y), min(im.height, y + hh)):
        for xx in range(max(0, x), min(im.width, x + w)):
            im.putpixel((xx, yy), c)


def grid(im, x, y, rows, legend):
    """Rita ett teckenrutnät: rows = lista av strängar, legend = {tecken: färg}; '.' och ' ' = genomskinligt."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in '. ':
                continue
            px(im, x + i, y + j, legend[ch])


MORKA = {'ink', 'ink2', 'inkwarm', 'inkblue', '#2a5239', '#263a2a'}


def selout(cols, k=0.42, w=0.4):
    """Konturfärgen ur grannfärgerna: snittet × k, blandat w mot varm brunlila. Aldrig svart."""
    n = len(cols)
    b = (42, 28, 30)
    return tuple(int(round((sum(c[i] for c in cols) / n * k) * (1 - w) + b[i] * w)) for i in range(3)) + (255,)


def outline(im, c='ink', diagonal=False):
    """1 px kontur runt allt som inte är genomskinligt. En mörk konturfärg betyder sel-out: konturen får en mörkare ton
    av färgen innanför. En ljus färg (till exempel en vit kant) ritas som den är."""
    fast = None if (isinstance(c, str) and c in MORKA) else col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            g = [a[x + dx, y + dy] for dx, dy in nb if 0 <= x + dx < w and 0 <= y + dy < hh and a[x + dx, y + dy][3] != 0]
            if g:
                out[x, y] = fast or selout(g)
    return im


def strip(frames):
    """Sätt ihop lika stora bildrutor till en vågrät remsa."""
    w, hh = frames[0].size
    out = new(w * len(frames), hh)
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * w, 0))
    return out


def save(im, rel):
    """Spara under assets/<rel> (skapar mappen)."""
    p = os.path.join(ASSETS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)
    return rel.replace('\\', '/')


def preview(name, images, scale=4, cols=8, bg='#6a9a5b', pad=4):
    """Översiktsbild assets/_preview/<name>.png: bilderna i ett rutnät, förstorade (titta på den med Read!)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in images) + pad; ch = max(i.height for i in images) + pad
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new('RGBA', (cw * min(cols, len(images)) + pad, ch * rows + pad), h(bg))
    for n, im in enumerate(images):
        sheet.alpha_composite(im, (pad + (n % cols) * cw, pad + (n // cols) * ch))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def write_manifest(letter, data):
    """assets/manifest-<letter>.json (a = miljö, b = figurer, c = gränssnitt)."""
    p = os.path.join(ASSETS, 'manifest-%s.json' % letter)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return p
