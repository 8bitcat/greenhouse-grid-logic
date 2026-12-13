# -*- coding: utf-8 -*-
"""Gemensamma hjälpmedel för pixelgrafiken i Greenhouse Grid Logic (alla tre grafiker importerar den här).
ÄNDRA INTE filen (den delas) – lägg egna hjälpfunktioner i din egen mapp (tools/pix/a|b|c).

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
    # konturer (aldrig ren svart)
    'ink': '#1f3a2d', 'ink2': '#16281f', 'inkwarm': '#4a2b23', 'inkblue': '#27364f',
    # grönt (blad)
    'g1': '#e4f0b4', 'g2': '#b5d97a', 'g3': '#8cbf5f', 'g4': '#6a9a5b', 'g5': '#467a4b', 'g6': '#2d5a3d',
    # kräm / papper / glasblänk
    'c1': '#fffdf2', 'c2': '#f4f1de', 'c3': '#e3dcc0', 'c4': '#c9bf9d', 'c5': '#a39a7c',
    # solgult
    'y1': '#fff0a8', 'y2': '#f9d976', 'y3': '#f2c14e', 'y4': '#d99a2b', 'y5': '#a86f1c',
    # terrakotta / rött
    't1': '#f6b89a', 't2': '#e99a78', 't3': '#e07a5f', 't4': '#c45a44', 't5': '#96402f', 't6': '#6d2c22',
    'r1': '#f06b5a', 'r2': '#d1443f', 'r3': '#9e2b33',
    # rosa / lila (orkidé, tulpan)
    'p1': '#fbd3e0', 'p2': '#f2a0c0', 'p3': '#d96aa0', 'p4': '#a8508a', 'v1': '#cdb4f0', 'v2': '#9a7fd6', 'v3': '#6b54a8',
    # jord / trä
    'e1': '#d9b48a', 'e2': '#b98d62', 'e3': '#94683f', 'e4': '#6f4a2c', 'e5': '#4f331f', 'e6': '#36231a',
    # skugga / blått (skuggrutor, vatten, glas, himmel)
    'b1': '#e6f4f7', 'b2': '#bfe3ec', 'b3': '#8fc7dc', 'b4': '#5d9fc4', 'b5': '#3f74a3', 'b6': '#2c4f7a', 'b7': '#213559',
    # järn (växthusets stomme) och sten
    'i1': '#c8d3cc', 'i2': '#93a69c', 'i3': '#62786f', 'i4': '#3d524b', 'i5': '#273a35',
    's1': '#dcd6c8', 's2': '#b7b0a2', 's3': '#8d877b', 's4': '#66615a',
    # hud (fru Fernsby) och hår
    'k1': '#fbdcc0', 'k2': '#f0bd98', 'k3': '#d69a78', 'k4': '#b0735a', 'h1': '#f1eee6', 'h2': '#cfcac0', 'h3': '#a09a92',
    'white': '#ffffff',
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


def outline(im, c='ink', diagonal=False):
    """Lägg en 1 px kontur runt allt som inte är genomskinligt (ritar bara på genomskinliga pixlar)."""
    c = col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    out[x, y] = c
                    break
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
