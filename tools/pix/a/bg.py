# -*- coding: utf-8 -*-
"""A2 – pusselskärmens bakgrund (himmel, glasvägg, golv, förgrund)."""
from lib import *

SKY = [mix('b4', 'b3', 0.55), 'b3', 'b2', 'b1', 'c1']
FLOOR = dict(a='#dccaa4', b='#d4c09a', c='#e2d2ae', t='#ddb994', hi='#efe2c2', lo='#bfa67e', joint='#a58c68', jdark='#7f694e')


def sky(w=48, hh=140):
    """Himlen: fem rena toner. Gränsen mellan två toner är en rad mjuka bucklor, inte ett rakt streck och inget brus."""
    im = new(w, hh, col(SKY[0]))
    for k, y0 in enumerate((22, 54, 88, 116)):
        for x in range(w):
            a = math.tau * x / w
            y = y0 + 3 * math.sin(a + k * 1.7) + 1.5 * math.sin(3 * a + k)
            rect(im, x, int(round(y)), 1, hh, SKY[k + 1])
    return im


def cloud(w, hh, blobs):
    """Moln av ellipser: gräddvit kropp, rosa-varm mellanton och ljusblå undersida, med tydliga bucklor."""
    m = new(w, hh)
    for (cx, cy, rx, ry) in blobs:
        ell(m, cx, cy, rx, ry, 'white')
    p = m.load(); im = new(w, hh)
    for x in range(w):
        ys = [y for y in range(hh) if p[x, y][3]]
        for y in ys:
            d = max(ys) - y
            px(im, x, y, 'b2' if d == 0 else mix('b1', 'b2', 0.35) if d <= 2 else 'white')
    for (cx, cy, rx, ry) in blobs[1:]:          # skuggan under varje buckla
        for i in range(int(rx * 1.2)):
            x = int(cx - rx * 0.2 + i); y = int(cy + ry * 0.7 - (i / max(1, rx)) ** 2 * 2)
            if 0 <= x < w and 0 <= y < hh - 3 and p[x, y][3]:
                px(im, x, y, mix('b1', 'b2', 0.35))
    return im


def hills():
    """Tre kullar i lager: disig blågrön längst bort, varm grön närmast. Runda träd med ljus hätta och ett par popplar."""
    W, H = 96, 40
    im = new(W, H)
    far = mix('b2', 'g3', 0.42); far_hi = mix('b1', 'g2', 0.45)
    mid = mix('b3', 'g3', 0.62); mid_hi = mix('b2', 'g2', 0.72); mid_lo = mix('b4', 'g4', 0.68)
    near = mix('g3', 'b3', 0.12); near_hi = mix('g2', 'b2', 0.12); near_lo = mix('g4', 'b4', 0.12)
    y1 = lambda x: 12 + 5 * math.sin(math.tau * x / W + 0.6) + 2 * math.sin(2 * math.tau * x / W + 2.0)
    y2 = lambda x: 22 + 4 * math.sin(math.tau * x / W + 3.4) + 1.5 * math.sin(2 * math.tau * x / W + 1.0)
    y3 = lambda x: 32 + 2.5 * math.sin(math.tau * x / W + 5.0) + 1.2 * math.sin(2 * math.tau * x / W)
    def kulle(f, c, hi, n):
        for x in range(W):
            t = int(round(f(x)))
            rect(im, x, t, 1, H - t, c); rect(im, x, t, 1, n, hi)
    def trad(x, y, r, c, hi, lo):
        for ox in (-W, 0, W):
            ell(im, x + ox, y - r, r, r, lo); ell(im, x + ox - 0.6, y - r - 0.6, r - 0.9, r - 0.9, c); ell(im, x + ox - 1.2, y - r - 1.4, max(0.8, r * 0.4), max(0.6, r * 0.32), hi)
    kulle(y1, far, far_hi, 2)
    for x in (11, 16, 58, 64, 69):
        trad(x, y1(x) + 2, 2.4, far, far_hi, mix('b3', 'g3', 0.5))
    kulle(y2, mid, mid_hi, 2)
    for (x, r) in ((3, 3.4), (22, 4.2), (29, 3.2), (47, 4.4), (76, 3.6), (83, 4.4), (90, 3)):
        trad(x, y2(x) + 2, r, mid, mid_hi, mid_lo)
    for x in (36, 40, 67):                       # popplar
        t = int(y2(x))
        ell(im, x, t - 4, 1.9, 6, mid_lo); ell(im, x - 0.5, t - 4.5, 1, 4.6, mid); px(im, x - 1, t - 7, mid_hi)
    kulle(y3, near, near_hi, 1)
    for x in range(2, W, 8):                     # häcken närmast glaset
        trad(x, y3(x) + 3, 3.6 if x % 16 else 3, near, near_hi, near_lo)
    return im


