# 테이머 동작 (새 밑그림 base_tamer.npy): 프레임 순서는 HeroSprite의 테이머 동작표 그대로 (67장)
import math, sys
import numpy as np
sys.path.insert(0, '/home/claude/work/heroes3')
from hanim import Rig, put, spark, F, XX, YY, idle2, run2, stop2, run_spd, SPD_BODY, run_v7, run_v8, stop_v8, walk_rig, run_v9
import hanim
hanim.RING = (30, 12, 10)   # 바깥 테두리도 퍼스널 컬러가 도는 검정
import make3

BASE = np.load('/home/claude/work/heroes3/base_tamer.npy')
A0 = BASE[..., 3] > 0
SKIN = make3.skin_color(BASE, 'tamer')
r_, g_, b_ = [BASE[..., i].astype(int) for i in range(3)]
CAPS = A0 & (b_ > r_ + 40) & (b_ > 120) & (XX >= 38) & (YY >= 33) & (YY <= 41)

hand = (XX >= 38) & (XX <= 46) & (YY >= 33) & (YY <= 41)
hairL = (XX >= 15) & (XX <= 20) & (YY >= 21) & (YY <= 29)        # 뒤쪽(왼쪽) 옆머리
hairR = (XX >= 37) & (XX <= 41) & (YY >= 21) & (YY <= 29)        # 앞쪽 옆머리
head = (YY <= 29) & (XX >= 15) & ~hand & ~hairL & ~hairR
pack = (XX <= 21) & (YY >= 26) & (YY <= 45) & ~head & ~hairL
lantern = (XX >= 25) & (XX <= 31) & (YY >= 43) & (YY <= 48)
legL = (YY >= 48) & (YY <= 56) & (XX >= 22) & (XX <= 29) & ~lantern
legR = (YY >= 48) & (YY <= 56) & (XX >= 30) & (XX <= 38) & ~lantern
footL = (YY >= 57) & (XX >= 22) & (XX <= 29)
footR = (YY >= 57) & (XX >= 30) & (XX <= 38)
coatL = (XX <= 21) & (YY >= 46) & (YY <= 52) & ~pack
hemL = (XX <= 21) & (YY >= 53)
coatR = (XX >= 39) & (YY >= 42) & (YY <= 52) & ~hand
hemR = (XX >= 39) & (YY >= 53)
torso = ~(hand | head | hairL | hairR | pack | lantern | legL | legR | footL | footR | coatL | hemL | coatR | hemR)
parts = dict(hemL=hemL, hemR=hemR, coatL=coatL, coatR=coatR, pack=pack, legL=legL, legR=legR, footL=footL, footR=footR, torso=torso,
             hairL=hairL, hairR=hairR, lantern=lantern, head=head, hand=hand)

def eyes(img, state):
    return make3.draw_eyes(img, 'tamer', state, SKIN)

R = Rig(BASE, parts, ['hemL', 'hemR', 'coatL', 'coatR', 'pack', 'legL', 'legR', 'footL', 'footR', 'torso', 'lantern', 'hairL', 'hairR', 'head', 'hand'],
        ['torso', 'head', 'hand', 'pack', 'lantern', 'hairL', 'hairR'], eyes=eyes, hide=CAPS, headed=('hairL', 'hairR'))

CAP = [(20, 70, 140), (50, 150, 230), (120, 220, 255), (230, 252, 255)]
SHELL = (60, 52, 58)
def capsule(img, cx, cy, glow=1):
    """캡슐 (4x3): 짙은 테두리 안에 푸른 핵, glow가 크면 빛이 번짐"""
    for (dx, dy, c) in ((-1, -1, SHELL), (0, -1, SHELL), (1, -1, SHELL), (2, -1, SHELL),
                        (-1, 0, CAP[1]), (0, 0, CAP[3]), (1, 0, CAP[2]), (2, 0, CAP[1]),
                        (-1, 1, CAP[0]), (0, 1, CAP[1]), (1, 1, CAP[1]), (2, 1, CAP[0])):
        put(img, cx + dx, cy + dy, c)
    if glow >= 2:
        for (dx, dy) in ((-2, 0), (3, 0), (0, -2), (1, 2)): put(img, cx + dx, cy + dy, CAP[2], 150)
