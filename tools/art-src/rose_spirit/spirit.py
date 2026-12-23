# 메마른 장미 +10 '여성 모험가의 영혼' (12-24, 지금 쓰는 판 = 4판에서 장미꽃 장식만 뺌, 사용자가 되돌려 달라고 함) — 원작 사냥꾼 도트를 그대로 밑바탕으로
#  sprites/huntress.png 가죽 갑옷 줄(12x15, 1배)의 몸·얼굴·동작을 그대로 쓰고, 머리만 같은 굵기·같은 네 빛깔로 다시 찍음 — 원작 결투가의 머리처럼 정수리 한 겹·귀 뒤 세 칸, 이마로 비스듬히 넘긴 앞머리, 어깨 앞으로 떨어지는 한 갈래.
#  그 위에 원작 슬픈 유령(ghost.png)의 흰빛을 씌움(빛 섞기): 얼굴은 불투명한 흰색, 눈은 검정, 나머지는 비치는 흰색.
#  (0.5배로 잘게 새로 찍기, 온몸을 덮는 장발, 포니테일, 바랜 색 넣기, 짙은 회색 명암은 모두 해 보고 이 판으로 되돌림)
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
            o[Y, X] = 0 if ch == '_' else (HAIR[ch][0] if ch in HAIR else SKIN[ch]) + (255,)
    return o

# ── 자연스러운 장발 (4판, 사용자 요청: 3판은 머리 비중이 너무 컸음) — 머리 부피는 원작 여성 영웅(결투가)만큼만, 길이만 허리까지
HEAD = {0: (3, '___'), 1: (2, '__adddda'), 2: (2, '_acddceea'), 3: (2, 'acdcce'), 4: (2, 'adbc'), 5: (2, 'adbc'), 6: (2, 'acdb'), 7: (2, 'acdb')}
LOCK = {8: (3, 'dcb'), 9: (3, 'dca'), 10: (4, 'ca'), 11: (4, 'a')}                    # 어깨 앞으로 떨어지는 한 갈래
NAPE = {7: (1, 'a'), 8: (1, 'a')}                                                       # 어깨 뒤
#  머리카락은 가만히 있을 때 흔들리지 않음, 달릴 때도 아래로 늘어진 채 끝만 한 칸 (사용자 요청 — 뒤로 날리게 하지 말 것)
LEFT = {**LOCK, 10: (3, 'ca'), 11: (3, 'a')}
ARM = {14: {(2, 5), (3, 5), (3, 6), (2, 7), (3, 7), (4, 7), (3, 8)}}                    # 활시위를 당기듯 든 팔

def mirror(rows): return {y: (12 - x - len(q) + 1, q[::-1]) for y, (x, q) in rows.items()}
def shot(f, lock=LOCK, dx=0, dy=0):
    m = mirror if f == 1 else (lambda r: r); keep = ARM.get(f, ())
    if f == 14: lock = {y: v for y, v in lock.items() if y > 8}
    o = put(body(f), m(NAPE), dy, dx)
    return put(put(o, m(HEAD), dy, dx, under=False, keep=keep), m(lock), dy, dx, under=False, keep=keep)

def vanish(o, r):
    """원작 유령처럼 눈이 감기고 손발·머리끝부터 얼굴 쪽으로 사라짐"""
    o = o.copy(); o[(o[..., 3] > 0) & (o[..., :3].sum(2) == 0)] = (255, 218, 191, 255)
    for y, x in zip(*np.where(o[..., 3] > 0)):
        if np.hypot((x - OX - 6.5) * .9, y - OY - 4) > r or r < 4 and (tuple(int(v) for v in o[y, x, :3]) not in FACE or x < OX + 6): o[y, x] = 0
    return o
def frames():
    """칸 차례는 RoseSpiritSprite와 맞출 것 (원작 영웅과 같은 차례): 0 대기, 1 뒤돌아봄, 2-7 달리기, 8-10 공격, 11-15 사라짐"""
    F = [shot(0), shot(1)]
    F += [shot(f, r, dy=1 if f in (4, 7) else 0) for f, r in zip(range(2, 8), (LOCK, LEFT, LEFT, LOCK, LOCK, LOCK))]
    F += [shot(13, dx=-1), shot(14), shot(15, dx=1)]
    F += [vanish(F[0], r) for r in (9.3, 6.6, 4.4, 2.6, 1.3)]
    return F

def ghost(o):                      # 유령의 흰빛 씌우기
    g = np.zeros_like(o)
    for y, x in zip(*np.where(o[..., 3] > 0)):
        c = tuple(int(v) for v in o[y, x, :3])
        g[y, x] = (0, 0, 0, 255) if c == (0, 0, 0) else (255, 255, 255, ALPHA[c])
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
