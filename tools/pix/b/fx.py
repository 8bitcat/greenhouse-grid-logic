# -*- coding: utf-8 -*-
"""B3. Smådjur och partiklar (assets/fx/)."""
from lib import *
from PIL import ImageDraw


def G(w, hh, rows, leg, x=0, y=0, ink=None):
    im = new(w, hh)
    grid(im, x, y, rows, leg)
    if ink:
        outline(im, ink)
    return im


# ------------------------------------------------------------------ fjärilar
WING = [".AA.",
        "AAAa",
        "AHAa",
        "AAAa",
        ".Aaa",
        ".BBb",
        "BBBb",
        ".Bb."]


def butterfly(pal):
    out = []
    for i, cols in enumerate(([0, 1, 2, 3], [0, 2, 3], [3], [0, 2, 3])):
        im = new(12, 12)
        w = len(cols)
        dy = 0 if w > 1 else -1
        for j, row in enumerate(WING):
            for k, c in enumerate(cols):
                ch = row[c]
                if ch == '.':
                    continue
                px(im, 5 - w + k, 2 + j + dy, pal[ch])          # vänster vinge
                px(im, 6 + w - k, 2 + j + dy, pal[ch])          # höger vinge (speglad)
        outline(im, 'ink')
        for y in range(3, 10):
            px(im, 5, y, 'inkwarm'); px(im, 6, y, 'inkwarm')
        pts(im, [(5, 4), (6, 4)], 'e3')
        pts(im, [(4, 1), (7, 1), (5, 2), (6, 2)], 'inkwarm')
        out.append(im)
    return out


# ------------------------------------------------------------------ bi
BEE = [["..........",
        "...ww.ww..",
        "...www.w..",
        "....ww....",
        ".kyykyy...",
        "kkyykyye..",
        ".kyykyy...",
        ".........."],
       ["..........",
        "..........",
        ".www......",
        "..wwwwww..",
        ".kyykyy...",
        "kkyykyye..",
        ".kyykyy...",
        ".........."]]


def bee():
    leg = {'w': 'b1', 'k': 'inkwarm', 'y': 'y3', 'e': 'y3'}
    out = []
    for rows in BEE:
        im = G(10, 10, rows, leg, 1, 1, 'inkwarm')
        px(im, 8, 6, 'ink2'); px(im, 7, 5, 'y2'); px(im, 3, 5, 'y2')
        out.append(im)
    return out


# ------------------------------------------------------------------ rödhake
BIRD_STAND = ["........hhh...",
              ".......hhhhh..",
              "......hhOEOhkk",
              "......hOOOOOk.",
              ".t...hhOOOOO..",
              ".tt.hhhhOOOO..",
              "..thhwwhhOOc..",
              "..hhhwwwhccc..",
              "...hhhwwhccc..",
              "....hhhhccc..."]
BIRD_PECK = ["..............",
             ".tt...........",
             "..tthhhh......",
             "...hhhhhhhh...",
             "...hhwwwhhhhh.",
             "...hhhwwhOOEh.",
             "....hhhhcOOOOk",
             ".....hccccOOkk",
             "......cccc....",
             ".............."]
BL = {'h': 'e3', 'w': 'e4', 't': 'e4', 'O': 't3', 'c': 'c2', 'E': 'ink2', 'k': 'y4'}


def bird():
    def mk(rows, dy, legs, dx=0, wing=False):
        im = new(16, 16)
        grid(im, 1 + dx, 3 + dy, rows, BL)
        # ljusare rygg och bröst
        for (x, y) in [(9, 3), (8, 4), (10, 3)] if rows is BIRD_STAND else [(5, 5), (6, 5)]:
            if im.getpixel((x + dx, y + dy))[3]:
                px(im, x + dx, y + dy, 'e2')
        if wing:
            pts(im, [(4 + dx, 7 + dy), (3 + dx, 6 + dy), (5 + dx, 7 + dy)], 'e4')
        outline(im, 'inkwarm')
        for (x, y) in legs:
            px(im, x, y, 'e5')
        return im
    gy = 14
    stand_legs = [(7, 13), (7, 14), (8, 14), (10, 13), (10, 14), (11, 14)]
    f = [mk(BIRD_STAND, 0, stand_legs),
         mk(BIRD_STAND, 1, [(7, 14), (8, 14), (10, 14), (11, 14)]),
         mk(BIRD_STAND, -2, [(7, 11), (7, 12), (10, 11), (10, 12)], wing=True),
         mk(BIRD_STAND, -4, [(7, 9), (6, 10), (10, 9), (9, 10)], wing=True),
         mk(BIRD_PECK, 1, stand_legs),
         mk(BIRD_PECK, 2, [(7, 14), (8, 14), (10, 14), (11, 14)], dx=1)]
    return f


