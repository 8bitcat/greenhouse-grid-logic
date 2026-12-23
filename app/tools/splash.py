# -*- coding: utf-8 -*-
"""Appens startbild (LaunchScreen): spelets logga i heltalsförstoring på appens gröna botten.  python app/tools/splash.py"""
import os
from PIL import Image
ROT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
lg = Image.open(os.path.join(ROT, 'assets', 'logo', 'logo.png')).convert('RGBA')
lg = lg.resize((lg.width * 6, lg.height * 6), Image.NEAREST)
im = Image.new('RGBA', (2732, 2732), (0x1f, 0x3a, 0x2d, 255))
im.alpha_composite(lg, ((2732 - lg.width) // 2, (2732 - lg.height) // 2))
im = im.convert('RGB')
for s in ('', '-1', '-2'):
    im.save(os.path.join(ROT, 'app', 'ios', 'App', 'App', 'Assets.xcassets', 'Splash.imageset', f'splash-2732x2732{s}.png'), optimize=True)
print('klart: startbilden')
