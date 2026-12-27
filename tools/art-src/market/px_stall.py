# 노점·영화관·과일·사탕·밀키트 (food_px.py)
from food_px import *
import math
def ball(w, h, a='1', b='2', c='3', d='4', hi=True):
    """빛을 왼쪽 위에서 받는 둥근 것: 네 단의 평평한 빛깔"""
    o = []
    for y in range(h):
        r = ''
        for x in range(w):
            nx, ny = (x+.5-w/2)/(w/2), (y+.5-h/2)/(h/2); q = nx*nx+ny*ny
            if q > 1.02: r += '.'; continue
            s = -.52*nx-.66*ny+.54*math.sqrt(max(0, 1-q)); r += a if s > .80 else b if s > .18 else c if s > -.32 else d
        o.append(r)
    if hi and w > 5: o = over(o, 'W', max(1, round(w*.27)), max(1, round(h*.22)))
    return o
def blank(w, h): return ['.' * w for _ in range(h)]
def stick(parts, w=14, h=14, s='#b88c54', gap=(3, -3), at=(2, 7), ends=((0, 13), (13, 0))):
    """꼬치: 왼쪽 아래에서 오른쪽 위로. parts = 조각 격자들"""
    G = blank(w, h); G = over(G, ['%'], *ends[0]); G = over(G, ['%'], ends[0][0]+1, ends[0][1]-1); G = over(G, ['%'], *ends[1]); G = over(G, ['%'], ends[1][0]-1, ends[1][1]+1)
    for i, p in enumerate(parts): G = over(G, p, at[0]+gap[0]*i, at[1]+gap[1]*i)
    return G
