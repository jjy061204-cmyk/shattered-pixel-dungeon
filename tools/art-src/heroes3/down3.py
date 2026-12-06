# GPT가 그린 세 영웅 그림(src.png, 가짜 도트 1536x1024)을 뱀파이어 비율의 64x64 도트로 줄임
#  - 세로: 머리 꼭대기 7 · 눈 25.5 · 턱 29.5 · 발바닥 64 (구간마다 직선으로 이음 → 머리는 크게, 몸은 낮게)
#  - 가로: 머리는 더 크게(sx_head), 몸은 조금 작게(sx_body), 턱 아래에서 부드럽게 바뀜
#  - 칸마다 '가장 많은 대표색'을 고르고(금테·밝은 강조색은 일정 비율 넘으면 우선), 그 대표색에 속한 원본 점들의 평균색으로 칠함
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = np.array(Image.open('/home/claude/work/heroes3/src.png').convert('RGB')).astype(float)
FG = np.load('/home/claude/work/heroes3/fg.npy')
H0, W0 = FG.shape

HEROES = {
    #           세로 기준점 (원본 y → 64칸 y)                                   얼굴 x  몸 x   머리sx 몸sx  영역(x0,x1)
    'tamer':    dict(vy=[(123, 7.0), (326, 25.5), (364, 29.5), (975, 64.0)], cxh=308, cxb=300, sxh=0.100, sxb=0.088, box=(55, 485),
                     eyes=[(274, 326), (343, 326)], mouth=(312, 354)),
    'magic_knight': dict(vy=[(133, 7.0), (333, 25.5), (377, 29.5), (977, 64.0)], cxh=763, cxb=760, sxh=0.100, sxb=0.088, box=(525, 1010),
                     eyes=[(726, 333), (801, 333)], mouth=(762, 364)),
    'gambler':  dict(vy=[(78, 2.5), (195, 10.5), (335, 25.5), (385, 29.5), (977, 64.0)], cxh=1326, cxb=1318, sxh=0.100, sxb=0.088, box=(1030, 1525),
                     eyes=[(1292, 335), (1361, 335)], mouth=(1330, 366)),
}

def inv_lin(pts):
    """64칸 y → 원본 y"""
    ys = [p[1] for p in pts]; ss = [p[0] for p in pts]
    def f(o):
        return float(np.interp(o, ys, ss, left=ss[0] + (o - ys[0]) * (ss[1] - ss[0]) / (ys[1] - ys[0]),
                               right=ss[-1] + (o - ys[-1]) * (ss[-1] - ss[-2]) / (ys[-1] - ys[-2])))
    return f

def build(name, K=44, accent=0.3, N=64, dark=0.0):
    h = HEROES[name]
    fy = inv_lin(h['vy'])
    chin = [p for p in h['vy'] if p[1] == 29.5][0][0]
    x0b, x1b = h['box']
    # 이 영웅 부분만 대표색 뽑기
    m = FG.copy(); m[:, :x0b] = False; m[:, x1b:] = False
    sub = SRC.copy(); sub[~m] = 0
    q = Image.fromarray(sub.astype(np.uint8)).quantize(K + 1, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    IDX = np.array(q).astype(int)
    PAL = np.array(q.getpalette()[:3 * (K + 1)]).reshape(-1, 3)
    LUM = PAL @ np.array([0.3, 0.59, 0.11]); SAT = PAL.max(1) - PAL.min(1)
    ACC = (LUM > 150) | ((SAT > 90) & (LUM > 70))
    DRK = LUM < 40
    st = 64 / N
    out = np.zeros((N, N, 4), np.uint8)
    for jy in range(N):
        oy = jy * st
        ya, yb = fy(oy), fy(oy + st)
        # 턱 아래로 갈수록 머리 가로 비율 → 몸 가로 비율
        t = np.clip((0.5 * (ya + yb) - chin) / 60.0, 0, 1)
        sx = h['sxh'] * (1 - t) + h['sxb'] * t
        cx = h['cxh'] * (1 - t) + h['cxb'] * t
        y0, y1 = int(np.floor(ya)), int(np.ceil(yb))
        y0 = max(0, y0); y1 = min(H0, max(y1, y0 + 1))
        if y0 >= H0: continue
        for jx in range(N):
            ox = jx * st
            xa, xb = cx + (ox - 32) / sx, cx + (ox + st - 32) / sx
            x0, x1 = int(np.floor(xa)), int(np.ceil(xb))
            x0 = max(x0, x0b); x1 = min(x1, x1b)
            if x1 <= x0: continue
            mm = m[y0:y1, x0:x1]
            if mm.size == 0 or mm.mean() < 0.5: continue
            ii = IDX[y0:y1, x0:x1][mm]
            cnt = np.bincount(ii, minlength=K + 1).astype(float)
            k = int(cnt.argmax())
            if not ACC[k]:
                ca = np.where(ACC, cnt, 0)
                if ca.max() >= accent * cnt.sum(): k = int(ca.argmax())
            if dark > 0 and not DRK[k]:   # 테두리·주름 같은 어두운 선이 이만큼 넘으면 선을 살림
                cd = np.where(DRK, cnt, 0)
                if cd.sum() >= dark * cnt.sum(): k = int(cd.argmax())
            sel = (IDX[y0:y1, x0:x1] == k) & mm
            out[jy, jx, :3] = SRC[y0:y1, x0:x1][sel].mean(0)
            out[jy, jx, 3] = 255
    return out

def fwd(name, x, y):
    """원본 좌표 → 64칸 좌표 (머리 부분)"""
    h = HEROES[name]
    oy = float(np.interp(y, [p[0] for p in h['vy']], [p[1] for p in h['vy']]))
    return 32 + (x - h['cxh']) * h['sxh'], oy

def src_pos(name, ox, oy):
    """64칸 좌표 → 원본 좌표 (눈 위치 찾기용)"""
    h = HEROES[name]; fy = inv_lin(h['vy'])
    chin = [p for p in h['vy'] if p[1] == 29.5][0][0]
    y = fy(oy); t = np.clip((y - chin) / 60.0, 0, 1)
    sx = h['sxh'] * (1 - t) + h['sxb'] * t; cx = h['cxh'] * (1 - t) + h['cxb'] * t
    return cx + (ox - 32) / sx, y

RING = (16, 10, 18)
def ring(a):
    al = a[..., 3] > 0
    r = ndi.binary_dilation(al, np.ones((3, 3))) & ~al
    a = a.copy(); a[r] = RING + (255,); return a

def show(imgs, path, k=6):
    W = 64 * k
    o = Image.new('RGBA', (W * len(imgs), W), (190, 190, 200, 255))
    for i, im in enumerate(imgs):
        o.alpha_composite(Image.fromarray(ring(im)).resize((W, W), Image.NEAREST), (i * W, 0))
    o.save(path)

if __name__ == '__main__':
    res = {}
    for n in HEROES:
        res[n] = build(n)
        np.save(f'/home/claude/work/heroes3/raw_{n}.npy', res[n])
    vamp = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').convert('RGBA').crop((0, 0, 64, 64)))
    vamp[vamp[..., 3] < 128] = 0
    show([vamp] + list(res.values()), '/tmp/raw3.png')
