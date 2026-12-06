# 세 영웅 색 다듬기 2: 뱀파이어처럼 '재질마다 긴 명암 단계(12단)'로 칠함
#  뱀파이어 64칸 그림은 60색뿐이지만, 머리(보랏빛 흰색)·드레스(검붉은색)·가죽(갈색)마다 어두운 쪽에서 밝은 쪽까지
#  색조가 조금씩 바뀌는 12~13단 사다리가 있고, 모든 칸이 그 사다리 위의 한 단에 놓여 부드러운 명암과 결이 생김.
#  1) 원본 GPT 그림에서 이 영웅의 색을 재질(색조) 무리로 나누고, 무리마다 밝기 순서로 12단 사다리를 원본 색으로 만듦
#  2) 그림의 칸마다(모양은 지금 그대로) 원본 영역에서 지금 색과 가까운 점들로 재질과 '세밀한 밝기'를 구함
#     (칸 안에 걸친 선·빛을 조금 더하고, 이웃과의 밝기 차이를 키워 결을 살림)
#  3) 그 재질 사다리에서 밝기가 맞는 단을 골라 칠함. 손으로 찍은 눈·카드·모자는 그대로
import sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from skimage.color import rgb2lab, lab2rgb
from sklearn.cluster import KMeans
sys.path.insert(0, '/home/claude/work/heroes3')
from down3 import SRC, FG, HEROES, ring, show
from recolor import boxes, protected
import make3

STEPS = 12
FAMS = {'tamer': 8, 'magic_knight': 7, 'gambler': 7}

def build_ramps(name, M):
    x0, x1 = HEROES[name]['box']
    m = FG.copy(); m[:, :x0] = False; m[:, x1:] = False
    px = SRC[m] / 255.0
    lab = rgb2lab(px[None])[0]
    keep = lab[:, 0] > 10
    feat = np.c_[lab[keep][:, 1], lab[keep][:, 2], 0.25 * lab[keep][:, 0]]
    km = KMeans(M, n_init=4, random_state=1).fit(feat[::3])
    lbl = km.predict(feat)
    L = lab[keep]
    ramps = []
    for f in range(M):
        P = L[lbl == f]
        lo, hi = np.percentile(P[:, 0], 2), np.percentile(P[:, 0], 99)
        lo = min(lo, 14)
        steps = []
        for t in np.linspace(lo, hi, STEPS):
            sel = np.abs(P[:, 0] - t) < max(3.0, (hi - lo) / STEPS)
            if sel.sum() < 5:
                idx = np.argsort(np.abs(P[:, 0] - t))[:20]; c = P[idx].mean(0)
            else:
                c = P[sel].mean(0)
            c = c.copy(); c[0] = t
            steps.append(c)
        steps = np.array(steps)
        # 색조가 칸마다 튀지 않게 a·b만 살짝 고르게
        steps[:, 1] = ndi.uniform_filter1d(steps[:, 1], 3, mode='nearest')
        steps[:, 2] = ndi.uniform_filter1d(steps[:, 2], 3, mode='nearest')
        ramps.append(steps)
    return km, ramps

# 영웅마다의 퍼스널 컬러 (그림자·중간 톤을 이 색 쪽으로 물들임) 와 선 색
PERSONAL = {'tamer': (196, 78, 24), 'magic_knight': (108, 64, 214), 'gambler': (24, 150, 84)}
LINE = {'tamer': (30, 12, 10), 'magic_knight': (16, 10, 32), 'gambler': (10, 20, 16)}
MIRROR = {'magic_knight'}
TINT = {'tamer': 0.4, 'magic_knight': 0.35, 'gambler': 0.25}

def tint(ramps, rgb, strength=0.75):
    P = rgb2lab((np.array(rgb, float) / 255.0)[None, None])[0, 0]
    pc = np.hypot(P[1], P[2]); pa, pb = P[1] / pc, P[2] / pc
    out = []
    for r in ramps:
        chroma = np.median(np.hypot(r[:, 1], r[:, 2]))
        f = float(np.clip(1 - (chroma - 12) / 30, 0.1, 1.0))     # 이미 진한 재질(금·캡슐 빛·넥타이·리본)은 거의 그대로
        r = r.copy()
        for i, c in enumerate(r):
            L = c[0]
            w = strength * f * float(np.interp(L, [0, 12, 25, 50, 70, 90, 100], [0.1, 0.35, 0.95, 0.9, 0.55, 0.25, 0.15]))
            depth = float(np.interp(L, [0, 30, 60, 100], [0.55, 0.95, 0.7, 0.35]))   # 어두울수록 진하게
            ta, tb = pa * pc * depth, pb * pc * depth
            r[i, 1] = c[1] * (1 - w) + ta * w
            r[i, 2] = c[2] * (1 - w) + tb * w
        out.append(r)
    return out