STK = {'%': '#c49a60'}
# ── 분식
g('TTEOKBOKKI', '''
....SRR.SRR...
..SRRrSRRrRRr.
.SRRrwwRrSRRrr
.RrSRRrRwwRrST
wwwwwwwwwwwwwv
wWwwwwwwwwwwvv
.wWwwwwwwwwvv.
.lllllllllllK.
..wwwwwwwwvv..
...vvvvvvvu...''', S='#ff8058', R='#e84428', r='#b82c1c', T='#7c1c14')
SL = '''
.jii.
jgwgj
iwhgi
jgwgj
.jjj.'''
g('SUNDAE', over(over(over(over(over(over('''
..............
..............
..............
..............
..............
..............
..............
wwwwwwwwwwwwwv
.WwwwwwwwwwvQ.
..wwwwwwwwvv..
...vvvvvvvu...''', SL, 2, 0), SL, 7, 0), SL, 9, 3), SL, 0, 3), SL, 5, 3), ['..........', 'jjj..jjj.jjj'], 1, 6), g='#c8a090', h='#8c5c54', i='#5c3844', j='#3c2430', w='#ece6d6', Q='#cdc4b0')
g('ODENG', '''
..%...%...%...
.ABA.ABA.ABA..
.ABBCABBCABBC.
..BACBBACBBAC.
.ABBCABBCABBC.
.BACBBACBBACC.
wABBCABBCABBCv
wWyyyyyyyyyywv
.wWwwwwwwwwvv.
.wbbbbbbbbbbv.
.wWwwwwwwwwvv.
..wwwwwwwwvv..
...vvvvvvvu...''', **STK, y='#e8c470', b='#4c84c8')
g('FRIED_DUMPLINGS', '''
.....A.A.AA...
....ABABABBAC.
...ABBBBBBBBBC
..DDDDDBBBBBCC
.ADADADDBBBCCD
ABABABABDCCCD.
ABBBBBBBBD.AA.
BBBBBBBBBBDBBC
BBBBBBBBBCDBCD
.CCCCCCCCDDDD.
wwwwwwwwwwwwwv
.wwwwwwwwwwvv.
...vvvvvvvv...''', A='#fce8b4', B='#ecc070', C='#cc883c', D='#985820')
g('SEAWEED_ROLLS', '''
....sFFGFGGF..
...swsGGGGGGH.
...swwsGHGGHH.
.sFFssIIHIHII.
swsFFGFFGFI...
swwsGGHGGGGH..
.ssGHGGGHGGHI.
wwwwHHHIHIIwwv
.WwwwwwwwwwvQ.
..wwwwwwwwvv..
...vvvvvvvu...''', s='#2c4434', Q='#cdc4b0')
g('SQUID_FRITTERS', '''
...F...FG.....
.F.FG.FGG..FG.
.FGFGHFGH.FGH.
.FGHGHFGHFGGH.
.FGHFGGHHFGH..
..FGFGHGFGGH..
wwFGHGHGFGHwwv
.dwFGHGGFHwdv.
.dwwwwdwwwwdv.
.dwwwwdwwwvdv.
..dwwwdwwwdv..
..dwwwdwwvdv..
..dvvvdvvvdu..''')
g('RABOKKI', '''
.....yyZ......
...SRyYZyRWWw.
.SRyZyyZyWWYyw
.RyZySRryWYyyw
.yZRSRRryZwwvr
llllllllllllll
lLllllllllllKK
.lLllllllllKK.
.wllwllwllwKk.
..llllllllKk..
...KKKKKKkk...''', S='#ff8058', R='#e84428', r='#b82c1c', y='#f8cc5c', Z='#d89830', Y='#ffc028')
g('MINI_GIMBAP', '''
....ffffffff..
...waaaaaaaas.
..wowaaaaaaas.
...wssssssss..
.fffffffffff..
waaaaawaaaaas.
owaaaowlaaaaas
wlaaaawoaaaaas
.sssss.ssssss.
wwwwwwwwwwwwwv
.CBBBBBBBBBCD.
..DDDDDDDDDE..''')
FISH = '''
.....AABB...C.
..AABBCBCB.BBC
.ABBBCBCBCBBCC
ABjBBBCBCBBBC.
BBBBBCBCBCBBCC
.BBBCBCBCB.CCD
..CCBBCBCC..D.
....CCCC......'''
g('BUNGEOPPANG', FISH, A='#f4c878', B='#dc9c48', C='#b06c2c', D='#7c4a20')
g('CUSTARD_FISHBREAD', over([r for r in rows(FISH)] + ['..............'], '''
..............
..............
..............
..............
............YY
............yY
...........YyZ
............yZ
............Z.'''), A='#fcdc94', B='#ecb458', C='#c48438', D='#8c5828', Y='#fff4b4', y='#ffe068', Z='#e0b038')
g('GYERANPPANG', '''
...AAAABBB....
.AABBBBBBBBBC.
ABBWWWWwwwBBCC
ABWWWYYyWwwBCC
ABWWYWyyyWwBCD
BBWWYyyyZWwBCD
BBwWWyyZWwwBCD
BBBwwwwwwvBBCD
.CBBBBBBBBBCD.
..CCCCCCCCDD..''', Y='#ffd860', y='#ffb828', Z='#e08c14')
CUPB = '''
wwwwwwwwwwwv
.wWwwwwwwvv.
.wWwwwwwwvv.
.lllllllllK.
..wwwwwwvv..
..wwwwwwvv..
..vvvvvvvu..'''
g('HOTTEOK', '''
...ABBBBB...
.ABBCBBBBBC.
ABCBBBBBCBBC
ABBBBhhBBBCC
BBBBhGhiBBCD
BBCBBhiBBBCD
CBBBBBBCBCDD''' + CUPB.replace('l', 'o').replace('K', 'P'), A='#f4c878', B='#dc9c48', C='#b87434', D='#845024')
g('SEED_HOTTEOK', '''
...ABBBBB...
.ABBBBBBBBC.
ABBhWhlhWBBC
ABhlhWhhlhCC
BWhhLhWhWhCD
BBhWhhLhhBCD
CBBhhWhBBCDD''' + CUPB, A='#f4c878', B='#dc9c48', C='#b87434', D='#845024', L='#a8c860', l='#7ca03c')
WAL = over(ball(7, 7), '''
.......
..3.2..
.3..3..
..2.3..
.3..23.
..3.3..
.......''')
g('WALNUT_CAKES', over(over(over(blank(14, 13), WAL, 3, 0), WAL, 0, 6), WAL, 7, 6), **{'1': '#ecb468', '2': '#c88440', '3': '#985a2a', '4': '#683a18'}, W='#f8d49c')
def flower(d=13, n=8):
    o = []
    for y in range(d):
        r = ''
        for x in range(d):
            dx, dy = x+.5-d/2, y+.5-d/2; R = math.hypot(dx, dy); a = math.atan2(dy, dx); edge = d/2*(.90+.13*math.cos(n*a))
            if R > edge: r += '.'; continue
            if R < 1.3: r += '1'
            elif R < 2.6: r += '3'
            elif math.cos(n*a) < -.55 and R > 3: r += '3'
            else:
                s = -(dx*.6+dy*.8)/(d/2); r += '1' if s > .45 else '2' if s > -.55 else '4'
        o.append(r)
    return o
