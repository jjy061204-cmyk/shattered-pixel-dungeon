# 도박사 동작 (새 밑그림 base_gambler.npy): 프레임 순서는 HeroSprite의 도박사 동작표 그대로 (66장)
import math, sys
import numpy as np
sys.path.insert(0, '/home/claude/work/heroes3')
from hanim import Rig, put, spark, F, XX, YY
import hanim
hanim.RING = (10, 20, 16)   # 바깥 테두리도 퍼스널 컬러가 도는 검정
import make3

BASE = np.load('/home/claude/work/heroes3/base_gambler.npy')
A0 = BASE[..., 3] > 0
CARDM = np.zeros((F, F), bool)
make3.gambler_cards(BASE.copy(), CARDM)
SKIN = make3.skin_color(BASE, 'gambler')
EYEPX = make3.eye_pixels('gambler')

hand = CARDM
head = (YY <= 29) & ~hand
hairb = (((XX <= 20) & (YY >= 30) & (YY <= 50)) | ((XX >= 44) & (YY >= 30) & (YY <= 47))) & ~hand
legL = (YY >= 49) & (XX >= 27) & (XX <= 32)
legR = (YY >= 49) & (XX >= 33) & (XX <= 38)
coatL = (YY >= 47) & (XX <= 26) & ~hairb
coatR = (YY >= 47) & (XX >= 39) & ~hairb
torso = ~(hand | head | hairb | legL | legR | coatL | coatR)
parts = dict(hairb=hairb, coatL=coatL, coatR=coatR, legL=legL, legR=legR, torso=torso, head=head, hand=hand)

def eyes(img, state):
    return make3.draw_eyes(img, 'gambler', state, SKIN)

R = Rig(BASE, parts, ['hairb', 'coatL', 'coatR', 'legL', 'legR', 'torso', 'head', 'hand'],
        ['torso', 'head', 'hand', 'hairb'], eyes=eyes, hide=hand)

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
    IDLE, OFFS = R.idle()
    BLINK = R.blink(OFFS[5])
    RUN = R.run()
    STOP = R.stop()
    # 공격: 카드 손을 뒤로 젖혔다가 앞으로 휘둘러 던짐 → 카드가 몸 앞을 지나 일자로 날아감
    ATTACK = []
    for off, cd in (({'hand': (-1, -1), 'upper': (-1, 0)}, None),
                    ({'hand': (-2, -2), 'upper': (-1, 0), 'head': (-1, 0)}, None),
                    ({'hand': (2, 1), 'upper': (1, 0), 'head': (1, 0)}, (46, 33, 0)),
                    ({'hand': (3, 2), 'upper': (1, 0), 'head': (1, 0), 'coatR': (1, 0)}, (53, 32, 0)),
                    ({'hand': (2, 1), 'upper': (1, 0)}, (60, 31, 1)),
                    ({'hand': (1, 0)}, None),
                    ({}, None)):
        def ex(o, cd=cd):
            if cd:
                card(o, *cd)
                for d in (3, 5, 7): put(o, cd[0] - d, cd[1], (255, 250, 236), 200 - d * 20)
        ATTACK.append(R.add(R.compose(off, extra=ex)))
    # 조작: 살짝 숙여 카드를 앞으로 내밀고 꼼지락
    OPERATE = []
    for i, (hx, hy) in enumerate(((1, 1), (2, 2), (2, 1), (3, 2), (2, 1))):
        def ex(o, i=i, hx=hx, hy=hy):
            if i in (2, 4): spark(o, 21 + hx, 27 + hy, 1, GOLD)
        OPERATE.append(R.add(R.compose({'upper': (0, 1), 'head': (0, 0), 'hand': (hx, hy)}, extra=ex)))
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
    ys = [None, 22, 17, 13, 11, 13, 17, 22, None, None]
    fl = [0, 0, 1, 2, 1, 0, 1, 2, 0, 0]
    for t in range(10):
        def ex(o, t=t):
            if ys[t] is not None: card(o, 15, ys[t], fl[t])
            if t == 4: spark(o, 18, 8, 1, GOLD)
        h = (0, 1) if t in (0, 8) else ((0, -2) if t in (1, 7) else (0, 0))
        FLIP.append(R.add(R.compose({'hand': h, 'upper': (0, 1 if t in (0, 8) else 0)}, extra=ex)))
    # 고유 대기 2: 카드 부채를 얼굴 곁으로 당겨 슬쩍 보고 눈웃음 → 반짝
    PEEK = []
    for (h, e, g) in (((1, 0), None, 0), ((2, -1), None, 0), ((3, -1), 'half', 0), ((3, -1), 'closed', 1), ((3, -1), 'closed', 2),
                      ((3, -1), 'closed', 1), ((2, -1), None, 0), ((0, 0), None, 0)):
        def ex(o, g=g, h=h):
            if g: spark(o, 13 + h[0], 25 + h[1], g, GOLD)
        PEEK.append(R.add(R.compose({'hand': h, 'head': (0, 1 if e else 0)}, eye=e, extra=ex)))
    TABLE = dict(idle=IDLE, blink=BLINK, run=RUN, stop=STOP, attack=ATTACK, operate=OPERATE, fly=FLY, read=READ, die=DIE, flip=FLIP, peek=PEEK)
    order = sum(TABLE.values(), [])
    assert order == list(range(66)), order
    R.sheet().save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/gambler_hd_new.png')
    R.review(TABLE, '/tmp/rv_gambler.png')
    print(len(R.frames))
