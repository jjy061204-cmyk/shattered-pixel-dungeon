# 소환사 전용 유물 '계약의 인장' (items.png 53줄 11칸, ItemSpriteSheet.CONTRACT_SEAL 15x15)
#  2판(12-24 밤, 사용자 요청 '유물 칸에 끼는 문양 느낌'): 도장 모양을 버리고 둥근 문장 — 은빛 테 + 남빛 바탕 + 가운데 빛나는 네 갈래 별 문양 + 네 방위의 금 장식
#  python3 seal_icon.py [확인그림.png]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px3
from PIL import Image
from tome_icons import P, ROW, spec_of

SEAL = [
"......Y......",
"...SSY1YSS...",
"..SNNNYNNNS..",
".SNNvNoNvNNS.",
".SNvNNoNNvNS.",
"SYNNNoXoNNNYS",
"Y1YooX1XooY1Y",
"SYNNNoXoNNNYS",
".SNvNNoNNvNS.",
".SNNvNoNvNNS.",
"..SNNNYNNNS..",
"...SSY1YSS...",
"......Y......",
]

if __name__ == '__main__':
    assert all(len(r) == 13 for r in SEAL)
    im = px3.render(px3.parse(SEAL, 1, 1), spec_of(
        {'N': ((58, 54, 140),), 'Y': ((236, 190, 80), 'shine'), 'S': ((168, 176, 206), 'shine')},
        {'v': (128, 88, 220), 'o': (196, 152, 255), 'X': (232, 212, 255), '1': (255, 250, 240)}, glow='oXv1'), 15, 15)
    sheet = Image.open(P).convert('RGBA')
    cell = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); cell.alpha_composite(im, (0, 0))
    sheet.paste(cell, (10 * 16, ROW * 16)); sheet.save(P)
    if len(sys.argv) > 1:
        pv = Image.new('RGBA', (16 * 10 * 4, 160), (70, 66, 80, 255))
        for k, col in enumerate((5, 10, 0, 9)):   # 소환서·인장·주문서·결정
            c = sheet.crop((col * 16, ROW * 16, col * 16 + 16, ROW * 16 + 16))
            pv.alpha_composite(c.resize((160, 160), Image.NEAREST), (k * 160, 0))
        pv.save(sys.argv[1])
