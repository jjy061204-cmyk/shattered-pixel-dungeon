# 정령사 인게임 도트 v10 1단계 — 뱀파이어를 만든 방식(chibi/make64.py: 꼬마 비율 일러스트를 원본 해상도에서 영역 평균으로 바로 줄이고,
# 국소 대비를 살린 뒤 색을 K개로 정리)을 캐릭터 선택 그림에 그대로 씀.
#  선택 그림은 7등신 어른 그림이라, 먼저 원본 해상도에서 '꼬마 비율 일러스트'로 부드럽게 휨(머리는 크게, 몸·다리는 낮게, 기운 몸은 바로 세움)
#  → 큰 캔버스(64칸의 32배)에서 영역 평균으로 64칸까지 한 번에 줄임. 칸마다 한 점을 고르지 않으니 뭉개진 얼룩·튀는 점이 없음
import os, sys
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'elem9'))
import src as SRC9          # 지팡이·정령 빛방울 지우기 (elem9/src.py)

F = 64; Z = 32              # 64칸 × 32배 캔버스에서 휜 뒤 영역 평균으로 줄임
# 원본(좌우 뒤집은 뒤) y → 64칸 y : 리본 꼭대기 · 눈 · 턱 · 허리 리본 · 치맛단 · 발바닥
VY = [(58, 5.0), (208, 23.0), (258, 28.0), (490, 37.5), (1015, 55.0), (1268, 62.5)]
# 원본 y, 가로 배율(64칸/원본), 가운데 x(원본)
HX = [(258, 1 / 8.5, 570), (330, 1 / 12.5, 560), (490, 1 / 13.5, 525), (700, 1 / 17.5, 600),
      (1000, 1 / 17.5, 605), (1080, 1 / 16.0, 560), (1268, 1 / 16.0, 555)]

def src_rgba():
    o = SRC9.load()
    return np.ascontiguousarray(o[:, ::-1])          # 게임 속 영웅은 오른쪽을 봄 → 좌우 뒤집기

def inv_y(o):
    ys = np.array([p[1] for p in VY]); ss = np.array([p[0] for p in VY])
    r = np.interp(o, ys, ss)
    lo, hi = o < ys[0], o > ys[-1]
    r[lo] = ss[0] + (o[lo] - ys[0]) * (ss[1] - ss[0]) / (ys[1] - ys[0])
    r[hi] = ss[-1] + (o[hi] - ys[-1]) * (ss[-1] - ss[-2]) / (ys[-1] - ys[-2])
    return r

def sx_cx(y):
    ys = [h[0] for h in HX]
    return np.interp(y, ys, [h[1] for h in HX]), np.interp(y, ys, [h[2] for h in HX])

def fwd(x, y):
    """원본 점 → 64칸 좌표 (손질 위치 잡기용)"""
    oy = float(np.interp(y, [p[0] for p in VY], [p[1] for p in VY]))
    sx, cx = sx_cx(y)
    return 32 + (x - cx) * sx, oy

def chibi(rgba, sharpen=0.8):
    """꼬마 비율로 휜 큰 그림 (64·Z 크기, 미리 곱한 알파)"""
    a = rgba[..., 3:4].astype(np.float32) / 255
    rgb = rgba[..., :3].astype(np.float32)
    # 국소 대비 키우기 (줄여도 눈·금테·리본이 남게) — 그림 안에서만
    blur = cv2.GaussianBlur(rgb, (0, 0), 3)
    rgb = np.clip(rgb + sharpen * (rgb - blur), 0, 255)
    pm = np.dstack([rgb * a, a[..., 0] * 255])
    N = F * Z
    oy = (np.arange(N) + 0.5) / Z
    sy = inv_y(oy)
    sx, cx = sx_cx(sy)
    ox = (np.arange(N) + 0.5) / Z
    mx = (cx[:, None] + (ox[None, :] - 32) / sx[:, None]).astype(np.float32)
    my = np.repeat(sy[:, None], N, 1).astype(np.float32)
    return cv2.remap(pm, mx - 0.5, my - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

def shrink(big, colors=44, cut=0.45):
    s = cv2.resize(big, (F, F), interpolation=cv2.INTER_AREA)
    al = s[..., 3] / 255
    c = s[..., :3] / np.maximum(al[..., None], 1e-3)
    m = al > cut
    px = c[m].astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2)
    _, lb, cen = cv2.kmeans(px, colors, None, crit, 6, cv2.KMEANS_PP_CENTERS)
    o = np.zeros((F, F, 4), np.uint8)
    o[m, :3] = np.clip(cen[lb.ravel()], 0, 255).astype(np.uint8); o[m, 3] = 255
    return o

if __name__ == '__main__':
    big = chibi(src_rgba())
    v = big.copy(); v[..., :3] /= np.maximum(v[..., 3:4] / 255, 1e-3)
    Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save('/tmp/mu/chibi_big.png')
    o = shrink(big)
    np.save('/tmp/elem10_raw.npy', o)
