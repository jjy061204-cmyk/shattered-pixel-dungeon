# 진화형 4성 1배 도트 3: 요정 여왕·대지의 정령왕·고대 트렌트·오로라 반딧불
from big import *
# ── 요정 여왕
FQ_WL = [
".ccc...........", "cCCCcc.........", "cCCCCCcc.......", "cCxCCCCCc......", "cCCCppCCCc.....", ".cCCpppCCCc....", ".cCCppppCCCc...", ".cCxpppppCCc...", "..cCCppppCCCc..", "..cCCpppppCCc..", "...cCCppppCCCc.", "...cCxCpppCCCc.", "....cCCCppCCCCc", ".....ccCCCCCCCc", ".......ccccCCCc", "......qqqqqqqqq", ".....qPPPPPPPPq", "....qPPPPPPPPq.", "....qPxPPcPPPq.", "....qPPPccPPq..", "...qPPPPcPPPq..", "...qPxPPPPPq...", "...qPPPPPqq....", "....qPPPq......", ".....qPq.......", "......q........"]
FQ_WR = mirror(FQ_WL, 15)
FQ_HAIR = ["..hhhhhhhhhhh..", ".hhhhhhhhhhhhh.", ".hhhhhhhhhhhhh.", ".hhhhhhhhhhhhh.", ".hhhhhhhhhhhhh.", "hhhhhhhhhhhhhhh", "hhhhhhhhhhhhhhh", "hhhhhhhhhhhhhhh", "hhhhhhhhhhhhhhh", "hhhh.......hhhh", "hhhh.......hhhh", "hhhh.......hhhh", ".hhh.......hhh.", ".hhh.......hhh.", ".hh.........hh.", "..h.........h.."]
FQ_BODY = [
"....FFFFF....", "..P.FFFFF.P..", ".PPPDDyDDPPP.", ".FPDDDDDDDPF.", ".FFDDDDDDDFF.", ".FF.DDDDD.FF.", ".FF.YYoYY.FF.", ".FF.DDDDD.FF.", ".F.DDDdDDD.F.", "...DDDdDDD...", "..DDDDdDDDD..", "..DDDdDdDDD..", ".DDDDdDdDDDD.", ".DDDdDDDdDDD.", ".DDDdDDDdDDD.", "DDDDdDDDdDDDD", "DPDDdDPDdDDPD", "PPPDDPPPDDPPP", ".P.DD.P.DD.P."]
FQ_HEAD = [
"....Y..Y..Y....", "....YY.Y.YY....", "....YYYoYYY....", "...hhhhhhhhh...", "..hhhhhhhhhhh..", ".hhhhhhFhhhhhh.", ".hhhhFFFFFhhhh.", ".hhFFFFFFFFFhh.", ".hhFKKFFFKKFhh.", ".hhFeeFFFeeFhh.", ".hhFeeFFFeeFhh.", ".hhpFFFFFFFphh.", ".hhhFFFmFFFhhh.", ".hh.FFFFFFF.hh.", "..h..FFFFF..h.."]
FQ_ST = ["..P.P..", ".PPPPP.", "PPsssPP", ".PsssP.", "PPsssPP", ".PPPPP.", "..PYP..", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y...", "...Y..."]
def flo(soft, wings=(), staff=None, hand=(0, 0), hands=()):
    # 떠 있는 몬스터 공용 자세
    def pose(b, kind, i, n):
        P = {}
        if kind == 'die': return die(i)
        h = {'atk2': (0, -2, -4, 0, 1, 0), 'cast': (0, -1, -2, -2, -1, 0), 'idle': (0, 0, -1, -1, -1, 0), 'run': (0, -1, -1, -2, -2, -1, -1, 0), 'atk': (0, -1, -1, 0, 0, 0), 'spec': (0, -1, -2, -2, -3, -3, -2, -2, -1, 0)}[kind][i]
        fl = {'atk2': (-.1, -.34, -.2, .4, .3, .1), 'cast': (0, -.12, -.2, -.1, .1, 0), 'idle': (0, 0, .08, .14, .08, 0), 'run': (0, .12, .22, .12, 0, -.1, -.14, -.06), 'atk': (-.08, -.2, .1, .22, .12, 0), 'spec': (0, .1, .2, .1, 0, .1, .2, .1, 0, 0)}[kind][i]
        lean = {'atk2': (-.04, -.10, .02, .12, .08, .02), 'cast': (0, -.03, -.05, .04, .03, 0), 'atk': (-.03, -.06, .04, .07, .05, .01)}.get(kind, (.05,)*8 if kind == 'run' else (0,)*10)[i]; dx = {'atk': (-1, -2, 1, 2, 1, 0), 'atk2': (-1, -3, 2, 5, 3, 1)}.get(kind, (0,)*10)[i]
        P['all'] = lambda c: move(shearx(c, lean, b.y1-8), dx, h); P['blink'] = (kind == 'idle' and i == 5) or (kind == 'spec' and 3 <= i <= 5 and 'open' not in b.alts) or (kind == 'cast' and i in (1, 2) and b.name == 'fairy_queen')
        for nm, side, px in wings: P[nm] = (lambda side, px: lambda c: sheary(c, fl, px, side))(side, px)
        if staff: P[staff] = lambda c: rot(c, {'atk': (-12, -26, 24, 40, 30, 10), 'atk2': (6, 14, 24, 34, 20, 6), 'cast': (4, 9, 12, 18, 12, 4)}.get(kind, (0,)*10)[i], *hand); P['hand'] = lambda c: c
        if 'open' in b.alts and ((kind == 'atk' and i in (2, 3)) or (kind == 'spec' and 3 <= i <= 6)): P['swap'] = {'head': 'open'}
        b.extra(P, kind, i, n, fl)
        return P
    return pose
Beast.extra = lambda s, P, k, i, n, fl: None
QUEEN = Beast('fairy_queen', [('wl', FQ_WL, -8, 0), ('wr', FQ_WR, 14, 0), ('hair', FQ_HAIR, 3, 6), ('body', FQ_BODY, 4, 11), ('head', FQ_HEAD, 3, -4), ('staff', FQ_ST, 18, 0), ('hand', ["FF.....", ".FFFFFF", "...FFFF"], 14, 14)],
    {'h': ((236, 176, 220), 'shine'), 'F': ((252, 220, 196), 'face'), 'D': ((132, 220, 176), 'cloth'), 'd': ((96, 184, 146),), 'P': ((246, 130, 176), 'shine'), 'c': ((74, 164, 220),), 'C': ((130, 214, 248), 'flat'), 'p': ((190, 150, 246), 'flat'), 'q': ((122, 78, 196),)},
    {'e': (128, 66, 200), 'K': (96, 48, 110), 'm': (206, 84, 104), 'x': (255, 255, 255), 'o': (244, 92, 150), 's': (255, 246, 160), 'y': (255, 230, 120)}, flo((), wings=(('wl', -1, 6), ('wr', 1, 15)), staff='staff', hand=(21, 15)), blink={'e': 'F'}, glow='s')
# 아래 날개는 보라로: 'P'(꽃)와 겹치지 않게 겹에서만 바꿈
QUEEN.layers = [(n, {p: ('p' if v == 'P' and n in ('wl', 'wr') else v) for p, v in c.items()}) for n, c in QUEEN.layers]

# ── 대지의 정령왕
EL_CROWN = ["...........A...........", "......A...AAA...A......", "......AA..AAA..AA......", "..A...AA..AAA..AA...A..", "..AA..AA..AAA..AA..AA..", "...AA.AAA.AAA.AAA.AA...", "...AAAAAAAAAAAAAAAAA...", "....AAAAAAAAAAAAAAA...."]
EL_HEAD = ["..RRRRRRRRRRRRR..", ".RRRRRRRRRRRRRRR.", ".RRRRRRRRRRRRRRR.", ".rrrrrrRRRrrrrrr.", ".RKKKKKrRrKKKKKR.", ".RKEEEKRRRKEEEKR.", ".RRKKKRRRRRKKKRR.", ".RRRRRrRRRrRRRRR.", ".gRRRRrrrrrRRRRg.", ".ggggRRrrrRRgggg.", "ggggggggggggggggg", "gggggggggggggggg.", ".ggggggKKKggggggg", ".ggggggggggggggg.", "..ggggggggggggg..", "..gg.gggggggggg..", "...g..ggggggg.g..", "......ggggg.g....", ".......ggg.......", "........g........"]
EL_BODY = [
"......RRRRRRRRRRRRRR......", ".....RRRRRRRRRRRRRRRR.....", "....RRRRRRRRRRRRRRRRRR....", "....RRRRRRRRRRRRRRRRRR....", "....RRrRRRRRRRRRRRRrRR....", "....RRRrRRRRAARRRRrRRR....", ".....RRRRRRAAAARRRRRR.....", ".....RRRRRAAxAAARRRRR.....", "......RRRRAAAAAARRRR......", "......RRRRRAAAARRRRR......", ".......DDDDDAADDDDD.......", ".......DDDDDDDDDDDD.......", "........DDDDoDDDDD........", "........DDDDoDDDD.........", ".........DDDoDDDD.........", ".........DDDDoDD..........", "..........DDDoD...........", "..........DDDDD...........", "...........DDD............", "............D............."]
EL_SHL = ["....A.........", "...AA..A......", "A..AA.AA......", "AA.AAAAA......", ".AAAAgggg.....", "..Agggggggg...", ".gggggggggggg.", ".gRgggRggRggg.", "RRRgRRRgRRRgRR", "RRRRRRRRRRRRRR", "RRRRrRRRRRRRR.", ".RRRRrRRRRRR..", "..RRRRRRRR...."]
EL_HAND = ["..DDD......", ".DDDDD.....", "..DDD......", "...........", ".RRRRRRR...", "RRRRRRRRR..", "RRRAARRRR..", "RRAxxARRRR.", "RRRAARRRRR.", "RRRRRRRRRR.", "DD.DD.DD.DD", "DD.DD.DD.DD", "DD.DD.DD.D.", ".D.D..D...."]
EL_PEB = ["...............DD.......", "..DD..........DDDD......", ".DDDD..........DD.......", "..DD....................", "........DD..............", ".......DDDD.............", "........DD.............."]
EARTH = Beast('earth_lord', [('peb', EL_PEB, 1, 27), ('body', EL_BODY, 0, 12), ('sl', EL_SHL, -7, 5), ('sr', mirror(EL_SHL, 14), 19, 5), ('crown', EL_CROWN, 1, -10), ('head', EL_HEAD, 4, -4), ('hl', EL_HAND, -9, 16), ('hr', mirror(EL_HAND, 11), 24, 16)],
    {'R': ((172, 128, 88), 'stone'), 'r': ((128, 90, 62),), 'D': ((124, 86, 62), 'stone'), 'g': ((94, 148, 62), 'leaf'), 'A': ((252, 176, 52), 'shine')},
    {'E': (255, 226, 120), 'K': (48, 28, 24), 'x': (255, 250, 214), 'o': (255, 186, 72)}, flo(()), blink={'E': 'K'}, glow='')
def earth_extra(P, k, i, n, fl):
    s = lambda a: R(1.2*sn(i/n+a))
    P['peb'] = lambda c: move(c, s(.25), s(0)); P['hl'] = lambda c: move(c, 0, s(.1)); P['hr'] = lambda c: move(c, 0, s(.4)); P['sl'] = lambda c: move(c, 0, 0); 
    if k == 'atk': P['hr'] = lambda c: move(c, (-2, -5, 3, 8, 7, 3)[i], (-4, -11, -5, 5, 4, 1)[i])
    if k == 'atk2': P['hl'] = lambda c: move(c, (-1, -3, 10, 22, 16, 5)[i], (-3, -9, -8, 3, 2, 0)[i])
    if k == 'cast': P['hl'] = lambda c: move(c, (0, 0, 2, 5, 3, 1)[i], (-3, -9, -13, -6, -3, -1)[i]); P['hr'] = lambda c: move(c, (0, 0, -1, 4, 3, 1)[i], (-3, -9, -13, -6, -3, -1)[i])
    if k == 'spec':
        u = (0, 2, 4, 5, 5, 5, 5, 4, 2, 0)[i]; P['hl'] = lambda c: move(c, -R(u/3), -u); P['hr'] = lambda c: move(c, R(u/3), -u); P['peb'] = lambda c: move(c, s(.25), -u)
EARTH.extra = earth_extra

# ── 고대 트렌트
LEAF = [["..223..", ".233442", "2334443", "1233432", ".122321", "..1.11."], [".22.33.", "2334434", "1234443", ".123332", "..12211", "...1..."], ["...23..", ".233443", "2344433", "1233322", ".12211.", ".1..1.."]]
def canopy(W=43, H=25):
    """잎 뭉치 하나하나가 보이게: 아래·뒤는 짙게, 위·왼쪽은 볕을 받게, 가장자리는 잎끝이 삐죽"""
    g = [['.']*W for _ in range(H)]; P = []
    for ry, n, y in ((19, 9, 18.5), (20.5, 10, 15.5), (20, 10, 12.5), (18.5, 9, 9.5), (15.5, 8, 6.5), (11.5, 6, 4), (6, 3, 2)):
        for i in range(n): P.append((21+(-1+2*i/(n-1))*(ry-2.5)+((i*7+int(y)) % 3-1)*.8, y+((i*5+int(y)) % 3-1)*.9-2.6*abs(-1+2*i/(n-1))**2*(-1 if y > 14 else -.6)))
    for k, (cx, cy) in enumerate(P):
        st = LEAF[k*5 % 3]; sh = (1 if cy < 8 else 0)+(1 if cx < 17 and cy < 13 else 0)-(1 if cy > 14.5 else 0)-(1 if cx > 33 and cy > 9 else 0)
        for j, r in enumerate(st):
            for i, ch in enumerate(r):
                x, y = R(cx-3+i), R(cy-3+j)
                if ch != '.' and 0 <= x < W and 0 <= y < H: g[y][x] = str(max(1, min(5, int(ch)+sh)))
    return [''.join(r) for r in g]
TR_CAN = canopy()
def flowers(g, pts):
    g = [list(r) for r in g]
    for x, y in pts:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): g[y+b][x+a] = 'P'
        g[y][x] = 'y'
    return [''.join(r) for r in g]
