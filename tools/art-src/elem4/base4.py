# 정령사 64x64 도트 v4: 원본을 줄인 도트(f60)를 바탕으로
#  - 자글자글한 외톨이 점을 정리하고 색을 36개로 묶어 뭉개짐 없이 깔끔하게
#  - 얼굴은 원본 그림의 생김새대로 한 칸씩 다시 찍음 (눈: 위 속눈썹 3칸 + 눈꼬리, 눈동자 3칸/2칸, 위는 짙고 아래는 밝은 초록, 작은 반짝임)
import numpy as np, cv2
from PIL import Image
F = 64
fr = np.array(Image.open('/home/claude/work/elem3/f60.png')).astype(np.int32)
A = fr[..., 3] > 0
lum = lambda c: c[..., 0]*0.3 + c[..., 1]*0.59 + c[..., 2]*0.11

# 1) 외톨이 점: 둘레 8칸 대부분과 많이 다르면, 둘레의 중앙값 색으로
def despeckle(fr, thr=90, need=6, protect=None):
    out = fr.copy()
    for y in range(1, F-1):
        for x in range(1, F-1):
            if not A[y, x] or (protect is not None and protect[y, x]): continue
            nb = [fr[y+dy, x+dx, :3] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy) and A[y+dy, x+dx]]
            if len(nb) < 7: continue
            nb = np.array(nb)
            d = np.abs(nb - fr[y, x, :3]).sum(1)
            if (d > thr).sum() >= need:
                med = np.median(nb, 0)
                # 둘레끼리는 비슷할 때만 (진짜 외톨이)
                if np.abs(nb - med).sum(1).mean() < thr*0.8:
                    out[y, x, :3] = med
    return out
face = np.zeros((F, F), bool); face[15:25, 26:43] = True
fr = despeckle(fr, protect=face)
fr = despeckle(fr, thr=110, need=7, protect=face)

# 2) 색 묶기
px = fr[A][:, :3].astype(np.float32)
cv2.setRNGSeed(5)
_, lb, cen = cv2.kmeans(px, 36, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2), 5, cv2.KMEANS_PP_CENTERS)
fr[A, :3] = np.clip(cen[lb.ravel()], 0, 255).astype(np.int32)

# 3) 얼굴
SK = (252, 238, 230); SKL = (255, 248, 242); SKS = (240, 212, 204); SKD = (226, 184, 180); BL = (244, 184, 184)
L = (52, 22, 32); LB = (110, 58, 56)
KD = (34, 84, 58); I = (70, 140, 90); G = (130, 194, 126); SH = (234, 250, 234)
M = (160, 52, 70); N = (228, 120, 134)
PAL = {'s': SK, 'l': SKL, 'd': SKS, 'D': SKD, 'p': BL, 'L': L, 'b': LB, 'k': KD, 'i': I, 'g': G, 'w': SH, 'm': M, 'n': N}
# x 28..40, y 16..23   ('.' = 그대로 둠)
FACE = {
    16: ".............",
    17: "...dd.dddLLL.",
    18: "..LLLsssskkkb",
    19: ".Lwkksslswgi..",
    20: "..igssllsppd.",
    21: "..pdsssmnsd..",
    22: "...dsssssd...",
    23: "....DdddD....",
}
X0 = 28
for y, row in FACE.items():
    for i, ch in enumerate(row):
        if ch in PAL:
            fr[y, X0 + i, :3] = PAL[ch]; fr[y, X0 + i, 3] = 255
fr = fr.astype(np.uint8)
# 4) 바깥 테두리 한 칸으로 (렌더할 때 둘레에 외곽선을 다시 두름)
A2 = fr[..., 3] > 0
edge = A2 & (cv2.erode(A2.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) == 0)
fr[edge & (lum(fr.astype(float)) < 62)] = 0
Image.fromarray(fr).save('elem64_base.png')

def view(f, fn):
    a = f[..., 3] > 0
    ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
    v = f.copy(); v[ring] = (16, 10, 18, 255)
    bg = Image.new('RGBA', (F, F), (61, 59, 72, 255)); bg.alpha_composite(Image.fromarray(v))
    s = Image.new('RGBA', (640 + 138, 640), (61, 59, 72, 255)); s.paste(bg.resize((640, 640), Image.NEAREST), (0, 0))
    s.paste(bg.resize((128, 128), Image.NEAREST), (650, 0)); s.paste(bg, (650, 140)); s.save(fn)
view(fr, 'base_view.png')
