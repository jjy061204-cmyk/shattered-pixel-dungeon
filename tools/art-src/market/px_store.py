# 편의점 음식·생활용품·햄버거 세트 (food_px.py)
from food_px import *
from px_stall import ball, blank, stick, CH, STK
import px_shop
# ── 도시락·밥
def tri(c1, c2, c3):
    return dict(grid='''
......WW......
.....W12w.....
.....w12w.....
....WwaaWw....
....waaaaw....
...WwaaaaWw...
...waaffaaw...
..Wwaffaaaww..
..33333333333.
.WwfaaaaaaaWv.
.waaaaaaaaaaw.
WwaaaaaaaassWv
wwwwwwwwwwwwwv'''.replace('33333333333', '3333444333'), pal={'1': c1, '2': c2, '3': c3, '4': '#fff4e0'})
for n, q in (('TRIANGLE_KIMBAP', ('#ff9848', '#e06820', '#ec7c2c')), ('TUNA_TRIANGLE', ('#78b4f0', '#2c6cc4', '#3c7cd4')), ('BIBIM_TRIANGLE', ('#ff8878', '#c42c30', '#dc3c38'))):
    t = tri(*q); g(n, t['grid'], **t['pal'])
GB = '''
.faaaa.
fawwwas
awWowwa
awylqwa
awwRwva
sawwvas
.ssaas.'''
g('GIMBAP', over(over(over(blank(14, 13), GB, 4, 0), GB, 0, 5), GB, 7, 6), q='#ec94a0', y='#ffcc34', o='#f0802c')
def box(c, d, inner):
    """칸이 나뉜 도시락: c 테두리(밝음·바탕·그늘)"""
    G = rows('''
.111111111112.
12222222222223
12..........23
12..........23
12..........23
12..........23
12..........23
12..........23
12..........23
12222222222233
.333333333333.''')
    return over(G, inner, 2, 2), {'1': c[0], '2': c[1], '3': c[2]}
G, p = box(('#7ca4ec', '#3c64b4', '#24407c'), 0, '''
WWWwwhhghh
WWWwwhghhi
WWRwwhhghi
WWWwwCCCCC
WWWwwYYlLl
WwwwvyYlll
wwwvvYylLl'''); g('DOSIRAK', G, **p, C='#24407c')
G, p = box(('#74707c', '#4a4650', '#2c2834'), 0, '''
WWWwFFGGHG
WjWwGFGGHH
WWWwFGGHGH
WwWwCCCCCC
WWwwYYLlLK
WwwvYYlLlK
wwvvyyoLKl'''); g('CUTLET_BOX', G, **p, C='#4a4650')
def cup(name, c, top, lab, **k):
    """컵라면·컵밥: 위로 갈수록 넓은 종이컵"""
    G = rows('''
..........
..........
..........
WwwwwwwwwwwwvW
.122222222233.
.122222222233.
.122222222233.
.122222222233.
..1222222233..
..1222222233..
..wwwwwwwwvv..
...vvvvvvvu...''')
    G = [r.ljust(14, '.') for r in G]; G[3] = 'WwwwwwwwwwwwwV'.replace('V', 'v')
    g(name, over(over(G, top, 0, 0), lab, 4, 4), **{'1': c[0], '2': c[1], '3': c[2]}, **k)
