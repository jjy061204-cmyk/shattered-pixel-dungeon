# 진화형 4성 1배 도트 1: 펜리르·달빛 뿔토끼·산악 거북·바실리스크
from big import *
def quad(head='head', tail='tail', mane=None, wing=None, L=(), amp=2, bite=True, pt=(8, 12), howl=2, rear=.10, px=8, atk2='claw'):
    # 네발짐승 공용 자세: 숨쉬기 → 다리 엇갈려 걷기 → 뒤로 움츠렸다 앞으로 물기 → 고개 들기
    def pose(b, kind, i, n):
        P = {}
        def tl(k): return lambda c: sheary(c, k, pt[0])
        up = lambda y0: (lambda c: px3.shift(c, 0, -1, lambda x, y, ch: y < y0))
        if kind == 'idle':
            u = -1 if i in (2, 3, 4) else 0; P[tail] = tl((0, .06, .12, .12, .06, 0)[i]); P[head] = lambda c: move(c, 0, u if i != 2 else 0)
            if mane: P[mane] = lambda c: move(c, 0, u)
            if wing: P[wing] = lambda c: move(c, 0, u)
            P['blink'] = i == 5
        elif kind == 'run':
            t = i/8; by = (0, -1, -1, 0, 0, -1, -1, 0)[i]; g = lambda c: move(c, 0, by); hb = (0, 0, -1, -1, 0, 0, -1, -1)[i]
            for k in (head, mane): 
                if k: P[k] = lambda c: move(c, 1, hb)
            P[tail] = lambda c: move(sheary(c, -.12+.10*sn(t), pt[0]), 0, by)
            if wing: P[wing] = lambda c: move(c, 0, hb)
            P['body'] = lambda c: legs(c, L, t, amp); P['far'] = lambda c: legs(c, L, t+.5, amp)
        elif kind == 'atk':
            dx = (-1, -2, 2, 4, 3, 1)[i]; k = (rear*.5, rear, -.02, -rear*.5, -rear*.3, 0)[i]; hx = (0, -1, 1, 2, 1, 0)[i]; hy = (0, -1, 0, 2, 1, 0)[i]
            P['all'] = lambda c: move(sheary(c, k, px, 1) if k < 0 else sheary(c, -k, px, 1), dx, 0)
            P[head] = lambda c: move(c, hx, hy); P[tail] = tl((0, .1, -.15, -.2, -.1, 0)[i])
            if mane: P[mane] = lambda c: move(c, R(hx/2), R(hy/2))
            if wing: P[wing] = lambda c: sheary(c, (0, -.12, .1, .2, .1, 0)[i], 14)
            if bite and i in (1, 2): P['swap'] = {head: 'open'}
        elif kind == 'atk2':      # 앞발을 들어 할퀴거나 뒷발로 뛰어 덮침
            by = (0, -2, -6, -4, 0, 0)[i] if atk2 == 'jump' else 0; dx = (-1, -2, 2, 5, 3, 1)[i]; k = (rear*.6, rear*1.3, rear*.8, -rear*.5, -rear*.2, 0)[i] if atk2 != 'jump' else (0, .05, .05, -.06, 0, 0)[i]
            P['all'] = lambda c: move(sheary(c, k, px, 1), dx, by); P[tail] = tl((.1, .2, .25, -.2, -.1, 0)[i]); P[head] = lambda c: move(c, (0, -1, 0, 1, 1, 0)[i], (0, 1, 1, 1, 0, 0)[i])
            if L and atk2 == 'claw':
                x0, x1, y0, _ = L[-1]; q = (0, -2, 3, 5, 2, 0)[i]; e = (0, -5, -6, -1, 0, 0)[i]
                P['body'] = lambda c: {**{p: v for p, v in c.items() if not (x0 <= p[0] <= x1 and p[1] >= y0)}, **{(x+R(q*(y-y0+1)/6), y+R(e*min(1, (y-y0+1)/4))): v for (x, y), v in c.items() if x0 <= x <= x1 and y >= y0}}
            if wing: P[wing] = lambda c: sheary(c, (0, -.3, .1, .4, .2, 0)[i], 14)
        elif kind == 'cast':
            h = (0, -1, -2, 0, 1, 0)[i]; P[head] = lambda c: move(c, (0, -1, -1, 2, 1, 0)[i], h); P[tail] = tl((0, .1, .2, .1, 0, 0)[i])
            if mane: P[mane] = lambda c: move(c, 0, R(h/2))
            if wing: P[wing] = lambda c: sheary(c, (0, -.15, -.25, .2, .1, 0)[i], 14)
            if 'open' in b.alts and i in (2, 3, 4): P['swap'] = {head: 'open'}
        elif kind == 'die': P = die(i)
        else:
            u = (0, 1, 1, 1, 1, 1, 1, 1, 1, 0)[i]; h = -howl if 2 <= i <= 7 else -1 if u else 0
            P[head] = lambda c: move(c, -1 if h == -howl else 0, h); P[tail] = tl((0, .06, .12, .18, .12, .06, .12, .18, .1, 0)[i])
            if mane: P[mane] = lambda c: move(c, 0, -1 if u else 0)
            if wing: P[wing] = lambda c: sheary(c, (0, -.08, -.16, -.2, -.1, -.2, -.1, -.2, -.1, 0)[i], 14)
            if bite and 3 <= i <= 6: P['swap'] = {head: 'open'}
            P['glow'] = u
        return P
    return pose

