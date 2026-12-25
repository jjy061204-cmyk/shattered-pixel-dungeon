# 기사단장·마도사 영웅 선택 화면 (12-25 밤, 지금 쓰는 것)
#  사용자가 나노바나나로 뽑은 그림(knight_src.png·magus_src.png, 1344x756)을 원작 선택 화면 느낌으로 손봄 — 인물 디자인·자세·장소는 그대로
#  원작 여섯 장과 견준 차이(받은 그림은 회색빛이 돌고 배경이 인물만큼 자잘함)를 메움:
#   배경 = 자잘한 무늬를 큰 붓질로 뭉치고, 한 가지 빛깔로 묶고, 인물 뒤를 밝히고 가장자리를 어둡게
#   인물 = 명암과 옷 빛깔을 또렷하게, 뒤에서 드는 빛의 테두리
# 실행: python3 paint.py [write]  → splashes/magus.jpg (write 없으면 확인용만)
# 기사단장은 사용자가 도트판(../knight_splash.py)으로 되돌려 달라고 해서 확인용 그림만 만들고 게임에는 쓰지 않음
import os, sys, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'splashes'); CHK = '/home/claude/work/sp'
W, H = 1600, 900; K = W / 1344.
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
rgb = lambda *c: np.array(c[::-1], np.float32) / 255.
def up(a, i=cv2.INTER_LANCZOS4): return cv2.resize(a, (W, H), interpolation=i)
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def lum(a): return a @ np.array([.114, .587, .299], np.float32)
def screen(a, b): return 1 - (1 - a) * (1 - b)
def blob(cx, cy, sx, sy): return np.exp(-(((XX - cx) / sx) ** 2 + ((YY - cy) / sy) ** 2) / 2)[..., None]

# ── 인물 오려 내기 (받은 그림 좌표의 다각형 → GrabCut)
def grab(im, sure, maybe, bgs):
    m = np.full(im.shape[:2], cv2.GC_BGD, np.uint8); cv2.fillPoly(m, [np.int32(maybe)], cv2.GC_PR_FGD)
    for s in sure: cv2.fillPoly(m, [np.int32(s)], cv2.GC_FGD)
    for s in bgs: cv2.fillPoly(m, [np.int32(s)], cv2.GC_BGD)
    cv2.setRNGSeed(1); cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 7, cv2.GC_INIT_WITH_MASK); f = ((m == 1) | (m == 3)).astype(np.uint8) * 255
    n, l, st, _ = cv2.connectedComponentsWithStats(f); keep = np.zeros_like(f)
    for i in range(1, n):
        if st[i, 4] > 400: keep[l == i] = 255
    return keep
KNIGHT = ([[(640, 90), (700, 90), (715, 150), (790, 180), (795, 300), (760, 340), (810, 600), (825, 640), (795, 640), (745, 690), (780, 715), (700, 715), (672, 725), (640, 715), (560, 715), (600, 690), (560, 640), (530, 630), (570, 340), (550, 300), (560, 180), (640, 150)]],
          [(640, 40), (705, 40), (722, 120), (812, 160), (815, 320), (848, 610), (830, 665), (800, 665), (806, 732), (690, 735), (672, 742), (650, 735), (538, 732), (545, 665), (505, 625), (530, 320), (530, 170), (620, 125)],
          [[(556, 628), (584, 632), (582, 690), (552, 680)], [(622, 634), (656, 632), (664, 722), (615, 712)], [(690, 632), (722, 634), (724, 718), (684, 722)], [(776, 632), (794, 628), (796, 662), (774, 662)]])