g('FLOWER_BREAD', flower(), **{'1': '#f8d490', '2': '#e0a450', '3': '#a8662a', '4': '#c4863c'})
PN = '''
.122..122.
12322222323
22223232223
23222223223
.233..2333.'''
g('PEANUT_BREAD', over(over(blank(14, 13), PN, 2, 0), over(blank(13, 13), PN, 0, 7), 0, 0), **{'1': '#f8d490', '2': '#dca050', '3': '#b4702c'})
# ── 꼬치
CH = lambda a='1', b='2', c='3', d='4': ['.' + a*2 + b + '.', a + a + b*2 + c, a + b*3 + c, b*2 + c*2 + d, '.' + c*2 + d + '.']
MEAT = {'1': '#f0a458', '2': '#c86a30', '3': '#94441c', '4': '#642c14'}
g('DAKKOCHI', over(stick([CH(), CH(), CH()]), '''
..............
..........l...
........w.....
...........w..
.......l......
......w.......
........w.....
..............
...w..........
.....l........
...l..........'''), **STK, **MEAT)
SAU = {'5': '#ff8c6c', '6': '#e04c34', '7': '#ac3020', '8': '#741c18'}; TT = {'9': '#fff4d8', '0': '#f0d8a8'}
g('SOTTEOK', stick([CH('5', '6', '7', '8'), CH('9', '0', 'B', 'C'), CH('5', '6', '7', '8')]), **STK, **SAU, **TT, B='#d8a868', C='#a87440')
g('RICECAKE_SKEWER', over(stick([CH('S', 'R', 'r', 'T')] * 3), '''
..............
..........w...
..............
........w.....
.......w......
..............
.....w........
..............
....w.........
..............
...w..........'''), **STK, S='#ffb088', R='#ec5830', r='#b83420', T='#7c2018')
g('LAMB_SKEWER', over(stick([CH('g', 'h', 'i', 'j')] * 3), '''
..............
..........o...
...........w..
.........w....
.......w......
........o.....
......w.......
..............
....o.........
.....w........
...w..........'''), **STK, g='#cc9060', h='#94582c', i='#683818', j='#44220e', w='#f0d0a0')
g('BACON_TOMATO_SKEWER', over(stick([CH('S', 'R', 'r', 'T'), CH('p', 'q', 'Q', 'x'), CH('S', 'R', 'r', 'T')]), '''
..............
.........W....
..............
..............
......w.q.....
......qw......
.......qw.....
...W..........'''), **STK, S='#ff9080', R='#e83c34', p='#fcc8b0', q='#e88474', Q='#b84c44', x='#843434', w='#fff0e0')
g('SHRIMP_SKEWER', over(stick([CH('p', 'q', 'Q', 'x')] * 3), '''
..............
..........w...
........x..w..
.........w....
.......w......
.....x..w.....
......w.......
....w.........
..x..w........
...w..........'''), **STK, p='#ffd0b0', q='#ff9870', Q='#dc6440', x='#a43c28', w='#fff0e0')
g('PORK_SKEWER', stick([CH('A', 'B', 'C', 'D'), CH('W', 'L', 'l', 'K'), CH('A', 'B', 'C', 'D')]), **STK, A='#fce0c0', B='#e0a078', C='#b06848', D='#7c4030', L='#c4e88c')
# ── 군고구마
g('SWEET_POTATO', '''
.......QQQ....
....QQqqqqQx..
..QqqFYYyqqQx.
.QqqFYYYyyGqQx
QqqFYYYyyyGqQx
QqqGYyyyyGqqxx
.QqqGGyGGqqQx.
..xQqqqqqQQx..
....xxxxxx....''', Q='#8c3c60', q='#b45880', x='#602444', F='#ffe88c', Y='#ffd84c', y='#f4b428', G='#d08c1c')
g('CHESTNUTS', '''
.....122......
....12222.12..
.12.12223.1222
12222AAA312223
122233A3322223
122223122332AA
3AAA3122222333
.BBBB1222223B.
.FBBBB2AAA3BC.
.FBBBBBBBBBCC.
.FBBBBBBBBBCC.
.BBBBBBBBBBCD.
..CCCCCCCCCD..''', **{'1': '#cc8048', '2': '#944a24', '3': '#602c16'}, A='#d8a870', F='#f4d8a8', B='#d4a468', C='#ac7c44', D='#7c5430')
g('GRILLED_CORN', '''
..........YY..
........YYyyZ.
.......YyyZyyZ
......YyZyyZyZ
.....YyyyZyyZ.
....YyZyyyZyZ.
.LlYyyyZyyyZ..
.LlyZyyyZyZ...
LllyyZyyyZ.l..
Lllllyyyl.lK..
LlllllllllK...
KlllllllKK....
.KKKKKKK......
.kk...........''')
PO = '''
..11..
.1122.
112223
122233
.3344.'''
g('BUTTER_POTATOES', over(over(over(over(over('''
..............
..............
..............
..............
..............
..............
..............
wwwwwwwwwwwwwv
.oowwoowwoowv.
.oowwoowwoowv.
..owwoowwoov..
..PvvPPvvPPu..''', PO, 2, 0), PO, 7, 0), PO, 0, 3), PO, 8, 3), PO, 4, 3) , **{'1': '#ffe8a0', '2': '#f0bc54', '3': '#c88828', '4': '#945c18'}, W='#fffbe0')
g('GRILLED_RICECAKE', '''
..........WWw.
.........WwBwv
........WwBwwv
.......WwwwwBv
......WwBwwBv.
.....WwBwwwv..
....WwwwwBv...
...WwBwwBv....
..WwBwwwv.....
.WwwwwBv......
WwBwwBv.......
WBwwwv........
wwwBv.........
.vvv..........''', B='#d8a04c')
g('GRILLED_FILEFISH', '''
...AABBBB.....
..ABDBBDBBC...
.ABDBBDBBDBC.C
ABDBBDBBDBBBCB
ADBBDBBDBBDBBC
DBBDBBDBBDBBCB
BBDBBDBBDBBC.C
.DBBDBBDBBC...
..CDBBDBCC....
....CCCC......''', A='#f8d8a0', B='#e4b470', C='#b47c40', D='#a4662c')
def beads(col): return ['.' + col[0] + col[1] + '.', col[0] + col[1]*2 + col[2], col[1]*2 + col[2]*2, '.' + col[2]*2 + '.']
B = beads('LlK')
G = blank(14, 14)
G = over(G, ['%'], 0, 9); G = over(G, ['%'], 9, 0); G = over(G, ['%'], 4, 13); G = over(G, ['%'], 13, 4)
for i in range(3): G = over(G, B, 1+3*i, 5-3*i)
for i in range(3): G = over(G, B, 5+3*i, 9-3*i)
g('GINKGO_SKEWER', G, **STK, L='#dcec84', l='#b0c848', K='#7c9430')
# ── 영화관
POP = '''
...WWw..WWw...
.WWwwYWWwwvWW.
WWYwwwwwYwwwwv
WwwwWWwwwWWwwv
wYwWWwYwWWwYwv
wwwwwwwwwwwwvv'''
STR = '''
wRRwwRRwwRRwwv
.RRwwRRwwRRwv.
.RRwwRRwwRRwv.
.RRwwRRwwRRwv.
.RRwwRRwwRRwv.
..RwwRRwwRwv..
..rvvrrvvrvu..'''
g('POPCORN', POP + STR, Y='#ffd860', w='#fff0c0', v='#dcc080')
g('CARAMEL_POPCORN', POP.replace('Y', 'z') + STR.replace('w', '5').replace('v', '6'), W='#f8c070', w='#dc9440', z='#fce0a0', v='#a8642c', R='#8c5ccc', r='#5a3494', **{'5': '#ece6d6', '6': '#cdc4b0'})
g('NACHOS', '''
......F...F...
..F..FGGy.FG..
.FGG.FGyyyFGG.
.FyGFFGGyGGGGH
FyyyGGGyyyGGHH
FGyGGHGGyGGHHH
GGGHHGGGGHHHH.
NNNNNNNNNNNNNN
.NnNNNNNNNNNj.
.NnNNNNNNNNjj.
..NNNNNNNNjj..
...jjjjjjjj...''', N='#4a4650', n='#74707c', j='#2c2834', F='#ffdc7c', G='#f4b440', H='#c88024', y='#ff9420')
g('HOTDOG', '''
....AAAAAAB...
..AABBBBBBBBB.
.SRRRRRRRRRRRr
SRyRRyyRRyyRRr
RyRyyRRyyRRyRr
.ryrrrrrrrryr.
ABBBBBBBBBBBBC
BABBBBBBBBBBCC
.BBBBBBBBBBCD.
..CCCCCCCCDD..''', S='#f08060', R='#cc4c30', r='#983020')
g('BUTTER_SQUID', '''
.....AB.....
....ABBC....
..AABBBBCC..
.ABBBCBBBBC.
...ABBBBC...
...ABCBBC...
...ABBBBC...
...BBBCBC...
...jBBBjC...
..ABBBBBBC..
.AB.BCB.CBC.
.B.AB.BC.CC.
.C.B...C..C.
...C...C....''', A='#fcd49c', B='#e8a45c', C='#b87034', j='#5c3018')
g('CHURROS', '''
.....FG....FG.
....FHGH..FHGH
...FHGH..FHGH.
..FHGH..FHGH..
.FHGH..FHGH...
FHGH..FHGH....
HGH..FHGH.....
.H..FHhhhhhh..
...FHhgghhhhh.
...HwhhhhhhhhwV
....wwwwwwwwv.
.....vvvvvvv..'''.replace('hhhhwV', 'hhhwv'), F='#fcd494', G='#e09c4c', H='#a4602a')
g('PRETZEL', '''
...BBB..BBB...
.ABBBBBBBBBBC.
ABBC.WBBW.CBBC
BBC...BBC..BBC
BWC..BBBBC.BWC
BBC.BBC.BBCBBC
ABBCBC...BCBBC
.BBBBCCCCBBBC.
..CBBWBBWBCC..
.CBC.CCCC.CBC.
.CC........CC.''', A='#d08c48', B='#a86028', C='#743c18')
g('SLUSH', '''
.......yZ.
...RR..yZ.
..SRRRRyZ.
.SWRRRRyrr
MMWMMMMMMn
.SSRRRRRr.
.SRRRWRRr.
.SRWRRRRr.
.bcRcRccd.
.bccccWcd.
.bcWccccd.
..bccccd..
..bcccdd..
..ddddde..''', S='#ff98b0', R='#f04870', r='#b82c50', b='#98d4ff', c='#489cf0', d='#2868c0')
# ── 과일
g('APPLE', '''
......h.....
.....hh.lL..
..SRRhRRlKr.
.SRRrrRRRRR.
SWWRRRRRRRRr
SWSRRRRRRRRr
SRRRRRRRRRrr
RRRRRRRRRRrr
RRRRRRRRRRrT
.RRRRRRRRrr.
.RRRRRRRrrT.
..rRRrRRrT..
...rr.rrT...''', R='#e23c3c')
g('BANANA', '''
..........hi..
.........yYZ..
........yYyZ..
i.......yYyZZ.
yY.....yYyyZZ.
yYY...yYyyZyZ.
.yYYYYYyyZyyZ.
.ZyYYyyyZyyZZ.
..ZyyyZZyyyZ..
...ZZZyyyyZZ..
...iyyyyZZZ...
.....ZZZz.....''', y='#ffd83c', Z='#dca420')
g('STRAWBERRY', '''
....lKl....
..LllKllK..
.LlRlllRlK.
SRSlRRlRRRr
SRRRRYRRRRr
SRYRRRRRYRr
RRRRYRRRRrr
.RRRRRRYrr.
.RYRRYRRrr.
..RRRRRrr..
..RRYRRrT..
...RRrrT...
....rrT....''', R='#ec4048', Y='#ffe89c')
g('GRAPES', '''
.....hh.lL..
..lLLh.llK..
.VUUVUUVUUt.
.UUtUUtUUtt.
VUUVUUVUUVUt
UUtUUtUUtUUt
.VUUVUUVUUt.
.UUtUUtUUtt.
..VUUVUUVt..
..UUtUUtUt..
...VUUVUt...
...UUtUtt...
....VUt.....
.....tt.....''')
g('WATERMELON', '''
......SR......
.....SRRr.....
.....RRRr.....
....SRjRRr....
...SRRRRRRr...
...RRRRRjRr...
..SRjRRRRRRr..
..RRRRjRRRRr..
.SRRRRRRRjRRr.
wwwwwwwwwwwwww
LLLLLLLLLLLLlK
.lKllKllKllKK.
..KKKKKKKKKk..''', R='#f04850')
g('TANGERINE', over(over(blank(12, 13), ball(12, 11), 0, 2), '''
......lLL...
.....KllK...
....KhK.....
.....h......'''), **{'1': '#ffc06c', '2': '#ff9424', '3': '#dc6c10', '4': '#a84808'})
g('PEACH', over(over(blank(13, 13), ball(13, 11), 0, 2), '''
......hlLL...
.....KhllK...
......hK.....
......4......
......34.....
.......3.....
.......3.....
.......3.....
......34.....
......3......'''), **{'1': '#ffe0cc', '2': '#ffb4a4', '3': '#ec7c80', '4': '#b84c60'})
g('KIWI', '''
.....gghhhh...
...ggghghhhhi.
..KLLLLKhhghii
.LllllllLKhhhi
LllljWjlllKhii
lljlWWWljlKhi.
lllWWWWWllKii.
lljlWWWljlKi..
KllljWjlllK...
.KllllllKK....
..hKKKKKi.....''', W='#f4f8d0', L='#c4e878', l='#84c43c', K='#548c24', j='#2c3818')
g('PINEAPPLE', '''
....l.K...
.lK.lKlK..
..lKlllK.K
K.llKlKllK
.lKlllllK.
..KllKlK..
..YyZyyZ..
.YyZyyZyZ.
.yZyyZyyZ.
YZyyZyyZyz
yyyZyyZyyz
yyZyyZyyZz
.ZyyZyyZz.
..zZZzZz..''', Y='#ffe880', y='#f4b830', Z='#c8841c', z='#8c5414')
g('MANGO', over(over(blank(13, 13), ball(13, 11), 0, 2), '''
.......hKK...
......KhllK..
.......h.....
.............
..........55.
...........5.
...........55
...........55
..........55.
..........56.
.........66..'''), **{'1': '#ffec90', '2': '#ffc034', '3': '#f08c28', '4': '#c4601c', '5': '#ec6438', '6': '#c04428'})
BB = over(ball(7, 7, hi=False), '''
.......
..W5...
.W545..
..55...''')
g('BLUEBERRIES', over(over(over(over(blank(14, 13), BB, 0, 1), BB, 6, 0), BB, 3, 6), '''
............l.
...........lLl
............KK''', 0, 9), **{'1': '#9cb4f8', '2': '#5c74d4', '3': '#3c4ca0', '4': '#26306c', '5': '#2c3880'}, W='#c8d8ff')
CB = ball(7, 6, hi=False)
g('CHERRIES', over(over(over(over(blank(14, 13), CB, 0, 7), CB, 7, 6), ['W'], 1, 8), over(blank(14, 13), '''
.....hhlLLl...
.....h.hKllK..
....h...h.K...
....h...h.....
...h.....h....
...h.....h....
..5h.....5....
...5..........''', 0, 0)), **{'1': '#ff7c80', '2': '#d8283c', '3': '#a01830', '4': '#681024', '5': '#4c3018'}, h='#6c8c34')
# ── 사탕
g('LOLLIPOP', '''
...pqqqqp...
..qqppppqq..
.qppqqqqppq.
.qpqqppqqpq.
qpqqpWppqpqQ
qpqpqqppqpqQ
.pqpqqqqppQ.
.pqqppppqqQ.
..pqqqqqpQ..
...QQQQQQ...
..Ww........
.Ww.........
Ww..........
v...........''', q='#f0608c', p='#fff0f4', Q='#b83c68')
g('COTTON_CANDY', '''
...pppqq....
.ppWppqqqq..
.pWpppqqqqQ.
ppppqqbbqqQQ
pppqqbbbcqqQ
qppqqqcccqQQ
.qqqqqqccQQ.
.QqqqqqqQQQ.
..QQqqQQQQ..
....QwvQ....
....WwvQ....
.....wv.....
.....wv.....
......v.....''', p='#ffdcec', q='#ffb0d4', Q='#dc7cac', b='#d0ecff', c='#a4d4f8')
BEAR = '''
11..22
122222
12j2j3
.1222.
112223
121223
.2222.
.22.33'''
def bear(a, b_, c): return [r.replace('1', a).replace('2', b_).replace('3', c) for r in rows(BEAR)]
g('GUMMY_BEARS', over(over(over(blank(14, 13), bear('S', 'R', 'r'), 0, 0), bear('Y', 'y', 'Z'), 8, 0), bear('L', 'l', 'K'), 4, 5), S='#ff9c9c', R='#ec4450', y='#ffcc34', l='#58b838', L='#a8e880', K='#388824', j='#3c2018')
def kon(a, b_, c): return ['.' + a + b_ + '.', a + 'W' + b_ + c, b_*2 + c*2, '.' + c + b_ + '.']
K5 = blank(14, 13)
for (x, y, q) in ((1, 0, '123'), (8, 1, '456'), (5, 5, '789'), (0, 8, 'abc'), (10, 8, 'def')): K5 = over(K5, kon(*q), x, y)
g('STAR_CANDY', K5, **{'1': '#ffd0e4', '2': '#ff98c0', '3': '#d86894', '4': '#fff4b0', '5': '#ffdc58', '6': '#d8a828', '7': '#d4f0ff', '8': '#8ccbf8', '9': '#5894d0', 'a': '#d8f8c0', 'b': '#98dc80', 'c': '#60a850', 'd': '#e4d0ff', 'e': '#b894f0', 'f': '#8460c0'})
g('DALGONA', '''
...FGGGGG...
..FGGGGGGGH.
.FGGGHHGGGGH
.GGGGHHGGGGH
.GGHHHHHHGGH
.GGGHHHHGGGH
.GGGHHHHGGHH
.GGHHGGHHGHI
..HGGGGGGHH.
...HHHHHHI..
....IWwI....
.....Ww.....
.....Ww.....
.....wv.....''', F='#ffd888', G='#e8a840', H='#b87020', I='#844c14')
g('MINT_CANDY', '''
.b....LWl...b.
bc..LLWWllK.cb
bbcLWWlllWWKcc
.bcWWllKlWWwcc
.bcLllKWWllKc.
bbcLlWWWwllKcc
bc..lWWwlKK.cc
.c....KKK...c.''', L='#b8f4d8', l='#58ccA0'.lower(), K='#2c9474', b='#e8fcf8', c='#a4dcd4')
g('TANGHULU', stick([CH('5', '6', '7', '8'), CH('V', 'U', 't', 't'), CH('O', 'o', 'P', 'P'), CH('5', '6', '7', '8')]), **STK, **{'5': '#ffb0b0', '6': '#ec4450', '7': '#b02c38', '8': '#741a24'}, V='#d4b0f8', O='#ffd494')
MM = '''
.44444.
4111112
2444443
2222233
2222233
2222333
.33333.'''
g('MARSHMALLOWS', over(over(over(blank(14, 13), MM, 0, 0), [r.replace('1', '5').replace('2', '6').replace('3', '7').replace('4', '8') for r in rows(MM)], 7, 2), MM, 2, 6), **{'1': '#ffffff', '4': '#f8f4ec', '2': '#ece4d4', '3': '#ccc0a8', '5': '#fff4f8', '8': '#ffe0e8', '6': '#ffc8d8', '7': '#dc98b0'})
def bean(a, b_, c): return ['.' + a*2 + b_ + '.', a + b_*3 + c, '.' + b_ + c*2 + '.']
JB = blank(14, 13)
for (x, y, q) in ((1, 0, 'SRr'), (7, 1, 'bcd'), (0, 4, 'Yy' + 'Z'), (5, 5, 'LlK'), (9, 5, 'OoP'), (2, 8, 'VUt'), (8, 9, 'pqQ')): JB = over(JB, bean(*q), x, y)
g('JELLY_BEANS', JB)
g('CARAMELS', '''
w...AABB...w..
ww.ABBBBC.wv..
.wwABBBBCwv...
ww.BBBBCC.wv..
w...CCCC...v..
......AAAAAB..
.....ABBBBBCD.
.....BBBBBBCD.
.....BBBBBBCD.
.....BBBBBCCD.
......CCCCCD..''', A='#f8cc84', B='#d8923c', C='#a4642c'.lower(), D='#70401c', w='#f8f0dc', v='#ccbc9c')
g('TRUFFLES', over(over(over(over(blank(14, 13), ball(7, 6), 3, 0), [r.replace('1', '5').replace('2', '6').replace('3', '7').replace('4', '8') for r in ball(7, 6, hi=False)], 7, 5), ball(7, 6), 0, 5), '''
yYyZyYzYyZyYZ.
.ZyyZZ..ZyyZ..''', 0, 11), **{'1': '#b07848', '2': '#7c4a28', '3': '#543018', '4': '#341c0e', '5': '#fff8ec', '6': '#f4e0c4', '7': '#d0ac88', '8': '#a07c5c'})
g('CHOCO_BAR', '''
..........RRr.
........RRSRRr
.......RRyRSRr
......RRyyRRr.
.....RRyRyRr..
....rRRyyRr...
...hwrRyRr....
..hghwrRr.....
.hgihiwr......
hghhihi.......
hihghi........
.ihii.........
..ii..........''', R='#e03c3c', r='#a02430', y='#ffd048')
# ── 밀키트: 요리 그림이 붙은 상자
def kit(name, c, dish, **k):
    G = rows('''
.1111111111112
11111111111122
22222222222233
22222222222233
22222222222233
22222222222233
22222222222233
22222222222233
22222222222233
22222222222233
22wwwwwwwwvv33
22wwvwvvwwvv33
.2222222222233''')
    G = over(G, dish, 1, 1); g(name, G, **{'1': c[0], '2': c[1], '3': c[2]}, **k)