# ------------------------------------------------------------------ snigel
def snail():
    out = []
    for ext in (0, 1, 2, 1):
        im = new(16, 12)
        b = new(16, 12)
        hx = 11 + ext
        tail = 2 if ext < 2 else 3
        for x in range(tail, hx + 2):
            px(b, x, 9, 'e1'); px(b, x, 10, 'e2')
        px(b, tail - 1, 10, 'e2')
        for y in range(5, 9):
            px(b, hx, y, 'e1'); px(b, hx + 1, y, 'e1' if y > 5 else 'c2')
        px(b, hx, 5, 'c2')
        wig = 1 if ext == 1 else 0
        pts(b, [(hx + 1, 4), (hx + 1, 3), (hx - 1, 4 + wig), (hx - 1, 3 + wig)], 'e1')
        outline(b, 'inkwarm')
        pts(b, [(hx + 1, 2), (hx - 1, 2 + wig)], 'ink2')
        px(b, hx + 1, 7, 'inkwarm')
        im.alpha_composite(b)
        s = new(16, 12)
        ball(s, 6.5, 5.5, 3.7, 3.7, 't1', 't3', 't4')
        pts(s, [(5, 6), (5, 5), (5, 4), (6, 3), (7, 3), (8, 4), (8, 5), (8, 6), (7, 7)], 't5')
        pts(s, [(6, 5), (7, 5)], 't5')
        outline(s, 'inkwarm')
        im.alpha_composite(s)
        out.append(im)
    return out


# ------------------------------------------------------------------ nyckelpiga
LADY = [[".k....k.",
         "..KKKK..",
         ".HRKKRr.",
         "RHkRRkRr",
         "RRRKKRRr",
         "RkRKKRkr",
         ".RRKKRr.",
         "..rrrr.."],
        ["..k..k..",
         "..KKKK..",
         ".HRKKRr.",
         "RHkRRkRr",
         "RRRKKRRr",
         "RkRKKRkr",
         ".RRKKRr.",
         "..rrrr.."]]


def ladybug():
    leg = {'K': 'ink2', 'R': 'r1', 'k': 'ink2', 'r': 'r3', 'H': 't1'}
    return [G(8, 8, rows, leg) for rows in LADY]


# ------------------------------------------------------------------ kronblad och löv
PETAL = [["......", "..HM..", ".HMMS.", ".MMSS.", "..SS..", "......"],
         ["......", "....M.", "..HMS.", ".HMS..", ".MS...", "......"],
         ["......", "......", ".HMMS.", "..SS..", "......", "......"],
         ["......", ".M....", ".SMH..", "..SMH.", "...SM.", "......"]]
LEAF = [["........", "...HM...", "..HMMM..", ".HMvMMS.", ".MMvMSS.", "..MvSS..", "...s....", "........"],
        ["........", ".....MM.", "...HMMS.", "..HMvS..", ".HMvSS..", ".MSS....", "s.......", "........"],
        ["........", "........", "........", "sHMMMMS.", "..SSSS..", "........", "........", "........"],
        ["........", ".MM.....", ".SMMH...", "..SvMH..", "..SSvMH.", "....SSM.", ".......s", "........"]]


def petals(m, s, hi):
    return [G(6, 6, r, {'M': m, 'S': s, 'H': hi}) for r in PETAL]


def leaf_fx():
    return [G(8, 8, r, {'M': 'g3', 'S': 'g5', 'H': 'g2', 'v': 'g5', 's': 'e4'}) for r in LEAF]


# ------------------------------------------------------------------ glitter, droppe, plask
def sparkle():
    out = []
    for i in range(4):
        im = new(9, 9)
        c = 4
        if i == 0:
            pts(im, [(c, c)], 'white'); pts(im, [(c - 1, c), (c + 1, c), (c, c - 1), (c, c + 1)], 'y1')
        elif i == 1:
            pts(im, [(c, c), (c - 1, c), (c + 1, c), (c, c - 1), (c, c + 1)], 'white')
            pts(im, [(c - 2, c), (c + 2, c), (c, c - 2), (c, c + 2)], 'y1')
        elif i == 2:
            for k in range(1, 5):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    px(im, c + dx * k, c + dy * k, 'white' if k < 3 else ('y1' if k == 3 else 'y2'))
            pts(im, [(c, c)], 'white')
            pts(im, [(c - 1, c - 1), (c + 1, c - 1), (c - 1, c + 1), (c + 1, c + 1)], 'y1')
        else:
            pts(im, [(c, c)], 'y1')
            pts(im, [(c - 3, c), (c + 3, c), (c, c - 3), (c, c + 3)], 'y2')
            pts(im, [(c - 2, c - 2), (c + 2, c + 2), (c + 2, c - 2), (c - 2, c + 2)], 'y1')
        out.append(im)
    return out


