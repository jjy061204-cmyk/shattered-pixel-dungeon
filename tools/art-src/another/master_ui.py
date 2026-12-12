# 마스터 전용 비단 UI (12-13)
#  - interfaces/master_ui.png 64x64: 원작 창 틀(chrome.png)을 붉은 비단·금실 빛깔로 옮긴 조각들 + 금실 수놓기 모서리 장식
#      (0,0) 창 20x20(여백 6) · (20,0) 탭 묶음 창 20x20(여백 6) · (40,0) 고른 탭 8x13 · (48,0)안 고른 탭 8x13
#      (56,0) 반투명 판(가방 칸 바탕) 9x9(여백 4) · (0,24) 왼쪽 위 모서리 수놓기 16x16 · (16,24) 오른쪽 아래 16x16
#  - interfaces/master_silk.png 32x32: 창 안쪽에 깔리는 비단 무늬(이어 붙여 깔림) — 붉은 비단결 + 은은한 구름 무늬 + 드문드문 금실 매화
#  - gacha.png (160,230)~ 배너별 카드 뒷면 22x30 14장 (일곱 배너 × 도박사·마스터), 4장씩 한 줄
# 실행: python3 master_ui.py [저장소 뿌리]
import sys, math
from PIL import Image
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
CH = Image.open(f'{ROOT}/core/src/main/assets/interfaces/chrome.png').convert('RGBA')

# 원작 틀의 밝기 단계 → 붉은 비단·금실
def lum(c): return c[0]*0.3 + c[1]*0.59 + c[2]*0.11
STEPS = [  # (원작 밝기 이하, 새 색)
    (48,  (58, 8, 16)),
    (54,  (76, 10, 20)),
    (60,  (100, 16, 28)),   # 창 안쪽(비단 바탕)
    (66,  (104, 18, 30)),
    (75,  (88, 14, 26)),
    (83,  (124, 72, 22)),
    (92,  (146, 96, 28)),   # 어두운 금
    (106, (170, 120, 38)),
    (125, (214, 162, 52)),  # 금
    (135, (226, 176, 66)),
    (150, (242, 202, 98)),
    (999, (255, 230, 140)), # 밝은 금
]
def recolor(c):
    if c[3] == 0: return c
    l = lum(c)
    for lim, col in STEPS:
        if l <= lim: return col + (c[3],)
def swap(x, y, w, h):
    src = CH.crop((x, y, x+w, y+h)); out = Image.new('RGBA', (w, h))
    for j in range(h):
        for i in range(w):
            out.putpixel((i, j), recolor(src.getpixel((i, j))))
    return out

UI = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
win = swap(0, 0, 20, 20)
# 안쪽 가운데는 비단 바탕색과 같게
UI.paste(win, (0, 0))
UI.paste(swap(64, 0, 20, 20), (20, 0))
UI.paste(swap(65, 22, 8, 13), (40, 0))
UI.paste(swap(75, 22, 8, 13), (48, 0))
UI.paste(swap(29, 9, 9, 9), (56, 0))

# 모서리 수놓기: 모서리의 금실 모란(가운데 붉은 수술) + 위·왼쪽 가장자리를 따라 뻗는 덩굴과 잎
GOLD, GOLD_D, GOLD_L = (226, 176, 66), (164, 112, 34), (255, 232, 150)
CC = {'G': GOLD + (235,), 'g': GOLD_D + (220,), 'Y': GOLD_L + (240,), 'R': (196, 36, 52, 255), 'r': (150, 24, 40, 255)}
CORNER = [
 "................",
 ".gGGGg..........",
 "gGYYYGg..G...G..",
 "GYGRGYGgggggggg.",
 "GYRrRYG..G.G...G",
 "GYGRGYG.....G...",
 "gGYYYGg.........",
 ".gGgGg..........",
 "..G.............",
 "..g.............",
 ".Gg.............",
 "..gG............",
 "..g.............",
 ".Gg.............",
 "..g.............",
 "..G.............",
]
def corner():
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(CORNER):
        for x, ch in enumerate(row):
            if ch in CC: im.putpixel((x, y), CC[ch])
    return im
