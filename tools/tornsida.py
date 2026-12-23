# -*- coding: utf-8 -*-
"""Före/efter-sidan i tornet: python tools/tornsida.py "<status, t.ex. ute som 1.3.0>" """
import glob, html, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
IN = os.path.join(ROT, 'tools', 'out', 'omritning')
UT = 'D:/GamesProjects/kontrolltorn/app/rapporter/greenhouse-grid-logic-omritning'
status = sys.argv[1] if len(sys.argv) > 1 else 'på grenen omritning'
os.makedirs(UT + '/b', exist_ok=True)
GR = [('start', 'Startskärmen', ['start', 'start-vinter']),
      ('spel', 'Rabatterna', ['bana1-guide', 'pussel-orangeriet', 'pussel-dammen', 'pussel-sten', 'pussel-orkide', 'pussel-kaktus', 'pussel-tulpan', 'pussel-vinter', 'pussel-pumpa', 'pussel-labyrint', 'pussel-tak', 'pussel-pinnar', 'pussel-fel', 'blomning', 'vinst']),
      ('hus', 'Växthuset', ['hus-borjan', 'hus-orangeriet', 'hus-dammen', 'hus-orkide', 'hus-kaktus']),
      ('karta', 'Rum och banor', ['karta', 'karta-damm', 'karta-last']),
      ('regler', 'Regelboken', ['regel-S', 'regel-F', 'regel-M']),
      ('menyer', 'Menyerna', ['meny-butik', 'meny-butik-tradgard', 'meny-startpaket', 'meny-gava', 'meny-tips', 'meny-vecka', 'meny-handelse', 'meny-installningar', 'meny-sprak', 'meny-fler', 'meny-vanner', 'meny-herbarium', 'meny-pinnar', 'meny-notis', 'meny-snabb', 'meny-paus'])]
alla = {os.path.basename(f)[:-9] for f in glob.glob(IN + '/*-fore.png')}
glomda = alla - {n for g in GR for n in g[2]}
assert not glomda, glomda
EXTRA = [('ikon', 'Appikonen', 'assets/logo/icon_1024.png'), ('splash', 'Appens startbild', 'app/ios/App/App/Assets.xcassets/Splash.imageset/splash-2732x2732.png'),
         ('butik1', 'App Store-bild 1', 'app/store/skarmbilder/sv/iphone69-1.png'), ('butik5', 'App Store-bild 5', 'app/store/skarmbilder/sv/iphone69-5.png'), ('gc', 'Game Center-märkena', 'app/gamecenter/bilder/_oversikt.png')]
FORE = os.path.join(ROT, '..', 'gh-fore')
jobb = [(f'{IN}/{n}-{s}.png', f'{UT}/b/{n}-{s}.jpg') for n in alla for s in ('fore', 'efter')]
for n, _, f in EXTRA:
    jobb += [(os.path.join(FORE, f), f'{UT}/b/x-{n}-fore.jpg'), (os.path.join(ROT, f), f'{UT}/b/x-{n}-efter.jpg')]
def gor(j):
    if not os.path.exists(j[0]):
        assert os.path.exists(j[1]), j[0]; return      # före-worktreen kan vara borttagen: behåll bilden på sidan
    im = Image.open(j[0]).convert('RGB')
    if im.width > 1200: im = im.resize((800, im.height * 800 // im.width), Image.LANCZOS)
    im.save(j[1], quality=88, optimize=True)
with ThreadPoolExecutor(8) as p: list(p.map(gor, jobb))
par = lambda b, t: f'<div class="par"><figure><img loading="lazy" src="b/{b}-fore.jpg" alt="Före"><figcaption>Före</figcaption></figure><figure><img loading="lazy" src="b/{b}-efter.jpg" alt="Efter"><figcaption class="e">Efter</figcaption></figure><p class="bas">{html.escape(t)}</p></div>'
sek = ''.join(f'<section id="{i}"><h2>{t} <span>{len(n)} vyer</span></h2><div class="rad">' + ''.join(par(x, x) for x in n) + '</div></section>' for i, t, n in GR)
sek += '<section id="butik"><h2>Ikon och App Store <span>följer med appversionen</span></h2><div class="rad">' + ''.join(par('x-' + n, t) for n, t, _ in EXTRA) + '</div></section>'
nav = ' '.join(f'<a href="#{i}">{t}</a>' for i, t, _ in GR) + ' <a href="#butik">Ikon och App Store</a>'
CSS = '''body{margin:0;background:#1f3a2d;color:#fff8ec;font:16px/1.5 system-ui,sans-serif}header{background:#7a4e32;padding:18px 20px;border-bottom:3px solid #f5b83d}
h1{margin:0 0 4px;font-size:22px}header p{margin:0 0 4px;color:#f6e6c8}nav{position:sticky;top:0;background:#1f3a2df2;padding:10px 12px;overflow-x:auto;white-space:nowrap;z-index:2;border-bottom:1px solid #3f6b4f}
nav a{color:#fbd95b;text-decoration:none;margin-right:14px;font-size:15px}main{max-width:1500px;margin:0 auto;padding:12px}h2{font-size:19px;border-bottom:2px solid #3f6b4f;padding-bottom:4px}h2 span{font-size:13px;color:#b9d2bd;font-weight:normal}
section{scroll-margin-top:50px;margin-bottom:28px}.rad{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,440px),1fr));gap:12px}.par{display:grid;grid-template-columns:1fr 1fr;gap:8px;background:#294d3b;padding:8px;border-radius:8px;align-content:start}
figure{margin:0}img{width:100%;height:auto;border-radius:4px;display:block}figcaption{font-size:13px;color:#b9d2bd}figcaption.e{color:#a9e06a;font-weight:600}.bas{grid-column:1/-1;margin:0;font-size:12px;color:#b9d2bd}'''
open(UT + '/index.html', 'w', encoding='utf8').write(f'''<!doctype html><html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Plant Logic – omritningen, före och efter</title><style>{CSS}</style></head><body>
<header><h1>Plant Logic – all grafik omritad</h1><p>{len(alla)} vyer, före till vänster och efter till höger. Samma stil som förut, med varmare färger, mjukare konturer och tydligare sol och skugga.</p><p><b>{html.escape(status)}</b></p></header><nav>{nav}</nav><main>{sek}</main></body></html>''')
print('klart', len(alla), 'vyer')
