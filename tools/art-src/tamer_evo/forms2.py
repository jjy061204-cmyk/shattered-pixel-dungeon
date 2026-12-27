"""광산·놀 제국·흡혈귀의 성·수정 광맥 진화형"""
from px import *

def _bat(name, cm, eye, deco):
    """날개를 두 칸씩 넓힌 큰 박쥐"""
    F = load(name, 15, 15, range(7)); o = []
    cols = [0, 1, 1, 2, 3, 3, 4, 5, 6, 7, 8, 9, 10, 11, 11, 12, 13, 13, 14]; rows = [0, 1, 1, 2, 3, 4, 5, 6, 7, 7, 8, 9, 10, 11, 12, 13, 14]
    for i, g in enumerate(F):
        n = remap(g, cols, rows)
        n = {(x, y): cm(x, y, hx(p), i) for (x, y), p in n.items()}
        n = {(x, y - 2): p for (x, y), p in n.items()}
        deco(n, i); o.append(n)
    return o

def great_bat():
    c = {'1a1a1a': '5a1020', '000000': '1e0a12', '330008': 'a01c30', 'ff3333': 'ffd84a', 'ff0000': 'ff4a4a'}
    def deco(g, i):
        if i > 3: return
        dy = {0: 0, 1: -1, 2: 0, 3: -1}[i]
        ear = {0: 0, 1: 0, 2: 0, 3: 0}[i]
        ys = [y for (x, y), p in g.items() if hx(p) == 'ffd84a']; y = min(ys)
        for x in (8, 11): g[x, y - 4] = h('1e0a12')
        for x, yy, k in ((8, 3, 'c83a48'), (9, 3, 'e05a5a'), (10, 3, 'c83a48'), (8, 4, 'a82838'), (9, 4, 'c83a48'), (10, 4, 'a82838'), (9, 5, 'a82838')):
            if (x, y + yy) in g: g[x, y + yy] = h(k)
        for x in (8, 10): g[x, y + 2] = h('ffffff')
    return _bat('bat.png', lambda x, y, k, i: h(c.get(k, k)), None, deco), 21, 17, 1, 2