# ── 펜리르: 검푸른 몸, 서릿빛 갈기, 목의 끊어진 사슬
FEN_TAIL = [
"....t........",
"...tt..t.....",
"t.ttT.tt.....",
"ttTTTttT.....",
".tTTTTTTB....",
"tTTTTTTBBB...",
".ttTTTBBBBB..",
"..tTTBBBBBB..",
".tt.tTBBBB...",
"....t.tBB....",
]
FEN_FAR = [
"....BBB............BB.....",
"....BBBB...........BBB....",
".....BBB...........BBB....",
"......BB...........BBB....",
".....BBB...........BB.....",
".....BB............BB.....",
".....BB............BB.....",
"....BBBB..........BBBB....",
"....kkkk..........kkkk....",
]
FEN_BODY = [
"......mm...m..mm...........",
".....mmmm.mmmmmmm..........",
"...BBBBmmmBBmmmBBBB........",
"..BBBBBBBBBBBBBBBBBBB......",
".BBBBBBBBBBBBBBBBBBBBB.....",
".BBBooBBBoBBBBBBBBBBBB.....",
".BBBBoBBooBBBoBBBBBBBB.....",
".BBBBooBBoBBooBBBBBBBB.....",
".BBBBBoBBBBBBoBBBBBBBB.....",
".BBBBBBBBBBBBBBBBBBBB......",
".BBBBBBbbbbbbbbBBBBBB......",
".BBBBB...bbb...BBBBBB......",
"..BBBB..........BBBB.......",
"..BBBBB.........BBBB.......",
"...BBBB..........BBB.......",
"....BBB..........BBB.......",
"...BBB...........BBB.......",
"...IIII.........IIIII......",
"...BBB...........BBB.......",
"..BBBBB.........BBBBB......",
"..kkkkk.........kkkkk......",
]
FEN_MANE = [
"......m...m......",
"...m..mm.mmm.....",
"...mm.mmmmmmm....",
"....mmmmmmmmmm...",
".mm.mmmmmmmmmmm..",
"..mmmmmmmmmmmmm..",
"...mmmmmmmmmmmmm.",
"mmmmmmmmmmmmmmmm.",
".mmmmmmmmmmmmmmm.",
"..mmmmmmmmmmmmmm.",
".mmmmmmmmmmmmmmm.",
"mm.mmmmmmmmmmmm..",
"..mmmmmmmmmmmmI..",
".mm.mmmmmmmIII...",
"....mmmmIIImm....",
"...mm.mmmmImm....",
"......mm.mIIm....",
".....mm...mI.....",
"..........II.....",
".........II......",
]
FEN_HEAD = [
"...F......F.....",
"...FF....FF.....",
"...FFF...FfF....",
"...FfFF..FffF...",
"....FffFFFffF...",
"...FFfFFFFFFFF..",
"..FFFFFFFFFFFFF.",
".FFFFFFFFKKKFFF...",
".FFFFFFFFFeeKFFFF.",
".FFFFFFFFFFFFFFFFNN",
".FFFFFwwFFFFFFFFFNN",
"..FFFwwwwwwwwwwwww.",
"..FFFwwwwKKKKKKKK..",
"...FFwwwwwxwwxww...",
"....FFwwwwwwww.....",
"......Fwww.........",
]
FEN_OPEN = [
"...F......F.....",
"...FF....FF.....",
"...FFF...FfF....",
"...FfFF..FffF...",
"....FffFFFffF......",
"...FFfFFFFFFFFFFNN.",
"..FFFFFFFFFFFFFFFNN",
".FFFFFFFFKKKFFFFFw.",
".FFFFFFFFFeeKwwww..",
".FFFFFFFFFFwwwwww..",
".FFFFFwwFFwrxrrx...",
"..FFFwwwwwrrrrr....",
"..FFFwwwwwrrrrx....",
"...FFwwwwwxrrxw....",
"....FFwwwwwwww.....",
"......Fwwwww.......",
]
FENRIR = Beast('fenrir', [('tail', FEN_TAIL, -6, 5), ('far', [r.replace('B', 'j').replace('k', 'J') for r in FEN_FAR], 7, 17), ('body', FEN_BODY, 2, 6), ('mane', FEN_MANE, 12, 0), ('head', FEN_HEAD, 21, -4)],
    {'B': ((76, 90, 142), 'fur'), 'T': ((76, 90, 142), 'fur'), 't': ((196, 220, 244), 'fur'), 'm': ((196, 220, 244), 'fur'), 'F': ((88, 104, 158), 'fur'), 'f': ((150, 170, 214),), 'w': ((176, 194, 226), 'fur'), 'j': ((52, 62, 104),), 'J': ((34, 38, 66),), 'b': ((56, 66, 110),), 'k': ((44, 50, 84),), 'N': ((34, 34, 52),), 'I': ((168, 176, 196), 'shine')},
    {'e': (120, 236, 255), 'K': (24, 26, 46), 'o': (96, 220, 255), 'x': (255, 255, 255), 'r': (170, 44, 66)}, quad(mane='mane', L=[(3, 9, 17, 0), (16, 24, 17, .5)], pt=(3, 10)), blink={'e': 'K'}, alt={'open': (FEN_OPEN, 21, -4)}, glow='o')

