"""하수구·감옥 진화형"""
from px import *

def plague_rat():
    F = load('rat.png', 16, 15, range(15)); T = track(F, (4, 7, 11, 12)); H = track(F, (5, 3, 13, 7)); o = []
    m = {'523c26': '2c3324', 'cc7e82': '9a7f8c', '917c62': '8b9270', '73634f': '656d52', 'ff674c': 'd8ff4a', '554839': '444c38',
         'ce4f55': '8fc23a', '884136': '5c7a26', '342618': '20261a', 'f5989d': 'b79fae', 'e58e93': 'a08a9c', 'a33e42': '6c4a5e', 'ff0000': 'a4e02e'}
    P = {'G': 'd2f05a', 'g': '86ac2a', 'd': '4a6a1c', 'w': 'e8ffa0', 'k': '20261a'}
    for i, g in enumerate(F):
        g = recolor(g, m)
        if i < 13:
            stamp(g, ['.gG.', 'dwGg', '.dg.'], 2, 9, P, T[i])           # 등의 고름집 둘
            stamp(g, ['gw', 'dg'], 4, 7, P, T[i])
            stamp(g, ['g'], 9, 10, P, T[i]); stamp(g, ['Gg'], 8, 3, P, H[i])
        else:
            stamp(g, ['gwG', 'dgd'], 5, 9, P, (0, 0, False)); stamp(g, ['Gg'], 10, 10, P)
        o.append(g)
    return o, 18, 16, 1, 1

def cobra():
    F = load('snake.png', 12, 11, range(14)); H = track(F, (5, 1, 8, 3), flips=False); o = []
    m = {'67b500': '56307e', '7bd900': '8a56c6', 'ffe565': 'f2dc9a', 'ccb751': 'c79c58', 'ff0000': 'ff5050', '000000': 'ffe23e'}
    P = {'o': '2c1444', 'h': '6a3a9e', 'l': 'a878dc', 's': 'ffd23e', 'd': '47246c', 'H': 'b98cec', 'y': 'f2dc9a', 'Y': 'c79c58'}
    #  머리(5~8, 1~3) 뒤로 펼친 목덜미: 양쪽에 눈 무늬
    hood = ['...o....o...', '..oho..oho..', '.ohho..ohho.', '.ohsh..hsho.', '.ohsh..hsho.', '..ohhyyhho..', '...ohYyho...', '....oyyo....']
    for i, g in enumerate(F):
        g = recolor(g, m)
        if i < 11:
            t = H[i]; x, y = 0, 1
            stamp(g, hood, x + 1, y + 1, P, t, under=True)
            for q in ((6, 1), (7, 1)): g[at(t, *q)] = h(P['H'])
            for q in ((5, 4), (6, 4), (5, 5), (6, 5), (5, 6), (6, 6)):                 # 목 앞은 배 빛깔
                if at(t, *q) in g: g[at(t, *q)] = h(P['y'] if q[0] == 6 else P['Y'])
        elif i == 11: stamp(g, ['.oho.oho.', 'ohsh.hsho', '.ohh.hho.'], 2, 3, P, under=True)
        o.append(g)
    return o, 18, 13, 3, 2

def python():
    F = load('snake.png', 12, 11, range(14)); o = []
    for i, g in enumerate(F):
        belly = {q for q, p in g.items() if hx(p) in ('ffe565', 'ccb751')}; eye = {q for q, p in g.items() if hx(p) == '000000'}
        red = {q for q, p in g.items() if hx(p) == 'ff0000'}; body = {q for q in g if q not in red}
        big = set()
        for x, y in body: big |= {(x, y), (x - 1, y), (x, y - 1), (x - 1, y - 1)}
        n = {}
        for x, y in big:
            up, dn = (x, y - 1) not in big, (x, y + 1) not in big; lf = (x - 1, y) not in big; rt = (x + 1, y) not in big
            if (x, y) in belly: c = 'e6d49a' if (x + y) % 2 else 'c4a86a'
            elif up or lf: c = '6a4620'
            else:
                c = 'b98a48' if not (dn or rt) else '8f6530'
                if (x * 2 + y * 3) % 7 < 2: c = '4a2e14'
            n[x, y] = h(c)
        for q in eye: n[q] = h('1a0f08')
        for q in red: n[q] = h('ff4a4a')
        o.append(n)
    return o, 16, 14, 2, 3

