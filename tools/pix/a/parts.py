# -*- coding: utf-8 -*-
"""Byggklossar för rummens saker: krukor, blad, kedjor, beskärning till fotpunkt."""
from lib import *
import bg as BG

OC = '#2a5239'
ORANGE = ['y2', '#f5a94a', '#ee8a34', 't4']
LEMON = ['y1', 'y2', 'y3', 'y4']


def cv(w=96, hh=96):
    return new(w, hh)


def P_pot(im, cx, by, wt, wb, hh, ramp=TERRA, rim=3, oc='inkwarm', soil=True):
    lay = layer(im)
    pot(lay, cx, by, wt, wb, hh, ramp, rim, soil)
    outline(lay, oc); im.alpha_composite(lay)


def P_bush(im, cx, cy, rx, ry, ramp=LEAF, seed=1, n=6, rmin=2.2, rmax=3.6, oc=OC):
    lay = layer(im)
    bush(lay, cx, cy, rx, ry, ramp, random.Random(seed), n=n, rmin=rmin, rmax=rmax)
    outline(lay, oc); im.alpha_composite(lay)


def stroke(im, pts, w0, w1, c):
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        r = w0 + (w1 - w0) * i / max(1, n - 1)
        if r <= 0.6:
            px(im, int(round(x)), int(round(y)), c)
        else:
            ell(im, x, y, r, r, c)


def frond(im, pts, w0, w1, c_hi, c_lo, oc=OC, steps=22):
    """Böjt blad längs en bezier (3 punkter), avsmalnande, ljus ovansida."""
    lay = layer(im)
    b = bez(pts, steps)
    stroke(lay, b, w0, w1, c_lo)
    stroke(lay, [(x - 0.45, y - 0.6) for x, y in b], max(0.3, w0 - 0.7), max(0.1, w1 - 0.5), c_hi)
    if oc:
        outline(lay, oc)
    im.alpha_composite(lay)


def P_leaf(im, x0, y0, x1, y1, wd, c_hi='g3', c_lo='g4', oc=OC, vein=None):
    lay = layer(im)
    leaf(lay, x0, y0, x1, y1, wd, c_hi, c_lo, vein)
    if oc:
        outline(lay, oc)
    im.alpha_composite(lay)


def P_stem(im, pts, c='g5', w=1, oc=OC):
    lay = layer(im)
    b = bez(pts, 20) if len(pts) == 3 else pts
    for (a, bb), (c2, d) in zip(b, b[1:]):
        line(lay, a, bb, c2, d, c, w)
    if oc:
        outline(lay, oc)
    im.alpha_composite(lay)
    return b


def P_flower(im, x, y, cp, cc='y2', big=False, oc=OC):
    lay = layer(im)
    flower(lay, int(round(x)), int(round(y)), cp, cc, big)
    if oc:
        outline(lay, oc)
    im.alpha_composite(lay)


def P_blob(im, cx, cy, rx, ry, ramp, oc='ink', dith=0.6):
    lay = layer(im)
    ball(lay, cx, cy, rx, ry, ramp, dith=dith)
    if oc:
        outline(lay, oc)
    im.alpha_composite(lay)


def P_rect(im, x, y, w, hh, base, hi=None, lo=None, oc='inkwarm'):
    lay = layer(im)
    rect(lay, x, y, w, hh, base)
    if hi:
        hl(lay, x, x + w - 1, y, hi); vl(lay, x, y, y + hh - 1, hi)
    if lo:
        hl(lay, x, x + w - 1, y + hh - 1, lo); vl(lay, x + w - 1, y, y + hh - 1, lo)
    if oc:
        outline(lay, oc)
    im.alpha_composite(lay)


def chain(im, x, y0, y1, c1='i3', c2='i1'):
    for y in range(y0, y1 + 1):
        px(im, x, y, c1 if (y - y0) % 3 else c2)


def hook_chain(im, x, y0, y1):
    lay = layer(im)
    chain(lay, x, y0, y1)
    outline(lay, 'i5'); im.alpha_composite(lay)


def fin(im):
    return BG.tint_ink(im, OC)


def crop_foot(frames, cx):
    """Beskär en eller flera bildrutor till gemensam ruta, symmetriskt kring cx, nederkant = lägsta pixeln."""
    single = not isinstance(frames, (list, tuple))
    fr = [frames] if single else list(frames)
    l = t = 10 ** 6; r = b = -1
    for f in fr:
        bb = f.getbbox()
        if bb:
            l = min(l, bb[0]); t = min(t, bb[1]); r = max(r, bb[2]); b = max(b, bb[3])
    half = max(cx - l, r - cx)
    half = int(math.ceil(half))
    out = [f.crop((cx - half, t, cx + half, b)) for f in fr]
    return out[0] if single else out