# ── 달빛 뿔토끼: 흰 털, 밤하늘 안장 천과 초승달, 수정 뿔
MR_TAIL = ["...VV.....", "..VVVV....", "..VsVV....", ".VVVVV....", "VVVVVVV...", "VsVVVVVV..", "VVVVVsVV..", ".VVVVVVV..", "..VVsVV...", "...VVV...."]
MR_FAR = ["....HHH........HH....", "....HHHH.......HHH...", ".....HHH.......HHH...", ".....HH.........HH...", "....HHH.........HH...", "...HHHHHH......HHHH.."]
MR_BODY = [
"......HHHHHHH...........",
"....HHHHHHHHHHHHHHH.....",
"...HHHHHHHHHHHHHHHHH....",
"..HHHHHHHHHHHHHHHHHHH...",
".HHHHHHHHHHHHHHHHHHHH...",
".HHHHHHHHHHHHHHHHHHHH...",
"HHHHHHHHHHHHHHHHHHHHH...",
"HHaaaaaHHHHHHHHHHHHH....",
"HaaaaaaaHHHHHHHHHHH.....",
"aaaaaaaaaHHHHHHHHHH.....",
"aaaaaaaaaHHbbbHHHHH.....",
"aaaaaaaaa.....HHHH......",
".aaaaaaa......HHHH......",
"..aaaaa.......HHH.......",
"...aaa........HHH.......",
"..aaaaaaa....HHHHH......",
".aaaaaaaaa...HHHHHH.....",
]
MR_CLOTH = [
".VVVVVVVV....",
"VVVVVVVVVV...",
"VVsVVVyyVV...",
"VVVVVyyVVVV..",
"YVVVVyyVVsV..",
"YYVsVVyyyVY..",
".YYVVVVVYY...",
"...YYYYYY....",
]
MR_HEAD = [
"...HH.....HH.....O...",
"...HHH....HHH....OO..",
"...HhHH...HhH..O.OO..",
"....HhH...HhHH.OOO.O.",
"....HhHH..HhhH..OOOO.",
"....HhhH...HhH..OOO..",
".....HhHH..HhH.OOO...",
".....HHhH.HHhH.OO....",
"......HhH.HhHHOO.....",
"......HHHHHHHYYH.....",
".....HHHHHHHHHYHH....",
"....HHHHHHHHHHHHHH...",
"....HHHHHHHKKKHHHH...",
"....HHHHHHHeeKHHHHH..",
"....HHHHHHHexKHHHHnn.",
"....HHHHHHHHHHHHHHH..",
"....HHHHHHppHHHHHH...",
".....HHHHHHHHHHKK....",
"......HHHHHHHHH......",
".....HHHHHHHH........",
"....HHHHHHHHH........",
"....HH.HHH.HH........",
".......HH............",
]
MOON = Beast('moon_rabbit', [('tail', MR_TAIL, -7, 6), ('far', MR_FAR, 4, 16), ('body', MR_BODY, 0, 5), ('cloth', MR_CLOTH, 7, 5), ('head', MR_HEAD, 11, -14)],
    {'H': ((226, 224, 238), 'fur light'), 'a': ((232, 230, 244), 'fur light'), 'b': ((186, 180, 208),), 'h': ((244, 164, 190),), 'V': ((86, 72, 176),), 'O': ((150, 206, 255), 'shine'), 'Y': ((236, 190, 70), 'shine')},
    {'e': (140, 84, 236), 'K': (44, 34, 78), 'n': (232, 118, 156), 'p': (252, 190, 212), 's': (255, 244, 176), 'y': (250, 208, 84)}, quad(mane='cloth', L=[(0, 9, 19, 0), (12, 19, 17, .5)], bite=False, pt=(-1, 10), howl=1, atk2='jump'), blink={'e': 'K', 'x': 'H'}, alt={}, waist=14)

