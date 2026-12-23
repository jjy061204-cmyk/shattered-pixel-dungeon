# 진화형 4성 1배 도트 2: 고블린 왕·버섯 군주·용혈 코볼트·개구리 왕
from big import *
def biped(L, hand, cape=None, wing=None, waist=20, fl='', soft=(), rest=0, atk2='bite'):
    # 두 발 공용 자세: 무기 겹 'weap'은 손(hand)을 축으로 돌림. fl: 불꽃 글자(장마다 흔들림)
    def pose(b, kind, i, n):
        P = {}; a = rest; wx = wy = 0; h = 0; cs = 0
        if kind == 'idle': h = -1 if i in (2, 3, 4) else 0; P['blink'] = i == 5; cs = (0, 0, 1, 1, 0, 0)[i]; wy = h
        elif kind == 'run':
            t = i/8; h = (0, -1, -1, 0, 0, -1, -1, 0)[i]; cs = (2, 2, 3, 2, 2, 3, 2, 2)[i]; P['body'] = lambda c: legs(px3.shift(c, 0, h, lambda x, y, ch: y < waist) if h else c, L, t); wy = h; a = rest+R(4*sn(t))
        elif kind == 'atk':
            a = rest+(-14, -34, 34, 72, 66, 24)[i]; dx = (-1, -2, 1, 2, 2, 1)[i]; k = (-.05, -.09, .06, .10, .08, .02)[i]; cs = (0, -1, 3, 4, 3, 1)[i]; h = (0, -1, 0, 1, 1, 0)[i]
            P['all'] = lambda c: move(shearx(c, k, b.y1-6), dx, 0); wx = (0, -1, 1, 1, 1, 0)[i]
            if 'open' in b.alts and i in (2, 3, 4): P['swap'] = {'head': 'open'}
        elif kind == 'atk2':
            # 둘째 공격: bite 머리를 내밀어 물기·박치기 / cap 갓으로 들이받기 / jump 뛰어올라 배로 깔아뭉개기. 무기는 뒤로 젖혀 둠
            a = rest+(4, 10, 24, 34, 22, 8)[i]; k = (-.07, -.14, .10, .20, .14, .04)[i]; dx = (-1, -3, 3, 7, 5, 1)[i]; by = 0; cs = (0, -1, 3, 5, 3, 1)[i]
            if atk2 == 'jump': by = (1, -3, -9, -6, 0, 0)[i]; k = (0, -.04, .04, .08, .03, 0)[i]; dx = (0, 0, 2, 5, 5, 2)[i]
            P['all'] = lambda c: move(shearx(c, k, b.y1-6), dx, by)
            if atk2 == 'jump' and i in (0, 4): P['squash'] = .86
            if 'open' in b.alts and i in (1, 2, 3): P['swap'] = {'head': 'open'}
        elif kind == 'cast':
            # 시전: 무기를 치켜들었다가 앞으로 내밈
            a = rest+(4, 9, 11, 18, 14, 5)[i]; wy = (-1, -4, -6, -2, -1, 0)[i]; h = (0, -1, -1, 0, 0, 0)[i]; k = (-.02, -.05, -.05, .05, .03, 0)[i]; cs = (0, 1, 2, 3, 2, 1)[i]
            P['all'] = lambda c: shearx(c, k, b.y1-6)
            if 'open' in b.alts and i in (2, 3, 4): P['swap'] = {'head': 'open'}
        elif kind == 'die': return die(i)
        else:
            h = (0, -1, -1, -1, -1, -1, -1, -1, -1, 0)[i]; wy = (0, -1, -2, -3, -3, -3, -3, -2, -1, 0)[i]; cs = (0, 1, 1, 2, 1, 2, 1, 2, 1, 0)[i]
            if 'open' in b.alts and 3 <= i <= 6: P['swap'] = {'head': 'open'}
        if kind in ('idle', 'spec', 'atk') and 'body' not in P and h: P['body'] = lambda c: px3.bob(c, waist) if h < 0 else c
        P['head'] = lambda c: move(c, 0, h)
        if kind == 'atk2' and atk2 != 'jump':
            hx, hy, hr = (-1, -3, 3, 6, 4, 1)[i], (0, -2, 1, 3, 2, 0)[i], (-3, -6, 14, 30, 20, 6)[i] if atk2 == 'cap' else 0
            P['head'] = lambda c: move(rot(c, hr, 16, 12) if hr else c, hx, hy)
        for s in soft: P[s] = lambda c: move(c, 0, h)
        if cape: P[cape] = lambda c: shearx(move(c, 0, 0), -cs*.05, min(y for _, y in c)+3, up=False)
        if wing: P[wing] = lambda c: sheary(move(c, 0, h), (0, .04, .08, .08, .04, 0, -.06, -.1, 0, 0)[i % 10] if kind != 'run' else .1*sn(i/4), max(x for x, _ in c)-4)
        def weap(c):
            if fl: c = {(x+(R(.8*sn(i/3+y*.21)) if v in fl and (x+y) % 2 else 0), y-(1 if v in fl and kind == 'spec' and 2 < i < 8 and (x+i) % 3 == 0 else 0)): v for (x, y), v in c.items()}
            return move(rot(c, a, *hand), wx, wy)
        P['weap'] = weap; P['arm'] = lambda c: move(c, wx, h)
        return P
    return pose

