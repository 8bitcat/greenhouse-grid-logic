# -*- coding: utf-8 -*-
"""Bygger om hela gränssnittsgrafiken (C): python tools/pix/c/build.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *
import fonts, panels, icons, logo


def menu(ui, ic, lg):
    """Sammansatt provbild: en tänkt meny 200×435."""
    W, H = 200, 435
    im = new(W, H, col('b2'))
    for y in range(H):
        rect(im, 0, y, W, 1, 'b3' if y < 60 else ('b2' if y < 150 else 'g3'))
    for y in range(150, H):
        for x in range(W):
            if (x * 7 + y * 13) % 29 == 0:
                px(im, x, y, 'g4')
    fs, fm, fb = fonts.load('font_small'), fonts.load('font_med'), fonts.load('font_big')
    man = panels.build()[1]

    def n(name, x, y, w, hh):
        im.alpha_composite(nine(ui[name], man[name]['slice'], w, hh, bool(man[name].get('tile'))), (x, y))

    # översta raden: glas med räknare
    n('panel_glass', 4, 4, 192, 22)
    im.alpha_composite(ic['star'], (9, 7)); fm.draw(im, 27, 9, '128', 'ink')
    im.alpha_composite(ic['drop'], (58, 7)); fm.draw(im, 75, 9, '3', 'ink')
    im.alpha_composite(ic['streak'], (96, 7)); fm.draw(im, 113, 9, '7 dagar', 'ink')
    im.alpha_composite(ic['gear'], (174, 7))
    # logotypen
    im.alpha_composite(lg, (15, 30))
    # papperspanel med rubrik på träskylt
    n('panel_paper', 10, 128, 180, 196)
    n('panel_wood', 30, 119, 140, 24)
    fb.draw(im, 100, 123, 'Dagens rabatt', 'inkwarm', 'c')
    fb.draw(im, 100, 122, 'Dagens rabatt', 'c1', 'c')
    fm.draw(im, 100, 150, 'Fru Fernsby har sått något nytt', 'ink', 'c')
    fm.draw(im, 100, 160, 'i dagens rabatt. Löser du den?', 'ink', 'c')
    for k, (b, t, tc, sc_) in enumerate((('btn_green', 'Spela', 'ink', None), ('btn_terra', 'Mitt växthus', 'c1', None),
                                         ('btn_cream', 'Inställningar', 'ink', None), ('btn_yellow', 'Butik', 'inkwarm', None))):
        y = 176 + k * 26
        n(b, 40, y, 120, 22)
        if sc_:
            fm.draw(im, 100, y + 4, t, sc_, 'c')
        fm.draw(im, 100, y + 3, t, tc, 'c')
    n('btn_blue_down', 40, 280, 56, 22); fm.draw(im, 68, 285, 'Tips', 'c1', 'c')
    im.alpha_composite(ui['btn_round'], (104, 279)); im.alpha_composite(ic['undo'], (108, 282))
    im.alpha_composite(ui['btn_round'], (132, 279)); im.alpha_composite(ic['trowel'], (136, 282))
    im.alpha_composite(ui['dot'], (150, 277))
    fs.draw(im, 100, 308, 'Nivå 12 • 3/5 ★ • 07:45', 'g6', 'c')
    # ikonrad på mörk emaljskylt
    n('panel_dark', 10, 330, 180, 26)
    for k, name in enumerate(('home', 'calendar', 'shop', 'book', 'friends', 'trophy', 'gift', 'more')):
        im.alpha_composite(ic[name], (18 + k * 21, 335))
    # mätare och band
    n('bar_bg', 14, 362, 80, 8); n('bar_fill', 14, 362, 52, 8)
    fs.draw(im, 98, 362, '13/20', 'ink')
    n('ribbon', 122, 358, 70, 18); fm.draw(im, 157, 360, 'Löst!', 't6', 'c'); fm.draw(im, 157, 359, 'Löst!', 'c1', 'c')
    # frölådan
    for k in range(6):
        nm = 'slot_sel' if k == 1 else ('slot_empty' if k == 5 else 'slot')
        x = 10 + k * 30
        im.alpha_composite(ui[nm], (x, 384))
        if k != 5:
            im.alpha_composite(ui['badge'], (x + 18, 410 - (2 if k == 1 else 0)))
            fs.draw(im, x + 24, 412 - (2 if k == 1 else 0), str((4, 2, 1, 3, 12)[k]), 'ink', 'c')
    im.resize((W * 3, H * 3), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'prov_meny.png'))

    # andra sidan: regelboken, pratbubbla, flikar, kort
    im = new(W, 250, col('g4'))
    n('tab', 14, 6, 50, 18); n('tab_sel', 66, 6, 60, 18); n('tab', 128, 6, 50, 18)
    n('panel_paper', 10, 23, 180, 60)
    fm.draw(im, 39, 12, 'Regler', 'g6', 'c'); fm.draw(im, 96, 10, 'Belöning', 'ink', 'c'); fm.draw(im, 153, 12, 'Butik', 'g6', 'c')
    for k, nm in enumerate(('card_taken', 'card_taken', 'card_today', 'card', 'card_big')):
        im.alpha_composite(ui[nm], (18 + k * 34, 34))
    n('panel_note', 10, 90, 120, 70)
    fm.draw(im, 22, 96, 'Solros', 'inkwarm'); im.alpha_composite(ic['s_sun'], (20, 107)); fs.draw(im, 33, 108, 'vill stå i sol', 'ink')
    im.alpha_composite(ic['s_log'], (20, 119)); fs.draw(im, 33, 120, 'svampen: intill en stock', 'ink')
    im.alpha_composite(ic['s_star'], (20, 131)); fs.draw(im, 33, 132, '3 stjärnor = ny kruka', 'ink')
    n('panel_seed', 136, 90, 56, 70); fs.draw(im, 164, 104, 'TULPAN', 'g6', 'c'); im.alpha_composite(ic['pot'], (156, 118)); fs.draw(im, 164, 140, '×5 frön', 'ink', 'c')
    n('bubble', 30, 170, 160, 38); im.alpha_composite(ui['bubble_tail'], (44, 207))
    fm.draw(im, 38, 175, 'Åh, vad fint det växer här!', 'ink'); fm.draw(im, 38, 185, 'Vill du ha ett tips? «Ja!»', 'ink')
    for k, nm in enumerate(('sun', 'shade', 'log', 'water', 'no_same', 'near', 'alone', 'lock', 'key', 'can')):
        im.alpha_composite(ic[nm], (8 + k * 19, 226))
    im.resize((W * 3, 250 * 3), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'prov_meny2.png'))


def main():
    sprites = {}
    fman = fonts.build(); fonts.previews()
    po, pman = panels.build(); panels.previews(po, pman)
    io, iman = icons.build(); icons.previews(io)
    lg, icn, lman = logo.build(); logo.previews(lg, icn)
    sprites.update(pman); sprites.update(iman); sprites.update(lman)
    write_manifest('c', {'sprites': sprites, 'fonts': fman})
    menu(dict(po), dict(io), lg)
    print('klart: %d bilder, %d typsnitt' % (len(sprites), len(fman)))


if __name__ == '__main__':
    main()
