"""왕도의 사람들 — 기사단 셋과 직업별 보스 여덟 (모두 1배 도트, 원작 몸·동작 위에 머리·빛깔·무기만)
 sprites/citadel_knights.png : 32x26칸 14장 x 2줄(미늘창·석궁, 몸 = 원작 간수) / citadel_swordsman.png·citadel_commander.png : 16x16 17장(기사·황실 기사단장, 몸 = 흡혈귀 성의 호위 기사)
 sprites/citadel_champions.png : 32x26칸 16장 x 7줄 (대마법사·길드마스터·엘프 궁수·용사·성녀·용기사·점성술사, 몸 = 원작 전사/마도사)
 sprites/citadel_orb.png : 12x14 6장
 sprites/citadel_wyvern.png : 30x26 11장 x 2줄 (0줄 용기사가 탄 비룡, 1줄 빈 비룡 — 몸 = 고룡의 둥지 와이번)
 칸 차례: 0·1 대기, 2~7 걷기, 8·9·10 공격, 11·12 시전, 13 쓰러짐
 python3 people.py [확인.png] [write]"""
import math, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'another'))
from knight_px import OLD, HC as WHC, CAPES, D, lerp
h = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
R = lambda *a: [h(x) for x in a]
CW, CH, OX, OY = 32, 26, 10, 11
SRC = [0, 1, 2, 3, 4, 5, 6, 7, 13, 14, 15, 16, 17]
POSE = {1: ('B', 0, 0), 4: ('A', 0, 1), 7: ('A', 0, 1), 13: ('A', -1, 0), 15: ('A', 1, 0), 16: ('C', 0, 0), 17: ('C', 0, 0)}
HAND = {0: (10, 10), 1: (10, 10), 2: (10, 10), 3: (10, 10), 4: (10, 11), 5: (10, 10), 6: (10, 10), 7: (11, 11), 13: (11, 10), 14: (3, 5), 15: (9, 10), 16: (8, 10), 17: (8, 10)}
BACK = {0: (1, 10), 1: (1, 10), 2: (1, 10), 3: (1, 10), 4: (2, 11), 5: (1, 10), 6: (0, 11), 7: (0, 11), 13: (0, 11), 14: (11, 10), 15: (3, 10), 16: (3, 10), 17: (3, 10)}

def grid(sheet, r, f, w=12, hh=15):
    im = Image.open(os.path.join(D, sheet)).convert('RGBA'); g = {}
    for y in range(hh):
        for x in range(w):
            p = im.getpixel((f * w + x, r * hh + y))
            if p[3]: g[x, y] = p[:3]
    return g
mirror = lambda rows: [''.join(r[12 - x] if 0 <= 12 - x < 12 else '.' for x in range(12)) for r in rows]
def stamp(o, rows, y0, pal, dx, dy):
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.': o[x + dx, y + y0 + dy] = pal[c]
def line(o, x, y, ang, a, b, cols, off=0):                                  # 손(x,y)에서 ang 방향으로 a~b칸
    dx, dy = math.cos(math.radians(ang)), -math.sin(math.radians(ang)); n = b - a
    k = max(abs(dx), abs(dy))
    for i in range(int(n * 1) + 1):
        t = (a + i) ; px, py = x + round(dx * t / 1) , y + round(dy * t / 1)
        if off: px, py = px + (0 if abs(dy) < .6 else off), py + (off if abs(dy) < .6 else 0)
        o[px, py] = cols[min(len(cols) - 1, int(i / (n + 1) * len(cols)))]
def at(x, y, ang, t): return x + round(math.cos(math.radians(ang)) * t), y - round(math.sin(math.radians(ang)) * t)
def sword(o, x, y, ang, L=10, hue=('f4f8ff', 'a6b4cc'), g='ffce54'):
    line(o, x, y, ang, -2, 0, [h('6e4a2c')]); line(o, x, y, ang, 2, L, [h(hue[1])], 1); line(o, x, y, ang, 2, L, [h(hue[0])])
    gx, gy = at(x, y, ang, 1)
    for s in (-1, 0, 1): o[at(gx, gy, ang + 90, s)] = h(g)