GN_HAND = {0: (1, 10), 1: (1, 10), 2: (1, 10), 3: (8, 10), 4: (1, 10), 5: (1, 11), 6: (1, 10), 7: (1, 11)}
def gn_head(F, box=(3, 1, 10, 6)): return track(F, box)

def gnoll_archer():
    F = load('gnoll.png', 12, 15, range(11)); H = gn_head(F); o = []
    P = {'a': '14301a', 'b': '224a26', 'c': '32682f', 'd': '4a8a3c', 'w': 'f2f2ea', 'r': 'd83a2a', 'q': '5a3416', 'Q': '7a4a22',
         'B': '6a3e18', 'L': 'a8702e', 's': 'cfd2c8', 'i': 'c8ccd4'}
    hood = ['....dccc..', '..bccddddc', '..bcdddddc', '..bcddddcb', '..bc......', '..ab......', '..ab......', '..abc.....']
    cloak = ['.bcc', 'bccd', 'bcc.', 'abc.', 'abb.', '.ab.']
    bow = ['LB..', 's.B.', 's..B', 's..L', 's..L', 's..B', 's.B.', 'LB..']
    aim = ['.LB..', '.s.B.', 's...B', 'qqiiiw', 's...B', '.s.B.', '.LB..']
    for i, g in enumerate(F):
        t = H[i]
        if i < 8:
            q = [(2, 5, 'w'), (1, 5, 'r'), (1, 4, 'w'), (3, 4, 'w'), (2, 4, 'r'), (2, 6, 'Q'), (1, 6, 'q'), (2, 7, 'Q'), (1, 7, 'q'), (2, 8, 'Q'), (1, 8, 'q')]
            for x, y, c in q: g[at(t, x, y)] = h(P[c])
        stamp(g, hood, 1, 1, P, t)
        if i < 8:
            stamp(g, cloak, 2, 8, P, (t[0], t[1], t[2])) if i != 3 else None
            if i in (2, 3): stamp(g, aim, 9 if i == 2 else 8, 6, P)
            else: stamp(g, bow, 10 + (-1 if i == 1 else 0), 7 + (1 if i in (5, 7) else 0), P)
        else: stamp(g, ['BLsssLB'], 1, 14, P)
        o.append(g)
    return o, 20, 16, 4, 1

def fiddler_crab():
    F = load('crab.png', 16, 16, range(14)); o = []
    m = {'ffb2a3': '8fb0ee', 'f57e73': '5f82d2', 'eb524a': '3d5ab4', 'f59189': '7698e2', 'c4746e': '2c4490', 'ffd5cc': 'd4e2ff', 'fab3ab': 'a8c4f6',
         'f5b689': 'e6dcc4', 'c4916d': 'b8a888', '97522f': '3c4468', '97352f': '263a78'}
    P = {'o': '9a3414', 'L': 'ffc088', 'M': 'f4803c', 'D': 'cc5220', 'w': 'fff0dc'}
    claw = ['..LL.....', '.LLM..oL.', 'LLM...oLM', 'LMM...oMM', 'LMMo..oMM', 'LMMMooMMD', 'oMMMMMMDo', '.oMMMMDo.', '..oDDDo..', '...oDo...']
    base = {0: (-3, -1), 1: (-2, 0), 2: (-3, 0), 3: (-1, 0), 4: (-1, 0), 5: (-1, 0), 6: (-1, 0), 7: (-3, 1), 10: (-3, 0), 11: (-3, 2)}
    for i, g in enumerate(F):
        if i in (8, 9):                                                    # 팔을 넘겨 오른쪽을 내려침
            g = {(x, y): p for (x, y), p in g.items() if not (y <= 6 and x >= 8 and i == 8) and not (y <= 4 and x >= 8)} if i == 8 else g
        g = recolor(g, m)
        if i in base:
            x, y = base[i]
            for q in [q for q in g if q[0] <= x + 6 and q[1] <= y + 8 and q[1] < 9]: del g[q]
            stamp(g, claw, x, y, P)
        elif i in (8, 9): stamp(g, rot(claw), 8, -2 if i == 8 else -1, P)
        elif i == 12: stamp(g, rot(claw, 3)[:6], -2, 9, P)
        elif i == 13: stamp(g, ['LMMo.oLM', 'oMMMMMMD'], 0, 14, P)
        o.append(g)
    return o, 24, 18, 4, 2

