# 도박사 인게임 도트 4판: 2판(base2.py)과 같은 비율·선 자세·GPT 그림 바탕 그대로, 도트 단위만 128x128로
# (게임 속 크기는 같음: HeroClass.hdFrame()=128, hdScale()=0.5)
#  - warp2.build_mode(N=128, mean=True): 칸마다 가장 많은 대표색을 고르되, 그 색에 속한 원본 점들의 평균색으로 칠함
#  - 손질: 외톨이 점 정리, 눈(속눈썹·홍채 2단·동공·빛), 입·볼, 카드 쥔 장갑 손과 카드 석 장
# 결과: base128.npy · parts128.npy (동작은 anim4.py)
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from collections import Counter
import warp2 as w
from warp import enhance, quant

N = 128
RING = (16, 10, 18)

def despeckle(img, region, rounds=1):
    for _ in range(rounds):
        o = img.copy(); m = img[..., 3] > 0
        for y in range(1, N - 1):
            for x in range(1, N - 1):
                if not m[y, x] or not region[y, x]: continue
                c = tuple(img[y, x, :3])
                nb = [tuple(img[y + dy, x + dx, :3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if m[y + dy, x + dx]]
                if len(nb) < 4 or c in nb: continue
                col, cnt = Counter(nb).most_common(1)[0]
                if cnt >= 3: o[y, x, :3] = col
        img = o
    return img

def put(o, x, y, c):
    if 0 <= x < N and 0 <= y < N: o[y, x, :3] = c; o[y, x, 3] = 255

# 눈 (오른쪽을 살짝 본 얼굴이라 왼눈은 머리카락에 조금 가려 좁고 오른눈이 큼)
LASH = (22, 14, 26); LASH2 = (60, 40, 56)
IRIS = [(24, 84, 46), (46, 140, 70), (110, 206, 110), (190, 246, 170)]
WHITE = (255, 255, 255); SKIN_SH = (226, 176, 172)
EYE_L = ['LLLLL.',
         'LgGGgL',
         '.dWGg.',
         '.gGHg.',
         '..ll..']
EYE_R = ['.LLLLLL',
         'LgGGGgL',
         '.dWGGg.',
         '.gGGHg.',
         '..lll..']
EL0, ER0 = (55, 43), (71, 42)
def draw_eye(o, pat, x0, y0):
    M = {'L': LASH, 'l': LASH2, 'g': IRIS[0], 'd': IRIS[0], 'G': IRIS[1], 'H': IRIS[2], 'W': WHITE}
    for j, r in enumerate(pat):
        for i, ch in enumerate(r):
            if ch in M: put(o, x0 + i, y0 + j, M[ch])

def eyes(o, state=None, skin=None):
    """state None: 뜬 눈 / 'half': 반쯤 감음 / 'closed': 감음 (동작에서도 씀)"""
    o = o.copy()
    for pat, (x0, y0) in ((EYE_L, EL0), (EYE_R, ER0)):
        if state is None:
            draw_eye(o, pat, x0, y0); continue
        w_ = len(pat[0])
        for j in range(5):
            for i in range(w_):
                if pat[j][i] != '.': put(o, x0 + i, y0 + j, skin)
        if state == 'half':
            for i in range(w_): put(o, x0 + i, y0 + 1, LASH); put(o, x0 + i, y0 + 2, LASH2 if i in (0, w_ - 1) else IRIS[1])
            for i in range(1, w_ - 1): put(o, x0 + i, y0 + 3, LASH2)
        else:   # 감은 눈: 아래로 휜 한 줄
            for i in range(w_): put(o, x0 + i, y0 + 2 + (1 if 0 < i < w_ - 1 else 0), LASH)
    return o

# 카드 석 장 (2판 자리의 두 배), 진초록 앞면·금테·금 문양
GOLD = [(118, 84, 36), (184, 142, 62), (232, 198, 110), (255, 240, 180)]
FACE = [(18, 40, 26), (30, 62, 38), (46, 92, 54)]
GLOVE = [(14, 10, 18), (30, 24, 36), (52, 46, 62)]
def card(o, mask, x0, y0, w_, h_, slant, front, suit):
    for j in range(h_):
        dx = int(np.floor(j * slant))
        for i in range(w_):
            x, y = x0 + i + dx, y0 + j
            edge = i in (0, w_ - 1) or j in (0, h_ - 1)
            inner = i in (1, w_ - 2) or j in (1, h_ - 2)
            if edge: c = GOLD[2] if (i == 0 or j == 0) else GOLD[0]
            elif inner and front: c = FACE[0]
            else: c = FACE[2] if front and j < h_ // 2 else (FACE[1] if front else FACE[0])
            put(o, x, y, c); mask[y, x] = True
    cx = x0 + w_ // 2 + int(np.floor((h_ // 2) * slant)); cy = y0 + h_ // 2
    for (dx, dy, k) in suit: put(o, cx + dx, cy + dy, GOLD[k])

SPADE = [(0, -2, 3), (-1, -1, 2), (0, -1, 3), (1, -1, 2), (-2, 0, 2), (-1, 0, 2), (0, 0, 3), (1, 0, 2), (2, 0, 1), (-1, 1, 1), (0, 1, 2), (1, 1, 1), (0, 2, 1)]
DIAMOND = [(0, -2, 3), (-1, -1, 2), (0, -1, 3), (1, -1, 2), (-1, 0, 1), (0, 0, 2), (1, 0, 1), (0, 1, 1)]
def hand_cards(o):
    mask = np.zeros((N, N), bool)
    card(o, mask, 77, 88, 6, 10, -0.34, False, DIAMOND)
    card(o, mask, 87, 88, 6, 10, 0.34, False, DIAMOND)
    card(o, mask, 81, 89, 7, 12, 0.0, True, SPADE)
    # 장갑 손: 카드 위쪽을 감싸 쥠 (손가락 마디)
    G = ['..ccccc..',
         '.cbbbbbc.',
         'cbbaabbbc',
         'cbabbabbc',
         '.c.cc.cc.']
    for j, r in enumerate(G):
        for i, ch in enumerate(r):
            if ch in 'abc':
                put(o, 80 + i, 84 + j, {'a': GLOVE[2], 'b': GLOVE[1], 'c': GLOVE[0]}[ch]); mask[84 + j, 80 + i] = True
    return mask

def build():
    o, p = w.build_mode(48, 0.3, N=N, mean=True)
    o = quant(enhance(o, 0.35, 1.1, 1.05), 72)
    reg = np.ones((N, N), bool)
    o = despeckle(o, reg, 2)
    # 옮겨 온 손·카드 자리를 비우고 빈칸을 가까운 색으로
    o[p == 'hand'] = 0
    a = o[..., 3] > 0
    holes = ndi.binary_fill_holes(a) & ~a
    if holes.any():
        _, (iy, ix) = ndi.distance_transform_edt(~a, return_indices=True)
        o[holes] = o[iy[holes], ix[holes]]
    # 외따로 떨어진 1~2칸짜리 부스러기 제거
    lab, n = ndi.label(o[..., 3] > 0)
    for k in range(1, n + 1):
        if (lab == k).sum() <= 3: o[lab == k] = 0
    # 얼굴: 너무 하얗게 날아간 살색을 따뜻한 살색 단계로
    SK = [(214, 160, 152), (236, 194, 182), (250, 220, 206), (255, 236, 224)]
    hd = (p == 'head') & (o[..., 3] > 0)
    rgb = o[..., :3].astype(int); L = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    for y, x in zip(*np.where(hd & (L > 150) & (sat < 60) & (np.arange(N)[:, None] > 34))):
        l = L[y, x]
        o[y, x, :3] = SK[3] if l > 238 else SK[2] if l > 215 else SK[1] if l > 185 else SK[0]
    o = eyes(o)
    # 입 · 볼
    put(o, 66, 51, (196, 110, 120)); put(o, 67, 51, (214, 136, 140))
    for (x, y) in ((57, 48), (58, 48), (76, 47), (77, 47)): put(o, x, y, (246, 182, 186))
    hm = hand_cards(o)
    parts = np.where(p == 'hand', 'body', p).astype(object)
    parts[hm] = 'hand'
    parts[(o[..., 3] > 0) & (parts == '')] = 'body'
    parts[o[..., 3] == 0] = ''
    return o, parts

def ring(a):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = RING + (255,); return a

if __name__ == '__main__':
    o, parts = build()
    np.save('base128.npy', o); np.save('parts128.npy', parts.astype(str))
    bg = Image.new('RGBA', (N, N), (190, 190, 200, 255)); bg.alpha_composite(Image.fromarray(ring(o)))
    bg.resize((512, 512), Image.NEAREST).save('/tmp/b4_x4.png')
    print('ok')
