# -*- coding: utf-8 -*-
"""Grafiker B: bygger om allt (växter, fru Fernsby, smådjur/partiklar), manifestet och översiktsbilderna.
    python tools/pix/b/build.py [plants] [chars] [fx]
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import plants

MAN = {'sprites': {}}


def add(name, rel, w, hh, **kw):
    d = {'file': rel, 'w': w, 'h': hh}
    d.update(kw)
    MAN['sprites'][name] = d


def build_plants():
    import extras
    allfr = {}
    for name, fn in plants.PLANTS:
        fr = fn()
        assert len(fr) == 16 and all(f.size == (24, 32) for f in fr), name
        im = strip(fr); check_alpha(im, name)
        rel = save(im, 'plants/plant_%s.png' % name)
        add('plant_' + name, rel, 24, 32, frames=16,
            anims={'grow': [0, 5, 10], 'idle': [5, 4, 4], 'happy': [9, 4, 8], 'sad': [13, 2, 3], 'sleep': [15, 1, 1]})
        strip_preview('b_plant_%s' % name, fr, scale=6, perrow=8)
        gif('b_plant_%s_idle' % name, fr[5:9], fps=4); gif('b_plant_%s_happy' % name, fr[9:13], fps=8, bg='#5d7f96')
        gif('b_plant_%s_grow' % name, fr[0:5] + fr[5:9], fps=6)
        allfr[name] = fr
        ic = extras.icon(name)
        assert ic.size == (16, 16)
        add('icon_' + name, save(ic, 'plants/icon_%s.png' % name), 16, 16)
        bag = extras.seedbag(name, ic)
        assert bag.size == (20, 24)
        add('seedbag_' + name, save(bag, 'plants/seedbag_%s.png' % name), 20, 24)
    names = [n for n, _ in plants.PLANTS]
    # provbild: alla sju på omväxlande sol-/skuggjord i en 4x2-rabatt
    cells = [allfr[n][5] for n in ('sunflower', 'fern', 'mushroom', 'tulip', 'orchid', 'cactus', 'lily')] + [allfr['sunflower'][10]]
    bed = Image.new('RGBA', (4 * 24, 2 * 24 + 8), h('#6a9a5b'))
    for i, c in enumerate(cells):
        cx_, cy_ = (i % 4) * 24, (i // 4) * 24 + 8
        bed.paste(Image.new('RGBA', (24, 24), h(('#b98d62', '#5d7f96')[(i % 4 + i // 4) % 2])), (cx_, cy_))
    for i, c in enumerate(cells):
        blit(bed, c, (i % 4) * 24, (i // 4) * 24)
    bed2 = Image.new('RGBA', (4 * 24, 2 * 24 + 8), h('#6a9a5b'))
    for i, c in enumerate(cells):
        cx_, cy_ = (i % 4) * 24, (i // 4) * 24 + 8
        bed2.paste(Image.new('RGBA', (24, 24), h(('#5d7f96', '#b98d62')[(i % 4 + i // 4) % 2])), (cx_, cy_))
    for i, c in enumerate(cells):
        blit(bed2, c, (i % 4) * 24, (i // 4) * 24)
    both = Image.new('RGBA', (bed.width * 2 + 4, bed.height), h('#1f3a2d'))
    both.paste(bed, (0, 0)); both.paste(bed2, (bed.width + 4, 0))
    both.resize((both.width * 6, both.height * 6), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'prov_vaxter.png'))
    # prov i verklig skala x1 och x2 (läsbarhet)
    small = both.resize((both.width * 2, both.height * 2), Image.NEAREST).convert('RGB'); small.save(os.path.join(PREV, 'prov_vaxter_x2.png'))
    zz = []
    for n in names:
        zz += [allfr[n][i] for i in (5, 6, 7, 8, 13, 15)]
    strip_preview('b_zoom_alla', zz, scale=7, perrow=6)
    ex = [Image.open(os.path.join(ASSETS, 'plants/icon_%s.png' % n)) for n in names] + [Image.open(os.path.join(ASSETS, 'plants/seedbag_%s.png' % n)) for n in names]
    preview('b_icons_seedbags', ex, scale=6, cols=7, bg='#c9bf9d')


def build_chars():
    import fernsby
    fernsby.build(add)


def build_fx():
    import fx
    fx.build(add)


if __name__ == '__main__':
    what = sys.argv[1:] or ['plants', 'chars', 'fx']
    # behåll det som redan står i manifestet (så att delar kan byggas var för sig)
    mp = os.path.join(ASSETS, 'manifest-b.json')
    if os.path.exists(mp) and sys.argv[1:]:
        MAN = json.load(open(mp, encoding='utf-8'))
    for w_ in ('plants', 'chars', 'fx'):
        if w_ in what:
            if w_ == 'chars' and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fernsby.py')):
                continue
            if w_ == 'fx' and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fx.py')):
                continue
            {'plants': build_plants, 'chars': build_chars, 'fx': build_fx}[w_]()
    write_manifest('b', MAN)
    print('manifest-b.json:', len(MAN['sprites']), 'bilder')