def dagger(o, x, y, ang):
    line(o, x, y, ang, 1, 5, [h('eef2f8')]); o[at(x, y, ang, 1)] = h('8a6a3a')
def staff(o, x, y, ang, orb, wood='8a5e34', a=-5, b=9, cap='e0ac38'):
    line(o, x, y, ang, a, b, [h(wood)]); cx, cy = at(x, y, ang, b + 1)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if abs(i) + abs(j) < 2: o[cx + i, cy + j] = h(orb[1])
    o[cx, cy] = h(orb[0]); o[at(x, y, ang, b - 1)] = h(cap)
    if abs(ang - 90) < 40: o[cx - 1, cy + 1] = h(cap); o[cx + 1, cy + 1] = h(cap)
def lance(o, x, y, ang, head='lance'):
    line(o, x, y, ang, -6, 9, [h('5c4028'), h('7a5634')]); line(o, x, y, ang, 10, 13, [h('dfe6f2'), h('ffffff')])
    if head == 'halberd':
        for t, s, c in ((7, 1, 'aab4c6'), (8, 1, 'dfe6f2'), (9, 1, 'aab4c6'), (7, 2, 'dfe6f2'), (8, 2, 'f6f9ff'), (9, 2, 'dfe6f2'), (8, 3, 'dfe6f2'), (8, -1, 'aab4c6')):
            bx, by = at(x, y, ang, t); o[at(bx, by, ang - 90, s)] = h(c)
    else:
        bx, by = at(x, y, ang, 9)
        for s in (-1, 1): o[at(bx, by, ang + 90, s)] = h('d8a83c')
