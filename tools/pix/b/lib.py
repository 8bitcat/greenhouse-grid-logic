# -*- coding: utf-8 -*-
"""Hjälpfunktioner för grafiker B (figurerna). Bygger på common.py (som inte ändras)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa
from PIL import Image

W, H = 24, 32          # växtruta
FOOT = 28              # nedersta fyllda raden (konturen hamnar på rad 29 = fotpunkten)


def L(w=W, hh=H):
    return new(w, hh)


def ell(im, cx, cy, rx, ry, c, clip=None):
    """Fylld ellips (flyttalsmitt). clip = (x0,y0,x1,y1) inklusive."""
    c = col(c)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if clip and not (clip[0] <= x <= clip[2] and clip[1] <= y <= clip[3]):
                continue
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(im, x, y, c)


def inell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def ball(im, cx, cy, rx, ry, hi, mid, lo, clip=None, hl=True):
    """Skuggad ellips: mid som bas, lo längs nedre högra kanten, hi som blänk uppe till vänster."""
    ell(im, cx, cy, rx, ry, mid, clip)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if clip and not (clip[0] <= x <= clip[2] and clip[1] <= y <= clip[3]):
                continue
            if not inell(x, y, cx, cy, rx, ry):
                continue
            if not inell(x + 1, y + 1, cx, cy, rx, ry) and (x - cx) + (y - cy) > 0:
                px(im, x, y, lo)
            elif hl and not inell(x - 1, y - 1, cx, cy, rx, ry) and (x - cx) + (y - cy) < -0.5 * (rx + ry) * 0.5:
                px(im, x, y, hi)


def line(im, x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(im, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def bez(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y, t))
    return out


def stem(im, p0, p1, p2, ca='g3', cb='g5', w=2):
    """Böjd stjälk, w px bred: vänster pixel ca, höger cb."""
    for x, y, t in bez(p0, p1, p2, 60):
        xi, yi = int(round(x)), int(round(y))
        px(im, xi, yi, ca)
        if w >= 2:
            px(im, xi + 1, yi, cb)
        if w >= 3:
            px(im, xi + 1, yi, 'g4'); px(im, xi + 2, yi, cb)


def leaf(im, p0, p1, p2, wmax, hi, lo, mid=None, taper=0.8):
    """Spetsigt blad längs en bezier: bredast en bit från basen, spets i p2. Övre halvan hi, undre lo."""
    pts = bez(p0, p1, p2, 50)
    for x, y, t in pts:
        r = wmax * (math.sin(math.pi * min(1.0, t * 0.85 + 0.12)) ** taper)
        if t > 0.93:
            r = 0.3
        for yy in range(int(y - r - 1), int(y + r + 2)):
            for xx in range(int(x - r - 1), int(x + r + 2)):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r + 0.15:
                    px(im, xx, yy, lo)
    for x, y, t in pts:
        r = wmax * (math.sin(math.pi * min(1.0, t * 0.85 + 0.12)) ** taper)
        if t > 0.9:
            continue
        for yy in range(int(y - r - 1), int(y + r + 2)):
            for xx in range(int(x - r - 1), int(x + r + 2)):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r + 0.15 and (yy - y) + (xx - x) * 0.5 < -0.2:
                    px(im, xx, yy, hi)
    if mid:
        for x, y, t in pts:
            if 0.1 < t < 0.8:
                px(im, int(round(x)), int(round(y)), mid)


def comp(dst, *layers, ink='ink', outl=True):
    """Lägg lager på varandra; varje lager får egen kontur först."""
    for l in layers:
        if l is None:
            continue
        if outl:
            outline(l, ink)
        dst.alpha_composite(l)
    return dst


def comp_soft(dst, layers, inner='g6', ink='ink'):
    """Lager med mjuk innerkontur: varje lager får kontur i färgen inner, och bara ytterkanten blir ink."""
    tmp = new(dst.width, dst.height)
    marks = set()
    for l in layers:
        before = l.copy()
        outline(l, inner)
        a, b = l.load(), before.load()
        for y in range(l.height):
            for x in range(l.width):
                if a[x, y][3]:
                    if b[x, y][3] == 0:
                        marks.add((x, y))
                    else:
                        marks.discard((x, y))
        tmp.alpha_composite(l)
    t = tmp.load(); ic = selout([col(inner)], 0.62)
    for (x, y) in marks:
        edge = False
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if not (0 <= xx < tmp.width and 0 <= yy < tmp.height) or t[xx, yy][3] == 0:
                edge = True
        if edge:
            t[x, y] = ic
    dst.alpha_composite(tmp)
    return dst


def blit(dst, src, x, y):
    """Klistra in med klippning (x, y får vara negativa)."""
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def shift(im, dx, dy):
    out = new(im.width, im.height)
    blit(out, im, dx, dy)
    return out


def pts(im, lst, c):
    for x, y in lst:
        px(im, x, y, c)


# ------------------------------------------------------------------ ansikten
def face(im, cx, ey, d, mood='smile', eh=2, ink='ink2', wide=False, my=None, tongue='r1',
         blush=None, bx=None, look=0, lash=False, brow=None, tear=False, slant=False):
    """Litet ansikte. cx = mitten, ey = ögonens övre rad, d = ögonens avstånd från mitten.
    eh = ögonhöjd. mood: smile open joy blink sleep sad sad2 yawn o flat smirk shy."""
    if my is None:
        my = ey + eh + 1
    lx, rx = cx - d + look, cx + d + look
    closed = mood in ('blink', 'sleep', 'yawn', 'sad2')
    if slant and mood in ('sad', 'sad2'):
        pts(im, [(lx - 1, ey), (lx, ey + 1), (rx + 1, ey), (rx, ey + 1)], ink)
    elif mood == 'joy' and d >= 2:
        for x in (lx, rx):
            pts(im, [(x - 1, ey + 1), (x, ey), (x + 1, ey + 1)], ink)
    elif closed:
        r = ey + eh - 1
        for x, s in ((lx, -1), (rx, 1)):
            px(im, x, r, ink)
            if d >= 2:
                px(im, x + s, r, ink)
    elif d >= 2:            # stora ögon (2 breda) med en glimt uppe till vänster
        for x0 in (lx - 1, rx):
            for k in range(eh):
                px(im, x0, ey + k, ink); px(im, x0 + 1, ey + k, ink)
            px(im, x0, ey, 'white')
    else:
        for x in (lx, rx):
            for k in range(eh):
                px(im, x, ey + k, ink)
    if lash and not closed:
        px(im, lx - 1, ey - 1, ink); px(im, rx + 1, ey - 1, ink)
    if lash and closed:
        px(im, lx - 2 if d >= 2 else lx - 1, ey + eh - 2, ink); px(im, rx + 2 if d >= 2 else rx + 1, ey + eh - 2, ink)
    if mood in ('sad', 'sad2') and not slant:
        bc = brow or ink
        px(im, lx - 1, ey - 1, bc); px(im, lx, ey - 2, bc)
        px(im, rx + 1, ey - 1, bc); px(im, rx, ey - 2, bc)
    if tear:
        px(im, rx + 1, ey + eh, 'b3'); px(im, rx + 1, ey + eh + 1, 'b2')
    if blush:
        b = bx if bx is not None else d + 1
        for q in (0, 1):
            px(im, cx - b - q, ey + eh, blush); px(im, cx + b + q, ey + eh, blush)
    # munnen
    if mood in ('smile', 'blink', 'shy'):
        if wide:
            pts(im, [(cx - 2, my), (cx - 1, my + 1), (cx, my + 1), (cx + 1, my + 1), (cx + 2, my)], ink)
        else:
            pts(im, [(cx - 1, my), (cx, my + 1), (cx + 1, my)], ink)
    elif mood in ('open', 'joy'):
        if wide:
            pts(im, [(cx - 2, my), (cx - 1, my), (cx, my), (cx + 1, my), (cx + 2, my), (cx - 2, my + 1), (cx + 2, my + 1),
                     (cx - 1, my + 2), (cx, my + 2), (cx + 1, my + 2)], ink)
            pts(im, [(cx - 1, my + 1), (cx, my + 1), (cx + 1, my + 1)], tongue)
        else:
            pts(im, [(cx - 1, my), (cx, my), (cx + 1, my), (cx - 1, my + 1), (cx + 1, my + 1)], ink)
            px(im, cx, my + 1, tongue)
            px(im, cx, my + 2, ink)
    elif mood in ('sad', 'sad2'):
        if wide:
            pts(im, [(cx - 2, my + 1), (cx - 1, my), (cx, my), (cx + 1, my), (cx + 2, my + 1)], ink)
        else:
            pts(im, [(cx - 1, my + 1), (cx, my), (cx + 1, my + 1)], ink)
    elif mood == 'yawn':
        pts(im, [(cx - 1, my), (cx, my), (cx + 1, my), (cx - 1, my + 1), (cx + 1, my + 1), (cx - 1, my + 2), (cx, my + 2), (cx + 1, my + 2)], ink)
        px(im, cx, my + 1, tongue)
    elif mood == 'o':
        pts(im, [(cx, my), (cx, my + 1)], ink)
    elif mood == 'sleep':
        px(im, cx, my, ink)
    elif mood == 'flat':
        pts(im, [(cx - 1, my), (cx, my), (cx + 1, my)], ink)
    elif mood == 'smirk':
        pts(im, [(cx - 1, my + 1), (cx, my + 1), (cx + 1, my + 1), (cx + 2, my)], ink)


# ------------------------------------------------------------------ granskning
def strip_preview(name, frames, scale=6, bg=('#b98d62', '#5d7f96'), labels=None, perrow=None):
    """Remsbild: alla rutor intill varandra på omväxlande sol-/skuggjord."""
    os.makedirs(PREV, exist_ok=True)
    w, hh = frames[0].size
    n = len(frames)
    perrow = perrow or n
    rows = (n + perrow - 1) // perrow
    sheet = Image.new('RGBA', (w * perrow, hh * rows), h('#6a9a5b'))
    for i, f in enumerate(frames):
        cxp, cyp = (i % perrow) * w, (i // perrow) * hh
        b = bg[(i % perrow + i // perrow) % len(bg)]
        sheet.paste(Image.new('RGBA', (w, hh), h(b)), (cxp, cyp))
        sheet.alpha_composite(f, (cxp, cyp))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def gif(name, frames, scale=6, fps=6, bg='#b98d62'):
    os.makedirs(PREV, exist_ok=True)
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, h(bg))
        b.alpha_composite(f)
        out.append(b.resize((f.width * scale, f.height * scale), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    p = os.path.join(PREV, name + '.gif')
    out[0].save(p, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, disposal=2)
    return p


def check_alpha(im, name=''):
    bad = sum(1 for p in im.getdata() if p[3] not in (0, 255))
    if bad:
        print('VARNING: %s har %d halvgenomskinliga pixlar' % (name, bad))
    return bad