# ── 고블린 왕
GK_CAPE = [
"....CCCCCC........", "...CCCCCCCC.......", "..CCCCCCCCC.......", "..CCCCCCCCC.......", ".CCCCCCCCCC.......", ".CCCCCCCCCC.......", ".CCCCCCCCCC.......", "CCCCCCCCCCC.......", "CCCCCCCCCCC.......", "CCCCCCCCCCCC......", "CCCCCCCCCCCCCCCC..",
"CCCCCCCCCCCCCCCCCC", "CCCCCCCCCCCCCCCCCC", "wwwwwwwwwwwwwwwwww", ".wwwwwwwwwwwwwwww."]
GK_BODY = [
"......vvvGGGGGGGvvv.....",
"....GGvvvGGGGGGGvvvGG...",
"...GGGvvvGYGGGYGvvvGGG..",
"..GGGGvvvGGYoYGGvvvGGGG.",
"..GGGGvvvGGGYGGGvvv.GGG.",
"..GGG.vvvGGGGGGGvvv.....",
"..GGG.vvGGGGGGGGGvv.....",
"..GGG.vGGGGGGGGGGGv.....",
"..YYY.vGGGGGKGGGGGv.....",
"..GGG.LLLLLYYYYLLLL.....",
"..GGGGLLLLLYooYLLLL.....",
"...GG..RRRRYYYYRRR......",
".......RRRRRRRRRRR......",
"......GGGRRRRRRGGGG.....",
"......GGGG.RR..GGGG.....",
"......YYYY.....YYYY.....",
"......GGGG.....GGGG.....",
".....GGGGGG...GGGGGG....",
".....tGtGtG...tGtGtG....",
]
GK_COLLAR = ["..wwwwwwwwwwwwwww..", ".wwwwwwwwwwwwwwwww.", "wwwwwwwwwwwwwwwwwww", "wwww.wwwwwwww.wwwww", ".ww...wwwww....www."]
GK_HEAD = [
"........Y....Y....Y........",
"........YY..YYY..YY........",
"........YYY.YYY.YYY........",
"........YYYYYYYYYYY........",
"........YoYYYoYYYoY........",
"........yyyyyyyyyyy........",
".g.....GGGGGGGGGGGGG.....g.",
".ggg..GGGGGGGGGGGGGGG..ggg.",
"..gggGGGGKKGGGGGGKKGGgggg..",
"..gqqgGGGGKKKGGKKKGGgqqg...",
"...gqgGGGGGeeGGeeGGGgqg....",
"....ggGGGGGGGNNGGGGGgg.....",
"......GGGGGGNNNNGGGG.......",
"......GGGGGGNNNNNGGG.......",
"......GGtGGGGNNNGGtG.......",
"......GGtKKKKKKKKKtG.......",
".......GGKxKKxKKxKG........",
"........GGGGGGGGGG.........",
]
GK_OPEN = GK_HEAD[:14]+["......GGtGKKKKKKKGtG.......", "......GGtKxKmmmKxKtG.......", ".......GGKmmmmmmmKG........", "........GKxmmmmxKG.........", ".........GGGGGGGG.........."]
GK_ARM = ["aaa...", "aaaa..", ".aaaa.", "..aaaa", "..YYaa", "...aaa"]
GK_W = [
".....q.....", "....qq.q...", "..q.qQqq...", "..qqQQQq...", "..qQQQQqq..", "S.SSSSSSS.S", "SSSSSSSSSSS", ".SSkkSkkSS.", "..SkESkES..", "..SkkSkkS..", "..SSSkSSS..", "...SSSSS...", "...SkSkS...", "....YYY....", ".....W.....", ".....W.....", ".....W.....", "....YYY....", ".....W.....", ".....W.....", ".....W.....", ".....W.....", ".....W.....", ".....W.....", ".....W.....", ".....W.....", "....YYY....", ".....Y....."]
GK_HAND = [".aaa", "aaaa", "aaaa"]
GOB = Beast('goblin_king', [('cape', GK_CAPE, -2, 16), ('body', GK_BODY, 0, 14), ('collar', GK_COLLAR, 2, 13), ('head', GK_HEAD, -2, -4), ('arm', GK_ARM, 19, 16), ('weap', GK_W, 19, 5), ('hand', GK_HAND, 22, 21)],
    {'G': ((112, 172, 76),), 'g': ((112, 172, 76),), 'a': ((122, 184, 82),), 'q_': ((0, 0, 0),), 'N': ((134, 194, 90),), 'v': ((128, 84, 56), 'cloth'), 'L': ((96, 62, 44),), 'R': ((190, 48, 52), 'cloth'), 'C': ((178, 40, 50), 'cloth'), 'w': ((226, 228, 240), 'fur light'), 'y': ((206, 146, 48),), 'S': ((234, 226, 202),), 't': ((250, 244, 224),)},
    {'e': (255, 214, 64), 'K': (30, 40, 26), 'k': (56, 40, 50), 'E': (150, 255, 110), 'q': (84, 214, 84), 'Q': (222, 255, 170), 'o': (190, 90, 240), 'x': (250, 246, 226), 'm': (130, 34, 44)},
    biped([(5, 11, 28, 0), (13, 20, 28, .5)], (24, 22), cape='cape', waist=25, fl='qQ', soft=('collar', 'hand')), blink={'e': 'K'}, alt={'open': (GK_OPEN, -2, -4)}, glow='qQE')