TR_CAN = flowers(TR_CAN, [(6, 12), (14, 6), (24, 4), (32, 8), (37, 14), (21, 13), (11, 17), (29, 17)])
TR_BODY = [
"....TTTTTTTTTTTT....", "...TTTTTTTTTTTTTT...", "...TTTTTTTTTTTTTT...", "..TTTTTTTTTTTTTTTT..", "..TttttTTTTTTttttT..", "..TKKKKtTTTTtKKKKT..", "..TKeeKTTTTTTKeeKT..", "..TKexKTttttTKexKT..", "..TTKKTTttttTTKKTT..", "..TTTTTTttttTTTTTT..", "..TgggTTttttTTgggT..", "..TggggggttgggggT...", "...gggggggggggggT...", "...ggggKKKKKgggTT...", "...TgggggggggggTT...", "...TTgggggggggTTT...", "...TTTggggggggTTT...", "...TTTTgggggTTTTT...", "...TTTTTgggTTTTTT...", "..TTTTTTTgTTTTTTT...", "..TTtTTTTTTTTTtTTT..", ".TTTTtTTTTTTTtTTTTT.", ".TTTTTTTTTTTTTTTTTT.", "TTTTTTTTTTTTTTTTTTTT", "TTTTT..TTTTTT..TTTTT", "rrrr...rrrrrr...rrrr", "rr.rr..rr..rr..rr.rr"]
TR_OPEN = TR_BODY[:12]+["...ggggKKKKKggggT...", "...gggKKKKKKKggTT...", "...TggKKKKKKKggTT...", "...TTggKKKKKggTTT..."]+TR_BODY[16:]
TR_AL = ["..........bbbb", "........bbbbbb", ".......bbbbb..", "......bbbb....", ".....bbb......", "....bbb.......", "...lbbb.......", "..llbbb.......", "...lbbb.......", "....bbb.......", "...bbbbb......", "..bb.b.bb.....", "..b..b..b.....", ".b...b...b...."]
TR_AR = ["......b...b..b..", "...b..b..bb.bb..", "...bb.bb.b.bb...", "....bbbbbbbb....", ".....bbbbbb.....", ".....bbbb.......", "......bbb.......", "..l...bbb.......", ".lll.bbbb.......", "bbllbbbb........", "bbbbbbb.........", "bbbbbb..........", ".bbb............"]
TREE = Beast('elder_treant', [('al', TR_AL, -9, 14), ('head', TR_BODY, 3, 8), ('can', TR_CAN, -8, -10), ('ar', TR_AR, 20, 7)],
    {'T': ((148, 106, 70), 'stone'), 't': ((104, 72, 50),), 'b': ((138, 98, 64),), 'r': ((112, 78, 52),), 'g': ((128, 178, 78), 'leaf'), 'l': ((134, 196, 82), 'leaf')},
    {'e': (255, 196, 64), 'x': (255, 246, 190), 'K': (44, 28, 24), 'P': (255, 170, 204), 'y': (255, 236, 130), '1': (22, 66, 46), '2': (38, 100, 52), '3': (66, 142, 58), '4': (112, 184, 70), '5': (176, 222, 98)}, None, blink={'e': 'K', 'x': 'K'}, alt={'open': (TR_OPEN, 3, 8)})
