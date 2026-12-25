# 마도사(어나더 마법사) 게임 안 도트 (12-25, 지금 쓰는 것) — 사용자 요청: '원작 픽던 사양으로, 백발의 여성으로'
#  원작 sprites/mage.png(12x15칸 21장 x 갑옷 7단계)의 몸·팔·다리·동작은 그대로 두고 1배 굵기로만 고침:
#   머리(어깨 뒤로 내려오는 긴 백발·옆으로 넘긴 앞머리·금빛 머리핀, 수염 없음), 옷 빛깔(감청 로브와 상아·금 테)
#   갑옷을 벗은 줄의 몸은 원작 사냥꾼(가슴 띠)의 것을 씀
# 실행: python3 magus_px.py [확인.png] [write]   (knight_px.py와 같은 방식)
import os, sys
from PIL import Image
from knight_px import D, HERE, lerp, preview, mir, SCROLL

HC = dict(a=(133, 89, 56), b=(220, 180, 151), c=(184, 151, 120), f=(243, 243, 244), g=(206, 209, 210), h=(166, 171, 173), i=(232, 232, 233),
          l=(109, 116, 119), m=(190, 127, 89), p=(0, 0, 0), r=(255, 218, 191), z=(167, 172, 174), B=(255, 186, 143), G=(250, 200, 84), H=(200, 132, 44))
OLD = {'A': ['......iiih..', '....hiffffh.', '...lgfbgffgh', '...lcbrrgggh', '...accpccpcl', '..accbcbbcm.', '...acbbbbbm.', '...accbiih..'],
       'B': ['....iiihl...', '...ifffggl..', '..hrggffgl..', '..Brrrgfgl..', '..apccpgza..', '..mcbbcbcca.', '..mbbbbbca..', '...hiibcca..'],
       'C': ['......ii....', '....iiffih..', '...hgfffffh.', '...lgbggggh.', '...abbbzzgl.', '..accpccpl..', '...abcbbcm..', '...acbhhla..'],
       'D': ['......iih...', '....hifffh..', '...lgbgffgh.', '...lbrrgggl.', '...acpccpl..', '..acbcbbcm..', '...ab.......', '...ac.......']}
# 새 머리: 아홉째 줄은 어깨 위로 내려온 머리카락 (몸 위에 그림), 끝은 바깥으로 살짝 말림
A = ['.....iiih...',
     '...hiffffh..',
     '..hiffgffgh.',
     '..hffGgrrgh.',
     '..gfggpccph.',
     '..gfgcbcbbm.',
     '..hfgcbbbbm.',
     '.hgfg.cbbm..',
     '..hgl.......']
C = ['.....iiih...',
     '...hiffffh..',
     '..hiffffffh.',
     '..hffgffgfh.',
     '..gfgrrrrgh.',
     '..gfgpbbpgh.',
     '..hfgbbbbgl.',
     '..hgl.bbm.h.',
     '..lh......l.']
DD = ['.....iiih...',
      '...hiffffh..',
      '..hifffffgh.',
      '..hffgrrrgh.',
      '..gfgpbbpgh.',
      '..gfgcbbbm..',
      '..hfg.......',
      '..hgl.......',
      '..lh........']
NEW = {'A': A, 'B': mir(A), 'C': C, 'D': DD}
POSE = {1: ('B', 0, 0), 4: ('A', 0, 1), 7: ('A', 0, 1), 13: ('A', -1, 0), 15: ('A', 1, 0), 16: ('C', 0, 0), 17: ('C', 0, 0), 19: ('C', 0, 0), 20: ('D', 0, 0)}
FRAMES = list(range(8)) + list(range(13, 21))
KEEP = {14: [(2, 5), (3, 5), (2, 6), (3, 6), (2, 7), (3, 7), (4, 7), (2, 8), (3, 8)]}

NAVY = [(14, 18, 46), (30, 44, 98), (50, 76, 150), (98, 134, 206)]
DEEP = [(8, 10, 30), (22, 28, 72), (42, 54, 124), (76, 96, 184)]
IVORY = [(112, 98, 84), (180, 164, 138), (228, 216, 188), (252, 247, 230)]
GOLD = [(122, 72, 22), (196, 126, 38), (244, 182, 72), (255, 228, 150)]
STEEL = [(26, 34, 52), (72, 88, 112), (136, 156, 180), (214, 226, 240)]
SKIN = {HC[k] for k in 'abcmrB'}
def body(c, r):
    if c in SCROLL or c in SKIN: return c
    R, G, B = c; mx, mn = max(c), min(c); v = mx / 255.; s = (mx - mn) / float(max(1, mx)); blue = B > R + 25 and s > .2; purple = B > G + 24 and R > G + 8; red = R > G + 60 and R > B + 60
    if r == 1: return lerp(IVORY, .30 + v * .75) if blue else lerp(NAVY, (v - .36) / .62)
    if r == 3: return lerp(NAVY, v * .9) if purple else c
    if r == 4: return (30, 24, 40) if c == (52, 28, 12) else lerp(NAVY, .02 + (v - .4) * .95) if red else lerp(IVORY, .02 + v * 1.0)
    if r == 5: return lerp(NAVY, .25 + v * .75) if purple else lerp(STEEL, (v - .16) / .76)
    if r == 6:
        if B > 200 and R < 90: return (126, 226, 255)                         # 가슴의 보석
        if G > .42 * R and R > 100: return lerp(GOLD, (v - .3) / .6)
        return lerp(DEEP, (v - .05) / .72)
    return c

def build(new=NEW):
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
                    if ch != '.' and g.get((x + dx, y + dy)) == HC[ch]: del g[x + dx, y + dy]
            if r == 6: g = {q: c for q, c in g.items() if not (q[1] < 7 + dy and c == (110, 33, 19))}      # 원작 로브의 세운 깃은 긴 머리에 가려 외톨이 칸이 되므로 뺌
            if r == 0:                                                          # 벗은 몸은 사냥꾼의 가슴 띠를 두른 몸으로
                h = hun.crop((f * 12, 0, f * 12 + 12, 15))
                for y in range(8 + dy, 15):
                    for x in range(12):
                        c = h.getpixel((x, y))
                        if c[3]: g[x, y] = c[:3]
                        else: g.pop((x, y), None)
            o = {p: body(c, r) for p, c in g.items()}
            if r in (1, 4):                                                     # 로브 자락: 두 다리 사이를 짙은 빛깔로 메움
                for y in (12, 13):
                    xs = [x for x in range(12) if (x, y) in g and g[x, y] not in SKIN]
                    if len(xs) > 1:
                        for x in range(min(xs), max(xs) + 1):
                            if (x, y) not in g: o[x, y] = NAVY[0]
            for y, row in enumerate(new[pose]):
                if y >= 8 and f == 14: continue                                 # 팔을 치켜든 장은 어깨 머리를 뺌
                for x, ch in enumerate(row):
                    if ch != '.' and 0 <= x + dx < 12 and y + dy < 15 and not (f == 14 and x < 2): o[x + dx, y + dy] = HC[ch]
            for p in KEEP.get(f, []):
                if p in g: o[p] = body(g[p], r)
            cell = Image.new('RGBA', (12, 15))
            for (x, y), c in o.items(): cell.putpixel((x, y), c + (255,))
            out.paste(cell, (f * 12, r * 15))
    return out

if __name__ == '__main__':
    im = build()
    for a in sys.argv[1:]:
        if a.endswith('.png'): preview(im, a)
    if 'write' in sys.argv: im.save(os.path.join(D, 'magus.png')); print('write')