_gp = GOB.pose
def gob_pose(b, kind, i, n):
    P = _gp(b, kind, i, n)
    if kind != 'die': P['hand'] = P['arm']
    return P
GOB.pose = gob_pose
# 귀 안쪽 'q'는 불꽃 글자와 겹치므로 살빛 그늘로 바꿈
GOB.layers = [(n, {p: ('N' if v == 'q' and n == 'head' else v) for p, v in c.items()}) for n, c in GOB.layers]; GOB.alts = {k: {p: ('N' if v == 'q' else v) for p, v in c.items()} for k, c in GOB.alts.items()}; GOB.spec['mat'].pop('q_')

# ── 버섯 군주
ML_BODY = [
"........RRRRRRRRRRRR........",
"......RRRRRRRRRRRRRRRR......",
".....rrrRRRRRRRRRRRRrrr.....",
"....rrrrRRRRRRRRRRRRrrrr....",
"...rrrrr.RRRRRRRRRR.rrrrr...",
"...rrrr..RRRRRRRRRR..rrrr...",
"..rrrrr..PPPPYYPPPP..rrrrr..",
"..YYYY...PPPYooYPPP...YYYY..",
"...ss...RRRRRYYRRRRR...ss...",
"........RRRRYYYYRRRR........",
".......RRRRRYYYYRRRRR.......",
".......RRRRRYYYYRRRRR.......",
"......RRRRRRYYYYRRRRRR......",
"......RRRRRRYYYYRRRRRR......",
".....YYYYYYYYYYYYYYYYYY.....",
"......ffff........ffff......",
]
ML_FACE = [
"...SSSSSSSSSSSSSS...",
"...SSSSSSSSSSSSSS...",
"...SKKKSSSSSSKKKS...",
"...SSeeKSSSSKeeSS...",
"...SSSSSSnnSSSSSS...",
"...bbbbbbnnbbbbbb...",
"..bbbbbbbbbbbbbbbb..",
"..bbbbbbKKKKbbbbbb..",
"..bbbbbbbbbbbbbbbb..",
"...bbbbbbbbbbbbbb...",
"...bb.bbbbbbbb.bb...",
"....b.bbbbbbbb.b....",
".......bbbbbb.......",
".......bb.bbb.......",
"........b..b........",
]
ML_CAP = [
".............Y...Y...Y.............",
".............YY.YYY.YY.............",
".............YYYYoYYYY.............",
"...........CCyyyyyyyyyCC...........",
"........CCCCCCCCCCCCCCCCCCC........",
"......CCCCOOOCCCCCCCCCCOOCCCC......",
".....CCCCOOOOOCCCCCCCCOOOOCCCC.....",
"....CCCCCOOOOOCCCOOCCCOOOOCCCCC....",
"...CCCCCCCOOOCCCOOOOCCCOOCCCCCCC...",
"..CCOOCCCCCCCCCCOOOOCCCCCCCCOOCCC..",
"..COOOOCCCCCCCCCCOOCCCCCCCCOOOOCC..",
".CCOOOOCCCCOOCCCCCCCCCCOCCCOOOOCCC.",
".CCCOOCCCCCOOCCCCCCCCCCCCCCCOOCCCC.",
".YYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY.",
"...gGgGgGgGgGgGgGgGgGgGgGgGgGgGg...",
".....gGgGgGgGgGgGgGgGgGgGgGgGg.....",
"...Y....GgGgGgGgGgGgGgGgGgG....Y...",
"...T...........................T...",
]
ML_W = ["...TT......", "..TTTT..w..", "w.TxTTT.ww.", "ww.TTTT..ww", ".w..TT...w.", ".ww.....ww.", "..www.www..", "....www....", ".....w.....", ".....w.....", "....ww.....", "....w......", "....w......", "....ww.....", ".....w.....", ".....w.....", ".....w.....", ".....w.....", "....ww.....", "....w......", "....w......", "....w......", "....w......", "....w......", "....w......"]
MUSH = Beast('mush_lord', [('body', ML_BODY, 4, 16), ('face', ML_FACE, 8, 9), ('head', ML_CAP, 0, -7), ('weap', ML_W, 25, 7), ('hand', ["sss", "sss"], 28, 23)],
    {'C': ((190, 66, 150), 'shine'), 'O': ((250, 222, 226),), 'g': ((206, 180, 176),), 'G': ((168, 140, 144),), 'S': ((244, 226, 204),), 's': ((244, 226, 204),), 'b': ((232, 232, 242), 'fur light'), 'n': ((232, 200, 176),), 'R': ((70, 90, 166), 'cloth'), 'r': ((88, 110, 190), 'cloth'), 'P': ((150, 52, 124),), 'f': ((196, 170, 150),), 'w': ((134, 92, 58),), 'T': ((70, 214, 184), 'shine'), 'y': ((206, 146, 48),)},
    {'e': (40, 170, 150), 'K': (74, 48, 66), 'o': (90, 236, 200), 'x': (236, 255, 248)},
    biped([(9, 14, 31, 0), (21, 27, 31, .5)], (29, 24), waist=24, soft=('face', 'hand'), atk2='cap'), blink={'e': 'K'}, glow='')