def bow(o, x, y, draw):
    for i, dx in enumerate((-2, -1, 0, 1, 1, 1, 1, 1, 0, -1, -2)): o[x + dx, y - 5 + i] = h('b98a4a' if i % 3 else 'e2bc78')
    sx = x - 2 - draw
    for i in range(1, 10): o[x - 2 - (min(i, 10 - i) * draw) // 5, y - 5 + i] = h('dfe8e0')
    if draw:
        for i in range(sx, x + 4): o[i, y] = h('e8d6a8')
        o[x + 4, y] = h('ffffff')
def xbow(o, x, y, up=0):
    for i in range(-3, 6): o[x + i, y] = h('7a5634' if i % 2 else '5c4028')
    for i, dx in enumerate((2, 3, 4, 3, 2)): o[x + dx, y - 2 + i] = h('aab4c6')
    o[x + 6, y] = h('ffffff')
def cards(o, x, y, k):
    for i, (dx, dy) in enumerate(((-2, -1), (1, -3), (4, -2))[:k]):
        for a in range(3):
            for b in range(4): o[x + dx + a, y + dy + b - 1] = h(('e8dcc0', 'fff6dc', 'e8dcc0')[a]) if b in (0, 3) or a != 1 else h(('c04a5a', '4a6ac0', 'd8a83c')[i])

# ── 머리: A = 오른쪽 보기, C = 정면 (두 번째 값 = 첫 줄의 y)
HEAD = {
 'hood': dict(n=h('17131f'), m=h('2c2638'), M=h('453d56'), k=h('0c0a12'), S=h('e8c4a0'), s=h('b98d6c'), e=h('000000'), q=h('5a2f58'),
    A=(0, ['....nnnn....', '...nmmmmn...', '..nmmMMmmn..', '..nmmkkkkkn.', '..nmkSeSSek.', '..nmkSSSSsk.', '...nmqqqqqk.', '...nmmqqqk..']),
    C=(0, ['....nnnn....', '...nmmmmn...', '..nmMMmmmn..', '..nmkkkkkmn.', '..nkSSSSSkn.', '..nkkeSSekn.', '...nqqqqqn..', '....nqqqn...'])),
 'elf': dict(h=h('e4f4d8'), H=h('a9cfa4'), D=h('5f8f6c'), S=h('ffe0c4'), s=h('d3a27c'), e=h('1c3a24'), L=h('ffd257'),
    A=(0, ['.....hhhh...', '...hhhhhhh..', '..HhhhhhhhH.', '.DHLLLLLLLh.', 'sSSSSSeSSes.', '.DsSSSSSSSs.', '..DHsSSSSs..', '..DHHsSSs...', '.DHH........', '.DH.........', '..D.........']),
    C=(0, ['....hhhh....', '...hhhhhhh..', '..HhhhhhhhH.', '..HLLLLLLLH.', '..HSSSSSSSH.', 'sSSSSeSSeSSs', '..HsSSSSSsH.', '..DHsSSsHD..', '..DH....HD..'])),
 'chosen': dict(h=h('ffdf7a'), H=h('d9a038'), D=h('9a6424'), G=h('fff0a8'), R=h('e04848'), S=h('ffe0c4'), s=h('d3a27c'), e=h('26406a'),
    A=(-1, ['...h..h..h..', '...hhhhhhh..', '..hhhhhhhhh.', '.HhhhhhhhhhH', '..HGGGGRGGG.', '..HsSSeSSes.', '..DHSSSSSSs.', '...DsSSSSs..', '....DsSSs...']),
    C=(-1, ['...h.hh.h...', '..hhhhhhhh..', '..hhhhhhhhh.', '.HhhhhhhhhhH', '..HGGGRGGGH.', '..HSSSSSSSH.', '..DSSeSSeSD.', '...DsSSSsD..', '....DsSsD...'])),
 'dragoon': dict(h=h('26404a'), H=h('4f7f8a'), W=h('9accd0'), d=h('16262e'), g=h('d8b870'), G=h('f6e2a4'), k=h('0c1014'), r=h('ffb038'),
    A=(-2, ['.gG...gG....', '..gG..hgG...', '...gGHWHgh..', '...hHHWWHHh.', '..hHHHHWWHHh', '..hHHHHHHHHh', '..hHkkrkkrk.', '..dHHkkkkkd.', '...dHHHHHd..', '....dHHHd...']),
    C=(-2, ['.gG.....Gg..', '..gG...Gg...', '...gHWWHg...', '...hHWWHHh..', '..hHHWWHHHh.', '..hHHHHHHHh.', '..hkkkkkkkh.', '..hkkrkkrkh.', '..dHHkkHHd..', '...dHHHHd...'])),
 'wizard': dict(t=h('0e2c34'), T=h('1f5e68'), U=h('3a8d92'), G=h('ffd257'), g=h('c08a2c'), f=h('f3f3f4'), v=h('ced1d2'), u=h('a6abad'), S=h('ffdabf'),
    A=(-6, ['.....tt.....', '.....tTt....', '.....tTUt...', '....tTTUt...', '....tTTUUt..', '...tTTTTUt..', '...gGGGGGg..', '.tTTTTUUUUTt', '............', '............', '............', '......vffff.', '......vffff.', '......uvff..', '.......uff..', '........u...']),
    C=(-6, ['.....tt.....', '.....tTt....', '....tTUt....', '....tTTUt...', '...tTTTUt...', '...tTTTTUt..', '...gGGGGGg..', '.tTTTTUUTTt.', '..tttttttt..', '............', '............', '............', '....vfffv...', '....vfffv...', '.....vfv....', '.....uvu....'])),
 'halo': dict(Y=h('ffe58a'), y=h('e0ac38'), w=h('ffffff'), v=h('d8d0e0'),
    A=(-3, ['....YYYYY...', '...y.....y..', '....yyyyy...']), C=(-3, ['....YYYYY...', '...y.....y..', '....yyyyy...'])),
 'seer': dict(v=h('1a1038'), V=h('38246e'), U=h('5a40a0'), G=h('ffd257'), p=h('b070c8'), P=h('8a4aa6'), w=h('fff6c0'),
    A=(-2, ['......vv....', '....vVUUv...', '...vVVUUUv..', '..vVVVwUUUv.', '..vVVGGGGGG.', '..vVG.......', '..vVG.......', '..vVG.......', '..vVG.PpppP.', '.vVVG..Ppp..', '.vVv........']),
    C=(-2, ['.....vv.....', '...vVUUVv...', '..vVVwUUVv..', '..vVVVUUVVv.', '..vVGGGGGVv.', '..vG.....Gv.', '..vG.....Gv.', '..vG.....Gv.', '..vG.ppp.Gv.', '..vVGPpPGVv.', '..vv.....vv.'])),
}
hue = lambda c: (c[2] > c[0] + 25, c[2] > c[1] + 24 and c[0] > c[1] + 8, c[0] > c[1] + 60 and c[0] > c[2] + 60, max(c) / 255)
SKINS = {h(x) for x in ('ffdabf', 'dcb497', 'b89778', 'be7f59', 'ad693c', '855938', 'c4703a', 'ffba8f', 'dcb497')}
HAIRS = {h(x): i for i, x in enumerate(('6d7477', 'a6abad', 'ced1d2', 'e8e8e9', 'f3f3f4'))}
def ramp2(cloth, metal, lo=.12, hi=.85):                                    # 보랏빛/푸른 천 = cloth, 나머지 = metal
    def f(c, y):
        if c in SKINS: return c
        b, p, r, v = hue(c)
        if p or r or (b and v < .8 and c[2] > c[0] * 1.7): return lerp(cloth, .1 + v * .95)
        return lerp(metal, (v - lo) / hi)
    return f
def magus(robe, trim, hair, gem=None):
    def f(c, y):
        if c in HAIRS: return hair[HAIRS[c]]
        if c in SKINS or c == (0, 0, 0): return c
        b, p, r, v = hue(c)
        if gem and c[2] > 200 and c[0] < 140: return gem
        if c[0] > c[2] + 40 and v > .5: return lerp(trim, (v - .3) / .7)
        return lerp(robe, (v - .05) / .72)
    return f
GOLD = R('7a4816', 'c47e26', 'f4b648', 'ffe496'); STEEL = R('202636', '4a566e', '8f9db6', 'e2eaf6')
LEATHER = R('14101c', '2a2434', '463e52', '766c84'); GREEN = R('142c1c', '28502e', '4a8048', '9ac878')
BLUE = R('16244e', '26408a', '3f66c4', '86aef0'); TEAL = R('0c2028', '1a4650', '34788a', '8cc8cc'); IVORY = R('8a7a70', 'c8bba8', 'efe6d6', 'ffffff')
WHO = [
 dict(n='archmage', sheet='magus.png', row=6, body=magus(R('0a222a', '14464e', '2a7a80', '74c4bc'), GOLD, R('6d7477', 'a6abad', 'ced1d2', 'e8e8e9', 'f3f3f4'), h('ffd257')), head='wizard', arm='staff', orb=('ffffff', '7ae8ff')),
 dict(n='guild', sheet='warrior.png', row=2, body=lambda c, y: c if c in SKINS and c != h('ad693c') and y < 8 else (h('9fd06a') if c[0] > 200 and c[2] < 90 else lerp(LEATHER, (max(c) / 255 - .15) / .62)), head='hood', arm='daggers', cape=R('100c18', '1e1828', '322a42')),
 dict(n='elf', sheet='warrior.png', row=2, body=lambda c, y: GOLD[2] if c[0] > 200 and c[2] < 90 else lerp(GREEN, (max(c) / 255 - .15) / .62), head='elf', arm='bow', cape=R('10281a', '1c4428', '34683a')),
 dict(n='hero', sheet='warrior.png', row=5, body=ramp2(BLUE, STEEL), head='chosen', arm='holy', cape=R('6a1420', 'a4242c', 'd8483e')),
 dict(n='saint', sheet='magus.png', row=1, body=magus(R('a89880', 'd8ccb8', 'f2eadc', 'ffffff'), GOLD, R('9a6a1e', 'd09a34', 'f0c454', 'ffe07a', 'fff0a8')), head='halo', arm='staff', orb=('ffffff', 'ffe58a'), wood='e0ac38'),
 dict(n='dragoon', sheet='warrior.png', row=5, body=ramp2(R('4a1420', '7c2430', 'b0403c', 'e08058'), TEAL), head='dragoon', arm='lance'),
 dict(n='seer', sheet='magus.png', row=6, body=magus(R('120a26', '2a1a54', '4a3488', '8a70c8'), GOLD, R('120c20', '20162e', '33243f', '4a3858', '5e4a6e'), h('ffd257')), head='seer', arm='cards'),
]
ANG = {0: 68, 1: 68, 2: 68, 3: 68, 4: 64, 5: 68, 6: 72, 7: 72, 13: 40, 14: 118, 15: -18, 16: 90, 17: 90}
def arm(o, w, f):
    x, y = HAND[f]; a = ANG[f]; k = w['arm']
    if k == 'holy': sword(o, x, y, a, 11, ('ffffff', 'ffe9a0'), 'ffce54')
    if k == 'staff':
        if f == 14: staff(o, x, y, 100, w['orb'], w.get('wood', '8a5e34'), -3, 8)
        elif f == 15: staff(o, x, y, 25, w['orb'], w.get('wood', '8a5e34'), -5, 9)
        else: staff(o, x, y, 90, w['orb'], w.get('wood', '8a5e34'), -4, 9 + (2 if f == 17 else 0))
    if k == 'daggers':
        dagger(o, x, y, 30 if f not in (14, 15) else a); bx, by = BACK[f]
        if f not in (14, 15): dagger(o, bx, by, 150)
        else: dagger(o, bx, by, 10)
    if k == 'bow':
        if f == 13: bow(o, 12, 9, 0)
        elif f == 14: bow(o, 13, 9, 5)
        elif f == 15: bow(o, 12, 9, 0)
        elif f in (16, 17): bow(o, 12, 9, 3 if f == 17 else 0)
        else: bow(o, x + 2, y - 1, 0)
    if k == 'lance':
        if f == 13: lance(o, 6, 10, 0)
        elif f == 14: lance(o, 3, 8, 0)
        elif f == 15: lance(o, 11, 9, -4)
        else: lance(o, x, y, 80)
    if k == 'cards': cards(o, x + 1, y - 2 - (2 if f in (14, 17) else 0), 3 if f >= 13 else 2)
def person(w, f):
    pose, dx, dy = POSE.get(f, ('A', 0, 0)); g = grid(w['sheet'], w['row'], f)
    if w['sheet'] == 'warrior.png':
        for y, row in enumerate(OLD[pose]):
            for x, c in enumerate(row):
                if c != '.' and g.get((x + dx, y + dy)) == WHC[c]: del g[x + dx, y + dy]
    o = {}
    if 'cape' in w and f in CAPES:
        for y, row in CAPES[f].items():
            for x, c in enumerate(row):
                if c in 'uvt': o[x, y] = w['cape']['vut'.index(c)]
    for (x, y), c in g.items(): o[x, y] = w['body'](c, y - dy)
    H = HEAD[w['head']]; y0, rows = H['C' if pose == 'C' else 'A']; stamp(o, mirror(rows) if pose == 'B' else rows, y0, H, dx, dy)
    arm(o, w, f); return o
def cellof(o):
    im = Image.new('RGBA', (CW, CH))
    for (x, y), c in o.items():
        if 0 <= x + OX < CW and 0 <= y + OY < CH: im.putpixel((x + OX, y + OY), tuple(c[:3]) + (255,))
    return im
def lying(o, weapon=None):                                                  # 쓰러짐: 서 있는 몸을 뒤로 눕힘, 무기는 곁에
    im = Image.new('RGBA', (CW, CH)); pts = {p: c for p, c in o.items() if 0 <= p[0] < 12 and -3 <= p[1] < 15}
    q = {(y, 11 - x): c for (x, y), c in pts.items()}; my = max(y for _, y in q); mx = min(x for x, _ in q)
    if weapon:
        for i in range(12): im.putpixel((8 + i, CH - 1), h(weapon[0] if i < 3 else weapon[1]) + (255,))
    for (x, y), c in q.items():
        X, Y = CW - 1 - (x - mx + 6), y - my + CH - 2
        if 0 <= X < CW and 0 <= Y < CH: im.putpixel((X, Y), tuple(c[:3]) + (255,))
    return im
def champions():
    out = Image.new('RGBA', (CW * 14, CH * len(WHO)))
    for r, w in enumerate(WHO):
        for i, f in enumerate(SRC): out.paste(cellof(person(w, f)), (i * CW, r * CH))
        bare = dict(w, arm=None); wp = dict(holy=('6e4a2c', 'f4f8ff'), staff=('8a5e34', '8a5e34'), lance=('5c4028', '7a5634'), bow=('b98a4a', 'b98a4a'), daggers=('8a6a3a', 'eef2f8')).get(w['arm'])
        out.paste(lying(person(bare, 0), wp), (13 * CW, r * CH))
    return out
# 얼굴을 가리는 투구 (12-26, 사용자 요청) — 원작 간수의 머리 자리(8칸)에 맞춘 것. 줄 0 = 정수리, '#'는 눈구멍, '-'는 숨구멍
STEEL5 = R('272d3f', '545d77', '8691ac', 'b8c2d7', 'e6edf8')
HELMS = [(dict(), [                                                         # 미늘창 기사: 위가 평평하고 앞에 금 십자를 두른 통투구
 '.kddddk.',
 'kdslllwk',
 'kdslgllk',
 'kdslgllk',
 'kdGgfgGk',
 'kd##g##k',
 'kdslgslk',
 'kds-g-sk',
 '.kdsssk.'], [                                                              # 고개를 돌린 장 (간수의 1번 장)
 '.kddddk.',
 'kdsllwlk',
 'kdsgllsk',
 'kdsgllsk',
 'kGgfgGsk',
 'k##g##dk',
 'kdsglssk',
 'ks-g-sdk',
 '.kdsssk.']),
         (dict(b='7a4298', c='b684d0'), [                                    # 석궁 기사: 보랏빛 줄이 있는 둥근 투구, 뒤로 늘어진 목가리개와 턱가리개
 '..kbck..',
 '.kdbcsk.',
 'kdslbllk',
 'kdslblwk',
 'kkdssllk',
 'kd######',
 'kdkdsslk',
 'k.kds-k.',
 '...kkk..'], [
 '..bckk..',
 '.kbclsk.',
 'kdblllsk',
 'kdblwlsk',
 'kdssllkk',
 '######dk',
 'kdsslkdk',
 '.k-sdkdk',
 '..kkk.k.'])]
def helmet(o, r, f):
    cloth, front, turned = HELMS[r]; pal = dict(zip('kdslw', STEEL5)); pal.update({k: h(v) for k, v in cloth.items()})
    pal.update({'#': h('0c0e16'), '-': h('272d3f'), 'G': h('b87a28'), 'g': h('ebac42'), 'f': h('fee08f')})
    face = [p for p, c in o.items() if c in SKIN]; fx, fy = min(x for x, y in face), min(y for x, y in face)
    x0, y0 = fx - (1 if f == 1 else 2), fy - 5                              # 고개를 돌린 1번 장만 얼굴이 한 칸 왼쪽
    for y, row in enumerate(turned if f == 1 else front):
        for x, c in enumerate(row):
            p = (x0 + x, y0 + y); was = o.get(p)
            if was and was[0] > was[2] + 60 and was not in SKIN: continue    # 머리 앞으로 든 팔(금빛 장갑)은 그대로
            if c == '.':
                if y < 8: o.pop(p, None)
            else: o[p] = pal[c]
SKIN = (h('b1987f'), h('d5b69f'))
def guards():                                                               # 미늘창 기사·석궁 기사 (원작 간수의 몸 + 얼굴을 가리는 투구)
    out = Image.new('RGBA', (CW * 14, CH * 2)); src = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 0, 1]
    HD = {0: (9, 10), 1: (9, 10), 2: (9, 10), 3: (9, 10), 4: (9, 11), 5: (9, 10), 6: (10, 10), 7: (10, 11), 8: (10, 11), 9: (10, 10), 10: (10, 10)}
    def body(f, r):
        g = grid('guard.png', 0, f, 12, 16); o = {}
        for (x, y), c in g.items():
            v = max(c) / 255; dy = 1 if f in (4, 7) else 0
            if c[0] > c[2] + 30 and c[2] < 190 and v > .5 and not (0xb1987f == (c[0] << 16 | c[1] << 8 | c[2]) or c == h('d5b69f')): o[x, y - 1] = lerp(GOLD, (v - .4) / .55)
            elif c in (h('b1987f'), h('d5b69f'), (0, 0, 0)): o[x, y - 1] = c
            elif y - dy >= 9 and 4 <= x <= 8 and y - dy <= 13 and .28 < v: o[x, y - 1] = lerp(BLUE if r == 0 else R('3a1c4a', '5e3078', '8a50a8', 'c090d8'), (v - .2) / .5)
            else: o[x, y - 1] = lerp(R('10121c', '39415a', '75809c', 'aeb9d0', 'e6edf8'), v / .75)
        helmet(o, r, f)
        return o
    for r in range(2):
        for i, f in enumerate(src):
            o = body(f, r); x, y = HD[f]
            if r == 0:
                if f == 8: lance(o, 5, 9, 12, 'halberd')
                elif f == 9: lance(o, 3, 8, 30, 'halberd')
                elif f == 10: lance(o, 12, 9, -3, 'halberd')
                else: lance(o, x + 1, y, 86, 'halberd')
            else: xbow(o, x + 1, y - (2 if f in (8, 9, 10) else 0))
            out.paste(cellof(o), (i * CW, r * CH))
        out.paste(lying(body(0, r), ('5c4028', '7a5634')), (13 * CW, r * CH))
    return out