MAGUS = ([[(645, 150), (690, 150), (705, 230), (740, 280), (790, 300), (770, 350), (730, 340), (740, 420), (775, 620), (740, 650), (750, 720), (735, 720), (720, 660), (655, 660), (655, 690), (615, 700), (640, 680), (640, 640), (595, 620), (630, 420), (625, 340), (590, 330), (560, 330), (560, 315), (610, 280), (640, 230)],
          [(728, 246), (736, 258), (752, 252), (766, 262), (800, 246), (818, 250), (808, 268), (772, 284), (730, 262)], [(694, 142), (708, 148), (712, 158), (700, 160)], [(602, 378), (616, 374), (620, 412), (602, 414)]],
         [(640, 100), (715, 100), (740, 180), (745, 250), (800, 232), (832, 260), (800, 400), (765, 410), (800, 640), (760, 665), (775, 740), (715, 740), (700, 665), (675, 665), (672, 715), (585, 715), (620, 660), (570, 625), (615, 420), (590, 385), (545, 370), (550, 325), (492, 305), (500, 268), (565, 288), (600, 250), (622, 190), (625, 130)],
         [[(664, 636), (680, 640), (686, 653), (722, 650), (726, 668), (722, 692), (662, 690)]])

def unstar(im):
    """오른쪽 아래에 찍힌 별 표시: 반투명한 흰빛을 걷어 내고 테두리만 메움"""
    cx, cy, r = 1224, 636, 25; t = np.linspace(0, 2 * np.pi, 600); k = (np.abs(np.cos(t)) ** .72 + np.abs(np.sin(t)) ** .72) ** (-1 / .72)
    p = np.stack([cx + r * k * np.cos(t), cy + r * k * np.sin(t)], 1); m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.round(p * 16))], 255, shift=4)
    out = im.astype(np.float32); inner = cv2.erode(m, np.ones((3, 3), np.uint8)) > 0; ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0)
    a = np.clip((np.median(out[inner], 0) - np.median(out[ring], 0)) / (255 - np.median(out[ring], 0)), .05, .6).mean(); out[inner] = np.clip((out[inner] - 255 * a) / (1 - a), 0, 255)
    edge = cv2.dilate(m, np.ones((7, 7), np.uint8)) & ~cv2.erode(m, np.ones((5, 5), np.uint8)); return cv2.inpaint(out.astype(np.uint8), edge, 4, cv2.INPAINT_TELEA)

def fill(a, m):
    """인물이 있던 자리를 둘레 빛깔로 메움 (배경을 뭉갤 때 인물 빛깔이 번지지 않게)"""
    w = 1 - m[..., None]; out = a * w; done = w.copy(); s = 4
    while s < 400:
        n, d = blur(a * w, s), blur(w, s)
        d = d[..., None] if d.ndim == 2 else d; f = n / np.maximum(d, 1e-4); t = np.clip(d * 6, 0, 1) * (1 - done); out += f * t; done += t; s *= 2
    return out + blur(a, 60) * (1 - done)

def brush(a, r):
    """큰 붓질: 여덟 방향 부채꼴 가운데 가장 고른 쪽의 빛깔을 고름(쿠와하라). 모서리는 남고 자잘한 무늬는 뭉침"""
    g = lum(a); best = None; n = 2 * r + 1; yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; ang = np.arctan2(yy, xx); d = np.hypot(yy, xx); num = 0; den = 0
    for k in range(8):
        da = np.abs((ang - k * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi); ker = ((da <= np.pi / 6) & (d <= r)).astype(np.float32) * np.exp(-(d / r) ** 2); ker[r, r] = .5; ker /= ker.sum()
        m = cv2.filter2D(a, -1, ker); v = cv2.filter2D(g * g, -1, ker) - cv2.filter2D(g, -1, ker) ** 2; w = (1 / (1 + 4000 * np.maximum(v, 0)) ** 4)[..., None]; num = num + m * w; den = den + w
    return num / np.maximum(den, 1e-9)

def tint(L, stops):
    xs = np.linspace(0, 1, len(stops)); return np.stack([np.interp(L, xs, [s[c] for s in stops]) for c in range(3)], -1).astype(np.float32)
def curve(L, pts): xs, ys = zip(*pts); return np.interp(L, xs, ys).astype(np.float32)
def sat(a, k): L = lum(a)[..., None]; return np.clip(L + (a - L) * k, 0, 1)
def warm(a):
    """불빛 자리(주황·노랑)의 세기"""
    b, g, r = a[..., 0], a[..., 1], a[..., 2]; return np.clip((r - b - .16) * 4, 0, 1) * np.clip((r - .26) * 3, 0, 1)

def shapes(b): return np.clip(b + (b - blur(b, 26)) * .42 + (b - blur(b, 5)) * .25, 0, 1)      # 덩어리 사이의 명암을 또렷하게
def rim(m, dx, dy, w, soft=1.2):
    """(dx,dy) 쪽에서 드는 빛이 닿는 가장자리"""
    s = cv2.warpAffine(blur(m, soft), np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H)); return np.clip(blur(m, .8) - s, 0, 1) * w

