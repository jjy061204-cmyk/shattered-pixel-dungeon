# 마법 기사 동작 (새 밑그림 base_magic_knight.npy). 곁에 떠 있는 에테르 점토(보랏빛 구슬)가 칼날·두루마리·하트로 빚어짐
# 시트: 한 줄 32프레임 (2048 x 256)
import math, sys
import numpy as np
sys.path.insert(0, '/home/claude/work/heroes3')
from hanim import Rig, put, spark, F, XX, YY, idle2, run2, stop2, run_spd, SPD_BODY, run_v7, run_v8, stop_v8, V8_BOB, WALK_BOB, walk_rig, run_v9
import hanim
hanim.RING = (16, 10, 32)   # 바깥 테두리도 퍼스널 컬러가 도는 검정
import make3

BASE = np.load('/home/claude/work/heroes3/base_magic_knight.npy')
A0 = BASE[..., 3] > 0
SKIN = make3.skin_color(BASE, 'magic_knight')

bow = (XX >= 14) & (XX <= 26) & (YY >= 9) & (YY <= 23)            # 검은 리본 + 금 별 (머리 왼쪽)
hairL0 = (XX <= 22) & (YY >= 24) & (YY <= 27)                      # 뒤쪽(왼쪽) 옆머리
hairL1 = (XX <= 22) & (YY >= 28) & (YY <= 30)
hairR0 = (XX >= 41) & (YY >= 18) & (YY <= 24)                      # 앞쪽(오른쪽) 옆머리
hairR1 = (XX >= 41) & (YY >= 25) & (YY <= 30)
head = (YY <= 30) & ~(bow | hairL0 | hairL1 | hairR0 | hairR1)
legL = (YY >= 50) & (YY <= 56) & (XX >= 17) & (XX <= 26)
legR = (YY >= 50) & (YY <= 56) & (XX >= 29) & (XX <= 38)
footL = (YY >= 57) & (XX >= 17) & (XX <= 26)
footR = (YY >= 57) & (XX >= 29) & (XX <= 38)
coatL = (YY >= 41) & (YY <= 50) & (XX <= 22) & ~legL & ~footL
hemL = (YY >= 51) & (XX <= 22) & ~legL & ~footL
coatR = (YY >= 41) & (YY <= 50) & (XX >= 39) & ~legR & ~footR
hemR = (YY >= 51) & (XX >= 39) & ~legR & ~footR
torso = ~(head | bow | hairL0 | hairL1 | hairR0 | hairR1 | legL | legR | footL | footR | coatL | hemL | coatR | hemR)
parts = dict(hemL=hemL, hemR=hemR, coatL=coatL, coatR=coatR, legL=legL, legR=legR, footL=footL, footR=footR, torso=torso,
             hairL1=hairL1, hairL0=hairL0, hairR1=hairR1, hairR0=hairR0, head=head, bow=bow)

def eyes(img, state):
    return make3.draw_eyes(img, 'magic_knight', state, SKIN)

R = Rig(BASE, parts, ['hemL', 'hemR', 'coatL', 'coatR', 'legL', 'legR', 'footL', 'footR', 'torso',
                      'hairL1', 'hairL0', 'hairR1', 'hairR0', 'head', 'bow'],
        ['torso', 'head', 'bow', 'hairL0', 'hairL1', 'hairR0', 'hairR1'], eyes=eyes,
        headed=('bow', 'hairL0', 'hairL1', 'hairR0', 'hairR1'))

