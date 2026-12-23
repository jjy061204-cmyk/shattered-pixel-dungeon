# 메마른 장미 +10 '여성 모험가의 영혼' (12-24, 4판) — 원작 사냥꾼 도트를 그대로 밑바탕으로
#  sprites/huntress.png 가죽 갑옷 줄(12x15, 1배)의 몸·얼굴·동작을 그대로 쓰고, 머리만 같은 굵기·같은 네 빛깔로 다시 찍음 — 원작 결투가의 머리처럼 정수리 한 겹·귀 뒤 세 칸, 이마로 비스듬히 넘긴 앞머리, 어깨 앞으로 떨어지는 한 갈래.
#  그 위에 원작 슬픈 유령(ghost.png)의 흰빛을 씌움: 얼굴은 불투명한 흰색, 눈은 검정, 나머지는 알파 102를 가운데로 한 비치는 흰색. 장미만 붉음.
#  (1판 — 0.5배로 잘게 새로 찍은 것은 사용자가 '원작 공식을 무시했다'고 해서 버림. 되돌리지 말 것)
#  python3 spirit.py [write]   (write 없으면 /home/claude/work/rose/ 에 확인 그림만)
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
W, H, OX, OY = 28, 17, 8, 1        # 한 칸 28x17, 원작 12x15 칸은 (8,1)에 (몸이 칸 가운데)
TIER = 2                           # 가죽 갑옷
HUNT = np.asarray(Image.open(os.path.join(SPR, 'huntress.png')).convert('RGBA'))

# 원작 사냥꾼 빛깔 → 유령 알파 (빛깔마다 원작의 밝기 차례 그대로)
HAIR = {'d': ((249, 237, 67), 144), 'c': ((226, 218, 95), 112), 'a': ((200, 186, 35), 80), 'b': ((158, 121, 28), 24)}
FACE = {(255, 218, 191): 255, (220, 180, 151): 232, (184, 151, 120): 172, (190, 127, 89): 116, (133, 89, 56): 80, (255, 186, 143): 232}
WEAR = {(255, 198, 28): 134, (166, 124, 82): 84, (140, 104, 69): 74, (115, 85, 56): 54, (108, 60, 26): 50, (77, 42, 19): 42, (52, 28, 12): 36}
ROSE = {'R': ((222, 58, 62), (232, 64, 68, 230)), 'r': ((150, 30, 44), (190, 30, 44, 190))}
SKIN = {'e': (255, 218, 191), 'f': (220, 180, 151), 'i': (184, 151, 120)}
ALPHA = {**{c: a for c, a in HAIR.values()}, **FACE, **WEAR}

def body(f):                       # 원작 한 장 (색 그대로)
    o = np.zeros((H, W, 4), np.uint8); o[OY:OY + 15, OX:OX + 12] = HUNT[TIER * 15:TIER * 15 + 15, f * 12:f * 12 + 12]; return o
def put(o, rows, dy=0, dx=0, under=True, off=None, keep=()):
    """글자 줄 {줄 번호: (시작 x, 글자)} — 원작 사냥꾼 칸 좌표. under = 몸 뒤에, off(y) = 줄마다 옆으로, '_' = 지움, keep = 덮지 않을 칸(앞에 든 팔)"""
    for y, (x0, s) in rows.items():
        for i, ch in enumerate(s):
            x = x0 + i + (off(y) if off else 0); X, Y = OX + x + dx, OY + y + dy
            if ch == '.' or (x, y) in keep or not (0 <= X < W and 0 <= Y < H) or (under and o[Y, X, 3]): continue
            o[Y, X] = 0 if ch == '_' else (HAIR[ch][0] if ch in HAIR else ROSE[ch][0] if ch in ROSE else SKIN[ch]) + (255,)
    return o

# ── 자연스러운 장발 (4판, 사용자 요청: 3판은 머리 비중이 너무 컸음) — 머리 부피는 원작 여성 영웅(결투가)만큼만, 길이만 허리까지
HEAD = {0: (3, '___'), 1: (2, '__adddda'), 2: (2, '_acddceea'), 3: (2, 'acdcce'), 4: (2, 'adbc'), 5: (2, 'adbc'), 6: (2, 'acdb'), 7: (2, 'acdb')}
LOCK = {8: (3, 'dcb'), 9: (3, 'dca'), 10: (4, 'ca'), 11: (4, 'a')}                    # 어깨 앞으로 떨어지는 한 갈래
NAPE = {7: (1, 'a'), 8: (1, 'a')}                                                       # 어깨 뒤
LOCK_R = {8: (3, 'cb'), 9: (3, 'a')}; NAPE_R = {6: (1, 'a'), 7: (0, 'adcb'), 8: (0, 'adcb'), 9: (-1, 'adcbb'), 10: (-1, 'acbb'), 11: (-1, 'aa')}     # 달릴 때는 어깨 뒤로 넘어가 살짝 날림
BLOOM = {2: (3, 'Rr'), 3: (3, 'r')}                                                     # 귀 위에 꽂은 장미
TIP = ({}, {11: -1}, {10: -1, 11: -1}, {10: -1})                                        # 대기: 갈래 끝만 살랑
ARM = {14: {(2, 5), (3, 5), (3, 6), (2, 7), (3, 7), (4, 7), (3, 8)}}                    # 활시위를 당기듯 든 팔

