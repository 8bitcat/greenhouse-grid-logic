# -*- coding: utf-8 -*-
"""Bygger om ALL grafik i rätt ordning (cirka 20 s): python tools/pix/build.py [a] [b] [c]
Ordningen spelar roll: a/build och b/build skriver om sina manifest, de andra lägger till i dem."""
import os, subprocess, sys
HAR = os.path.dirname(os.path.abspath(__file__))
STEG = [('a', ['a/build.py']), ('b', ['b/build.py']), ('b', ['b/nytt12.py']), ('ab', ['nya_rum.py']), ('ab', ['nya_rum.py', '12']),
        ('c', ['c/build.py']), ('c', ['c/logo_plant.py', '--skriv'])]
vill = ''.join(sys.argv[1:]) or 'abc'
kor = lambda s: subprocess.Popen([sys.executable, os.path.join(HAR, s[0])] + s[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
fel = 0
# a, b och c är oberoende av varandra: huvudbyggena körs samtidigt, resten i ordning
forst = [s for d, s in STEG if s[0].endswith('build.py') and d in vill]
sen = [s for d, s in STEG if not s[0].endswith('build.py') and any(x in vill for x in d)]
for grupp in [forst] + [[s] for s in sen]:
    for s, p in [(s, kor(s)) for s in grupp]:
        ut = p.communicate()[0].strip().splitlines()
        print(('OK  ' if p.returncode == 0 else 'FEL ') + ' '.join(s) + ': ' + (ut[-1] if ut else ''))
        if p.returncode: print('\n'.join(ut[-12:])); fel = 1
sys.exit(fel)