def prism_bat():
    hue = ['7af0ff', '6ac4ff', '6a90ff', '8a6af4', 'c06af0', 'f07ad0', 'ffa0b4']
    dark = ['3a90c0', '3a70c0', '3a4ec0', '523ab4', '7a3ab0', 'a84a94', 'c0607a']
    def cm(x, y, k, i):
        j = min(6, x * 7 // 19)
        if k == '0e101c': return h('1a1630')
        if k == 'b2f2ff': return h('ffffff')
        if k in ('9becfc', '66b3ff'): return h(hue[j])
        return h(dark[j])
    def deco(g, i):
        if i > 3: return
        top = {}
        for (x, y) in g:
            if x not in top or y < top[x]: top[x] = y
        for x in (2, 5, 13, 16):                                              # 날개 위로 솟은 결정
            if x in top:
                j = min(6, x * 7 // 19); g[x, top[x] - 1] = h(hue[j]); g[x, top[x] - 2] = h('ffffff')
    return _bat('cv_bat.png', cm, None, deco), 21, 19, 1, 4

# ── 주술사 계열 (12x15, 가면이 오른쪽)
def _staff(g, i, rows, P, x=-1, y=0, front=11):
    """지팡이: 3번 장(시전)에서만 앞으로"""
    if i > 7: return
    dx, dy = {3: (front - x, 0), 5: (0, 1), 7: (0, 1)}.get(i, (0, 0))
    stamp(g, rows, x + dx, y + dy, P, under=False)

def high_shaman():
    F = load('shaman.png', 12, 15, range(11)); H = track(F, (6, 1, 11, 6)); o = []
    m = {'ab4920': '1e6a78', 'ca4836': '2fb0a8', 'b94030': '1f8a90', '861009': '0f3e54', 'a0140b': '0c2f44', 'b78231': '8a6ad0', '9d6c2a': '5c3f9a',
         'd1885b': '7ae0c8', 'd8b670': 'c8b4f0', 'ad734a': '7a5cc0', '753415': '3a2468', '665033': '5a4a4a', 'aa9671': 'a89a92'}
    P = {'v': '7a4ad0', 'V': 'b08af4', 't': '1f8a90', 'T': '5ee0c8', 'w': 'f4f0ff', 'k': '2a1a48', 'b': '5a3a1c', 'B': '8a5c30', 'S': 'e8e0d0', 's': 'b0a48c', 'g': '6affc8', 'r': '5a2a7a', 'R': '7e44a4'}
    crown = ['..T...V...T.', '.wT..VwV..Tw', '.TT..vV..tT.', '..Tt.vV.tT..', '...t.vv.t...']
    staff = ['.SSS.', 'SgSgS', '.SsS.', '.s.s.', '..B..', '..b..', '..B..', '..b..', '..B..', '..b..', '..B..', '..b..', '..B..', '..b..', '..b..']
    for i, g in enumerate(F):
        g = recolor(g, m); t = H[i]
        stamp(g, crown, 2, -4, P, t)
        if i < 8:
            stamp(g, ['RRR', 'rRr'], 4, 7, P, t); stamp(g, ['.r', 'rR', 'rR', 'rr'], 2, 7, P, t, under=True)
        _staff(g, i, staff, P, -2, 0, 12)
        o.append(g)
    return o, 22, 19, 5, 4

def blood_bishop():
    F = load('vc_blood_priest.png', 12, 15, range(11)); H = track(F, (3, 1, 11, 5)); o = []
    m = {'a49292': 'c03044', '867676': '9a2036'}
    P = {'r': '7a1424', 'R': 'b8283c', 'l': 'e0566a', 'g': 'f0c050', 'G': 'b8842a', 'b': '4a2030', 'B': '7a3a48', 'o': 'ff5a5a', 'O': 'c01828', 'w': 'ffd0d0'}
    mitre = ['....R....', '...lRr...', '..llgRr..', '..lgggr..', '..llgRr..', '..lRgRr..', '..GgggG..']
    staff = ['..g..', '.gOg.', 'gOwOg', '.gOg.', '..g..', '..B..', '..b..', '..B..', '..b..', '..B..', '..b..', '..B..', '..b..', '..b..']
    for i, g in enumerate(F):
        g = recolor(g, m, keep=lambda x, y, k: (H[i][1] + 6 >= y))              # 로브만 붉게, 얼굴은 그대로
        t = H[i]
        stamp(g, mitre, 2, -5, P, t)
        if i < 8: stamp(g, ['g.g', 'g.g', 'g.g', 'g.g'], 6, 8, P, (t[0], t[1], t[2]))
        _staff(g, i, staff, P, -2, 1)
        o.append(g)
    return o, 20, 20, 4, 5

def crystal_high_shaman():
    F = load('cv_shaman.png', 14, 18, range(11)); H = track(F, (7, 6, 12, 10)); o = []
    m = {'ffc34d': 'f0fbff', 'febc39': 'd4f4ff', 'ff7f00': '8adcff', 'b31e00': '4a62d0', 'a01b00': '3a3fa0', '9d6c2a': '7a5cc8', 'b78231': '6a7ae0', 'd8b670': 'b8c8ff',
         'dac6a1': 'c8d0ea', 'ddceb8': 'd8e0f4', 'ae9d86': '9aa4c4', '82745c': '6a7294', '000000': '1a1440'}
    P = {'w': 'ffffff', 'c': 'a4ecff', 'b': '5aa4f0', 'v': 'b48aff', 'V': '7a50d8', 'd': '3a3fa0', 'k': '6a7294', 'K': '9aa4c4'}
    antler = ['w......w....w', 'cb....vV...wc', '.cb.w.vV..wcb', '.ccbwcvV.wcb.', '..ccbcbVwcb..', '...cbbbVcb...']
    staff = ['..w..', '.wcv.', '.ccV.', 'wcbVv', '.cbV.', '..k..', '..K..', '..k..', '..K..', '..k..', '..K..', '..k..', '..K..', '..k..', '..k..']
    for i, g in enumerate(F):
        g = recolor(g, m); t = H[i]
        stamp(g, antler, 2, -2, P, t)
        _staff(g, i, staff, P, -1, 3, 13)
        o.append(g)
    return o, 22, 21, 4, 3

# ── 거미 계열 (위에서 본 16x16, 머리가 오른쪽)
def _spider(name, m, abd, P, cx, cy, extra=None, skip=(6, 7, 8, 9)):
    F = load(name, 16, 16, range(10)); o = []
    for i, g in enumerate(F):
        g = recolor(g, m)
        if i not in skip: stamp(g, abd, cx - len(abd[0]) // 2 + (-1 if i in (2, 3) else 0), cy - len(abd) // 2, P)
        elif i in (6, 7): stamp(g, abd, 8 - len(abd[0]) // 2, 8 - len(abd) // 2, P, clip=lambda x, y: (x, y) in g)
        if extra: extra(g, i)
        o.append(g)
    return o

def spider_queen():
    m = {'518f52': '5a3274', '6aa66b': '7e4aa0', '598b61': '6a3c88', '427249': '40225a', '476f54': '4a2a66', '33563e': '2a1440',
         '8ddb9c': 'c8a0e4', '7eb48d': '8e64b0', 'e1f8d7': 'ffffff', '000000': 'ffdf5a'}
    P = {'o': '2a1440', 'p': '4e2a6a', 'P': '7646a0', 'L': 'a070cc', 'y': 'ffd24a', 'Y': 'c48a24', 'w': 'f0e6ff'}
    abd = ['...oooo...', '.ooPPPPoo.', '.oPLPPPPo.', 'oPLyPyPypo', 'oPLyyyyypo', 'oPPYyYyYpo', 'oPPPYYYppo', '.oPPPPppo.', '.oopppppo.', '...oooo...']
    return _spider('spinner.png', m, abd, P, 2, 7), 22, 18, 5, 1

def widow_spider():
    m = {'480e18': '1c1420', '8e2232': '2a1c2c', '2e0810': '120c16', '1a0408': '08060c', 'd07080': '6a5468', 'd09098': 'f4d8d8', '000000': 'ff3a3a'}
    P = {'o': '08060c', 'p': '1c1420', 'P': '32263a', 'L': '6e5c7a', 'r': 'ff2e3e', 'R': 'b0142a'}
    abd = ['..oooo..', '.oPLLPo.', 'oPLrrrpo', 'oPLPrRpo', 'oPPPrppo', 'oPPrRRpo', '.oprrRo.', '..oooo..']
    def extra(g, i):
        if i in (8, 9): return
        for (x, y), p in list(g.items()):                                    # 다리 끝은 붉게
            if hx(p) in ('6a5468',) and (y <= 2 or y >= 13): g[x, y] = h('d0304a')
    return _spider('vc_blood_spider.png', m, abd, P, 2, 7, extra), 20, 18, 4, 1

def thorn_spider():
    m = {'8a96ac': '9a86d0', '68728c': '6a54a4', '000000': 'ff7ae0'}
    P = {'w': 'ffffff', 'c': 'b2f2ff', 'b': '66b3ff', 'B': '4f62c4', 'v': 'd0a4ff', 'V': '8a5ae0', 'o': '3a2a86'}
    abd = ['w......w..', 'cb..w..vV.', '.cbwcbvVw.', '.obccbvVv.', 'wccbbcvVVv', 'cbbccbbVVo', '.obbcbbVo.', '.cbobbBVv.', 'wcb.cb.vVw', 'c...b....v']
    return _spider('cv_spinner.png', m, abd, P, 4, 7), 20, 18, 4, 1

def spiderling():
    A = {'b': '7e4aa0', 'B': '5a3274', 'o': '2a1440', 'l': 'c8a0e4', 'k': '8e64b0', 'e': 'ffdf5a', 'w': 'ffffff'}
    s = [['l..l.l...', '.k.kk.k..', '..obbbo..', 'kkBbbbbe.', '..BbbbbBw', 'kkoBBBbe.', '..oooo...', '.k.kk.k..', 'l..l.l...'],
         ['.l..l.l..', '.k.kk.k..', '..obbbo..', 'kkBbbbbe.', '..BbbbbBw', 'kkoBBBbe.', '..oooo...', '.k.kk.k..', '.l.l..l..'],
         ['..l.l..l.', '..kk.kk..', '..obbbo..', 'kkBbbbbe.', '..BbbbbBw', 'kkoBBBbe.', '..oooo...', '..kk.kk..', '..l..l.l.'],
         ['l..l...l.', '.k.kk.kk.', '...obbbo.', '.kkBbbbbe', '...BbbbBw', '.kkoBBBbe', '...oooo..', '.k.kk.kk.', 'l..l...l.'],
         ['.........', '..l.l.l..', '..obbbo..', '.kBbBbbk.', '..BbbBb..', '.koBBBbk.', '..oooo...', '..l..l...', '.........'],
         ['.........', '.........', '.l.b..l..', '..o.bb...', '.k.Bb.k..', '...oB.o..', '..l..k...', '.........', '.........']]
    o = []
    for r in s: o.append(stamp({}, r, 0, 0, A))
    return o, 11, 10, 1, 1

# ── 놀 제국 (12x16)
def _emp(row): return load('gnoll_empire.png', 12, 16, range(row * 16, row * 16 + 11))

def gnoll_assassin():
    F = _emp(0); H = track(F, (3, 2, 10, 7)); o = []
    m = {'b0402f': '3a3a52'}
    P = {'k': '14141e', 'n': '22222f', 'N': '34344a', 'L': '4c4c68', 'r': '8a1a20', 'R': 'd0302e', 'l': 'f25a48', 'w': 'eef2fa', 'b': '9aa6bc', 'g': 'c89a3a'}
    hood = ['...NLLL...', '..NLLLLLN.', '.nNLLLLNN.', '.nN.......', '.kn.......', '.kn.......', '.kn.......']
    mask = ['lRRRRRR.', '.rrRRRr.']
    for i, g in enumerate(F):
        g = recolor(g, m); g = ramp(g, ['14141e', '22222f', '34344a', '4c4c68'], lambda x, y, k: k in ('735b38', '5e4a2c', '4c3b22', '806a46', '2e2312', '5c2004') and y > H[i][1] + 7)
        t = H[i]
        stamp(g, hood, 2, 2, P, t); stamp(g, mask, 3, 8, P, t)
        if i < 8:                                                             # 목도리 자락은 뒤로 날림
            tail = [['.....', 'lRR..', '.rRRr'], ['..l..', '.RRR.', 'r.rRr']][i % 2] if i < 4 else [['lR...', '.RRR.', '...rr'], ['.....', 'lRRRR', '..rrr']][i % 2]
            stamp(g, tail, -1, 7, P, t)
        if i in (0, 1, 4, 6): stamp(g, ['w', 'w', 'w', 'b', 'g'], 0, 6, P); stamp(g, ['.w', 'wb', 'g.'], 11, 8, P)
        elif i in (5, 7): stamp(g, ['w', 'w', 'w', 'b', 'g'], 0, 7, P); stamp(g, ['.w', 'wb', 'g.'], 11, 9, P)
        elif i == 2: stamp(g, ['w', 'w', 'w', 'b', 'g'], 0, 5, P); stamp(g, ['gwwww'], 12, 10, P)
        elif i == 3: stamp(g, ['gwwwww', '.bbbb.'], 9, 9, P); stamp(g, ['.gwwww'], 8, 11, P)
        elif i >= 8: stamp(g, ['gwww'], 11, 15, P)
        o.append(g)
    return o, 22, 17, 5, 1

def javelin_captain():
    F = _emp(1); H = track(F, (5, 2, 10, 7)); o = []
    P = {'g': 'f0c050', 'G': 'c08a2a', 'd': '7a5418', 'R': 'e8402e', 'r': 'a02018', 'l': 'ff7a5a', 'w': 'ffffff', 'b': '7a5a24', 'B': '4c3814', 'c': 'a82a20', 'C': '6e1614'}
    helm = ['....lRRr..', '..lRRRRRr.', '..RRr..r..', '...gggGG..', '..ggggGGd.', '..gGGGGdd.', '..Gd......', '..Gd......']
    pack = ['w..w.w', 'R..R.R', 'b.b.b.', 'b.b.b.', '.bbb..', '.bbb..', '.bb...', '.bb...']
    cape = ['.cc', 'ccc', 'ccC', 'cCC', 'cCC', 'cC.', 'CC.']
    for i, g in enumerate(F):
        t = H[i]
        if i < 8:
            stamp(g, cape, 0, 8, P, t, under=True); stamp(g, pack, -1, -1, P, t, under=True)
        stamp(g, helm, 2, -1, P, t)
        if i < 8: stamp(g, ['gGg'], 6, 9, P, t)
        o.append(g)
    return o, 20, 19, 4, 3

def steel_gnoll():
    F = _emp(2); H = track(F, (3, 1, 10, 6)); o = []
    m = {'b9872f': '7488a4', 'e3b552': 'b4c8e4', '8b5f1e': '4c5c7a', '4b310d': '2a3448', '704b17': '3a4662', '151515': '1c2434'}
    P = {'o': 'ff8a2a', 'O': 'ffd868', 'r': 'd04a14', 's': '4c5c7a', 'S': 'b4c8e4', 'M': '7488a4', 'k': '1c2434', 'v': '9a9a9a', 'V': 'c8c8c8', 'e': 'ff5a2a'}
    for i, g in enumerate(F):
        g = recolor(g, m); t = H[i]
        # 뒤쪽 배기관 둘 + 연기, 어깨 가시, 가슴의 동력핵
        stamp(g, ['SM.', 'sk.', 'SM.', 'sk.', 'SM.', 'sk.'], 1, 0, P, t, under=True)
        if i < 8:
            stamp(g, [['.V', 'v.'], ['V.', '.v']][i % 2], 0, -3, P, t)
            stamp(g, ['S.', 'MS'], 0, 7, P, t); stamp(g, ['.S', 'SM'], 10, 7, P, t)
            stamp(g, ['roor', 'oOOo', 'roor'], 5, 9, P, t)
        for x in (7, 9): g[at(t, x, 4)] = h('ff5a2a')
        stamp(g, ['OO'], 6, 1, P, t)
        o.append(g)
    return o, 18, 19, 3, 3

def gnoll_legate():
    F = _emp(3); H = track(F, (3, 1, 10, 6)); o = []
    m = {'a83a2c': 'd8a030', 'cf5a44': 'f4cc60', '8e3419': '9a6a1c'}
    P = {'R': 'e0302a', 'r': '9a1c18', 'l': 'ff6a50', 'g': 'ffd860', 'G': 'c89030', 'c': 'b02824', 'C': '741614', 'k': '3a0a0a', 'w': 'ffffff'}
    crest = ['..lRRRRr..', '.lRRRRRRr.', 'lRRrrrrRRr', 'lRr.gg.rRr', 'Rr......Rr', 'Rr........', 'rr........']
    cape = ['..cc', '.ccc', '.ccC', 'cccC', 'ccCC', 'cCC.', 'cCC.', 'CC..']
    for i, g in enumerate(F):
        g = recolor(g, m); t = H[i]
        if i < 8: stamp(g, cape, -1, 8, P, t, under=True)
        stamp(g, crest, 2, -3, P, t)
        if i < 8: stamp(g, ['gRg'], 6, 10, P, t)
        o.append(g)
    return o, 18, 19, 3, 3

# ── 흡혈귀의 성
def royal_guard():
    F = load('vc_castle_knight.png', 16, 16, range(17)); o = []
    m = {'999caf': 'd8dcec', '6f7387': '5a5468', '4d5164': '3c3648', '323545': '262230', '1c1d27': '120f18', 'b8994b': 'e8b83a', 'ddc47a': 'fff0a8', '8a6b31': 'c08a24',
         '8e2230': 'b01c34', 'b4383f': 'e84050', '6a1722': '801024', '4a1019': '500a18'}
    P = {'R': 'e84050', 'r': 'b01c34', 'd': '6a0c1e', 'l': 'ff8088', 'g': 'ffd860', 'G': 'c08a24', 'c': '9a142c', 'C': '5a0a1a'}
    plume = ['.lRRr...', 'lRRRRr..', 'Rrd.rRr.', 'Rd...rr.', 'rd......']
    cape = ['..cc', '.ccc', '.ccC', '.cCC', 'ccCC', 'cCC.', 'cCC.', 'CC..']
    H = track(F, (6, 2, 11, 4), flips=False)
    for i, g in enumerate(F):
        g = recolor(g, m); t = H[i]
        if i <= 13:
            stamp(g, cape, 1, 6, P, t, under=True); stamp(g, plume, 0, -3, P, t)
            stamp(g, ['g.g.g', 'GgGgG'], 6, 0, P, t)
        o.append(g)
    return o, 22, 20, 3, 4

def vampire_countess():
    F = load('vc_vampire_bride.png', 12, 16, range(20)); H = track(F, (4, 2, 9, 5), flips=False); o = []
    m = {'bcb1c9': 'a01c38', 'e6dfec': 'd03050', '968aa6': '6a1028', '8e83a0': '4a0a1e', '6c6282': '3a0818', '5f5574': '26060f',
         '8e2230': 'ffd050', 'b4383f': 'ffd050', '221a2c': '1a1020'}
    P = {'g': 'ffd860', 'G': 'c08a24', 'r': 'ff4050', 'k': '120e18', 'K': '2a2036', 'c': '7a1028', 'C': 'c02840', 'w': 'f0e6f0'}
    tiara = ['...g...', '.g.r.g.', '.gGgGg.']
    collar = ['C........C', 'cC......Cc', '.cC....Cc.', '..cc..cc..']
    for i, g in enumerate(F):
        t = H[i]; hy = t[1]
        face = lambda x, y, k: k in ('968aa6',) and y <= 5 + hy and x >= 4 + t[0]
        n = recolor(g, m, keep=face)
        for (x, y), p in g.items():
            if hx(p) == '8e2230' and y <= 5 + hy: n[x, y] = h('e02838')
        if i < 16:
            for (x, y), p in list(n.items()):                                  # 면사포 → 검은 머리
                if y <= 5 + hy and hx(p) in ('a01c38', 'd03050', '4a0a1e', '6a1028') : n[x, y] = h('2a2036' if hx(p) == 'd03050' else '120e18')
            stamp(n, collar, 1, 3, P, t, under=True); stamp(n, tiara, 3, -2, P, t)
        o.append(n)
    return o, 18, 18, 3, 2

ALL = [great_bat, high_shaman, spider_queen, spiderling, gnoll_assassin, javelin_captain, steel_gnoll, gnoll_legate,
       blood_bishop, widow_spider, royal_guard, vampire_countess, prism_bat, crystal_high_shaman, thorn_spider]
