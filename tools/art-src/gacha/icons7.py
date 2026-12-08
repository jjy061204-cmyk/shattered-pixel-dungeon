# 어나더 마스터 전용 4성 4종 (12-08 밤): 금화 표창 · 거울 단검 · 균열 투창 · 행운의 마법 막대
#  items.png 46줄(0부터 45) 11~14칸 (MOD_WEAPON4+10 ~ +13). 원작 아이템 문법(icons3.py)
# 실행: python3 icons7.py [preview]
import sys
from PIL import Image
import icons3
import icons4
import icons6
from icons3 import build, A
from icons4 import g

icons3.PAL.update({'4': '#2a1840', '5': '#b46cff', '6': '#8ff0ff', '7': '#e3c4ff'})

# 금화 표창: 네 갈래 금빛 날, 가운데 구멍, 날마다 밝은 날끝
SHURIKEN = g(
 "................",
 "................",
 "................",
 ".......Y........",
 "......YG........",
 "......GGg.......",
 "...YGGGHGGg.....",
 "....gGHkHGGGY...",
 ".....gGGHGgg....",
 ".......gGg......",
 ".......Gg.......",
 ".......g........",
 "................",
)

# 거울 단검: 거울처럼 흰 날에 보랏빛 비친 줄, 작은 금 날밑, 검은 손잡이, 금 고리 폼멜
KNIFE = g(
 "................",
 "................",
 "..........W.....",
 ".........WS.....",
 "........W5L.....",
 ".......W5L......",
 "......W7L.......",
 ".....W5L........",
 "...G.LL.........",
 "....GG..........",
 "...kGG..........",
 "..kk..G.........",
 ".Gk.............",
 "G.G.............",
 ".G..............",
)

# 균열 투창: 가는 흑철 자루, 보랏빛 균열 결정 창끝, 하늘빛 반짝임
JAVELIN = g(
 "............6...",
 "...........757..",
 "..........75556.",
 ".........4555...",
 "........G457....",
 ".......kG.6.....",
 "......kK........",
 ".....kK.........",
 "....kK..........",
 "...kK...........",
 "..kK............",
 ".kK.............",
 ".G..............",
 "G...............",
)

# 행운의 마법 막대: 검은 막대에 금 띠, 끝에 금테 슬롯 릴 셋(빨강·금·빨강)
WAND = g(
 "..........GGGGG.",
 ".........GYRYRYG",
 ".........GHGHGHG",
 "..........GGGGG.",
 "..........kG....",
 ".........kk.....",
 "........kk......",
 ".......GG.......",
 "......kk........",
 ".....kk.........",
 "....kk..........",
 "...GG...........",
 "..kk............",
 ".kk.............",
 ".k..............",
)

ICONS = [SHURIKEN, KNIFE, JAVELIN, WAND]

if __name__ == '__main__':
    ims = [build(r) for r in ICONS]
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        out = Image.new('RGBA', (len(ims) * 18 + 2, 20), (58, 48, 40, 255))
        for i, im in enumerate(ims): out.alpha_composite(im, (2 + i * 18, 2))
        out.resize((out.width * 8, out.height * 8), Image.NEAREST).save('/tmp/icons7_preview.png'); print('preview')
    else:
        sheet = Image.open(A).convert('RGBA')
        for i, im in enumerate(ims):
            x, y = (10 + i) * 16, 45 * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        sheet.save(A); print('wrote', len(ims))
