# (12-07: 원작 문법으로 다시 찍은 icons3.py가 이 그림을 대신함 — 이 파일은 참고용, 실행하면 옛 그림으로 덮어씀)
# 운명의 딜러 뽑기 전용 장비 6종 아이템 그림 (16x16, items.png 44줄 5~10칸)
# 모양은 칠하고 검은 외곽선은 8방향으로 자동으로 두름 (원작 아이템처럼 대각선은 두 겹)
import sys
from PIL import Image
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/gacha/'

def hexc(h):
    h = h.lstrip('#'); return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), 255)

def build(grid, pal, outline=True, cut=()):
    im = Image.new('RGBA', (16,16), (0,0,0,0)); px = im.load()
    for y,row in enumerate(grid):
        for x,ch in enumerate(row):
            if ch in '.': continue
            px[x,y] = hexc(pal[ch]) if ch != 'a' else (0,0,0,255)
    if outline:
        filled = {(x,y) for x in range(16) for y in range(16) if px[x,y][3] > 0}
        for x in range(16):
            for y in range(16):
                if (x,y) in filled: continue
                if (x,y) in cut: continue
                if any((x+dx,y+dy) in filled for dx in (-1,0,1) for dy in (-1,0,1)):
                    px[x,y] = (0,0,0,255)
    return im

# ---- 주사위 철퇴: 상아 주사위 머리(다섯 눈, 가운데 빨강) + 나무 자루 + 쇠 고리·꼭지
DICE = [
 "................",
 ".........TTTTT..",
 "........WWWWWs..",
 "........WPWPWs..",
 "........WWRWWs..",
 "........WPWPWs..",
 "........SSSSSs..",
 ".....fgcd.......",
 "....fgh.........",
 "...fgh..........",
 "..cdh...........",
 ".cde............",
 "..e.............",
 "................",
 "................",
 "................",
]
DICE_PAL = {'T':'#ffffff','H':'#ffffff','W':'#f1ead8','S':'#c9bc9e','s':'#a8997a','P':'#2c2438','R':'#d83a3a',
            'f':'#d8a351','g':'#c08f43','h':'#8d6529','c':'#c7c7cf','d':'#8a8a96','e':'#55555f'}

# ---- 딜러의 갈퀴: 마호가니 긴 자루 + 놋쇠 갈퀴판(대각선) + 아래 놋쇠 꼭지
RAKE = [
 "................",
 "................",
 ".........YYYYYY.",
 ".........yyyyyy.",
 "...........mn...",
 "..........mn....",
 ".........mn.....",
 "........mn......",
 ".......mn.......",
 "......mn........",
 ".....mn.........",
 "....mn..........",
 "...mn...........",
 "..Yy............",
 "..y.............",
 "................",
]
RAKE_PAL = {'m':'#b5643c','n':'#6e3220','Y':'#f2d36b','y':'#b8892a'}

# ---- 칩 갑옷: 빨강·파랑·검정 칩을 비늘처럼 엮고 어깨에 금테
CHIP = [
 "................",
 "................",
 "..GGGG....GGGG..",
 ".GgRWRwwwwRWRgG.",
 ".gRrRrBWBrRrRrg.",
 ".RWRKWKBbBKWKRW.",
 "..rKkKkbBbkKkr..",
 "...RWRBWBRWR....",
 "...rRrbBbrRr....",
 "...KWKRWRKWK....",
 "...kKkrRrkKk....",
 "...GgGgGgGgG....",
 "................",
 "................",
 "................",
 "................",
]
CHIP_PAL = {'G':'#f0c64a','g':'#a8781e','R':'#d8443c','r':'#86222c','W':'#f4efe4','w':'#cfc6b8',
            'B':'#4a78d8','b':'#26407e','K':'#4a4456','k':'#221e2c'}

# ---- 잭팟: 금빛 슬롯머신 머리(창에 빨간 7 세 개, 오른쪽 손잡이 공) + 붉은 자루
JACK = [
 "..............R.",
 "......YYYYYYY.r.",
 "......YyyyyyYcr.",
 "......yW7W7W7yc.",
 "......yW7W7W7yc.",
 "......yYyyyyYy..",
 "......YoooooYo..",
 ".......ooooo....",
 "......EF........",
 ".....EFG........",
 "....EFG.........",
 "...EFG..........",
 "..YEG...........",
 ".Yyy............",
 "..y.............",
 "................",
]
JACK_PAL = {'Y':'#f2e98c','y':'#e8ba31','o':'#be974b','W':'#fbf8ee','7':'#e0283c','R':'#ff6a6a','r':'#b81c2c','c':'#9a9aa6',
            'E':'#bf670f','F':'#a0410d','G':'#801e0a'}

