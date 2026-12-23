# 메마른 장미 +10 '여성 모험가의 영혼' (12-24, 3판) — 원작 사냥꾼 도트를 그대로 밑바탕으로
#  sprites/huntress.png 가죽 갑옷 줄(12x15, 1배)의 몸·얼굴·동작을 그대로 쓰고, 머리만 같은 굵기·같은 네 빛깔로 다시 찍음 — 이마로 조금 내려오는 앞머리와 앞뒤로 늘어진 장발.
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
HAIR = {'d': ((249, 237, 67), 128), 'c': ((226, 218, 95), 104), 'a': ((200, 186, 35), 78), 'b': ((158, 121, 28), 28)}
FACE = {(255, 218, 191): 255, (220, 180, 151): 232, (184, 151, 120): 172, (190, 127, 89): 116, (133, 89, 56): 80, (255, 186, 143): 232}
WEAR = {(255, 198, 28): 134, (166, 124, 82): 88, (140, 104, 69): 74, (115, 85, 56): 54, (108, 60, 26): 50, (77, 42, 19): 42, (52, 28, 12): 36}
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

# ── 늘어뜨린 긴 머리 (3판, 사용자 요청: 뒤로 묶은 머리가 아니라 이마로도 조금 내려오는 장발) — 원작 머리 네 빛깔 a b c d
#  HEAD 머리 위(앞머리·옆머리, 묶음 자리는 지움) / SIDE 어깨 앞으로 늘어진 갈래 / DRAPE_L·R 몸 뒤로 늘어진 머리 / RUND 달릴 때 뒤로 끌리는 머리
HEAD = {0: (4, 'acdca'), 1: (2, 'acdddddca'), 2: (1, 'adcaddddcda'), 3: (1, 'adcacc..cda'), 4: (1, 'adcbc....da'), 5: (1, 'adcbc....da'), 6: (1, 'adcb.....da'), 7: (1, 'adcb.....ca')}
SIDE = {8: (3, 'db.....ca'), 9: (3, 'cb.....a'), 10: (4, 'a')}
DRAPE_L = {7: (0, 'ab'), 8: (0, 'adcb'), 9: (0, 'adccb'), 10: (0, 'adccb'), 11: (0, 'adccb'), 12: (0, 'acdb'), 13: (0, 'aca'), 14: (0, 'a.')}
DRAPE_R = {8: (9, 'bba'), 9: (9, 'bba'), 10: (9, 'bca'), 11: (9, 'bca'), 12: (9, 'bca'), 13: (10, 'ca'), 14: (11, 'a')}
RUND = {5: (0, 'a'), 6: (0, 'ad'), 7: (-1, 'acd'), 8: (-1, 'adccb'), 9: (-2, 'acdccb'), 10: (-2, 'adccb'), 11: (-3, 'acdccb'), 12: (-3, 'adcab'), 13: (-4, 'acda'), 14: (-4, 'aa')}

def sway(t, side=0, top=9):        # 유령 꼬리처럼 끝으로 갈수록 물결. side -1·1 = 몸 쪽으로 파고들지 않게 바깥으로만
    def off(y):
        v = int(round(min(1, max(0, y - top) / 3) * 1.2 * np.sin(2 * np.pi * (t - (min(y, 13) - top) / 14.))))
        return min(0, v) if side < 0 else max(0, v) if side > 0 else v
    return off
def mirror(rows): return {y: (12 - x - len(q) + 1, q[::-1]) for y, (x, q) in rows.items()}
def shot(f, t=0., dx=0, dy=0, run=False):
    o = body(f); flip = f == 1; m = mirror if flip else (lambda r: r)
    o[OY + dy, OX + 2:OX + 10] = 0                                     # 원작의 묶음 자리
    if run: o = put(o, RUND, dy, dx, off=sway(t))
    else: o = put(put(o, m(DRAPE_L), dy, dx, off=sway(t, 1 if flip else -1)), m(DRAPE_R), dy, dx, off=sway(t, -1 if flip else 1))
    o = put(o, m(HEAD), dy, dx, under=False); o = put(o, m(SIDE), dy, dx, under=False)
    return put(o, m({2: (2, 'Rr'), 3: (2, 'r')}), dy, dx, under=False)      # 귀 위에 꽂은 장미

def vanish(o, r):
    """원작 유령처럼 눈이 감기고 손발·머리끝부터 얼굴 쪽으로 사라짐, 장미가 마지막까지 남음"""
    o = o.copy(); o[(o[..., 3] > 0) & (o[..., :3].sum(2) == 0)] = (255, 218, 191, 255); rose = [v[0] for v in ROSE.values()]
    for y, x in zip(*np.where(o[..., 3] > 0)):
        c = tuple(int(v) for v in o[y, x, :3])
        if c not in rose and (np.hypot((x - OX - 6.5) * .9, y - OY - 4) > r or r < 4 and (c not in FACE or x < OX + 6)): o[y, x] = 0
    return o
def frames():
    """칸 차례는 RoseSpiritSprite와 맞출 것: 0-3 대기, 4-5 뒤돌아봄, 6-11 달리기, 12-14 공격, 15-19 사라짐"""
    F = [shot(0, i / 4.) for i in range(4)] + [shot(1, i / 2.) for i in range(2)]
    F += [shot(f, i / 6., dy=1 if f in (4, 7) else 0, run=True) for i, f in enumerate(range(2, 8))]
    F += [shot(13, .1, dx=-1), shot(14, .35), shot(15, .3, dx=1, run=True)]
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
