# 기사단장(어나더 전사) 게임 안 도트 (12-25, 지금 쓰는 것) — 사용자 요청: '원본 전사를 수정해서 녹픽던 원작식으로'
#  원작 sprites/warrior.png(12x15칸 21장 x 갑옷 7단계)의 몸·팔·다리·동작은 그대로 두고 1배 굵기로만 고침:
#   머리(뒤로 넘긴 주황 머리·짧게 다듬은 수염), 흰 털깃과 금 브로치, 등 뒤 청록 망토, 갑옷 단계마다 빛깔
#  닮은 까닭: 사용자가 GPT로 뽑은 그림(knight_archmage_guide/knight_src.png). 그 그림은 이제 이 도트의 참고로만 남음(선택 화면은 splash_paint/paint.py)
# 실행: python3 knight_px.py [확인.png] [write]
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')

# ── 원작 머리에 쓰인 빛깔 (글자 = 원작 색)
HC = dict(a=(151, 49, 13), b=(220, 121, 55), c=(196, 112, 58), d=(184, 151, 120), e=(117, 43, 14), f=(220, 180, 151), g=(173, 105, 60),
          h=(190, 57, 12), i=(255, 218, 191), j=(190, 127, 89), k=(0, 0, 0), l=(133, 89, 56),
          F=(244, 246, 250), n=(204, 210, 224), q=(150, 158, 182), G=(255, 206, 92), H=(206, 134, 40))
# 원작 머리 (지울 자리) / 새 머리
OLD = {'A': ['......hhha..', '...aahbbbba.', '..egcbbbbbca', '...ecfiiiija', '..egddkddkl.', '..lgdfdffdj.', '...egfaaaaj.', '...egecccca.'],
       'B': ['...ahhh.....', '..abbbbhaa..', '.acbbbbbcge.', '.ajiiiifce..', '..lkddkddge.', '..jdffdfdgl.', '..jaaaafge..', '..accccege..'],
       'C': ['....a.hha...', '...abhbbba..', '...acbbbbca.', '..egcccccca.', '..egcfffffca', '..lgdkddkda.', '...edeaaede.', '...eeccccee.'],
       'D': ['....a.hha...', '...abhbbbaa.', '..eccbbbbcca', '...ediiiifca', '..egdkddkda.', '..lgfdffdfa.', '...ed.......', '...ee.......']}
A = ['......hhh...',
     '....hhbbbh..',
     '..ahbbbcbbh.',
     '..hbbceiiij.',
     '..ahedkddkl.',
     '...aecfffdj.',
     '....ecaaaaj.',
     '.....eccca..']
mir = lambda rows: [''.join(r[12 - x] if 0 <= 12 - x < 12 else '.' for x in range(12)) for r in rows]
NEW = {'A': A, 'B': mir(A),
       'C': ['.....hhh....', '...hhbbbbh..', '..ahbbcbbbh.', '..aacbbbbca.', '...aeffffea.', '...aekddkdj.', '....eaaaaaj.', '.....eccca..'],
       'D': ['.....hhh....', '...hhbbbbh..', '..ahbbcbbbh.', '...aciiiija.', '...aekddkdj.', '....efffffj.', '....e.......', '............']}
FUR = {'A': ('..nFF....nq.', '.nFFFq.GqFn.'), 'B': ('..qn...FFFn.', '.nFFFq.GqFn.'), 'C': ('..nFF....Fq.', '.nFFFq.GqFn.'), 'D': ('..nFF.......', '.nFFq....Fn.')}

# ── 장마다 (머리 모양, 옮김 x, y, 망토 모양)
#  망토: 왼쪽 끝 칸부터의 글자 (t 밝음 · u 바탕 · v 그늘 · . 빈칸) — 몸 뒤에 깔리므로 몸에 가리는 칸은 보이지 않음
STAND = {10: 'u', 11: 'utv', 12: 'utvvvvv', 13: 'tuvvvvv'}
CAPES = {0: STAND, 1: {10: '.u', 11: '.tv', 12: 'utvvvvv', 13: 'utvvvvv'},
         2: {9: 'u', 10: 'utv', 11: 'utv', 12: 'tuvv', 13: 'u'}, 3: {9: 'ut', 10: 'utv', 11: 'tuv', 12: 'uu'},
         4: {10: 'utv', 11: 'utv', 12: 'tuvv', 13: 'uv'}, 5: {9: 'ut', 10: 'utv', 11: 'tuv', 12: 'tuvv', 13: 'u'},
         6: {9: 'ut', 10: 'tuv', 11: 'tuv', 12: 'uv'}, 7: {10: 'utv', 11: 'tuv', 12: 'tuvv', 13: 'u'},
         13: {11: '.uv', 12: 'utvvvvv', 13: 'tuvvvvv'}, 14: {9: '..v', 10: '.tv', 11: '.tv', 12: 'utvvvvv', 13: 'tuvvvvv'},
         15: {9: '..uv', 10: '.uvv', 11: '.tvv', 12: 'utvvvvv', 13: 'tuvvvvv'}, 16: STAND, 17: STAND,
         18: {9: 'ut', 10: 'tuv', 11: 'tuv', 12: 'uuv'}, 19: STAND, 20: STAND}