IR = dict(hi='g4', mid='g5', lo='g6', ink='ink')


def glass_wall():
    """Glasväggen: smidda gröna stolpar med ljus kant, valvbågar i överljuset, klart glas med breda reflexer och en
    sockel av varmt tegel under en stenbänk."""
    W, H = 48, 140
    im = new(W, H)
    for y in range(0, 122):
        for x in range(W):
            im.putpixel((x, y), A('#e6f8ee', 38))
    def reflex(x0, y0, y1, wd, a):
        for y in range(y0, y1):
            for k in range(wd):
                x = x0 + k - (y - y0) // 2
                im.putpixel((x % W, y), A('white', a))
    for (x0, y0, y1) in ((22, 49, 85), (45, 49, 85), (21, 92, 118), (44, 92, 118), (20, 20, 40), (43, 20, 40)):
        reflex(x0, y0, y1, 3, 88); reflex(x0 - 5, y0, y1, 1, 88)
    def post(x, cols, y0=0, y1=121):
        for i, c in enumerate(cols):
            vl(im, x + i, y0, y1, c)
    def rail(y, cols):
        for i, c in enumerate(cols):
            hl(im, 0, W - 1, y + i, c)
    for x in (14, 37):
        post(x, ['g5'], 46)
    post(25, ['g5', 'g6'])
    # valvbågar: två bågar i varje fält, ljus ovansida
    for (c0, c1) in ((4, 24), (27, 47)):
        cx = (c0 + c1) / 2.0
        for a in range(0, 181, 2):
            t = math.radians(a)
            x = int(round(cx - math.cos(t) * 10)); y = int(round(18 - math.sin(t) * 12))
            px(im, x, y, 'g5'); px(im, x, y + 1, 'g6')
        for a in range(0, 181, 4):
            t = math.radians(a)
            px(im, int(round(cx - math.cos(t) * 5)), int(round(18 - math.sin(t) * 6)), 'g5')
        post(int(cx), ['g5'], 18, 43)
        hl(im, c0, c1, 18, 'g5'); hl(im, c0, c1, 19, 'g6')
        for (x, y) in ((c0 + 1, 4), (c1 - 1, 4), (c0 + 2, 4), (c1 - 2, 4), (c0 + 1, 5), (c1 - 1, 5)):
            px(im, x, y, 'g5')
        # solros-ornament mitt på tvärbalken
        cxi = int(cx)
        for (dx, dy, c) in ((0, -1, 'y3'), (-1, 0, 'y3'), (1, 0, 'y4'), (0, 1, 'y4'), (0, 0, 'y1')):
            px(im, cxi + dx, 18 + dy, c)
    rail(0, ['g5', 'g4', 'g5', 'g6', 'g6'])
    rail(43, ['g4', 'g5', 'g5', 'g6'])
    rail(87, ['g4', 'g5', 'g6'])
    post(0, ['g4', 'g5', 'g5', 'g6'])
    for y in (43, 87):                           # knoppar där stolpe och balk möts
        rect(im, 0, y - 1, 4, 5, 'g5'); hl(im, 0, 3, y - 1, 'g3'); vl(im, 0, y - 1, y + 3, 'g3'); px(im, 1, y, 'g1'); hl(im, 0, 3, y + 4, 'g6')
    # stenbänk
    rail(119, ['g6', 'c1', 's1', 's1', 's2', 's4'])
    # tegel: varma rundade stenar med ljus överkant
    rect(im, 0, 125, W, 15, '#8a4a38')
    for row in range(3):
        y = 125 + row * 5; off = 6 * (row % 2)
        for n in range(-1, 5):
            x = n * 12 + off; bi = (n % 4 + row * 3) % 5
            bas = ['t3', mix('t3', 't4', 0.5), 't4', mix('t2', 't3', 0.5), mix('t3', 't4', 0.3)][bi]
            for i in range(11):
                xx = (x + i) % W
                vl(im, xx, y, y + 3, bas); px(im, xx, y, mix(bas, 't1', 0.5)); px(im, xx, y + 3, mix(bas, 't5', 0.5))
    hl(im, 0, W - 1, 139, 'e6')
    for (x, y0, c) in ((5, 136, 'g4'), (6, 135, 'g3'), (7, 137, 'g4'), (30, 136, 'g4'), (31, 134, 'g3'), (32, 137, 'g4')):
        vl(im, x, y0, 138, c)
    return im


