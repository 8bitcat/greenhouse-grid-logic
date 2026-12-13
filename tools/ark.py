# kontaktark: python tools/ark.py ut.png bild1 bild2 ...  (varje bild förminskas till 402 px bredd)
import sys
from PIL import Image
out, names = sys.argv[1], sys.argv[2:]
ims = [Image.open(f'shots/{n}.png').convert('RGB') for n in names]
w = 402; ims = [i.resize((w, round(i.height * w / i.width)), Image.NEAREST) for i in ims]
sheet = Image.new('RGB', (w * len(ims) + 6 * (len(ims) - 1), max(i.height for i in ims)), (30, 30, 30))
for k, i in enumerate(ims): sheet.paste(i, (k * (w + 6), 0))
sheet.save(out)