NOOD = '''
...yYyyYyyZ...
..YyZYyyZYyZ..
.yYyyZyYyyZyZ.'''
cup('CUP_RAMEN', ('#ff8878', '#dc3830', '#a42428'), NOOD, '''
.wwww.
wyYyyw
wYyyZw
.wwww.''', y='#ffd860', Y='#fff0a8', Z='#d8a030')
cup('JJAJANG_CUP', ('#74707c', '#46424c', '#2a2630'), '''
...hihhihhi...
..hihlhihhih..
.ihhihhihlhii.''', '''
.yyyy.
yjjhjy
yjhjjy
.yyyy.''', h='#6c4228', i='#40261a', y='#ecc060')
cup('UDON_CUP', ('#fff0b8', '#ecc458', '#bc9030'), '''
...WwWWlWWw...
..WwABBwwWwv..
.WwWBBCWwqWwv.''', '''
.wwww.
wwqqww
wqwwqw
.wqqw.''', A='#f4c878', B='#dc9c48', C='#b87434')
cup('FIRE_NOODLES', ('#74707c', '#3c3640', '#242028'), '''
...RoRRoRRr...
..oRRrRoRRro..
.RRoRRrRRwRrr.''', '''
...R..
..RoR.
.RoyoR
..RyR.''', R='#e83c28', r='#a82418', o='#ff8c3c')
cup('RICE_NOODLE_CUP', ('#b8e8a0', '#64b050', '#3c7c34'), '''
...WwWlWWw....
..WlWwWWwLWv..
.WwqWWwlWwWwv.''', '''
.wwww.
wWwWwW
wwWwWw
.vvvv.''', q='#d89080')
cup('CUP_TTEOKBOKKI', ('#ff9c8c', '#e84838', '#b02c28'), '''
...SRrSRRr....
..SRRrRSRrRr..
.SRrSRRrwRRrT.''', '''
.wwww.
wSRRrw
wrSRRw
.wwww.''', S='#ff9068', R='#e84428', r='#b03020')
cup('PORK_CUP_RICE', ('#f4b078', '#c46434', '#8c4020'), '''
...hRhwhhl....
..hRhhRhwhRi..
.WwhhRhihRhwv.''', '''
.wwww.
wWwWww
wwWwWw
.vvvv.''', h='#a84c28', i='#6c2c18', R='#d8683c')
cup('FISHCAKE_CUP', ('#a4c8f4', '#4c84d0', '#30589c'), '''
...AB.ABB.AB..
..ABBCABBCBBC.
.wBBCBBCBBBCwv''', '''
......
.wwww.
wwwjww
.wwww.''', A='#f4d498', B='#dcac60', C='#b07c38')
g('CANNED_HAM', '''
..MWWWWWMMMm..
.MmmmmmmmmmmMn
.MWMMMMMMMMMmn
.dyyyyyyyyyyye
.dyyqqqqqyyyye
.dyqpqqqqqyyye
.dyqqqqqQqyyye
.dyyQQQQQyyyye
.ddddddddddddd
.nmmMMMMmmmmnn
..nnnnnnnnnn..'''.replace('.dddddddddddddd', '.ddddddddddddd'), d='#3c64b4', e='#24407c', y='#ffcc34')
# ── 빵·샌드위치
def sand(fill):
    return '''
......A.......
.....ABA......
....ABBBA.....
...ABBBBBA....
..ABBBBBBBA...
.ABBBBBBBBBA..
CCCCCCCCCCCCC.''' + fill + '''
DBBBBBBBBBBBBD
.CCCCCCCCCCCC.'''
g('EGG_SANDWICH', sand('''
YYyYYyYYYyYYyZ
yYWYyYYWyYYyYZ
YyYYyYyYYyWYyZ'''), A='#d8a860', B='#fcecc8', C='#e4c890', D='#d8a860', Y='#fff0a0', y='#fcd850', Z='#d0a030')
g('HAM_SANDWICH', sand('''
LlLLlLLlLLlLlK
qqpqqqqpqqqqqQ
yyyyyyyyyyyyyZ'''), A='#d8a860', B='#fcecc8', C='#e4c890', D='#d8a860')
g('STORE_BURGER', '''
...ABBBBBBC...
..AAwBBwBBBC..
.ABBBBwBBwBCC.
.BBBBBBBBBBCD.
.LlLLlLLlLLlK.
.hhyyhhhyyhhi.
wwwwwwwwwwwwwv
wWRRRRRRRRRRrv
wWwwwwwwwwwwvv
wWyyyyyyyyyyZv
.wwwwwwwwwwvv.
..vvvvvvvvvu..''')
g('RED_BEAN_BREAD', '''
....ABBBB.....
..AABBBBBBBC..
.ABBBDDBBBBBC.
ABBBDDDDBBBBC.
ABBBBDDBBwwBCC
BBBBBBBBwRRRwD
BBBBBBBwRTRRRw
BBBBBBBwRRRTRw
.CBBBBBBwRRRw.
..CCCCCCCwww..''', A='#f0b468', B='#cc8038', C='#985420', D='#5c3018', w='#f8dca4', R='#7c3038', T='#54202c')
g('CREAM_BREAD', '''
.....ABBBB....
...AABBBBBBC..
..ABBBBBBBBBC.
.ABWBBBBBBBBBC
.ABBBBBBBBBBCC
ABBBBBBBBBBBCD
BBCBBCBBCBBCCD
WWWWWWWWWWWWWv
.wwWwwwWwwWwv.
.CBBBBBBBBBCD.
..DDDDDDDDDD..''', A='#f8cc88', B='#e09c4c', C='#b46c2c', D='#7c4418', W='#fffaf0')
g('SOBORO_BREAD', '''
....AABAB.....
..ABAABBABBC..
.ABBCBABBCBBC.
ABABBABCBBABBC
AABCBBBAABBCBC
BABBAABBABBBCD
BBCBABBCBABBCD
.BBBBCBBBBCCD.
.CCBBBBBBCCD..
...DDDDDDDD...''', A='#fce0a0', B='#e4ac58', C='#b87830', D='#845020')
g('PIZZA_BREAD', '''
....ABBBBC....
..ABBYYyYBBC..
.ABYyRRyyYyBC.
ABYyyRSRylyyBC
BYlyyyRYyRRyBC
BYyyRRyyyRSrBD
BYyyRSrylyyyBD
.ByYyyryyYyBD.
..CByylyyYBD..
....CCCCCC....'''.replace('....CCCCCC....', '....CDDDDD....'), y='#ffc83c', Y='#ffec94')
g('CASTELLA', '''
...CBBBBBBBB..
..CBBBBBBBBBD.
.CBBWBBBBBBDDC
CBBBBBBBBBDDYC
DDDDDDDDDDYYYC
YYYYYYYYYYyYyD
YyYYYYyYYYyyyD
YYYYyYYYYYyyC.
yYYYYYYyYYyC..
CCCCCCCCCCC...''', Y='#fff0a0', y='#f0d060', B='#c4803c', C='#a4642c', D='#7c4418', W='#e4b070')
# ── 즉석식품
g('HOT_BAR', '''
.........ABB..
.......ABBBBC.
......ABBCBBC.
.....ABBBBBCC.
....ABBCBBBC..
...ABBBBBCC...
..ABBCBBBC....
.ABBBBBCC.....
.BBCBBBC......
.BBBBCC.......
..CBCC........
.%.C..........
%.............''', **STK, A='#f4bc70', B='#d08c40', C='#9c5c24')
g('GRILLED_SAUSAGE', '''
.........SRR..
.......SRyRRr.
......SRyRRRr.
.....SRRyRRrr.
....SRRyRRrr..
...SRyyRRrr...
..SRRyRRrr....
.SRRyRRrr.....
.RRyyRrr......
.RRRRrr.......
..rrrT........
.%.T..........
%.............''', **STK, S='#f89070', R='#d05438', r='#983424', T='#642018')
g('CHEESE_CORNDOG', '''
....FFGG...
...FGGGGH..
..FGRGGRGH.
..FGGRRGGH.
..GRGGGRGH.
..FGRRGGGH.
..GGGGRRGH.
..FRGGGGGH.
..GGRRGGHH.
...GGGGHH..
....HHHI...
.....%%....
.....%%....
.....%%....''', **STK, F='#ffd884', G='#e8a040', H='#b86c1c', I='#7c4410', R='#e03c34')
g('SMOKED_CHICKEN', '''
.MWMMMMMMMMMm.
MWccbbbbbbccMm
Mcc.AABBBB.cMm
McABDBBDBBCcMm
MbABBDBBDBCDMm
MbBDBBDBBCCDMm
MbBBDBBDBCDcMm
Mcb.CCCCDDccMm
McbbbccccccccM
RRRRRRRRRRRRRr
RSwwwRRwwwwRrr
.rrrrrrrrrrrr.'''.replace('Mcb.CC', 'McbbCC').replace('Mcc.AA', 'McccAA').replace('BBBB.c', 'BBBBcc'), A='#f4c890', B='#d89858', C='#b07038', D='#7c4820', c='#b4d4e8', b='#d8ecf8')
g('FRIED_DRUMSTICK', '''
..........ww..
.........wWWw.
.........wwwv.
...FFF..GGwv..
..FGGGFGGHv...
.FGWGGGGGHI...
FGGGGHGGGHI...
FGGHGGGGHHI...
GGGGGGHGGHI...
GHGGHGGGHI....
.GGGGGHHI.....
.HHGHHHI......
...IIII.......''')
g('BAKED_EGGS', '''
.......1222...
......122222..
..122.1222223.
.12222.222223.
1222223222233.
12W22WWWw2333.
22WWYyyWWw3333
WWWYyyyyWWWv33
WWYyyyyyyWwv3.
WwYyyyyZyWwv..
WWwyyyZZWwv...
.wWwwZZwwvv...
..vwwwwvvv....'''.replace('2.222', '22222'), **{'1': '#d8a480', '2': '#a8704c', '3': '#744428'}, y='#f4a83c', Y='#ffd080', Z='#cc7c1c')
BUNW = '''
.....WWWWw....
...WWWWWWwwv..
..WWWwvwwwwwv.
.WWWwwwvwwwwwv
.WWwwwwwwwwwwv
WWWwwwww122www
WWwwwww1222232
WwwwwwwW22232v
wwwwwww1223222
.wwwwwww22232.
.vvwwwwwvvvvu.
...vvvvvvvv...'''
g('STEAMED_BUN', BUNW, W='#ffffff', w='#f4eee0', v='#d0c6b0', **{'1': '#a85058', '2': '#7c3038', '3': '#54202c'})
g('MEAT_BUN', BUNW, W='#ffffff', w='#f4eee0', v='#d0c6b0', **{'1': '#e0a878', '2': '#b4744c', '3': '#5c9c34'})
# ── 봉지 과자
BAG = '''
1.2.2.2.2.3
12222222223
22222222223
11222222233
12222222223
12222222223
12222222223
12222222223
12222222223
12222222233
22222222223
12222222233
2.2.2.2.3.3'''
def bag(name, c, lab, band=None, **k):
    G = rows(BAG)
    if band: G = over(G, ['1' + '4'*9 + '5', '4'*10 + '5'], 0, 2)
    g(name, over(G, lab, 1, 4), **{'1': c[0], '2': c[1], '3': c[2], '4': (band or c)[0], '5': (band or c)[1]}, **k)