def tree_pose(b, kind, i, n):
    if kind == 'die': return die(i)
    P = {}; h = {'idle': (0, 0, -1, -1, -1, 0), 'run': (0, -1, -1, 0, 0, -1, -1, 0), 'atk': (0, -1, 0, 1, 1, 0), 'atk2': (0, -1, 0, 1, 1, 0), 'cast': (0, -1, -1, 1, 0, 0), 'spec': (0, -1, -1, -1, -1, -1, -1, -1, -1, 0)}[kind][i]
    sw = {'idle': 0, 'run': R(sn(i/8)), 'atk': (-1, -2, 1, 2, 1, 0)[i] if kind == 'atk' else 0, 'atk2': (1, 2, -1, -2, -1, 0)[i%6], 'cast': (0, 1, -1, 2, -1, 0)[i%6], 'spec': R(1.3*sn(i/5))}[kind]
    P['blink'] = kind == 'idle' and i == 5; P['can'] = lambda c: move(c, sw, h); P['al'] = lambda c: move(c, 0, h); P['ar'] = lambda c: move(c, 0, h)
    if kind == 'run': P['head'] = lambda c: legs(c, [(3, 9, 30, 0), (17, 23, 30, .5)], i/8, 2); P['al'] = lambda c: move(rot(c, 8*sn(i/8), 4, 15), 0, h); P['ar'] = lambda c: move(rot(c, 6*sn(i/8), 21, 17), 0, h)
    if kind == 'atk':
        a = (-10, -24, 30, 62, 54, 20)[i]; k = (-.03, -.05, .04, .07, .05, 0)[i]; P['ar'] = lambda c: move(rot(c, a, 21, 17), 0, h); P['all'] = lambda c: move(shearx(c, k, 28), (0, -1, 1, 2, 1, 0)[i], 0)
        if i in (2, 3, 4): P['swap'] = {'head': 'open'}
    if kind == 'atk2':         # 왼팔로 후려침
        a = (12, 34, -30, -78, -60, -20)[i]; k = (-.03, -.05, .05, .09, .06, 0)[i]; P['al'] = lambda c: move(rot(c, a, 4, 15), 0, h); P['all'] = lambda c: move(shearx(c, k, 28), (0, -1, 2, 3, 2, 0)[i], 0)
        if i in (2, 3): P['swap'] = {'head': 'open'}
    if kind == 'cast':         # 두 팔을 들어 뿌리를 부름
        a = (-8, -22, -30, 26, 14, 4)[i]; P['ar'] = lambda c: move(rot(c, a, 21, 17), 0, h); P['al'] = lambda c: move(rot(c, -a, 4, 15), 0, h)
        if i in (2, 3, 4): P['swap'] = {'head': 'open'}
    if kind == 'spec':
        a = (0, -6, -12, -16, -12, -16, -12, -8, -4, 0)[i]; P['ar'] = lambda c: move(rot(c, a, 21, 17), 0, h); P['al'] = lambda c: move(rot(c, -a, 4, 15), 0, h)
        if 3 <= i <= 6: P['swap'] = {'head': 'open'}
        if 1 <= i <= 8: P['dots'] = [(((7*j*5+i) % 40)-8, 6+((i*4+j*9) % 26), (255, 170, 204)) for j in range(5)]
    return P