def paint(name, alpha=0.4, sharpen=0.7):
    base = np.load(f'/home/claude/work/heroes3/base_{name}_flat.npy')
    a = base[..., 3] > 0
    prot = protected(name, base)
    # 얼굴 살색은 지금 그대로 (얼굴이 얼룩지지 않게)
    rgb = base[..., :3].astype(int)
    skinish = (rgb.mean(-1) > 175) & (rgb[..., 0] >= rgb[..., 2]) & (rgb[..., 0] > 200)
    face = np.zeros((64, 64), bool); face[19:30, 25:40] = True
    prot = prot | (face & skinish)
    km, ramps = build_ramps(name, FAMS[name])
    ramps = tint(ramps, PERSONAL[name], TINT[name])
    B = boxes(name)
    Ld = np.zeros((64, 64)); fam = -np.ones((64, 64), int); dark = np.zeros((64, 64), bool)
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
            near = cs[np.argsort(d)[:max(3, len(cs) // 2)]]
            S = rgb2lab((near.mean(0) / 255.0)[None, None])[0, 0]
            Lbox = rgb2lab((cs.mean(0) / 255.0)[None, None])[0, 0][0]
            Cl = rgb2lab((cur / 255.0)[None, None])[0, 0]
            if Cl[0] < 12:           # 선·테두리는 그대로 어둡게
                dark[y, x] = True; continue
            Ld[y, x] = 0.5 * S[0] + 0.5 * Cl[0] + alpha * (Lbox - S[0])
            fam[y, x] = km.predict(np.array([[S[1], S[2], 0.25 * S[0]]]))[0]
    use = fam >= 0
    w = ndi.gaussian_filter(use.astype(float), 1.0)
    Lb = ndi.gaussian_filter(np.where(use, Ld, 0), 1.0) / np.maximum(w, 1e-3)
    Ls = np.where(use, Ld + sharpen * (Ld - Lb), 0)
    out = base.copy()
    for y, x in zip(*np.where(use)):
        r = ramps[fam[y, x]]
        i = int(np.argmin(np.abs(r[:, 0] - Ls[y, x])))
        out[y, x, :3] = np.clip(lab2rgb(r[i][None, None])[0, 0] * 255, 0, 255).astype(np.uint8)
    out[dark, :3] = LINE[name]
    return out, ramps

def ramp_img(ramps, path):
    k = 16
    im = Image.new('RGB', (STEPS * k, len(ramps) * k))
    for j, r in enumerate(ramps):
        for i, c in enumerate(r):
            rgb = tuple(int(v) for v in np.clip(lab2rgb(c[None, None])[0, 0] * 255, 0, 255))
            im.paste(rgb, (i * k, j * k, (i + 1) * k, (j + 1) * k))
    im.save(path)

if __name__ == '__main__':
    vamp = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').convert('RGBA').crop((0, 0, 64, 64)))
    vamp[vamp[..., 3] < 128] = 0
    ims = [vamp]
    for n in ('tamer', 'magic_knight', 'gambler'):
        o, ramps = paint(n)
        np.save(f'/home/claude/work/heroes3/rich_{n}.npy', o)
        # 게임 속 영웅은 오른쪽을 보고 그려야 함: 마법 기사는 GPT 그림이 왼쪽을 봐서 좌우를 뒤집음
        fin = o[:, ::-1].copy() if n in MIRROR else o
        if n == 'magic_knight':          # 뭉개진 다리를 원본 그림대로 다시 찍음
            from retouch_mk import mk_legs
            fin = mk_legs(fin)
        np.save(f'/home/claude/work/heroes3/base_{n}.npy', fin)
        ramp_img(ramps, f'/tmp/ramps_{n}.png')
        ims += [np.load(f'/home/claude/work/heroes3/base_{n}_flat.npy'), np.load(f'/home/claude/work/heroes3/base_{n}.npy')]
        print(n, len({tuple(c) for c in o[..., :3][o[..., 3] > 0]}))
    show(ims, '/tmp/rich.png', 4)