DROP = [["........", "...D....", "...D....", "..DMD...", "..DMD...", ".DHMMD..", ".DHMMD..", ".DMMMD..", "..DDD...", "........"],
        ["...D....", "...D....", "..DMD...", "..DMD...", "..DMD...", ".DHMMD..", ".DHMMD..", ".DMMMD..", "..DDD...", "........"],
        ["........", "........", "...D....", "..DMD...", ".DHMMD..", ".DHMMD..", "DHMMMMD.", ".DMMMD..", "..DDD...", "........"]]
SPLASH = [["................", "................", "................", "................",
           ".......LL.......", "......LWWL......", ".....MLLLLM.....", "....MMMMMMMM...."],
          ["................", "................", "....L......L....", ".....L.LL.L.....",
           ".....LLWWLL.....", "....M.LWWL.M....", "...MM.MLLM.MM...", "..MMMMMMMMMMMM.."],
          ["..L..........L..", "................", "...L...LL...L...", "....L......L....",
           "..L..L....L..L..", "................", "..MM..MMMM..MM..", ".MMMMMMMMMMMMMM."],
          [".L............L.", "................", "................", "..L..........L..",
           "................", "....L......L....", "................", "MMM.MMMMMMMM.MMM"]]
WL = {'D': 'b5', 'M': 'b3', 'H': 'b1', 'L': 'b2', 'W': 'b1'}