TREE.pose = tree_pose

# ── 오로라 반딧불
def insect(root, tip, wide, bend=1, back=.55):
    """곤충 날개: root에서 tip으로 뻗는 둥근 막. '1'~'6' 뿌리→끝 빛깔, 'n' 맥, 'i' 뒷가장자리 빛, '*' 반짝임. 돌려주는 것: 격자, 왼쪽 위 칸"""
    dx, dy = tip[0]-root[0], tip[1]-root[1]; L = math.hypot(dx, dy); ux, uy = dx/L, dy/L; c = {}
    prof = lambda t: wide*(math.sqrt(max(0, 1-((t-.60)/.41)**2)) if t > .60 else .10+.90*(t/.60)**.85)
    X0, Y0 = int(min(root[0], tip[0])-wide-2), int(min(root[1], tip[1])-wide-2); X1, Y1 = int(max(root[0], tip[0])+wide+3), int(max(root[1], tip[1])+wide+3)
    for y in range(Y0, Y1):
        for x in range(X0, X1):
            t = ((x-root[0])*ux+(y-root[1])*uy)/L; s = (-(x-root[0])*uy+(y-root[1])*ux)*bend+wide*.22*math.sin(math.pi*min(1, max(0, t)))      # 살짝 휜 날개
            if 0 <= t <= 1.005:
                w = prof(t)
                if -w*back <= s <= w: c[(x, y)] = (t, s/w)
    out = {}
    for (x, y), (t, s) in c.items():
        k = 1+t*5.6; f = k-int(k); ch = int(k)+(1 if f > .8 and (x+y) % 2 else 0)
        ed = [d for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x+d[0], y+d[1]) not in c]; w = prof(t)
        if ed: ch = 'n' if s < .15 else 'i'
        elif t > .12 and (abs(s-.16) < .5/w or (t > .45 and abs(s-.60+.25*(t-.45)) < .5/w)): ch = 'n'       # 세로 맥 둘
        elif t > .3 and any(abs(t-q-.05*s) < .5/L for q in (.44, .60, .76)) and s > .16: ch = 'n'          # 가로 맥 셋
        out[(x, y)] = str(max(1, min(6, ch))) if ch not in ('n', 'i') else ch
    for t, s in ((.86, .3), (.68, .4), (.52, -.2)):
        w = prof(t); x, y = R(root[0]+ux*L*t-uy*(s*w-wide*.22*math.sin(math.pi*t))*bend), R(root[1]+uy*L*t+ux*(s*w-wide*.22*math.sin(math.pi*t))*bend)
        if (x, y) in out: out[(x, y)] = '*'
    return [''.join(out.get((x, y), '.') for x in range(X0, X1)) for y in range(Y0, Y1)], X0, Y0
