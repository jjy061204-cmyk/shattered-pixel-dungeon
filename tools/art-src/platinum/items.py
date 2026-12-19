# 도박사 전용 상점(플래티넘 칩) 물건 그림 · 슬롯머신 릴 그림 · 하이 롤러 아이콘 (12-19)
#  - sprites/items.png 51~52줄(ItemSpriteSheet.MOD_PLAT): 영약 4 · 아르카나 카드 · 미니 앙크 · 부착물 7 · 부적 5 · 플래티넘 칩
#  - interfaces/slots.png: 릴 띠(왼쪽 16x240, WndSlots.STRIP 차례 + 처음 셋을 한 번 더)와 그림 하나씩(오른쪽 16x16 x6, Symbol 차례)
#  - hero_icons 102(하이 롤러 전직: 슬롯머신) · 114(슬롯 버튼), talent_icons 400~402(황금 손·현상금·캐시백)
# 실행: python3 items.py [write]
import sys
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/platinum/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

BASE = {
    'k': '#1a1214', 'W': '#ffffff', 'w': '#d8dce8', 'S': '#e8ecf4', 's': '#9aa0b4', 'G': '#ffd84a', 'g': '#c8901e',
    'Y': '#ffd84a', 'y': '#a8701a', 'R': '#e03040', 'r': '#8a1420', 'B': '#4a8af0', 'b': '#1c4aa0', 'P': '#f0e4c4',
    'p': '#c8b48c', 'V': '#7a48c0', 'v': '#4a2280', 'C': '#9af0ff', 'c': '#3aa0c8', 'N': '#6ad84a', 'n': '#2a8a2a',
    'O': '#ff9a3c', 'o': '#c0601c', 'E': '#909098', 'e': '#585862', 'I': '#f4ecd8', 'i': '#c8b898', 'F': '#ff6a3a',
}

def draw(rows, pal=None, extra=None):
    p = dict(BASE)
    if pal: p.update(pal)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); px = im.load()
    assert len(rows) <= 16, rows
    for j, r in enumerate(rows):
        assert len(r) <= 16, r
        for i, ch in enumerate(r):
            if ch != '.': px[i, j] = hexc(p[ch])
    return im

TONIC = [
 "......kkkk......",
 ".....kSSSSk.....",
 ".....kssssk.....",
 "......kWWk......",
 ".....kWLLWk.....",
 "....kWLLLLWk....",
 "...kWLLLLLLWk...",
 "...kLLLLLLLLk...",
 "...kWLLLLLDLk...",
 "...kLLLGLLDLk...",
 "...kLLGLGLDLk...",
 "...kLLLGLDDLk...",
 "....kLLLDDDk....",
 ".....kDDDDk.....",
 "......kkkk......",
]
def tonic(light, dark):
    return draw(TONIC, {'L': light, 'D': dark, 'G': '#ffffff'})

ARCANA = draw([
 "...kkkkkkkkkk...",
 "...kGGGGGGGGk...",
 "...kGVVVVVVGk...",
 "...kGVVVVVVGk...",
 "...kGVVSSVVGk...",
 "...kGVSvvSVGk...",
 "...kGSvCCvSGk...",
 "...kGVSvvSVGk...",
 "...kGVVSSVVGk...",
 "...kGVVVVVVGk...",
 "...kGVGVVGVGk...",
 "...kGVVVVVVGk...",
 "...kGGGGGGGGk...",
 "...kkkkkkkkkk...",
], {'G': '#e8c050', 'V': '#5a2a90', 'v': '#2a1450'})

MINI_ANKH = draw([
 "................",
 "......kkkk......",
 ".....kYYYYk.....",
 "....kYkkkkYk....",
 "....kYk..kYk....",
 ".....kYkkYk.....",
 "...kkkkYYkkkk...",
 "...kYYYYYYYYk...",
 "...kyyyYYyyyk...",
 "...kkkkYYkkkk...",
 "......kYYk......",
 "......kYyk......",
 "......kYyk......",
 "......kyyk......",
 "......kkkk......",
])

def loop_top(rows):
    # 위에 작은 고리(부착물 표시)
    return [
     "......kkk.......",
     ".....kS.Sk......",
     "......kSk.......",
    ] + rows