# ── 용혈 코볼트
DK_WING = dragonwing(24, 24, (20, 20), (14, 3), [(0, 6), (1, 15), (8, 21)])
DK_TAIL = ["..R.........", ".RRR........", "RRRRR.......", "..R.........", "..RR........", "..RR........", "..RRR.......", "...RRR......", "...RRRRR....", "....RRRRRRRR", ".....RRRRRRR", ".......RRRRR"]
DK_BODY = [
"......RRRRRRR.......",
"....MMMMMMMMMMM.....",
"...MMMMMMMMMMMMMM...",
"..MMMMMMMMMMMMMMMM..",
"..MMMMMMYYMMMMMMMM..",
"..RR.MMYooYMMMM.....",
"..RR.MMYooYMMMM.....",
"..RRRMMMYYMMMMM.....",
"..MMM.MMMMMMMM......",
"..MMM.YYYYYYYYY.....",
"...RR.BBBBBBBBB.....",
"......BBBYBBBBBB....",
".....BBBBYBBBBBB....",
".....RRRBYBBBRRR....",
"....RRRRR..RRRRRR...",
"....RRRRR...RRRRR...",
".....RRRR....RRRR...",
".....MMMM....MMMM...",
".....MMMM....MMMM...",
".....RRRR....RRRR...",
"....RRRRRR..RRRRRR..",
"....tRtRtR..tRtRtR..",
]
DK_HEAD = [
".h....h..........",
".hh...hh.........",
"..hh..hhh........",
"..hhh..hhh.......",
"...hhh.hhhRR.....",
"....RhhRhhRRRR...",
"...RRRRRRRRRRRR..",
"..RRRRRRKKKRRRRRR.",
".rRRRRRRReeKRRRRRR",
".rRRRRRRRRRRRRRKRR",
"rrRRRRRRRRRRRRRRRR",
".rRRRRRRKKKKKKKKK.",
"rrRRRRbbbbxbbxbx..",
".rRRRbbbbbbbbbb...",
"..RRRbbbbb........",
"..RRRRbb..........",
"...RRRR...........",
]
DK_OPEN = DK_HEAD[:9]+[
".rRRRRRRRRRRRRRKRR",
"rrRRRRRRRKKRRRRRR.",
".rRRRRRRmmmxmmxm..",
"rrRRRRbbmqqmmm....",
".rRRRbbbbmqmmmx...",
"..RRRbbbbbbxbbb...",
"..RRRRbbbbbbb.....",
"...RRRR..........."]
DK_W = [".....q.....", "....qq.....", "....qQq....", "...qQQq....", "...qIIq....", "....II.....", "...IIII....", "...IIIIIII.", ".I.IIIIIIII", "III.II.IIII", "IIIIIIIIII.", ".II.II.III.", "....YY.....", "....WW....."]+["....W......"]*20
DRAG = Beast('dragon_kobold', [('fwing', [r.replace('v', 'z').replace('u', 'Z').replace('U', 'Z') for r in DK_WING], -2, -8), ('tail', DK_TAIL, -9, 16), ('wing', DK_WING, -12, -4), ('body', DK_BODY, 0, 9), ('head', DK_HEAD, 5, -8), ('weap', DK_W, 19, -5), ('arm', ["MMM..", "MMMM.", ".MMMM", "..RRR", "..RRR"], 17, 12)],
    {'R': ((206, 74, 48), 'scale'), 'r': ((150, 44, 52),), 'b': ((240, 196, 118),), 'h': ((226, 212, 182),), 'M': ((128, 140, 166), 'shine metal'), 'B': ((58, 88, 158), 'cloth'), 'v': ((176, 60, 46),), 'u': ((218, 104, 72), 'flat'), 'U': ((196, 84, 64), 'flat'), 'z': ((120, 38, 44),), 'Z': ((146, 56, 52), 'flat'), 't': ((240, 230, 204),)},
    {'e': (255, 226, 80), 'K': (50, 18, 24), 'o': (255, 150, 60), 'x': (255, 252, 240), 'q': (255, 122, 36), 'Q': (255, 232, 120), 'm': (120, 24, 36)},
    biped([(3, 9, 24, 0), (11, 18, 24, .5)], (22, 16), wing='wing', waist=20, fl='qQ', rest=8), blink={'e': 'K'}, alt={'open': (DK_OPEN, 5, -8)}, glow='qQ')
