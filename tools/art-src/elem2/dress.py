# 드레스를 영역별로 다시 그림: 원본 실루엣과 명암 흐름은 따르되, 초록 겉치마·흰 프릴 앞판·소매·리본·구두를 또렷하게 나눔
import numpy as np, cv2
from PIL import Image
F = 64
cont = np.load('cont.npy'); m = np.load('mask.npy'); fd = np.load('fd.npy')
ox, oy, k, X0, Y0 = np.load('geom.npy'); ox, oy = int(ox), int(oy)
H, W = m.shape
poster = np.array(Image.open('poster64.png'))

def full(a):
    o = np.zeros((F, F) + a.shape[2:], a.dtype); o[oy:oy+H, ox:ox+W] = a; return o
C = full(cont); M = full(m); FD = full(fd)
LUM = C[..., 0]*0.3 + C[..., 1]*0.59 + C[..., 2]*0.11

def poly(pts):
    mm = np.zeros((F, F), np.uint8); cv2.fillPoly(mm, [np.array(pts, np.int32)], 1); return mm.astype(bool)
DRILL = poly([(12, 9), (20, 7), (25, 12), (25, 20), (23, 30), (23, 40), (19, 45), (12, 43), (8, 34), (7, 24), (8, 15)]) | \
        poly([(39, 5), (46, 7), (51, 13), (54, 22), (56, 30), (55, 38), (50, 43), (44, 41), (44, 30), (42, 22), (40, 14)])
YY, XX = np.mgrid[0:F, 0:F]
HEADZ = (YY < 23)
KEEP = M & (DRILL | HEADZ)

GREEN = [(60, 66, 42), (92, 102, 64), (128, 138, 88), (166, 174, 118), (200, 204, 154)]
WHITE = [(178, 140, 150), (220, 190, 196), (240, 222, 222), (253, 247, 244)]
SKIN = [(220, 168, 166), (244, 208, 202), (252, 232, 226)]
LINE_G = (44, 40, 30); LINE_W = (150, 106, 118); OUT = (40, 18, 28)

def tone(ramp, lo, hi, bias=0.0):
    t = np.clip((LUM - lo) / (hi - lo) + bias, 0, 0.999)
    return (t * len(ramp)).astype(int)

Z = {}
Z['sleeveL'] = poly([(24, 26), (30, 24), (31, 32), (29, 35), (25, 35), (23, 31)])
Z['cuffL'] = poly([(24, 33), (30, 33), (30, 36), (24, 36)])
Z['bodice'] = poly([(30, 25), (34, 25), (34, 34), (30, 34)])
Z['panel'] = poly([(34, 24), (38, 24), (39, 34), (42, 47), (31, 47), (33, 34)])
Z['sleeveR'] = poly([(38, 24), (42, 25), (44, 32), (41, 35), (38, 31)])
Z['collar'] = poly([(31, 23), (40, 23), (40, 25), (31, 25)])
Z['bowN'] = poly([(33, 24), (38, 24), (38, 26), (33, 26)])
Z['waist'] = poly([(32, 31), (40, 31), (40, 34), (32, 34)])
Z['skirtL'] = poly([(30, 33), (33, 34), (32, 47), (15, 48), (19, 40), (24, 35)])
Z['skirtR'] = poly([(39, 32), (43, 33), (48, 39), (53, 48), (41, 48), (39, 35)])
Z['hem'] = (YY >= 46) & (YY <= 51)
Z['under'] = (YY >= 51) & (YY <= 54)
Z['legs'] = poly([(32, 48), (38, 48), (38, 56), (32, 56)])
Z['shoes'] = (YY >= 55)

out = poster.copy()
body = M & ~KEEP
def paint(sel, ramp, lo, hi, bias=0.0, line=None, lt=0.5):
    sel = sel & body
    idx = tone(ramp, lo, hi, bias)
    for i, c in enumerate(ramp):
        q = sel & (idx == i); out[q, :3] = c; out[q, 3] = 255
    if line is not None:
        q = sel & (FD > lt); out[q, :3] = line

# 아래부터 위로 (나중에 칠한 것이 위)
paint(Z['under'], GREEN[:3], 40, 140, -0.2, OUT, 0.6)
paint(Z['hem'], WHITE, 120, 245, 0.15, LINE_W, 0.55)
# 치맛단 아래 양쪽 초록 끝자락
paint(((YY >= 49) & ((XX < 24) | (XX > 45))), GREEN, 60, 210, 0.0, LINE_G, 0.5)
paint(Z['skirtL'], GREEN, 70, 215, 0.05, LINE_G, 0.55)
paint(Z['skirtR'], GREEN, 70, 215, 0.05, LINE_G, 0.55)
# 초록 겉치마 아래로 흰 프릴 단이 물결 모양으로 드러남 (양 끝은 초록 자락)
hem = (YY >= 47) & (YY <= 50) & (XX >= 18) & (XX <= 50)
hem &= ~((YY == 47) & (XX % 3 == 0))
paint(hem, WHITE, 110, 240, 0.25, LINE_W, 0.65)
for x in range(18, 51):
    y = 50 if x % 3 else 51
    if body[y, x]: out[y, x, :3] = WHITE[0]
paint(Z['panel'], WHITE, 120, 245, 0.2, LINE_W, 0.6)
# 앞판 프릴 층: 3줄마다 분홍 그늘, 물결 모양
for y in (37, 40, 43, 46):
    for x in range(31, 43):
        if Z['panel'][y, x] and body[y, x]:
            out[y, x, :3] = WHITE[1] if (x + y) % 2 == 0 else WHITE[0]
            if body[y - 1, x] and Z['panel'][y - 1, x]: out[y - 1, x, :3] = WHITE[3]
paint(Z['sleeveR'], WHITE, 120, 245, 0.1, LINE_W, 0.55)
paint(Z['bodice'], GREEN, 70, 215, 0.0, LINE_G, 0.55)
paint(Z['sleeveL'], GREEN, 70, 215, 0.05, LINE_G, 0.55)
paint(Z['cuffL'] & (YY >= 33), WHITE, 120, 245, 0.25, None)
paint(Z['collar'], WHITE, 120, 245, 0.25, None)
paint(Z['bowN'], GREEN, 70, 215, 0.1, LINE_G, 0.6)
paint(Z['waist'], GREEN, 70, 215, 0.05, LINE_G, 0.6)
paint(Z['legs'] & (YY >= 49), SKIN, 150, 245, 0.2, None)
# 다리 사이 그늘
for y in range(49, 56):
    if body[y, 35]: out[y, 35, :3] = SKIN[0]
paint(Z['shoes'], GREEN[:4], 50, 190, -0.1, OUT, 0.5)
# 구두 리본 (밝은 초록) 과 밑창
for (x, y) in [(31, 56), (32, 56), (33, 55), (36, 56), (37, 56), (38, 55)]:
    if out[y, x, 3]: out[y, x, :3] = GREEN[3]
for x in range(28, 42):
    for y in (60, 61, 62):
        if out[y, x, 3] and body[y, x] and (y == 62 or not body[y + 1, x]): out[y, x, :3] = (52, 36, 30)
Image.fromarray(out).save('dress64.png')
