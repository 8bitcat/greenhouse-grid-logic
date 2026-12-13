# -*- coding: utf-8 -*-
"""C2: paneler, knappar, fack, kort, band och flikar. Kör: python tools/pix/c/panels.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *

SHADOW = 80   # alfa för små skuggor under paneler


# ------------------------------------------------------------------ paneler
def panel_paper():
    """Krämfärgat papper, mörkgrön kontur, tunn grön linje innanför, liten skugga."""
    im = new(32, 32)
    body = rmask(0, 0, 32, 30, 4)
    blend(im, shift(body, 0, 2), 'ink2', SHADOW)
    paint(im, body, 'g6')
    a = erode(body); paint(im, a, 'c2')
    paint(im, edge(a, 't') | edge(a, 'l'), 'c1')
    paint(im, edge(a, 'b') | edge(a, 'r'), 'c3')
    b = erode(a, 2); c = erode(b)
    paint(im, b - c, 'g3')
    # små hörnprickar på linjen (som på en tryckt etikett)
    for (x, y) in ((5, 5), (26, 5), (5, 24), (26, 24)):
        px(im, x, y, 'g5')
    return im


def panel_seed():
    """Fröpåse: tandad överkant, randigt band (grönt/terrakotta) upptill, vikt söm nertill."""
    im = new(32, 32)
    body = rmask(0, 1, 32, 29, (0, 0, 2, 2))
    blend(im, shift(body, 0, 2), 'ink2', SHADOW)
    paint(im, body, 'g6')
    a = erode(body) | {(x, 1) for x in range(1, 31)}
    paint(im, a, 'c2')
    paint(im, {(1, y) for y in range(2, 28)}, 'c1')
    paint(im, {(30, y) for y in range(2, 29)}, 'c3')
    # randigt band
    rect(im, 1, 1, 30, 3, 'g4'); rect(im, 1, 1, 30, 1, 'g3')
    rect(im, 1, 4, 30, 1, 'c1')
    rect(im, 1, 5, 30, 2, 't3'); rect(im, 1, 5, 30, 1, 't2')
    rect(im, 1, 7, 30, 1, 'c1')
    rect(im, 1, 8, 30, 1, 'g4')
    # tandad överkant (1 px tänder, period 2 – går att både dra ut och kakla)
    for x in range(0, 32):
        if x % 2 == 0:
            px(im, x, 0, 'g6'); px(im, x, 1, 'g3' if 0 < x < 31 else 'g6')
        else:
            px(im, x, 1, 'g6')
    px(im, 0, 1, 'g6'); px(im, 31, 1, 'g6'); px(im, 31, 0, CLEAR)
    # vikt bottensöm
    rect(im, 1, 26, 30, 1, 'c3')
    rect(im, 2, 27, 28, 1, 'c1')
    rect(im, 1, 28, 30, 1, 'c3')
    px(im, 1, 28, 'g6'); px(im, 30, 28, 'g6')
    return im


def panel_wood():
    """Träskylt av tre plank med spik i hörnen."""
    im = new(32, 32)
    body = rmask(0, 0, 32, 31, 2)
    blend(im, shift(body, 0, 1), 'ink2', SHADOW)
    paint(im, body, 'inkwarm')
    a = erode(body); paint(im, a, 'e2')
    paint(im, edge(a, 't'), 'e1')
    paint(im, edge(a, 'b'), 'e4')
    rect(im, 1, 28, 30, 1, 'e3')
    # plankskarvar i de fasta kantremsorna (rad 6 och 24) med ljus kant under
    for y in (6, 24):
        rect(im, 1, y, 30, 1, 'e4')
        rect(im, 1, y + 1, 30, 1, 'e1')
    # ådring
    rect(im, 3, 3, 26, 1, 'e3'); rect(im, 3, 27, 26, 1, 'e3')
    # ändträ
    for y in range(2, 29):
        if y not in (6, 24):
            px(im, 30, y, 'e3')
    # spik i hörnen
    for (x, y) in ((3, 3), (28, 3), (3, 27), (28, 27)):
        px(im, x, y, 'i4'); px(im, x, y - 1, 'i1'); px(im, x - 1, y, 'e2'); px(im, x + 1, y, 'e2')
    return im


def panel_glass():
    """Glasskiva i gjutjärnsram. Mitten är halvgenomskinlig."""
    im = new(32, 32)
    body = rmask(0, 0, 32, 31, 3)
    blend(im, shift(body, 0, 1), 'ink2', SHADOW)
    paint(im, body, 'i5')
    a = erode(body); paint(im, a, 'i3')
    paint(im, edge(a, 't') | edge(a, 'l'), 'i1')
    paint(im, edge(a, 'b') | edge(a, 'r'), 'i4')
    b = erode(a, 2)
    paint(im, erode(a) - b, 'i3')
    paint(im, b, 'i5')
    c = erode(b)
    for p in c:
        im.putpixel(p, alpha('b1', 150))
    for p in edge(c, 't') | edge(c, 'l'):
        im.putpixel(p, alpha('white', 185))
    for p in edge(c, 'b') | edge(c, 'r'):
        im.putpixel(p, alpha('b3', 165))
    # blänk i övre vänstra hörnet (bara hörnytan)
    for (x, y) in ((5, 7), (6, 6), (7, 5), (6, 5), (5, 6)):
        im.putpixel((x, y), alpha('white', 215))
    # nitar
    for (x, y) in ((2, 2), (29, 2), (2, 28), (29, 28)):
        px(im, x, y, 'i1'); px(im, x + (1 if x < 16 else -1), y + 1, 'i5') if False else None
    return im


def panel_dark():
    """Mörkgrön emaljskylt med ljus kantlinje och skruvhål."""
    im = new(24, 24)
    body = rmask(0, 0, 24, 23, 3)
    blend(im, shift(body, 0, 1), 'ink2', SHADOW)
    paint(im, body, 'ink2')
    a = erode(body); paint(im, a, 'ink')
    paint(im, edge(a, 't'), 'g6')
    b = erode(a); c = erode(b)
    paint(im, b - c, 'c3')
    paint(im, (edge(b, 't') | edge(b, 'l')) - c, 'c2')
    paint(im, c, 'ink')
    paint(im, edge(c, 't'), mix('ink', 'g6', 0.5))
    # emaljblänk i hörnet
    px(im, 5, 4, mix('ink', 'g4', 0.6)); px(im, 4, 5, mix('ink', 'g4', 0.6))
    return im


def panel_note():
    """Sida ur fru Fernsbys anteckningsbok: linjerad, röd marginal, gem i hörnet, hundöra."""
    im = new(32, 32)
    body = rmask(0, 0, 32, 30, 1)
    # hundöra nere till höger
    ear = {(x, y) for x in range(24, 32) for y in range(22, 30) if (x - 24) + (y - 22) >= 9}
    body -= ear
    blend(im, shift(body, 0, 2), 'ink2', SHADOW)
    paint(im, body, 'inkwarm')
    a = erode(body); paint(im, a, 'c1')
    paint(im, edge(a, 'b') | edge(a, 'r'), 'c3')
    # linjer (period 6: rad 12, 18, 24) och marginal
    for y in (12, 18, 24):
        for x in range(2, 30):
            if (x, y) in a:
                px(im, x, y, 'b2')
    for y in range(1, 29):
        if (6, y) in a:
            px(im, 6, y, 't2')
    # hundörat: vikt flik
    fold = {(x, y) for x in range(24, 31) for y in range(22, 29) if 6 <= (x - 24) + (y - 22) <= 8}
    paint(im, fold & a, 'c3')
    for (x, y) in list(a):
        if (x - 24) + (y - 22) == 8 and x >= 24 and y >= 22:
            px(im, x, y, 'c4')
    # gem uppe till vänster (järn)
    g(im, 2, 0, ['.xx.',
                 'x..x',
                 'x..x',
                 'x..x',
                 'x.xx',
                 'x.x.',
                 'x.x.',
                 '.A..'])
    px(im, 2, 0, CLEAR)
    return im


def bubble():
    im = new(24, 24)
    body = rmask(0, 0, 24, 24, 4)
    paint(im, body, 'ink')
    a = erode(body); paint(im, a, 'c1')
    paint(im, edge(a, 'b') | edge(a, 'r'), 'c3')
    return im


def bubble_tail():
    im = new(8, 6)
    g(im, 0, 0, ['kCCCCCEk',
                 '.kCCCEk.',
                 '.kCCCEk.',
                 '..kCEk..',
                 '..kCEk..',
                 '...kk...'])
    return im


# ------------------------------------------------------------------ knappar
BTN = {  # kontur, blänk, yta, skugga, tjocklek, tjocklekens underkant, glans
    'green': ('ink', 'g1', 'g3', 'g4', 'g5', 'g6', 'c1'),
    'terra': ('inkwarm', 't1', 't3', 't4', 't5', 't6', 'c1'),
    'yellow': ('inkwarm', 'y1', 'y3', 'y4', 'y5', '#7d5216', 'c1'),
    'cream': ('ink', 'c1', 'c2', 'c3', 'c5', '#7f7860', 'white'),
    'blue': ('inkblue', 'b2', 'b4', 'b5', 'b6', 'b7', 'b1'),
}


def button(kind, down=False):
    oc, hi, face, sh, th, th2, gl = BTN[kind]
    im = new(24, 22)
    y0 = 2 if down else 0
    t = 2 if down else 4
    full = rmask(0, y0, 24, 22 - y0, 4)
    paint(im, full, oc)
    inner = erode(full)
    paint(im, inner, th)
    paint(im, edge(inner, 'b'), th2)
    f = rmask(1, y0 + 1, 22, 20 - y0 - t, 3)
    paint(im, f, face if not down else mix(face, sh, 0.35))
    paint(im, edge(f, 't'), hi if not down else mix(hi, face, 0.6))
    paint(im, edge(f, 'b'), sh)
    paint(im, (edge(f, 'r') - edge(f, 't')), sh)
    if not down:
        # ljus kant under blänket till vänster + glans i hörnet
        paint(im, {p for p in edge(f, 'l') if p[1] <= y0 + 13 and p not in edge(f, 't')}, mix(hi, face, 0.5))
        px(im, 3, 3, gl); px(im, 4, 3, gl); px(im, 3, 4, gl)
        # ljus rand överst på tjockleken (kant mot ytan)
        fy = max(y for (_, y) in f)
        for x in range(4, 20):
            px(im, x, fy + 1, mix(th, sh, 0.5))
    return im


def btn_round(down=False):
    im = new(24, 24)
    dy = 2 if down else 0
    t = 1 if down else 3
    d = circle(12, 10.5 + dy, 10.6)
    u = d | shift(d, 0, t)
    paint(im, u, 'ink')
    paint(im, erode(u), 'i5')
    paint(im, erode(shift(d, 0, t)) - d, 'i4')
    r1 = erode(d); paint(im, r1, 'i2')
    paint(im, edge(r1, 't') | edge(r1, 'l'), 'i1')
    paint(im, (edge(r1, 'b') | edge(r1, 'r')) - edge(r1, 't') - edge(r1, 'l'), 'i3')
    r2 = erode(r1, 2); paint(im, r2, 'i4')
    f = erode(r2); paint(im, f, 'c2' if not down else 'c3')
    paint(im, edge(f, 't') | edge(f, 'l'), 'c1' if not down else 'c2')
    paint(im, (edge(f, 'b') | edge(f, 'r')) - edge(f, 't') - edge(f, 'l'), 'c3' if not down else 'c4')
    return im


# ------------------------------------------------------------------ frölådans fack
def slot(kind='normal'):
    """30×40. Växten (24×32) ritas på x 3, y 3 (vald: y 1); antalsbrickan nere till höger."""
    im = new(30, 40)
    y0 = {'normal': 2, 'sel': 0, 'empty': 2}[kind]
    if kind == 'empty':
        oc, w1, w2, w3, w4, back, back2, soil, soil2 = 's4', 's1', 's2', 's3', 's4', 's1', 's2', 's3', 's4'
        oc = '#4b4843'
    else:
        oc, w1, w2, w3, w4, back, back2, soil, soil2 = 'inkwarm', 'e1', 'e2', 'e3', 'e4', 'c2', 'c3', 'e4', 'e5'
    body = rmask(0, y0, 30, 38, 3)
    if kind == 'sel':
        blend(im, shift(rmask(1, 0, 28, 38, 3), 0, 2), 'ink2', 110)
    paint(im, body, oc)
    a = erode(body)
    if kind == 'sel':
        paint(im, a, 'y3')
        paint(im, edge(a, 't') | edge(a, 'l'), 'y1')
        paint(im, edge(a, 'b') | edge(a, 'r'), 'y4')
        b = erode(a)
        paint(im, b - erode(b), 'y3')
    else:
        paint(im, a, w2)
        paint(im, edge(a, 't') | edge(a, 'l'), w1)
        paint(im, edge(a, 'b') | edge(a, 'r'), w3)
        b = erode(a)
        paint(im, b - erode(b), w2)
    # fackets insida
    ins = rmask(3, y0 + 3, 24, 27, 1)
    paint(im, ins, back)
    paint(im, edge(ins, 't'), w4)
    paint(im, shift(edge(ins, 't'), 0, 1) & ins, back2)
    paint(im, edge(ins, 'l') - edge(ins, 't'), back2)
    if kind != 'empty':
        # svaga lodräta brädskarvar i bakstycket
        for x in (10, 19):
            for y in range(y0 + 5, y0 + 26):
                px(im, x, y, 'c3')
    # jord
    for x in range(3, 27):
        px(im, x, y0 + 28, soil); px(im, x, y0 + 29, soil2)
        if x % 3 == 1:
            px(im, x, y0 + 27, soil)
    for x in (5, 11, 16, 22):
        px(im, x, y0 + 28, w3 if kind != 'empty' else 's2')
    # framkant (list)
    rect(im, 2, y0 + 30, 26, 1, oc)
    rect(im, 2, y0 + 31, 26, 5, w2)
    rect(im, 2, y0 + 31, 26, 1, w1)
    rect(im, 2, y0 + 35, 26, 1, w3)
    rect(im, 3, y0 + 33, 9, 1, w3)   # ådring
    px(im, 4, y0 + 32, w4 if kind != 'empty' else 's4'); px(im, 4, y0 + 34, w4 if kind != 'empty' else 's4')  # spik
    if kind == 'sel':
        rect(im, 1, y0 + 36, 28, 1, 'y4')
    return im


def badge():
    im = new(12, 12)
    d = circle(6, 6, 6.1)
    paint(im, d, 'ink')
    a = erode(d); paint(im, a, 'c2')
    paint(im, edge(a, 't') | edge(a, 'l'), 'c1')
    paint(im, (edge(a, 'b') | edge(a, 'r')) - edge(a, 't') - edge(a, 'l'), 'c4')
    return im


def dot():
    im = new(7, 7)
    g(im, 0, 0, ['..qqq..',
                 '.qppPq.',
                 'qpmpPPq',
                 'qppPPPq',
                 'qPPPPqq',
                 '.qPPqq.',
                 '..qqq..'], {'q': 'r3'})
    return im


def bar_bg():
    im = new(12, 8)
    body = rmask(0, 0, 12, 8, 2)
    paint(im, body, 'ink')
    a = erode(body); paint(im, a, 'g6')
    paint(im, edge(a, 't'), 'ink2')
    paint(im, edge(a, 'b'), 'g5')
    return im


def bar_fill():
    im = new(12, 8)
    a = rmask(1, 1, 10, 6, 1)
    paint(im, a, 'g3')
    paint(im, {p for p in a if p[1] == 1}, 'g1')
    paint(im, {p for p in a if p[1] == 2}, 'g2')
    paint(im, {p for p in a if p[1] == 6}, 'g5')
    paint(im, {p for p in a if p[1] == 5}, 'g4')
    return im


# ------------------------------------------------------------------ dagens belöning (fröpåsar)
def card(kind='normal'):
    """30×40 fröpåse. Belöningens bild ritas i fältet x 5–24, y 13–32 (20×20)."""
    im = new(30, 40)
    pal = {
        'normal': dict(oc='g6', paper='c2', hi='c1', sh='c3', band='g4', band2='g3', stripe='c1', frame='g3', seal='c3'),
        'today': dict(oc='inkwarm', paper='c1', hi='white', sh='y1', band='t3', band2='t2', stripe='y1', frame='y3', seal='y2'),
        'taken': dict(oc='c5', paper='c3', hi='c2', sh='c4', band='c4', band2='c4', stripe='c3', frame='c4', seal='c4'),
        'big': dict(oc='inkwarm', paper='c1', hi='white', sh='y1', band='y3', band2='y2', stripe='t3', frame='y4', seal='y2'),
    }[kind]
    body = rmask(1, 2, 28, 36, (0, 0, 2, 2))
    if kind in ('today', 'big'):
        # gul/gyllene ytterkant
        glow = rmask(0, 1, 30, 38, (1, 1, 3, 3))
        paint(im, glow, 'y4' if kind == 'big' else 'y3')
        paint(im, edge(glow, 't') | edge(glow, 'l'), 'y1' if kind == 'big' else 'y2')
        if kind == 'big':
            paint(im, edge(glow, 'b') | edge(glow, 'r'), 'y5')
    else:
        blend(im, shift(body, 0, 2), 'ink2', SHADOW if kind == 'normal' else 40)
    paint(im, body, pal['oc'])
    a = erode(body) | {(x, 2) for x in range(2, 28)}
    paint(im, a, pal['paper'])
    paint(im, {(2, y) for y in range(3, 36)}, pal['hi'])
    paint(im, {(27, y) for y in range(3, 37)}, pal['sh'])
    # bandet upptill: sneda ränder
    for y in range(3, 10):
        for x in range(2, 28):
            px(im, x, y, pal['band'] if ((x + y) // 2) % 2 == 0 else pal['stripe'])
    rect(im, 2, 3, 26, 1, pal['band2']); rect(im, 2, 9, 26, 1, pal['band'])
    rect(im, 2, 10, 26, 1, pal['oc'] if kind != 'taken' else 'c4')
    # tandad överkant
    for x in range(1, 29):
        if x % 2 == 1:
            px(im, x, 1, pal['oc']); px(im, x, 2, pal['band2'])
        else:
            px(im, x, 2, pal['oc'])
    px(im, 1, 2, pal['oc']); px(im, 28, 2, pal['oc'])
    # bildfältets ram
    fr = rmask(4, 12, 22, 22, 2)
    paint(im, fr - erode(fr), pal['frame'])
    # bottensöm
    rect(im, 2, 35, 26, 1, pal['seal'])
    if kind == 'big':
        # liten stjärna mitt på bandet
        g(im, 12, 3, ['..kk..', '.kYYk.', 'kkYYkk', 'kYYYYk', '.kYYk.', 'kYkkYk', 'kk..kk'], {'k': 'inkwarm', 'Y': 'y1'})
    if kind == 'today':
        for (x, y) in ((0, 0), (29, 0)):
            px(im, x, y, CLEAR)
    if kind == 'taken':
        # stor bock
        chk = ['.........cc.',
               '........cdd.',
               '.......cdd..',
               '......cdd...',
               '.cc..cdd....',
               'cddccdd.....',
               '.cddddd.....',
               '..cddd......',
               '...dd.......']
        t = new(12, 9); g(t, 0, 0, chk, {'c': 'g3', 'd': 'g4'})
        t2 = new(14, 11); t2.alpha_composite(t, (1, 1)); outline(t2, 'g6')
        im.alpha_composite(t2, (8, 17))
    return im


# ------------------------------------------------------------------ band och flikar
def ribbon():
    """48×18, slice 16. Bandet y 0–12, flikarna bakom sticker ner till y 17."""
    im = new(48, 18)
    # bakre flikar (vikta ändar)
    for side in (0, 1):
        t = new(12, 13)
        tail = {(x, y) for x in range(12) for y in range(13)}
        tail -= {(x, y) for x in range(4) for y in range(13) if x < 4 - abs(6 - y) * 4 // 6}  # V-skåra
        paint(t, tail, 't6')
        a = erode(tail); paint(t, a, 't5')
        paint(t, edge(a, 't'), 't4')
        if side:
            t = t.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(t, (0 if not side else 36, 5))
    # veckets skugga (triangeln mellan band och flik)
    for side in (0, 1):
        for k in range(5):
            for j in range(5 - k):
                x = 7 + k if not side else 40 - k
                px(im, x, 13 + j, 't6')
    band = rmask(5, 0, 38, 14, 1)
    paint(im, band, 'inkwarm')
    a = erode(band); paint(im, a, 't3')
    paint(im, edge(a, 't'), 't1')
    paint(im, shift(edge(a, 't'), 0, 1) & a, 't2')
    paint(im, edge(a, 'b'), 't5')
    paint(im, shift(edge(a, 'b'), 0, -1) & a, 't4')
    # sömmar (tunna ljusa linjer)
    for x in range(7, 41):
        if (x, 3) in a: px(im, x, 3, 't3')
    return im


def tab(sel=False):
    """24×18, slice 8. Vald flik är högre, ljus och öppen nedtill (smälter ihop med panel_paper under)."""
    im = new(24, 18)
    y0 = 0 if sel else 3
    body = rmask(0, y0, 24, 18 - y0, (4, 4, 0, 0))
    paint(im, body, 'g6')
    a = erode(body) | ({(x, 17) for x in range(1, 23)} if sel else set())
    paint(im, a, 'c2' if sel else 'c3')
    paint(im, edge(a, 't'), 'c1' if sel else 'c2')
    if sel:
        paint(im, {(1, y) for y in range(4, 18)}, 'c1')
        paint(im, {(22, y) for y in range(4, 18)}, 'c3')
        b = {(x, 2) for x in range(4, 20)}
        paint(im, b, 'g3')   # grön markeringslinje överst
    else:
        paint(im, {(x, 16) for x in range(1, 23)}, 'c4')
        paint(im, {(22, y) for y in range(y0 + 3, 17)}, 'c4')
    return im


# ------------------------------------------------------------------ bygg
def build():
    """-> ([(namn, bild)], manifestdel)"""
    out = []
    man = {}

    def add(name, im, **meta):
        save(im, 'ui/%s.png' % name)
        d = {'file': 'ui/%s.png' % name, 'w': im.width, 'h': im.height}
        d.update(meta)
        man[name] = d
        out.append((name, im))

    add('panel_paper', panel_paper(), slice=10)
    add('panel_seed', panel_seed(), slice=10, tile=True)
    add('panel_wood', panel_wood(), slice=8)
    add('panel_glass', panel_glass(), slice=8)
    add('panel_dark', panel_dark(), slice=8)
    add('panel_note', panel_note(), slice=10, tile=True)
    add('bubble', bubble(), slice=8)
    add('bubble_tail', bubble_tail())
    for k in ('green', 'terra', 'yellow', 'cream', 'blue'):
        add('btn_' + k, button(k), slice=8)
        add('btn_%s_down' % k, button(k, True), slice=8)
    add('btn_round', btn_round())
    add('btn_round_down', btn_round(True))
    add('slot', slot('normal')); add('slot_sel', slot('sel')); add('slot_empty', slot('empty'))
    add('badge', badge()); add('dot', dot())
    add('bar_bg', bar_bg(), slice=3); add('bar_fill', bar_fill(), slice=3)
    add('card', card('normal')); add('card_today', card('today'))
    add('card_taken', card('taken')); add('card_big', card('big'))
    add('ribbon', ribbon(), slice=16)
    add('tab', tab(False), slice=8); add('tab_sel', tab(True), slice=8)
    for name, im in out:
        sl = man[name].get('slice')
        if sl and not man[name].get('tile'):
            bad = stretch_ok(im, sl)
            if bad:
                print('VARNING: %s tål inte att dras ut: %s' % (name, ', '.join(bad[:8])))
    return out, man


def previews(out, man):
    d = dict(out)
    # 1) allt i originalstorlek
    sheet('c_ui_alla', [im for _, im in out], scale=4, cols=9, bgs=('#f4f1de', '#6a9a5b'))
    # 2) 9-slice utdragna
    big = []
    for name, im in out:
        sl = man[name].get('slice')
        if not sl:
            continue
        tl = bool(man[name].get('tile'))
        for (w, hh) in ((120, 60), (60, 22)):
            if hh < 2 * sl:
                hh = max(hh, 2 * sl + 2) if name.startswith('panel') or name == 'bubble' else hh
            if name in ('bar_bg', 'bar_fill'):
                w, hh = (100, 8) if w == 120 else (40, 8)
            if name == 'ribbon':
                hh = 18
            if name.startswith('tab'):
                hh = 18
            if name.startswith('btn') and hh == 60:
                w, hh = 120, 30
            big.append(nine(im, sl, w, hh, tl))
    sheet('c_ui_9slice', big, scale=3, cols=4, bgs=('#f4f1de', '#6a9a5b'))


if __name__ == '__main__':
    o, m = build()
    previews(o, m)
    print(len(o), 'bilder')