_dp = DRAG.pose
def drag_pose(b, kind, i, n):
    P = _dp(b, kind, i, n)
    if kind != 'die': P['fwing'] = P['wing']; P['tail'] = lambda c: sheary(c, (.08*sn(i/6) if kind != 'atk' else (.1, .15, -.1, -.15, -.1, 0)[i]), 2)
    return P
DRAG.pose = drag_pose

# ── 개구리 왕
FK_CAPE = ["....CCCCCC....", "...CCCCCCCC...", "..CCCCCCCCC...", ".CCCCCCCCCC...", ".CCCCCCCCCC...", "CCCCCCCCCCC...", "CCCCCCCCCCC...", "CCCCCCCCCCCC..", "CCCCCCCCCCCC..", "CCCCCCCCCCCCC.", "CCCCCCCCCCCCCC", "ffffffffffffff", "ffffffffffffff"]
FK_BODY = [
"....GGGGGGGGGGGGGGGG....",
"..GGGbbbbbbbbbbbbbGGGG..",
".GGGbbbbbbbbbbbbbbbGGGG.",
".GGGbbbbbbbbbbbbbbbGGGG.",
"GGG.bbbbbbbbbbbbbbb.GGG.",
"GGG.bbbbbbbbbbbbbbb.....",
"GGG.YYYYYYYooYYYYYY.....",
".GG.yyyyyyYooYyyyyy.....",
"..aaaabbbbbbbbbbaaaa....",
".aaaaaabbbbbbbbaaaaaa...",
".aaaaaaabbbbbbaaaaaaa...",
".aaaaaaa......aaaaaaa...",
"..aaaaa........aaaaa....",
".aaaaaaaa....aaaaaaaaa..",
"aa.aa.aaa....aa.aaa.aaa.",
]
FK_COLLAR = ["...fffffffffffffffff...", ".ffffkfffffkfffffkffff.", "fffffffffffffffffffffff", ".fffffkfffooofffkfffff.", "....ffffffooofffffff...", "...........o..........."]
FK_HEAD = [
"............Y..Y..Y............",
"............YY.Y.YY............",
"............YYYYYYY............",
".....EEEE...YoYoYoY...EEEE.....",
"....EwwwwE..yyyyyyy..EwwwwE....",
"....EwKKwEGGGGGGGGGGGEwKKwE....",
"....EwKKwEGGGGGGGGGGGEwKKwE....",
"....EEwwEEGGGGGGGGGGGEEwwEE....",
"....GEEEEGGGGGGGGGGGGGEEEEG....",
"...GGGGGGGGGGGKGGKGGGGGGGGGG...",
"...GGGGGGGGGGGGGGGGGGGGGGGGG...",
"..GppGGGGGGGGGGGGGGGGGGGGGppG..",
"..GKKGGGGGGGGGGGGGGGGGGGGGKKG..",
"..bbbKKKKKKKKKKKKKKKKKKKKKbbb..",
"...bbbbbbbbbbbbbbbbbbbbbbbbb...",
"....bbbbbbbbbbbbbbbbbbbbbbb....",
"......bbbbbbbbbbbbbbbbbbb......",
]
FK_OPEN = FK_HEAD[:12]+["..GKKKKKKKKKKKKKKKKKKKKKKKKKG..", "..bbKmmmmmmmPPPPPPmmmmmmmKbb..", "...bbKmmmmPPPPPPPPPPmmmmKbb...", "....bbbKKKKPPPPPPPPKKKKbbb....", "......bbbbbbbbbbbbbbbbbbb......"]
FK_W = ["...P.P.P...", "..PPPPPPP..", ".PPPPPPPPP.", ".PPpPPPpPP.", "PPPpPPPpPPP", ".PPPpPpPPP.", "..PPPQPPP..", "...lllll...", ".....Y.....", ".....Y..ll.", ".....Yllll.", ".....Ylll..", ".ll..Y.....", ".lllYY.....", "..llY......"]+[".....Y....."]*13+["....YYY...."]
FROG = Beast('frog_king', [('cape', FK_CAPE, -3, 15), ('body', FK_BODY, 2, 14), ('collar', FK_COLLAR, 3, 11), ('head', FK_HEAD, -1, -4), ('weap', FK_W, 25, 0), ('hand', ["GGGGG.", "GGGGGG", "..GGGG"], 25, 17)],
    {'G': ((88, 176, 78),), 'E': ((104, 194, 88),), 'a': ((78, 160, 72),), 'b': ((240, 228, 158),), 'C': ((112, 60, 172), 'cloth'), 'f': ((228, 228, 242), 'fur light'), 'P': ((246, 130, 176), 'shine'), 'l': ((78, 156, 74),), 'y': ((206, 146, 48),)},
    {'w': (255, 214, 92), 'K': (34, 40, 28), 'k': (60, 50, 62), 'o': (226, 52, 72), 'p': (246, 150, 150), 'm': (120, 30, 48), 'Q': (255, 236, 130)},
    biped([(2, 10, 25, 0), (15, 24, 25, .5)], (29, 18), cape='cape', waist=24, soft=('collar', 'hand'), atk2='jump'), blink={'w': 'E', 'K': 'K'}, alt={'open': (FK_OPEN, -1, -4)})
def fr_pose(f):
    def pose(b, kind, i, n):
        P = f(b, kind, i, n)
        if P.get('blink') and kind != 'die': P['blink'] = False; P['head'] = (lambda g: lambda c: g({(x, y): ('K' if y == 2 and v in 'wK' else 'E' if y in (0, 1, 3) and v in 'wK' else v) for (x, y), v in c.items()}))(P['head'])
        return P
    return pose
FROG.pose = fr_pose(FROG.pose)
for B in (MUSH, FROG): B.pose = (lambda f: lambda b, k, i, n: (lambda P: P if k == 'die' else {**P, 'hand': P['arm']})(f(b, k, i, n)))(B.pose)
if __name__ == '__main__':
    import big1
    stand([big1.FENRIR, big1.MOON, big1.BASIL, big1.MOUNT, GOB, MUSH, DRAG, FROG], '/home/claude/work/b2.png', k=7); contact([big1.FENRIR, big1.BASIL, GOB, MUSH, DRAG, FROG], '/home/claude/work/b2c.png')