def mirror(rows): return {y: (12 - x - len(q) + 1, q[::-1]) for y, (x, q) in rows.items()}
def shot(f, t=0, dx=0, dy=0, run=False):
    o = body(f); flip = f == 1; m = mirror if flip else (lambda r: r); sg = -1 if flip else 1; keep = ARM.get(f, ())
    tip = (lambda y: sg * TIP[t % 4].get(y, 0)); wind = (lambda y: -1 if (t % 3, y) in ((1, 9), (1, 10), (1, 11)) else 0)
    if f == 14: dx_lock = {y: v for y, v in LOCK.items() if y > 8}
    else: dx_lock = LOCK_R if run else LOCK
    o = put(o, m(NAPE_R if run else NAPE), dy, dx, off=wind if run else None)
    o = put(o, m(HEAD), dy, dx, under=False, keep=keep); o = put(o, m(dx_lock), dy, dx, under=False, off=None if run else tip, keep=keep)
    return put(o, m(BLOOM), dy, dx, under=False)

def vanish(o, r):
    """원작 유령처럼 눈이 감기고 손발·머리끝부터 얼굴 쪽으로 사라짐, 장미가 마지막까지 남음"""
    o = o.copy(); o[(o[..., 3] > 0) & (o[..., :3].sum(2) == 0)] = (255, 218, 191, 255); rose = [v[0] for v in ROSE.values()]
    for y, x in zip(*np.where(o[..., 3] > 0)):
        c = tuple(int(v) for v in o[y, x, :3])
        if c not in rose and (np.hypot((x - OX - 6.5) * .9, y - OY - 4) > r or r < 4 and (c not in FACE or x < OX + 6)): o[y, x] = 0
    return o
def frames():
    """칸 차례는 RoseSpiritSprite와 맞출 것: 0-3 대기, 4-5 뒤돌아봄, 6-11 달리기, 12-14 공격, 15-19 사라짐"""
    F = [shot(0, i) for i in range(4)] + [shot(1, i * 2) for i in range(2)]
    F += [shot(f, i // 2, dy=1 if f in (4, 7) else 0, run=True) for i, f in enumerate(range(2, 8))]
    F += [shot(13, 0, dx=-1), shot(14, 1), shot(15, 1, dx=1, run=True)]
    F += [vanish(F[0], r) for r in (9.3, 6.6, 4.4, 2.6, 0)]
    return F

def ghost(o):                      # 유령의 흰빛 씌우기
    g = np.zeros_like(o); rose = {c: v for c, v in ROSE.values()}
    for y, x in zip(*np.where(o[..., 3] > 0)):
        c = tuple(int(v) for v in o[y, x, :3])
        g[y, x] = (0, 0, 0, 255) if c == (0, 0, 0) else rose[c] if c in rose else (255, 255, 255, ALPHA[c])
    return g
def light(bg, o):                  # 게임의 빛 섞기
    a = o[..., 3:].astype(float) / 255; r = np.zeros(o.shape); r[..., :3] = np.minimum(255, np.array(bg) + o[..., :3] * a); r[..., 3] = 255; return r.astype(np.uint8)

if __name__ == '__main__':
    F = frames(); n = len(F); S = np.concatenate([ghost(o) for o in F], 1); print(n, S.shape)
    if 'write' in sys.argv: Image.fromarray(S).save(os.path.join(SPR, 'rose_spirit.png'))
    BG = (52, 48, 44); K = 9; per = 7; D = '/home/claude/work/rose/'; rows = (n + per - 1) // per
    C = Image.new('RGBA', (per * W * K, rows * H * K * 2 + 10), BG + (255,))
    for i, o in enumerate(F):
        y, x = divmod(i, per); C.alpha_composite(Image.fromarray(o).resize((W * K, H * K), 0), (x * W * K, y * H * K))
        C.paste(Image.fromarray(light(BG, ghost(o))).resize((W * K, H * K), 0), (x * W * K, (rows + y) * H * K + 10))
    C.save(D + 'v.png')