# ── 산악 거북: 등 위의 설산·숲·폭포
MT_TAIL = ["......HH", "..HHHHHH", "HHHHHHH.", ".HHHH..."]
MT_FAR = ["....HHHHH..............HHHHH....", "....HHHHH..............HHHHH....", "....HHHHHH.............HHHHHH...", "....kkkkkk.............kkkkkk..."]
MT_MT = [
".................X................",
"................xXX...............",
"...............xxxXX..............",
"...............xxxXX..............",
"...............xxXXXX.............",
".............xxxxxXXXX............",
"............xxSxxxxvXX............",
"............SxsxxSSuXsX...........",
"......X.....SSSSxSzuXss...........",
".....xXX...SSSSSSSszvsss....X.....",
".....xxXX.SSSSSSSSSzussss..xXX....",
"....xxxXXsSSSSSSSSSzuvzss.xSxXX...",
"...SxxzsXSSsSSSSSSSzvusszsxSxXss..",
"..SSSxzzSSSSSsSSSSSzzuvssszSzXsss.",
"..SSSSSSSSSSSSSsSSSzsuussssszzzss.",
"..SSSSSSSSSSSSSSSsSzzvvsssssSzsszs",
".SSsSSzSSSSSSSSSSSSszuusssssSzssss",
"SSSSSsSSsSSSSSSSSSSzzuvzssssszssss",
]
MT_TREES = [
"........................................",
"........................................",
"........t...............................",
".......ttT..............................",
".......tTd.........................t....",
"......ttTTd.......................ttT...",
".......tTd.....................t..tTd...",
"......ttTTd...................ttTttTTd..",
"...t.tttTTdd..................tTd.tTd...",
"..ttT.ttTTd..................ttTTttTTd..",
"..tTdttTTTdd..................tTtttTTdd.",
".ttTttTTTTddd................tTTdttTTd..",
"..tTd..www..................ttTTttTTTdd.",
".tTTdd.........................ttTTTTddd",
"ttTTTdd...........................www...",
"...w....................................",
]
MT_SHELL = [
".....................................",
"............hhhhhhhhuvhhh............",
".........hhhggggGggguuGgghhh.........",
".......hhgggfGgGogGgvvoggfgghh.......",
".....hhGgggGgPGPPGogGuuGgGgggGhh.....",
"....hggOggGoGPPPPPoGOuvOgoGgGPfgh....",
"...hggGOGgOOPPPPPPPOOvuOGPPGPPgGgh...",
"...gGgOOOGOOPPPPPPoOOuvOOPPPPPGogG...",
"..hgoGOOOOOOoPPPPPoOOuuOoPPPPPPogoh..",
".hGGoooOOOOooPPPPPoOOOvvooPPPPooGogh.",
".goPPPoOOOOOoPPPPPoOOOuuoPPPPPoOOOGG.",
".GPPPPoOOOOOPPPPPPPOOOuvOPPPPPoOOOOo.",
"hoPPPPPOOOOOOPPPPPPOOOvuOPPPPPPOOOOoh",
"ooPPPPPOOOOOoPPPPPoOuvuvuPPPPPOOOOOoo",
"oUUoUUUoUUUoUUUoUUUoUUUoUUUoUUUoUUUoo",
".UUoUUUoUUUoUUUoUUUoUUUoUUUoUUUoUUUo.",
"..bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb..",
"...bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb...",
]
MT_LEGS = [
".HHHHHH...............HHHHHH....",
"HHHHHHHH.............HHHHHHHH...",
"HHHHHHHH.............HHHHHHHH...",
"HHHHHHHH.............HHHHHHHH...",
"HHHHHHHH.............HHHHHHHH...",
"HHHHHHHHH............HHHHHHHHH..",
"kKkkKkkKk............kKkkKkkKk..",
]
MT_HEAD = [
".....k..k......",
".....kk.kk.....",
"......HHHHH....",
"....HHHHHHHHH..",
"...HHHHHKKHHHH.",
"..HHHHHHeKHHHHk",
".HHHHHHHHHHHHkk",
"HHHHHHHHHHHHHkk",
"HHHHHHHHKKKKKK.",
"HHHHHHHHHHHHH..",
"HHHHHHHllHl....",
".HHHHH.lllll...",
"..HHH...lll....",
".........l.....",
]
def mt_pose(b, kind, i, n):
    q = quad(L=[(0, 9, 26, 0), (20, 30, 26, .5)], amp=1, bite=False, pt=(1, 24), howl=1, rear=.0)(b, kind, i, n)
    if kind == 'run':
        by = (0, -1, -1, 0, 0, -1, -1, 0)[i]
        for k in ('mount', 'trees', 'shell'): q[k] = lambda c: move(c, 0, by)
        q['legs'] = lambda c: legs(c, [(0, 9, 24, 0), (20, 31, 24, .5)], i/8, 2); q['far'] = lambda c: legs(c, [(3, 11, 24, .5), (22, 33, 24, 0)], i/8, 2)
    if kind in ('idle', 'spec'):
        u = -1 if (i in (2, 3, 4) if kind == 'idle' else 1 <= i <= 8) else 0
        for k in ('mount', 'trees', 'shell'): q[k] = lambda c: move(c, 0, u)
        q['head'] = lambda c: move(c, 0 if kind == 'idle' else (0, 1, 2, 2, 2, 2, 2, 1, 0, 0)[i], u if kind == 'idle' else (0, 0, -1, -2, -2, -2, -1, -1, 0, 0)[i])
    if kind == 'atk': q['head'] = lambda c: move(c, (-1, -3, 1, 4, 3, 1)[i], (0, 0, 0, 1, 1, 0)[i])
    if kind == 'atk2':        # 앞몸을 들었다가 내리찍음
        rk = (.05, .13, .16, -.04, -.02, 0)[i]; q = {'all': lambda c: move(sheary(c, -rk, 6, 1), (0, -1, 0, 1, 1, 0)[i], 0), 'head': lambda c: move(c, 0, (0, -1, -1, 1, 1, 0)[i])}
    # 폭포 물결: u 칸이 장마다 밝고 어두운 물빛으로 바뀜
    if kind != 'die':
        for k in ('mount', 'shell'):
            f = q.get(k, lambda c: c); q[k] = (lambda f: lambda c: {(x, y): ('v' if v == 'u' and (y+i) % 3 == 0 else v) for (x, y), v in f(c).items()})(f)
    return q
