# 운명의 딜러 뽑기 전용 장비 12종 아이템 그림, 원작 녹픽던 아이템 문법으로 다시 찍은 판 (12-07)
#  - 외곽선: 원작처럼 8방향 1칸, 반투명 검정(알파 102)
#  - 무기: 왼쪽 아래 손잡이 → 오른쪽 위 머리의 대각선, 2칸 굵기 자루(밝은 칸 + 어두운 칸)
#  - 색: 원작 무기 팔레트(강철 흰색~회색, 금, 나무)에 카드 빨강·검정만 더함
#  - 원작 아이템과 실루엣이 겹치지 않게: 주사위 머리, 크루피에 갈퀴, 칩 비늘, 슬롯머신 머리, 카드 검날,
#    턱시도, 스페이드 날, 하트 홀, 동전 도끼, 룰렛 바퀴 방패, 7자 날, 가면 코트
# (12-07 저녁: 스페이드 에이스·하트 퀸은 icons4.py에서 더 자세히 다시 찍음 — icons3.py를 다시 돌리면 icons4.py도 돌릴 것)
# 실행: python3 icons3.py [preview]  → items.png 44줄 5~16칸(MOD_WEAPON2+4..15)에 씀
import sys
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png'
ROW = 43          # items.png의 44번째 줄 (0부터 셈)
FIRST = 4         # MOD_WEAPON2+4

PAL = {
    # 강철 (원작 검)
    'W':'#ffffff','w':'#f2f2f2','L':'#cecece','l':'#bfbfbf','M':'#aeaeae','m':'#9e9e9e',
    'D':'#737373','d':'#616161','K':'#4d4d4d','k':'#333333','X':'#1a1a1a',
    # 금 (원작 금장)
    'Y':'#f2e98c','G':'#e8ba31','g':'#d0b42b','H':'#b79c14','h':'#8b821c',
    # 나무 (원작 자루)
    'T':'#d8a351','t':'#c08f43','B':'#997838','b':'#886a2e','n':'#634b1c',
    # 카드 빨강
    'R':'#e2403a','r':'#b02525','q':'#741515',
    # 초록 (룰렛 0·펠트)
    'E':'#4fb04a','e':'#2c7a33',
    # 보라·남색 (코트·손잡이)
    'P':'#7a5cb8','p':'#523a86','v':'#33245a',
    'N':'#3a4270',
    'U':'#262c4e','u':'#181c34',
    # 상아 (주사위)
    'I':'#fff8e6','i':'#e6dcc2','j':'#c4b796',
}

def build(grid):
    im = Image.new('RGBA', (16,16), (0,0,0,0)); px = im.load()
    assert len(grid) == 16, len(grid)
    for y,row in enumerate(grid):
        assert len(row) == 16, (y,row)
        for x,ch in enumerate(row):
            if ch == '.': continue
            h = PAL[ch].lstrip('#')
            px[x,y] = (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), 255)
    solid = {(x,y) for x in range(16) for y in range(16) if px[x,y][3] == 255}
    for x in range(16):
        for y in range(16):
            if (x,y) in solid: continue
            if any((x+dx,y+dy) in solid for dx in (-1,0,1) for dy in (-1,0,1)):
                px[x,y] = (0,0,0,102)
    return im

# 1 주사위 철퇴 (4티어): 상아 주사위 머리(윗면·옆면이 보이게, 다섯 눈 가운데 빨강) + 쇠 고리 + 나무 자루
DICE = [
 "................",
 ".......IIIIIIi..",
 ".......IkIIIkij.",
 ".......IIIIIiij.",
 ".......IIIrIiij.",
 ".......IIIIIiij.",
 ".......IkiiiKij.",
 ".......iiiiiiij.",
 "......LDjjjjjj..",
 ".....Tb.........",
 "....Tb..........",
 "...Tb...........",
 "..Tb............",
 ".LD.............",
 ".D..............",
 "................",
]

