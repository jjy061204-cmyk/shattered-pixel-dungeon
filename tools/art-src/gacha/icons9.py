# 마스터 6성 전설 장비 추가 2종 (12-13): 이차원 도서관 '아카식 레코드', 외계 함선 '이벤트 호라이즌'
#  - items.png 49줄(0부터 48) 15·16칸 (MASTER_GEAR+46, +47 자리)
#  - 원작 아이템 문법(반투명 외곽선)은 icons3.build와 같음
# 실행: python3 icons9.py [preview]
import sys
from PIL import Image
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png'
PAL = {
    # 표지 (깊은 남보라 가죽)
    'V':'#7a5ad0','v':'#5a3ea8','u':'#3c2878','x':'#24184c',
    # 금장
    'Y':'#f2e98c','G':'#e8ba31','H':'#b79c14','h':'#8b821c',
    # 종이
    'I':'#fff8e6','i':'#e6dcc2','j':'#c4b796',
    # 룬 빛 (하늘빛·전설 분홍)
    'C':'#bff6ff','c':'#5ad8f0','1':'#ffb8ec','2':'#ff6ad8','3':'#b83a9c',
    # 갑옷 (흰 합금)
    'W':'#ffffff','L':'#dfe6f0','M':'#b4c0d2','D':'#7d8aa2','K':'#4c5670','k':'#2c3246',
    # 사건의 지평선 (검은 핵 + 강착원반)
    'O':'#06040c','o':'#1a1030','B':'#8ae8ff','b':'#3aa0e0','P':'#c58cff','p':'#7a4ad0',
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

# 아카식 레코드: 두툼한 남보라 가죽 마도서(금 모서리·금 걸쇠), 표지 한가운데 빛나는 룬 눈(하늘빛·분홍),
# 오른쪽 책장 단면, 아래로 늘어진 분홍 책갈피 끈, 위로 날아오르는 빛나는 책장 두 장
AKASHIC = [
 "..........C.....",
 ".....C...cIc..1.",
 "....cIc...c.....",
 "..GGYGGGGGGGHi..",
 "..GvVVVVVVVvHIj.",
 "..HvVVVcVVVvhIj.",
 "..hvVVcCcVVvhIj.",
 "..hvVc2C2cVvhIj.",
 "..GYvVcCcVvYGIj.",
 "..GHvvVcVvvHGIj.",
 "..hvVVVVVVVvhIj.",
 "..hvuVVVVVVuhIj.",
 "..GHuuuuuuuHGij.",
 "..GGhhhhh2hGGj..",
 ".........2......",
 "........232.....",
]

# 이벤트 호라이즌: 흰 합금 중갑(날렵한 어깨 지느러미), 가슴 한가운데 검은 핵을 둘러싼 하늘빛·보랏빛 강착원반,
# 둘레를 감싸는 푸른 역장 호
HORIZON = [
 "................",
 "..LW.......WL...",
 ".LMMW.....WMML..",
 ".LMDLLMMMLLDML..",
 "bKMDLBbbbBLDMKb.",
 "bkKDbPooopbDKkb.",
 ".bKLBoOOOoBLKb..",
 "..KLbpOOOpbLK...",
 "..kDMBPPPBMDk...",
 "...KDMLLLMDK....",
 "...kDMLMLMDk....",
 "...kKDMLMDKk....",
 "....kKDDDKk.....",
 "....kLMkMLk.....",
 "....kDDkDDk.....",
 "....kkk.kkk.....",
]

ICONS = [AKASHIC, HORIZON]

if __name__ == '__main__':
    ims = [build(r) for r in ICONS]
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        out = Image.new('RGBA', (len(ims) * 18 + 2, 20), (58, 48, 40, 255))
        for i, im in enumerate(ims):
            out.alpha_composite(im, (2 + i * 18, 2))
        out.resize((out.width * 10, out.height * 10), Image.NEAREST).save('/tmp/lg/icons9_preview.png')
        print('preview')
    else:
        sheet = Image.open(A).convert('RGBA')
        for i, im in enumerate(ims):
            x, y = (14 + i) * 16, 48 * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        sheet.save(A)
        print('wrote', len(ims))