def figure(a, m, con, k):
    base = brush(a, 2); f = a * .5 + base * .5; f = np.clip(f + (f - blur(f, 2.4)) * .32, 0, 1); L = lum(f); T = curve(L, con); f = f * (T / np.maximum(L, 1e-3))[..., None]; return sat(np.clip(f, 0, 1), k)

def load(name, spec):
    im = unstar(cv2.imread(os.path.join(HERE, name))); m = grab(im, *spec); a = up(im).astype(np.float32) / 255.; m = blur(up(m, cv2.INTER_CUBIC).astype(np.float32) / 255., 1.6); low = np.clip((YY - 690) / 50, 0, 1) * .26; m = np.clip((m - .32 - low) / .36, 0, 1); return np.clip(a, 0, 1), m      # 발치는 바닥 빛깔이 묻지 않게 조금 더 안쪽으로

def knight():
    a, m = load('knight_src.png', KNIGHT); bg = fill(a, np.clip(blur(cv2.dilate(m, np.ones((9, 9), np.uint8)), 2), 0, 1)); w = brush(bg, 5) * .65 + brush(bg, 3) * .35; fire = warm(bg)[..., None]
    b = shapes(w); L = curve(lum(b), [(0, 0), (.12, .06), (.25, .19), (.38, .38), (.52, .60), (.68, .84), (1, 1)])
    b = tint(L, [rgb(8, 14, 26), rgb(20, 46, 66), rgb(48, 92, 112), rgb(100, 146, 154), rgb(206, 192, 146), rgb(255, 226, 156)]) * .60 + sat(b * (L / np.maximum(lum(b), 1e-3))[..., None], 1.7) * .40
    b = screen(b, blob(800, 290, 460, 80) * rgb(255, 160, 70) * .42); b = screen(b, blob(800, 260, 190, 150) * rgb(255, 214, 150) * .20)                      # 지평선의 금빛이 인물 뒤를 밝힘
    hsv = cv2.cvtColor(w, cv2.COLOR_BGR2HSV); green = blur(((hsv[..., 0] > 130) & (hsv[..., 0] < 190) & (hsv[..., 1] > .30) & (YY > 440) & (YY < 740)).astype(np.float32), 2)[..., None]
    b = b * (1 - green * .8) + tint(np.clip(lum(w) * 2.1, 0, 1), [rgb(6, 26, 28), rgb(18, 74, 72), rgb(50, 122, 112), rgb(170, 200, 150)]) * green * .8       # 깃발
    lit = np.clip(blob(400, 560, 150, 110) * 1.1 + blob(1440, 600, 210, 170) * 1.2, 0, 1); b = b * (1 - lit * .62) + tint(np.clip(lum(shapes(w)) * 1.55, 0, 1), [rgb(20, 12, 12), rgb(96, 46, 18), rgb(206, 116, 38), rgb(255, 208, 112)]) * lit * .62   # 화로 빛이 닿는 돌벽
    b = b * (1 - fire * .85) + sat(np.clip(bg * 1.25, 0, 1), 1.5) * fire * .85; b = screen(b, blob(342, 540, 80, 70) * rgb(255, 140, 48) * .30); b = screen(b, blob(1470, 640, 110, 100) * rgb(255, 140, 48) * .34)
    v = np.clip(np.hypot((XX - 800) / 940, (YY - 420) / 680), 0, 1.4) ** 2.6 * .56; b = b * (1 - np.clip(v, 0, .8))[..., None]
    f = figure(a, m, [(0, 0), (.08, .055), (.2, .18), (.4, .45), (.65, .78), (1, 1)], 1.28); hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); green = ((hsv[..., 0] > 120) & (hsv[..., 0] < 200)).astype(np.float32) * np.clip((hsv[..., 1] - .22) * 5, 0, 1); side = np.zeros((H, W), np.float32); cv2.fillPoly(side, [np.int32(np.float32([(548, 322), (598, 322), (580, 380), (578, 450), (576, 640), (505, 660)]) * K)], 1.); green = blur(np.maximum(green, cv2.morphologyEx(green, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) * side), 1.5)[..., None]
    f = f * (1 - green) + tint(np.clip(lum(f) * 1.7, 0, 1), [rgb(6, 20, 26), rgb(12, 60, 66), rgb(30, 112, 114), rgb(120, 190, 178)]) * green                          # 망토는 또렷한 청록으로
    top = np.clip((560 - YY) / 260, 0, 1)[..., None]; low = np.clip((XX - 925) / 25, 0, 1)[..., None] * np.clip((YY - 420) / 200, 0, 1)[..., None] * np.clip((880 - YY) / 160, 0, 1)[..., None]; q = (.30 + .70 * np.clip(lum(f) * 2, 0, 1))[..., None]
    f = screen(f, rim(m, -3, 2, 1)[..., None] * rgb(255, 200, 130) * .55 * top * q); f = screen(f, rim(m, 4, 2, 1)[..., None] * (rgb(255, 200, 130) * .55 * top + rgb(255, 130, 48) * .60 * low) * q); f = f * (1 - .15 * np.clip((YY - 560) / 340, 0, 1))[..., None]
    return finish(b, f, m, 802, 862)