c = corner()
UI.alpha_composite(c, (0, 24))
UI.alpha_composite(c.transpose(Image.ROTATE_180), (16, 24))
UI.save(f'{ROOT}/core/src/main/assets/interfaces/master_ui.png')

# 비단 무늬 32x32: 붉은 비단 바탕에 옅은 마름모 무늬(능화문), 마름모가 만나는 곳마다 금실 꽃
BASE = (100, 16, 28)
silk = Image.new('RGBA', (32, 32), BASE + (255,))
px = silk.load()
for y in range(32):
    for x in range(32):
        r, g, b = BASE
        if (x + 2 * y) % 8 in (0, 1): r, g, b = r + 4, g + 2, b + 2      # 비단결
        if (x + y) % 16 == 0 or (x - y) % 16 == 0: r, g, b = 116, 24, 36  # 마름모
        px[x, y] = (r, g, b, 255)
for (cx, cy) in ((0, 0), (16, 16), (0, 16), (16, 0)):
    gold = (cx + cy) % 32 == 0
    col = (196, 142, 50) if gold else (134, 34, 46)
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        px[(cx + dx) % 32, (cy + dy) % 32] = col + (255,)
    px[cx, cy] = ((240, 196, 92) if gold else (150, 40, 52)) + (255,)
silk.save(f'{ROOT}/core/src/main/assets/interfaces/master_silk.png')