def sway(base, hook_y=0, amp=1.6, order=(0, 1, 0, -1)):
    """Gungning: skjuva raderna i sidled, fästet står still."""
    W, H = base.size
    fr = []
    for s in order:
        f = new(W, H)
        for y in range(H):
            t = max(0.0, (y - hook_y) / float(max(1, H - 1 - hook_y)))
            paste(f, base.crop((0, y, W, y + 1)), int(round(s * t ** 1.2 * amp)), y)
        fr.append(f)
    return fr


def glowdot(im, x, y, r, c, a0=110):
    """Halvgenomskinlig glöd runt en ljuspunkt."""
    for yy in range(int(y - r), int(y + r) + 1):
        for xx in range(int(x - r), int(x + r) + 1):
            d = math.hypot(xx - x, yy - y)
            if d <= r:
                a = int(a0 * (1 - d / r) ** 1.2)
                if a > 10 and 0 <= xx < im.width and 0 <= yy < im.height and im.getpixel((xx, yy))[3] == 0:
                    im.putpixel((xx, yy), A(c, a))


def butterfly(im, x, y, f, c1='y2', c2='y4'):
    """Liten fjäril, f = 0..3 (vingarna öppna → halvt → stängda → halvt)."""
    lay = layer(im)
    if f == 0:
        pts = [(-3, -2), (-2, -2), (-3, -1), (-2, -1), (-1, -1), (-2, 0), (-1, 0), (3, -2), (2, -2), (3, -1), (2, -1), (1, -1), (2, 0), (1, 0), (-2, 1), (2, 1)]
    elif f in (1, 3):
        pts = [(-2, -2), (-2, -1), (-1, -1), (-1, 0), (2, -2), (2, -1), (1, -1), (1, 0), (-1, 1), (1, 1)]
    else:
        pts = [(-1, -3), (-1, -2), (-1, -1), (1, -3), (1, -2), (1, -1), (-1, 0), (1, 0)]
    for (dx, dy) in pts:
        px(lay, x + dx, y + dy, c1 if dy < 0 else c2)
    px(lay, x, y - 1, 'inkwarm'); px(lay, x, y, 'inkwarm'); px(lay, x, y + 1, 'inkwarm')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def tub(im, cx, by, w, hh, ramp=('c1', 'c2', 'c3', 'c4'), oc='inkwarm'):
    """Orangeribalja: fyrkantig trälåda med hörnstolpar och knoppar."""
    lay = layer(im)
    x0 = cx - w // 2; y0 = by - hh + 1
    rect(lay, x0, y0, w, hh, ramp[1])
    for x in range(x0, x0 + w):
        u = (x - x0) / float(w - 1)
        for y in range(y0, by + 1):
            px(lay, x, y, ramp[1] if u < 0.55 else ramp[2])
    hl(lay, x0, x0 + w - 1, y0, ramp[0]); hl(lay, x0, x0 + w - 1, y0 + 1, ramp[0])
    hl(lay, x0, x0 + w - 1, y0 + 2, ramp[3])
    hl(lay, x0, x0 + w - 1, by, ramp[3]); hl(lay, x0, x0 + w - 1, by - 1, ramp[2])
    # speglar (fyllningar)
    for px0 in (x0 + 4, cx + 1):
        pw = w // 2 - 6
        hl(lay, px0, px0 + pw, y0 + 5, ramp[3]); vl(lay, px0, y0 + 5, by - 3, ramp[3])
        hl(lay, px0, px0 + pw, by - 3, ramp[0]); vl(lay, px0 + pw, y0 + 5, by - 3, ramp[0])
    # hörnstolpar
    for x in (x0, x0 + w - 2):
        vl(lay, x, y0 - 1, by, ramp[0] if x == x0 else ramp[2]); vl(lay, x + 1, y0 - 1, by, ramp[1] if x == x0 else ramp[3])
        ell(lay, x + 0.5, y0 - 3, 1.6, 1.6, ramp[1]); px(lay, x, y0 - 4, ramp[0])
    hl(lay, x0 + 2, x0 + w - 3, y0, 'e5')
    outline(lay, oc); im.alpha_composite(lay)


def fruit(im, x, y, ramp, r=1):
    lay = layer(im)
    if r == 1:
        for (dx, dy, k) in ((0, 0, 0), (1, 0, 1), (0, 1, 1), (1, 1, 2), (-1, 0, 1) if False else (0, 0, 0)):
            px(lay, x + dx, y + dy, ramp[k])
    else:
        ell(lay, x + 0.5, y + 0.5, 1.9, 1.9, ramp[2]); ell(lay, x + 0.2, y + 0.2, 1.3, 1.3, ramp[1]); px(lay, x, y, ramp[0])
    outline(lay, 'inkwarm'); im.alpha_composite(lay)


