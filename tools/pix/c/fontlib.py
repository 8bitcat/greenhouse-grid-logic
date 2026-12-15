# -*- coding: utf-8 -*-
"""Typsnittsbygget för gränssnittet (C1). Glyferna står som teckenrutnät i font_*_data.py.

Format i datafilerna:
    >A            rubrikrad: '>' + tecknet (+ ev. dy = antal rader under versaltoppen där rutnätet börjar)
    .###.         rader: '#' = fylld pixel, '.' = tom
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *

CHARSET = (' !"#%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_'
           'abcdefghijklmnopqrstuvwxyz{|}~ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓')
# 15 språk (accent_ext.py): läggs sist, så att de gamla tecknens platser i remsan inte flyttas
from accent_ext import EXTRA
CHARSET += EXTRA

MIRROR = {')': '(', ']': '[', '}': '{', '>': '<', '»': '«', '←': '→', '\\': '/'}
FLIP = {'↓': '↑'}


def parse(txt):
    """-> {tecken: (dy, [rader])}"""
    out = {}; cur = None
    for line in txt.split('\n'):
        line = line.rstrip()
        if not line:
            continue
        if line[0] == '>':
            ch = line[1]
            rest = line[2:].strip()
            cur = [int(rest) if rest else 0, []]
            if ch in out:
                raise ValueError('dubbelt tecken ' + ch)
            out[ch] = cur
        else:
            if set(line) - set('#.'):
                raise ValueError('skräp i rad %r (%r)' % (line, cur))
            cur[1].append(line)
    for ch, (dy, rows) in out.items():
        if len(set(len(r) for r in rows)) != 1:
            raise ValueError('ojämna rader i %r: %r' % (ch, rows))
    return {k: (v[0], v[1]) for k, v in out.items()}


def center(acc, w, shift=0):
    """Centrera accentrader (smalare än w) över en bredd w."""
    aw = len(acc[0])
    l = (w - aw) // 2 + shift
    l = max(0, min(w - aw, l))
    return ['.' * l + r + '.' * (w - aw - l) for r in acc]


def compose(glyphs, base, acc, top, drop=None, shift=0):
    """Bokstav + accent. acc = accentrader, top = accentens dy (relativt versaltoppen),
    drop = radindex i grundbokstaven som tas bort (stora typsnittet: bokstaven trycks ihop 1 px)."""
    dy, rows = glyphs[base]
    rows = list(rows)
    if drop is not None:
        del rows[drop]
        dy += 1
    w = len(rows[0])
    if len(acc[0]) > w:
        raise ValueError('accent bredare än ' + base)
    a = center(acc, w, shift)
    gap = dy - (top + len(a))
    if gap < 0:
        raise ValueError('accent krockar med ' + base)
    return (top, a + ['.' * w] * gap + rows)


def finish(glyphs):
    for ch, src in MIRROR.items():
        if ch not in glyphs:
            dy, rows = glyphs[src]
            glyphs[ch] = (dy, [r[::-1] for r in rows])
    for ch, src in FLIP.items():
        if ch not in glyphs:
            dy, rows = glyphs[src]
            glyphs[ch] = (dy, rows[::-1])
    return glyphs


class Font:
    def __init__(self, name, glyphs, cap, base, hh, lh, space):
        self.name, self.g, self.cap, self.base, self.h, self.lh, self.space = name, glyphs, cap, base, hh, lh, space
        miss = [c for c in CHARSET if c != ' ' and c not in glyphs]
        if miss:
            raise ValueError('%s saknar: %s' % (name, ''.join(miss)))
        self.top = base - cap
        # remsan
        x = 0; self.pos = {}
        self.pos[' '] = (0, space); x = space + 1
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]
            w = len(rows[0])
            y0 = self.top + dy
            if y0 < 0 or y0 + len(rows) > hh:
                raise ValueError('%s: %r går utanför remsan (y %d..%d, h %d)' % (name, ch, y0, y0 + len(rows) - 1, hh))
            self.pos[ch] = (x, w); x += w + 1
        self.strip = new(x - 1, hh)
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]
            gx = self.pos[ch][0]
            for j, r in enumerate(rows):
                for i, c in enumerate(r):
                    if c == '#':
                        self.strip.putpixel((gx + i, self.top + dy + j), (255, 255, 255, 255))

    def manifest(self):
        return {'file': 'ui/%s.png' % self.name, 'h': self.h, 'base': self.base, 'cap': self.cap, 'lh': self.lh,
                'space': self.space, 'glyphs': {ch: [self.pos[ch][0], self.pos[ch][1]] for ch in CHARSET}}

    def width(self, text):
        w = 0
        for ch in text:
            w += self.pos.get(ch, self.pos['?'])[1] + 1
        return max(0, w - 1)

    def draw(self, im, x, y, text, c='ink', align='l'):
        """Rita text; y = remsans överkant (baslinjen hamnar på y + base). align l/c/r kring x."""
        c = col(c)
        if align == 'c':
            x -= self.width(text) // 2
        elif align == 'r':
            x -= self.width(text)
        sp = self.strip.load()
        for ch in text:
            gx, w = self.pos.get(ch, self.pos['?'])
            for j in range(self.h):
                for i in range(w):
                    if sp[gx + i, j][3]:
                        px(im, x + i, y + j, c)
            x += w + 1
        return x

    def draw_shadow(self, im, x, y, text, c='c1', sh='ink', align='l', dx=0, dy=1):
        self.draw(im, x + dx, y + dy, text, sh, align)
        return self.draw(im, x, y, text, c, align)

    def draw_outlined(self, im, x, y, text, c='c1', oc='ink', align='l'):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            self.draw(im, x + ox, y + oy, text, oc, align)
        return self.draw(im, x, y, text, c, align)