# ------------------------------------------------------------------ blomring
def bloom_ring():
    out = []
    rs = [3.5, 6.5, 9.5, 12.0, 13.8, 14.8]
    al = [255, 245, 220, 180, 125, 70]
    for i, r in enumerate(rs):
        im = new(32, 32)
        c = 15.5
        for y in range(32):
            for x in range(32):
                d = math.hypot(x - c, y - c)
                if abs(d - r) <= 0.75:
                    im.putpixel((x, y), h(P['c1'], al[i]))
                elif abs(d - (r + 1.3)) <= 0.6 or (abs(d - (r - 1.4)) <= 0.6 and r > 5):
                    im.putpixel((x, y), h(P['y1'], al[i] // 2))
        n = 8
        for k in range(n):
            a = k * 2 * math.pi / n + i * 0.16
            x, y = c + math.cos(a) * r, c + math.sin(a) * r
            xi, yi = int(round(x)), int(round(y))
            if k % 2 == 0:      # kronblad
                cc = ('y2', 'y3') if k % 4 == 0 else ('p1', 'p2')
                if i < 4:
                    pts(im, [(xi, yi), (xi + 1, yi), (xi, yi + 1)], cc[0]); px(im, xi + 1, yi + 1, cc[1])
                elif i == 4:
                    pts(im, [(xi, yi), (xi + 1, yi)], cc[0])
                else:
                    px(im, xi, yi, cc[0])
            else:               # små blad
                if i < 4:
                    pts(im, [(xi, yi), (xi + 1, yi + 1)], 'g2'); px(im, xi + 1, yi, 'g3')
                elif i == 4:
                    px(im, xi, yi, 'g2')
        if i in (1, 2, 3):      # glitter innanför ringen
            for k in range(4):
                a = k * math.pi / 2 + 0.6 + i
                px(im, int(round(c + math.cos(a) * (r - 3.5))), int(round(c + math.sin(a) * (r - 3.5))), 'white')
        out.append(im)
    return out


HEART = [".KK.KK..", "KHRKRRK.", "KRRRRRK.", "KRRRRRK.", ".KRRRK..", "..KRK...", "...K....", "........"]
NOTE = ["..KKKKK.", "..KLLLK.", "..K...K.", "..K...K.", ".KK..KK.", "KLK.KLK.", "KK..KK..", "........"]


def zzz():
    Z4 = ["ZZZZ", "..Z.", ".Z..", "ZZZZ"]
    Z5 = ["ZZZZZ", "...Z.", "..Z..", ".Z...", "ZZZZZ"]
    Z6 = ["ZZZZZZ", "....Z.", "...Z..", "..Z...", ".Z....", "ZZZZZZ"]
    out = []
    for n, (rows, x, y) in enumerate(((Z4, 1, 7), (Z5, 3, 3), (Z6, 5, 0))):
        im = new(12, 12)
        if n:       # den förra z:an bleknar bort
            pr, px_, py_ = ((Z4, 1, 7), (Z5, 3, 3))[n - 1]
            if n == 1:
                grid(im, px_, py_, pr, {'Z': 'b4'})
        sh = new(12, 12); grid(sh, x + 1, y + 1, rows, {'Z': 'inkblue'}); im.alpha_composite(sh)
        grid(im, x, y, rows, {'Z': 'white'})
        out.append(im)
    return out


def star_fly():
    out = []
    for i in range(4):
        rot = math.radians(-90 + i * 18)
        big = Image.new('L', (14, 14), 0)
        d = ImageDraw.Draw(big)
        P_ = []
        for k in range(10):
            a = rot + k * math.pi / 5
            r = 5.6 if k % 2 == 0 else 2.6
            P_.append((6.5 + math.cos(a) * r, 6.5 + math.sin(a) * r))
        d.polygon(P_, fill=255)
        im = new(14, 14)
        m = big.load()
        for y in range(14):
            for x in range(14):
                if m[x, y]:
                    dd = (x - 6.5) + (y - 6.5)
                    px(im, x, y, 'y1' if dd < -3 else ('y4' if dd > 3.5 else 'y3'))
        px(im, 5, 5, 'white'); px(im, 6, 5, 'y1'); px(im, 5, 6, 'y1')
        outline(im, 'y5')
        out.append(im)
    return out


DUST = [["........", "........", "........", "........", "........", "...LL...", "..LMML..", "..MMMM.."],
        ["........", "........", "........", ".LL..LL.", "LMML.MML", ".MM..MM.", "...MM...", "........"],
        ["........", ".L....L.", "LML..LML", ".M....M.", "........", "...L....", "..MM....", "........"],
        ["L......L", "........", ".M....M.", "........", "........", "...L....", "........", "........"]]


def build(add):
    S = []
    def put(name, frames, fps=None, check=True):
        w, hh = frames[0].size
        im = strip(frames) if len(frames) > 1 else frames[0]
        if check:
            check_alpha(im, name)
        kw = {}
        if len(frames) > 1:
            kw = {'frames': len(frames), 'fps': fps or 6}
        if name == 'bird':
            kw['anims'] = {'stand': [0, 2, 2], 'hop': [2, 2, 6], 'peck': [4, 2, 4]}
        add(name, save(im, 'fx/%s.png' % name), w, hh, **kw)
        S.append((name, frames))
    put('butterfly_a', butterfly({'A': 'y2', 'a': 'y3', 'B': 'y3', 'b': 'y4', 'H': 'c1'}), 10)
    put('butterfly_b', butterfly({'A': 'b3', 'a': 'b4', 'B': 'b4', 'b': 'b5', 'H': 'b1'}), 10)
    put('bee', bee(), 12)
    put('bird', bird(), 6)
    put('snail', snail(), 3)
    put('ladybug', ladybug(), 6)
    put('petal_a', petals('y2', 'y4', 'y1'), 6)
    put('petal_b', petals('p2', 'p3', 'p1'), 6)
    put('petal_c', petals('r1', 'r3', 't2'), 6)
    put('petal_d', petals('c1', 'c4', 'white'), 6)
    put('leaf', leaf_fx(), 6)
    put('sparkle', sparkle(), 8)
    put('drop', [G(8, 10, r, WL) for r in DROP], 8)
    put('splash', [G(16, 8, r, WL) for r in SPLASH], 10)
    put('bloom_ring', bloom_ring(), 12, check=False)
    put('heart', [G(8, 8, HEART, {'K': 'r3', 'R': 'r1', 'H': 'p1'})])
    put('note', [G(8, 8, NOTE, {'K': 'inkblue', 'L': 'b4'})])
    put('zzz', zzz(), 2)
    put('star_fly', star_fly(), 10)
    put('dust', [G(8, 8, r, {'L': 'e1', 'M': 'e2'}) for r in DUST], 10)
    # översikt: varje rad en bild med sina rutor
    mw = max(f[0].width * len(f) for _, f in S)
    rows = []
    for name, fr in S:
        rows.append(strip(fr))
    sheet = Image.new('RGBA', (140, sum(r.height + 2 for r in rows[:10]) + 2), h('#6a9a5b'))
    y = 2
    sheet2 = Image.new('RGBA', (200, sum(r.height + 2 for r in rows[10:]) + 2), h('#5d7f96'))
    for r in rows[:10]:
        sheet.alpha_composite(r, (2, y)); y += r.height + 2
    y = 2
    for r in rows[10:]:
        sheet2.alpha_composite(r, (2, y)); y += r.height + 2
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'b_fx_1.png'))
    sheet2.resize((sheet2.width * 5, sheet2.height * 5), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'b_fx_2.png'))
    for name in ('butterfly_a', 'bird', 'snail', 'bloom_ring', 'star_fly', 'splash'):
        fr = dict(S)[name]
        gif('b_fx_' + name, fr, scale=8, fps=8, bg='#6a9a5b')


if __name__ == '__main__':
    build(lambda *a, **k: None)
