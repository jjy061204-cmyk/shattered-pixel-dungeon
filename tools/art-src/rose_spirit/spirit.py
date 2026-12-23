# 메마른 장미 +10 '여성 모험가의 영혼' (12-24, 2판) — 원작 사냥꾼 도트를 그대로 밑바탕으로
#  sprites/huntress.png 가죽 갑옷 줄(12x15, 1배)의 몸·얼굴·동작을 한 칸도 바꾸지 않고 쓰고, 뒤로 묶은 머리만 같은 굵기·같은 네 빛깔로 길게 이음.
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
HAIR = {'d': ((249, 237, 67), 138), 'c': ((226, 218, 95), 110), 'a': ((200, 186, 35), 80), 'b': ((158, 121, 28), 44)}
FACE = {(255, 218, 191): 255, (220, 180, 151): 232, (184, 151, 120): 172, (190, 127, 89): 116, (133, 89, 56): 80, (255, 186, 143): 232}
WEAR = {(255, 198, 28): 160, (166, 124, 82): 112, (140, 104, 69): 98, (115, 85, 56): 78, (108, 60, 26): 70, (77, 42, 19): 58, (52, 28, 12): 46}
ROSE = {'R': ((222, 58, 62), (232, 64, 68, 230)), 'r': ((150, 30, 44), (190, 30, 44, 190))}
ALPHA = {**{c: a for c, a in HAIR.values()}, **FACE, **WEAR}

def body(f):                       # 원작 한 장 (색 그대로)
    o = np.zeros((H, W, 4), np.uint8); o[OY:OY + 15, OX:OX + 12] = HUNT[TIER * 15:TIER * 15 + 15, f * 12:f * 12 + 12]; return o
def put(o, rows, dy=0, dx=0, under=True, off=None):
    """글자 줄 {줄 번호: (시작 x, 글자)} — 원작 사냥꾼 칸 좌표. under = 몸 뒤에, off(y) = 줄마다 옆으로"""
    for y, (x0, s) in rows.items():
        for i, ch in enumerate(s):
            if ch == '.': continue
            X, Y = OX + x0 + i + dx + (off(y) if off else 0), OY + y + dy
            if not (0 <= X < W and 0 <= Y < H) or (under and o[Y, X, 3]): continue
            o[Y, X] = (HAIR[ch][0] if ch in HAIR else ROSE[ch][0]) + (255,)
    return o

# ── 길게 이은 묶음 머리 (몸 뒤, 원작 머리 네 빛깔 a b c d)
IDLE = {0: (1, 'ac'), 1: (0, 'ad'), 2: (-1, 'adc'), 3: (-2, 'addc'), 4: (-2, 'acdca'), 5: (-3, 'acddcb'), 6: (-3, 'acddcbb'), 7: (-3, 'acdcabbb'),
        8: (-3, 'acdcab'), 9: (-3, 'acdcab'), 10: (-3, 'acddcb'), 11: (-4, 'acddcab'), 12: (-4, 'acdcab'), 13: (-4, 'aacab'), 14: (-3, 'ba')}
BACK = {y: (12 - x - len(s) + 1, s[::-1]) for y, (x, s) in IDLE.items()}          # 뒤돌아볼 때 (원작 1번 장) — 머리가 반대쪽 어깨로
# 달릴 때: 뒤로 길게 날림 — 물결 두 모양을 손으로 찍어 번갈아
RUN1 = {0: (1, 'ac'), 1: (-1, 'add'), 2: (-3, 'acddc'), 3: (-5, 'acdddcb'), 4: (-7, 'acddddcab'), 5: (-7, 'bacdccaab'), 6: (-6, 'baaabbbb'), 7: (0, 'bbb')}
RUN2 = {0: (1, 'ac'), 1: (-1, 'add'), 2: (-7, 'aa..acddc'), 3: (-7, 'acaacdddcb'), 4: (-6, 'acddddcab'), 5: (-5, 'bacccaab'), 6: (-3, 'baabbb'), 7: (0, 'bbb')}
RUN3 = {0: (1, 'ac'), 1: (-1, 'add'), 2: (-3, 'acddc'), 3: (-5, 'acdddcb'), 4: (-6, 'acdddcab'), 5: (-7, 'acddcabb'), 6: (-7, 'acdcaabbb'), 7: (-7, 'baab...bbb')}
LOCK = {6: (5, 'c'), 7: (5, 'a')}                   # 얼굴 옆 앞머리 한 갈래도 두 칸 더 길게

def sway(t):                       # 유령 꼬리처럼 끝으로 갈수록 물결
    return lambda y: int(round(min(1, max(0, y - 2) / 5) * 1.05 * np.sin(2 * np.pi * (t - y / 18.))))
def shot(f, hair, t=None, dx=0, dy=0, ldx=None):
    o = put(body(f), hair, dy, dx, off=None if t is None else sway(t))
    if hair is BACK: return put(o, {0: (8, 'rR'), 1: (9, 'r')}, dy, under=False)
    put(o, LOCK, dy, dx if ldx is None else ldx, under=False)
    return put(o, {0: (3, 'Rr'), 1: (3, 'r')}, dy, dx, under=False)       # 묶은 자리에 장미

def vanish(o, r):
    """원작 유령처럼 눈이 감기고 손발·머리끝부터 얼굴 쪽으로 사라짐, 장미가 마지막까지 남음"""
    o = o.copy(); o[(o[..., 3] > 0) & (o[..., :3].sum(2) == 0)] = (255, 218, 191, 255); rose = [v[0] for v in ROSE.values()]
    for y, x in zip(*np.where(o[..., 3] > 0)):
        c = tuple(int(v) for v in o[y, x, :3])
        if c not in rose and (np.hypot((x - OX - 6.5) * .9, y - OY - 4) > r or r < 4 and (c not in FACE or x < OX + 6)): o[y, x] = 0
    return o
def frames():
    """칸 차례는 RoseSpiritSprite와 맞출 것: 0-3 대기, 4-5 뒤돌아봄, 6-11 달리기, 12-14 공격, 15-19 사라짐"""
    F = [shot(0, IDLE, i / 4.) for i in range(4)] + [shot(1, BACK, i / 2.) for i in range(2)]
    F += [shot(f, h, dy=1 if f in (4, 7) else 0) for f, h in zip(range(2, 8), (RUN1, RUN2, RUN2, RUN1, RUN3, RUN3))]
    F += [shot(13, IDLE, .1, dx=-1), shot(14, IDLE, .35), shot(15, RUN1, dx=1, ldx=0)]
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
