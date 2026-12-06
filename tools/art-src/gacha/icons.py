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

ICONS = [('dice', DICE, DICE_PAL, ()), ('rake', RAKE, RAKE_PAL, ()), ('chip', CHIP, CHIP_PAL, ()),
         ('jack', JACK, JACK_PAL, ()), ('royal', ROYAL, ROYAL_PAL, ()), ('suit', SUIT, SUIT_PAL, ())]

def render():
    return [build(g, p, cut=c) for (_, g, p, c) in ICONS]

if __name__ == '__main__':
    ims = render()
    sc = 8
    # 미리보기: 원작 아이템(철퇴·전쟁망치·대검·판금 갑옷)과 나란히
    ref = Image.open(A + 'sprites/items.png').convert('RGBA')
    def cell(i):
        x = (i % 16) * 16; y = (i // 16) * 16
        return ref.crop((x, y, x+16, y+16))
    refs = [cell(16*7+1), cell(16*8+1), cell(16*8+0), cell(16*11+4), cell(16*43+0), cell(16*43+3)]
    allims = ims + refs
    pv = Image.new('RGBA', (len(allims)*(16*sc+8)+8, 16*sc+16), (58,52,64,255))
    for i, im in enumerate(allims):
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
