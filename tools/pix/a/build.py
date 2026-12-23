# -*- coding: utf-8 -*-
"""Bygger om all miljögrafik (A) och skriver assets/manifest-a.json.

    python tools/pix/a/build.py            # allt
    python tools/pix/a/build.py board bg   # bara vissa delar (manifestet skrivs alltid om helt, så kör allt till slut)
"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['board', 'bg', 'title', 'rooms']


def main():
    # angivna delar byggs för sig och läggs in i det manifest som finns; --prov ritar översiktsbilderna (långsamt)
    val = [a for a in sys.argv[1:] if not a.startswith('-')]
    want = val or PARTS
    reg = Reg()
    rooms = {}
    mods = {}
    for p in want:
        try:
            mods[p] = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p:
                raise
            continue
        r = mods[p].build(reg)
        if isinstance(r, dict):
            rooms.update(r)
    data = {'sprites': reg.sprites}
    if rooms:
        data['rooms'] = rooms
    if val:
        gammal = json.load(open(os.path.join(ASSETS, 'manifest-a.json'), encoding='utf-8'))
        gammal['sprites'].update(data['sprites']); gammal.setdefault('rooms', {}).update(rooms); data = gammal
    write_manifest('a', data)
    for p in (want if '--prov' in sys.argv else []):
        if p in mods and hasattr(mods[p], 'previews'):
            mods[p].previews(reg)
    print('klart: %d sprites, %d rum' % (len(reg.sprites), len(rooms)))


if __name__ == '__main__':
    main()