def pulse(img, k, off=(0, 0)):
    """손에 든 캡슐 핵의 맥동"""
    if k: put(img, 42 + off[0], 38 + off[1], CAP[3]); put(img, 41 + off[0], 38 + off[1], CAP[2])

def scroll(o, w):
    P = [(150, 120, 80), (214, 196, 160), (240, 228, 200)]
    for y in range(36, 41):
        for x in range(33 - w, 34 + w): put(o, x, y, P[1] if y in (36, 40) else P[2])
    if w >= 3:
        for y in (37, 38, 39):
            for x in range(31, 36, 2): put(o, x, y, P[0])

if __name__ == '__main__':
    IDLE, OFFS = idle2(R, extra=lambda o, t: pulse(o, t in (2, 3), (0, 1 if 2 <= t <= 5 else 0)))
    BLINK = R.blink(OFFS[5])
    # 걸음: 정령사처럼 몸 전체가 통통 이동하며 발을 번갈아 내딛고, 머리가 한 박자 늦고 옆머리는 그다음 박자에 톡, 배낭도 한 박자 늦게 들썩, 등불은 살짝 흔들림
    # 걸음 v9: 코트 아래로 보이는 다리·부츠(56줄 아래)만 다리로 — 정령사처럼 몸 전체가 통통, 그 사이 발을 번갈아 1칸 내딛음
    #  다리 = 코트 아래 흰 스타킹(46~55줄) + 부츠(56줄 아래). 스타킹이 몸통에 남으면 부츠만 따로 움직여 다리가 꺾여 보임
    WLEG_L = (((YY >= 48) & (YY <= 49) & (XX >= 27) & (XX <= 31)) | ((YY >= 50) & (YY <= 55) & (XX >= 26) & (XX <= 31))
              | ((YY >= 56) & (XX >= 22) & (XX <= 31)))
    WLEG_R = (((YY == 46) & (XX >= 35) & (XX <= 39)) | ((YY >= 47) & (YY <= 55) & (XX >= 32) & (XX <= 39) & ~((YY <= 52) & (XX >= 39)))
              | ((YY >= 56) & (XX >= 32) & (XX <= 43)))
    RW = walk_rig(R, WLEG_L, WLEG_R)
    RUN = run_v9(RW, R, bows=('hairL', 'hairR'), lag=('pack',), swing={'lantern': [0, 0, 1, 1, 0, 0, -1, -1]})
    STOP = stop_v8(R, bows=('hairL', 'hairR'))
    # 공격: 캡슐을 치켜들었다가 앞으로 내리쳐 번쩍
    ATTACK = []
    for off, fl in (({'hand': (0, -1)}, 0),
                    ({'hand': (0, -3), 'upper': (-1, 0)}, 0),
                    ({'hand': (0, -4), 'upper': (-1, 0)}, 1),
                    ({'hand': (2, 0), 'upper': (1, 0)}, 2),
                    ({'hand': (2, 1), 'upper': (1, 0)}, 3),
                    ({'hand': (1, 0)}, 1),
                    ({}, 0)):
        def ex(o, fl=fl, off=off):
            hx, hy = off.get('hand', (0, 0)); ux, uy = off.get('upper', (0, 0))
            cx, cy = 42 + hx + ux, 38 + hy + uy
            if fl == 1: put(o, cx, cy, CAP[3]); put(o, cx + 1, cy, CAP[2])
            if fl >= 2:
                spark(o, cx + 4, cy, 3 if fl == 3 else 2, CAP[2])
                if fl == 3:
                    for (dx, dy) in ((6, -2), (6, 2), (2, -3), (2, 3)): put(o, cx + dx, cy + dy, CAP[2], 170)
        ATTACK.append(R.add(R.compose(off, extra=ex)))
    # 조작: 웅크려 캡슐을 바닥 쪽으로 내밀고 꼼지락
    OPERATE = []
    for i, (hx, hy) in enumerate(((0, 1), (1, 2), (1, 3), (1, 3), (1, 3))):
        def ex(o, i=i, hx=hx, hy=hy):
            pulse(o, i in (2, 4), (hx, hy + 1))
            if i in (2, 4): spark(o, 46 + hx, 40 + hy, 1, CAP[2])
        OPERATE.append(R.add(R.compose({'upper': (0, 1), 'hand': (hx, hy)}, extra=ex)))
    FLY = R.fly()
    # 읽기: 캡슐 손을 내리고 두루마리를 펼쳐 읽음
    READ = [R.add(R.compose({'hand': (0, 2), 'head': (0, 1)}, extra=lambda o: scroll(o, 1))),
            R.add(R.compose({'hand': (0, 2), 'head': (0, 1)}, eye='half', extra=lambda o: scroll(o, 3))),
            R.add(R.compose({'hand': (0, 2), 'head': (0, 2)}, eye='half', extra=lambda o: scroll(o, 3))),
            R.add(R.compose({'hand': (0, 2), 'head': (0, 1)}, extra=lambda o: scroll(o, 1)))]
    # 쓰러짐: 캡슐이 손에서 떨어져 굴러감 (8장)
    ROLL = [None, None, (44, 46), (47, 54), (50, 60), (53, 61), (55, 61), (56, 61)]
    DIE = []
    for k, (off, e) in enumerate(R.DIE):
        off = dict(off); off['hand'] = (0, 1); off['lantern'] = (0, 0)
        def ex(o, k=k):
            if ROLL[k]: capsule(o, *ROLL[k], glow=1 if k < 6 else 0)
        DIE.append(R.add(R.compose(off, eye=e, hide=k >= 2, extra=ex)))
    # 고유 대기 1: 캡슐을 위로 톡 던졌다가 받음 (10장)
    TOSS = []
    ys = [None, 34, 30, 27, 26, 27, 30, 34, None, None]
    for t in range(10):
        def ex(o, t=t):
            if ys[t] is not None: capsule(o, 42, ys[t], glow=2 if t == 4 else 1)
            if t == 4: spark(o, 46, 23, 1, CAP[2])
        h = (0, 1) if t in (0, 8) else ((0, -1) if t in (1, 7) else (0, 0))
        TOSS.append(R.add(R.compose({'hand': h, 'upper': (0, 1 if t in (0, 8) else 0)},
                                    hide=ys[t] is not None, extra=ex)))
    # 고유 대기 2: 캡슐을 얼굴 곁으로 가져와 빛을 들여다보고 방긋 (8장)
    PEEK = []
    for (h, e, g) in (((0, -1), None, 0), ((-1, -3), None, 0), ((-1, -4), None, 1), ((-1, -4), 'half', 1), ((-1, -4), 'closed', 2),
                      ((-1, -4), 'closed', 2), ((0, -2), None, 0), ((0, 0), None, 0)):
        def ex(o, g=g, h=h):
            pulse(o, g >= 1, h)
            if g >= 2: spark(o, 45 + h[0], 36 + h[1], 2, CAP[2])
        PEEK.append(R.add(R.compose({'hand': h}, eye=e, extra=ex)))
    TABLE = dict(idle=IDLE, blink=BLINK, run=RUN, stop=STOP, attack=ATTACK, operate=OPERATE, fly=FLY, read=READ, die=DIE, toss=TOSS, peek=PEEK)
    order = sum(TABLE.values(), [])
    assert order == list(range(67)), order
    R.sheet().save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/tamer_hd_new.png')
    R.review(TABLE, '/tmp/rv_tamer.png')
    print(len(R.frames))