MOUNT = Beast('mountain_turtle', [('tail', MT_TAIL, -5, 19), ('far', MT_FAR, 3, 23), ('mount', MT_MT, 1, -9), ('trees', MT_TREES, -2, -2), ('shell', MT_SHELL, 0, 6), ('legs', MT_LEGS, 1, 20), ('head', MT_HEAD, 30, 10)],
    {'H': ((116, 152, 82), 'scale'), 'k': ((222, 208, 172),), 'O': ((166, 126, 82), 'shine'), 'P': ((150, 110, 72), 'shine'), 'U': ((178, 142, 90),), 'b': ((214, 190, 128),), 'g': ((104, 166, 68), 'leaf'), 'l': ((56, 112, 66), 'leaf')},
    {'o': (70, 50, 44), 'x': (246, 250, 255), 'X': (178, 196, 226), 'S': (158, 150, 148), 's': (108, 102, 110), 'z': (82, 78, 90), 'G': (58, 106, 50), 'h': (160, 214, 96), 'f': (255, 214, 226), 't': (96, 160, 92), 'T': (54, 112, 70), 'd': (32, 74, 58), 'w': (92, 62, 42), 'u': (110, 192, 244), 'v': (216, 242, 255), 'e': (255, 206, 70), 'K': (40, 56, 32)}, mt_pose, blink={'e': 'H'})

