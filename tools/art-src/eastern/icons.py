# 동양풍 무기 8종·합성 장비 5종·용의 뿔 그림 (12-25) — 원작 무기 도트와 같은 짜임: 왼쪽 아래 손잡이 → 오른쪽 위 날끝, 흰·밝은 회색·짙은 회색 세 줄 날, 반투명 검은 외곽선(00000066)이 둘레 여덟 칸
#  items.png 55줄 : 1 죽도 2 철선 3 환도 4 풍화륜 5 사슬낫 6 언월도 7 참마도 8 방천화극 9 고대 룬 대검 10 귀신들린 장도 11 용살검 12 용 숨결의 지팡이 13 용의 뿔
#  items_hd.png 4번 칸(첫 줄 넷째) : 고룡대도 22x22 (원작과 같은 굵기 1배로 크게 — ItemSpriteSheet.HD)
#  items.png 41줄 2~9칸 : 에테르 점토가 여덟 무기 모양으로 빚어졌을 때 그림 (mk/forms/recolor.py와 같은 빛깔 규칙)
#  items.png 57줄 11~13칸 : 조선 무기 11 당파 12 편곤 13 사인검 (12-25), 점토 모양은 41줄 10~12칸
#  python3 icons.py [write] [확인그림.png]
import os, sys, colorsys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/sprites/'
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
OUT = (0, 0, 0, 102)
STEEL = dict(W='ffffff', L='c9c9c9', D='7f7f7f', K='5a5a5e')

class Icon:
    def __init__(self, size=16): self.n = size; self.g = {}
    def px(self, x, y, c, a=255):
        if 0 <= x < self.n and 0 <= y < self.n: self.g[(x, y)] = hx(c) + (a,)
        return self
    def diag(self, x, y, rows):
        """(x, y)에서 왼쪽 아래로 한 칸씩 내려가며 rows의 빛깔 줄을 가로로 찍음"""
        for k, r in enumerate(rows):
            for i, c in enumerate(r):
                if c: self.px(x - k + i, y + k, c)
        return self
    def grid(self, x, y, pal, rows):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != '.': self.px(x + i, y + j, pal[c])
        return self
    def image(self, outline=OUT):
        im = Image.new('RGBA', (self.n, self.n)); solid = [q for q, c in self.g.items() if c[3] > 140]
        for (x, y) in solid:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < self.n and 0 <= q[1] < self.n and q not in self.g: im.putpixel(q, outline)
        for q, c in self.g.items(): im.putpixel(q, c)
        return im

def bamboo():
    # 죽도: 가죽 선혁 → 대나무 네 쪽과 마디 → 둥근 가죽 코등이 → 흰 가죽 손잡이
    a, b, n, m = 'e2cc7e', 'b8984a', 'a07c34', '7e5e24'; w, v = 'f4ecdc', 'c4b69c'
    i = Icon().diag(12, 1, [[w, v], [a, b], [a, b], [a, b], [n, m], [a, b], [a, b], [a, b], [n, m]])
    return i.grid(1, 9, dict(t='7a4a26', u='54301a', w=w, v=v, s='8c7a5c'), ['..tt.', '..wut', '.wv.u', 'wv...', 's....'])