WHETSTONE = draw(loop_top([
 ".....kkkk.......",
 "....kEEEEk......",
 "...kEwEEEEk.....",
 "...kEEwEEEEk....",
 "...kEEEEEEEk....",
 "....kEEEEEEek...",
 "....keEEEEeek...",
 ".....keeeeeek...",
 "......kkkkkk....",
]))
FEATHER = draw(loop_top([
 "......kWk.......",
 ".....kWWWk......",
 ".....kWwWk......",
 "....kWWwWWk.....",
 "....kWWwWWk.....",
 "....kWGwGWk.....",
 ".....kGwGk......",
 "......kwk.......",
 "......kgk.......",
 ".......k........",
]))
RIBBON = draw(loop_top([
 "................",
 ".kkk.......kkk..",
 "kRRRk.kkk.kRRRk.",
 "kRrRRkRRRkRRrRk.",
 "kRRrRkRrRkRrRRk.",
 ".kRRRkRRRkRRRk..",
 "..kkRkkkkkRkk...",
 "...kRk...kRk....",
 "...krk...krk....",
 "...kk.....kk....",
]))
CHIP = draw(loop_top([
 "....kkkkkkk.....",
 "...kSBSSSBSk....",
 "..kSSkkkkkSSk...",
 "..kBkCCCCCkBk...",
 "..kSkCWCCCkSk...",
 "..kSkCCCCckSk...",
 "..kBkCCCcckBk...",
 "..kSSkkkkkSSk...",
 "...kSBSSSBSk....",
 "....kkkkkkk.....",
]))
BELL = draw(loop_top([
 "......kkk.......",
 ".....kCCCk......",
 "....kCWCCCk.....",
 "....kCWCCCk.....",
 "...kCWCCCCCk....",
 "...kCCCCCCck....",
 "..kCCCCCCCcck...",
 "..kkkkkkkkkkk...",
 "......kck.......",
 ".......k........",
]))
KNOT = draw(loop_top([
 "................",
 "...kkk...kkk....",
 "..kRRRk.kRRRk...",
 "..kRkRRkRRkRk...",
 "..kRRkRRRkRRk...",
 "...kRRkRkRRk....",
 "....kRRrRRk.....",
 "....kRrkrRk.....",
 "...kRrk.krRk....",
 "...kkk...kkk....",
]))
FANG = draw(loop_top([
 ".....kkkkk......",
 "....kIIIIIk.....",
 "....kIWIIik.....",
 "....kIWIIik.....",
 ".....kIIik......",
 ".....kIIik......",
 "......kIik......",
 "......kIk.......",
 ".......kk.......",
 "................",
]))

def talisman(sym, col, dark):
    base = [
     ".......k........",
     "......kRk.......",
     ".....kkkkkk.....",
     ".....kPPPPk.....",
     "....kPPPPPPk....",
     "....kPPPPPPk....",
     "....kPPPPPPk....",
     "....kPPPPPPk....",
     "....kPPPPPPk....",
     "....kPPPPPPk....",
     "....kPPPPPPk....",
     "....kPpPPpPk....",
     "....kPPPPPPk....",
     "....kkkkkkkk....",
    ]
    im = draw(base)
    px = im.load()
    for j, r in enumerate(sym):
        for i, ch in enumerate(r):
            if ch == 'X': px[5 + i, 4 + j] = hexc(col)
            elif ch == 'x': px[5 + i, 4 + j] = hexc(dark)
    return im

T_FIRE = talisman(["..X.", ".XX.", ".XXx", "XxXx", "XXxX", ".XX."], '#ff6a3a', '#c02a10')
T_POISON = talisman(["..X.", ".XX.", "XXXX", "XXXx", "XXxx", ".xx."], '#6ad84a', '#2a8a2a')
T_PARA = talisman(["X..X", ".XX.", "XxxX", "XxxX", ".XX.", "X..X"], '#e8c030', '#8a6a10')
T_FROST = talisman(["X..X", ".XX.", "XXXX", ".XX.", "X..X", "...."], '#8ad8ff', '#3a8ac8')
T_SHOCK = talisman(["..XX", ".XX.", "XXXX", "..XX", ".XX.", ".X.."], '#c8a0ff', '#7a48c0')

PLATINUM_CHIP = draw([
 "................",
 ".....kkkkkk.....",
 "...kkSWSSWSkk...",
 "..kSSkkkkkkSSk..",
 "..kWkCCCCCCkWk..",
 ".kSkCCWWCCCCkSk.",
 ".kSkCWCCCCCCkSk.",
 ".kWkCCCCCCCckWk.",
 ".kSkCCCCCCcckSk.",
 ".kSkCCCCCcccksk.",
 "..kWkCCcccckWk..",
 "..kSSkkkkkksSk..",
 "...kkSWSSWskk...",
 ".....kkkkkk.....",
], {'C': '#b8c8e0', 'c': '#7a88a8'})

