# 『이차원 소환서』(items.png 53줄 6칸, SUMMON_TOME 15x15)와 시공의 결정 1~4성(53줄 7~10칸, TIME_CRYSTAL 12x14) 그림
#  px3 재질 엔진으로 칠함. 소환서: 짙은 남보랏빛 가죽 표지 + 금 걸쇠·모서리 + 가운데 차원 균열(보랏빛 소용돌이) + 오른쪽 책장
#  결정: 별이 높을수록 크고 빛깔이 바뀜 (1성 옅은 청록 조각 · 2성 청록 쌍결정 · 3성 보랏빛 무리 · 4성 무지갯빛 큰 결정)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px3
from PIL import Image

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'items.png')
ROW = 52

TOME = [
"...............",
"..YNNNNNNNNNY..",
".SNNNNNNNNNNNP.",
".SNNNNvvvNNNNP.",
".SYNNvVVVvNNNP.",
".SYNvVoooVvNNP.",
".SNNvVoXoVvNNP.",
".SYNvVoooVvNNP.",
".SYNNvVVVvNNNP.",
".SNNNNvvvNNNNP.",
".SNNNNNNNNNNNP.",
".SYNNNNNNNNNYP.",
"..ppppppppppp..",
"...............",
"...............",
]
CRYSTALS = [
[  # 1성
"............",
"............",
"............",
"............",
"......A.....",
".....AAa....",
".....AAa....",
"....AAAaa...",
"....AAAaa...",
"....AAAaa...",
".....AAa....",
"......a.....",
"............",
"............",
],
[  # 2성
"............",
"............",
"............",
"......A.....",
".....AAa....",
"..B..AAa....",
".BBb.AAaa...",
".BBbAAAaa...",
".BBbAAAaa...",
"..BbAAAaa...",
"...b.AAa....",
"......a.....",
"............",
"............",
],
[  # 3성
"............",
"............",
".....A......",
"....AAa.....",
"....AAa..C..",
"..B.AAaaCCc.",
".BBbAAAaCCc.",
".BBbAAAaCCc.",
".BBbAAAaaCc.",
"..BbAAAaa...",
"...bbAAa....",
"......a.....",
"............",
"............",
],
[  # 4성
"............",
"......A.....",
".....AAa....",
".....AAa....",
"..B.AAAaa.C.",
".BBbAAAaaCCc",
".BBbAAAaaCCc",
".BBbAAAaaCCc",
".BBbAAAaaCCc",
"..BbAAAaa.Cc",
"...bbAAaa...",
"....bbAa....",
".....ba.....",
"............",
],
]
CRY_COL = [
  {'A': (170, 236, 240), 'B': (150, 220, 230), 'C': (150, 220, 230)},
  {'A': (90, 214, 210), 'B': (120, 190, 240), 'C': (120, 190, 240)},
  {'A': (170, 120, 250), 'B': (110, 160, 250), 'C': (230, 140, 240)},
  {'A': (250, 214, 120), 'B': (170, 120, 250), 'C': (120, 220, 250)},
]

def spec_of(mat, fix=None, glow=''):
    m = dict(px3.LIB); m.update(mat)
    f = dict(px3.FIX); f.update(fix or {})
    return dict(mat=m, fix=f, glow=glow)

def main(preview=None):
    sheet = Image.open(P).convert('RGBA')
    tome = spec_of({'N': ((54, 50, 120),), 'S': ((34, 30, 80),), 'Y': ((236, 194, 84), 'shine'), 'P': ((236, 226, 200),),
                    'p': ((212, 200, 172),), 'V': ((150, 96, 230),)},
                   {'v': (110, 70, 200), 'o': (200, 150, 255), 'X': (255, 246, 255)}, glow='oX')
    im = px3.render(px3.parse(TOME), tome, 15, 15)
    cells = [im]
    for k, g in enumerate(CRYSTALS):
        c = CRY_COL[k]
        sp = spec_of({'A': (c['A'], 'shine'), 'a': (tuple(int(v * 0.78) for v in c['A']), 'shine'),
                      'B': (c['B'], 'shine'), 'b': (tuple(int(v * 0.78) for v in c['B']), 'shine'),
                      'C': (c['C'], 'shine'), 'c': (tuple(int(v * 0.78) for v in c['C']), 'shine')})
        cells.append(px3.render(px3.parse(g), sp, 12, 14))
    for i, im in enumerate(cells):
        col = 5 + i
        cell = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); cell.alpha_composite(im, (0, 0))
        sheet.paste(cell, (col * 16, ROW * 16))
    sheet.save(P)
    if preview:
        pv = Image.new('RGBA', (5 * 16 * 8 + 20, 16 * 8 + 10), (70, 66, 80, 255))
        for i, im in enumerate(cells):
            pv.alpha_composite(im.resize((im.width * 8, im.height * 8), Image.NEAREST), (5 + i * 130, 5))
        pv.save(preview)
    print('saved')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
