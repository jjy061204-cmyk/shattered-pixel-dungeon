# 소환사 전용 유물 '계약의 인장' (items.png 53줄 11칸, ItemSpriteSheet.CONTRACT_SEAL 14x16)
#  소환서와 한 벌: 짙은 남빛 돌 도장 + 금 고리·테 + 가운데 차원 균열(보랏빛) + 아래 빛나는 인면
#  python3 seal_icon.py [확인그림.png]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px3
from PIL import Image
from tome_icons import P, ROW, spec_of

SEAL = [
"..............",
".....YYYY.....",
".....Y..Y.....",
".....YYYY.....",
".....NNNN.....",
"......NN......",
".....NNNN.....",
"...YYYYYYYY...",
"..NNNNNNNNNN..",
"..NNNvoovNNN..",
"..NNNoXXoNNN..",
"..NNNvoovNNN..",
"..YYYYYYYYYY..",
"...VVVVVVVV...",
"..............",
"..............",
]

if __name__ == '__main__':
    assert all(len(r) == 14 for r in SEAL)
    im = px3.render(px3.parse(SEAL), spec_of(
        {'N': ((62, 58, 136),), 'Y': ((236, 194, 84), 'shine'), 'V': ((150, 96, 230), 'shine')},
        {'v': (110, 70, 200), 'o': (200, 150, 255), 'X': (255, 246, 255)}, glow='oX'), 14, 16)
    sheet = Image.open(P).convert('RGBA')
    cell = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); cell.alpha_composite(im, (0, 0))
    sheet.paste(cell, (10 * 16, ROW * 16)); sheet.save(P)
    if len(sys.argv) > 1:
        pv = Image.new('RGBA', (16 * 10 * 4, 160), (70, 66, 80, 255))
        for k, col in enumerate((5, 10, 0, 9)):   # 소환서·인장·주문서·결정
            c = sheet.crop((col * 16, ROW * 16, col * 16 + 16, ROW * 16 + 16))
            pv.alpha_composite(c.resize((160, 160), Image.NEAREST), (k * 160, 0))
        pv.save(sys.argv[1])
