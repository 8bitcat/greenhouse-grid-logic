# -*- coding: utf-8 -*-
"""A3 – det egna växthuset: rum, saker, sällsynta krukor och miniatyrer."""
import importlib
from lib import *
import shell
from parts import crop_foot

ROOM_IDS = ['orangery', 'pond', 'orchid', 'cactus']
F = 'rooms'


def load_items(rid):
    try:
        return importlib.import_module('it_' + rid)
    except ModuleNotFoundError as e:
        if e.name != 'it_' + rid:
            raise
        return None


def make(fn):
    """Kör en sakfunktion → (remsa, antal rutor, rutbredd, höjd)."""
    r = fn()
    if r[0] == 'raw':
        fr = r[1]
        fr = fr if isinstance(fr, list) else [fr]
    else:
        fr, cx = r
        fr = crop_foot(fr, cx)
        fr = fr if isinstance(fr, list) else [fr]
    return strip(fr), len(fr), fr[0].width, fr[0].height


def build(reg):
    rooms = {}
    for rid in ROOM_IDS:
        mod = load_items(rid)
        reg.add('room_' + rid, shell.room_bg(rid), F)
        entry = {'bg': 'room_' + rid, 'items': []}
        if mod:
            for it in mod.ITEMS:
                name = '%s_%s' % (mod.PREFIX, it['id'])
                im, n, w, hh = make(it['fn'])
                reg.add(name, im, F, n, it.get('fps', 4) if n > 1 else None)
                y = it['hang'] + hh if 'hang' in it else it['y']
                e = {'id': it['id'], 'sprite': name}
                if it.get('before'):
                    bim, bn, bw, bh = make(it['before'])
                    reg.add(name + '_old', bim, F, bn, 4 if bn > 1 else None)
                    e['before'] = name + '_old'
                e.update({'x': it['x'], 'y': y, 'sv': it['sv'], 'en': it['en']})
                entry['items'].append(e)
            if getattr(mod, 'RARE_SLOTS', None):
                entry['rare_slots'] = mod.RARE_SLOTS
        rooms[rid] = entry
    try:
        import extras
        extras.build(reg, rooms)
    except ModuleNotFoundError as e:
        if e.name != 'extras':
            raise
    return rooms


def put(dst, reg, name, x, y, frame=0):
    """Rita en sak med fotpunkten (nederkant mitten) på x,y – samma regel som spelet ska använda."""
    im = reg.images[name]; e = reg.sprites[name]
    w = e['w']
    fr = im.crop((frame * w, 0, frame * w + w, im.height))
    paste(dst, fr, x - w // 2, y - im.height)


def scene(reg, rooms, rid, old=False, frame=0, rare=True):
    im = reg.images['room_' + rid].copy()
    r = rooms[rid]
    items = r['items']          # listordning = upplåsningsordning = ritordning
    for e in items:
        if old:
            if 'before' in e:
                put(im, reg, e['before'], e['x'], e['y'])
        else:
            n = reg.sprites[e['sprite']].get('frames', 1)
            put(im, reg, e['sprite'], e['x'], e['y'], frame % n)
    if rare and not old and 'rare_slots' in r:
        for i, (x, y) in enumerate(r['rare_slots']):
            if 'rare_%d' % (i + 1) in reg.images:
                put(im, reg, 'rare_%d' % (i + 1), x, y)
    return im


def previews(reg, rooms=None):
    rooms = rooms or LAST
    for rid in ROOM_IDS:
        if not rooms[rid]['items']:
            save_prev('prov_rum_' + rid, reg.images['room_' + rid], 3)
            continue
        save_prev('prov_rum_' + rid, scene(reg, rooms, rid), 4)
        save_prev('prov_rum_' + rid + '_old', scene(reg, rooms, rid, old=True), 3)
        ims = []
        for e in rooms[rid]['items']:
            for nm in ([e['sprite']] + ([e['before']] if 'before' in e else [])):
                ims.append(reg.images[nm])
        mw = max(i.width for i in ims)
        preview('a_saker_' + rid, ims, scale=3 if mw > 150 else 4, cols=2 if mw > 150 else 5, bg='#b7b0a2')
        fr = [scene(reg, rooms, rid, frame=f) for f in range(12)]
        gif('a_rum_' + rid, fr, 3, 240)
    try:
        import extras
        extras.previews(reg, rooms)
    except ModuleNotFoundError:
        pass


LAST = None
_build = build


def build(reg):          # noqa – sparar rummen till previews()
    global LAST
    LAST = _build(reg)
    return LAST