AF_W1 = insect((14, 10), (3, -12), 6.4, -1); AF_W2 = insect((12, 11), (-10, 5), 4.6, -1); AF_F1 = insect((19, 9), (18, -14), 5.6, -1); AF_F2 = insect((16, 10), (-4, -4), 4.6, -1)
def dim(rows): return [r.translate(str.maketrans('123456ni*', 'ABCDEFNIF')) for r in rows]
AF_BODY = [
"..................SSSS....", "................wwSSSSS...", "...............wwwwSSSSS..", ".............SSwwwwwSSSS..", "...........SSSSSwwwwwSS...", ".........YYSSSSSSwwwww....", ".......GGGYYSSSSSSwww.....", ".....GGGGGGYYSSSSSS.......", "....GGGGGGGGYYSSSk........", "...GGgggGGGGGYk.k.k.......", "..GGgxxggGGGGG.k.k.k......", "..GgxxxxgGGGGG.k..k.k.....", ".GGgxxxxgGGGG.............", ".GGggxxggGGG..............", ".GGGggggGGG...............", "..GGGGGGGG................", "..YGGGGG..................", ".YYYYY....................", ".YY......................."]
AF_HEAD = ["........h.....h", ".......h....hh.", ".......h...h...", "......h...h....", "..SSSSh..h.....", ".SYYSSSShS.....", "SYooYSSSSSS....", "SSYYSSKKKKS....", "SSSSSKeeeeK....", "SSSSSKxeKeK....", ".SSSSKeeKeK....", ".SSSSSKKKKS....", "..SSSSSSSSkk...", "....SSSS...k..."]
AURORA = Beast('aurora_fly', [('fw1', dim(AF_F1[0]), *AF_F1[1:]), ('fw2', dim(AF_F2[0]), *AF_F2[1:]), ('body', AF_BODY, -5, 8), ('head', AF_HEAD, 14, 1), ('w2', *AF_W2), ('w1', *AF_W1)],
    {'S': ((70, 98, 190), 'shine'), 'k': ((60, 74, 140),), 'h': ((120, 146, 224),), 'w': ((230, 232, 246), 'fur light'), 'G': ((206, 226, 56), 'shine'), 'g': ((244, 250, 128),), 'Y': ((236, 190, 70), 'shine')},
    {'x': (255, 255, 236), 'K': (28, 34, 76), 'e': (252, 236, 96), 'o': (92, 236, 190),
     '1': (96, 240, 190), '2': (104, 226, 220), '3': (120, 206, 248), '4': (148, 180, 252), '5': (186, 160, 250), '6': (226, 164, 244), 'n': (74, 92, 176), 'i': (236, 250, 255), '*': (255, 255, 255),
     'A': (60, 158, 140), 'B': (64, 148, 158), 'C': (76, 134, 178), 'D': (92, 116, 182), 'E': (116, 104, 180), 'F': (146, 108, 176), 'N': (52, 62, 126), 'I': (128, 158, 196)}, flo((), wings=(('w1', -1, 16), ('w2', -1, 10), ('fw1', -1, 24), ('fw2', -1, 14))), blink={})
