# 햄버거·치킨집·카페 (food_px.py)
from food_px import *
BUN = '''
....ABBBBB....
..AAwBBBwBBB..
.AwBBBwBBBwBC.
ABBBBBBBBBBBCC'''
g('HAMBURGER', BUN + '''
LlLlLLlLlLLlLK
.RRRrRRRRrRRr.
yhhyyyhhhyyhhi
hhghyhhhhyhhii
.hhhhhhhhhhii.
BAABBBBBBBBBCC
.CBBBBBBBBCCD.''')
g('DOUBLE_CHEESEBURGER', BUN + '''
LlLlLLlLlLLlLK
hghhhhhhhhhhii
yyyhhyyyhhyyyZ
.yhhhhyhhhhyi.
hghhhhhhhhhhii
hyyyhhhyyyhhyZ
.hyhhhhhyhhhi.
BAABBBBBBBBBCC
.CBBBBBBBBCCD.''')
g('SHRIMP_BURGER', BUN + '''
LlLlLLlLlLLlLK
WWwWWwWWWwWWwv
GFWwGFGWwGFWGH
FGGqqGFGGqqGHH
.GGGHGGGGHGHH.
BAABBBBBBBBBCC
.CBBBBBBBBCCD.''', q='#ff9c7c')
g('CHICKEN_BURGER', '''
....ABBBBB....
..AAwBBBwBBB..
.AwBBBwBBBwBC.
.BBBBBBBBBBCC.
.WwWWwWWwWWwv.
FFGwFGGGwGFGGH
GGGGGHFGGGGHGH
GHFGGGGHFGGGHI
.HHGGHHGGGHII.
.LlLlLLlLlLLK.
.BAABBBBBBBCC.
..CBBBBBBBCD..''')
HEAP = '''
...........ww.
....FFF...wwww
..FFGGGH..wvw.
.FGGGGHFFGGv..
.GGGHHFGGGGGH.
FGGHFFGGGGGHGH
GHHFGGGGHHFGGH
GGFGGGHHFGGGHI
GHGGHHGGGHGHII'''
STRIPE = '''
wRRwwRRwwRRwwv
.RRwwRRwwRRwv.
.RRwwRRwwRRwv.
.RrwwRrwwRrvv.
..rwvrrwvrrv..'''
g('FRIED_CHICKEN', HEAP + STRIPE)
def tray(c1, c2, c3): return '\nwwwwwwwwwwwwwv\n.wwwwwwwwwwvv.\n.123333333332.\n..wwwwwwwwvu..'.replace('123333333332', '1' + '2' * 9 + '33') .replace('1', c1).replace('2', c2).replace('3', c3)
g('SPICY_CHICKEN', over(HEAP + tray('S', 'R', 'r'), '''
...............
.....F.........
.......F...F...
...F...........
.......F.......
.F........F....
...F...........'''), F='#ff8a5c', G='#dc4026', H='#aa2418', I='#741612', W='#ffffff')
g('SOY_CHICKEN', over(HEAP + tray('N', 'i', 'j'), '''
..............
......L.......
........w.....
....w......L..
.......L......
.w.......w....
....L......w..'''), F='#dc9a50', G='#ac662e', H='#7c4420', I='#522a14')
g('SCALLION_CHICKEN', over(HEAP + tray('L', 'l', 'K'), '''
......L...L...
...L.LwLl..L..
..lLwLlLwLlL..
..wLlwLLwlLwL.
.L.lL.LlL.lL..
...L...L......'''))
g('GARLIC_CHICKEN', over(HEAP + tray('O', 'B', 'C'), '''
..............
......Y.......
....Y...Y.....
.........Y..Y.
..Y...Y.......
.Y..Y...Y..Y..
...Y..Y..Y....'''), Y='#fff6d0')
g('CHEESE_CHICKEN', over(HEAP + STRIPE, '''
..............
.....yY.......
...y..Yy.y....
......yY...y..
..yY....Yy....
.y..yY..y..y..
..y...y..yY...'''), R='#ffcc3c', r='#d89a14')
g('DAKGANGJEONG', '''
..........A...
....FGG..AC...
...FGGGHFA....
..FWGGHFFGH...
.FGGGHGFWGGH..
.GWGGHGGGGHI..
.GGGHFFGHHHI..
.wHHFWGGGHIv..
.wRwwRwwRwwv..
.wRwwRwwRwvv..
..RwwRwwRwv...
..RwwRwwRvv...
..rwvrvvrv....''', F='#ffb060', G='#e2702c', H='#b44a1a', I='#7c2c10', W='#fff0d0')
g('FRENCH_FRIES', '''
...F..FG.F..
.F.FG.FG.FG.
.FGFGFFGFFGF
FFGFGFGGFGHG
FGHFGFGHFGFG
RFGFGFGFGFGr
RRRFGFGFRRRr
RSRRRRRRRRRr
RSRRyyyyRRRr
RSRyRRRRyRrr
.RRRyyyyRRr.
.RRRRRRRRrr.
.rrrrrrrrrT.''')
g('ONION_RINGS', '''
....FFGGG.....
...FGHHHGG....
...GG...HGH...
...GGH..HGH...
..FFGGGGHFFGG.
.FGGHHHGGGHHGH
FGH....GGH..GG
GGH...HGGH..GH
.GGGGGGHHGGGHI
..HHHHHI.HHHI.''')
g('CHICKEN_NUGGETS', '''
....FFG..FGG..
.FFFGGHGFGGGH.
FGGGHFGGGHGGHI
GGHGFGGHGGGHHI
RRRRRRRRRRRRRr
RSRRRRRRRRRRrr
RRwwwwRRooooPr
RRRwwRRRoooPrr
.RRRRRRRRRRrr.
.rrrrrrrrrrTT.''')
g('CHEESE_STICKS', '''
..FG..FG......
..FGH.FGH.FG..
.FFGH.FGHFFGH.
.FGGHFFGHFGGH.
.FGGHFGGHFGGH.
yFGGHFGGHFGGHZ
yyFGHyFGHyFGZZ
yYyyyyyyyyyyZZ
yYywwwwwwyyyZz
yYyyyyyyyyyyZz
.yYyyyyyyyyZz.
.ZZZZZZZZZZzz.''')
g('APPLE_PIE', '''
....AAAAABBB..
...ABDABDABDC.
..ABBBBBBBBBCD
RRRRBDBBDBBDCD
RSRRRRRBBBBBCD
RSwwRRRRRRBCD.
RSwlRRRRRRrD..
.RRRRRRRRRr...
.rrRRRRRrr....
...rrrrr......''')
g('SOFT_CONE', '''
....W....
...WWw...
..WWwwv..
..wwwvv..
.WWWwwwv.
.vwwwvvv.
WWWWwwwwv
wwwwwwvvv
.vwwvvvu.
.ACBCACD.
..CBCBD..
..ACBCD..
...BCD...
....D....''')
g('MILKSHAKE', '''
...RR...S.
..WrrwwSR.
.WWWWwwRwv
WWWwwwwwvv
MWMMMMMMmn
.pqqqqqqQ.
.pqqqqqqQ.
.pqqqqqqQ.
.pqqqqqqQ.
..pqqqqQ..
..pqqqqQ..
..pqqqqQ..
..QQQQQx..''')
g('CHEESE_BALLS', '''
....FFG..FFG..
...FWGGHFWGGH.
.FFFGGGHGGGGH.
FWGGHGFFGYYGHI
FGGGGHGGYYyHHI
GGGGHHGGHyGHI.
wWwwwwwwwyywwv
.wyyyyyyyyyZv.
.wwwwwwwwwwvv.
..vvvvvvvvvu..''')
g('COLESLAW', '''
...wLwoww...
.wwwLwwwLww.
wwowwwowwwLv
wLwwoLwwwoww
MWMMMMMMMMmn
.wWwwwwwwwv.
.lLllllllKK.
.lLllwllllK.
.wwwwwwwwvv.
..vvvvvvvu..''')
g('PICKLED_RADISH', '''
LLLLLLLLLLll
.llllllllKK.
.WwWWwvWwwv.
.wwvwwWwwvv.
.WWwvWwvWwv.
.lLllllllKK.
.lLlWWWllKK.
.lllllllllK.
.wWwwvWWwvv.
..vvvvvvvv..''')
# 병·팩·컵
BOTTLE = '''
...22...
...33...
...bc...
..bWcc..
.bWbccd.
.bWbccd.
.1111112
.1111112
.1111112
.1111112
.bWbccd.
.bbcccd.
.bbccdd.
..dddd..'''
g('BOTTLED_WATER', over([r[:7] for r in rows(BOTTLE.replace('1111112', '111112'))], '''
.......
.......
.......
.......
.......
.......
.......
...W...
..WWW..
.WbbWW.'''), **{'1': '#3a8ce0', '2': '#2464b0', '3': '#1c4c8c'})
g('ION_DRINK', over([r[:7] for r in rows(BOTTLE.replace('1111112', '111112'))], '''
.......
.......
.......
.......
.......
.......
...d...
..ddd..
..dWd..
...d...'''), b='#a8dcff', c='#58a4f0', d='#2c68c4', **{'1': '#f4f4f0', '2': '#c4ccd4', '3': '#8c98a8'})
g('BARLEY_TEA', over([r[:7] for r in rows(BOTTLE.replace('1111112', '111112'))], '''
.......
.......
.......
.......
.......
.......
...G...
..GHG..
...H...
...H...'''), b='#d49c58', c='#a8682c', d='#744018', W='#f4d8a4', **{'1': '#f4ead0', '2': '#cdb98c', '3': '#a08c5c', 'G': '#e0a028', 'H': '#b07414'})
g('MILK_TEA', over([r[:7] for r in rows(BOTTLE.replace('1111112', '111112'))], '''
.......
.......
.......
.......
.......
.......
.......
..hhh..
..hhhh.
..hhh..'''), b='#ecccac', c='#cda07c', d='#9c6c4c', W='#fff0e0', **{'1': '#f8f0e0', '2': '#d4c4a8', '3': '#a8794c'})
g('BANANA_MILK', '''
..LLll..
..lllK..
...Yy...
..YWyy..
.YWyyyZ.
YWyyyyyZ
wWWWWiwv
wWWWWzyv
wWWWyyzv
wyyyyzwv
wWzzzwwv
YWyyyyyZ
YYyyyyZZ
.ZZZZZz.''', Y='#fff6bc', y='#fbdc50', Z='#d8ae3c', z='#b88418')
def carton(face, c, lab):
    """우유갑: 앞면 7칸 + 옆면 3칸. c = 빛깔 네 단(밝음 바탕 그늘 짙음)"""
    G = rows('''
..WWWWWWv.
..wwwwwwu.
.WWWWWWvuu
WWWWWWWvuu
2122222333
2122222333
2122222333
2122222333
2122222333
2122222333
2122222333
2122222334
2222222344''')
    return over(G, lab, 0, 5)