E = [(44, 30, 104), (88, 72, 200), (150, 132, 250), (222, 214, 255)]
PINK = [(176, 60, 120), (236, 110, 168), (255, 176, 214)]
def orb(img, cx, cy, t=0, size=2):
    """에테르 점토 구슬 + 불꽃처럼 일렁이는 끝"""
    if size <= 0: return
    if size == 1:
        put(img, cx, cy, E[2]); put(img, cx + 1, cy, E[1]); put(img, cx, cy + 1, E[1]); put(img, cx + 1, cy + 1, E[0]); return
    r = size
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = dx * dx + dy * dy
            if d > r * r + 0.5: continue
            c = E[3] if (dx, dy) == (-1, -1) else (E[2] if dx + dy < -1 else (E[1] if d < r * r - 1 else E[0]))
            put(img, cx + dx, cy + dy, c)
    # 위로 일렁이는 불꽃 끝 (프레임마다 흔들림)
    fx = [0, 1, 0, -1][t % 4]
    put(img, cx + fx, cy - r - 1, E[2]); put(img, cx + fx + (1 if t % 2 else -1), cy - r - 2, E[1], 170)
    put(img, cx - fx + 1, cy - r - 1, E[1], 200)

def motes(img, pts, c=None):
    for (x, y) in pts: put(img, x, y, c or E[3])

def line(img, x0, y0, x1, y1, c, a=255, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1); y = y0 + (y1 - y0) * i / max(1, n - 1)
        put(img, x, y, c, a)
        if w > 1: put(img, x, y + 1, c, a)

def blade(img, x0, y0, x1, y1):
    """에테르 칼날: 빛나는 심 + 보랏빛 테"""
    line(img, x0, y0 + 1, x1, y1 + 1, E[1])
    line(img, x0, y0, x1, y1, E[3])
    put(img, x1, y1, (255, 255, 255))

