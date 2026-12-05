# 꼬마 비율 그림을 64x64 도트로: 원본 해상도에서 바로 줄이고, 대비를 살린 뒤 색을 정리
import sys, math
sys.path.insert(0, '/home/claude/work/hd')
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from collections import Counter
import rig, make

F = 64
rig.F = F; rig.S = F / 128.0

src = np.array(Image.open('/mnt/user-data/uploads/f89a9b32-image.jpg').convert('RGB')).astype(np.float32)
dark = src.max(2) <= 16
lab, _ = ndi.label(dark)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
alpha = (~np.isin(lab, list(border))).astype(np.float32)*255

def cut(x0, x1, H, colors=48):
    rgb = src[:, x0:x1]; al = alpha[:, x0:x1]
    ys = np.where(al.max(1) > 0)[0]; xs = np.where(al.max(0) > 0)[0]
    rgb = rgb[ys.min():ys.max()+1, xs.min():xs.max()+1]; al = al[ys.min():ys.max()+1, xs.min():xs.max()+1]
    k = rgb.shape[0] / H
    # 원본에서 국소 대비를 키워 두면 줄여도 눈·장식이 남음
    w = int(round(rgb.shape[1]/k))
    pm = cv2.resize(rgb*(al[..., None]/255), (w, H), interpolation=cv2.INTER_AREA)
    a2 = cv2.resize(al, (w, H), interpolation=cv2.INTER_AREA)
    c = pm/np.maximum(a2[..., None]/255, 1e-3)
    m = a2 > 115
    px = c[m].astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.3)
    _, lb, cen = cv2.kmeans(px, colors, None, crit, 4, cv2.KMEANS_PP_CENTERS)
    q = np.zeros_like(c); q[m] = cen[lb.ravel()]
    # 외톨이 점 정리 (얼굴 위쪽 절반은 건드리지 않음 - 눈 보존)
    for _ in range(0):
        qq = q.copy()
        for y in range(1, H-1):
            for x in range(1, w-1):
                if not m[y, x] or y < H*0.45: continue
                nb = [tuple(q[y+dy, x+dx]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if m[y+dy, x+dx]]
                if len(nb) < 4 or tuple(q[y, x]) in nb: continue
                col, cnt = Counter(nb).most_common(1)[0]
                if cnt >= 3: qq[y, x] = col
        q = qq
    out = np.zeros((H, w, 4), np.uint8); out[..., :3] = np.clip(q, 0, 255); out[..., 3] = np.where(m, 255, 0)
    return out

#눈은 줄이면 흐려지므로 원본 그림의 눈 모양대로 한 칸씩 다시 찍음
EYES = {
    'col': [  # 반쯤 감긴 회갈색 눈과 짙은 속눈썹
        (24, 20, (38, 22, 34)), (25, 20, (38, 22, 34)), (26, 20, (38, 22, 34)), (27, 20, (60, 36, 46)),
        (24, 21, (226, 210, 204)), (25, 21, (176, 132, 92)), (26, 21, (70, 44, 40)), (27, 21, (210, 190, 186)),
        (32, 19, (60, 36, 46)), (33, 19, (38, 22, 34)), (34, 19, (38, 22, 34)), (35, 19, (38, 22, 34)),
        (32, 20, (210, 190, 186)), (33, 20, (176, 132, 92)), (34, 20, (70, 44, 40)), (35, 20, (226, 210, 204)),
    ],
    'vamp': [  # 크고 붉은 눈, 위쪽 속눈썹, 반짝임
        (27, 21, (40, 14, 24)), (28, 21, (40, 14, 24)), (29, 21, (40, 14, 24)),
        (27, 22, (186, 24, 42)), (28, 22, (250, 120, 120)), (29, 22, (150, 14, 30)),
        (27, 23, (140, 12, 28)), (28, 23, (214, 34, 50)), (29, 23, (120, 10, 24)),
        (33, 21, (40, 14, 24)), (34, 21, (40, 14, 24)), (35, 21, (40, 14, 24)),
        (33, 22, (186, 24, 42)), (34, 22, (250, 120, 120)), (35, 22, (150, 14, 30)),
        (33, 23, (140, 12, 28)), (34, 23, (214, 34, 50)), (35, 23, (120, 10, 24)),
    ],
}

EYE_REF = {'col': (61, 54*61/92), 'vamp': (59, 79*59/89)}   # 눈을 찍을 때 기준이 된 키와 너비

def retouch(name, fr, H=None, ox=None, oy=None):
    href, wref = EYE_REF[name]
    oxr, oyr = (F - int(round(wref)))//2, F - 1 - href
    k = 1.0 if H is None else H / href
    for (x, y, c) in EYES.get(name, []):
        X = int(round((x - oxr + 0.5)*k - 0.5 + (ox if ox is not None else oxr)))
        Y = int(round((y - oyr + 0.5)*k - 0.5 + (oy if oy is not None else oyr)))
        if fr[Y, X, 3]: fr[Y, X, :3] = c
    # 실루엣 바깥 한 칸 어두운 외곽선
    m = fr[..., 3] > 0
    ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m
    ring[:, 0] = ring[:, -1] = False
    fr[ring] = (16, 10, 18, 255)

def place(img):
    fr = np.zeros((F, F, 4), np.uint8)
    h, w = img.shape[:2]
    ox, oy = (F - w)//2, F - 1 - h
    fr[oy:oy+h, ox:ox+w] = img
    return fr, ox, oy

def fall(base, deg):
    big = np.zeros((F*3, F*3, 4), np.uint8); big[F:2*F, F:2*F] = base
    M = cv2.getRotationMatrix2D((F + F/2, F + F - 2), deg, 1.0)
    r = cv2.warpAffine(big, M, (F*3, F*3), flags=cv2.INTER_NEAREST, borderValue=(0, 0, 0, 0))
    ys, xs = np.where(r[..., 3] > 0)
    y1 = ys.max(); x0, x1 = xs.min(), xs.max()
    out = np.zeros((F, F, 4), np.uint8)
    w = x1 - x0 + 1; ox = max(0, (F - w)//2)
    sy = y1 - (F - 1); sx = x0 - ox
    for y in range(F):
        yy = y + sy
        if 0 <= yy < F*3:
            seg = r[yy, sx:sx+F]; out[y, :seg.shape[0]] = seg
    return out

if __name__ == '__main__':
    res = {}
    for name, x0, x1, H, K96, nat, asset in (('col', 540, 1080, 55, make.COL, (54, 92), 'collector_hd.png'),
                                             ('vamp', 0, 540, 54, make.VAMP, (79, 89), 'vampire_hd.png')):
        img = cut(x0, x1, H)
        base, ox, oy = place(img)
        retouch(name, base, H, ox, oy)
        Image.fromarray(base).save(name + '64_base.png')
        nw, nh = nat; k = H / nh
        o96x, o96y = (96 - nw)//2, 95 - nh
        K = {n: (((x - o96x)*k + ox) / rig.S, ((y - o96y)*k + oy) / rig.S) for n, (x, y) in K96.items()}
        fr = rig.frames(base, K)
        for i, deg in zip(range(8, 13), (14, 34, 57, 77, 90)):
            fr[i] = fall(base, deg)
        Image.fromarray(rig.sheet(fr)).save(asset)
        res[name] = fr
    labels = [0, 2, 4, 6, 9, 12, 14, 16, 19]
    pv = Image.new('RGBA', (F*len(labels), F*2), (40, 38, 46, 255))
    for r, n in enumerate(('col', 'vamp')):
        for i, idx in enumerate(labels):
            pv.alpha_composite(Image.fromarray(res[n][idx]), (i*F, r*F))
    pv.resize((pv.width*3, pv.height*3), Image.NEAREST).save('preview64.png')
    z = Image.new('RGBA', (F*2, F), (40, 38, 46, 255))
    z.alpha_composite(Image.fromarray(res['col'][0]), (0, 0)); z.alpha_composite(Image.fromarray(res['vamp'][0]), (F, 0))
    z.resize((F*2*7, F*7), Image.NEAREST).save('zoom64.png')