def glass_arch():
    W, H = 96, 40
    im = new(W, H)
    lay = layer(im)
    cx = 47.5
    def arc(rx, ry, cy, c, c2):
        for i in range(0, 1801):
            t = math.radians(i / 10.0)
            x = cx - math.cos(t) * rx; y = cy - math.sin(t) * ry
            px(lay, int(round(x)), int(round(y)), c)
            px(lay, int(round(x)), int(round(y)) + 1, c2)
    # stag mellan bågarna
    for a in range(15, 166, 15):
        t = math.radians(a)
        x0 = cx - math.cos(t) * 47; y0 = 39 - math.sin(t) * 33
        x1 = cx - math.cos(t) * 38; y1 = 39 - math.sin(t) * 24
        line(lay, x0, y0, x1, y1, 'g5')
    # ringar mellan stagen
    for a in list(range(22, 80, 15)) + list(range(113, 166, 15)):
        t = math.radians(a + 0.5)
        x = cx - math.cos(t) * 42.5; y = 39 - math.sin(t) * 28.5
        for (dx, dy) in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            px(lay, int(round(x)) + dx, int(round(y)) + dy, 'g4')
    arc(47, 33, 39, 'g5', 'g6')
    arc(38, 24, 39, 'g5', 'g6')
    # överliggare och sidostolpar
    for i, c in enumerate(['g5', 'g4', 'g6']):
        hl(lay, 0, W - 1, i, c)
    for (x0) in (0, 93):
        for i, c in enumerate(['g5', 'g4', 'g6']):
            vl(lay, x0 + i, 0, 39, c)
    # spandrel: snirklar i hörnen
    for s in (1, -1):
        bx = 3 if s == 1 else 92
        for a in range(0, 271, 6):
            t = math.radians(a)
            r = 2 + a / 60.0
            x = bx + s * (9 + math.cos(t) * r); y = 10 + math.sin(t) * r
            px(lay, int(round(x)), int(round(y)), 'g5')
        line(lay, bx + s * 2, 3, bx + s * 17, 3, 'g5')
    # mittrosett: sol med strålar
    ell(lay, cx, 10.5, 4.6, 4.6, 'g5')
    ell(lay, cx, 10.5, 3.2, 3.2, 'y3')
    ell(lay, cx - 0.6, 9.9, 1.8, 1.8, 'y2')
    px(lay, 46, 9, 'y1')
    for a in range(0, 360, 45):
        t = math.radians(a)
        px(lay, int(round(cx + math.cos(t) * 6.4)), int(round(10.5 + math.sin(t) * 6.4)), 'g4')
    commit(im, lay, 'ink')
    return im


def slab(im, x, y, w, hh, base, rnd, spk=0):
    """Stenplatta: rundade hörn, ljus kant uppe till vänster, mjuk skugga nere till höger. Inga prickar."""
    rect(im, x, y, w, hh, base)
    hl(im, x + 1, x + w - 2, y, FLOOR['hi']); vl(im, x, y + 1, y + hh - 2, FLOOR['hi'])
    hl(im, x + 1, x + w - 2, y + hh - 1, FLOOR['lo']); vl(im, x + w - 1, y + 1, y + hh - 2, FLOOR['lo'])
    for (a, b) in ((x, y), (x + w - 1, y), (x, y + hh - 1), (x + w - 1, y + hh - 1)):
        px(im, a, b, FLOOR['joint'])


