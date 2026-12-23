# -*- coding: utf-8 -*-
"""C4: logotyp och appikon. Kör: python tools/pix/c/logo.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *
import fonts, panels

LW, LH, T = 14, 24, 4   # logotypens bokstäver: bredd, höjd, streck


def R(x, y, w, hh, r=0):
    return rmask(x, y, w, hh, r)


def letter(ch):
    """Egna rundade versaler, 14×24 med 4 px streck (byggda av rundade former)."""
    if ch == 'O':
        return R(0, 0, 14, 24, 5) - R(4, 4, 6, 16, 2)
    if ch == 'U':
        return R(0, 0, 14, 24, (1, 1, 5, 5)) - R(4, 0, 6, 20, (0, 0, 2, 2))
    if ch == 'G':
        m = R(0, 0, 14, 24, 5) - R(4, 4, 6, 16, 2)
        m -= R(8, 7, 6, 5)
        m |= R(7, 12, 7, 4, (1, 1, 0, 0))
        return m
    if ch == 'S':
        up = R(0, 0, 14, 14, 5) - R(4, 4, 6, 6, 2)
        lo = R(0, 10, 14, 14, 5) - R(4, 14, 6, 6, 2)
        up -= R(8, 6, 6, 4); lo -= R(0, 14, 6, 4)
        m = up | lo
        m |= {(10, 5), (11, 5), (12, 5)} | {(1, 18), (2, 18), (3, 18)}
        m -= {(13, 5), (0, 18)}
        return m
    if ch == 'E':
        return (R(0, 0, 4, 24, (2, 0, 0, 2)) | R(0, 0, 13, 4, (2, 1, 1, 0)) | R(0, 10, 11, 4, (0, 1, 1, 0))
                | R(0, 20, 13, 4, (0, 1, 1, 2)))
    if ch == 'H':
        return R(0, 0, 4, 24, 1) | R(10, 0, 4, 24, 1) | R(0, 10, 14, 4)
    if ch == 'N':
        m = R(0, 0, 4, 24, 1) | R(10, 0, 4, 24, 1)
        for y in range(24):
            x0 = int(round(1 + y * 8.0 / 23))
            for x in range(x0, x0 + 5):
                if 0 <= x < 14:
                    m.add((x, y))
        m -= {(0, 0)}
        return m
    if ch == 'R':
        m = R(0, 0, 4, 24, (2, 0, 0, 1)) | (R(0, 0, 14, 14, (2, 5, 5, 0)) - R(4, 4, 6, 6, 2))
        for y in range(13, 24):
            x0 = int(round(5 + (y - 13) * 5.0 / 10))
            for x in range(x0, x0 + 4):
                m.add((x, y))
        m -= {(13, 23)}
        return m
    raise KeyError(ch)


LEAF = ['..bb..',
        '.bccd.',
        'bccdd.',
        'bcdde.',
        '.dee..']
LEAF2 = ['.bb....',
         'bccb...',
         'bcccdd.',
         '.dcdde.',
         '..ddee.']
FLOWER = ['...yY.Yy...',
          '.yYYoYoYYy.',
          '.YYoIIIoYY.',
          'yYoIiiiIoYy',
          'YoIiiiiiIoY',
          '.YIiwiwiIY.',
          'YoIiiiiiIoY',
          'yYoIiiiIoYo',
          '.YYoIIIoYo.',
          '.oYYoYoYYo.',
          '...oY.Yo...']


def sprite(rows, oc='ink', flip=False):
    im = new(len(rows[0]) + 2, len(rows) + 2)
    g(im, 1, 1, rows)
    outline(im, oc)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def logo():
    W, H = 170, 84
    im = new(W, H)
    word = 'GREENHOUSE'
    arc = [5, 3, 1, 0, 0, 0, 0, 1, 3, 5]
    gap = 2
    total = len(word) * LW + (len(word) - 1) * gap - 1   # E är 13 bred
    x0 = (W - total) // 2
    top = 15
    face = new(W, H)
    xs = []
    x = x0
    for k, ch in enumerate(word):
        m = shift(letter(ch), x, top + arc[k])
        xs.append(x)
        paint(face, m, 'c2')
        lo = {p for p in m if p[1] - (top + arc[k]) >= 15}
        paint(face, lo, 'c3')
        # mjuk övergång: varannan pixel på gränsraden
        paint(face, {p for p in m if p[1] - (top + arc[k]) == 14 and (p[0] + p[1]) % 2 == 0}, 'c3')
        paint(face, (edge(m, 't') | edge(m, 'l')) - edge(m, 'b'), 'c1')
        paint(face, edge(m, 'b'), 'c4')
        paint(face, edge(m, 'r') - edge(m, 't') - edge(m, 'b'), 'c3')
        x += (13 if ch == 'E' else LW) + gap
    # kontur 2 px + skugga
    sil = face.copy()
    outline(sil, 'ink', diagonal=True)
    outline(sil, 'ink')
    shadow = {(xx, yy) for xx in range(W) for yy in range(H) if sil.getpixel((xx, yy))[3]}
    paint(im, shift(shadow, 0, 2), 'ink2')
    paint(im, shift(shadow, 0, 1), 'ink2')
    im.alpha_composite(sil)

    # solrosen växer upp ur O:et
    ox = xs[6]
    for y in range(9, top + 3):
        px(im, ox + 6, y, 'g4'); px(im, ox + 7, y, 'g5')
        px(im, ox + 5, y, 'ink'); px(im, ox + 8, y, 'ink')
    im.alpha_composite(sprite(FLOWER, 'inkwarm'), (ox, 0))
    im.alpha_composite(sprite(LEAF), (ox + 8, 8))
    # blad som växer ur bokstäverna
    for (lx, ly, rows, fl) in ((xs[0] - 5, top + arc[0] + 16, LEAF2, False),
                               (xs[1] + 9, top + arc[1] - 5, LEAF, False),
                               (xs[3] - 3, top + arc[3] - 5, LEAF, True),
                               (xs[4] + 8, top + arc[4] + 6, LEAF2, True),
                               (xs[8] + 2, top + arc[8] - 5, LEAF, True),
                               (xs[9] + 9, top + arc[9] + 15, LEAF2, True),
                               (xs[5] + 3, top + arc[5] + 20, LEAF2, False)):
        im.alpha_composite(sprite(rows, 'ink', fl), (lx, ly))

    # träskylten med «GRID LOGIC»
    fb = fonts.load('font_big')
    text = 'GRID LOGIC'
    tw = sum(fb.pos[c][1] + 2 for c in text) - 2
    sw, sh = tw + 20, 24
    sx, sy = (W - sw) // 2, 52
    # snören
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


# ------------------------------------------------------------------ appikonen (64×64 → 1024)
def ellipse_pts(cx, cy, a, b, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    m = set()
    for y in range(int(cy - a - 2), int(cy + a + 3)):
        for x in range(int(cx - a - 2), int(cx + a + 3)):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = dx * ca + dy * sa; v = -dx * sa + dy * ca
            if (u / a) ** 2 + (v / b) ** 2 <= 1:
                m.add((x, y))
    return m


def app_icon():
    S = 64
    im = new(S, S, col('b2'))
    vb = [(0, 2), (20, 3), (41, 3), (62, 2)]      # lodräta spröjsar (x, bredd)
    hb = [(0, 2), (16, 3), (35, 3)]               # vågräta
    shelf = 54
    # glaset: himmel i fyra toner, två moln och buskar längst ner
    for y in range(shelf):
        c = 'b4' if y < 6 else ('b3' if y < 18 else ('b2' if y < 32 else 'b1'))
        rect(im, 0, y, S, 1, c)
    for (mx, my, mw) in ((44, 26, 14), (4, 29, 13), (24, 9, 10)):
        rect(im, mx, my + 2, mw, 2, 'c1'); rect(im, mx + 2, my + 1, mw - 5, 1, 'c1'); rect(im, mx + 4, my, mw - 9, 1, 'c1')
        rect(im, mx + 1, my + 4, mw - 3, 1, 'b1')
    for (r, kol, bas) in ((6.2, 'g3', 0), (4.6, 'g4', 4)):
        for k in range(-1, 8):
            kx = k * 10 + bas; ky = shelf - 3 + (k % 2) * 2 + (0 if bas == 0 else 4)
            bl = circle(kx, ky, r + (k % 3) * 0.8)
            for (x, y) in bl:
                if y < shelf: px(im, x, y, kol)
            for (x, y) in edge(bl, 't') | (edge(bl, 'l') - edge(bl, 'b')):
                if y < shelf and x < kx + 1: px(im, x, y, 'g2' if kol == 'g3' else 'g3')
    # solrutan uppe till vänster + solstråle snett ner genom glaset
    rect(im, 2, 2, 18, 14, 'y1')
    sun = circle(2, 2, 9.5)
    paint(im, {p for p in sun if 2 <= p[0] < 20 and 2 <= p[1] < 16}, 'y2')
    paint(im, {p for p in circle(2, 2, 6.2) if 2 <= p[0] < 20 and 2 <= p[1] < 16}, 'y3')
    for (x, y) in ((13, 5), (14, 6), (15, 7), (11, 10), (12, 11), (13, 12), (6, 12), (6, 13), (17, 3)):
        px(im, x, y, 'y2')
    for y in range(2, shelf):
        for x in range(2, 62):
            d = x - y * 0.8
            if (x < 20 and y < 16):
                continue
            if 3 <= d < 12 or 16 <= d < 19:
                c = im.getpixel((x, y))
                im.putpixel((x, y), mix(c, 'c1', 0.55))
    # blänk i rutorna
    for (gx, gy) in ((27, 5), (48, 5), (48, 24), (6, 24)):
        for k in range(6):
            px(im, gx + 5 - k, gy + k, 'white')
        for k in range(3):
            px(im, gx + 8 - k, gy + 1 + k, 'white')
    # järnstommen
    for (x, w) in vb:
        rect(im, x, 0, w, shelf, 'g6')
        rect(im, x, 0, 1, shelf, 'g5' if w == 3 else 'g6')
        rect(im, x + w - 1, 0, 1, shelf, 'ink')
    for (y, w) in hb:
        rect(im, 0, y, S, w, 'g6')
        rect(im, 0, y, S, 1, 'g5' if w == 3 else 'g6')
        rect(im, 0, y + w - 1, S, 1, 'ink')
    for (x, w) in vb:       # knutpunkter
        for (y, hw) in hb:
            if w == 3 and hw == 3:
                rect(im, x, y, 3, 3, 'g6'); px(im, x + 1, y + 1, 'g4')
    # hyllan
    rect(im, 0, shelf, S, 10, 'e2')
    rect(im, 0, shelf, S, 1, 'inkwarm'); rect(im, 0, shelf + 1, S, 1, 'e1')
    rect(im, 0, shelf + 5, S, 1, 'e3'); rect(im, 0, shelf + 8, S, 2, 'e4')
    for x in (9, 30, 50):
        px(im, x, shelf + 3, 'e3'); px(im, x + 1, shelf + 3, 'e3')

    fg = new(S, S)
    # stjälk och blad
    for y in range(32, 47):
        px(fg, 31, y, 'g3'); px(fg, 32, y, 'g4'); px(fg, 33, y, 'g5')
    lf = ['....bbbb...',
          '..bbcccccb.',
          '.bccccccddd',
          'bccccddddd.',
          '.cddddde...',
          '..ddee.....']
    g(fg, 34, 37, lf)
    t = new(11, 6); g(t, 0, 0, lf); fg.alpha_composite(t.transpose(Image.FLIP_LEFT_RIGHT), (20, 39))
    # krukan
    rim = rmask(19, 45, 26, 5, 1)
    paint(fg, rim, 't3'); paint(fg, edge(rim, 't'), 't1'); paint(fg, edge(rim, 'b'), 't4')
    for y in range(50, 62):
        ins = (y - 50) // 3
        for x in range(21 + ins, 43 - ins):
            px(fg, x, y, 't3')
        px(fg, 21 + ins, y, 't2'); px(fg, 22 + ins, y, 't2')
        px(fg, 42 - ins, y, 't5'); px(fg, 41 - ins, y, 't4'); px(fg, 40 - ins, y, 't4')
    rect(fg, 21, 50, 22, 1, 't5')
    for x in range(20, 24): px(fg, x, 46, 't1')
    px(fg, 21, 47, 'c1'); px(fg, 22, 47, 't1')
    for y in range(46, 49): px(fg, 43, y, 't4')
    # solrosens kronblad: bakre varv (mörkare) och främre
    cx, cy = 32.0, 22.0
    back = set(); front = set()
    for k in range(12):
        a = k * math.pi / 6 + math.pi / 12
        back |= ellipse_pts(cx + 10.0 * math.cos(a), cy + 10.0 * math.sin(a), 5.2, 2.8, a)
    paint(fg, back, 'y4')
    for k in range(12):
        a = k * math.pi / 6
        pet = ellipse_pts(cx + 10.0 * math.cos(a), cy + 10.0 * math.sin(a), 5.6, 2.9, a)
        paint(fg, pet, 'y3')
        paint(fg, erode(pet) , 'y2')
        paint(fg, {p for p in erode(pet) if (p[0] - 1, p[1] - 1) not in erode(pet) and (p[0], p[1] - 1) not in erode(pet)}, 'y1')
        front |= pet
    # ansiktet
    disc = circle(cx, cy, 8.2)
    paint(fg, disc, 'e3')
    paint(fg, {p for p in disc if (p[0] - cx) * 0.6 + (p[1] - cy) > 4.5}, 'e4')
    paint(fg, (edge(disc, 't') | edge(disc, 'l')) - edge(disc, 'b') - edge(disc, 'r'), 'e2')
    for (x, y) in edge(disc, 'b') | edge(disc, 'r'):
        px(fg, x, y, 'e5')
    for (x, y) in ((29, 16), (32, 15), (35, 16), (27, 18), (33, 17)):
        px(fg, x, y, 'e2')
    for (ex, ey) in ((28, 19), (35, 19)):
        rect(fg, ex, ey, 2, 5, 'e6'); px(fg, ex, ey, 'c1'); px(fg, ex, ey + 1, 'c1')
    g(fg, 27, 25, ['Z........Z',
                   '.Z......Z.',
                   '..ZZZZZZ..',
                   '...pppp...'], {'Z': 'e6', 'p': 't2'})
    px(fg, 26, 24, 't2'); px(fg, 27, 24, 't2'); px(fg, 37, 24, 't2'); px(fg, 38, 24, 't2')
    outline(fg, 'inkwarm')
    # mjuk skugga på hyllan under krukan
    for x in range(22, 48):
        for y in (62, 63):
            c = im.getpixel((x, y)); im.putpixel((x, y), mix(c, 'e6', 0.45))
    im.alpha_composite(fg)
    return im.convert('RGB')


def build():
    out = []; man = {}
    lg = logo()
    save(lg, 'logo/logo.png')
    man['logo'] = {'file': 'logo/logo.png', 'w': lg.width, 'h': lg.height}
    ic = app_icon()
    os.makedirs(os.path.join(ASSETS, 'logo'), exist_ok=True)
    big = ic.resize((1024, 1024), Image.NEAREST)
    big.save(os.path.join(ASSETS, 'logo', 'icon_1024.png'))
    big.resize((180, 180), Image.LANCZOS).save(os.path.join(ASSETS, 'logo', 'icon_180.png'))
    return lg, ic, man


def previews(lg, ic):
    os.makedirs(PREV, exist_ok=True)
    sky = new(190, 100, col('b2'))
    for y in range(100):
        rect(sky, 0, y, 190, 1, 'b3' if y < 40 else 'b2')
    sky.alpha_composite(lg, (10, 8))
    sky.resize((190 * 5, 100 * 5), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_logo.png'))
    big = ic.resize((1024, 1024), Image.NEAREST)
    sh = Image.new('RGB', (1024 + 40 + 180 + 20 + 60 + 20, 1024), (40, 40, 40))
    sh.paste(big, (0, 0))
    sh.paste(big.resize((180, 180), Image.LANCZOS), (1064, 0))
    sh.paste(big.resize((60, 60), Image.LANCZOS), (1264, 0))
    sh.paste(big.resize((120, 120), Image.LANCZOS), (1064, 200))
    sh.resize((sh.width * 3 // 4, sh.height * 3 // 4), Image.LANCZOS).save(os.path.join(PREV, 'c_appikon.png'))
    big.resize((60, 60), Image.LANCZOS).resize((240, 240), Image.NEAREST).save(os.path.join(PREV, 'c_appikon_60.png'))


if __name__ == '__main__':
    lg, ic, m = build()
    previews(lg, ic)
    print(m)
