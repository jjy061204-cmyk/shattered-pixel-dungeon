# 메마른 장미 +10 '여성 모험가의 영혼' (12-24, 5판) — 원작 사냥꾼 도트를 그대로 밑바탕으로
#  sprites/huntress.png 가죽 갑옷 줄(12x15, 1배)의 몸·얼굴·동작을 그대로 쓰고, 꼭대기의 짧은 묶음만 뒤통수에서 묶은 포니테일로 바꿈.
#  포니테일은 매끈한 초승달이면 바나나로 보임(사용자 지적) → 물결치는 S자, 갈래 사이 짙은 결, 갈라진 끝, 샛노랑 대신 꿀빛 금발. 움직임은 달릴 때 끝만 한 칸.
#  유령 느낌은 색이 아니라 섞는 방식으로: 원작 유령과 같은 빛 섞기(바닥이 비침) + 달빛으로 바랜 원래 빛깔 + 발끝으로 갈수록 옅어짐.
#  (흰빛 하나만 쓰면 — 1~4판 — 머리·살·옷이 밝기로만 갈려 어떤 디자인도 흑백으로 뭉개짐. 사용자가 짚은 문제라 되돌리지 말 것. 장미꽃 장식도 뺌)
#  python3 spirit.py [write]   (write 없으면 /home/claude/work/rose/ 에 확인 그림만)
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
W, H, OX, OY = 28, 17, 8, 1        # 한 칸 28x17, 원작 12x15 칸은 (8,1)에 (몸이 칸 가운데)
TIER = 2                           # 가죽 갑옷
HUNT = np.asarray(Image.open(os.path.join(SPR, 'huntress.png')).convert('RGBA'))
HAIR = {'d': (250, 206, 112), 'c': (226, 166, 74), 'a': (178, 114, 46), 'b': (104, 62, 34)}
GOLD = {(249, 237, 67): 'd', (226, 218, 95): 'c', (200, 186, 35): 'a', (158, 121, 28): 'b'}          # 원작 샛노랑 → 꿀빛
FACE = [(255, 218, 191), (220, 180, 151), (184, 151, 120), (190, 127, 89), (133, 89, 56), (255, 186, 143)]

# ── 색: 원래 빛깔을 KEEP만큼 머금은 달빛
KEEP, SKIN, TINT = .72, .42, np.array((214, 230, 255))            # 살은 덜 남겨 창백하게
LEGS = (1, .86, .66, .44)                                         # 11~14줄: 발끝으로 갈수록 옅게
def ghost(o, keep=KEEP):
    c = o[..., :3].astype(float); on = o[..., 3] > 0; skin = np.zeros(on.shape, bool); hair = np.zeros(on.shape, bool)
    for s in FACE: skin |= (c == s).all(2) & on
    for s in HAIR.values(): hair |= (c == s).all(2) & on
    L = np.clip((c @ (.3, .59, .11)) * 1.05 + 30, 0, 255) / 255
    L = np.where(hair, L ** 1.7, L); k = np.where(skin, keep * SKIN, keep)[..., None]
    out = np.zeros_like(o); out[..., :3] = np.clip(c * 1.15 * k + TINT * L[..., None] * (1 - k), 0, 255)
    a = np.where(skin, 240., np.where(hair, 172., 154.)) * on
    for i, v in enumerate(LEGS): a[OY + 11 + i] *= v
    out[..., 3] = a; out[on & (c.sum(2) == 0)] = (0, 0, 0, 255); return out
def light(bg, o):                  # 게임의 빛 섞기
    a = o[..., 3:].astype(float) / 255; r = np.zeros(o.shape); r[..., :3] = np.minimum(255, np.array(bg) + o[..., :3] * a); r[..., 3] = 255; return r.astype(np.uint8)

# ── 도트
def body(f):                       # 원작 한 장 (색 그대로)
    o = np.zeros((H, W, 4), np.uint8); o[OY:OY + 15, OX:OX + 12] = HUNT[TIER * 15:TIER * 15 + 15, f * 12:f * 12 + 12]
    for k, v in GOLD.items(): o[(o[..., :3] == k).all(2) & (o[..., 3] > 0)] = HAIR[v] + (255,)
    return o
