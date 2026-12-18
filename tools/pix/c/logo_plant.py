# -*- coding: utf-8 -*-
"""Logotypen efter namnbytet (NAMNVAL 17 dec): «PLANT LOGIC» med skylten «GRID PUZZLES».
Samma bokstavsstil, storlek (170×84) och solros som den gamla, så manifestet behöver inte ändras.
    python tools/pix/c/logo_plant.py            förhandsbild i assets/_preview/c_logo_plant.png
    python tools/pix/c/logo_plant.py --skriv    skriver assets/logo/logo.png (spelets logotyp)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *
import fonts, panels
import logo as L

R = L.R


def letter(ch):
    if ch == 'P':
        return R(0, 0, 4, 24, (2, 0, 0, 1)) | (R(0, 0, 14, 14, (2, 5, 5, 0)) - R(4, 4, 6, 6, 2))
    if ch == 'L':
        return R(0, 0, 4, 24, (1, 1, 0, 2)) | R(0, 20, 13, 4, (0, 1, 1, 2))
    if ch == 'A':
        return (R(0, 0, 14, 24, (5, 5, 1, 1)) - R(4, 4, 6, 20, (2, 2, 0, 0))) | R(0, 12, 14, 4)
    if ch == 'T':
        return R(0, 0, 14, 4, 1) | R(5, 0, 4, 24, (0, 0, 1, 1))
    if ch == 'I':
        return R(0, 0, 4, 24, 1)
    if ch == 'C':
        m = R(0, 0, 14, 24, 5) - R(4, 4, 6, 16, 2)
        m -= R(8, 8, 6, 8)
        return m
    return L.letter(ch)


BREDD = {'I': 4, 'L': 13, 'E': 13}


def logo():
    W, H = 170, 84
    im = new(W, H)
    word = 'PLANT LOGIC'
    arc = [5, 3, 1, 0, 0, 0, 0, 0, 1, 3, 5]
    gap, mellan = 2, 5
    total = sum((mellan if ch == ' ' else BREDD.get(ch, L.LW)) for ch in word) + (len(word) - 1) * gap
    x = (W - total) // 2
    top = 15
    face = new(W, H)
    xs = {}
    for k, ch in enumerate(word):
        if ch == ' ':
            x += mellan + gap
            continue
        m = shift(letter(ch), x, top + arc[k])
        xs[k] = x
        paint(face, m, 'c2')
        paint(face, {p for p in m if p[1] - (top + arc[k]) >= 15}, 'c3')
        paint(face, {p for p in m if p[1] - (top + arc[k]) == 14 and (p[0] + p[1]) % 2 == 0}, 'c3')
        paint(face, (edge(m, 't') | edge(m, 'l')) - edge(m, 'b'), 'c1')
        paint(face, edge(m, 'b'), 'c4')
        paint(face, edge(m, 'r') - edge(m, 't') - edge(m, 'b'), 'c3')
        x += BREDD.get(ch, L.LW) + gap
    sil = face.copy()
    outline(sil, 'ink', diagonal=True)
    outline(sil, 'ink')
    shadow = {(xx, yy) for xx in range(W) for yy in range(H) if sil.getpixel((xx, yy))[3]}
    paint(im, shift(shadow, 0, 2), 'ink2')
    paint(im, shift(shadow, 0, 1), 'ink2')
    im.alpha_composite(sil)
    # solrosen växer upp ur O:et i LOGIC
    o = word.index('O')
    ox = xs[o]
    for y in range(9, top + arc[o] + 3):
        px(im, ox + 6, y, 'g4'); px(im, ox + 7, y, 'g5')
        px(im, ox + 5, y, 'ink'); px(im, ox + 8, y, 'ink')
    im.alpha_composite(L.sprite(L.FLOWER, 'inkwarm'), (ox, 0))
    im.alpha_composite(L.sprite(L.LEAF), (ox + 8, 8))
    # blad som växer ur bokstäverna
    for (k, dx, dy, rows, fl) in ((0, -5, 16, L.LEAF2, False), (1, 8, 14, L.LEAF2, True), (2, 4, -5, L.LEAF, False), (4, 9, -4, L.LEAF, True),
                                  (6, -4, 15, L.LEAF2, False), (8, 8, -5, L.LEAF, True), (10, 9, 15, L.LEAF2, True)):
        im.alpha_composite(L.sprite(rows, 'ink', fl), (xs[k] + dx, top + arc[k] + dy))
    # träskylten med «GRID PUZZLES»
    fb = fonts.load('font_big')
    text = 'GRID PUZZLES'
    tw = sum(fb.pos[c][1] + 2 for c in text) - 2
    sw, sh = tw + 20, 24
    sx, sy = (W - sw) // 2, 52
    for cx in (sx + 9, sx + sw - 10):
        for y in range(44, sy + 2):
            px(im, cx, y, 'e2' if y % 2 else 'e4'); px(im, cx - 1, y, 'inkwarm'); px(im, cx + 1, y, 'inkwarm')
    sign = nine(panels.panel_wood(), 8, sw, sh)
    im.alpha_composite(sign, (sx, sy))
    x = sx + 10
    for c in text:
        fb.draw(im, x, sy + 4, c, 'inkwarm')
        fb.draw(im, x, sy + 3, c, 'c1')
        x += fb.pos[c][1] + 2
    return im


if __name__ == '__main__':
    lg = logo()
    sky = new(190, 100, col('b3'))
    sky.alpha_composite(lg, (10, 8))
    sky.resize((190 * 5, 100 * 5), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_logo_plant.png'))
    if '--skriv' in sys.argv:
        save(lg, 'logo/logo.png')
        print('skrev assets/logo/logo.png')
    print('klart', lg.size)