# ---- 로열 플러시: 상아빛 칼날(카드처럼 붉은 테) + 왕관 모양 금 코등이 + 붉은 손잡이 + 스페이드 꼭지
ROYAL = [
 "..............W.",
 ".............WWr",
 "............WWr.",
 "...........WWr..",
 "..........WWr...",
 ".........WWr....",
 "........WWr.....",
 ".......WWr......",
 "...Y..WWr.......",
 "....YYWr........",
 ".....GYy........",
 "....RkyY........",
 "...Rk...Y.......",
 "..KK............",
 "..KK............",
 "................",
]
ROYAL_PAL = {'W':'#f4f0e6','r':'#d0303c','Y':'#f7dc6f','y':'#c99a2e','G':'#e8303c','R':'#9e2433','k':'#5a1220','K':'#2a2236'}

# ---- 하이 롤러 수트: 검은 연미복 + 흰 셔츠 V + 빨간 나비넥타이 + 금단추·금견장
SUIT = [
 "................",
 "................",
 "..GGKK....KKGG..",
 ".GKKLLWRRWLLKKG.",
 ".KKkLLWRRWLLkKK.",
 ".KkkkLWWWWLkkkK.",
 "..kkkKLWWLKkkk..",
 "...KkkLWWLkkK...",
 "...KkkkGGkkkK...",
 "...KkkkkkkkkK...",
 "...KkkkGGkkkK...",
 "...KKkkkkkkKK...",
 "................",
 "................",
 "................",
 "................",
]
SUIT_PAL = {'G':'#f0c64a','K':'#3a3446','k':'#221e2c','L':'#5a5468','W':'#f4f0e6','R':'#d8303c'}

# ==== 2차: 5성 전용 장비 6종 (items.png 44줄 11~16칸) ====

# ---- 스페이드 에이스: 검은 스페이드 모양 날을 단 낫 (흰 날끝, 보랏빛 음영) + 검은 자루 + 은 고리
SPADE = [
 "...........E....",
 "..........EBc...",
 ".........EBBcc..",
 "........EBBBBcc.",
 "........BBBBBBc.",
 "........BBBBBcd.",
 "........Bc.B.cd.",
 "...........s....",
 "..........hs....",
 ".........hk.....",
 "........hk......",
 ".......hk.......",
 "......hk........",
 ".....hk.........",
 "....Sk..........",
 "................",
]
SPADE_PAL = {'E':'#e8e0ff','B':'#4a3e66','c':'#2e2442','d':'#1c1628','s':'#c8c8d4','S':'#8a8a96',
             'h':'#5a4a6e','k':'#2a2034'}

# ---- 하트 퀸: 붉은 하트를 얹은 금 홀 (작은 왕관 고리) + 금 자루
HEART = [
 "..........rr.rr.",
 ".........rHRrRRr",
 ".........RRRRRRr",
 ".........rRRRRRr",
 "..........rRRRr.",
 "...........rRr..",
 "..........GYG...",
 ".........Gy.....",
 "........Gy......",
 ".......Gy.......",
 "......Gy........",
 ".....Gy.........",
 "....Gy..........",
 "...YYy..........",
 "...yy...........",
 "................",
]
HEART_PAL = {'H':'#ffb0bc','R':'#e0303c','r':'#9a1828','G':'#f7dc6f','Y':'#ffe9a0','y':'#c99a2e'}

# ---- 더블 오어 낫싱: 은빛 큰 도끼날에 큰 금화가 박힘 + 붉은 자루
AXE = [
 ".......aaaaa....",
 ".....aaabbba....",
 "....aabbccaa....",
 "....abYYYda.....",
 "...aabYOYea.....",
 "...abdYYYeaa....",
 "...abeeefgha....",
 "...abaaaihja....",
 "...aaaaikaaa....",
 "....aaikaa......",
 "...aaikaa.......",
 "..aaikaa........",
 ".aaikaa.........",
 "aaikaa..........",
 "aikaa...........",
 "aaaa............",
]
AXE_PAL = {'b':'#ffffff','c':'#cecece','d':'#bfbfbf','e':'#aeaeae','f':'#9e9e9e','g':'#737373','h':'#616161','j':'#4d4d4d',
           'i':'#bf670f','k':'#801e0a','Y':'#ffd45a','O':'#b8801c'}

