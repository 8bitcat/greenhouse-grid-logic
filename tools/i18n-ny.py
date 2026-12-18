# Lägger till nya texter i en språkfil: python tools/i18n-ny.py <en|de|fr|…> "Svensk nyckel=Översättning" …
# (en → js/i18n-en.js, övriga → js/i18n/<id>.js). En nyckel som redan finns hoppas över.
import io, sys, re
lang, pairs = sys.argv[1], [a.split('=', 1) for a in sys.argv[2:]]
p = 'js/i18n-en.js' if lang == 'en' else f'js/i18n/{lang}.js'
s = io.open(p, encoding='utf8').read()
q = lambda v: "'" + v.replace('\\', '\\\\').replace("'", "\\'") + "'"
add = ''.join(f"  {'' if lang == 'en' else '  '}{q(k)}: {q(v)},\n" for k, v in pairs if f"{q(k)}:" not in s)
if lang == 'en':
    i = s.rindex('};')
else:
    m = re.search(r"\n  \},\n  namn:", s); i = m.start() + 1
s = s[:i] + add + s[i:]
io.open(p, 'w', encoding='utf8', newline='').write(s)
print(lang, add.count('\n'), 'nya')