POSE = {1: ('B', 0, 0), 4: ('A', 0, 1), 7: ('A', 0, 1), 13: ('A', -1, 0), 15: ('A', 1, 0), 16: ('C', 0, 0), 17: ('C', 0, 0), 19: ('C', 0, 0), 20: ('D', 0, 0)}
KEEP = {14: [(2, 5), (3, 5), (2, 6), (3, 6), (2, 7), (3, 7), (2, 8)]}
CAPE = dict(v=(24, 64, 80), u=(38, 98, 112), t=(58, 140, 150))

# ── 갑옷 단계마다 빛깔 (어두운 쪽 → 밝은 쪽)
STEEL = [(24, 24, 38), (48, 50, 72), (84, 88, 114), (128, 134, 158), (198, 204, 220)]
PLATE = [(20, 20, 32), (44, 46, 68), (84, 90, 122), (150, 158, 188), (224, 230, 242)]
GAMB = [(28, 30, 44), (56, 60, 82), (92, 98, 124), (134, 140, 164)]
GOLD = [(122, 72, 22), (196, 126, 38), (244, 182, 72), (255, 228, 150)]
TEAL = [(14, 44, 56), (26, 78, 92), (44, 116, 128), (92, 168, 174)]
BRONZE = [(62, 44, 30), (120, 86, 48), (180, 138, 78), (232, 204, 142)]
NAVY = [(22, 24, 42), (42, 48, 74), (76, 84, 114), (128, 136, 164)]
def lerp(ramp, t):
    t = max(0, min(.999, t)) * (len(ramp) - 1); i = int(t); f = t - i
    return tuple(int(round(a + (b - a) * f)) for a, b in zip(ramp[i], ramp[i + 1]))
SKIN = {HC[k] for k in 'dfijl'} | {(255, 186, 143), HC['g'], HC['c']}
SCROLL = {(152, 139, 99), (197, 188, 159)}
def body(c, r):
    if c in SCROLL or c in SKIN: return c
    R, Gg, B = c; mx, mn = max(c), min(c); v = mx / 255; s = (mx - mn) / max(1, mx); blue = B > R + 25 and s > .2; purple = B > Gg + 24 and R > Gg + 8
    red = R > Gg + 60 and R > B + 60
    if r == 1: return lerp(TEAL, .15 + v * .9) if blue and v < .7 else lerp(GAMB, (v - .36) / .62)
    if r == 3: return lerp(NAVY, v * 1.05) if purple else c
    if r == 4: return (52, 28, 12) if c == (52, 28, 12) else lerp(TEAL, .05 + (v - .4) * .95) if red else lerp(BRONZE, .08 + v * .98)
    if r == 5: return lerp(PLATE, .24 + v * .55) if purple else lerp(PLATE, (v - .16) / .80)
    if r == 6: return lerp(GOLD, (sum(c) / 765 - .30) / .52) if R > B + 40 else lerp(STEEL, v * .98)
    return c

def build():
    src = Image.open(os.path.join(D, 'warrior.png')).convert('RGBA'); out = src.copy()
    for r in range(7):
        for f, cape in CAPES.items():
            pose, dx, dy = POSE.get(f, ('A', 0, 0))
            fr = src.crop((f * 12, r * 15, f * 12 + 12, r * 15 + 15)); g = {}
            for y in range(15):
                for x in range(12):
                    c = fr.getpixel((x, y))
                    if c[3]: g[x, y] = c[:3]
            for y, row in enumerate(OLD[pose]):                       # 원작 머리 지우기
                for x, ch in enumerate(row):
                    if ch != '.' and g.get((x + dx, y + dy)) == HC[ch]: del g[x + dx, y + dy]
            o = {}
            if r:                                                       # 망토는 몸 뒤에
                for y, row in cape.items():
                    for x, ch in enumerate(row):
                        if ch != '.': o[x, y] = CAPE[ch]
            for p, c in g.items(): o[p] = body(c, r)
            def put(row, y, x0=0):
                for x, ch in enumerate(row):
                    if ch != '.' and x >= x0 and 0 <= x + dx < 12 and 0 <= y + dy < 15: o[x + dx, y + dy] = HC[ch]
            for y, row in enumerate(NEW[pose]): put(row, y)
            if r: x0 = 3 if f == 14 else 0; put(FUR[pose][0], 7, x0); put(FUR[pose][1], 8, x0)       # 14 = 팔을 치켜든 장
            for p in KEEP.get(f, []):
                if p in g: o[p] = body(g[p], r)
            cell = Image.new('RGBA', (12, 15))
            for (x, y), c in o.items(): cell.putpixel((x, y), c + (255,))
            out.paste(cell, (f * 12, r * 15))
    return out

def preview(im, path, sc=9, frs=(0, 1, 2, 3, 4, 5, 6, 7, 13, 14, 15, 16, 17, 18, 20), bg=(74, 78, 72, 255)):
    o = Image.new('RGBA', (len(frs) * (12 * sc + 8), 7 * (15 * sc + 8)), bg)
    for r in range(7):
        for k, f in enumerate(frs): o.alpha_composite(im.crop((f * 12, r * 15, f * 12 + 12, r * 15 + 15)).resize((12 * sc, 15 * sc), 0), (k * (12 * sc + 8), r * (15 * sc + 8)))
    o.save(path)

if __name__ == '__main__':
    im = build()
    for a in sys.argv[1:]:
        if a.endswith('.png'): preview(im, a)
    if 'write' in sys.argv: im.save(os.path.join(D, 'knight_commander.png')); print('write')