def heart(img, cx, cy, s=1):
    pat = ['.#.#.', '#####', '.###.', '..#..'] if s else ['#.#', '###', '.#.']
    for j, r in enumerate(pat):
        for i, ch in enumerate(r):
            if ch == '#': put(img, cx - len(r) // 2 + i, cy - 1 + j, PINK[2] if (i + j) < 2 else PINK[1])

def ears(img, dy=0, droop=0):
    """머리 위 고양이 귀 (에테르로 빚은 보랏빛)"""
    for (bx, side) in ((26, -1), (37, 1)):
        for j in range(4):
            w = j + 1
            for i in range(w):
                x = bx + (i if side > 0 else -i) + (droop * side if j < 2 else 0)
                put(img, x, 9 - 3 + j + dy + (droop if j < 2 else 0), E[2] if i == 0 else E[1])
        put(img, bx + side, 8 + dy, PINK[2])

def blush(img, level, dy=0):
    if level <= 0: return
    k = {1: 0.0, 2: 0.25, 3: 0.5}[level]
    for y in range(21 + dy, 30 + dy):
        for x in range(25, 40):
            if img[y, x, 3] == 0: continue
            c = img[y, x, :3].astype(int)
            if c.mean() > 185 and c[0] > 200 and k > 0:
                img[y, x, :3] = (c + (np.array((255, 130, 165)) - c) * k).astype(np.uint8)
    for (x, y) in ((26, 27), (27, 27), (37, 27), (38, 27)):
        put(img, x, y + dy, PINK[1] if level < 3 else PINK[0])

def sweat(img, x, y):
    put(img, x, y, (180, 220, 255)); put(img, x, y + 1, (120, 180, 240)); put(img, x - 1, y + 1, (200, 236, 255))

def steam(img, t, dy=0):
    for (x, y) in ((22, 7), (21, 5), (41, 6), (43, 4), (32, 3))[: 2 + t % 3]:
        put(img, x + (t % 2), y + dy - (t % 2), (236, 236, 244), 190)

if __name__ == '__main__':
    OX, OY = 48, 36   # 점토 구슬 기본 자리
    IDLE, OFFS = idle2(R, extra=lambda o, t: orb(o, OX, OY + (1 if 2 <= t <= 5 else 0), t))
    BLINK = R.blink(OFFS[5], extra=lambda o: orb(o, OX, OY + 1, 1))
    # 걸음: 정령사처럼 몸 전체가 통통 이동하며 발을 번갈아 내딛고, 머리·리본·옆머리가 차례로 늦게 따라오고 망토 자락이 산들. 점토 구슬도 한 박자 늦게 둥실
    RW = walk_rig(R, (YY >= 52) & (XX >= 19) & (XX <= 28) & ~((YY <= 56) & (XX <= 20)), (YY >= 52) & (XX >= 31) & (XX <= 38))
    RUN = run_v9(RW, R, hairL=('hairL0', 'hairL1'), hairR=('hairR0', 'hairR1'), bows=('bow',),
                 extra=lambda o, t, b: orb(o, OX - 1, OY + V8_BOB[(t - 1) % 8], t))
    STOP = stop_v8(R, hairL=('hairL0', 'hairL1'), hairR=('hairR0', 'hairR1'), bows=('bow',), extra=lambda o: orb(o, OX, OY, 0))
    # 공격 (9장): 점토를 손 앞에 모아 칼날로 뽑음 → 치켜듦 → 내려벰(잔상 호) → 끝 섬광 → 빛가루로 풀려 돌아감
    def atk(i):
        def ex(o):
            if i == 0: orb(o, 45, 40, 1, 2); motes(o, [(48, 37), (47, 43)])
            elif i == 1: blade(o, 44, 42, 46, 30); orb(o, 44, 42, 0, 1)
            elif i == 2: blade(o, 43, 40, 49, 22); spark(o, 49, 21, 2, E[2])
            elif i == 3:
                for k, (x, y) in enumerate(((49, 22), (54, 26), (57, 32))): line(o, 43, 40, x, y, E[1], 90 + 40 * k)
                blade(o, 43, 40, 58, 36)
            elif i == 4:
                for k, (x, y) in enumerate(((50, 23), (56, 29), (59, 36), (58, 42))): line(o, 44, 41, x, y, E[2], 70 + 35 * k)
                blade(o, 44, 41, 57, 48)
            elif i == 5:
                blade(o, 44, 42, 54, 52); spark(o, 55, 53, 3, E[2])
            elif i == 6:
                motes(o, [(46, 44), (49, 47), (52, 50), (50, 44), (54, 47)], E[2]); motes(o, [(47, 41), (51, 45)])
            elif i == 7:
                motes(o, [(47, 39), (49, 41), (51, 38)], E[2]); orb(o, OX - 1, OY + 2, 0, 1)
            else:
                orb(o, OX, OY, 1)
        return ex
    AOFF = [{}, {}, {'upper': (-1, 0)}, {'upper': (1, 0)}, {'upper': (1, 0)}, {'upper': (1, 0)}, {}, {}, {}]
    ATTACK = [R.add(R.compose(AOFF[i], extra=atk(i))) for i in range(9)]
    # 조작 (6장): 앞쪽 바닥을 보고 웅크려 점토를 바닥에 대며 반짝
    OPERATE = []
    for i, (u, ox, oy) in enumerate(((1, 47, 40), (1, 46, 46), (2, 45, 52), (2, 45, 54), (1, 46, 48), (0, OX, OY))):
        def ex(o, i=i, ox=ox, oy=oy):
            orb(o, ox, oy, i, 2 if i in (0, 5) else 1)
            if i == 3: spark(o, 46, 57, 2, E[2]); motes(o, [(42, 58), (50, 57)])
        OPERATE.append(R.add(R.compose({'upper': (0, u)}, extra=ex)))
    FLY = R.fly(extra=lambda o: orb(o, OX, OY - 2, 2))
    # 읽기 (6장): 점토에서 두루마리가 빚어짐 → 펼침 → 읽음 → 빛남 → 빛가루가 점토로 스며듦
    P = [(130, 110, 200), (214, 206, 246), (244, 240, 255)]
    def scroll(o, w, glow=False):
        for y in range(36, 41):
            for x in range(33 - w, 34 + w): put(o, x, y, P[1] if y in (36, 40) else (E[3] if glow else P[2]))
        if w >= 3:
            for y in (37, 38, 39):
                for x in range(31, 36, 2): put(o, x, y, P[0])
    READ = [R.add(R.compose({}, extra=lambda o: (orb(o, 38, 38, 0, 2), motes(o, [(42, 36)])))),
            R.add(R.compose({'head': (0, 1)}, extra=lambda o: scroll(o, 1))),
            R.add(R.compose({'head': (0, 1)}, eye='half', extra=lambda o: scroll(o, 3))),
            R.add(R.compose({'head': (0, 2)}, eye='half', extra=lambda o: scroll(o, 3))),
            R.add(R.compose({'head': (0, 1)}, extra=lambda o: (scroll(o, 3, True), spark(o, 40, 35, 2, E[2])))),
            R.add(R.compose({}, extra=lambda o: (motes(o, [(36, 38), (40, 37), (44, 36)], E[2]), orb(o, OX, OY, 0, 1))))]
    # 쓰러짐 (8장): 점토가 희미한 빛가루로
    DIE = []
    for k, (off, e) in enumerate(R.DIE):
        def ex(o, k=k):
            if k < 3: orb(o, OX + k, OY + 3 * k, k, 2 if k < 2 else 1)
            elif k < 6: motes(o, [(OX + k, OY + 8 + k), (OX + 3, OY + 12 + k), (OX - 2, OY + 10 + k)][: 6 - k], E[2])
        DIE.append(R.add(R.compose(off, eye=e, extra=ex)))
    # 고유 1 (10장): 점토를 손 앞에 끌어모아 동그랗게 빚었다가 다시 풀어 놓음
    KNEAD = []
    seq = [(OX, OY, 2), (44, 39, 2), (39, 41, 2), (34, 42, 2), (33, 42, 3), (33, 43, 3), (33, 42, 3), (35, 42, 2), (41, 40, 2), (OX, OY, 2)]
    for i, (x, y, s) in enumerate(seq):
        def ex(o, i=i, x=x, y=y, s=s):
            orb(o, x, y, i, s)
            if i == 5:
                for (dx, dy) in ((-4, 0), (4, 0), (-3, -2), (3, -2)): put(o, x + dx, y + dy, E[1])
            if i == 6: spark(o, x + 3, y - 3, 2, E[2])
        KNEAD.append(R.add(R.compose({'head': (0, 1 if 3 <= i <= 7 else 0)}, eye='half' if i == 6 else None, extra=ex)))
    # 고유 2 (10장): 기사의 경례 — 점토를 곧은 빛의 칼날로 빚어 세웠다가 내림 (행동 전용)
    SALUTE = []
    for i in range(10):
        def ex(o, i=i):
            if i == 0: orb(o, OX, OY, 0, 2)
            elif i == 1: orb(o, 40, 38, 1, 2)
            elif i == 2: blade(o, 39, 40, 39, 30); orb(o, 39, 41, 0, 1)
            elif 3 <= i <= 6:
                blade(o, 38, 40, 38, 14)
                if i == 4: spark(o, 38, 13, 3, E[2])
                if i == 5: spark(o, 38, 13, 2, E[2])
            elif i == 7: blade(o, 39, 41, 48, 48)
            elif i == 8: motes(o, [(44, 44), (47, 41), (49, 38)], E[2]); orb(o, OX - 1, OY + 1, 0, 1)
            else: orb(o, OX, OY, 0, 2)
        off = {'head': (0, 1)} if 3 <= i <= 6 else {}
        SALUTE.append(R.add(R.compose(off, eye='half' if i in (4, 5) else None, extra=ex)))
    # 고유 3 (24장): 혼자 귀여운 포즈 연습 → 문득 정신이 들어 얼굴이 빨개지고 아무 일 없었던 척
    def flipped(img): return img[:, ::-1].copy()
    CUTE = []
    def cute(off=None, eye=None, ex=None, flip=False):
        im = R.compose(off or {}, eye=eye, extra=ex)
        if flip: im = flipped(im)
        CUTE.append(R.add(im))
    cute(ex=lambda o: orb(o, OX, OY, 0, 2))
    cute(flip=True, ex=lambda o: orb(o, OX, OY, 1, 2))                               # 뒤돌아 아무도 없는지 확인
    cute(flip=True, eye='half', ex=lambda o: orb(o, OX, OY, 2, 2))
    cute(ex=lambda o: orb(o, 44, 32, 3, 2))                                          # 점토가 떠올라
    cute(ex=lambda o: heart(o, 44, 30))                                              # 하트로 빚어짐
    cute({'all': (0, -1)}, 'closed', lambda o: heart(o, 44, 29))                     # 통통 (눈웃음)
    cute({}, 'closed', lambda o: heart(o, 44, 30))
    cute({'all': (0, -1)}, 'closed', lambda o: heart(o, 44, 29))
    cute({}, None, lambda o: (heart(o, 36, 18, 0), heart(o, 30, 18, 0)))            # 하트가 둘로 나뉘어 머리 위로
    cute({}, None, lambda o: ears(o))                                                # 고양이 귀
    cute({'head': (1, 0)}, 'closed', lambda o: (ears(o, 0), heart(o, 40, 27, 0)))   # 갸웃 + 볼에 작은 하트
    cute({'head': (-1, 0)}, 'closed', lambda o: (ears(o, -1), heart(o, 40, 27, 0)))  # 귀 까딱
    cute({'head': (1, 0)}, 'closed', lambda o: (ears(o, 0), heart(o, 40, 27, 0)))
    cute({}, None, lambda o: ears(o))                                                # 멈칫
    cute({}, None, lambda o: (ears(o), blush(o, 1)))                                 # 볼부터 빨개짐
    cute({}, None, lambda o: (ears(o, 0, 1), blush(o, 2), sweat(o, 41, 18)))         # 귀가 처지고 식은땀
    cute({'all': (1, 0)}, None, lambda o: (ears(o, 0, 1), blush(o, 3), sweat(o, 42, 19), steam(o, 0)))   # 부들부들, 김
    cute({'all': (-1, 0)}, None, lambda o: (ears(o, 0, 1), blush(o, 3), sweat(o, 41, 21), steam(o, 1)))
    cute({'all': (1, 0)}, 'closed', lambda o: (ears(o, 0, 1), blush(o, 3), steam(o, 2)))
    cute({}, 'closed', lambda o: (blush(o, 3), motes(o, [(24, 6), (27, 4), (37, 5), (40, 7), (32, 3)], E[2]), spark(o, 26, 8, 1, E[2]), spark(o, 38, 8, 1, E[2])))  # 귀가 펑
    cute({}, None, lambda o: (blush(o, 2), orb(o, OX, OY, 0, 1)), flip=True)         # 홱 돌아섬
    cute({}, None, lambda o: (blush(o, 1), orb(o, OX, OY, 1, 2)), flip=True)
    cute({}, 'half', lambda o: orb(o, OX, OY, 2, 2))                                 # 다시 앞을 보며 아무 일 없었던 척
    cute({}, None, lambda o: orb(o, OX, OY, 3, 2))
    TABLE = dict(idle=IDLE, blink=BLINK, run=RUN, stop=STOP, attack=ATTACK, operate=OPERATE, fly=FLY, read=READ, die=DIE,
                 knead=KNEAD, salute=SALUTE, cute=CUTE)
    order = sum(TABLE.values(), [])
    assert order == list(range(len(R.frames))), order
    R.sheet(cols=32).save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/mk_hd_new.png')
    R.review(TABLE, '/tmp/rv_mk.png', 1)
    import json; json.dump({k: v for k, v in TABLE.items()}, open('/home/claude/work/heroes3/table_mk.json', 'w'))
    print(len(R.frames), {k: (v[0], v[-1]) for k, v in TABLE.items()})