def weeds(seed=6, w=36, hmax=14, cols=('y4', 'e2', 'g5', 'g4', 'y3'), heads=True, cx=48, by=90):
    """Ogräshög: vissna löv, torra strån, ett par fröställningar."""
    im = cv()
    rnd = random.Random(seed)
    lay = layer(im)
    for x in range(cx - w // 2, cx + w // 2 + 1):
        t = (x - cx) / (w / 2.0)
        top = by - int(round(5 * max(0, 1 - t * t)))
        for y in range(top, by + 1):
            px(lay, x, y, 'e3' if (x * 7 + y * 3) % 5 else 'e4')
        px(lay, x, top, 'e2')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    n = w // 3 + 1
    for i in range(n):
        x = cx - w / 2.0 + 2 + i * (w - 4) / float(n - 1) + rnd.uniform(-1, 1)
        hgt = rnd.uniform(hmax * 0.45, hmax)
        lean = rnd.uniform(-4, 4)
        P_stem(im, [(x, by - 3), (x + lean * 0.3, by - 3 - hgt * 0.6), (x + lean, by - 3 - hgt)], rnd.choice(cols), 1, 'inkwarm')
    if heads:
        P_blob(im, cx - 8, by - hmax - 3, 2.4, 2.4, ['c1', 'c2', 'c3'], 'c5', 0)
        P_blob(im, cx + 9, by - hmax - 1, 2.2, 2.2, ['v1', 'v2', 'v3'], 'inkwarm', 0)
    P_leaf(im, cx - 4, by - 2, cx - 12, by - 6, 2, 'g4', 'g5'); P_leaf(im, cx + 4, by - 2, cx + 13, by - 5, 2, 'g4', 'g5')
    return fin(im)


def stone_shape(im, rows, x0, y0, ramp=STONE, oc='i5'):
    """Rita en symmetrisk stenform radvis: rows = lista av (halvbredd) per rad kring x0."""
    lay = layer(im)
    n = len(ramp)
    for j, hw in enumerate(rows):
        if hw <= 0:
            continue
        xa = int(round(x0 - hw)); xb = int(round(x0 + hw))
        for x in range(xa, xb + 1):
            u = (x - xa) / float(max(1, xb - xa))
            k = int(abs(u - 0.25) * 1.25 * n)
            px(lay, x, y0 + j, ramp[max(0, min(n - 1, k))])
    if oc:
        outline(lay, oc)
    im.alpha_composite(lay)


def glass_pane(w, hh, old=False):
    """Glasruta som läggs ovanpå väggens ruta: hel (blänk + glimt) eller sprucken med påspikad bräda."""
    im = new(w, hh)
    if not old:
        for y in range(hh):
            for x in range(w):
                k = x + y
                a = 30
                if w - 4 <= k <= w - 1:
                    a = 130
                elif k == w + 2:
                    a = 90
                im.putpixel((x, y), A('white', a))
        for (dx, dy) in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
            px(im, 4 + dx, 5 + dy, 'white')
        return im
    for y in range(hh):
        for x in range(w):
            im.putpixel((x, y), A('#a9a58c', 96 if (x * 3 + y * 5) % 7 else 130))
    cx, cy = w // 2, int(hh * 0.42)
    hole = [(-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2), (2, -1), (-2, 1)]
    for (x1, y1) in ((0, 3), (4, 0), (w - 4, 0), (w - 1, 6), (w - 1, hh - 12), (w - 5, hh - 1), (4, hh - 1), (0, hh - 10)):
        line(im, cx, cy, x1, y1, 'i4')
    for (x1, y1) in ((0, 3), (w - 4, 0), (w - 1, hh - 12), (4, hh - 1)):
        line(im, cx, cy - 1, x1, y1 - 1, 'c1')
    for (dx, dy) in hole:
        px(im, cx + dx, cy + dy, 'i5')
    lay = layer(im)
    for i in range(w):
        y = hh - 5 - int(round(i * 0.35))
        for k in range(4):
            px(lay, i, y + k, ['e2', 'e3', 'e3', 'e4'][k])
    px(lay, 2, hh - 4, 'i5'); px(lay, w - 3, hh - 4 - int(round((w - 3) * 0.35)), 'i5')
    outline(lay, 'inkwarm'); im.alpha_composite(lay)
    return im