# ---- 배너별 카드 뒷면 22x30 ----
# 무늬는 16x22 안쪽 칸에 그림: 글자 → 그 배너의 빛깔
MOTIF = {
 'casino': [  # 스페이드 + 마름모 격자
  "................",
  "..x...x...x...x.",
  ".x.x.x.x.x.x.x.x",
  "x...x...x...x...",
  "................",
  ".......A........",
  "......AAA.......",
  ".....AAAAA......",
  "....AAAAAAA.....",
  "...AAAAAAAAA....",
  "...AAAAAAAAA....",
  "...AAAaAaAAA....",
  "....AA.A.AA.....",
  ".......A........",
  "......AAA.......",
  "................",
  "................",
  "x...x...x...x...",
  ".x.x.x.x.x.x.x.x",
  "..x...x...x...x.",
  "................",
  "................"],
 'auction': [  # 왕관 + 월계수
  "................",
  "................",
  "..A....A....A...",
  "..AA..AAA..AA...",
  "..AAAAAaAAAAA...",
  "..AaAaAAAaAaA...",
  "..AAAAAAAAAAA...",
  "...aaaaaaaaa....",
  "................",
  "..x..........x..",
  ".x.x........x.x.",
  "..x.x......x.x..",
  "...x.x....x.x...",
  "....x.x..x.x....",
  ".....x.xx.x.....",
  "......xAAx......",
  ".......AA.......",
  "................",
  "................",
  "................",
  "................",
  "................"],
 'table': None,  # 원래 카드 뒷면 그대로
 'storm': [  # 번개 + 비
  "................",
  ".x....x....x....",
  "..........AAA...",
  "....x....AAA..x.",
  ".x......AAA.....",
  ".......AAA....x.",
  "..x...AAAAAAA...",
  "......AAAAAA....",
  ".x.......AAA..x.",
  "........AAA.....",
  "...x...AAA....x.",
  ".......AA.......",
  "..x...AA....x...",
  "......A.........",
  "..x.........x...",
  ".....x..........",
  ".........x......",
  "..x.........x...",
  "................",
  ".....x....x.....",
  "................",
  "................"],
 'steam': [  # 톱니바퀴
  "................",
  "................",
  "................",
  ".......AA.......",
  "...A..AAAA..A...",
  "..AAAAAAAAAAAA..",
  "...AAAaaaaAAA...",
  "...AAa....aAA...",
  ".AAAa......aAAA.",
  ".AAAa..xx..aAAA.",
  ".AAAa..xx..aAAA.",
  ".AAAa......aAAA.",
  "...AAa....aAA...",
  "...AAAaaaaAAA...",
  "..AAAAAAAAAAAA..",
  "...A..AAAA..A...",
  ".......AA.......",
  "................",
  "..x..x....x..x..",
  "................",
  "................",
  "................"],
 'library': [  # 펼친 책 + 룬 눈
  "................",
  "................",
  "......xxxx......",
  ".....x.AA.x.....",
  "....x.AaaA.x....",
  ".....x.AA.x.....",
  "......xxxx......",
  "................",
  "..AAAAA..AAAAA..",
  ".AaaaaAAAAaaaaA.",
  ".AAAAAAAAAAAAAA.",
  ".AaaaaAAAAaaaaA.",
  ".AAAAAAAAAAAAAA.",
  ".AaaaAAAAAAaaaA.",
  ".AAAAAAAAAAAAAA.",
  "..AAAAAAAAAAAA..",
  ".......AA.......",
  "................",
  "..x..........x..",
  "................",
  "................",
  "................"],
 'alien': [  # 고리 행성 + 회로
  "................",
  "x.xxx.....xxx.x.",
  "x...x.....x...x.",
  "x...........x...",
  "................",
  "......AAAA......",
  ".....AAAAAA.....",
  "..xxAAaaAAAAxx..",
  ".x..AaaAAAAA..x.",
  ".x..AAAAAAAA..x.",
  "..xxAAAAAAAAxx..",
  ".....AAAAAA.....",
  "......AAAA......",
  "................",
  "x...........x...",
  "x...x.....x...x.",
  "x.xxx.....xxx.x.",
  "................",
  "................",
  "................",
  "................",
  "................"],
}
ORDER = ['casino', 'auction', 'table', 'storm', 'steam', 'library', 'alien']  # Gacha.Banner 순서
PALS = {  # 바탕, 바탕 무늬, 무늬 밝은, 무늬 어두운, 테두리, 테두리 밝은, 테두리 어두운
 'casino':  ((122, 20, 30), (150, 40, 48), (255, 236, 200), (210, 190, 160), (232, 186, 49), (255, 236, 140), (139, 100, 20)),
 'auction': ((28, 70, 52), (44, 96, 70), (242, 210, 100), (190, 150, 50), (232, 186, 49), (255, 236, 140), (139, 100, 20)),
 'storm':   ((24, 28, 52), (60, 72, 120), (190, 230, 255), (110, 170, 230), (150, 170, 200), (226, 236, 250), (70, 80, 110)),
 'steam':   ((60, 36, 20), (96, 62, 34), (230, 180, 90), (170, 110, 50), (190, 130, 60), (240, 200, 120), (110, 70, 30)),
 'library': ((70, 40, 28), (96, 62, 40), (245, 232, 200), (200, 180, 140), (110, 70, 190), (190, 160, 250), (60, 36, 110)),
 'alien':   ((12, 16, 26), (40, 140, 170), (150, 245, 255), (60, 190, 220), (120, 140, 160), (220, 240, 250), (50, 60, 80)),
}
# 마스터: 붉은 비단 바탕 + 금실 무늬·금테 (적뢰의 성만 무늬가 붉은 번개)
MPAL = lambda k: ((92, 14, 26), (126, 30, 42),
                  (255, 120, 120) if k == 'storm' else (255, 226, 130),
                  (200, 50, 60) if k == 'storm' else (190, 140, 46),
                  (226, 176, 66), (255, 232, 150), (120, 70, 20))

