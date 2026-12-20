# -*- coding: utf-8 -*-
"""C3: ikoner. Varje ikon är ett handritat rutnät (fyllnaden, högst 14×14) som får 1 px mörk kontur.
Teckenförklaringen står i cutil.LEG. Kör: python tools/pix/c/icons.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *
from PIL import ImageDraw

I = {}   # namn -> (rader, konturfärg)


def ic(name, rows, oc='ink'):
    rows = rows.split()
    I[name] = (rows, oc)


ic('sun', '''
......oo......
.o....oo....o.
..o........o..
.....yyYY.....
....yyYYYo....
...yyYYYYYo...
oo.yYYYYYYo.oo
oo.YYYYYYoo.oo
...YYYYYooO...
....YYoooO....
.....ooOO.....
..o........o..
.o....oo....o.
......oo......''', 'inkwarm')

ic('shade', '''
.333333333333.
34444444444445
34444466444445
34444666644445
34446666664445
34446666664445
34444666644445
34664466444445
36666444444445
36666644466445
34666444666645
34444444466445
34444444444445
.555555555555.''', 'inkblue')

ic('log', '''
...hhhhhhhh...
.hhhHHHHHHhhh.
hhHHhhhhhhHHhh
hhHhhHiiHhhHhh
hhHHhhhhhhHHhh
ihhhHHHHHHhhhz
iihhhhhhhhhhzz
ccIiiiIiiiIizz
bccIiiIiiiIizz
cdcciiIiiIiizz
iddiiiIiiiIizz
iiIiiiIiidIizz
.iIiiiIidcdiz.
..iiiiiiiiii..''', 'inkwarm')

ic('water', '''
..............
..............
...33333333...
.334444444433.
34411444444443
3444444cc44443
344444cdcc1143
34114444dc4443
34444444444453
.354411444553.
...55555555...
..............
..............
..............''', 'inkblue')

ic('no_same', '''
..............
.YYY..PP..YYY.
YYiYY.PP.YYiYY
YiIiY.PP.YiIiY
YYiYY.PP.YYiYY
.YYY..PP..YYY.
..d...PP...d..
.cd...PP...dc.
ccd...PP...dcc
.cd...PP...dc.
..d...PP...d..
..d...PP...d..
..............
..............''')

ic('near', '''
..............
...o......o...
..oo......oo..
.oooooooooooo.
..oo......oo..
...o......o...
..............
bbbbbb..YYYYYY
bccccd..YooooO
bccccd..YooooO
bccccd..YooooO
bccccd..YooooO
bddddd..YOOOOO
..............''')

ic('alone', '''
.CCCCCCCCCCCC.
C............C
C............C
C............C
C............C
C....bbbb....C
C....bccd....C
C....bccd....C
C....bddd....C
C............C
C............C
C............C
C............C
.CCCCCCCCCCCC.''')

STAR = '''
......yY......
......yY......
.....yYYo.....
.....yYYo.....
yyyyyYYYYooooo
.yYYYYYYYYYYo.
..yYYYYYYYYo..
...YYYYYYYo...
...YYYYYYYo...
..yYYYooYYYo..
..YYYo..oYYO..
.yYoo....ooYO.
.Yo........oO.
..............'''
ic('star', STAR, 'inkwarm')

ic('drop', '''
......34......
......34......
.....3445.....
.....3445.....
....344445....
...31444455...
...31444455...
..3114444455..
..3144444455..
..3444444455..
..3444444556..
...34444556...
....455566....
..............''', 'inkblue')

ic('can', '''
..............
.bb...........
bbde...bbbb...
.bdde.b....d..
..eddbdddddded
...edddddddd.e
....bdddddde.e
....bdddddde.e
....bddddddee.
....bdddddde..
....bdddddde..
....eeeeeeee..
..............
..............''')

ic('key', '''
.........bb...
........bccd..
..oYYo..cdd...
.oYooYo.d.....
oYo..oYo......
oY....YYYYYYYo
oY....YOOOOOOO
oYo..oOo..O.OO
.oOooOo...O.OO
..oOOo......O.
..............
..............
..............
..............''', 'inkwarm')

ic('lock', '''
.....AAAA.....
...AABBBBBB...
..ABB....BBx..
..AB......Bx..
..AB......Bx..
.yYYYYYYYYYYo.
.yYYYYYYYYYYo.
.yYYYYwwYYYYo.
.YYYYYwwYYYYO.
.YYYYYYwYYYYO.
.YYYYYYwYYYYO.
.YoooooooooOO.
..OOOOOOOOOO..
..............''', 'inkwarm')

ic('gear', '''
.....ABBx.....
..AB.ABBx.Bx..
.ABBBBBBBBBBx.
.BBBBBBBBBBBx.
..BBBx..xBBx..
AABBx....BBBxx
BBBB......BBBx
BBBB......BBBx
xxBBB....BBxxx
..BBBB..BBBx..
.BBBBBBBBBBBx.
.xBBxBBBBxBBx.
..xx.xBBx.xx..
.....xxxx.....''')

ic('close', '''
.tt........tt.
trrr......rrrr
trrrr....rrrrR
.rrrrr..rrrrR.
..rrrrrrrrrR..
...rrrrrrrR...
....rrrrrr....
....rrrrrr....
...rrrrrrrr...
..rrrrRRrrrr..
.rrrrR..rrrrr.
rrrrR....rrrrR
RrrR......rrrR
.RR........RR.''', 'inkwarm')

ic('back', '''
..............
..............
......bb......
.....bcc......
....bccc......
...bccccccccc.
..bccccccccccd
..dcccccccccdd
...dccccddddd.
....dccd......
.....dcd......
......dd......
..............
..............''')

ic('play', '''
..............
...bb.........
...bccb.......
...bccccb.....
...bccccccb...
...bccccccccb.
...bcccccccccd
...bcccccccccd
...bccccccccd.
...bccccccd...
...bccccd.....
...bccd.......
...ddd........
..............''')

ic('pause', '''
..............
..bbbb..bbbb..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..bccd..bccd..
..dddd..dddd..
..............''')

ic('calendar', '''
...B......B...
pppBppppppBppp
PPPPPPPPPPPPPP
PPPPPPPPPPPPPq
CCCCCCCCCCCCCE
CDDDDDDDDDDDDE
CGGDGGDGGDGGDE
CDDDDDDDDDDDDE
CGGDGGDrrDGGDE
CDDDDDDDDDDDDE
CGGDGGDGGDDDDE
CDDDDDDDDDDDDE
EEEEEEEEEEEEEE
..............''')

ic('streak', '''
......O.......
.....OO.......
.....OoO......
....OooO..O...
...OoooOO.OO..
..OOoYYooOoO..
..OoYYYYooOO..
.OOoYeYYeYoOO.
.OoYeccecceoO.
.OoYYeceecYoO.
.OOoYYeYYYoOO.
..OOoYeYYoOO..
...OOooooOO...
.....OOOO.....''', 'inkwarm')

ic('gift', '''
...pp....pp...
..pPPp..pPPp..
...pPPppPPp...
yyyyyypPyyyyyY
YYYYYYpPYYYYYo
oooooopPoooooO
.YYYYYpPYYYYo.
.YYYYYpPYYYYo.
.YYYYYpPYYYYo.
.YYYYYpPYYYYo.
.YYYYYpPYYYYo.
.YoooopPooooO.
.OOOOOPqOOOOO.
..............''', 'inkwarm')

ic('friends', '''
..............
.........III..
...zzz..I999I.
..z888z.99999.
..88888.99999.
..88888..999..
...888..trrrrR
.bcccccdrrrrrR
bcccccccdrrrrR
bcccccccdrrrrR
bcccccccdrrrrR
bcccccccdRRRRR
ddddddddd.....
..............''', 'inkwarm')

ic('share', '''
......bb......
.....bccd.....
....bccccd....
...bbbccddd...
......cd......
......cd......
.CC...cd...CC.
.CD...cd...DE.
.CD........DE.
.CD........DE.
.CD........DE.
.CDDDDDDDDDDE.
.EEEEEEEEEEEE.
..............''')

ic('shop', '''
....HHHHHH....
...H......H...
..H........H..
..H..b.Y...H..
.hH.bcbYoP.Hi.
hhhhhhhhhhhhhi
HHHHHHHHHHHHHi
.HiHHiHHiHHiI.
.HHiHHiHHiHHI.
.HiHHiHHiHHiI.
..HHiHHiHHiI..
..iiiiiiiiII..
..............
..............''', 'inkwarm')

ic('book', '''
ebbbbbbbbbbb..
edccccccccccC.
edccccccccccCE
edcccYYYccccCE
edccYoooYcccCE
edccYoIoYcccCE
edccYoooYcccCE
edcccYYYccccCE
edccccccccccCE
edccccccccccCE
edccccccccccCE
eddddddddddddE
.eCCCCCCCCCCCE
..EEEEEEEEEEE.''')

ic('check', '''
..............
..............
...........bb.
..........bccd
.........bccd.
........bccd..
.bb....bccd...
bccb..bccd....
bcccbbccd.....
.dcccccd......
..dcccd.......
...ddd........
..............
..............''')

ic('cross', '''
..............
..............
..pp......pp..
.pPPp....pPPq.
..pPPp..pPPq..
...pPPppPPq...
....pPPPPq....
....pPPPPq....
...pPPqqPPq...
..pPPq..qPPq..
.pPPq....qPPq.
..qq......qq..
..............
..............''')

ic('music', '''
..............
....3333333333
....4444444444
....44......44
....44......44
....44......44
....44......44
....44......44
..4444....4444
.34444...34444
.44445...44445
..455.....455.
..............
..............''', 'inkblue')

ic('sound', '''
..............
......A.......
.....AB...4...
....ABB....4..
AAAABBB.4...4.
ABBBBBB..4..4.
ABBBBBB..4..4.
ABBBBBB..4..4.
ABBBBBB..4..4.
xxxxBBB.4...4.
....xBB....4..
.....xB...4...
......x.......
..............''')

ic('bell', '''
......oo......
.....yYYo.....
....yYYYYo....
...yYYYYYYo...
...yYYYYYYo...
...YYYYYYYo...
...YYYYYYYo...
..yYYYYYYYYo..
..YYYYYYYYYO..
.yYYYYYYYYYYO.
.ooooooooooOO.
......OO......
.....oOO......
..............''', 'inkwarm')

ic('globe', '''
....344443....
..3344cc4443..
.334ccccc4445.
.34cccc444445.
344ccc4444c445
3444c44444cc45
34444444ccc455
344444cccc4455
3444444ccc4455
.34444444c455.
.354444444555.
..5554444555..
....555555....
..............''', 'inkblue')

ic('restore', '''
.....bbbb.....
...bccccccb...
..ccc....ccc..
.cc........cc.
.cc........cc.
bccccc.....cc.
.cccc......cd.
..cc.......cd.
..........ccd.
..cc.....ccd..
..dcccccccd...
....ddddd.....
..............
..............''')

ic('heart', '''
..............
..ppp....PPP..
.pmpPP..PPPPP.
pmpPPPPPPPPPPq
ppPPPPPPPPPPPq
pPPPPPPPPPPPPq
PPPPPPPPPPPPqq
.PPPPPPPPPPqq.
..PPPPPPPPqq..
...PPPPPPqq...
....PPPPqq....
.....PPqq.....
......qq......
..............''')

ic('clock', '''
....bbbbbb....
..bbCCCCCCdd..
.bCCCCCkCCCCd.
.bCCCCCkCCCCd.
bCCCCCCkCCCCDd
bCCCCCCkCCCCDd
bCCCCCCkkkkCDd
bCCCCCCCCCCCDd
bCCCCCCCCCCDDd
dCCCCCCCCCDDDe
.dCCCCCCDDDDe.
.dDDDDDDDDDDe.
..ddDDDDDDee..
....eeeeee....''')

ic('trophy', '''
..yyyyyyyyyy..
ooyYYYYYYYYooo
o.yYYYYYYYYo.o
o.yYYYYYYYYo.o
.ooYYYYYYYYoo.
...yYYYYYYo...
....YYYYYo....
.....YYoo.....
......Yo......
......Yo......
....yYYYoo....
...IIIIIIII...
...zzzzzzzz...
..............''', 'inkwarm')

ic('pot', '''
...bb...bb....
..bccd.bccd...
...ddcecdd....
......e.......
.tTTTTeTTTTTr.
.TrrrrrrrrrrR.
.RRRRRRRRRRRs.
..TrrrrrrrrR..
..TrrrrrrrrR..
..TrrrrrrrrR..
...TrrrrrrR...
...TrrrrrrR...
...RRRRRRRs...
..............''', 'inkwarm')

ic('arrow_r', '''
..............
...yy.........
...yYYy.......
...yYYYYy.....
...yYYYYYYy...
...yYYYYYYYYy.
...yYYYYYYYYYo
...YYYYYYYYYYo
...YYYYYYYYYo.
...YYYYYYYo...
...YYYYYo.....
...YYYo.......
...ooo........
..............''', 'inkwarm')

ic('info', '''
....444444....
..4444444444..
.44444CC44445.
.44444CC44445.
44444444444455
44444CCC444455
444444CC444455
444444CC444455
444444CC444455
444444CC444555
.4444CCCC4455.
.444444445555.
..4455555555..
....555555....''', 'inkblue')

ic('more', '''
.oo........oo.
oYYo......oYYo
oYmYo....oYmYo
oYmYYooooYYmYo
oYYYYYYYYYYYYo
oYYYYYYYYYYYYo
oYYkkYYYYkkYYo
oYYkkYYYYkkYYo
oYYYYYMMYYYYYo
oCCYYkYYkYYCCo
.oCCYYkkYYCCo.
..ooCCCCCCoo..
....oooooo....
..............''', 'inkwarm')

ic('trowel', '''
...........hH.
..........hHHi
.........hHHi.
........hHHi..
.......xHHi...
......xx......
...AABBx......
..ABBBBx......
.ABBBBBx......
.ABBBBx.......
ABBBBx........
ABBBx.........
ABxx..........
xx............''', 'inkwarm')

# märkpinnen: samma trästicka som standardpinnen på rabatten (board/mark_x), inget kryss sedan 1.2.7
ic('marker', '''
......h.......
.....hhH......
.....hHi..bc..
.....iiI.bcd..
.....hHibcd...
.....hHid.....
.....hHi......
.....hHi......
.....HHi......
.....hHi......
.....hHi......
...iihHiII....
..iIIIIIIIz...
...zzzzzzz....''', 'inkwarm')

ic('undo', '''
..............
....22........
...233........
..23333333....
.2333333333...
..4333444433..
...433....433.
....44.....33.
...........33.
..........334.
....33333334..
....4444444...
..............
..............''', 'inkblue')

ic('home', '''
......dd......
.....d22d.....
....d2112d....
...d221122d...
..d22212222d..
.d2222122222d.
dddddddddddddd
e122e1221e122e
e222e2222e222e
e222e2222e222e
e222e2222e222e
e222e2222e222e
NNNNNNNNNNNNNN
..............''')

ic('crown', '''
..............
..............
yo....yY....oO
yYo..yYYo..oYO
yYYooYYYYooYYO
yYYYYYYYYYYYYO
yYYpYYY4YYYpYO
yYYYYYYYYYYYYO
oOOOOOOOOOOOOO
.yyyyyyyyyyyy.
.oooooooooooO.
..............
..............
..............''', 'inkwarm')

ic('snow', '''
......22......
......22......
.22...22...22.
.222..22..222.
...22.22.22...
....222222....
2222221122222 2
22222211222222
....222222....
...22.22.22...
.222..22..222.
.22...22...22.
......22......
......22......'''.replace('2 2', '22'), 'inkblue')

ic('mail', '''
..............
..............
CCCCCCCCCCCCCC
CGDDDDDDDDDDGE
CDGDDDDDDDDGDE
CDDGDDDDDDGDDE
CDDDGDDDDGDDDE
CDDDDGPPGDDDDE
CDDDDDPPDDDDDE
CDDDDDDDDDDDDE
CDDDDDDDDDDDDE
EEEEEEEEEEEEEE
..............
..............''')

ic('plus', '''
.....bbbb.....
.....bccd.....
.....bccd.....
.....bccd.....
.....bccd.....
bbbbbbccbbbbbd
bccccccccccccd
bccccccccccccd
bddddbccdddddd
.....bccd.....
.....bccd.....
.....bccd.....
.....bccd.....
.....dddd.....''')

# ---- 1.2: herbariet, diplom, märkpinnar, katten, nya växterna, vinterfesten, topplistor
ic('album', '''
..............
.iHHHHHHHHHHi.
.IhCCCCCCCCDI.
.IhCCMmCCCCDI.
.IhCMvMmCCCDI.
.IhCCMmYCCCDI.
.IhCCCdCCCCDI.
.IhCCbdCCCCDI.
.IhCCCdcCCCDI.
.IhCCCdCCCCDI.
.IhCDDDDDDDDI.
.IhEEEEEEEEEI.
.zIIIIIIIIIIz.
..............''', 'inkwarm')

ic('medal', '''
..PP......44..
..PPp....445..
...PPp..445...
....PPp445....
.....oooo.....
...ooyYYYoo...
..oyYYYYYYOo..
..oYYyYYYYOo..
.oYYyYYYYYYOo.
.oYYYYYYYYOOo.
..oYYYYYYOOo..
..oOYYYYOOOo..
...ooOOOOoo...
.....oooo.....''', 'inkwarm')

ic('pin', '''
......PP......
.....pPPq.....
....pPPPPq....
....pPPPPq....
.....PPPq.....
......hH......
......hH......
......hH......
......hH......
......hH......
......hH......
......hI......
......iI......
.......I......''', 'inkwarm')

ic('cat', '''
.QQ........QQ.
QggQ......QggQ
QgmgQ....QgmgQ
QgmggQQQQggmgQ
QggggggggggggQ
QgNNggggggNNgQ
QgbbkgggbbkggQ
QgbbkgggbbkggQ
QggggmMmgggggQ
QCCggkggkggCCQ
.QCCggkkggCCQ.
..QQCCCCCCQQ..
....QQQQQQ....
..............''', '#4b4640')

ic('stone', '''
..............
..............
....gggNN.....
...ggggNNNQ...
..ggCgNNNNQQ..
.ggggNNNNNQQQ.
.gggNNNNQNQQU.
gggNNNNNNQQQUU
ggNNNQNNNQQUUU
gNNNNNNNQQQUUU
.NNNQQQQQQUUU.
..QQQUUUUUUU..
..............
..............''', '#4b4640')

ic('pumpkin_i', '''
......ee......
.....de.......
..b..dd.......
...oooOooo....
.oYYoOOoYOoo..
oYyYoOYoYYOuo.
oYYYoOYoYYOuo.
oYYYoOYoYYOuu.
oYYYoOYoYYOuu.
oOYYoOYoYOOuu.
.oOYoOOoOOuu..
..ooOuuOuuu...
..............
..............''', 'inkwarm')

ic('ivy_i', '''
..............
......bb......
.bb..bccd..dd.
bccdbcccdbccd.
bcccccacccccdd
.bcccacaccccd.
bcccccacccccdd
bccccdacdcccde
.bdddcacdddde.
....bcccd.....
.....cdd......
......e.......
.....ee.......
....ee........''')

ic('event', '''
......22......
.2....22....2.
..2.2.22.2.2..
...2.2222.2...
..2.2mMMm2.2..
...2mMvvMm2...
2222MvYYvM2222
2222MvYYvM2222
...2mMvvMm2...
..2.2mMMm2.2..
...2.2222.2...
..2.2.22.2.2..
.2....22....2.
......22......''', 'inkblue')

ic('gc', '''
..yyyyyyyyyy..
ooyYYYYYYYYooo
o.yYYYCCYYYo.o
o.yYCCCCCCYo.o
.ooYYCCCCYYoo.
...yYCYYCYo...
....YYYYYo....
.....YYoo.....
......Yo......
......Yo......
....yYYYoo....
...4444444 4...
...55555555...
..............'''.replace('4 4', '44'), 'inkwarm')

ic('diag', '''
PP..........PP
.PP........PP.
..PP......PP..
...P......P...
.....bbbb.....
.....bccd.....
.....bccd.....
.....bccd.....
.....bddd.....
...P......P...
..PP......PP..
.PP........PP.
PP..........PP
..............''')

# ---- små 10×10 (fyllnad 8×8)
S = {}


def sc(name, rows, oc='ink'):
    S[name] = (rows.split(), oc)


sc('s_sun', '''
..yYYo..
.yYYYYo.
yYYYYYYo
YYYYYYYo
YYYYYYoo
YYYYYooO
.YYooOO.
..ooOO..''', 'inkwarm')
sc('s_shade', '''
33333333
34446445
34466645
34466645
36446445
36644445
34444445
55555555''', 'inkblue')
sc('s_log', '''
.hhhhhh.
hHHhhHHh
hHhiihHh
hhHHHHhz
ciIiiIiz
cdIiiIiz
iiIiiIiz
.iiiiii.''', 'inkwarm')
sc('s_water', '''
........
.333333.
34114443
34444113
31144443
34444453
.555555.
........''', 'inkblue')
sc('s_star', '''
...yY...
...YY...
yYYYYYoo
.YYYYYo.
..YYYo..
.yYooYo.
.Yo..oO.
........''', 'inkwarm')
sc('s_drop', '''
...3....
...34...
..3445..
..3445..
.314445.
.344455.
.344455.
..4555..''', 'inkblue')
sc('s_lock', '''
..AAAA..
.AB..Bx.
.A....x.
yYYYYYYo
YYYwwYYo
YYYwwYYo
YYYYYYYo
oooooooO''', 'inkwarm')
sc('s_check', '''
........
......bc
.....bcd
....bcd.
bc.bcd..
bcccd...
.dcd....
........''')
sc('s_clock', '''
..bbbb..
.bCCCCd.
bCCkCCCd
bCCkCCCd
bCCkkCDd
bCCCCDDd
.dCDDDe.
..ddee..''')
sc('s_streak', '''
...O....
..OO....
..OoO.O.
.OoYoOO.
.OYYYoO.
OoYeYYoO
OoYYeYoO
.OooooO.''', 'inkwarm')

sc('s_stone', '''
........
..ggNN..
.ggNNNQ.
gCgNNNQQ
ggNNQNQU
gNNNNQUU
.NQQQUU.
........''', '#4b4640')

def render(rows, oc, size=16, off=1):
    im = new(size, size)
    hh = len(rows); w = max(len(r) for r in rows)
    if w > size - 2 or hh > size - 2:
        raise ValueError('för stort rutnät %dx%d' % (w, hh))
    g(im, off, off, rows)
    return outline(im, oc)


def big_star(empty=False):
    """24×24: stjärnan för resultatskärmen."""
    import math
    sc_ = 8
    m = Image.new('L', (22 * sc_, 22 * sc_), 0)
    pts = []
    cx, cy, R, r = 11 * sc_, 11.6 * sc_, 11.3 * sc_, 5.0 * sc_
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rad = R if k % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    m = m.resize((22, 22), Image.BOX)
    mask = {(x + 1, y + 1) for x in range(22) for y in range(22) if m.getpixel((x, y)) >= 118}
    im = new(24, 24)
    if empty:
        base, hi, hi2, sh, sh2, oc = 'c4', 'c3', 'c2', 'c5', 'c5', '#6b654f'
    else:
        base, hi, hi2, sh, sh2, oc = 'y2', 'y1', 'c1', 'y3', 'y4', 'inkwarm'
    paint(im, mask, base)
    # skugga nere till höger: allt under en sned linje
    for (x, y) in mask:
        if (x - 12) * 0.55 + (y - 12) > 3.2:
            px(im, x, y, sh)
    paint(im, (edge(mask, 'b') | edge(mask, 'r')) - edge(mask, 't') - edge(mask, 'l'), sh2)
    paint(im, (edge(mask, 't') | edge(mask, 'l')) - edge(mask, 'b') - edge(mask, 'r'), hi)
    if not empty:
        for (x, y) in ((10, 7), (10, 8), (9, 9), (8, 10), (9, 10)):
            if (x, y) in mask:
                px(im, x, y, hi2)
    else:
        inner = erode(mask, 2)
        paint(im, inner, 'c3')
    return outline(im, oc)


def build():
    out = []; man = {}

    def add(name, im):
        save(im, 'icons/%s.png' % name)
        man[name] = {'file': 'icons/%s.png' % name, 'w': im.width, 'h': im.height}
        out.append((name, im))

    order = ['sun', 'shade', 'log', 'water', 'no_same', 'near', 'alone', 'star', 'star_empty', 'star_big',
             'star_big_empty', 'drop', 'can', 'key', 'lock', 'gear', 'close', 'back', 'play', 'pause', 'calendar',
             'streak', 'gift', 'friends', 'share', 'shop', 'book', 'check', 'cross', 'music', 'sound', 'bell',
             'globe', 'restore', 'heart', 'clock', 'trophy', 'pot', 'arrow_l', 'arrow_r', 'info', 'more', 'trowel',
             'marker', 'undo', 'home', 'crown', 'snow', 'mail', 'plus',
             'album', 'medal', 'pin', 'cat', 'stone', 'pumpkin_i', 'ivy_i', 'event', 'gc', 'diag']
    for name in order:
        if name == 'star_empty':
            im = render(I['star'][0], '#6b654f')
            im = recolor(im, {'y1': 'c2', 'y2': 'c3', 'y3': 'c4', 'y4': 'c5'})
        elif name == 'star_big':
            im = big_star()
        elif name == 'star_big_empty':
            im = big_star(True)
        elif name == 'arrow_l':
            im = render(*I['arrow_r']).transpose(Image.FLIP_LEFT_RIGHT)
        else:
            im = render(*I[name])
        if name == 's_sun':
            pass
        add(name, im)
    for name in ['s_sun', 's_shade', 's_log', 's_water', 's_star', 's_drop', 's_lock', 's_check', 's_clock', 's_streak', 's_stone']:
        im = render(S[name][0], S[name][1], 10, 1)
        if name == 's_sun':
            pass
        add(name, im)
    return out, man


def previews(out):
    sheet('c_ikoner', [im for _, im in out], scale=4, cols=10, bgs=('#f4f1de', '#1f3a2d', '#b98d62'))


if __name__ == '__main__':
    o, m = build()
    previews(o)
    print(len(o), 'ikoner')
