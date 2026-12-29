# 거대한 도서관(지옥 변형, 12-29) 타일 시트 — 원작 드워프 도시 시트(tiles_city.png, 책장이 들어 있음)의 모양·명암을 그대로 두고 빛깔만 다시 칠함.
#  바닥 = 짙은 호두나무 빛 판석, 벽 = 서늘한 잿빛 푸른 돌, 책장 = 붉은 참나무와 바랜 책등, 융단 = 짙은 청록과 황동 단추,
#  풀 = 바닥에 흩어진 양피지 조각, 높은 풀 = 웃자란 양피지 덩굴, 불씨 = 잉크 얼룩, 물 = 고인 잉크
# python3 tiles.py write [확인.png]
import os, sys, colorsys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '../../../core/src/main/assets/environment/')
FLOOR = [(16, 11, 13), (38, 26, 26), (62, 43, 39), (86, 62, 52), (112, 84, 68), (144, 112, 90)]
STONE = [(14, 15, 24), (44, 48, 66), (78, 86, 110), (116, 126, 150), (156, 168, 186), (200, 210, 220), (232, 238, 242)]
OAK = [(26, 15, 15), (58, 32, 26), (92, 52, 38), (122, 74, 50), (154, 100, 66), (190, 136, 92)]
RUG = [(8, 22, 26), (14, 44, 48), (24, 68, 70), (40, 96, 94), (72, 132, 122)]
PAPER = [(92, 72, 54), (150, 122, 88), (200, 174, 132), (232, 214, 176), (252, 244, 222)]
INK = [(8, 10, 22), (18, 24, 52), (34, 48, 96), (66, 92, 160)]
BRASS = [(74, 46, 20), (140, 92, 34), (206, 150, 58), (248, 208, 110)]
def grad(p, t):
    t = max(0., min(1., t)) * (len(p) - 1); i = min(len(p) - 2, int(t)); f = t - i
    return tuple(int(round(p[i][k] + (p[i + 1][k] - p[i][k]) * f)) for k in range(3))
def lum(c): return (.299 * c[0] + .587 * c[1] + .114 * c[2]) / 255.
def px(c, cell):
    r, g, b, a = c
    if a == 0: return c
    h, s, v = colorsys.rgb_to_hsv(r / 255., g / 255., b / 255.); L = lum(c); col, row = cell
    if L < .02: return (0, 0, 0, a)
    plant = row in (4, 7, 14) and 2 <= col <= 6 and row == 4 or row == 7 and 10 <= col <= 14 or row == 14 and 10 <= col <= 14 or row == 0 and col in (2, 8)
    if plant:
        if (row, col) in ((4, 3), (4, 6), (7, 11), (7, 14), (14, 11), (14, 14)) and L > .12 and not (.55 < h < .7 and s > .15 and L < .3): return grad([(60, 48, 42), (108, 92, 74), (152, 134, 108), (196, 180, 150)], L * .95) + (a,)   # 밟혀 구겨진 것
        if .20 < h < .45 and s > .25: return grad(PAPER, .10 + L * 1.05) + (a,)                     # 줄기 → 양피지 조각
        if (s < .12 or v > .85) and L > .45: return grad(PAPER, .55 + L * .45) + (a,)               # 꽃 → 흰 종이
        if row in (4, 7, 14) and s < .25 and L > .20: return grad(PAPER, L * .8) + (a,)              # 밟힌 것
    if row == 0 and col in (3, 9) and (L < .09 or h < .05 or h > .95) and not (.5 < h < .7 and L > .12):
        return grad(INK, .95 if s > .6 and v > .4 else L * 3) + (a,)                                 # 불씨 → 잉크 얼룩
    if .42 < h < .56 and (s > .45 or (s > .12 and L > .45 and col in (3, 5, 11, 12, 13, 14, 15))): return c                                                          # 수정 문·자물쇠
    if h < .20 and s > .72 and (v > .55 or v > .3 and (row, col) == (7, 0)) and row in (1, 3, 7): return grad(BRASS, L * 1.25) + (a,)     # 금장식
    door = row == 3 and col in (8, 9, 10) or row == 7 and col in (0, 2) or row == 13 and 4 <= col <= 11 or row == 14 and col in (0, 3, 4)
    if door and s < .20 and .10 < v < .345 and h < .14: return grad(OAK, .10 + (L - .10) * 2.7) + (a,)   # 문짝: 벽과 갈라 보이게 짙은 참나무 (12-29)
    rug = (row == 0 and col in (4, 10)) or (row == 1 and col == 10)
    if h < .13 and s > .60 and v > .45 and L < .55 and (rug or row in (4, 7, 8)): return grad(BRASS, L * 1.9) + (a,)
    if (rug or (row in (4, 7, 8) and h < .10 and s > .35 and L < .30)) and not (row == 4 and col == 1) and not (row == 7 and col == 9) : return grad(RUG, .06 + L * 1.7) + (a,)
    shelf = (row == 3 and col in (2, 6)) or (row in (5, 6) and col >= 12)
    if shelf and not (.04 < h < .12 and .28 < s < .62 and L > .24):                                  # 책등: 조금 더 바랜 빛
        q = colorsys.hsv_to_rgb(h, min(1, s * .85), min(1, v * 1.12 + .02)); return tuple(int(i * 255) for i in q) + (a,)
    if .04 < h < .12 and .28 < s < .70 and L > .10 and (shelf or row >= 11 or row in (4, 7, 14)): return grad(OAK, (L - .08) * 1.55) + (a,)   # 나무
    if .5 < h < .75 and s > .08: return grad(FLOOR, (L - .04) * 2.15) + (a,)                         # 바닥 (푸른 판석)
    if (h < .14 or h > .86) and L > .05: return grad(STONE, (L - .03) * 1.02) + (a,)                 # 벽·석상·받침
    return grad(STONE, L) + (a,)
def tiles():
    im = Image.open(A + 'tiles_city.png').convert('RGBA'); out = im.copy(); p, q = out.load(), im.load()
    for y in range(256):
        for x in range(256): p[x, y] = px(q[x, y], (x // 16, y // 16))
    return out
def water():
    im = Image.open(A + 'water3.png').convert('RGBA'); out = im.copy(); p, q = out.load(), im.load()
    Ls = [lum(q[x, y]) for y in range(im.height) for x in range(im.width)]; lo, hi = min(Ls), max(Ls)
    for y in range(im.height):
        for x in range(im.width):
            t = (lum(q[x, y]) - lo) / max(.001, hi - lo); p[x, y] = grad([(10, 12, 28), (20, 26, 56), (34, 46, 92), (58, 78, 140)], t) + (q[x, y][3],)
    return out
if __name__ == '__main__':
    t, w = tiles(), water()
    if 'write' in sys.argv: t.save(A + 'tiles_library.png'); w.save(A + 'water_library.png'); print('write', w.size)
    for a in sys.argv[1:]:
        if a.endswith('.png'): b = Image.new('RGBA', t.size, (60, 0, 60, 255)); b.alpha_composite(t); b.resize((1024, 1024), 0).save(a)
