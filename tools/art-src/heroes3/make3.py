# 세 영웅 64칸 밑그림: down3.build(어두운 선 살림) → 손질
#  - 눈: 속눈썹 한 줄 + 홍채 2줄(위 짙게·반짝임, 아래 밝게) 3칸 너비, 바깥 눈꼬리 한 칸
#  - 몸: 외톨이 점 정리(얼굴은 그대로), 안쪽 빈칸 메움, 부스러기 제거
import numpy as np
from collections import Counter
from scipy import ndimage as ndi
from PIL import Image
from down3 import build, fwd, HEROES, ring, show

EYEC = {
    'tamer':        dict(L=(46, 20, 18), D=(190, 104, 28), M=(240, 168, 44), B=(255, 222, 120)),
    'magic_knight': dict(L=(26, 18, 50), D=(96, 56, 170), M=(156, 108, 226), B=(214, 178, 255)),
    'gambler':      dict(L=(18, 12, 22), D=(38, 108, 58), M=(92, 172, 92), B=(176, 226, 146)),
}
W = (255, 255, 255)
DARK = {'tamer': 0.5, 'magic_knight': 0.55, 'gambler': 0.55}

def put(o, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64: o[y, x, :3] = c; o[y, x, 3] = 255

def eye_pixels(name):
    """눈 칸 목록 [(x, y, 이름)] — 동작에서 눈 감기에도 씀"""
    h = HEROES[name]; out = []
    for side, (ex, ey) in zip((-1, 1), h['eyes']):
        cx, _ = fwd(name, ex, ey)
        x0 = int(round(cx - 1.5))
        for i in range(3):
            out.append((x0 + i, 24, 'L'))
            out.append((x0 + i, 25, 'H' if i == 1 else 'D'))
            out.append((x0 + i, 26, 'B' if i == 1 else 'M'))
        out.append((x0 - 1 if side < 0 else x0 + 3, 24, 'L'))   # 바깥 눈꼬리
    return out

def draw_eyes(o, name, state=None, skin=None):
    c = dict(EYEC[name]); c['H'] = W
    if state is None:
        for (x, y, k) in eye_pixels(name): put(o, x, y, c[k])
        return o
    for (x, y, k) in eye_pixels(name):
        if y >= 25: put(o, x, y, skin)
    if state == 'half':
        for (x, y, k) in eye_pixels(name):
            if y == 24: put(o, x, y, c['L'])
            if y == 25: put(o, x, y, c['L'] if k == 'D' else c['D'])
    else:
        for (x, y, k) in eye_pixels(name):
            if y == 24: put(o, x, y, skin if k == 'L' else skin)
            if y == 25 and k in ('D', 'H'): put(o, x, y, c['L'])
    return o

def despeckle(img, keep):
    o = img.copy(); m = img[..., 3] > 0
    for y in range(1, 63):
        for x in range(1, 63):
            if not m[y, x] or keep[y, x]: continue
            c = tuple(img[y, x, :3])
            nb = [tuple(img[y + dy, x + dx, :3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if m[y + dy, x + dx]]
            if len(nb) < 4 or c in nb: continue
            col, cnt = Counter(nb).most_common(1)[0]
            if cnt >= 3: o[y, x, :3] = col
    return o

def skin_color(o, name):
    """얼굴에서 가장 흔한 밝은 살색 (눈 칸 제외)"""
    eyes = {(x, y) for (x, y, k) in eye_pixels(name)}
    cs = []
    for y in range(22, 29):
        for x in range(26, 39):
            if (x, y) in eyes or o[y, x, 3] == 0: continue
            c = tuple(int(v) for v in o[y, x, :3])
            if c[0] > 190 and c[0] >= c[2] and c[1] > 150: cs.append(c)
    return Counter(cs).most_common(1)[0][0]

def quant(o, K):
    a = o[..., 3] > 0
    im = Image.fromarray(o[..., :3]).quantize(K, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    q = o.copy(); q[..., :3] = np.array(im); q[~a] = 0
    # 드물지만 튀는 색(캡슐 빛·금테·리본 초록)은 대표색에 묻히지 않게 원래 색으로 되돌림
    d = np.abs(q[..., :3].astype(int) - o[..., :3].astype(int)).sum(-1)
    back = a & (d > 70)
    q[back] = o[back]
    return q

def make(name, K=40, rounds=2):
    o = build(name, dark=DARK[name])
    if K: o = quant(o, K)
    a = o[..., 3] > 0
    holes = ndi.binary_fill_holes(a) & ~a
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
        o[holes] = o[iy[holes], ix[holes]]
    lab, n = ndi.label(o[..., 3] > 0)
    for k in range(1, n + 1):
        if (lab == k).sum() <= 4: o[lab == k] = 0
    face = np.zeros((64, 64), bool); face[20:30, 24:41] = True
    for _ in range(rounds): o = despeckle(o, face)
    o = draw_eyes(o, name)
    if name == 'gambler':
        z = np.zeros((64, 64), bool); z[40:, :27] = True; z[40:, 40:] = True
        gold_trims(o, z); gambler_hat(o); gambler_cards(o)
    return o


def gold_trims(o, zone):
    """금테가 살구색으로 보이지 않게: 주어진 구역의 살구·주황 칸을 금색 단계로"""
    G = [(150, 104, 40), (204, 156, 70), (238, 204, 116)]
    rgb = o[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = zone & (o[..., 3] > 0) & (r > 150) & (r - b > 30) & (g > 110)
    L = rgb.mean(-1)
    for y, x in zip(*np.where(m)):
        o[y, x, :3] = G[2] if L[y, x] > 190 else (G[1] if L[y, x] > 140 else G[0])
    return o

def gambler_hat(o):
    """작은 실크해트: 크라운·챙의 윤곽 빛, 왼쪽 초록 장미"""
    K0, K1, K2, K3 = (20, 16, 26), (34, 30, 42), (56, 52, 68), (92, 86, 108)
    for y in range(3, 8):
        for x in range(25, 32):
            put(o, x, y, K1 if x < 30 else K0)
    for x in range(26, 31): put(o, x, 2, K0)
    for x in range(25, 31): put(o, x, 3, K2)
    for y in range(3, 8): put(o, 25, y, K2)
    for x in range(26, 30): put(o, x, 4, (120, 82, 74))      # 모자 띠의 붉은 빛줄
    for x in range(22, 37): put(o, x, 8, K3 if 23 <= x <= 35 else K2)
    for x in range(22, 37): put(o, x, 9, K0)
    G0, G1, G2, G3 = (22, 64, 38), (56, 128, 66), (104, 182, 92), (160, 222, 128)
    for (dx, dy, c) in ((0, -1, G2), (1, -1, G1), (-1, 0, G2), (0, 0, G0), (1, 0, G1), (-1, 1, G1), (0, 1, G1), (1, 1, G0), (-1, -1, G3), (2, 0, G0)):
        put(o, 26 + dx, 6 + dy, c)

# ── 도박사: 머리 옆에 든 카드 부채를 또렷하게 다시 찍음 (원본은 흰 테두리·짙은 앞면·초록 문양) ──
CW = (40, 34, 48); CW2 = (24, 20, 30); CF = (232, 230, 236); CF2 = (252, 252, 255); CG = (60, 150, 70); CGL = (120, 200, 100)
def card(o, x0, y0, w, h, slant, suit=False, mask=None):
    for j in range(h):
        dx = int(np.floor(j * slant + 0.5))
        for i in range(w):
            x, y = x0 + i + dx, y0 + j
            e = i in (0, w - 1) or j in (0, h - 1)
            c = (CW if (i == 0 or j == 0) else CW2) if e else (CF2 if j == 1 else CF)
            put(o, x, y, c)
            if mask is not None: mask[y, x] = True
    if suit:
        cx = x0 + w // 2 + int(np.floor((h // 2) * slant + 0.5)); cy = y0 + h // 2
        for (dx, dy, c) in ((0, -1, CGL), (-1, 0, CG), (0, 0, CGL), (1, 0, CG), (0, 1, CG)): put(o, cx + dx, cy + dy, c)

def gambler_cards(o, mask=None):
    card(o, 12, 27, 4, 6, -0.4, mask=mask)
    card(o, 19, 26, 4, 6, 0.4, mask=mask)
    card(o, 15, 26, 5, 7, 0.0, suit=True, mask=mask)
    # 카드를 쥔 검은 장갑 손 (카드 아래)
    for (x, y, c) in ((15, 33, (22, 18, 28)), (16, 33, (40, 34, 48)), (17, 33, (40, 34, 48)), (18, 33, (22, 18, 28)),
                      (16, 34, (22, 18, 28)), (17, 34, (30, 26, 38))):
        put(o, x, y, c)
        if mask is not None: mask[y, x] = True
    return o

if __name__ == '__main__':
    res = {}
    for n in HEROES:
        res[n] = make(n)
        np.save(f'/home/claude/work/heroes3/base_{n}_flat.npy', res[n])
    vamp = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').convert('RGBA').crop((0, 0, 64, 64)))
    vamp[vamp[..., 3] < 128] = 0
    show([vamp] + list(res.values()), '/tmp/base3.png', 6)
    # 게임 속 크기 미리보기
    o = Image.new('RGBA', (4 * 130, 130), (60, 54, 58, 255))
    for i, im in enumerate([vamp] + list(res.values())):
        s = Image.fromarray(ring(im)).resize((21, 21), Image.LANCZOS).resize((126, 126), Image.NEAREST)
        o.alpha_composite(s, (i * 130, 2))
    o.save('/tmp/base3_game.png')