ITEMS = [tonic('#ff9a3c', '#b85a18'), tonic('#ffd84a', '#b8861a'), tonic('#ff4a4a', '#9a1824'), tonic('#9af0ff', '#2a90c0'),
         ARCANA, MINI_ANKH, WHETSTONE, FEATHER, RIBBON, CHIP, BELL, KNOT, FANG,
         T_FIRE, T_POISON, T_PARA, T_FROST, T_SHOCK, PLATINUM_CHIP]

# ---- 슬롯 릴 그림 ----
SYMS = {
 'CHERRY': draw([
  "................",
  "..........kk....",
  ".........kNk....",
  "........kNnk....",
  ".......kNk.k....",
  "......kNk..kk...",
  ".....kNk....k...",
  "..kkkkk...kkkk..",
  ".kRRWRRk.kRRWRk.",
  ".kRWRRRkkRWRRRk.",
  ".kRRRRrk.kRRRrk.",
  ".kRRRrrk.kRRrrk.",
  "..krrrk...krrk..",
  "...kkk.....kk...",
  "................",
 ]),
 'BELL': draw([
  "................",
  ".......kk.......",
  "......kGGk......",
  ".....kGWGGk.....",
  "....kGWGGGGk....",
  "....kGWGGGGk....",
  "....kGGGGGgk....",
  "...kGGGGGGGgk...",
  "...kGGGGGGggk...",
  "..kGGGGGGGgggk..",
  "..kkkkkkkkkkkk..",
  "......kggk......",
  ".......kk.......",
  "................",
 ]),
 'BAR': draw([
  "................",
  "................",
  "................",
  ".kkkkkkkkkkkkkk.",
  ".kbbbbbbbbbbbbk.",
  ".kbWWbbWWbbWWbk.",
  ".kbWbWbWbWbWbWk.",
  ".kbWWbbWWWbWWbk.",
  ".kbWbWbWbWbWbWk.",
  ".kbWWbbWbWbWbWk.",
  ".kbbbbbbbbbbbbk.",
  ".kkkkkkkkkkkkkk.",
  "................",
 ], {'b': '#1a1a2a'}),
 'CLOVER': draw([
  "................",
  "....kkk..kkk....",
  "...kNNNkkNNNk...",
  "...kNWNNNNNNk...",
  "...kNNNNNNNnk...",
  "....kNNNNNnk....",
  "..kkkNNNNNkkk...",
  ".kNNNNNNNNNNNk..",
  ".kNWNNNknNNNnk..",
  ".kNNNNk.knNnnk..",
  "..kkkk..kkkkk...",
  "........kn......",
  ".........kn.....",
  "..........k.....",
  "................",
 ]),
 'SEVEN': draw([
  "................",
  "..kkkkkkkkkkk...",
  "..kRRRRRRRRRk...",
  "..kRWWWWWWRRk...",
  "..kkkkkkkRRRk...",
  "........kRRk....",
  ".......kRRk.....",
  "......kRRk......",
  "......kRRk......",
  ".....kRRk.......",
  ".....kRRk.......",
  ".....krrk.......",
  ".....kkkk.......",
  "................",
 ]),
 'PLATINUM': draw([
  "................",
  "....kkkkkkk.....",
  "...kSWSSSWSk....",
  "..kSWSSSSSWSk...",
  ".kkkkkkkkkkkkk..",
  ".kCWCCCCCCCCck..",
  "..kCWCCCCCCck...",
  "...kCWCCCCck....",
  "....kCCCCck.....",
  ".....kCCck......",
  "......kck.......",
  ".......k........",
  "................",
 ], {'C': '#c8e8ff', 'c': '#6a98c8'}),
}
SYM_ORDER = ['CHERRY', 'BELL', 'BAR', 'CLOVER', 'SEVEN', 'PLATINUM']
STRIP = ['CHERRY', 'BELL', 'BAR', 'CHERRY', 'CLOVER', 'BELL', 'SEVEN', 'CHERRY', 'BAR', 'PLATINUM', 'BELL', 'CLOVER']

def slots_sheet():
    sh = Image.new('RGBA', (32, 240), (0, 0, 0, 0))
    seq = STRIP + STRIP[:3]
    for i, s in enumerate(seq):
        sh.alpha_composite(SYMS[s], (0, i * 16))
    for i, s in enumerate(SYM_ORDER):
        sh.alpha_composite(SYMS[s], (16, i * 16))
    return sh

# ---- 아이콘 ----
INK = hexc('#1e141c')