def floor(kind):
    im = new(24, 24, col(FLOOR['joint'])); mork = mix('a' if False else FLOOR['a'], FLOOR['lo'], 0.45)
    if kind == 'a':
        slab(im, 0, 0, 23, 23, FLOOR['a'], None)
        hl(im, 5, 8, 6, mork); hl(im, 14, 16, 15, mork); px(im, 9, 7, mork)
    elif kind == 'b':
        slab(im, 0, 0, 23, 11, FLOOR['c'], None); slab(im, 0, 12, 11, 11, FLOOR['t'], None); slab(im, 12, 12, 11, 11, FLOOR['b'], None)
        hl(im, 14, 17, 5, mork)
    else:
        slab(im, 0, 0, 23, 23, FLOOR['b'], None)
        for (x, y) in ((15, 1), (15, 2), (14, 3), (14, 4), (13, 5), (12, 6), (12, 7)):
            px(im, x, y, FLOOR['joint']); px(im, x + 1, y, FLOOR['hi'])
        # en liten tuva i fogen
        for (x, y0, y1, c) in ((3, 19, 22, 'g4'), (4, 17, 22, 'g3'), (5, 18, 22, 'g4'), (6, 20, 22, 'g5'), (2, 21, 22, 'g5')):
            vl(im, x, y0, y1, c)
        px(im, 4, 16, 'g2'); px(im, 6, 18, 'y2')
    return im


def hedge():
    """Mörk häckplatta 24×24 som går att lägga kant i kant: överlappande blad i tre djupa gröna toner."""
    W = 24
    im = new(W, W, col('#223a2c'))
    toner = (('#2b4a35', '#345a3d'), ('#29452f', '#305238'))
    for r in range(4):
        for q in range(3):
            cx = q * 8 + (4 if r % 2 else 0); cy = r * 6
            lo, hi = toner[(q + r) % 2]
            for dy in range(6):
                hw = (1, 3, 3, 3, 2, 1)[dy]
                for dx in range(-hw, hw + 1):
                    px(im, (cx + dx) % W, (cy + dy) % W, hi if dx < 0 and dy < 4 else lo)
    return im


def tint_ink(im, inner='g6', inkc='ink'):
    """Inre konturer i mörkgrönt, silhuetten i ink."""
    p = im.load(); w, hh = im.size
    ic = col(inner); k = col(inkc)
    src = im.copy().load()
    for y in range(hh):
        for x in range(w):
            if src[x, y] == ic:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if not (0 <= xx < w and 0 <= yy < hh) or src[xx, yy][3] == 0:
                        p[x, y] = k; break
    return im


def vine_leaf(im, x, y, ang, size, tone=0, oc='#2a5239'):
    """Hjärtformat litet blad som pekar i riktning ang (radianer), med kontur."""
    lay = layer(im)
    sets = [('g2', 'g3'), ('g3', 'g4'), ('g4', 'g5')][tone]
    size *= 1.12
    x1 = x + math.cos(ang) * size; y1 = y + math.sin(ang) * size
    leaf(lay, x, y, x1, y1, size * 0.46, sets[0], sets[1])
    outline(lay, oc)
    im.alpha_composite(lay)


OC = '#2a5239'