def predator_slime():
    F = load('slime.png', 14, 12, range(8)); o = []
    cols = [0, 1, 2, 3, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 10, 11, 12, 13]
    A, B = '7a3c0c', 'f2a22a'
    P = {'w': 'fff4d8', 'e': 'd8c49a', 'k': '4a2408', 's': 'b9a27a', 'm': 'dfe6f0', 'n': '8f9ab0', 'g': 'c08a2c', 'b': '6a4a28'}
    skull = ['.www.', 'wwwww', 'wkwkw', 'wwkwe', '.eee.']; bone = ['w...', '.we.', '...w']; sword = ['m...', '.m..', '..mg', '..gb']
    for i, g in enumerate(F):
        ys = sorted({y for _, y in g}); top, bot = ys[0], ys[-1]; mid = (top + bot) // 2
        rows = [r for r in range(12)]; grow = 3 if bot - top >= 5 else 1
        rows = rows[:mid + 1] + [mid] * grow + rows[mid + 1:]
        n = remap(g, cols, rows); d = {}
        for (x, y), p in n.items():
            k = hx(p); d[x, y - grow] = h(A) if k == '008000' else h(B + 'b0')
        ys = [y for _, y in d]; cy = (min(ys) + max(ys)) // 2; xs = [x for x, _ in d]; cx = (min(xs) + max(xs)) // 2
        ok = lambda x, y: (x, y) in d and d[x, y] != h(A)
        stamp(d, ['.LL', 'L..'] if max(ys) - min(ys) >= 6 else ['LL'], cx - 5, min(ys) + (2 if max(ys) - min(ys) >= 6 else 1), {'L': 'fff0a8'}, clip=ok)
        if max(ys) - min(ys) >= 6:
            stamp(d, skull, cx - 1, cy - 1, P, clip=ok); stamp(d, sword, cx - 6, cy - 1, P, clip=ok); stamp(d, bone, cx + 4, cy + 1, P, clip=ok)
        elif max(ys) - min(ys) >= 4: stamp(d, ['wwwww', 'wkwke', '.eee.'], cx - 1, cy, P, clip=ok); stamp(d, ['mmg'], cx - 6, cy + 1, P, clip=ok)
        else: stamp(d, ['wwww'], cx - 1, max(ys) - 1, P, clip=ok)
        o.append(d)
    return o, 20, 16, 1, 4

def skeleton_warrior():
    F = load('skeleton.png', 12, 15, [0, 0, 4, 5, 6, 7, 8, 9, 14, 15, 16, 10, 11, 12, 13]); H = track(F, (3, 1, 10, 5), flips=False); o = []
    P = {'H': 'e8dcc0', 'h': 'a8946a', 'L': 'b8c4d8', 'M': '7c8aa4', 'D': '4c566e', 'g': 'd0a038',
         'r': 'b03426', 'R': '7a1f18', 'w': 'e8e8e8', 'b': '9aa6ba', 'q': '6a4424', 'k': '2c3242'}
    helm = ['H........H', 'Hh.LLMM.hH', '.hLLMMMMh.', '..MMMMMD..', '..ggggDD..']
    shield = ['.DMMD.', 'DrrrrD', 'MrLLRD', 'MrLLRD', 'DrrRRD', '.DDDD.']
    hand = {0: (2, 10), 1: (2, 10), 2: (2, 10), 3: (3, 10), 4: (2, 11), 5: (2, 10), 6: (0, 10), 7: (0, 10), 8: (0, 10), 9: (2, 6), 10: (9, 9)}
    up = ['..w', '..w', '.wb', '.wb', '.wb', '.wb', 'ggg', '.q.']; fore = ['.......', 'q.g.....', 'qqgwwwww', '..gbbbb.']
    for i, g in enumerate(F):
        t = H[i]
        if i == 1: g = {(x, y + (1 if y < 8 else 0)): p for (x, y), p in g.items()}; t = (0, 1, False)
        g = {q: (p if hx(p) != '000000' else h('d83020')) for q, p in g.items()}
        if i < 11:
            hx0, hy0 = hand[i]
            if i == 10: stamp(g, fore, hx0 - 2, hy0 - 2, P)
            elif i == 9: stamp(g, up, hx0 - 1, hy0 - 6, P)
            else: stamp(g, up, hx0 - 1, hy0 - 6 + 0, P, under=False)
            if i != 10: stamp(g, shield, 7 + (1 if i not in (8,) else 0) , 8 if i not in (4, 7) else 9, P)
            else: stamp(g, shield, 3, 8, P)
            stamp(g, helm, 2, -1, P, t)
        elif i == 11: stamp(g, rot(helm), 7, 0, P)
        elif i == 12: stamp(g, ['.LLMM.', 'MMMMDD'], 3, 8, P)
        elif i == 13: stamp(g, ['LM', 'LM', 'MD', 'MD'], 1, 6, P)
        else: stamp(g, ['..LLMM..', '.MMMMDD.', '.gggDDD.'], 2, 7, P); stamp(g, ['bbwwwg'], 6, 14, P)
        o.append(g)
    return o, 18, 17, 3, 2