def panel(top, bottom, split=9):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); px = im.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = INK if x in (0, 15) or y in (0, 15) else hexc(top if y < split else bottom)
    return im

def over(im, rows, pal, ox=0, oy=0):
    p = dict(BASE); p.update(pal or {})
    px = im.load()
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.': px[ox + i, oy + j] = hexc(p[ch])
    return im

MACHINE = [
 "kkkkkkkkkkk.",
 "kGGGGGGGGGk.",
 "kGkkkkkkkGk.",
 "kGkWkWkWkGkk",
 "kGkRkRkRkGkR",
 "kGkWkWkWkGkk",
 "kGkkkkkkkGk.",
 "kGGGGGGGGGk.",
 "kgggggggggk.",
 "kggkkkkkggk.",
 "kkkkkkkkkkk.",
]

def high_roller():
    im = panel('#5a1c24', '#3e1218', 10)
    return over(im, MACHINE, {'k': '#1e141c'}, 2, 3)

def slots_btn():
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    over(im, MACHINE, {'k': '#1e141c'}, 2, 3)
    return im

def coin_stack(im, ox, oy):
    rows = [".kkkk.", "kYYYYk", "kyyyyk", "kYYYYk", "kyyyyk", "kYYYYk", "kyyyyk", ".kkkk."]
    return over(im, rows, {}, ox, oy)

def golden_touch():
    im = panel('#1c4a2c', '#123620', 8)
    coin_stack(im, 2, 6)
    over(im, ["...k...", "..kGk..", ".kGGGk.", "kGGGGGk", "kkGGGkk", ".kGGGk.", ".kkkkk."], {'G': '#ffe070'}, 8, 2)
    return im

def bounty():
    im = panel('#3a1c1c', '#281212', 8)
    over(im, ["..kkkkk..", ".kYYYYYk.", "kYWYYYYYk", "kYWYYYYyk", "kYYYYYyyk", "kYYYYyyyk", ".kYYYYYk.", "..kkkkk.."], {}, 1, 6)
    over(im, ["..R..", "..R..", "RR.RR", "..R..", "..R.."], {}, 10, 2)
    return im

def cashback():
    im = panel('#1c2c5a', '#121c40', 8)
    over(im, [".kkkk.", "kYYYYk", "kYyYYk", "kYYYyk", "kYYYYk", ".kkkk."], {}, 5, 6)
    over(im, [".CCC..", "C...C.", "C....", "C..CCC", ".C..C.", "..CC.."], {'C': '#8ad8ff'}, 9, 2)
    return im

if __name__ == '__main__':
    pv = Image.new('RGBA', (20 * 18 + 4, 60), (40, 36, 46, 255))
    for i, im in enumerate(ITEMS):
        pv.alpha_composite(im, (2 + i * 18, 2))
    for i, s in enumerate(SYM_ORDER):
        pv.alpha_composite(SYMS[s], (2 + i * 18, 22))
    for i, im in enumerate([high_roller(), slots_btn(), golden_touch(), bounty(), cashback()]):
        pv.alpha_composite(im, (2 + i * 18, 42))
    pv.resize((pv.width * 4, pv.height * 4), Image.NEAREST).save(OUT + 'items_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        it = Image.open(A + 'sprites/items.png').convert('RGBA')
        if it.height < 832:
            big = Image.new('RGBA', (256, 832), (0, 0, 0, 0)); big.paste(it, (0, 0)); it = big
        first = 50 * 16   # xy(1, 51) → 51번째 줄(0부터 50)
        for i, im in enumerate(ITEMS):
            x, y = (i % 16) * 16, first + (i // 16) * 16
            it.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); it.alpha_composite(im, (x, y))
        it.save(A + 'sprites/items.png')
        slots_sheet().save(A + 'interfaces/slots.png')
        hi = Image.open(A + 'interfaces/hero_icons.png').convert('RGBA')
        for idx, im in ((102, high_roller()), (114, slots_btn())):
            x = (idx % 8) * 16; y = (idx // 8) * 16
            hi.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); hi.alpha_composite(im, (x, y))
        hi.save(A + 'interfaces/hero_icons.png')
        ti = Image.open(A + 'interfaces/talent_icons.png').convert('RGBA')
        for idx, im in ((400, golden_touch()), (401, bounty()), (402, cashback())):
            x = (idx % 32) * 16; y = (idx // 32) * 16
            ti.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); ti.alpha_composite(im, (x, y))
        ti.save(A + 'interfaces/talent_icons.png')
        print('written')
