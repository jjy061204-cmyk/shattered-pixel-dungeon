# 소환사의 보관함 아이템 그림 (items.png 53줄 4칸, ItemSpriteSheet.SUMMON_VAULT 14x13)
#  남색 함에 금테·금 띠·자물쇠, 뚜껑에 보랏빛으로 빛나는 소환진 (px3 재질 엔진으로 칠함)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px3
from PIL import Image

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'items.png')
ROW, COL = 52, 3

VAULT = [
"..............",
"..YNNNNNNNNY..",
".YNNNvvvvNNNY.",
".NNNvNNNNvNNN.",
".NNNvNooNvNNN.",
".NNNNvvvvNNNN.",
".YYYYYLLYYYYY.",
".BBYBBLKBBYBB.",
".BBYBBBBBBYBB.",
".BBYBBBBBBYBB.",
".BBYBBBBBBYBB.",
".yyyyyyyyyyyy.",
"..............",
]

def main(preview=None):
    spec = dict(mat={'N': ((58, 72, 150),), 'B': ((44, 54, 120),), 'Y': ((236, 194, 84), 'shine'),
                     'y': ((206, 160, 70), 'shine'), 'L': ((246, 214, 110), 'shine')},
                fix={'v': (176, 120, 255), 'o': (236, 214, 255), 'K': (30, 22, 40)}, glow='vo')
    m = dict(px3.LIB); m.update(spec['mat']); spec['mat'] = m
    f = dict(px3.FIX); f.update(spec['fix']); spec['fix'] = f
    im = px3.render(px3.parse(VAULT), spec, 14, 13)
    sheet = Image.open(P).convert('RGBA')
    cell = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); cell.alpha_composite(im, (0, 0))
    sheet.paste(cell, (COL * 16, ROW * 16))
    sheet.save(P)
    if preview: cell.resize((128, 128), Image.NEAREST).save(preview)
    print('saved')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