POT = '''
..nnnnnnn..
.nXXXXXXXm.
nXXXXXXXXXm
nXXXXXXXXXm
nXXXXXXXXXm
.mXXXXXXXm.
.mmXXXXXmm.
..mmmmmmm..'''
def pot(base, top): return over([r.replace('X', base) for r in rows(POT)], top)
RED = ('#f08070', '#c83c34', '#8c2428'); GOLD = ('#ffd888', '#e4a438', '#a87020'); GRN = ('#a8d880', '#5c9c44', '#386c30'); BLU = ('#8cb0e4', '#4470b4', '#2c4c84'); BRN = ('#c89868', '#8c5c34', '#5c3a20'); CRM = ('#fff4dc', '#dcc8a0', '#a89068'); PUR = ('#d09cc0', '#945084', '#643458')
kit('ARMY_STEW_KIT', RED, pot('o', '''
...........
...qqoyyo..
..qQoyyyyo.
..ooWWoyoo.
..lWWvoqqo.
...loooqQ..
....oool...'''), o='#e8542c')
kit('GAMBAS_KIT', GOLD, pot('y', '''
...........
...qqyyly..
..qpyyqqyy.
..qqyqpyqy.
..yyyqqyyR.
...lyyyqq..
....yywy...'''), y='#f0c85c', p='#ffd8b8', q='#f08050')
kit('CREAM_PASTA_KIT', CRM, pot('w', '''
...........
...WWWWWw..
..WyyyyyWw.
..WyWWWyWl.
..WyWqyyWw.
..wWyWWWql.
...wWyyyw..
...........'''), y='#e4c878', w='#fcf0cc', n='#a4a8b4', m='#747c8c')
kit('MALATANG_KIT', PUR, pot('r', '''
...........
...RWwrrl..
..RrrrWWll.
..rlrRrrrW.
..WwrrlRrr.
...rRWwrr..
....rrrl...'''), r='#b83020', R='#e85c34')
kit('STEAK_KIT', BLU, pot('w', '''
...........
...hhhhww..
..hgihghhl.
..hhgihghl.
..ihhgihhl.
...iiihhR..
....wwoR...'''), w='#f4ece0')
kit('NABE_KIT', GRN, pot('l', '''
...........
...LlqLl...
..LqLlqLl..
..qLlWlLq..
..LqLlqLl..
...LlqLl...
...........'''), L='#d8f0a8', q='#f0a0a0', n='#4c5058', m='#34383f')
kit('BIBIMBAP_KIT', ('#ffb878', '#e87428', '#a84c18'), pot('w', '''
...........
...lloooo..
..lllWWoob.
..hhWyyWRR.
..hhWyyWRR.
...wwWWqq..
....wwqq...'''), n='#4c5058', m='#34383f', l='#5c9c34', b='#ece6d6', y='#ffc028', h='#8c5a34')
kit('SUNDUBU_KIT', ('#fff0e4', '#e8d4c0', '#b09880'), pot('R', '''
...........
...WWRRlR..
..WWwRWWRR.
..RwRRWwRR.
..lRWWRRRy.
...RWwRlR..
....RRRR...'''), R='#e04428', n='#4c5058', m='#34383f')
kit('PAJEON_KIT', ('#a4dcc8', '#4c9c84', '#2c6c5c'), pot('G', '''
...........
...GlFGqG..
..GlFGlGlG.
..lGFlGlGG.
..GqlGlGqG.
...GlGlGH..
....HGHH...'''), G='#ecb040')
kit('GALBI_KIT', BRN, pot('h', '''
...........
...ggWhgg..
..ghhWghhi.
..hoohhWgi.
..ghhooWhh.
...Wghhgi..
....ihhi...'''), h='#7c4420', g='#b06c34', n='#4c5058', m='#34383f')
if __name__ == '__main__': print(len(ICON)); sheet().save('/home/claude/work/px/stall.png')
