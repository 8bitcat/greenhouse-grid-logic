# kontaktark: python tools/omark.py ut.png fore|efter|bada bredd namn...   (bada = före bredvid efter)
import sys
from PIL import Image
ut, steg, br, namn = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
ims=[]
for n in namn:
    for s in (['fore','efter'] if steg=='bada' else [steg]):
        i=Image.open(f'tools/out/omritning/{n}-{s}.png').convert('RGB'); ims.append(i.resize((br, round(i.height*br/i.width)), Image.LANCZOS))
a=Image.new('RGB',((br+6)*len(ims),max(i.height for i in ims)),(30,30,30))
for k,i in enumerate(ims): a.paste(i,(k*(br+6),0))
a.save(ut)