def fly_extra(P, k, i, n, fl):
    a = {'idle': (0, 4, 8, 4, 0, -4), 'run': (0, 12, 20, 12, 0, -10, -14, -6), 'atk': (-8, -18, 12, 22, 12, 0), 'atk2': (-10, -20, 6, 20, 10, 0), 'cast': (0, 14, 22, -10, -4, 0), 'spec': (0, 10, 18, 10, 0, 10, 18, 10, 4, 0)}[k][i]
    for nm, px, py in (('w1', 14, 10), ('fw1', 19, 9), ('w2', 12, 11), ('fw2', 16, 10)): P[nm] = (lambda px, py, a: lambda c: rot(c, a, px, py))(px, py, a if '1' in nm else a*.6)
    if k == 'atk2': r0 = (6, 14, -14, -34, -22, -6)[i]; P['all'] = (lambda f: lambda c: rot(f(c), r0, 14, 14))(P['all'])      # 꽁무니를 앞으로 휘둘러 침
    if k == 'idle' and i == 5: P['head'] = lambda c: {p: ('S' if v in 'ex' else v) for p, v in c.items()}
    # 배의 빛: 장마다 밝은 칸이 넓어졌다 좁아짐
    on = {'idle': i in (2, 3), 'run': i % 4 < 2, 'atk': i in (1, 2, 3), 'atk2': i in (2, 3), 'cast': i > 0, 'spec': i % 3 != 0}[k]
    if on: P['body'] = lambda c: {p: ('x' if v == 'g' else 'g' if v == 'G' and any(c.get((p[0]+a, p[1]+b)) == 'g' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else v) for p, v in c.items()}
AURORA.extra = fly_extra
