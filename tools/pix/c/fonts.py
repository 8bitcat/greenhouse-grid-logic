# -*- coding: utf-8 -*-
"""C1: bygger de tre typsnitten + provbilder. Kör: python tools/pix/c/fonts.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontlib import *
import font_small_data, font_med_data, font_big_data, accent_ext

_cache = {}


def load(name):
    if name in _cache:
        return _cache[name]
    mod = {'font_small': font_small_data, 'font_med': font_med_data, 'font_big': font_big_data}[name]
    g = parse(mod.DATA)
    mod.accents(g, compose)
    accent_ext.apply(name, g)
    finish(g)
    f = Font(name, g, mod.CAP, mod.BASE, mod.H, mod.LH, mod.SPACE)
    _cache[name] = f
    return f


def all_fonts():
    return [load(n) for n in ('font_small', 'font_med', 'font_big')]


def build():
    man = {}
    for f in all_fonts():
        save(f.strip, 'ui/%s.png' % f.name)
        man[f.name] = f.manifest()
    return man


SAMPLES = [
    'Fru Fernsby har sått något nytt i dagens rabatt!',
    'The quick brown fox jumps over the lazy dog.',
    'Växjö, Åre & Örebro – ÅÄÖ åäö Éé Üü «citat»',
    '0O 1lI 5S 8B 2Z 6G rn m cl d – 0123456789',
    'Solrosen vill ha sol; ingen solros bredvid!',
    'Nivå 12 • 3/5 ★ ×2 +10% (tips: 4) [OK] 07:45',
    'Jag gillar yxor, päron & quizkvällar…',
]
CHARLINES = [
    ' !"#%&\'()*+,-./0123456789:;<=>?@',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_',
    'abcdefghijklmnopqrstuvwxyz{|}~',
    'ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓',
    'ÀÁÂÃÆÇÈÊËÌÍÎÏÑÒÓÔÕØŒÙÚÛÝŸ',
    'ĄĆĘŁŃŚŹŻĞİŞČĎĚŇŘŠŤŮŽ ¿¡„“”‚‘’—·€',
    'àáâãæçèêëìíîïñòóôõøœùúûýÿß',
    'ąćęłńśźżğışčďěňřšťůž',
    'Zażółć gęślą jaźń. Příliš žluťoučký kůň úpěl ďábelské ódy.',
    'Pijamalı hasta yağız şoföre çabucak güvendi. IİıiĞğŞş',
    '¿Qué? ¡Señor! Où ça? Größe, Straße, Æble, Øl, cœur, não, maçã.',
]


def sheet(f, lines, fg, bg, w):
    im = new(w, len(lines) * (f.lh + 1) + 6, col(bg))
    y = 3
    for t in lines:
        f.draw(im, 3, y, t, fg)
        y += f.lh + 1
    return im


def previews():
    os.makedirs(PREV, exist_ok=True)
    for f in all_fonts():
        w = max(f.width(t) for t in SAMPLES + CHARLINES) + 6
        a = sheet(f, SAMPLES + CHARLINES, 'ink', '#f4f1de', w)
        b = sheet(f, SAMPLES + CHARLINES, '#f4f1de', '#1f3a2d', w)
        im = new(w, a.height + b.height)
        im.alpha_composite(a, (0, 0)); im.alpha_composite(b, (0, a.height))
        sc = 4 if w * 4 <= 1400 else 3
        if w * sc > 1500:
            sc = 2
        im = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        im.convert('RGB').save(os.path.join(PREV, 'c_%s.png' % f.name))
        print(f.name, 'bredd', w, 'skala', sc)


if __name__ == '__main__':
    m = build()
    previews()
    for k, v in m.items():
        print(k, {a: b for a, b in v.items() if a != 'glyphs'}, len(v['glyphs']))