# ---- 럭키 세븐: 날이 숫자 7 모양인 언월도 (빨강·금 테) + 긴 자루
SEVEN = [
 "................",
 ".........YYYYYYY",
 ".........RRRRRRr",
 ".........rrrrRRr",
 "............RRr.",
 "...........RRr..",
 "..........RRr...",
 ".........GGy....",
 "........ef......",
 ".......ef.......",
 "......ef........",
 ".....ef.........",
 "....ef..........",
 "...ef...........",
 "..GG............",
 "................",
]
SEVEN_PAL = {'Y':'#ffe27a','R':'#e0283c','r':'#8e1424','G':'#f0c64a','y':'#a8781e','e':'#bf670f','f':'#801e0a'}

# ---- 포커 페이스: 짙은 보라 외투 + 금 테 + 가슴의 하얀 가면
FACE = [
 "................",
 "................",
 "..GGPP....PPGG..",
 ".GPPpPWWWWPpPPG.",
 ".PPpppWkWkWpppP.",
 ".PpppppWWWpppppP",
 "..pppPpWWWpPppp.",
 "...PppPpppPppP..",
 "...PpppGppppP...",
 "...PpppppppppP..",
 "...PpppGppppP...",
 "...PPppppppPP...",
 "...GGGGGGGGGG...",
 "................",
 "................",
 "................",
]
FACE_PAL = {'G':'#f0c64a','P':'#4e3a78','p':'#2c2046','W':'#f4f0e6','k':'#1a1420'}

def roulette():
    """룰렛판 방패: 금 테 · 빨강/검정 칸(맨 위 초록 0) · 나무 바탕 · 금 축과 바퀴살"""
    import math
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); px = im.load()
    cx = cy = 7.5
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, y - cy)
            if d > 7.0: continue
            ang = (math.degrees(math.atan2(y - cy, x - cx)) + 90) % 360   # 0 = 위
            if d > 6.1:
                c = hexc('#f0c64a') if (x + y) % 5 else hexc('#a8781e')
            elif d > 4.3:
                seg = int(ang / 30)                      # 12칸
                if seg == 0: c = hexc('#2aa84a')
                elif seg % 2: c = hexc('#d8343e')
                else: c = hexc('#2a2236')
            elif d > 3.6:
                c = hexc('#a8781e')
            elif d > 1.6:
                spoke = min(abs(((ang + 22.5) % 90) - 22.5), 99) < 9
                c = hexc('#f0c64a') if spoke else hexc('#8a5a2a')
            else:
                c = hexc('#fff0a0')
            px[x, y] = c
    # 빛: 왼쪽 위 테를 밝게
    for (x, y) in [(4, 1), (3, 2), (2, 3), (5, 1)]:
        if px[x, y][3]: px[x, y] = hexc('#fff4c0')
    filled = {(x, y) for x in range(16) for y in range(16) if px[x, y][3] > 0}
    for x in range(16):
        for y in range(16):
            if (x, y) in filled: continue
            if any((x+dx, y+dy) in filled for dx in (-1, 0, 1) for dy in (-1, 0, 1) if abs(dx) + abs(dy) == 1):
                px[x, y] = (0, 0, 0, 255)
    return im

ICONS2 = [('spade', SPADE, SPADE_PAL, ()), ('heart', HEART, HEART_PAL, ()), ('axe', AXE, AXE_PAL, ()),
          (None, None, None, None), ('seven', SEVEN, SEVEN_PAL, ()), ('face', FACE, FACE_PAL, ())]

def render2():
    out = []
    for (name, g, p, c) in ICONS2:
        out.append(roulette() if name is None else build(g, p, cut=c))
    return out

ICONS = [('dice', DICE, DICE_PAL, ()), ('rake', RAKE, RAKE_PAL, ()), ('chip', CHIP, CHIP_PAL, ()),
         ('jack', JACK, JACK_PAL, ()), ('royal', ROYAL, ROYAL_PAL, ()), ('suit', SUIT, SUIT_PAL, ())]

def render():
    return [build(g, p, cut=c) for (_, g, p, c) in ICONS]

if __name__ == '__main__':
    ims = render() + render2()
    sc = 8
    pv = Image.new('RGBA', (len(ims)*(16*sc+8)+8, 16*sc+16), (58,52,64,255))
    for i, im in enumerate(ims):
        pv.alpha_composite(im.resize((16*sc,16*sc), Image.NEAREST), (8+i*(16*sc+8), 8))
    pv.save(OUT + 'icons_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        it = Image.open(A + 'sprites/items.png').convert('RGBA')
        for i, im in enumerate(ims):
            x = (4 + i) * 16; y = 43 * 16
            it.paste((0,0,0,0), (x, y, x+16, y+16))
            it.alpha_composite(im, (x, y))
        it.save(A + 'sprites/items.png')
        print('written')