def ct(name, c, lab, **k): g(name, carton(None, c, lab), **{'1': c[0], '2': c[1], '3': c[2], '4': c[3]}, **k)
ct('STRAWBERRY_MILK', ('#ffd0dc', '#f8a0b8', '#d06c8c', '#a04868'), '''
..lKl..
.RRlRr.
.RSRRr.
.RRRSr.
..RRr..
...r...''')
ct('CHOCO_MILK', ('#b88454', '#94602e', '#6c4220', '#4c2c14'), '''
.wwwww.
.whihw.
.wiiiw.
.whihw.
.wwwww.''')
ct('ORANGE_JUICE', ('#ffcc74', '#ffac34', '#d87c14', '#a85808'), '''
...lL..
..oOo..
.oOooP.
.ooooP.
..oPP..''')
g('SOY_MILK', '''
......mW
.....m..
.WWWWmWv
WWWWWWWv
wWwwwwvu
wWwwwwvu
llllllKk
lLlllKKk
wWGGwwvu
wGFGGwvu
wGGwGGvu
wWwGFGvu
wWwwGwvu
.vvvvvuu''', G='#c8a050', F='#ecd08c')
CUP = '''
.MWWWWMm.
MWMMMMMMn
.1122223.
.1122223.
.1122223.
.1122223.
.1122223.
.1122223.
..112223.
..12223..
..12223..
..33334..'''
g('CUP_COFFEE', over(CUP, '''
.........
.........
.........
.........
.45555 6.
.45hi56..
.45ih56..
.455556..'''.replace(' ', '')), **{'1': '#fffaf0', '2': '#ece2cc', '3': '#c4b698', '4': '#b88454', '5': '#a87040', '6': '#7c4e2a'})
g('ICED_AMERICANO', '''
......lL
.....lK.
MWMMMlMMn
.bWbbKbc.
.bhhhhhd.
.bhWchid.
.hhcbhhi.
.ghhhWci.
.ghhhcbi.
.ghhhhhi.
..ghhhi..
..ghhhi..
..ghhii..
..jjjjj..''', d='#8c98a4')
g('CAFE_LATTE', '''
..wWWWWWww....
.WghggggghwW..
.wgggWgWggvWWW
.WwggWWWgwv..v
.WwwwgWgwwv..v
.Wwwwwwwwwv.vv
.Wwwwwwwwvvvv.
..Wwwwwwwvv...
..wwwwwwvvu...
WWwvvvvvvwwwvv
.vvvvvvvvvvuu.''', g='#b07c4c', h='#8c5a34')
g('BUBBLE_TEA', '''
......Qx
.....qQ.
MWMMMqMMn
.bWbbQbc.
.ABBBBBC.
.ABBBBBC.
.ABBBBBC.
.ABBBBBC.
.ABBBBCC.
..BBBBC..
..jBjBj..
..BjjBj..
..jjBjj..
..CCCCD..''', A='#f0d4b4', B='#d8b088', C='#b08460', D='#805c40', j='#3c2218')
g('MATCHA_LATTE', '''
.MWWWWMm.
MWMMMMMMn
.wWWWWwv.
.LlWWwlK.
.Lllwl lK.
.LllllllK
.LlWWllK.
.LWlkWlK.
.LlWWllK.
..LlllK..
..LlllK..
..LlllK..
..KKKKk..'''.replace(' ', '').replace('.LllllllK', '.LlllllK.').replace('.LllwllK.', '.LllwllK.'), L='#c4e08c', l='#98c054', K='#6c9034', k='#486420')
g('LEMONADE', '''
.......GG..
..ll..yYYy.
.lLlllYyYyZ
...bYWYYYyZ
.bWYYyYyYyZ
.bWcWYyyyZ.
.bYWWYYyc..
.bYYYcWyc..
.bYYWWcyc..
.bYYWcyyc..
..YYYYyc...
..YYYyyc...
..ZZZZZz...'''.replace('GG', '..'), Y='#fff4a0', y='#ffe04c', Z='#d8ac1c', c='#a0d0e8')
g('STRAWBERRY_CAKE', '''
....K.....K...
...lRl...lRl..
...RSr...RSr..
..WRrrWWWRrrW.
.WWWWWWWWWWWWv
WwwwwwwwwwwwvW
AAAAAAAAAAABvw
AAAAAAAAAAABBw
wRwwRwwRwwRwvv
AAAAAAAAAAABBv
AAAAAAAAAAABBv
BBBBBBBBBBBCCu''', A='#f4d890', B='#dcb060', C='#b4843c')
g('WAFFLE', '''
..ABBBBBBBBBC.
.ABDDBDDBDDBCC
.BBDDBDDBDDBCD
.BBBBWWWBBBBCD
.BDDWWWwwDDBCD
.BDDWWwwvDDBCD
.BBBwwwRvBBBCD
.BDDBvvvBDDBCD
.BDDBDDBDDDBCD
.BBBBBBBBBBBCD
..CCCCCCCCCCDD
...DDDDDDDDDD.''')
g('CROISSANT', '''
....AAABBB....
..AABBDBBBDC..
.ABBDBBDBBBDC.
.ABBDBBBDBBBDC
ABBDBBBBBDBBBC
ABBDBCCCCBDBBC
BBDBC....CBDBD
BBDC......CDCD
BCD........DD.
.D..........D.''')
g('MACARON', '''
...pppqqq...
..pWqqqqqQ..
.pqqqqqqqQQ.
.QqqqqqqQQQ.
..wWWwwwwv..
.pqqqqqqqQQ.
.LLLLLllllK.
LWLlllllllKK
.KllllllKKK.
..wWWwwwwv..
.LlllllllKK.
..KKKKKKKk..''', L='#c4ecb0', l='#98d08c', K='#649c64', k='#487448')
g('PUDDING', '''
....hggg....
..hgWgggghi.
..ggggggghi.
..hhghhghhi.
..yhyyhyyhZ.
.YYyyyyyyyZ.
.YYyyyyyyyZ.
.YyyyyyyyyZZ
YYyyyyyyyyZZ
yyyyyyyyyZZz
wWwwwwwwwwwv
.vvvvvvvvvu.''', Y='#fff0a4', y='#f8cc54', Z='#d49c2c', z='#a87018')
g('PARFAIT', '''
...RR....A.
..RSr...AB.
.WWRrqqAB..
WWWWqqqqQv.
wWwpqqqQwv.
MMMMMMMMMMn
.bWqqqqwwc.
.bWWWWwwvc.
..bRRRrrc..
..bWYYyc...
...byyc....
....bc.....
...bWcc....
..bbbccc...''')
g('CHEESECAKE', '''
..........RR..
.........RSr..
.......BBWWv..
.....BABBBwvB.
...BBAABBBBBBC
.BAABBBBBBBBCC
AYYYYYYYYYYZCC
YYYYYYYYYYYZCC
YYYYYYYYYYYZCD
YYYYYYYYYYZZCD
DDDDDDDDDDDEDD
.EEEEEEEEEEEE.''', Y='#fff0b4', Z='#e4c880')
g('SCONE', '''
.....ABB......
...AABBBBC....
..ABBhBBBBC...
.ABBBBBBhBBC..
.BBBBBBBBBBC..
ABhBBBCBBBBBC.
BBBBBCDCBhBBCD
BBBhBBCBBBBCCD
BCBBBBBBhBBCD.
.CCBBBCCCCCDD.
..DDDDDDDDD...''', h='#743040')
g('TIRAMISU', '''
.....hhhhhhhh.
...hhghhihhhhi
.hhihhhhhhghii
wWWWWWWWWWWwii
WwwwwwwwwwwvwW
BABABBABABABww
BBBBBBBBBBBCBv
wWWWWWWWWWWvCB
WwwwwwwwwwwvwC
BABABBABABABww
CCCCCCCCCCCDCv
.DDDDDDDDDDDD.''')
def can(name, c, lab, **k):
    G = rows('''
.MWWMMm.
mMMMMmmn
21222233
21222233
21222233
21222233
21222233
21222233
21222233
21222233
21222233
nMWMMmmn
.mmmnnn.''')
    g(name, over(G, lab, 0, 3), **{'1': c[0], '2': c[1], '3': c[2]}, **k)
