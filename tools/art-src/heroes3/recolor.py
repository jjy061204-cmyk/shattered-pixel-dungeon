# 세 영웅 밑그림 색 다듬기: 지금 그림(칸마다 고른 색)은 그대로 두고, 각 칸의 색을 원본 GPT 그림에서 다시 뽑아
# 뱀파이어처럼 칸마다 미묘하게 다른 색·명암이 살아나게 함
#  1) 칸의 원본 영역에서 지금 색과 가까운 점들의 평균 → 같은 재질 안에서도 칸마다 색이 조금씩 다름(색조·채도 변화)
#  2) 영역 전체 평균 밝기와의 차이를 조금 더함 → 칸 안에 걸친 선·빛이 명암으로 남음
#  3) 밝기만 이웃과의 차이를 키움(작은 반경 선명하게) → 주름·머리결·옷 결이 도드라짐
#  눈·도박사 카드·모자처럼 손으로 찍은 칸은 그대로
import sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
sys.path.insert(0, '/home/claude/work/heroes3')
from down3 import SRC, FG, HEROES, inv_lin, ring, show
import make3

LW = np.array([0.3, 0.59, 0.11])

def boxes(name):
    h = HEROES[name]; fy = inv_lin(h['vy'])
    chin = [p for p in h['vy'] if p[1] == 29.5][0][0]
    out = {}
    for jy in range(64):
        ya, yb = fy(jy), fy(jy + 1)
        t = np.clip((0.5 * (ya + yb) - chin) / 60.0, 0, 1)
        sx = h['sxh'] * (1 - t) + h['sxb'] * t; cx = h['cxh'] * (1 - t) + h['cxb'] * t
        y0, y1 = max(0, int(np.floor(ya))), min(FG.shape[0], int(np.ceil(yb)))
        for jx in range(64):
            xa, xb = cx + (jx - 32) / sx, cx + (jx + 1 - 32) / sx
            x0, x1 = max(int(np.floor(xa)), h['box'][0]), min(int(np.ceil(xb)), h['box'][1])
            out[(jx, jy)] = (x0, y0, x1, y1)
    return out

def protected(name, base):
    p = np.zeros((64, 64), bool)
    for (x, y, k) in make3.eye_pixels(name): p[y, x] = True
    if name == 'gambler':
        m = np.zeros((64, 64), bool); make3.gambler_cards(base.copy(), m); p |= m
        p[2:10, 21:38] = True       # 손으로 찍은 모자
    return p

def recolor(name, alpha=0.35, sharpen=0.55, sat=1.06):
    base = np.load(f'/home/claude/work/heroes3/base_{name}.npy')
    a = base[..., 3] > 0
    prot = protected(name, base)
    B = boxes(name)
    out = base.astype(float).copy()
    for y in range(64):
        for x in range(64):
            if not a[y, x] or prot[y, x]: continue
            x0, y0, x1, y1 = B[(x, y)]
            if x1 <= x0 or y1 <= y0: continue
            m = FG[y0:y1, x0:x1]
            if m.sum() < 3: continue
            cs = SRC[y0:y1, x0:x1][m]
            cur = base[y, x, :3].astype(float)
            d = np.abs(cs - cur).sum(1)
            k = max(3, len(cs) // 2)
            near = cs[np.argsort(d)[:k]]
            S = near.mean(0)
            Lm = cs.mean(0) @ LW; Ls = S @ LW
            new = S + alpha * (Lm - Ls)
            dd = np.abs(new - cur).sum()
            if dd > 90: new = cur + (new - cur) * (90 / dd)
            out[y, x, :3] = new
    # 밝기 결 살리기 (외곽 투명 칸은 계산에서 뺌)
    L = out[..., :3] @ LW
    w = ndi.gaussian_filter(a.astype(float), 0.9)
    Lb = ndi.gaussian_filter(np.where(a, L, 0), 0.9) / np.maximum(w, 1e-3)
    gain = 1 + sharpen * (L - Lb) / np.maximum(L, 8)
    gain = np.clip(gain, 0.6, 1.5)
    rgb = out[..., :3] * gain[..., None]
    # 채도 조금
    g = (rgb @ LW)[..., None]
    rgb = g + (rgb - g) * sat
    res = base.copy()
    upd = a & ~prot
    res[upd, :3] = np.clip(rgb[upd], 0, 255).astype(np.uint8)
    if name == 'gambler':     # 금테는 밝기 그대로 금빛 색조로
        z = np.zeros((64, 64), bool); z[40:, :27] = True; z[40:, 40:] = True
        gold_tint(res, base, z)
    return res

def gold_tint(res, base, zone):
    """원래 금테로 바꿨던 칸: 밝기는 새 색에서, 색조는 금빛으로 (여러 단계 금색)"""
    G = np.array([[110, 72, 28], [176, 128, 52], [222, 178, 86], [250, 228, 150]], float)
    bb = base[..., :3].astype(int)
    isgold = zone & (base[..., 3] > 0) & (np.abs(bb[..., 0] - bb[..., 2]) > 60) & (bb[..., 0] > 140) & (bb[..., 1] > 95) & (bb[..., 2] < 140)
    L = res[..., :3].astype(float) @ LW
    for y, x in zip(*np.where(isgold)):
        t = np.clip((L[y, x] - 60) / 170, 0, 1) * 3
        i = min(int(t), 2); f = t - i
        res[y, x, :3] = (G[i] * (1 - f) + G[i + 1] * f).astype(np.uint8)

if __name__ == '__main__':
    import shutil
    vamp = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').convert('RGBA').crop((0, 0, 64, 64)))
    vamp[vamp[..., 3] < 128] = 0
    ims = [vamp]
    for n in ('tamer', 'magic_knight', 'gambler'):
        r = recolor(n)
        np.save(f'/home/claude/work/heroes3/rich_{n}.npy', r)
        ims += [np.load(f'/home/claude/work/heroes3/base_{n}.npy'), r]
        print(n, '색 수', len({tuple(c) for c in np.load(f'/home/claude/work/heroes3/base_{n}.npy')[..., :3][np.load(f'/home/claude/work/heroes3/base_{n}.npy')[..., 3] > 0]}),
              '→', len({tuple(c) for c in r[..., :3][r[..., 3] > 0]}))
    print('뱀파이어 색 수', len({tuple(c) for c in vamp[..., :3][vamp[..., 3] > 0]}))
    show(ims, '/tmp/rich.png', 4)
