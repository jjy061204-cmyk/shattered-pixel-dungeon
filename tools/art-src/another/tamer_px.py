# 테이머 게임 안 도트 (12-29, 지금 쓰는 것) — 사용자 요청: '선택 이미지를 기반으로 녹픽던 영웅식으로 다시'
#  원작 sprites/huntress.png(12x15칸 21장 x 갑옷 7단계)의 몸·팔·다리·동작은 그대로, 1배 굵기로만 고침 (magus_px.py와 같은 방식):
#   머리(주황 단발·고글 얹은 베이지 탐험모), 등 뒤 배낭과 말아 놓은 담요·푸른 등불, 갑옷 단계마다 탐험가 코트 빛깔
# 실행: python3 tamer_px.py [확인.png] [write]  → sprites/tamer_px.png
import os, sys
from PIL import Image
from knight_px import D, lerp, preview, mir, SCROLL
from magus_px import HC as MH, OLD, POSE, FRAMES, KEEP, SKIN

HC = dict(MH)
HC.update(o=(196, 74, 28), O=(240, 122, 50), q=(255, 168, 92),                     # 주황 머리: 그늘·바탕·빛
          C=(226, 200, 154), D=(190, 156, 110), E=(134, 100, 68), k=(70, 46, 36),  # 모자: 빛·바탕·그늘·띠
          Y=(248, 196, 84), w=(150, 214, 232), W=(246, 230, 196))                                      # 고글 테·알
A = ['....DCCD....',
     '..DDCCWCCD..',
     '.DDCCCWWCCD.',
     '.EkYwYYwYkE.',
     '.oOqOOrOODEE',
     '.oOOopccpo..',
     '.oOOocbcbbm.',
     '..oOobbbbbm.',
     '...oo.cbbm..']
C = ['....DCCD....',
     '..DCCWWCCD..',
     '.DDCCWWCCDD.',
     '.EkYwYYwYkE.',
     '.EDDCCCCDDE.',
     '.oOqOrrOqOo.',
     '.oOopbbpoOo.',
     '..oObbbboO..',
     '...o.bbmo...']
DD = ['....DCCD....',
      '..DCCWWCCD..',
      '.DDCCWWCCDD.',
      '.EkYwYYwYkE.',
      '.EDDCCCCDDE.',
      '.oOqOrrOqOo.',
      '.oOopbbpoOo.',
      '..oO........',
      '...o........']
NEW = {'A': A, 'B': mir(A), 'C': C, 'D': DD}

# 등에 멘 배낭: 몸 뒤에 깔려 팔과 몸에 가리지 않은 칸만 보임 (e·f 담요, u·v·x 가죽, Y 죔쇠, L 등불)
PC = dict(e=(214, 190, 146), f=(160, 126, 84), u=(140, 88, 50), v=(98, 58, 36), x=(62, 36, 26), Y=(248, 196, 84), L=(110, 214, 255), l=(54, 120, 190))
STAND = {7: 'ef.', 8: 'uuu', 9: 'uvv', 10: 'uYv', 11: 'Yvx', 12: 'L..'}
UP = {8: 'ef.', 9: 'uuu', 10: 'uYv', 11: 'uvv', 12: 'Yxx', 13: 'L..'}
PACK = {1: {7: '.fe', 8: 'uuu', 9: 'vvu', 10: 'vYu', 11: 'xvY', 12: '..L'}, 4: UP, 7: UP, 14: {8: 'ef.', 9: 'uuv', 10: 'uYv', 11: 'Yvx', 12: 'L..'}, 15: {7: '.ef', 8: '.uu', 9: 'uuv', 10: 'uYv', 11: 'Yvx', 12: 'L..'}}

COAT = [(84, 60, 44), (146, 110, 74), (204, 170, 120), (238, 216, 174)]
SHIRT = [(150, 146, 156), (206, 204, 210), (250, 248, 244)]
SKIRT = [(46, 30, 28), (82, 54, 42), (118, 80, 58)]
BOOT = [(58, 34, 24), (112, 66, 38), (160, 100, 56)]
TIE = (206, 46, 46)
LEATH = [(52, 30, 20), (104, 64, 36), (160, 108, 62), (212, 164, 104)]
GOLD = [(122, 72, 22), (196, 126, 38), (244, 182, 72), (255, 228, 150)]
STEEL = [(40, 40, 48), (92, 92, 100), (156, 154, 156), (228, 224, 214)]
WINE = [(48, 14, 22), (106, 26, 34), (164, 44, 44), (214, 86, 66)]
OLIVE = [(34, 38, 24), (70, 78, 44), (116, 126, 70), (172, 176, 108)]