can('COLA', ('#ff8878', '#e03c3c', '#a82028'), '''
........
..wwww..
.whhhWv.
.whWhhv.
.whhhhv.
..wwvv..''', h='#6c3420')
can('CIDER', ('#a4ec9c', '#48b858', '#24803c'), '''
........
..YYyy..
.YWYyyZ.
.YYyyyZ.
..yyZZ..
........''')
can('ENERGY_DRINK', ('#fff4a0', '#ffcc28', '#cc8c10'), '''
....tt..
...tt...
..tttt..
....tt..
...tt...
...t....''', t='#5c34a4')
can('CAN_COFFEE', ('#7c98d0', '#34508c', '#203464'), '''
..wwww..
.wwggwv.
.wghggv.
.wgghgv.
.wwggwv.
..wvvv..''')
can('SIKHYE', ('#ffe494', '#e0aa3c', '#ac7418'), '''
........
rrrrrrrT
wWwwwwvv
wWwwwwvv
rrrrrrrT
........''')
can('GRAPE_JUICE', ('#d0a4f4', '#9058c8', '#603494'), '''
...lL...
.VUVUt..
.UVUUt..
..UVt...
...U....
........''', U='#6c34a8', V='#ecd4ff', t='#4c2080')
if __name__ == '__main__': sheet().save('/home/claude/work/px/a.png'); print(len(ICON))