# 2 딜러의 갈퀴 (4티어, 두 칸): 테이블 칩을 긁어 오는 크루피에 갈퀴 — 긴 마호가니 자루 끝에 가로로 놓인 놋쇠 판
RAKE = [
 "................",
 ".......Yg.......",
 "........Yg......",
 ".........Yg.....",
 "..........Yg....",
 ".........TbYg...",
 "........Tb..Yg..",
 ".......Tb....Yg.",
 "......Tb........",
 ".....Tb.........",
 "....Tb..........",
 "...Tb...........",
 "..Tb............",
 ".GH.............",
 ".h..............",
 "................",
]

# 3 칩 갑옷 (4티어): 빨강·검정·흰 테 칩을 비늘처럼 겹쳐 꿴 조끼, 어깨에 금 칩
CHIP = [
 "................",
 "..eEe....eEe....",
 ".GEEEeG.GeEEEG..",
 ".gEeEEGGGEEeEg..",
 ".hheEeRWRReEhh..",
 "..heERWrrRWEh...",
 "...eRrWWWrRe....",
 "...eWWrRrWWe....",
 "...eRrWWWrRe....",
 "...eERWrrRWE....",
 "...eEeRRWRee....",
 "...gEeEeEeEg....",
 "...hGgGgGgGh....",
 "................",
 "................",
 "................",
]

# 4 잭팟 (5티어 망치): 머리가 슬롯머신 — 금 상자에 777 창, 오른쪽 위 손잡이 공, 나무 자루
JACKPOT = [
 "............R...",
 "............r...",
 "......GGGGGGY...",
 ".....GYYYYYYgh..",
 ".....GWRWRWRgh..",
 ".....GWrWrWrgh..",
 ".....hgggggggh..",
 "......hhhhhhh...",
 "........LD......",
 ".......Tb.......",
 "......Tb........",
 ".....Tb.........",
 "....Tb..........",
 "...Tb...........",
 "..GH............",
 "................",
]

# 5 로열 플러시 (5티어 검): 카드처럼 흰 바탕에 빨간 테두리 무늬가 흐르는 검날, 세 갈래 왕관 손잡이, 보라 손잡이
ROYAL = [
 "............WW..",
 "...........WRW..",
 "..........WRWr..",
 ".........WRWr...",
 "........WRWr....",
 ".......WRWr.....",
 "......WRWr......",
 "...Y.WRWr.......",
 "...GYWWr........",
 "....GgG.........",
 "...Pp.GY........",
 "..Pp...Y........",
 ".Pp.............",
 ".G..............",
 "................",
 "................",
]

# 6 하이 롤러 수트 (5티어 갑옷): 검은 턱시도 — 공단 깃, 흰 셔츠, 빨간 나비넥타이, 금 단추
SUIT = [
 "................",
 "..XXkK...KkXX...",
 ".XkkkXW.WXkkkX..",
 ".XkXkkRrRkkXkX..",
 ".XXXkXWWWXkXXX..",
 "..XX.kkWkk.XX...",
 "....XkkWkkX.....",
 "....XkXGXkX.....",
 "....XkkWkkX.....",
 "....XkXGXkX.....",
 "....XkkkkkX.....",
 "....XXX.XXX.....",
 "................",
 "................",
 "................",
 "................",
]

# 7 스페이드 에이스 (5티어 낫): 긴 금 자루 끝에 검은 스페이드 모양 날, 날 끝은 희게 갈림
SPADE = [
 "................",
 "...........W....",
 "..........WkK...",
 ".........LkkkK..",
 "........LkkkkkK.",
 "........Lkkkkkd.",
 "........MkkXkkd.",
 ".........MdXdd..",
 "..........XXX...",
 "..........GH....",
 ".........GH.....",
 "........GH......",
 ".......GH.......",
 "......GH........",
 ".....KX.........",
 "................",
]

# 8 하트 퀸 (5티어 홀): 금 자루 위에 빨간 하트, 하트 위에 작은 금관
QUEEN = [
 "..........Y.Y...",
 "..........GYG...",
 "........RR.gRR..",
 ".......RWRRRRRr.",
 ".......RWRRRRRr.",
 ".......rRRRRRr..",
 "........rRRRr...",
 ".........rRr....",
 "........GHq.....",
 ".......GH.......",
 "......GH........",
 ".....GH.........",
 "....GH..........",
 "...GH...........",
 "..YH............",
 "................",
]

