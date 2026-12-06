# 도박사 동작 (새 밑그림 base_gambler.npy): 프레임 순서는 HeroSprite의 도박사 동작표 그대로 (66장)
import math, sys
import numpy as np
sys.path.insert(0, '/home/claude/work/heroes3')
from hanim import Rig, put, spark, F, XX, YY, idle2, run2, stop2, run_spd, SPD_BODY, run_v7, run_v8, stop_v8, walk_rig, run_v9
import hanim
hanim.RING = (10, 20, 16)   # 바깥 테두리도 퍼스널 컬러가 도는 검정
import make3

BASE = np.load('/home/claude/work/heroes3/base_gambler.npy')
A0 = BASE[..., 3] > 0
CARDM = np.zeros((F, F), bool)
make3.gambler_cards(BASE.copy(), CARDM)
SKIN = make3.skin_color(BASE, 'gambler')
EYEPX = make3.eye_pixels('gambler')

hand = CARDM | ((XX >= 13) & (XX <= 21) & (YY >= 33) & (YY <= 36))
ribbon = (XX <= 21) & (YY >= 5) & (YY <= 22) & ~hand                 # 모자의 초록 리본 자락
head = (YY <= 29) & ~hand & ~ribbon
hairL0 = (XX <= 21) & (YY >= 30) & (YY <= 36) & ~hand
hairL1 = (XX <= 21) & (YY >= 37) & (YY <= 44)
hairL2 = (XX <= 21) & (YY >= 45) & (YY <= 52)
hairR0 = (XX >= 42) & (YY >= 30) & (YY <= 37)
hairR1 = (XX >= 42) & (YY >= 38) & (YY <= 47)
hairs = hairL0 | hairL1 | hairL2 | hairR0 | hairR1
legL = (YY >= 50) & (YY <= 56) & (XX >= 22) & (XX <= 28)
legR = (YY >= 50) & (YY <= 56) & (XX >= 29) & (XX <= 35)
footL = (YY >= 57) & (XX >= 22) & (XX <= 28)
footR = (YY >= 57) & (XX >= 29) & (XX <= 35)
coatL = (XX <= 21) & (YY >= 53) & (YY <= 56) & ~hairs
hemL = (XX <= 21) & (YY >= 57)
coatR = (XX >= 36) & (YY >= 45) & (YY <= 53) & ~hairs
hemR = (XX >= 36) & (YY >= 54)
torso = ~(hand | head | ribbon | hairs | legL | legR | footL | footR | coatL | hemL | coatR | hemR)
parts = dict(hemL=hemL, hemR=hemR, coatL=coatL, coatR=coatR, hairL2=hairL2, hairL1=hairL1, hairL0=hairL0, hairR1=hairR1, hairR0=hairR0,
             legL=legL, legR=legR, footL=footL, footR=footR, torso=torso, head=head, ribbon=ribbon, hand=hand)

def eyes(img, state):
    return make3.draw_eyes(img, 'gambler', state, SKIN)

R = Rig(BASE, parts, ['hemL', 'hemR', 'coatL', 'coatR', 'hairL2', 'hairL1', 'hairL0', 'hairR1', 'hairR0', 'legL', 'legR', 'footL', 'footR', 'torso', 'head', 'ribbon', 'hand'],
        ['torso', 'head', 'ribbon', 'hand', 'hairL0', 'hairL1', 'hairL2', 'hairR0', 'hairR1'], eyes=eyes, hide=CARDM,
        headed=('ribbon', 'hairL0', 'hairR0'))

CE = (40, 34, 48); CF = (236, 234, 240); CG = (70, 160, 76); GOLD = (232, 196, 110)
def card(img, cx, cy, flip=0):
    """날리는 카드 한 장 (앞 3x5 흰 앞면·초록 문양 / 옆 1x5 / 뒷면 짙은 초록)"""
    if flip == 1:
        for j in range(5): put(img, cx, cy - 2 + j, CF if j % 2 else CE)
        return
    for j in range(5):
        for i in range(3):
            e = i in (0, 2) or j in (0, 4)
            put(img, cx - 1 + i, cy - 2 + j, (GOLD if flip == 2 else CE) if e else ((40, 96, 58) if flip == 2 else CF))
    put(img, cx, cy, CG if flip != 2 else GOLD)

def scroll(o, w):
    P = [(150, 120, 80), (214, 196, 160), (240, 228, 200)]
    for y in range(36, 41):
        for x in range(33 - w, 34 + w): put(o, x, y, P[1] if y in (36, 40) else P[2])
    if w >= 3:
        for y in (37, 38, 39):
            for x in range(31, 36, 2): put(o, x, y, P[0])