def recolor(red, steel, gold, eye):                                         # 호위 기사 그림의 빛깔만 (붉은 천·강철·금·눈)
    im = Image.open(os.path.join(D, 'vc_castle_knight.png')).convert('RGBA'); px = im.load()
    M = {}
    for a, b in ((('2a0a10', '4a1019', '6a1722', '8e2230', 'b4383f'), red), (('1c1d27', '323545', '4d5164', '6f7387', '999caf'), steel), (('57411f', '8a6b31', 'b8994b', 'ddc47a'), gold), (('ff4040', 'ffb4a8'), eye)):
        for x, y in zip(a, b): M[h(x)] = h(y)
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3]: px[x, y] = M[px[x, y][:3]] + (px[x, y][3],)
    return im
def commander():                                                            # 황실 기사단장: 흰 강철·금·자줏빛, 등 뒤 망토와 투구 깃
    im = recolor(('24103a', '3c1c5c', '56297e', '7438a4', '9a5cc8'), ('3a3648', '77728a', 'b4b2c4', 'dcdce8', 'ffffff'), ('6a4a1c', 'b07c28', 'e8b448', 'ffe08a'), ('1c1420', '3a2c40'))
    return im
def swordsman(): return recolor(('0e1a3c', '172a60', '223e88', '3058b4', '5a86dc'), ('232a3a', '48536c', '7885a2', 'a9b5cc', 'dbe4f2'), ('5a4420', '9a7430', 'cfa04a', 'f0d080'), ('141824', '2c3448'))
def wyvern():
    src = Image.open(os.path.join(D, 'dn_wyvern.png')).convert('RGBA'); n = src.width // 20; out = Image.new('RGBA', (30 * n, 52)); W = next(w for w in WHO if w['n'] == 'dragoon')
    ride = {p: c for p, c in person(dict(W, arm=None), 0).items() if p[1] < 12}
    for f in range(n):
        c = src.crop((f * 20, 0, f * 20 + 20, 18)); px = c.load()
        for y in range(18):
            for x in range(20):
                p = px[x, y]
                if not p[3]: continue
                v = max(p[:3]) / 255; warm = p[0] > p[2] + 45
                if p[0] > 200 and p[1] < 90: k = h('ffb038')
                elif warm: k = lerp(R('4a1c24', '8a3438', 'c05c48', 'eca468'), (v - .25) / .75)
                else: k = lerp(R('0c161e', '16303c', '24505e', '3c7a84', '6fb0b0'), (v - .12) / .88)
                px[x, y] = k + (255,)
        for r in range(2): out.paste(c, (f * 30 + 5, r * 26 + 8), c)
        if f < 8:                                                           # 등에 탄 용기사
            low = [9, 10, 8, 10, 10, 9, 9, 10][f]; o = Image.new('RGBA', (30, 26))
            for (x, y), k in ride.items():
                X, Y = x + 7, y + low - 9
                if 0 <= X < 30 and 0 <= Y < 26: o.putpixel((X, Y), tuple(k[:3]) + (255,))
            t = {}; lance(t, 16, low + 2, 24 if f < 4 else 4)
            for (x, y), k in t.items():
                if 0 <= x < 30 and 0 <= y < 26: o.putpixel((x, y), tuple(k[:3]) + (255,))
            cell = out.crop((f * 30, 0, f * 30 + 30, 26)); b = Image.new('RGBA', (30, 26)); b.alpha_composite(o); b.alpha_composite(cell) if False else None
            wy = cell.copy(); m = Image.new('RGBA', (30, 26)); m.alpha_composite(wy); m.alpha_composite(o)
            out.paste(m, (f * 30, 0))
    return out