def vine(side):
    W, H = 32, 96
    im = new(W, H)
    rnd = random.Random(31 if side == 'l' else 47)
    s = 1 if side == 'l' else -1
    X = lambda x: x if side == 'l' else W - 1 - x
    strands = [
        [(3, -2), (16, 22), (9, 52)],
        [(9, 52), (2, 70), (10, 92)],
        [(12, -2), (27, 12), (22, 34)],
        [(22, 34), (17, 48), (21, 60)],
        [(1, 8), (3, 30), (2, 40)],
        [(22, -2), (30, 4), (30, 16)],
    ]
    back = layer(im)
    leaves = []
    for si, st in enumerate(strands):
        pts = bez([(X(a), b) for a, b in st], 40)
        for (a, b), (c, d) in zip(pts, pts[1:]):
            line(back, a, b, c, d, 'e4' if si < 2 else 'g6')
        step = 6
        for i in range(2, len(pts) - 1, step):
            x, y = pts[i]
            dx = pts[i + 1][0] - pts[i - 1][0]; dy = pts[i + 1][1] - pts[i - 1][1]
            base = math.atan2(dy, dx)
            sidek = 1 if (i // step) % 2 == 0 else -1
            ang = base + sidek * rnd.uniform(1.0, 1.5)
            if math.sin(ang) < -0.3:
                ang = base + sidek * 0.6       # blad hänger hellre nedåt
            leaves.append((y, x, ang, rnd.uniform(5.2, 6.8), rnd.choice([0, 0, 1, 1, 2])))
        ex, ey = pts[-1]
        leaves.append((ey + 2, ex, math.pi / 2 + rnd.uniform(-0.4, 0.4), 4.5, 0))
    # tät lövmassa uppe i hörnet
    for i in range(9):
        x = X(rnd.uniform(0, 26)); y = rnd.uniform(0, 9) * (1 - abs(x - X(4)) / 60)
        leaves.append((y, x, math.pi / 2 + rnd.uniform(-0.9, 0.9), rnd.uniform(4.5, 6), rnd.choice([1, 2, 2])))
    outline(back, OC)
    im.alpha_composite(back)
    leaves.sort()
    for (y, x, ang, size, tone) in leaves:
        vine_leaf(im, x, y, ang, size, tone)
    # små blommor
    fl = [(13, 27), (6, 60), (24, 30), (10, 86), (20, 55)]
    for (x, y) in fl:
        lay = layer(im)
        flower(lay, X(x), y, 'p1' if (x + y) % 2 else 'c1', 'y3', big=False)
        outline(lay, OC); im.alpha_composite(lay)
    tint_ink(im, OC)
    return im


def hang_basket(seed=12, flowers=(('r1', 'y1'), ('p2', 'y1'), ('r1', 'y1'), ('p2', 'y1'), ('y2', 'y4')), as_frames=False):
    W, H = 24, 40
    base = new(W, H)
    lay = layer(base)
    # kedjor
    px(lay, 11, 0, 'i3'); px(lay, 12, 0, 'i3'); px(lay, 11, 1, 'i2'); px(lay, 12, 1, 'i4')
    line(lay, 11, 2, 5, 17, 'i3'); line(lay, 12, 2, 18, 17, 'i4'); vl(lay, 12, 2, 12, 'i3')
    for y in range(3, 17, 3):
        px(lay, int(round(11 - (y - 2) * 6 / 15.0)), y, 'i1')
    base.alpha_composite(lay)
    # korg (kokosfiber i tråd)
    lay = layer(base)
    for j in range(9):
        y = 19 + j
        half = [8, 8, 8, 7.5, 7, 6.5, 5.5, 4.5, 3][j]
        x0 = int(round(11.5 - half)); x1 = int(round(11.5 + half))
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            c = 'e2' if u < 0.3 else ('e3' if u < 0.6 else 'e4')
            if j >= 6 and u > 0.3:
                c = 'e4' if u < 0.6 else 'e5'
            if (x + j * 2) % 4 == 0 and j > 0:
                c = 'e5' if u > 0.4 else 'e4'
            px(lay, x, y, c)
    hl(lay, 4, 19, 19, 'i2'); hl(lay, 4, 9, 19, 'i1'); hl(lay, 15, 19, 19, 'i3')
    commit(base, lay, 'inkwarm')
    # växt: buskig topp + hängande rankor
    rnd = random.Random(seed)
    lay = layer(base)
    bush(lay, 11.5, 14.5, 8.5, 4.5, LEAF, rnd, n=8, rmin=2.2, rmax=3.2)
    outline(lay, OC); base.alpha_composite(lay)
    for (x0, y0, x1, y1, x2, y2) in ((4, 17, 1, 24, 3, 33), (19, 17, 23, 23, 21, 30), (8, 18, 7, 26, 8, 30)):
        pts = bez([(x0, y0), (x1, y1), (x2, y2)], 14)
        lay = layer(base)
        for (a, b), (c, d) in zip(pts, pts[1:]):
            line(lay, a, b, c, d, 'g5')
        outline(lay, OC); base.alpha_composite(lay)
        for i in range(2, len(pts), 4):
            x, y = pts[i]
            vine_leaf(base, x, y, math.pi / 2 + (0.9 if (i // 4) % 2 else -0.9), 3.6, (i // 4) % 2)
        vine_leaf(base, x2, y2, math.pi / 2, 4, 0)
    for (x, y), (c, cc) in zip(((7, 12), (13, 11), (17, 14), (10, 15), (15, 16)), flowers):
        lay = layer(base)
        flower(lay, x, y, c, cc)
        outline(lay, OC); base.alpha_composite(lay)
    tint_ink(base, OC)
    # gungning: skjuva raderna (fästet uppe står still)
    fr = []
    for s in (0, 1, 0, -1):
        f = new(W, H)
        for y in range(H):
            sh = int(round(s * (y / 39.0) ** 1.3 * 1.8))
            row = base.crop((0, y, W, y + 1))
            paste(f, row, sh, y)
        fr.append(f)
    return fr if as_frames else strip(fr)


def small_pot(im, cx, by, w, hh, ramp=TERRA):
    lay = layer(im)
    pot(lay, cx, by, w, max(3, w - 3), hh, ramp, rim=2)
    commit(im, lay, 'inkwarm')


def sprout(im, x, y, hgt=4, c1='g2', c2='g4', oc=OC):
    lay = layer(im)
    vl(lay, x, y - hgt + 1, y, 'g4')
    leaf(lay, x, y - hgt + 1, x - 3, y - hgt - 1, 1.2, c1, c2)
    leaf(lay, x, y - hgt + 1, x + 3, y - hgt - 2, 1.2, c1, c2)
    outline(lay, oc); im.alpha_composite(lay)


def seed_packet(im, x, y, cband, cpic, tilt=0):
    lay = layer(im)
    for j in range(9):
        o = int(round(tilt * (8 - j) / 8.0))
        hl(lay, x + o, x + o + 5, y + j, 'c2' if j > 2 else cband)
        px(lay, x + o + 5, y + j, 'c3' if j > 2 else cband)
    o = int(round(tilt * 0.4))
    px(lay, x + o + 2, y + 5, cpic); px(lay, x + o + 3, y + 5, cpic); px(lay, x + o + 2, y + 6, 'g4'); px(lay, x + o + 3, y + 4, cpic)
    commit(im, lay, 'inkwarm')


def workbench():
    W, H = 96, 40
    im = new(W, H)
    # ben och bakre stag
    lay = layer(im)
    for x0 in (5, 87):
        cyl(lay, x0, 21, 4, 18, ['e2', 'e3', 'e4', 'e5'])
    rect(lay, 9, 30, 78, 3, 'e3'); hl(lay, 9, 86, 30, 'e2'); hl(lay, 9, 86, 32, 'e5')
    rect(lay, 9, 22, 78, 2, 'e5')
    commit(im, lay, 'inkwarm')
    # saker på nedre hyllan
    lay = layer(im)          # jordsäck
    for j in range(9):
        half = [4, 6, 7, 7, 7, 7, 7, 7, 7][j]
        hl(lay, 22 - half, 22 + half, 21 + j, 'e2' if j > 1 else 'e1')
    vl(lay, 28, 23, 29, 'e3'); vl(lay, 29, 23, 29, 'e3'); hl(lay, 17, 27, 22, 'e4')
    hl(lay, 18, 26, 25, 'g5'); hl(lay, 18, 26, 26, 'g4'); hl(lay, 18, 26, 27, 'g5')
    commit(im, lay, 'inkwarm')
    lay = layer(im)          # låda med krukor
    rect(lay, 52, 23, 24, 7, 'e3'); hl(lay, 52, 75, 23, 'e2'); hl(lay, 52, 75, 26, 'e4'); hl(lay, 52, 75, 29, 'e5')
    vl(lay, 52, 23, 29, 'e2'); vl(lay, 75, 23, 29, 'e4'); vl(lay, 63, 23, 29, 'e4')
    commit(im, lay, 'inkwarm')
    small_pot(im, 38, 29, 9, 7); small_pot(im, 38, 25, 9, 4)
    small_pot(im, 46, 29, 7, 5, ['t2', 't3', 't4', 't5', 't6'])
    # bänkskiva
    lay = layer(im)
    rect(lay, 2, 17, 92, 4, 'e2')
    hl(lay, 2, 93, 17, 'e1'); hl(lay, 2, 93, 20, 'e4'); hl(lay, 2, 93, 19, 'e3')
    for x in (24, 47, 70):
        px(lay, x, 18, 'e3'); px(lay, x, 17, 'e2')
    commit(im, lay, 'inkwarm')
    # baksida: låg hylla/ryggbräda med krokar
    lay = layer(im)
    rect(lay, 4, 9, 2, 8, 'e3'); rect(lay, 90, 9, 2, 8, 'e4')
    commit(im, lay, 'inkwarm')
    # krukor med plantor på skivan
    small_pot(im, 14, 16, 11, 9)
    lay = layer(im); rnd = random.Random(3)
    bush(lay, 14, 5, 5, 3.4, LEAF, rnd, n=4, rmin=1.8, rmax=2.6)
    outline(lay, OC); im.alpha_composite(lay); tint_ink(im, OC)
    lay = layer(im); flower(lay, 12, 3, 'r1', 'y1'); flower(lay, 17, 5, 'y2', 'y4'); outline(lay, OC); im.alpha_composite(lay)
    small_pot(im, 28, 16, 8, 6); sprout(im, 28, 10, 4)
    small_pot(im, 37, 16, 8, 6); sprout(im, 37, 10, 3, 'g1', 'g3')
    small_pot(im, 46, 16, 8, 6)
    lay = layer(im); px(lay, 46, 10, 'g3'); px(lay, 46, 9, 'g2'); outline(lay, OC); im.alpha_composite(lay)
    # fröpåsar lutade mot varandra
    seed_packet(im, 54, 8, 'g4', 'r1', 0)
    seed_packet(im, 60, 8, 't3', 'y3', 2)
    # spade (liggande)
    lay = layer(im)
    hl(lay, 69, 75, 15, 'e3'); hl(lay, 69, 75, 14, 'e2')
    commit(im, lay, 'inkwarm')
    lay = layer(im)
    for (x, y, c) in ((76, 14, 'i3'), (77, 14, 'i3'), (78, 13, 'i2'), (79, 13, 'i1'), (80, 13, 'i1'), (81, 13, 'i2'), (82, 14, 'i2'), (78, 14, 'i2'), (79, 14, 'i2'), (80, 14, 'i2'), (81, 14, 'i3'),
                      (78, 15, 'i3'), (79, 15, 'i3'), (80, 15, 'i4'), (81, 15, 'i4'), (82, 15, 'i4'), (83, 14, 'i3')):
        px(lay, x, y, c)
    commit(im, lay, 'ink')
    # staplade tomma krukor
    small_pot(im, 87, 16, 9, 6); small_pot(im, 87, 12, 9, 4); small_pot(im, 87, 9, 9, 4)
    return im


def title_glint():
    fr = []
    sizes = [1, 3, 6, 3]
    for f, s in enumerate(sizes):
        im = new(16, 16)
        cx, cy = 7, 7
        for i in range(-s, s + 1):
            a = 255 if abs(i) <= max(0, s - 3) else (200 if abs(i) < s else 110)
            bl(im, cx + i, cy, 'white', a); bl(im, cx, cy + i, 'white', a)
        if s >= 3:
            for d in range(1, s // 2 + 1):
                for (dx, dy) in ((d, d), (-d, d), (d, -d), (-d, -d)):
                    bl(im, cx + dx, cy + dy, 'y1', 190 if d == 1 else 100)
            bl(im, cx, cy, 'white', 255)
        if s == 6:
            for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                bl(im, cx + dx, cy + dy, 'white', 255)
        fr.append(im)
    return strip(fr)


def build(reg):
    F = 'bg'
    reg.add('sky', sky(), F)
    reg.add('cloud_a', cloud(48, 16, [(24, 11, 22, 4.6), (15, 8, 8, 6), (27, 6.5, 9, 6.5), (37, 9, 7, 5)]), F)
    reg.add('cloud_b', cloud(32, 12, [(16, 8.5, 15, 3.4), (11, 6, 6, 4.6), (20, 5, 6.5, 5)]), F)
    reg.add('cloud_c', cloud(24, 10, [(12, 7, 11, 2.8), (9, 5, 5, 4), (15, 4.5, 4.5, 4)]), F)
    reg.add('hills', hills(), F)
    reg.add('glass_wall', glass_wall(), F)
    reg.add('glass_arch', glass_arch(), F)
    for k in 'abc':
        reg.add('floor_' + k, floor(k), F)
    reg.add('hedge', hedge(), F)
    reg.add('vine_l', vine('l'), F)
    reg.add('vine_r', vine('r'), F)
    reg.add('hang_basket', hang_basket(), F, 4, 3)
    reg.add('workbench', workbench(), F)
    reg.add('title_glint', title_glint(), F, 4, 8)


def puzzle_scene(reg, W=200, H=435, f=0):
    """Hela pusselskärmen som provbild."""
    import board
    I = reg.images
    im = new(W, H, col('s2'))
    for x in range(0, W, 8):
        paste(im, I['sky'], x, 0)
    paste(im, I['cloud_a'], 20, 22); paste(im, I['cloud_b'], 120, 48); paste(im, I['cloud_c'], 150, 14)
    for x in range(-10, W, 96):
        paste(im, I['hills'], x, 84)
    rect(im, 0, 124, W, 20, mix('g3', 'b3', 0.25))
    ox = (W - 240) // 2
    for x in range(ox, W, 48):
        paste(im, I['glass_wall'], x, 0)
    rnd = random.Random(5)
    for y in range(140, H, 24):
        for x in range(-4, W, 24):
            paste(im, I['floor_' + rnd.choice('aaabbbc' if rnd.random() < 0.25 else 'aabb')], x, y)
    # skugga under väggen
    for x in range(W):
        for k, a in enumerate((90, 50, 22)):
            bl(im, x, 140 + k, 'e6', a)
    paste(im, I['glass_arch'], (W - 96) // 2, 0)
    paste(im, I['workbench'], (W - 96) // 2, 104)
    d = board.board_demo(reg)
    bx = (W - d.width) // 2 - 8
    # skugga under odlingslådan
    for x in range(bx + 18, bx + d.width + 2):
        for k, a in enumerate((80, 50, 24)):
            bl(im, x, 176 + d.height - 1 + k, 'e6', a)
    paste(im, d, bx, 176)
    paste(im, I['vine_l'], 0, 0); paste(im, I['vine_r'], W - 32, 0)
    paste(im, I['hang_basket'].crop((f * 24, 0, f * 24 + 24, 40)), 34, 3)
    paste(im, I['hang_basket'].crop((((f + 2) % 4) * 24, 0, ((f + 2) % 4) * 24 + 24, 40)), W - 58, 3)
    return im


def previews(reg):
    I = reg.images
    preview('a_bg', [I[n] for n in ('cloud_a', 'cloud_b', 'cloud_c', 'hills', 'glass_arch', 'workbench', 'floor_a', 'floor_b', 'floor_c', 'title_glint')], scale=5, cols=3, bg='#8fc7dc')
    preview('a_bg_tall', [I['glass_wall'], I['vine_l'], I['vine_r'], I['hang_basket']], scale=5, cols=4, bg='#8fc7dc')
    save_prev('prov_pussel', puzzle_scene(reg), 3)
    gif('a_hang_basket', frames_of(I['hang_basket'], 24), 6, 300, bg='#bfe3ec')
    gif('a_title_glint', frames_of(I['title_glint'], 16), 6, 120, bg='#5d9fc4')