RD = ('#ff8878', '#dc3830', '#a42428')
bag('POTATO_CHIPS', RD, '''
.........
...YYy...
..YyyyZ..
.YYyZYYy.
YyyyYyyyZ
.yyZyyyZ.
...ZZZZ..''', band=('#ffd848', '#d8a020'))
bag('SHRIMP_CHIPS', ('#ffc8a0', '#f48c54', '#bc5830'), '''
.........
.pqq.pqq.
pqQqpqQq.
qQ..qQ...
.pqq.pqq.
pqQqpqQq.
qQ..qQ...'''.replace('p', 'W').replace('q', 'S').replace('Q', 'r'), band=('#fff4e0', '#d0c0a0'), S='#ff7058', r='#b83028', W='#ffd0b8')
bag('CONE_CHIPS', ('#fff094', '#fcc830', '#c08c14'), '''
.........
...O.....
..OoP..O.
..ooP.OoP
.OoooPooP
.ooooPooo
.PPPP.PPP''', band=('#78c850', '#3c8c30'), O='#ffa040', o='#e87820', P='#a84c10')
bag('TWIST_CHIPS', ('#c89868', '#8c5c34', '#5c3a20'), '''
......OO.
.OO..OoP.
OoP.OoP..
.oPOoP...
..OoPOo..
.OoP.oPo.
.PP...PP.''', band=('#ffe0a0', '#c89c54'), O='#ffd490', o='#e0a04c', P='#b06c2c')
bag('MIXED_NUTS', ('#8cd098', '#3c9458', '#24643c'), '''
..wwwww..
.wCAABww.
wABBwCCDw
wBBCwDCDw
wwCCBwAww
.wwABBCw.
..wwwww..''', A='#f0c07c', B='#cc8c48', C='#945828', D='#683818')
bag('BEEF_JERKY', ('#74645c', '#4a3c38', '#2c2220'), '''
.........
.SRRRRr..
SRRrRRRr.
.rrrrrr..
..SRRRRr.
.SRRRrRRr
..rrrrrr.''', band=('#ec5840', '#a83424'), S='#d87c5c', R='#b0503c', r='#742c24')
g('CHOCO_STICKS', '''
...hi..hi....
.hihihihihi..
.hihihghihi..
.hihghihihi..
.hihihihghi..
RRhihihihiRRr
RSRRRRRRRRRRr
RSwwwwwwwwRRr
RSwhwhwhwwRRr
RSwhwhwhwwRRr
RSwwwwwwwwRRr
RRRRRRRRRRRRr
.rrrrrrrrrrT.''', g='#a87444', h='#6c4028', i='#442414')
g('CHOCO_PIE', '''
....ghhhhh....
..gghhhhhhhi..
.ghWhhhhhhhhi.
.ghhhhhhhhhii.
hhhhhhhhhhhhii
wWWWWWWWWWWWwv
wwwwwwwwwwwwwv
ghhhhhhhhhhhii
.hhhhhhhhhhii.
..iiiiiiiiij..''', g='#a06c48', h='#6c4028', i='#442414', j='#2c160c', W='#ffffff')
g('CHEWING_GUM', '''
..........mWm.
.........mWMMm
..LLl...mWMMmn
.LlllLlmWMMmn.
.lWWllllMMmn..
LlWlWlllKmn...
lllWWllllK....
.lllllwwKK....
..KllwwlKk....
...KlllKk.....
....KKKk......''', L='#a4ecd4', l='#3cb094', K='#1c7c68', k='#105048')
g('GRAPE_JELLY', '''
.......MM...
.WWMMMMWWMMm
WMMMMMMMMMmn
.VUUUUUUUUt.
.VUwwwwwUUt.
.VUwVUwwwUt.
.VwVUUtVUwt.
.VwUUtVUUwt.
.VUwUtUtwUt.
.VUUwwwwUUt.
..VUUUUUtt..
..tttttttt..''')
# ── 아이스크림
g('ICE_BAR', '''
..11112..
.1122223.
11W222233
1W2222233
1W2222233
112222233
122222233
122222233
122222233
122222333
.3333333.
...AB....
...AB....
...BC....''', **{'1': '#d8f8c8', '2': '#a4dc8c', '3': '#6cac5c'})
g('CHOCO_ICE_BAR', '''
..gghWW..
.ghhhWwwv
gghhhhWwv
gWhhhhhwv
gWhhhhhhi
ghhghhhhi
ghhhhhghi
gghhhhhhi
ghhghhhii
ghhhhhhii
.iiiiiii.
...AB....
...AB....
...BC....''', g='#a87048', h='#6c4028', i='#402214')
g('ICE_SANDWICH', '''
..hhghhhghhh..
.hhhhhhhhhhhi.
hhghhhghhhghhi
hhhhhhhhhhhhii
wWWWWWWWWWWWwv
wWWWWWWWWWWwwv
wwwwwwwwwwwwvv
ppqqpqqqpqqqqQ
hhghhhghhhghhi
hhhhhhhhhhhhii
.iiiiiiiiiiii.''', g='#a87048', h='#7c4a2c', i='#4c2a18')
g('NUT_CONE', '''
...ghAhh...
..gAhhhAhi.
.ghhAhhhhi.
.hAhhhAhhii
ghhhAhhhAhi
hhAhhhAhhii
WwwwwwwwwwV
dbbwbbwbbbe
.dbbwbbwbe.
.dwbbwbbwe.
..dbbwbbe..
..dwbbwbe..
...dbbwe...
....dbe....'''.replace('V', 'v'), g='#a87048', h='#6c4028', i='#402214', A='#f4d090', b='#3c74cc', d='#74a4ec', e='#24488c')
g('TUBE_ICE', '''
.........cc..
........bccd.
.......bccd..
......bWcccd.
.....bWccccd.
....bWwwwccd.
...bWwRRwcd..
..bWccwwccd..
.bWcccccd....
.bccccccd....
.cccccdd.....
.dccdd.......
..dd.........''', b='#c8f0ff', c='#78c4f4', d='#3c88cc')
g('BINGSU_CUP', '''
.....WWw....
....hRhRhl..
..WhRhhRhhw.
.WWwhhRhwWwv
WWWwqqwyyWwv
bcccccccccdd
.bWwwwwwwcd.
.bWwWwwWwcd.
.bRRRRRRRrd.
..bRRRRRrd..
..bWwwwwcd..
...ddddddd..''', h='#743038', R='#a04c50', q='#f4a0b0', y='#a4d470', b='#c4e8fc', c='#88c0ec', d='#4c88c0')
# ── 유제품·음료
g('YOGURT_DRINK', '''
.RR..RR..RR.
.wv..wv..wv.
wWwvwWwvwWwv
wWwvwWwvwWwv
.wv..wv..wv.
RRRRRRRRRRRr
RSwwRRwwRRwr
RRwwRRwwRRwr
RRRRRRRRRRRr
wWwvwWwvwWwv
.vv..vv..vv.'''.replace('RRwr', 'RRrr'), w='#f8d8b0', W='#fff0d8', v='#d4a070')
g('STRING_CHEESE', '''
...W.....
.W.w..Ww.
.w.w.Ww..
.WwWWwwv.
.WwWwwwv.
.WwWwwwv.
YWwWwwwvZ
yYwwwwvyZ
yYyyyyyyZ
yddddddyZ
ydWWWddyZ
yddddddyZ
yYyyyyyyZ
.ZZZZZZz.''', W='#fffbe8', w='#f8e8b8', v='#d8bc7c')
def tonic(name, c, cap, lab, **k):
    g(name, over('''
..45..
..55..
..12..
.1123.
112233
1W2233
1W2233
1W2233
1W2233
1W2233
122233
.3333.''', lab, 0, 5), **{'1': c[0], '2': c[1], '3': c[2], '4': cap[0], '5': cap[1]}, W='#fff0d0', **k)
tonic('VITAMIN_DRINK', ('#ffe080', '#f8ac28', '#c07414'), ('#fff4d8', '#dcc89c'), '''
wwwwwv
woOowv
wOoPwv
woPowv''')
tonic('HANGOVER_TONIC', ('#b4804c', '#7c4c24', '#4c2c14'), ('#ffe080', '#dca428'), '''
lLlllK
lLwllK
lwlwlK
llwllK''')
g('BUTTER', '''
.....YYYYYYy..
....YWYYYYyZ..
...YWYYYYyZZ..
..YYYYYYyZZZ..
.yyyyyyyyZZZ..
.yYYyyyyyZZz..
.yYyyyyyyZz...
.yyyyyyyyz....
wwwwwwwwwwwwwv
.vwwwwwwwwwvv.
...vvvvvvv....''', Y='#fff4b0', y='#fcd860', Z='#dcac34', z='#ac7c18')
# ── 생활용품
g('HAND_WARMER', '''
.WWWWWWWWWWw.
WwwwwwwwwwwwV
WwwwwwRwwwwwv
WwwwwRRwwwwwv
WwwwwRoRwwwwv
WwwwRRoRRwwwv
WwwwRoyoRwwwv
WwwwRoyyRwwwv
WwwwrRyoRwwwv
WwwwwrRRwwwwv
WwwwwwwwwwwwV
.vvvvvvvvvvu.'''.replace('V', 'v'))
g('WET_TISSUE', '''
.....WW.......
....WWWw......
....WwWWw.....
...WWwwWwv....
.bmmwwwwwmmcc.
bWbccccccccccd
bWcccccccccccd
bcccwwwwwccccd
bcccwdwwwccccd
bcccwwwwwccccd
bccccccccccccd
.dddddddddddd.''', c='#7cbcf0', d='#3c80c4')
g('DUST_MASK', '''
.n..........n.
n.nWWWWWWWn..n
n.WWWWWWWwwv.n
n.WwwwwwwwwV.n
nWWWWWWWWwwwvn
.WwwwwwwwwNwv.
.WWWWWWWwNnNv.
.WwwwwwwwwNwv.
.nWWWWWWwwwvn.
n..wwwwwwvv..n
.n..vvvvvv..n.'''.replace('V', 'v'), n='#a4aab0', w='#f0f0ee', v='#c4c8cc', N='#747c84')
BT = '''
..Mm..
yYyyyZ
yYyyyZ
yYyyyZ
jnjjjj
jnjyjj
jnyyjj
jnyyyj
jnjyyj
jnjyjj
jnjjjj
.jjjj.'''
g('BATTERY', over(over(blank(14, 13), BT, 1, 0), BT, 7, 1), j='#3c3a44', n='#74727c')
g('LIGHTER', '''
...y....
..yy....
..yoo...
..oWo...
..ooo.n.
..NMMnNn
.MWMMmnn
.SRRRRRr
.SWRRRRr
.SWRRRRr
.SRRRRRr
.SRRRRRr
.SRRRRRr
.rrrrrrT''')
g('VINYL_UMBRELLA', '''
......n.......
....bbccc.....
..bbWcbccdc...
.bWWcbcccdcc..
.bWcbbcccccdc.
bWWcbcccccccdc
bWcbbccccccccd
b.cc.bcncc.ccd
......n....d..
......n.......
......n.......
......n.n.....
......nnn.....'''.replace('......nnn', '.......nn'), b='#dcf4fc', c='#a4d8f0', d='#64a4cc', W='#ffffff')
g('SCRATCH_TICKET', '''
.YYYYYYYYYYYy.
YyyyyyyyyyyyyZ
YywywyywwywyyZ
llllllllllllKK
lwwwlmmmlmmmlK
lwRwlmMmlmMmlK
lwwwlmmmlmmmlK
lllllllllllYyK
lLLLlLLlllYyyZ
llllllllllyWyZ
.KKKKKKKKKyyyZ
...........ZZ.''')
g('DISPOSABLE_CAMERA', '''
.nMMn.....RR..
yNWWNyyyyyRRy.
yYYYYYYYYYYYyZ
yyyyynnnnyyyyZ
yyyynNNNNnyyyZ
yyynNddcNNnyyZ
yyynNdWddNnyyZ
yyynNdddeNnyyZ
yyyynNNNNnyyyZ
dddddnnnndddde
yyyyyyyyyyyyyZ
.ZZZZZZZZZZZz.''')
# ── 햄버거 세트: 컵 + 감자튀김 + 버거를 쟁반에
def bset(name, burger):
    G = '''
....m.....F..F
...m....F.FFGF
.wwmwwv.FGFGFG
.SRRRRr.FGFGFG
.SRwwRr.RGFGFr
.SRwwRr.RRRRRr
.SRRRRr.RyyyRr'''
    G = over(rows(G) + ['.' * 14] * 7, burger, 1, 5)
    G = over(G, '''
gghhhhhhhhhhhi
.iiiiiiiiiiii.''', 0, 12)
    g(name, G)
bset('SET_HAMBURGER', '''
...ABBBB....
.AAwBBwBBC..
ABBwBBBwBBC.
LlLLlLlLLlK.
RrRRrRRrRRr.
yhhyyhhyyhi.
BBBBBBBBBCC.''')
bset('SET_DOUBLE', '''
...ABBBB....
.AAwBBwBBC..
ABBwBBBwBBC.
hhhhhhhhhhi.
yyhyyyhyyhi.
hyhhyhhhyhi.
BBBBBBBBBCC.''')
bset('SET_SHRIMP', '''
...ABBBB....
.AAwBBwBBC..
ABBwBBBwBBC.
LlLLlLlLLlK.
WWwWWWwWWwv.
FGSGFGSGGGH.
BBBBBBBBBCC.''')
bset('SET_CHICKEN', '''
...ABBBB....
.AAwBBwBBC..
.BBBBBBBBC..
FFGFGGFGGGH.
GGHGGGHGGHH.
.LlLLlLLlK..
.BBBBBBBCC..''')
if __name__ == '__main__': print(len(ICON)); sheet().save('/home/claude/work/px/all.png')