if __name__ == '__main__':
    IDLE, OFFS = idle2(R, hairL=('hairL0', 'hairL1', 'hairL2'), hairR=('hairR0', 'hairR1'))
    BLINK = R.blink(OFFS[5])
    # 걸음: 정령사처럼 몸 전체가 통통 이동하며 발을 번갈아 내딛고, 머리·모자 리본이 차례로 늦게, 긴 머리는 뒤로 살짝 날리며 흔들림, 카드 손도 한 박자 늦게
    RW = walk_rig(R, (YY >= 56) & (XX >= 23) & (XX <= 29), (YY >= 56) & (XX >= 30) & (XX <= 37))
    RUN = run_v9(RW, R, hairL=('hairL0', 'hairL1', 'hairL2'), hairR=('hairR0', 'hairR1'), bows=('ribbon',), lag=('hand',), top=int(np.where(A0)[0].min()))
    STOP = stop_v8(R, hairL=('hairL0', 'hairL1', 'hairL2'), hairR=('hairR0', 'hairR1'), bows=('ribbon',))
    # 공격: 카드 손을 뒤로 젖혔다가 앞으로 휘둘러 던짐 → 카드가 몸 앞을 지나 일자로 날아감
    ATTACK = []
    for off, cd in (({'hand': (-1, 0)}, None),
                    ({'hand': (-1, -1), 'upper': (-1, 0)}, None),
                    ({'hand': (1, 1), 'upper': (1, 0)}, (46, 33, 0)),
                    ({'hand': (2, 1), 'upper': (1, 0)}, (53, 32, 0)),
                    ({'hand': (1, 0)}, (60, 31, 1)),
                    ({'hand': (1, 0)}, None),
                    ({}, None)):
        def ex(o, cd=cd):
            if cd:
                card(o, *cd)
                for d in (3, 5, 7): put(o, cd[0] - d, cd[1], (255, 250, 236), 200 - d * 20)
        ATTACK.append(R.add(R.compose(off, extra=ex)))
    # 조작: 살짝 숙여 카드를 앞으로 내밀고 꼼지락
    OPERATE = []
    for i, (hx, hy) in enumerate(((1, 0), (1, 1), (1, 1), (2, 1), (1, 1))):
        def ex(o, i=i, hx=hx, hy=hy):
            if i in (2, 4): spark(o, 21 + hx, 27 + hy, 1, GOLD)
        OPERATE.append(R.add(R.compose({'upper': (0, 1), 'hand': (hx, hy)}, extra=ex)))
    FLY = R.fly()
    # 읽기: 카드를 거두고 두루마리를 펼쳐 내려다봄
    READ = [R.add(R.compose({'head': (0, 1)}, hide=True, extra=lambda o: scroll(o, 1))),
            R.add(R.compose({'head': (0, 1)}, eye='half', hide=True, extra=lambda o: scroll(o, 3))),
            R.add(R.compose({'head': (0, 2)}, eye='half', hide=True, extra=lambda o: scroll(o, 3))),
            R.add(R.compose({'head': (0, 1)}, hide=True, extra=lambda o: scroll(o, 1)))]
    # 쓰러짐: 카드가 손에서 흩어짐 (7장)
    SCAT = [[], [], [(16, 34, 1), (22, 36, 0)], [(12, 44, 0), (24, 48, 1), (40, 50, 2)], [(10, 54, 2), (25, 58, 0), (44, 57, 1)],
            [(9, 60, 2), (26, 61, 0), (46, 60, 2)], [(9, 60, 2), (26, 61, 0), (46, 60, 2)]]
    DIE = []
    for k, (off, e) in enumerate(R.DIE[:7]):
        off = dict(off); off['hand'] = (0, 1)
        def ex(o, k=k):
            for c in SCAT[k]: card(o, *c)
        DIE.append(R.add(R.compose(off, eye=e, hide=k >= 2, extra=ex)))
    # 고유 대기 1: 카드 한 장을 위로 튕겨 올려 빙글 돌리다 받음
    FLIP = []
    ys = [None, 23, 20, 18, 17, 18, 20, 23, None, None]
    fl = [0, 0, 1, 2, 1, 0, 1, 2, 0, 0]
    for t in range(10):
        def ex(o, t=t):
            if ys[t] is not None: card(o, 15, ys[t], fl[t])
            if t == 4: spark(o, 18, 14, 1, GOLD)
        h = (0, 1) if t in (0, 8) else ((0, -1) if t in (1, 7) else (0, 0))
        FLIP.append(R.add(R.compose({'hand': h, 'upper': (0, 1 if t in (0, 8) else 0)}, extra=ex)))
    # 고유 대기 2: 카드 부채를 얼굴 곁으로 당겨 슬쩍 보고 눈웃음 → 반짝
    PEEK = []
    for (h, e, g) in (((1, 0), None, 0), ((1, 0), None, 0), ((2, -1), 'half', 0), ((2, -1), 'closed', 1), ((2, -1), 'closed', 2),
                      ((2, -1), 'closed', 1), ((1, 0), None, 0), ((0, 0), None, 0)):
        def ex(o, g=g, h=h):
            if g: spark(o, 13 + h[0], 25 + h[1], g, GOLD)
        PEEK.append(R.add(R.compose({'hand': h}, eye=e, extra=ex)))
    TABLE = dict(idle=IDLE, blink=BLINK, run=RUN, stop=STOP, attack=ATTACK, operate=OPERATE, fly=FLY, read=READ, die=DIE, flip=FLIP, peek=PEEK)
    order = sum(TABLE.values(), [])
    assert order == list(range(66)), order
    R.sheet().save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/gambler_hd_new.png')
    R.review(TABLE, '/tmp/rv_gambler.png')
    print(len(R.frames))