def dm150():
    F = load('dm100.png', 16, 14, range(16)); T = track(F, (5, 2, 10, 6), flips=False); o = []
    m = {'b8b8b3': 'a9b7c9', '7d7d80': '66748c', '3b3b41': '35405a', '25252d': '1e2536', 'd5d5cc': 'e0b070', '9a9a99': 'a8702e',
         '000000': '3a2410', '42424d': '5a4632', '5f5f66': '7a5c3a', 'ffff66': '7af0ff'}
    P = {'c': 'd8904a', 'C': '8a5220', 'k': '35405a', 'B': '9af4ff', 'b': '4ab8f0', 'w': 'f4ffff', 'y': 'fff6a0'}
    coil = ['b..b', 'Bw.Bw', 'c..c.', 'C..C.', 'c..c.']
    for i, g in enumerate(F):
        n = {}
        for q, p in g.items():
            k = hx(p); r, gg, b, _ = p
            n[q] = h(m[k]) if k in m else (h('7af0ff') if min(r, gg) > b + 20 and r > 150 else (b // 2, int(r * .8), int(r * .95), 255) if min(r, gg) > b + 20 else p)
        t = T[i]
        dead = i >= 10
        ph = i % 2
        rows = (['.B...B.', 'bwb.bwb', '.B...B.', '.c...c.', '.CkkkC.'] if not dead else ['.......', '.k...k.', 'kkk.kkk', '.C...C.', '.C...C.'])
        stamp(n, rows, 4, -3, P, t)
        if not dead:
            z = {0: [(7, -2), (8, -3)], 1: [(7, -3), (8, -2)]}[ph]
            for x, y in z: n[at(t, x, y)] = h('fff6a0' if ph else 'd8ffff')
            stamp(n, ['c'], 5, 8, P, t); stamp(n, ['c'], 10, 8, P, t); stamp(n, ['CccC'], 6, 7, P, t)
        if i == 5: stamp(n, ['w.y.w', '.yyy.', 'yywyy'], 5, -4, P, t)
        o.append(n)
    return o, 18, 19, 1, 5

def guard_captain():
    F = load('guard.png', 12, 16, range(15)); H = track(F, (3, 1, 10, 7)); o = []
    m = {'babb69': 'e8b83a', 'd8daa6': 'ffe07a', 'e3eeae': 'fff0b0', '82793a': '9a6a1a'}
    P = {'R': 'e8402e', 'r': 'b0261e', 'd': '6e1414', 'g': 'ffd050', 'G': 'c8902a', 'c': 'a8261e', 'C': '6e1414'}
    plume = ['.rRRr....', 'rRRRRRr..', 'dr.drRRr.', 'dr...gg..']
    steel = ['14161e', '262a38', '3a4056', '545c78', '7a86a6', 'a8b4d0']
    grey = lambda x, y, k: k not in m.values() and max(h(k)[:3]) - min(h(k)[:3]) < 14 and k != '000000'
    for i, g in enumerate(F):
        g = recolor(g, m); g = ramp(g, steel, grey); t = H[i]
        for q in [q for q in list(g) if False]: pass
        if i < 13:
            f = t[2]
            cape = ['.cc', 'ccC', 'cCC', 'cC.', 'cC.', 'cC.', 'CC.']
            stamp(g, cape, -1, 8, P, t, under=True)
        stamp(g, plume, 0, -2, P, t)
        stamp(g, ['gGgGgG'], 4, 4, P, t); stamp(g, ['gG'], 3, 8, P, t); stamp(g, ['Gg'], 9, 8, P, t)
        o.append(g)
    return o, 18, 19, 3, 3

ALL = [plague_rat, cobra, python, gnoll_archer, fiddler_crab, predator_slime, skeleton_warrior, dm150, guard_captain]