def magus():
    a, m = load('magus_src.png', MAGUS); bg = fill(a, np.clip(blur(cv2.dilate(m, np.ones((9, 9), np.uint8)), 2), 0, 1)); w = brush(bg, 5) * .65 + brush(bg, 3) * .35; fire = warm(bg)[..., None] * np.clip(blob(255, 480, 210, 170) * 1.6, 0, 1)
    b = shapes(w); L = lum(b); inwin = blur((np.clip((w[..., 0] - w[..., 2] - .02) * 7, 0, 1) * (YY < 560) * (np.abs(XX - 800) < 330)).astype(np.float32), 3)
    L = curve(L, [(0, 0), (.1, .06), (.2, .17), (.32, .33), (.5, .56), (.8, .86), (1, 1)]); L = L * (1 - inwin) + np.clip(L * 1.45 + .10, 0, 1) * inwin; k = sat(b * (L / np.maximum(lum(b), 1e-3))[..., None], 1.45)
    cool = tint(L, [rgb(8, 9, 26), rgb(28, 32, 74), rgb(58, 68, 128), rgb(96, 126, 194), rgb(168, 202, 240), rgb(240, 248, 255)]); hot = tint(np.clip(L * 1.25, 0, 1), [rgb(16, 9, 12), rgb(84, 42, 22), rgb(186, 106, 40), rgb(250, 196, 104), rgb(255, 238, 190)])
    b = cool * .62 + k * .38; lit = np.clip(blob(230, 430, 230, 210) * 1.25, 0, 1) * (1 - inwin[..., None]); b = b * (1 - lit * .80) + hot * lit * .80                          # 왼쪽 촛불 자리는 호박빛, 나머지는 달빛
    brass = np.clip(1.5 * blob(1276, 590, 110, 160), 0, 1) * np.clip((w[..., 2] - w[..., 0] - .10) * 6, 0, 1)[..., None]; b = b * (1 - brass * .7) + sat(np.clip(w * 1.35, 0, 1), 1.35) * brass * .7                     # 천체 모형의 황동
    b = screen(b, blob(800, 270, 230, 180) * rgb(120, 168, 255) * .30); ray = np.zeros((H, W), np.float32)                                                      # 창에서 바닥으로 드는 달빛
    for x0, x1, dx in ((500, 628, -190), (712, 892, 0), (972, 1106, 190)): cv2.fillPoly(ray, [np.int32([(x0, 160), (x1, 160), (x1 + dx * 1.5 + 40, 900), (x0 + dx * 1.5 - 40, 900)])], 1.)
    ray = blur(ray, 16) * np.clip(1.1 - YY / 1000, 0, 1) * np.clip((YY - 160) / 200, 0, 1); b = screen(b, ray[..., None] * rgb(110, 150, 240) * .26)
    b = b * (1 - fire * .7) + sat(np.clip(bg * 1.3, 0, 1), 1.4) * fire * .7; b = screen(b, blob(246, 455, 90, 80) * rgb(255, 160, 64) * .34); b = screen(b, blob(246, 448, 30, 30) * rgb(255, 220, 140) * .5); b = screen(b, blob(632, 298, 64, 64) * rgb(120, 200, 255) * .42)
    v = np.clip(np.hypot((XX - 800) / 940, (YY - 440) / 680), 0, 1.4) ** 2.6 * .56; b = b * (1 - np.clip(v, 0, .8))[..., None]
    f = figure(a, m, [(0, 0), (.08, .05), (.2, .19), (.4, .46), (.65, .80), (1, 1)], 1.25); hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); nav = ((hsv[..., 0] > 200) & (hsv[..., 0] < 250)).astype(np.float32) * np.clip((hsv[..., 1] - .28) * 5, 0, 1) * np.clip((XX - 640) / 20, 0, 1); nav = blur(nav, 1.5)[..., None]
    f = f * (1 - nav) + tint(np.clip(lum(f) * 1.75, 0, 1), [rgb(8, 10, 28), rgb(26, 40, 88), rgb(52, 80, 148), rgb(150, 182, 230)]) * nav                                   # 로브는 또렷한 감청으로
    up_ = np.clip((760 - YY) / 420, .1, 1)[..., None]; q = (.30 + .70 * np.clip(lum(f) * 2, 0, 1))[..., None]; f = screen(f, rim(m, 4, 3, 1)[..., None] * rgb(150, 194, 255) * .62 * up_ * q); f = screen(f, rim(m, -3, 3, 1)[..., None] * rgb(255, 190, 120) * .50 * up_ * q)
    f = screen(f, blob(620, 330, 80, 70) * rgb(120, 200, 255) * .12); f = f * (1 - .12 * np.clip((YY - 620) / 280, 0, 1))[..., None]
    orb = np.zeros((H, W), np.float32); cv2.circle(orb, (int(531 * K), int(250 * K)), int(22 * K), 1., -1); orb = blur(orb, 1.5)[..., None]; b = b * (1 - orb) + np.clip(sat(a, 1.25) * 1.15, 0, 1) * orb
    out = finish(b, f, m, 800, 868); z = 1.05; M = np.float32([[z, 0, 800 - z * 786], [0, z, 892 - z * 892]]); return cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)   # 원작 영웅들 키에 가깝게 살짝 키우고 가운데로

def finish(b, f, m, cx, cy):
    b = b * (1 - blob(cx, cy, 175, 20) * .72) * (1 - blob(cx, cy + 4, 330, 34) * .35); b = b * (1 - np.clip(blur(m, 5) - m, 0, 1)[..., None] * .28); return np.clip(b * (1 - m[..., None]) + f * m[..., None], 0, 1)

def small(a):
    s = cv2.resize(a, (800, 450), interpolation=cv2.INTER_AREA); s = np.clip(s + (s - blur(s, .9)) * .28, 0, 1); return (s * 255 + .5).astype(np.uint8)

if __name__ == '__main__':
    out = [small(knight()), small(magus())]
    for n, i in zip(('knight_commander', 'magus'), out):
        cv2.imwrite(os.path.join(CHK, n + '.png'), i)
        if 'write' in sys.argv and n == 'magus': cv2.imwrite(os.path.join(SP, n + '.jpg'), i, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('write', n)