def fan():
    # 철선: 활짝 편 쇠부채 — 접힌 살마다 밝고 어둡게, 가장자리는 벼린 날, 붉은 띠와 술
    i = Icon(); cx, cy = 3.2, 12.6
    for y in range(16):
        for x in range(16):
            dx, dy = x + .5 - cx, cy - y - .5; r = np.hypot(dx, dy); a = np.degrees(np.arctan2(dy, dx))
            if not (1.5 < r < 11.6 and 2 < a < 92): continue
            k = int((a - 2) // 15); lit = k % 2
            if r > 10.4: c = 'ffffff' if lit else 'c9c9c9'
            elif r > 9.2: c = 'c9c9c9' if lit else '7f7f7f'
            elif r > 7.8: c = 'c83a34' if lit else '8e2424'
            elif r > 4.6: c = '8a92a0' if lit else '5c6472'
            elif lit or r < 2.6: c = '4c4a52'
            else: continue
            i.px(x, y, c)
    return i.px(2, 12, 'e8c04c').px(3, 12, 'b88a28').px(2, 13, 'b88a28').px(1, 13, 'e84a40').px(1, 14, 'a82c28')

def hwando():
    # 환도: 살짝 휜 외날, 둥근 놋쇠 코등이, 검붉은 칼자루와 매듭 술
    W, L, D = STEEL['W'], STEEL['L'], STEEL['D']; i = Icon()
    for (x, y, r) in ((13, 1, (W,)), (12, 2, (W, L)), (12, 3, (W, D)), (11, 4, (W, D)), (10, 5, (W, D)), (9, 6, (W, L, D)), (8, 7, (W, L, D)), (7, 8, (W, L, D)), (6, 9, (L, D))):
        for k, c in enumerate(r): i.px(x + k, y, c)
    return i.grid(1, 8, dict(g='f0cc50', h='a87c1c', r='8c2c28', q='5c1a1a', t='e0503c', b='c89a30'), ['...gg....', '...hgg...', '...rhg...', '..rq.h...', '.rq......', 'bh.......', 't........'])

def wheels():
    # 풍화륜: 불꽃 날이 돋은 쇠고리 한 쌍 — 뒤의 것은 오른쪽 위, 앞의 것은 왼쪽 아래. 안쪽을 가로지르는 붉은 손잡이
    i = Icon(); pal = dict(W=STEEL['W'], L=STEEL['L'], D=STEEL['D'], r='e0483c', q='9c2424')
    def ring(x, y):
        for q in [(a, b) for a in range(16) for b in range(16) if np.hypot(a - x - 3.5, b - y - 3.5) < 5.3]: i.g.pop(q, None)     # 앞의 고리가 뒤의 고리를 가림 (외곽선 한 칸 띄움)
        i.grid(x, y, pal, ['..WWWL..', '.WWLLLL.', 'WW...rLD', 'WL..r.DD', 'WL.r..DD', 'LLq...DD', '.LDDDDD.', '..DDDD..'])
        for (a, b, c, d) in ((1, 0, 1, -1), (7, 1, 8, 1), (6, 7, 6, 8), (0, 6, -1, 6)): i.px(x + a, y + b, 'e8702c').px(x + c, y + d, 'ffd050')
    ring(7, 1); ring(2, 6)
    return i

def sickle():
    # 사슬낫: 나무 자루 끝에 굽은 날, 자루 밑동에서 늘어진 사슬과 추
    W, L, D = STEEL['W'], STEEL['L'], STEEL['D']; a, b = 'b0763c', '7a4c20'; s, d = 'd0d0d4', '7c7c84'; i = Icon()
    i.diag(9, 4, [[a, b]] * 7); i.px(10, 3, D).px(11, 3, 'e8c04c').px(10, 4, 'b88a28')
    i.grid(3, 1, dict(W=W, L=L, D=D), ['...WWWWW..', '..WWLLLLL.', '.WLD..DDL.', '.WD.......', 'WD........'])
    for (x, y, q) in ((4, 12, s), (5, 13, d), (6, 13, s), (7, 12, d), (8, 11, s), (9, 11, d), (10, 12, s), (11, 12, d)): i.px(x, y, q)
    return i.grid(12, 10, dict(k='5a5a62', l='9a9aa4', m='3c3c44'), ['.k.', 'klm', '.m.'])

def crescent():
    # 언월도: 붉은 자루, 금빛 용두 받침과 붉은 술, 배가 부른 초승달 날과 칼등의 가지
    W, L, D, K = (STEEL[k] for k in 'WLDK'); i = Icon(); i.diag(6, 9, [['b0401c', '7a1e0c']] * 5); i.px(1, 14, 'e8c04c').px(2, 14, 'a87c1c')
    i.grid(4, 1, dict(W=W, L=L, D=D, K=K, g='f0cc50', h='a87c1c', r='e8382c', q='9c1c1c'),
        ['.......WW..',
         '........LW.',
         '........DLW',
         '...L....DLW',
         '...DL..DDLW',
         '....DDDDLLW',
         '....gKDLLW.',
         '..ghgLLWW..',
         '...ghWW....',
         '....rr.....',
         '.....qr....',
         '......q....'])
    return i

def cleaver():
    # 참마도: 사람 키만 한 외날 — 두꺼운 칼등, 넓은 날, 비스듬히 잘린 끝, 흰 끈을 감은 긴 손잡이와 붉은 술
    W, L, D, K = (STEEL[k] for k in 'WLDK'); i = Icon()
    i.diag(12, 0, [[L, W], [D, L, W], [K, D, L, W], [K, D, L, L, W], [K, D, D, L, W], [K, D, L, L, W], [K, D, D, L, W], [K, D, L, L, W], [K, D, D, L, W], ['', K, L, W]])
    for q in ((14, 1), (14, 2), (13, 3)): i.g.pop(q, None) if q == (14, 2) else None
    i.grid(0, 9, dict(g='c89a30', h='7c5a18', b='2e2a30', w='d8d0c0', t='e0483c', q='8c2424'), ['...gh..', '..bwgh.', '.wb..h.', '.bw....', 'wb.....', 'tq.....'])
    return i

def halberd():
    # 방천화극: 곧은 창끝, 자루를 사이에 두고 마주 본 초승달 날 한 쌍, 붉은 자루와 술
    W, L, D = STEEL['W'], STEEL['L'], STEEL['D']; i = Icon(); i.diag(7, 7, [['c8501c', '86260e']] * 7); i.px(1, 13, 'e8c04c').px(1, 14, 'a87c1c')
    cx, cy = 9.6, 6.4
    for y in range(16):
        for x in range(16):
            dx, dy = x + .5 - cx, y + .5 - cy; r = np.hypot(dx, dy); across = abs(dx + dy) / 2 ** .5; along = abs(dx - dy) / 2 ** .5      # 자루에 수직·나란한 거리
            if 3.1 < r < 5.1 and across > 1.6 and along < 3.9: i.px(x, y, W if r > 4.2 else L if r > 3.6 else D)
    for k in range(5): i.px(10 + k, 5 - k, W).px(11 + k, 5 - k, L)
    i.px(14, 0, W); i.g.pop((15, 1), None)
    for (x, y, c) in ((8, 5, 'f0cc50'), (9, 6, 'f0cc50'), (10, 7, 'a87c1c'), (8, 6, 'f0cc50'), (9, 7, 'a87c1c'), (7, 6, 'e8382c'), (8, 8, 'e8382c'), (8, 9, '9c1c1c'), (6, 6, '9c1c1c')): i.px(x, y, c)
    return i

def runesword():
    # 고대 룬 대검: 룬 검의 청록 날을 돌빛 심으로 넓힌 대검, 날을 따라 켜진 룬 셋, 코등이에 박힌 골렘의 심장
    a, b, c, k, r = '7cf0e8', '38c3c3', '1b6060', '3c5a64', 'd8fffa'; i = Icon()
    i.diag(13, 1, [[a], [a, b], [a, k, b], [a, r, k, c], [a, k, k, c], [a, k, r, c], [a, k, k, c], [a, r, k, c], [a, k, k, c]])
    i.px(13, 1, a).px(14, 1, b)
    i.grid(1, 7, dict(g='f0d85c', h='b89a20', n='6e5a10', t='40e8d8', u='d8fffa', v='1c8c88', s='6c7480', d='464c56'),
        ['.gg.....', '.hgg....', '..htg...', '...vutgg', '..sdvhgh', '.sd..nh.', 'gn......', 'n.......'])
    return i

def haunted():
    # 귀신들린 장도: 날끝까지 긴 검보랏빛 칼, 칼등에서 피어오르는 귀화 세 가닥, 바랜 손잡이
    a, b, c = 'ecdcff', '9464dc', '3c2468'; i = Icon()
    i.diag(14, 0, [[a], [a, b], [a, c], [a, b], [a, c], [a, b], [a, c], [a, b], [a, c], [a, c]])
    for (x, y) in ((11, 2), (8, 5), (5, 8)):
        i.px(x, y, 'c89cff', 230).px(x - 1, y, '9c64f0', 215).px(x - 1, y - 1, 'c89cff', 215).px(x - 2, y - 1, '7a40d0', 190).px(x - 1, y - 2, '9c64f0', 170)
    i.grid(1, 9, dict(k='4a4252', m='2c2634', w='d4c8dc', v='8c7e96', r='d8405c'), ['..km...', '...km..', '..wvm..', '.wv....', 'wv.....', 'r......'])
    return i

def slayer():
    # 용살검: 은빛 날 한가운데 붉은 피홈, 위로 굽은 용뿔 코등이, 붉은 보석
    W, L, D = STEEL['W'], STEEL['L'], STEEL['D']; r, q = 'e8402c', 'a81c1c'; i = Icon()
    i.diag(13, 1, [[W], [W, L], [W, r, D], [W, q, D], [W, r, D], [W, q, D], [W, r, D], [W, q, D], [W, r, D], [L, D]])
    i.px(14, 1, L)
    i.grid(1, 5, dict(h='f4e4b8', j='c49a58', k='7a5430', e='ff5a3c', f='ffc8a0', g='d8a83c', n='8c6418', b='6c2420', c='421414'),
        ['..h......', '.hj......', '.jh......', '.jjhj....', '..kefh...', '...hehjjh', '..bc.jjh.', '.bc......', 'gn.......', 'n........'])
    return i

def staff():
    # 용 숨결의 지팡이: 검붉은 뿔을 깎은 자루에 금테, 벌린 용의 턱이 문 불씨
    a, b, c = 'a83428', '6c1c1c', '3c1014'; g, h = 'f0c848', 'a87c1c'; i = Icon()
    i.diag(8, 6, [[a, b], [g, h], [a, b], [a, b], [g, h], [a, b], [a, c], [g, h]])
    i.grid(6, 0, dict(a=a, b=b, c=c, y='fff0a0', o='ffb030', r='ff6420', h='f4e4b8', j='c49a58'),
        ['.....o...', '..hj.yo..', '..hjoyyo.', '..jaryyr.', '..aaborrh', '...aabbjj', '...aabcc.'])
    return i

def horn():
    # 용의 뿔: 굵고 검붉은 밑동에서 둥글게 휘어 상앗빛 끝으로 뾰족해지는, 마디진 뿔.
    i = Icon(); cx, cy, R = 11.2, 8.2, 6.1; lad = ['5c1c18', '8a3420', 'b0602c', 'd49a50', 'f0d08c', 'fff4d0']
    for y in range(16):
        for x in range(16):
            dx, dy = x + .5 - cx, y + .5 - cy; r = np.hypot(dx, dy); a = np.degrees(np.arctan2(-dy, -dx)); t = (a + 80) / 165        # 아래(-80도) → 왼쪽(0) → 위(85도)
            if not 0 <= t <= 1: continue
            w = 3.0 * (1 - t) ** .75 + .55; q = (r - R + .5 * (1 - t)) / w
            if abs(q) > 1: continue
            k = t * 5.2 + (.9 if q > .25 else -.2 if q > -.35 else -1.2); ridge = (t * 7.5) % 1 < .24 and t < .85
            i.px(x, y, lad[int(min(5, max(0, k - (1. if ridge else 0))))])
    return i

def greatblade():
    # 고룡대도 (22x22, 1배): 용비늘 칼등에 뿔가시가 솟고 날은 달군 금빛, 용머리 코등이와 붉은 끈 손잡이
    W, L = 'fff8e0', 'f4d48c'; m, n, o, p = 'c8503c', '9c2c28', '6c1a1e', '40101a'; i = Icon(22)
    rows = []
    for k in range(13):
        s = [n, o] if k % 2 else [o, n]
        rows.append([p, s[0], s[1], m, L, W] if k > 2 else ([L, W] if k == 0 else [m, L, W] if k == 1 else [n, m, L, W]))
    xs = [19, 18, 17, 14, 13, 12, 11, 10, 9, 8, 7, 6, 6]
    for k, r in enumerate(rows[:12]):
        for j, c in enumerate(r): i.px(xs[k] + j, 1 + k, c)
    for (x, y) in ((12, 4), (9, 7), (6, 10)): i.px(x, y, 'f4e4b8').px(x + 1, y, 'c49a58').px(x + 1, y + 1, '8a5a34').px(x, y - 1, 'fff4d8')     # 칼등의 뿔가시
    i.px(15, 2, 'f4e4b8').px(15, 3, 'c49a58')
    i.grid(1, 11, dict(g='ffdc60', h='d09a28', j='7c5410', e='ff5030', r='b83028', q='701818', w='f4e4b8', k='3a1012', b='c49a58'),
        ['...wb........',
         '...wgg.......',
         '....ghgg.....',
         '.....hegg....',
         '.....jhghgg..',
         '....rkjhjhgw.',
         '...rq..jj.wb.',
         '..rq.........',
         '.gh..........',
         'gj...........'])
    return i

def dangpa():
    # 당파: 가운데 긴 창날과 양옆으로 벌어져 위로 굽은 두 가지(山 자), 뿌리에 놋쇠 용머리, 붉은 술, 옻칠한 자루
    W, L, D = STEEL['W'], STEEL['L'], STEEL['D']; i = Icon(); i.diag(7, 8, [['a4481c', '6c2a10']] * 6); i.px(1, 14, 'e8c04c').px(2, 14, 'a87c1c')
    for (x, y, c) in ((14, 0, W), (13, 1, W), (14, 1, L), (12, 2, W), (13, 2, D), (11, 3, W), (12, 3, D), (10, 4, W), (11, 4, D), (10, 5, D)): i.px(x, y, c)      # 가운데 날
    for (x, y, c) in ((8, 0, W), (7, 1, W), (8, 1, L), (6, 2, W), (7, 2, D), (6, 3, W), (7, 3, L), (6, 4, L), (7, 4, D), (7, 5, L), (8, 5, D)): i.px(x, y, c)      # 왼쪽 가지
    for (x, y, c) in ((15, 6, W), (14, 7, W), (13, 8, W), (14, 8, D), (12, 9, L), (13, 9, D), (11, 9, L), (11, 8, W), (12, 8, L), (10, 8, D), (10, 7, L)): i.px(x, y, c)      # 오른쪽 가지
    for (x, y, c) in ((8, 6, 'f0cc50'), (9, 6, 'f0cc50'), (9, 5, 'f0cc50'), (9, 7, 'a87c1c'), (8, 7, 'a87c1c'), (6, 9, 'e8382c'), (8, 9, 'e8382c'), (8, 10, '9c1c1c'), (5, 9, '9c1c1c')): i.px(x, y, c)
    return i

def pyeongon():
    # 편곤: 붉게 옻칠한 긴 모편 끝에 쇠고리로 이은 짧은 자편 — 도리깨처럼 꺾여 늘어지고, 쇠띠와 징이 박혀 있음
    a, b, c = 'd84a2c', 'a02c1c', '641410'; W, L, D, K = (STEEL[k] for k in 'WLDK'); i = Icon()
    i.diag(8, 3, [[a, b]] * 10); i.px(9, 3, L).px(8, 3, W).px(8, 4, D).px(7, 4, L)                                         # 모편과 끝의 쇠 물미
    for (x, y) in ((3, 8), (1, 10)): i.px(x, y, 'e8c04c').px(x + 1, y, 'a87c1c')                                            # 손잡이의 놋쇠 띠
    i.px(0, 11, 'e8c04c').px(0, 12, 'a87c1c').px(1, 11, 'a87c1c')
    for (x, y, q) in ((10, 1, L), (11, 1, W), (12, 2, D), (10, 2, D), (11, 3, K)): i.px(x, y, q)                            # 고리
    rows = [(11, 4, 'WLD'), (11, 5, 'abc'), (11, 6, 'aWc'), (12, 7, 'abc'), (12, 8, 'LDK'), (12, 9, 'abc'), (12, 10, 'aWc'), (13, 11, 'abc'), (13, 12, 'WLD'), (13, 13, 'LDK')]
    pal = dict(W=W, L=L, D=D, K=K, a=a, b=b, c=c)
    for (x, y, q) in rows:
        for k, ch in enumerate(q): i.px(x + k, y, pal[ch])
    return i

def tigersword():
    # 사인검: 곧은 양날 검 — 먹빛 검신에 금으로 박은 별자리, 구름 모양 금 코등이, 쪽빛 손잡이와 청록 술
    W, L, D = STEEL['W'], STEEL['L'], STEEL['D']; n, m = '3c4a70', '2a3250'; y = 'ffdc60'; i = Icon()
    i.diag(14, 0, [[W], [W, L], [W, n, L], [W, y, D], [W, n, D], [W, m, D], [W, y, D], [W, n, D], [W, y, D], [W, m, D]])
    return i.grid(0, 7, dict(g='f8d860', h='c08c28', j='7c5414', q='24406c', w='6c94cc', t='38b0a0', u='1c6c64'),
        ['...gg....',
         '...hjg...',
         '....hgg..',
         '....qhgg.',
         '...wq.jhg',
         '..wq...gh',
         '.hq......',
         'gh.......',
         '.tu......'])

ROW = [('BAMBOO_SWORD', bamboo), ('IRON_FAN', fan), ('HWANDO', hwando), ('WIND_FIRE_WHEELS', wheels), ('CHAIN_SICKLE', sickle), ('CRESCENT_BLADE', crescent), ('HORSE_CLEAVER', cleaver), ('SKY_HALBERD', halberd),
       ('ANCIENT_RUNE_SWORD', runesword), ('HAUNTED_KATANA', haunted), ('DRAGON_SLAYER', slayer), ('DRAGON_BREATH_STAFF', staff), ('DRAGON_HORN', horn)]

JOSEON = [('DANGPA', dangpa), ('PYEONGON', pyeongon), ('FOUR_TIGER_SWORD', tigersword)]      # 57줄 11~13칸

# ── 에테르 점토 빛깔 (mk/forms/recolor.py) ──
SW = [(255, 182, 232), (214, 150, 236), (196, 164, 255), (124, 170, 255), (96, 190, 236), (150, 120, 240)]; CO, DEEP, WHITE = (62, 40, 118), (96, 66, 176), (250, 244, 255)
lerp = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def clay(im, seed):
    c = np.array(im); o = np.zeros_like(c); rgb = c[..., :3].astype(float); lum = rgb @ np.array([.3, .59, .11]); a = c[..., 3] > 0; inner = c[..., 3] > 140; lo, hi = np.percentile(lum[inner], 3), np.percentile(lum[inner], 97)
    for y in range(16):
        for x in range(16):
            if not a[y, x]: continue
            if not inner[y, x]: o[y, x] = CO + (int(c[y, x, 3]),); continue
            r, g, b = rgb[y, x]; L = min(1, max(0, (lum[y, x] - lo) / max(1, hi - lo))) ** .75; h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); k = (x * .28 + y * .30 + seed) % 6; base = lerp(SW[int(k)], SW[(int(k) + 1) % 6], k - int(k))
            if s > .18 and (h < .14 or h > .9) and r > b + 25: q = lerp(DEEP, lerp(base, (150, 120, 240), .55), L * .8)
            elif L < .35: q = lerp(lerp(base, DEEP, .45), base, L / .35)
            elif L < .8: q = base
            else: q = lerp(base, WHITE, (L - .8) / .2 * .85)
            o[y, x] = tuple(int(v) for v in q) + (255,)
    return Image.fromarray(o)

