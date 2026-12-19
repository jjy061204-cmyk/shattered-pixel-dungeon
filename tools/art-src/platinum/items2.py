# 도박사 전용 상점 물건 그림 2판 (12-20): 색을 많이 쓰고 명암 띠를 살린 판 (shade.py 엔진 + 손으로 찍은 반짝임)
#  - sprites/items.png 51~52줄 (ItemSpriteSheet.MOD_PLAT 차례 그대로) — items.py(1판)를 덮어씀
#  - interfaces/slots.png : 슬롯 릴 그림 2판 — 그림 20x20, 릴 띠 26칸 너비(릴 면 크림색·칸 사이 줄 포함), WndSlots.STRIP 차례
# 실행: python3 items2.py [write]
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shade import render, ramp, paste_grid

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/px2/'

def C(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def put(img, pts, col):
    if isinstance(col, str): col = C(col)
    px = img.load()
    for x, y in pts: px[x, y] = col
    return img

GLASS = ['#3a4c6a', '#6a86a8', '#a8c0d8', '#d4e4f0', '#f4fbff']
PLAT = ramp('#a8b0c4', light=1.35)
GOLD = ['#6a4008', '#a8700e', '#e0a828', '#f8d258', '#fff4b0']

# ---------- 영약 4종 ----------
TONIC = [
 "......cccc......",
 ".....cccccc.....",
 ".....cccccc.....",
 "......nnnn......",
 "......nnnn......",
 ".....GGGGGG.....",
 "....GGGGGGGG....",
 "...LLLLLLLLLL...",
 "..LLLLLLLLLLLL..",
 "..LLLLLLLLLLLL..",
 "..LLLLLLLLLLLL..",
 "..LLLLLLLLLLLL..",
 "...LLLLLLLLLL...",
 "....LLLLLLLL....",
 ".....LLLLLL.....",
 "................",
]
def tonic(liq):
    im = render(TONIC, {'c': PLAT, 'n': GLASS, 'G': GLASS, 'L': ramp(liq, light=1.4, sat_light=-0.25)}, grad=1.3)
    R = ramp(liq, light=1.4, sat_light=-0.25)
    put(im, [(4, 7), (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7)], R[4])   # 물 표면
    put(im, [(4, 9), (4, 10), (5, 8)], (255, 255, 255, 230))                          # 유리 반짝
    put(im, [(9, 10), (8, 12), (10, 11)], R[3])                                       # 거품
    put(im, [(7, 1)], (255, 255, 255, 255))
    put(im, [(6, 5), (6, 6)], (255, 255, 255, 200))
    return im

# ---------- 아르카나 카드 ----------
def arcana():
    rows = [
     "...gggggggggg...",
     "...gPPPPPPPPg...",
     "...gPppppppPg...",
     "...gPpPPPPpPg...",
     "...gPpPeePpPg...",
     "...gPpPeeepPg...",
     "...gPpeEEepPg...",
     "...gPpPeeePpg...",
     "...gPpPPePpPg...",
     "...gPpPPPPpPg...",
     "...gPppppppPg...",
     "...gPPPPPPPPg...",
     "...gggggggggg...",
    ]
    mats = {'g': GOLD, 'P': ramp('#6a2aa8'), 'p': ramp('#a858e0'), 'e': ramp('#b8c8e8', light=1.3), 'E': ramp('#ff5a8a')}
    im = render(rows, mats, grad=0.9, size=(16, 16), rim=False)
    im2 = Image.new('RGBA', (16, 16)); im2.alpha_composite(im, (0, 1))
    put(im2, [(4, 1), (5, 1)], (255, 255, 230, 255))
    put(im2, [(8, 7)], (255, 255, 255, 255))
    put(im2, [(5, 3), (10, 11)], C('#ffe070'))
    return im2

# ---------- 미니 앙크 ----------
def ankh():
    rows = [
     "................",
     "......gggg......",
     ".....gg..gg.....",
     ".....g....g.....",
     ".....gg..gg.....",
     "......gggg......",
     "..gggggRRggggg..",
     "..gggggRRggggg..",
     ".......gg.......",
     ".......gg.......",
     ".......gg.......",
     ".......gg.......",
     "......gggg......",
     "................",
    ]
    im = render(rows, {'g': GOLD, 'R': ramp('#d02838')}, grad=1.2)
    put(im, [(7, 6)], (255, 200, 200, 255))
    put(im, [(6, 1), (5, 3), (3, 6)], (255, 255, 220, 255))
    return im

# ---------- 부착물 7종 (위에 작은 고리) ----------
def loop(im, col=PLAT):
    put(im, [(7, 0), (8, 0), (6, 1), (9, 1), (7, 2), (8, 2)], col[3])
    put(im, [(6, 0), (9, 0)], col[1])
    return im

def whetstone():
    rows = [
     "................",
     "................",
     "................",
     ".......ss.......",
     "......ssss......",
     ".....sssbss.....",
     "....ssssbbss....",
     "...sssssbbsss...",
     "...ssssssbsss...",
     "....ssssssss....",
     ".....ssssss.....",
     "......ssss......",
     "................",
    ]
    im = render(rows, {'s': ramp('#7a8494'), 'b': ramp('#4a6a8a')}, grad=1.4)
    put(im, [(7, 4), (6, 5), (5, 6)], (230, 240, 250, 255))
    put(im, [(7, 3), (8, 3)], C('#8a5a2a'))
    return loop(im, ramp('#8a5a2a'))

def feather():
    rows = [
     "................",
     "................",
     "..........fff...",
     ".........ffff...",
     "........ffffr...",
     ".......ffffr....",
     "......ffffr.....",
     ".....ffffr......",
     "....fffrf.......",
     "....ffrf........",
     "...tfrf.........",
     "...tr...........",
     "..q.............",
     ".q..............",
    ]
    im = render(rows, {'f': ramp('#e8e4ec', light=1.12), 'r': ramp('#b0a8bc'), 't': GOLD, 'q': GOLD}, grad=1.0)
    put(im, [(11, 2), (10, 3), (9, 4)], (255, 255, 255, 255))
    put(im, [(12, 2), (12, 3)], C('#ffd860'))
    return loop(im)

def ribbon():
    rows = [
     "................",
     "................",
     "................",
     ".rrr.......rrr..",
     "rRRRr.kkk.rRRRr.",
     "rRRRRrkKkrRRRRr.",
     "rRRRRrkKkrRRRRr.",
     ".rRRrrkkkrrRRr..",
     "..rr..rRr..rr...",
     "......rRr.......",
     ".....rRrRr......",
     ".....rR.Rr......",
     "....rR...Rr.....",
     "....rr...rr.....",
    ]
    im = render(rows, {'r': ramp('#a81828'), 'R': ramp('#e03848'), 'k': ramp('#701018'), 'K': ramp('#ffd060')}, grad=0.8)
    put(im, [(1, 4), (2, 4), (11, 4)], C('#ff9aa0'))
    return loop(im)

def chip():
    rows = [
     "................",
     "................",
     "................",
     ".....pppppp.....",
     "...ppbbppbbpp...",
     "..pbbppppppbbp..",
     "..pbpCCCCCCpbp..",
     ".ppppCccccCpppp.",
     ".ppppCccccCpppp.",
     "..pbpCCCCCCpbp..",
     "..pbbppppppbbp..",
     "...ppbbppbbpp...",
     ".....pppppp.....",
     "................",
    ]
    im = render(rows, {'p': PLAT, 'b': ramp('#3a68c8'), 'C': ramp('#8aa0c8'), 'c': ramp('#d8e8ff', light=1.2)}, grad=1.2)
    put(im, [(5, 3), (4, 4), (3, 5)], (255, 255, 255, 255))
    put(im, [(7, 7)], (255, 255, 255, 255))
    return loop(im)

def bell():
    rows = [
     "................",
     "................",
     "................",
     ".......ii.......",
     "......iiii......",
     ".....iiiiii.....",
     ".....iiiiii.....",
     "....iiiiiiii....",
     "....iiiiiiii....",
     "...iiiiiiiiii...",
     "..iiiiiiiiiiii..",
     "..IIIIIIIIIIII..",
     ".......kk.......",
     "........k.......",
    ]
    im = render(rows, {'i': ramp('#6ab8e8', light=1.35), 'I': ramp('#3a78b8'), 'k': GOLD}, grad=1.3)
    put(im, [(6, 5), (5, 7), (5, 8), (4, 10)], (240, 252, 255, 255))
    put(im, [(10, 6), (11, 9)], C('#c8f0ff'))
    return loop(im)

def knot():
    rows = [
     "................",
     "................",
     "................",
     "...rrr....rrr...",
     "..rRRRr..rRRRr..",
     "..rR..rrrr..Rr..",
     "..rR..rRRr..Rr..",
     "...rRrrKKrrRr...",
     "....rrRKKRrr....",
     "....rR.rr.Rr....",
     "...rR..rr..Rr...",
     "...rr..rr..rr...",
     ".......rr.......",
     "................",
    ]
    im = render(rows, {'r': ramp('#8a1430'), 'R': ramp('#d02848'), 'K': ramp('#ff6a7a')}, grad=0.8)
    put(im, [(3, 4), (10, 4)], C('#ff8a9a'))
    return loop(im, ramp('#5a2a1a'))

def fang():
    rows = [
     "................",
     "................",
     "....cccccccc....",
     "....vvvvvvvv....",
     "....vvvvvvvv....",
     ".....vvvvvv.....",
     ".....vvvvvv.....",
     ".....vvvvvv.....",
     "......vvvv......",
     "......vvvv......",
     ".......vv.......",
     ".......vv.......",
     ".......v........",
     "................",
    ]
    im = render(rows, {'v': ramp('#e8dcc0', light=1.12), 'c': ramp('#7a4a22')}, grad=1.2)
    put(im, [(5, 3), (5, 4), (6, 6), (6, 8)], (255, 255, 245, 255))
    put(im, [(11, 4), (10, 6)], C('#a89470'))
    return loop(im, ramp('#7a4a22'))

# ---------- 부적 5종 ----------
def talisman(sym_rows, col):
    rows = [
     "................",
     "......tttt......",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     ".....pppppp.....",
     "................",
    ]
    im = render(rows, {'p': ramp('#e8d8b0', light=1.12), 't': ramp('#b02030')}, grad=0.9)
    R = ramp(col, light=1.35)
    for j, r in enumerate(sym_rows):
        for i, ch in enumerate(r):
            if ch in '0123': put(im, [(5 + i, 4 + j)], R[int(ch) + 1])
    # 아래 붉은 줄과 술
    put(im, [(5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 13)], C('#c02838'))
    put(im, [(7, 0), (8, 0)], C('#e04050'))
    put(im, [(6, 2)], (255, 250, 230, 255))
    return im

T_FIRE = (["..2...", "..32..", ".232..", ".2302.", "220202", ".2222."], '#e8501c')
T_POISON = (["..2...", "..22..", ".2332.", "223322", "222222", ".2112."], '#3ca83c')
T_PARA = (["2....2", ".2..2.", "..32..", "..23..", ".2..2.", "2....2"], '#d8b018')
T_FROST = (["..2...", "2.2.2.", ".333..", "23332.", ".333..", "2.2.2."], '#3a9ae8')
T_SHOCK = (["...22.", "..22..", ".2332.", "..322.", "..22..", ".22..."], '#9a5ae8')

def platinum_chip():
    rows = [
     "................",
     ".....pppppp.....",
     "...ppwppppwpp...",
     "..ppppccccpppp..",
     "..wpcCCCCCCcpw..",
     ".ppcCCddddCCcpp.",
     ".ppcCdDDDDdCcpp.",
     ".wpcCdDDDDdCcpw.",
     ".ppcCdDDDDdCcpp.",
     ".ppcCCddddCCcpp.",
     "..wpcCCCCCCcpw..",
     "..ppppccccpppp..",
     "...ppwppppwpp...",
     ".....pppppp.....",
     "................",
    ]
    im = render(rows, {'p': PLAT, 'w': ramp('#3a68c8'), 'c': ramp('#7a8aa8'), 'C': ramp('#a8b8d8'), 'd': ramp('#c8d8f0', light=1.2), 'D': ramp('#e8f0ff', light=1.1)}, grad=1.2)
    put(im, [(5, 2), (4, 3), (3, 4)], (255, 255, 255, 255))
    put(im, [(6, 6), (7, 6)], (255, 255, 255, 255))
    return im

ITEMS = [tonic('#e86a1c'), tonic('#e8b818'), tonic('#d82030'), tonic('#28b8d8'),
         arcana(), ankh(), whetstone(), feather(), ribbon(), chip(), bell(), knot(), fang(),
         talisman(*T_FIRE), talisman(*T_POISON), talisman(*T_PARA), talisman(*T_FROST), talisman(*T_SHOCK),
         platinum_chip()]

# ---------- 슬롯 그림 20x20 ----------
def sym_cherry():
    rows = [
     "....................",
     "............ll......",
     "..........lllll.....",
     ".........sllll......",
     "........s.s.........",
     ".......s...s........",
     "......s.....s.......",
     ".....s.......s......",
     "....s.........s.....",
     "..rrrr......rrrr....",
     ".rRRRrr....rRRRrr...",
     "rRRRRRrr..rRRRRRrr..",
     "rRRRRRrr..rRRRRRrr..",
     "rRRRRRrr..rRRRRRrr..",
     ".rRRRrr....rRRRrr...",
     "..rrrr......rrrr....",
     "....................",
    ]
    im = render(rows, {'r': ramp('#a8101c'), 'R': ramp('#e8283a'), 's': ramp('#5a3a18'), 'l': ramp('#3ca83c')}, grad=1.0, size=(20, 20))
    out = Image.new('RGBA', (20, 20)); out.alpha_composite(im, (1, 1))
    put(out, [(3, 12), (3, 13), (13, 12), (13, 13)], (255, 220, 220, 255))
    put(out, [(4, 12), (14, 12)], (255, 255, 255, 255))
    return out

def sym_bell():
    rows = [
     ".........gg.........",
     "........gGGg........",
     ".......gGGGGg.......",
     "......gGGGGGGg......",
     "......gGGGGGGg......",
     ".....gGGGGGGGGg.....",
     ".....gGGGGGGGGg.....",
     ".....gGGGGGGGGg.....",
     "....gGGGGGGGGGGg....",
     "....gGGGGGGGGGGg....",
     "...gGGGGGGGGGGGGg...",
     "..gGGGGGGGGGGGGGGg..",
     "..dddddddddddddddd..",
     "........kkkk........",
     ".........kk.........",
    ]
    im = render(rows, {'g': GOLD, 'G': ramp('#f0b828', light=1.3), 'd': ramp('#a8700e'), 'k': ramp('#8a5a14')}, grad=1.3, size=(20, 20))
    out = Image.new('RGBA', (20, 20)); out.alpha_composite(im, (0, 2))
    put(out, [(8, 5), (7, 7), (7, 8), (6, 10), (6, 11)], (255, 255, 230, 255))
    return out

def sym_bar():
    rows = [
     "....................",
     "....................",
     "....................",
     ".bbbbbbbbbbbbbbbbbb.",
     ".bkkkkkkkkkkkkkkkkb.",
     ".bkWWkkWWkkkWWWkkkb.",
     ".bkWkWkWkWkkWkkWkkb.",
     ".bkWWkkWWWkkWWWkkkb.",
     ".bkWkWkWkWkkWkWkkkb.",
     ".bkWWkkWkWkkWkkWkkb.",
     ".bkkkkkkkkkkkkkkkkb.",
     ".bbbbbbbbbbbbbbbbbb.",
    ]
    im = render(rows, {'b': GOLD, 'k': ramp('#2a2236'), 'W': ramp('#e8e4f0', light=1.1)}, grad=0.6, size=(20, 20), rim=False)
    out = Image.new('RGBA', (20, 20)); out.alpha_composite(im, (0, 2))
    return out

def sym_clover():
    rows = [
     "....................",
     ".......ggg..ggg.....",
     "......gGGGggGGGg....",
     "......gGGGGGGGGg....",
     ".......gGGGGGGg.....",
     "..ggg...gGGGGg..ggg.",
     ".gGGGg...gGGg..gGGGg",
     ".gGGGGgggGGGgggGGGGg",
     ".gGGGGGGGGGGGGGGGGGg",
     "..gGGGGGGGGGGGGGGGg.",
     ".gGGGGgggGGGgggGGGGg",
     ".gGGGg...gGGg..gGGGg",
     "..ggg...gGGGGg..ggg.",
     ".......gGGGGGGg.....",
     "......gGGGsGGGGg....",
     "......gGGgsgGGGg....",
     ".......ggs.ggg......",
     "........s...........",
     ".......s............",
    ]
    im = render(rows, {'g': ramp('#1c7a2c'), 'G': ramp('#3cb84a', light=1.3), 's': ramp('#5a8a2a')}, grad=1.1, size=(20, 20))
    put(im, [(7, 2), (2, 7), (8, 3)], (220, 255, 210, 255))
    return im

def sym_seven():
    rows = [
     "....................",
     "...rrrrrrrrrrrrrr...",
     "...rRRRRRRRRRRRRr...",
     "...rRRRRRRRRRRRRr...",
     "...rrrrrrrrrRRRr....",
     "...........rRRRr....",
     "..........rRRRr.....",
     ".........rRRRr......",
     "........rRRRr.......",
     "........rRRRr.......",
     ".......rRRRr........",
     ".......rRRRr........",
     "......rRRRr.........",
     "......rRRRr.........",
     "......rRRRr.........",
     "......rrrrr.........",
    ]
    im = render(rows, {'r': ramp('#8a0e18'), 'R': ramp('#e82a3c', light=1.3)}, grad=1.0, size=(20, 20))
    out = Image.new('RGBA', (20, 20)); out.alpha_composite(im, (0, 2))
    put(out, [(5, 4), (6, 4), (7, 4), (8, 4)], (255, 200, 200, 255))
    put(out, [(4, 4)], (255, 255, 255, 255))
    return out

def sym_platinum():
    rows = [
     "....................",
     "....................",
     ".....aaaaaaaaaa.....",
     "....abbbcccccbba....",
     "...abbbcccccccbba...",
     "..aaaaaaaaaaaaaaaa..",
     "..dddeeeeffeeeeddd..",
     "...dddeeeffeeeddd...",
     "....dddeeffeeddd....",
     ".....dddeffeddd.....",
     "......dddffddd......",
     ".......ddffdd.......",
     "........dffd........",
     ".........ff.........",
    ]
    im = render(rows, {'a': ramp('#8ab8e8'), 'b': ramp('#c8e4ff', light=1.15), 'c': ramp('#e8f6ff', light=1.05),
                       'd': ramp('#3a78c8'), 'e': ramp('#6aa8e8'), 'f': ramp('#a8d8ff', light=1.1)}, grad=0.9, size=(20, 20), rim=False)
    out = Image.new('RGBA', (20, 20)); out.alpha_composite(im, (0, 2))
    put(out, [(7, 5), (8, 5), (6, 6)], (255, 255, 255, 255))
    return out

SYMS = {'CHERRY': sym_cherry(), 'BELL': sym_bell(), 'BAR': sym_bar(), 'CLOVER': sym_clover(), 'SEVEN': sym_seven(), 'PLATINUM': sym_platinum()}
SYM_ORDER = ['CHERRY', 'BELL', 'BAR', 'CLOVER', 'SEVEN', 'PLATINUM']
STRIP = ['CHERRY', 'BELL', 'BAR', 'CHERRY', 'CLOVER', 'BELL', 'SEVEN', 'CHERRY', 'BAR', 'PLATINUM', 'BELL', 'CLOVER']
SYM = 20; REEL_W = 26

def reel_face():
    # 릴 면 한 칸: 크림색, 가운데 밝고 양옆 어두움(원통), 칸 사이 가는 줄
    face = Image.new('RGBA', (REEL_W, SYM))
    px = face.load()
    cols = ['#b8ac98', '#d4c8b2', '#e6dcc6', '#f2eada', '#f8f2e6', '#fbf7ee']
    for x in range(REEL_W):
        d = abs(x + 0.5 - REEL_W / 2) / (REEL_W / 2)
        k = min(len(cols) - 1, int((1 - d) * len(cols)))
        for y in range(SYM):
            px[x, y] = C(cols[k])
    for x in range(REEL_W):
        px[x, 0] = C('#a89880'); px[x, SYM - 1] = C('#d8ccb6')
    return face

def slots_sheet():
    sh = Image.new('RGBA', (REEL_W + SYM, (len(STRIP) + 3) * SYM), (0, 0, 0, 0))
    seq = STRIP + STRIP[:3]
    face = reel_face()
    for i, s in enumerate(seq):
        sh.alpha_composite(face, (0, i * SYM))
        sh.alpha_composite(SYMS[s], ((REEL_W - SYM) // 2, i * SYM))
    for i, s in enumerate(SYM_ORDER):
        sh.alpha_composite(SYMS[s], (REEL_W, i * SYM))
    return sh

if __name__ == '__main__':
    pv = Image.new('RGBA', (20 * 18 + 4, 64), (40, 36, 46, 255))
    for i, im in enumerate(ITEMS):
        pv.alpha_composite(im, (2 + i * 18, 2))
    for i, s in enumerate(SYM_ORDER):
        pv.alpha_composite(SYMS[s], (2 + i * 24, 22))
    st = slots_sheet()
    pv.alpha_composite(st.crop((0, 0, REEL_W, 42)), (160, 21))
    pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save(OUT + 'items2_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        it = Image.open(A + 'sprites/items.png').convert('RGBA')
        first = 50 * 16
        for i, im in enumerate(ITEMS):
            x, y = (i % 16) * 16, first + (i // 16) * 16
            it.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); it.alpha_composite(im, (x, y))
        it.save(A + 'sprites/items.png')
        st.save(A + 'interfaces/slots.png')
        print('written')
