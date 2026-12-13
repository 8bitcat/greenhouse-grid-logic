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
    want = [a for a in sys.argv[1:] if not a.startswith('-')] or PARTS
    reg = Reg()
    rooms = {}
    mods = {}
    for p in PARTS:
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
    write_manifest('a', data)
    for p in want:
        if p in mods and hasattr(mods[p], 'previews'):
            mods[p].previews(reg)
    print('klart: %d sprites, %d rum' % (len(reg.sprites), len(rooms)))


if __name__ == '__main__':
    main()
