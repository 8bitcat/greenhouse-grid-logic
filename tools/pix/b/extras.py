# -*- coding: utf-8 -*-
"""Ikoner 16x16 och fröpåsar 20x24 för växterna."""
from lib import *
import plants as PL


def _crop(im, x, y):
    return im.crop((x, y, x + 16, y + 16))


def _fit(im, keep='top'):
    """Beskär till innehållet och centrera i 16x16; för stora bilder beskärs (keep = vilken kant som behålls)."""
    c = im.crop(im.getbbox())
    if c.width > 16:
        l = (c.width - 16) // 2
        c = c.crop((l, 0, l + 16, c.height))
    if c.height > 16:
        c = c.crop((0, 0, c.width, 16)) if keep == 'top' else c.crop((0, c.height - 16, c.width, c.height))
    out = new(16, 16)
    out.alpha_composite(c, ((16 - c.width) // 2, (16 - c.height + 1) // 2))
    return out


def icon(name):
    if name == 'sunflower':
        return _fit(PL.sunflower(hy=12, R=4.6, pr=1.6, fr=4.0, ring=0.5, headonly=True))
    if name == 'fern':
        return _fit(PL.fern(stage=4, scale=0.6, mood='sleepy'), keep='bottom')
    if name == 'mushroom':
        return _fit(PL.mushroom(icon=True))
    if name == 'lily':
        return _fit(PL.lily(op=0.8, nopad=True))
    if name == 'orchid':
        im = new(24, 32); PL.orchid_bloom(im, 12, 14, 'prim', 0.0)
        return _fit(im)
    if name == 'cactus':
        return _fit(PL.cactus(arms=False))
    if name == 'tulip':
        return _fit(PL.tulip(hy=7).crop((3, 0, 21, 15)))


BAND = {'sunflower': ('y3', 'y4'), 'fern': ('g3', 'g5'), 'mushroom': ('r1', 'r3'), 'lily': ('p2', 'p4'),
        'orchid': ('v2', 'v3'), 'cactus': ('g4', 'g6'), 'tulip': ('t3', 't5')}


def seedbag(name, ic):
    im = new(20, 24)
    b = new(20, 24)
    c1, c2 = BAND[name]
    for y in range(1, 23):
        for x in range(1, 19):
            c = 'c2'
            if x >= 17 or y >= 21:
                c = 'c3'
            if x == 1 and y < 21:
                c = 'c1'
            px(b, x, y, c)
    # vikt överkant med färgat band och söm
    for x in range(1, 19):
        px(b, x, 1, 'c1'); px(b, x, 2, 'c3')
        px(b, x, 3, c1); px(b, x, 4, c1); px(b, x, 5, c2)
        if x % 2 == 0:
            px(b, x, 2, 'c4')
    for x in range(1, 19):
        px(b, x, 22, 'c4')
        px(b, x, 20, c1 if x % 3 else c2)
    pts(b, [(1, 1), (18, 1), (1, 22), (18, 22)], CLEAR)
    outline(b, 'inkwarm')
    im.alpha_composite(b)
    # bilden av växten (ikonens nedre kant vid rad 19)
    bb = ic.getbbox()
    c = ic.crop(bb)
    if c.height > 14:
        c = c.crop((0, 0, c.width, 14))
    im.alpha_composite(c, ((20 - c.width) // 2, 6 + (14 - c.height + 1) // 2))
    return im
