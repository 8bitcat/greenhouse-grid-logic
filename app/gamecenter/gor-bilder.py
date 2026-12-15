# -*- coding: utf-8 -*-
"""Prestationsbilderna till Game Center: python app/gamecenter/gor-bilder.py
Varje bild ritas i 64×64 «pixlar» av spelets egna ikoner (assets/icons, assets/plants, assets/board) och förstoras
16 gånger utan utjämning till 1024×1024 PNG utan alfa. Paletten är spelets (tools/pix/common.py).
Skriver app/gamecenter/bilder/<id>.png och en översikt _oversikt.png."""
import os, sys
from PIL import Image
HAR = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.abspath(os.path.join(HAR, '..', '..'))
sys.path.insert(0, os.path.join(ROT, 'tools', 'pix'))
from common import C  # noqa: E402

def ik(namn, f=0):
    """En ikon; remsor (plant_*) ger ruta f (rutorna är kvadratiska eller 24 breda)."""
    im = Image.open(os.path.join(ROT, 'assets', namn + '.png')).convert('RGBA')
    return im

def bas(bg, band, ram):
    im = Image.new('RGBA', (64, 64), C[bg])
    p = im.load()
    for y in range(64):               # platta band, mörkare nedåt (marken)
        for x in range(64):
            if y >= 46: p[x, y] = C[band]
            if y in (46,) : p[x, y] = C[ram]
    for i in range(64):               # ram, 2 px
        for k in (0, 1, 62, 63):
            p[i, k] = C[ram]; p[k, i] = C[ram]
    for k in (2, 61):                 # ljus innerkant uppe till vänster
        pass
    return im

def lagg(im, namn, x, y, skala=2, ruta=None):
    s = ik(namn)
    if ruta: s = s.crop(ruta)
    s = s.resize((s.width * skala, s.height * skala), Image.NEAREST)
    # markskugga
    sk = Image.new('RGBA', im.size, (0, 0, 0, 0))
    im.alpha_composite(s, (x, y))

def skugga(im, x, y, w):
    p = im.load()
    for xx in range(x, x + w):
        for yy in (y, y + 1):
            if 2 <= xx < 62 and 2 <= yy < 62:
                r, g, b, a = p[xx, yy]; p[xx, yy] = (int(r * .72), int(g * .72), int(b * .72), 255)

# id: (bakgrund, markband, ram, [(ikon, x, y, skala)])
B = {
 'first_bloom':   ('b2', 'g4', 'ink',  [('plants/icon_sunflower', 16, 14, 2)]),
 'solved_50':     ('g1', 'g4', 'ink',  [('plants/icon_fern', 6, 14, 2), ('icons/check', 34, 22, 1), ('plants/icon_mushroom', 30, 14, 2)]),
 'solved_250':    ('y1', 'e2', 'inkwarm', [('icons/pot', 6, 14, 2), ('icons/trowel', 28, 14, 2)]),
 'solved_500':    ('y2', 'e3', 'inkwarm', [('icons/trophy', 8, 2, 3)]),
 'stars_300':     ('b6', 'b7', 'ink2', [('icons/star_big', 8, 0, 2)]),
 'stars_1000':    ('b7', 'ink2', 'ink2', [('icons/star_big', 2, 16, 1), ('icons/star_big', 38, 16, 1), ('icons/star_big', 8, -4, 2)]),
 'perfect_100':   ('b2', 'b4', 'inkblue', [('icons/drop', 2, 14, 2), ('icons/star_big', 30, 20, 1)]),
 'streak_7':      ('t1', 't3', 'inkwarm', [('icons/calendar', 4, 14, 2), ('icons/streak', 30, 14, 2)]),
 'streak_30':     ('t2', 't4', 'inkwarm', [('icons/streak', 16, 14, 2), ('icons/crown', 24, 0, 1)]),
 'orangery_done': ('c2', 'g4', 'ink',  [('plants/icon_fern', 2, 22, 1), ('plants/icon_mushroom', 46, 22, 1), ('plants/icon_sunflower', 16, 14, 2)]),
 'rockery_done':  ('s1', 's3', 'ink',  [('board/stone', 8, 14, 1), ('board/stone', 34, 14, 1), ('plants/icon_ivy', 16, 14, 2)]),
 'patch_done':    ('y1', 'e3', 'inkwarm', [('plants/icon_pumpkin', 16, 14, 2), ('icons/crown', 24, 2, 1)]),
 'maze_done':     ('g2', 'g5', 'ink',  [('plants/icon_orchid', 4, 6, 1), ('plants/icon_cactus', 44, 6, 1), ('plants/icon_tulip', 4, 28, 1), ('plants/icon_lily', 44, 28, 1), ('icons/key', 16, 12, 2)]),
 'herbarium':     ('c3', 'e2', 'inkwarm', [('icons/book', 4, 14, 2), ('plants/icon_tulip', 34, 22, 1), ('plants/icon_orchid', 44, 14, 1)]),
 'daily_fast':    ('b1', 'b3', 'inkblue', [('icons/calendar', 4, 14, 2), ('icons/clock', 30, 14, 2)]),
}
UT = os.path.join(HAR, 'bilder'); os.makedirs(UT, exist_ok=True)
alla = []
for pid, (bg, band, ram, saker) in B.items():
    im = bas(bg, band, ram)
    for namn, x, y, sk in saker:
        s = ik(namn)
        w, hh = s.width * sk, s.height * sk
        skugga(im, x + 3 + (w // 8), min(60, y + hh + 2) if y + hh < 46 else y + hh, max(4, w - 6 - w // 4))
    for namn, x, y, sk in saker:
        s = ik(namn); s = s.resize((s.width * sk, s.height * sk), Image.NEAREST)
        im.alpha_composite(s, (x + 4, y + 4))
    stor = im.resize((1024, 1024), Image.NEAREST).convert('RGB')
    stor.save(os.path.join(UT, pid + '.png'), optimize=True)
    alla.append(im.resize((256, 256), Image.NEAREST).convert('RGB'))
ov = Image.new('RGB', (5 * 264, 3 * 264), (40, 40, 40))
for i, a in enumerate(alla): ov.paste(a, (4 + (i % 5) * 264, 4 + (i // 5) * 264))
ov.save(os.path.join(UT, '_oversikt.png'))
print('klart:', len(alla), 'bilder')
