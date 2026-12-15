# Miniatyrerna för de fem nya rummen (1.1): python tools/pix/nya_rum.py
# Varje bild utgår från ett av de fyra tecknade rummens miniatyr (ramen rörs inte), får eget ljus (färgton, mättnad,
# ljushet) och rummets växter uppställda på golvet. Skriver assets/rooms/thumb_<id>.png och lägger dem i manifest-a.
import colorsys, json, os
from PIL import Image
ROT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
RUM = {
    #  id        förlaga      ton    mättnad ljus   växter
    'meadow':  ('orangery', 0.00, 1.10, 1.04, ['tulip', 'sunflower', 'tulip', 'fern', 'tulip']),
    'nursery': ('pond',     0.06, 1.15, 1.00, ['sunflower', 'fern', 'mushroom', 'lily', 'tulip']),
    'winter':  ('orchid',   0.52, 0.55, 1.10, ['fern', 'orchid', 'cactus', 'mushroom', 'lily', 'tulip']),
    'palm':    ('cactus',   0.12, 0.85, 1.00, ['sunflower', 'fern', 'lily', 'orchid', 'cactus', 'tulip']),
    'rooftop': ('cactus',   0.93, 1.05, 0.90, ['sunflower', 'fern', 'mushroom', 'lily', 'orchid', 'cactus', 'tulip']),
}
# 1.2: tre rum till (python tools/pix/nya_rum.py 12 gör bara dem, så att de fem första inte rörs). 'stone' = en sten.
RUM12 = {
    'rockery': ('pond',     0.97, 0.50, 0.98, ['stone', 'ivy', 'fern', 'stone', 'ivy']),
    'patch':   ('cactus',   0.99, 1.20, 1.02, ['pumpkin', 'sunflower', 'pumpkin', 'tulip', 'pumpkin']),
    'maze':    ('orangery', 0.88, 1.35, 0.80, ['ivy', 'pumpkin', 'orchid', 'ivy', 'mushroom', 'pumpkin', 'ivy']),
}
import sys
if '12' in sys.argv[1:]:
    RUM = RUM12
RAM = 3   # ramens bredd i pixlar
for rid, (bas, ton, matt, ljus, vaxter) in RUM.items():
    im = Image.open(os.path.join(ROT, 'rooms', f'thumb_{bas}.png')).convert('RGBA')
    px = im.load()
    for y in range(RAM, im.height - RAM):
        for x in range(RAM, im.width - RAM):
            r, g, b, a = px[x, y]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hsv_to_rgb((h + ton) % 1, min(1, s * matt), min(1, v * ljus))
            px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    # växterna på golvet, jämnt fördelade (de bakre ritas först)
    inner = im.width - 2 * RAM - 16
    steg = inner / max(1, len(vaxter) - 1)
    ordning = sorted(range(len(vaxter)), key=lambda i: i % 2)
    for i in ordning:
        if vaxter[i] == 'stone':
            st = Image.open(os.path.join(ROT, 'board', 'stone.png')).convert('RGBA'); st = st.crop(st.getbbox())
            ik = Image.new('RGBA', (16, 16)); ik.alpha_composite(st.crop((0, 0, min(16, st.width), min(16, st.height))), (0, max(0, 16 - st.height)))
        else:
            ik = Image.open(os.path.join(ROT, 'plants', f'icon_{vaxter[i]}.png')).convert('RGBA')
        im.alpha_composite(ik, (RAM + round(i * steg), im.height - RAM - 17 - (2 if i % 2 == 0 else 0)))
    im.save(os.path.join(ROT, 'rooms', f'thumb_{rid}.png'))
mf = os.path.join(ROT, 'manifest-a.json')
m = json.load(open(mf, encoding='utf-8'))
for rid in RUM:
    m['sprites'][f'thumb_{rid}'] = {'file': f'rooms/thumb_{rid}.png', 'w': 72, 'h': 44}
json.dump(m, open(mf, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print('klart:', ', '.join(RUM))