def put(o, rows, dy=0, dx=0, under=True):
    """글자 줄 {줄 번호: (시작 x, 글자)} — 원작 사냥꾼 칸 좌표. under = 몸 뒤에, '_' = 지움"""
    for y, (x0, s) in rows.items():
        for i, ch in enumerate(s):
            X, Y = OX + x0 + i + dx, OY + y + dy
            if ch == '.' or not (0 <= X < W and 0 <= Y < H) or (under and o[Y, X, 3]): continue
            o[Y, X] = 0 if ch == '_' else HAIR[ch] + (255,)
    return o
HEAD = {0: (3, '___'), 1: (2, '_acddca'), 2: (2, 'acdcdca'), 3: (2, 'bcac')}          # 뒤로 빗어 넘긴 머리, 이마로 한 칸 내려온 앞머리, b = 묶은 자리
TAIL = {2: (1, 'c'), 3: (0, 'ad'), 4: (-1, 'adc'), 5: (-1, 'adcb'), 6: (0, 'cdb'), 7: (0, 'acb'), 8: (0, 'ac'), 9: (-1, 'ac'), 10: (-1, 'a')}
#  머리카락은 가만히 있을 때 흔들리지 않음, 달릴 때도 아래로 늘어진 채 끝만 한 칸 (사용자 요청 — 뒤로 날리게 하지 말 것)
LEFT = {**TAIL, 8: (-1, 'acb'), 9: (-2, 'ac'), 10: (-2, 'a')}
RIGHT = {**TAIL, 9: (0, 'ac'), 10: (0, 'a')}

def mirror(rows): return {y: (12 - x - len(q) + 1, q[::-1]) for y, (x, q) in rows.items()}
def shot(f, tail, dx=0, dy=0):
    m = mirror if f == 1 else (lambda r: r)
    return put(put(body(f), m(tail), dy, dx), m(HEAD), dy, dx, under=False)
def vanish(o, r):
    """원작 유령처럼 눈이 감기고 손발·머리끝부터 얼굴 쪽으로 사라짐"""
    o = o.copy(); o[(o[..., 3] > 0) & (o[..., :3].sum(2) == 0)] = (255, 218, 191, 255)
    for y, x in zip(*np.where(o[..., 3] > 0)):
        if np.hypot((x - OX - 6.5) * .9, y - OY - 4) > r or r < 4 and (tuple(int(v) for v in o[y, x, :3]) not in FACE or x < OX + 6): o[y, x] = 0
    return o
def frames():
    """칸 차례는 RoseSpiritSprite와 맞출 것 (원작 영웅과 같은 차례): 0 대기, 1 뒤돌아봄, 2-7 달리기, 8-10 공격, 11-15 사라짐"""
    F = [shot(0, TAIL), shot(1, TAIL)]
    F += [shot(f, r, dy=1 if f in (4, 7) else 0) for f, r in zip(range(2, 8), (TAIL, LEFT, LEFT, TAIL, RIGHT, RIGHT))]
    F += [shot(13, TAIL, dx=-1), shot(14, TAIL), shot(15, TAIL, dx=1)]
    F += [vanish(F[0], r) for r in (9.3, 6.6, 4.4, 2.6, 1.3)]
    return F

if __name__ == '__main__':
    F = frames(); n = len(F); S = np.concatenate([ghost(o) for o in F], 1); print(n, S.shape)
    if 'write' in sys.argv: Image.fromarray(S).save(os.path.join(SPR, 'rose_spirit.png'))
    BG = (52, 48, 44); K = 9; per = 7; D = '/home/claude/work/rose/'; rows = (n + per - 1) // per
    C = Image.new('RGBA', (per * W * K, rows * H * K * 2 + 10), BG + (255,))
    for i, o in enumerate(F):
        y, x = divmod(i, per); C.alpha_composite(Image.fromarray(o).resize((W * K, H * K), 0), (x * W * K, y * H * K))
        C.paste(Image.fromarray(light(BG, ghost(o))).resize((W * K, H * K), 0), (x * W * K, (rows + y) * H * K + 10))
    C.save(D + 'v.png')