G = Image.open(f'{ROOT}/core/src/main/assets/interfaces/gacha.png').convert('RGBA')
ORIG_BACK = G.crop((160, 0, 182, 30))
def back(kind, pal):
    bg, bgm, A, a, fr, frl, frd = pal
    im = Image.new('RGBA', (22, 30), (0, 0, 0, 0)); p = im.load()
    for y in range(30):
        for x in range(22):
            edge = x in (0, 21) or y in (0, 29)
            edge2 = x in (1, 20) or y in (1, 28)
            if edge: p[x, y] = frd + (255,)
            elif edge2: p[x, y] = (frl if (x == 1 or y == 1) else fr) + (255,)
            elif x in (2, 19) or y in (2, 27): p[x, y] = fr + (255,)
            else: p[x, y] = bg + (255,)
    # 안쪽 가는 테
    for x in range(4, 18): p[x, 4] = fr + (255,); p[x, 25] = fr + (255,)
    for y in range(4, 26): p[4, y] = fr + (255,); p[17, y] = fr + (255,)
    # 무늬 (안쪽 칸 x 3~18, y 4~25)
    m = MOTIF[kind]
    for j, row in enumerate(m):
        for i, ch in enumerate(row):
            X, Y = 3 + i, 4 + j
            if not (5 <= X <= 16 and 5 <= Y <= 24): 
                if ch == '.': continue
                if not (3 <= X <= 18 and 3 <= Y <= 26): continue
            if ch == 'A': p[X, Y] = A + (255,)
            elif ch == 'a': p[X, Y] = a + (255,)
            elif ch == 'x' and 5 <= X <= 16 and 5 <= Y <= 24: p[X, Y] = bgm + (255,)
    # 모서리 점
    for (X, Y) in ((3, 3), (18, 3), (3, 26), (18, 26)): p[X, Y] = frl + (255,)
    return im
def master_table():
    # 원래 뒷면을 붉은 비단·금으로
    im = ORIG_BACK.copy(); p = im.load()
    for y in range(30):
        for x in range(22):
            r, g, b, al = p[x, y]
            if al == 0: continue
            if b > r + 20:  # 남색 바탕 → 붉은 비단
                p[x, y] = (int(b * 0.75) + 30, int(g * 0.3), int(g * 0.4) + 10, al)
    return im
backs = []
for k in ORDER:
    backs.append(ORIG_BACK.copy() if MOTIF[k] is None else back(k, PALS[k]))
for k in ORDER:
    backs.append(master_table() if MOTIF[k] is None else back(k, MPAL(k)))
for i, b in enumerate(backs):
    x, y = 160 + (i % 4) * 22, 230 + (i // 4) * 30
    G.paste(Image.new('RGBA', (22, 30), (0, 0, 0, 0)), (x, y)); G.alpha_composite(b, (x, y))
G.save(f'{ROOT}/core/src/main/assets/interfaces/gacha.png')

# 미리보기
prev = Image.new('RGBA', (14 * 24 + 4, 34 + 70), (40, 36, 44, 255))
for i, b in enumerate(backs): prev.alpha_composite(b, (2 + i * 24, 2))
win_demo = Image.new('RGBA', (100, 60))
# 창 미리보기: 틀 + 비단 깔기
from PIL import ImageOps
def ninepatch(src, w, h, m):
    out = Image.new('RGBA', (w, h)); sw, sh = src.size
    for (sx0, sx1, dx0, dx1) in ((0, m, 0, m), (m, sw - m, m, w - m), (sw - m, sw, w - m, w)):
        for (sy0, sy1, dy0, dy1) in ((0, m, 0, m), (m, sh - m, m, h - m), (sh - m, sh, h - m, h)):
            out.paste(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out
w = ninepatch(win, 100, 60, 6)
for y in range(6, 54):
    for x in range(6, 94):
        w.putpixel((x, y), silk.getpixel(((x - 6) % 32, (y - 6) % 32)))
w.alpha_composite(c, (6, 6)); w.alpha_composite(c.transpose(Image.ROTATE_180), (94 - 16, 54 - 16))
prev.alpha_composite(w, (2, 38))
prev.resize((prev.width * 4, prev.height * 4), Image.NEAREST).save('/tmp/mu/preview.png')
print('ok')