if __name__ == '__main__':
    args = sys.argv[1:]; ims = [f().image() for _, f in ROW]; big = greatblade().image()
    for (nm, _), im in zip(ROW, ims): print(nm, im.getbbox())
    clays = [clay(im, 12.2 + k * .37) for k, im in enumerate(ims[:8])]; jo = [f().image() for _, f in JOSEON]; jclay = [clay(im, 15.2 + k * .37) for k, im in enumerate(jo)]
    for (nm, _), im in zip(JOSEON, jo): print(nm, im.getbbox())
    if 'write' in args:
        p = A + 'items.png'; it = Image.open(p).convert('RGBA'); new = it.copy()
        for k, im in enumerate(ims): new.paste(im, (k * 16, 54 * 16))
        for k, im in enumerate(clays): new.paste(im, ((k + 1) * 16, 40 * 16))
        for k in range(3): new.paste(jo[k], ((10 + k) * 16, 56 * 16)); new.paste(jclay[k], ((9 + k) * 16, 40 * 16))
        new.save(p); p = A + 'items_hd.png'; hd = Image.open(p).convert('RGBA'); hd.paste(Image.new('RGBA', (32, 32)), (96, 0)); hd.paste(big, (96, 0)); hd.save(p)
    pv = [a for a in args if a.endswith('.png')]
    if pv:
        it = Image.open(A + 'items.png').convert('RGBA'); S = 9; W = Image.new('RGBA', (7 * 18 + 26, 4 * 20 + 4), (90, 86, 80, 255))
        for k, im in enumerate(ims): W.alpha_composite(im, (1 + k % 7 * 18, 1 + k // 7 * 19))
        W.alpha_composite(big, (128, 1))
        for k, im in enumerate(clays): W.alpha_composite(im, (1 + k * 18 % 144, 40))
        for k, (cx, cy) in enumerate(((9, 8), (15, 8), (12, 8), (1, 9), (3, 9), (14, 8), (7, 9))): W.alpha_composite(it.crop(((cx - 1) * 16, (cy - 1) * 16, cx * 16, cy * 16)), (1 + k * 18, 62))
        for k in range(3): W.paste((90, 86, 80, 255), (91 + k * 18, 20, 108 + k * 18, 37)); W.alpha_composite(jo[k], (91 + k * 18, 20)); W.alpha_composite(jclay[k], (91 + k * 18, 1))
        W.resize((W.width * S, W.height * S), 0).save(pv[0])