# 9 더블 오어 낫싱 (5티어 큰 도끼): 자루를 사이에 두고 동전 한 닢이 반은 금(앞면)·반은 은(뒷면)으로 갈린 원판 날
COIN = [
 "................",
 ".......YYGlLM...",
 "......YGGHWLMm..",
 ".....YGYGHLWLmm.",
 ".....GGGHnLLMMm.",
 ".....GYGHbtMLMm.",
 "......GHHtbMMm..",
 ".......HhbtDm...",
 "........Tb......",
 ".......Tb.......",
 "......Tb........",
 ".....Tb.........",
 "....Tb..........",
 "...Tb...........",
 "..LD............",
 "................",
]

# 10 룰렛 (5티어 큰 방패): 빨강·검정 칸이 번갈아 도는 테, 맨 위 초록 0, 가운데 금 축과 흰 구슬
ROULETTE = [
 "................",
 ".....gEeg.......",
 "...gRkRkRkg.....",
 "..gkRgggRkRg....",
 "..RkgTBBTgkR....",
 ".gRgTBYGBTgkg...",
 ".gkgBYWYGBgRg...",
 ".gRgBGYGBBgkg...",
 ".gkgTBGBBTgRg...",
 "..kRgTBBTgRk....",
 "..gRkgggkRkg....",
 "...gkRkRkRg.....",
 ".....gggg.......",
 "................",
 "................",
 "................",
]

# 11 럭키 세븐 (5티어 언월도, 두 칸): 긴 나무 자루 끝에 빨간 '7' 모양 날, 금 테두리
SEVEN = [
 "................",
 "........GYYYYYG.",
 "........gRRRRRr.",
 "........gqqqRRq.",
 "...........RRq..",
 "..........RRq...",
 ".........RRq....",
 "........gRq.....",
 ".......Tbh......",
 "......Tb........",
 ".....Tb.........",
 "....Tb..........",
 "...Tb...........",
 "..Tb............",
 ".LD.............",
 "................",
]

# 12 포커 페이스 (5티어 갑옷): 무릎까지 내려오는 남색 연미 코트, 가슴에 표정 없는 흰 가면, 금 단추 줄
POKER = [
 "................",
 "..uuuu...uuuu...",
 ".uNNNUuGuUNNNu..",
 ".uNUNNUGUNNUNu..",
 ".uuuNUIIIUNuuu..",
 "..uu.NIkIkN.uu..",
 "....uNIIINNu....",
 "....uNUiUNUu....",
 "....uNNGNNUu....",
 "....uNUNUNUu....",
 "...uNNNGNNNUu...",
 "...uNUNuUNUNu...",
 "...uuu...uuuu...",
 "................",
 "................",
 "................",
]

ICONS = [DICE, RAKE, CHIP, JACKPOT, ROYAL, SUIT, SPADE, QUEEN, COIN, ROULETTE, SEVEN, POKER]

def render():
    return [build(g) for g in ICONS]

if __name__ == '__main__':
    ims = render()
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        sheet = Image.open(A).convert('RGBA')
        # 위: 새 그림 12개 / 아래: 원작 무기·갑옷 몇 개 (나란히 비교)
        ref = [(0,7),(2,7),(9,7),(10,7),(4,7),(13,6),(3,8),(0,11),(5,11),(6,11),(3,7),(1,8)]
        out = Image.new('RGBA', (12*18+2, 2*18+2), (58,48,40,255))
        for i,im in enumerate(ims):
            out.alpha_composite(im, (2+i*18, 2))
        for i,(cx,cy) in enumerate(ref):
            out.alpha_composite(sheet.crop((cx*16,cy*16,cx*16+16,cy*16+16)), (2+i*18, 20))
        out = out.resize((out.width*6, out.height*6), Image.NEAREST)
        out.save('/tmp/icons3_preview.png')
    else:
        sheet = Image.open(A).convert('RGBA')
        for i,im in enumerate(ims):
            x = (FIRST+i)*16; y = ROW*16
            sheet.paste(Image.new('RGBA',(16,16),(0,0,0,0)), (x,y))
            sheet.alpha_composite(im, (x,y))
        sheet.save(A)
        print('wrote', len(ims))