def orb():                                                                 # 성녀의 빛의 구슬 12x14 6장 (떠 있기 4, 꺼지기 2)
    out = Image.new('RGBA', (72, 14)); Y = R('fff8dc', 'ffe58a', 'e0ac38', 'a0701c')
    for f in range(6):
        cy = (5, 4, 5, 6, 6, 7)[f]; r = (3.4, 3.6, 3.4, 3.2, 2.2, 1.2)[f]
        for y in range(14):
            for x in range(12):
                d = math.hypot(x - 5.5, y - cy); k = None
                if d < r: k = Y[0] if math.hypot(x - 4.8, y - cy + .8) < r * .45 else Y[1] if d < r - .9 else Y[2]
                elif d < r + 1: k = Y[3]
                if f < 4 and k is None and (abs(x - 5.5) < 1 or abs(y - cy) < 1) and d < r + 2.1 and f % 2 == 0: k = Y[2]
                if k: out.putpixel((f * 12 + x, y), k + (255,))
    return out
if __name__ == '__main__':
    S = {'citadel_champions': champions(), 'citadel_knights': guards(), 'citadel_swordsman': swordsman(), 'citadel_commander': commander(), 'citadel_wyvern': wyvern(), 'citadel_orb': orb()}
    for a in sys.argv[1:]:
        if a == 'write':
            for n, im in S.items(): im.save(os.path.join(D, n + '.png'))
        else:
            H = sum(im.height + 4 for im in S.values()); o = Image.new('RGBA', (450, H), (140, 132, 120, 255)); y = 0
            for im in S.values(): o.alpha_composite(im.crop((0, 0, min(450, im.width), im.height)), (0, y)); y += im.height + 4
            o.resize((o.width * 4, o.height * 4), 0).save(a)