# ── 바실리스크: 볏 왕관·용 날개·뱀 꼬리
BA_WING = dragonwing(26, 26, (22, 22), (15, 3), [(0, 5), (1, 15), (8, 22)])
BA_TAIL = [
"..tt..........",
"..ttt.........",
".t.BB.........",
"..BB..........",
".BB...........",
".BB..t........",
".BBB.tt..t....",
"..BBBBBttt....",
"...BBBBBBBBBB.",
".....BBBBBBBBB",
".......BBBBBBB",
]
BA_FAR = ["..yy......", "..yy......", "..yyy.....", "...yy.....", "...yy.....", ".yyyyyy...", ".y..y..y.."]
BA_BODY = [
".........BBBBBB...",
".......BBBBBBBBB..",
"......BBBBBBBBBcc.",
".....BBBBBBBBBccc.",
"....BBBBBBBBBcccc.",
"...BBBBBBBBBBcccc.",
"..BBBBBBBBBBccccc.",
"..BBBBBBBBBBcccc..",
"..BBBBBBBBBcccc...",
"...BBBBBBBBccc....",
"....BBBBBBBB......",
".....BBBBB........",
"......yyy.........",
".......yy.........",
".......yyy........",
"........yy........",
"........yy........",
"......yyyyyy......",
"......y..y..y.....",
]
BA_NECK = [
"....nnnnn....",
"...nnnnnnn...",
"..nnnnnnnnn..",
".nnnnnnnnnnn.",
".nnNnnNnnNnn.",
"nnNnnNnnNnnNn",
"nNnnNnnNnnNn.",
".nnNn.nNn.nn.",
"..n...n....n.",
]
BA_HEAD = [
".....r...r........",
"..r..rr.rr..r.....",
"..rr.rrrrr.rr.....",
"...rrrrrrrrr......",
"...YYYoYYYYY......",
"..HHHHHHHHHHH.....",
"..HHHHHKKKHHyy....",
"..HHHHHeeKHyyyyy..",
"..HHHHHexKHyyyyyy.",
"..HHHHHHHHyyyyyyy.",
"..HHHHHHHHKKKKyy..",
"...HHHHHHHyyy.yy..",
"....HHHHHrr.......",
".....HHHHrrr......",
"......HH.rr.......",
]
BA_OPEN = [
".....r...r........",
"..r..rr.rr..r.....",
"..rr.rrrrr.rr.....",
"...rrrrrrrrr......",
"...YYYoYYYYY..yy..",
"..HHHHHHHHHHyyyyy.",
"..HHHHHKKKHyyyyy..",
"..HHHHHeeKHyyy....",
"..HHHHHexKHKK.....",
"..HHHHHHHHKmmK....",
"..HHHHHHHHKKKyy...",
"...HHHHHHHyyyy....",
"....HHHHHrr.......",
".....HHHHrrr......",
"......HH.rr.......",
]
BASIL = Beast('basilisk', [('fwing', [r.replace('v', 'z').replace('u', 'Z').replace('U', 'Z') for r in BA_WING], 0, -13), ('tail', BA_TAIL, -8, 9), ('far', BA_FAR, 12, 21), ('body', BA_BODY, 3, 9), ('mane', BA_NECK, 11, 7), ('head', BA_HEAD, 12, -8), ('wing', BA_WING, -9, -9)],
    {'B': ((62, 138, 88), 'scale'), 'H': ((74, 152, 94),), 'c': ((222, 206, 128), 'scale'), 't': ((156, 92, 200),), 'v': ((142, 84, 190),), 'u': ((206, 78, 92), 'flat'), 'U': ((182, 62, 86), 'flat'), 'z': ((100, 58, 140),), 'Z': ((132, 44, 72), 'flat'), 'n': ((240, 196, 74), 'fur'), 'N': ((206, 150, 48),), 'r': ((222, 52, 60), 'shine'), 'y': ((246, 178, 58),), 'Y': ((252, 216, 100), 'shine')},
    {'e': (244, 96, 216), 'K': (28, 40, 32), 'o': (230, 70, 160), 'm': (150, 40, 60)}, None, blink={'e': 'H', 'x': 'H'}, alt={'open': (BA_OPEN, 12, -8)})
def ba_pose(b, kind, i, n):
    q = quad(mane='mane', wing='wing', L=[(8, 18, 21, .5)], amp=3, pt=(4, 16), px=6, rear=.06)(b, kind, i, n)
    if kind == 'run': q['far'] = lambda c: legs(c, [(10, 22, 21, 0)], i/8, 3)
    f = q.get('wing')
    if f: q['fwing'] = f
    return q
BASIL.pose = ba_pose
if __name__ == '__main__':
    stand([FENRIR, MOON, MOUNT, BASIL], '/home/claude/work/b1.png'); contact([FENRIR, MOON, MOUNT, BASIL], '/home/claude/work/b1c.png')