def body(c, r, x, y):                                                    # x, y는 자세의 옮김을 뺀 자리
    if c in SCROLL: return c
    R, G, B = c; mx, mn = max(c), min(c); v = mx / 255.; s = (mx - mn) / float(max(1, mx))
    blue = B > R + 25 and s > .2; purple = B > G + 24 and R > G + 8; red = R > G + 60 and R > B + 60
    if y >= 14 and c not in SKIN_TOP: return lerp(BOOT, .15 + v * .8)
    if c in SKIN: return c
    if r == 1:
        if y <= 10 and 5 <= x <= 8: return TIE if x == 7 and y in (9, 10) else lerp(SHIRT, .1 + v * .85)
        if y >= 11 and 5 <= x <= 8: return lerp(SKIRT, (v - .3) / .7)
        return lerp(COAT, (.30 + v * .5) if blue else (v - .18) / .80)
    if r == 2: return lerp(GOLD, .8) if R > 220 and G > 170 and B < 90 else lerp(LEATH, .05 + v * .9)
    if r == 3: return lerp(SKIRT, .1 + v) if purple else lerp(STEEL, (v - .1) / .85)
    if r == 4: return lerp(SKIRT, .5) if c == (52, 28, 12) else lerp(WINE, (v - .3) / .7) if red else lerp(OLIVE, .1 + v * .95)
    if r == 5: return lerp(LEATH, .15 + v * .75) if purple else lerp(STEEL, (v - .10) / .84)
    if r == 6:
        if B > 200 and R < 90: return (110, 214, 255)
        if G > .42 * R and R > 100: return lerp(GOLD, (v - .3) / .6)
        return lerp(COAT, (v - .05) / .70) if not (y <= 10 and 5 <= x <= 8) else lerp(WINE, .25 + v * .7)
    return c
SKIN_TOP = {(220, 180, 151), (255, 218, 191), (184, 151, 120), (255, 186, 143)}

def build():
    src = Image.open(os.path.join(D, 'mage.png')).convert('RGBA'); hun = Image.open(os.path.join(D, 'huntress.png')).convert('RGBA'); out = src.copy()
    for r in range(7):
        for f in FRAMES:
            pose, dx, dy = POSE.get(f, ('A', 0, 0)); s = src.crop((f * 12, r * 15, f * 12 + 12, r * 15 + 15)); g = {}
            for y in range(15):
                for x in range(12):
                    c = s.getpixel((x, y))
                    if c[3]: g[x, y] = c[:3]
            for y, row in enumerate(OLD[pose]):
                for x, ch in enumerate(row):
                    if ch != '.' and g.get((x + dx, y + dy)) == MH[ch]: del g[x + dx, y + dy]
            if r == 6: g = {q: c for q, c in g.items() if not (q[1] < 7 + dy and c == (110, 33, 19))}
            if r == 0:
                h = hun.crop((f * 12, 0, f * 12 + 12, 15))
                for y in range(8 + dy, 15):
                    for x in range(12):
                        c = h.getpixel((x, y))
                        if c[3]: g[x, y] = c[:3]
                        else: g.pop((x, y), None)
            mirror = pose == 'B'; o = {}
            if r:                                                               # 배낭은 몸 뒤에
                for y, row in PACK.get(f, STAND).items():
                    x0 = 12 - len(row) if mirror else 0
                    for x, ch in enumerate(row):
                        if ch != '.': o[x0 + x, y] = PC[ch]
            for (x, y), c in g.items(): o[x, y] = c if r == 0 else body(c, r, (11 - x if mirror else x) - dx, y)
            if r in (1, 6):                                                     # 코트 자락: 바깥쪽 다리 곁으로 한 칸 늘어짐
                for y in (12, 13):
                    xs = [x for x in range(12) if (x, y) in g and g[x, y] not in SKIN]
                    if len(xs) > 1:
                        for x in (min(xs), max(xs)): o[x, y] = lerp(COAT, .45 if y == 12 else .28)
            for y, row in enumerate(NEW[pose]):
                if y >= 8 and f == 14: continue
                for x, ch in enumerate(row):
                    if ch != '.' and 0 <= x + dx < 12 and y + dy < 15: o[x + dx, y + dy] = HC[ch]
            for p in KEEP.get(f, []):
                if p in g and p[0] <= 3: o[p] = g[p] if r == 0 else body(g[p], r, p[0], p[1])
            cell = Image.new('RGBA', (12, 15))
            for (x, y), c in o.items(): cell.putpixel((x, y), c + (255,))
            out.paste(cell, (f * 12, r * 15))
    return out

if __name__ == '__main__':
    im = build()
    for a in sys.argv[1:]:
        if a.endswith('.png'): preview(im, a)
    if 'write' in sys.argv: im.save(os.path.join(D, 'tamer_px.png')); print('write')
