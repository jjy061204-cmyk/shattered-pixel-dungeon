# 에너지 음료 캔 (12-26, 사용자 요청: 본스터를 지우고 상표가 떠오르지 않는 일반 음료로) → items.png 33줄 3칸, 10x15
#   python3 energy_drink.py [확인.png] [write]
import os, sys
from PIL import Image
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/sprites/items.png')
PAL = {'.': None, 'k': (24, 18, 26), 'K': (58, 34, 22), 'l': (232, 238, 244), 'm': (176, 186, 200), 'n': (112, 122, 142),
       'a': (255, 240, 150), 'b': (255, 208, 64), 'c': (240, 164, 32), 'd': (196, 112, 24), 'e': (142, 72, 24), 'w': (255, 255, 255), 'v': (74, 44, 108), 'u': (112, 72, 156)}
CAN = ['..kkkkkk..', '.kllmmnnk.', 'kmkkkkknnk', 'kabbbccdek', 'kabbcvvdek', 'kabbvvcdek', 'kabvvccdek', 'kavvvvvdek', 'kabbcvudek', 'kabbvucdek', 'kabbuccdek', 'kabbbccdek', 'kwllmmmnnk', '.kmmnnnnk.', '..kkkkkk..']
def main():
    im = Image.open(S).convert('RGBA'); x0, y0 = 32, 32 * 16
    for y in range(16):
        for x in range(16):
            c = PAL[CAN[y][x]] if y < len(CAN) and x < len(CAN[y]) else None
            im.putpixel((x0 + x, y0 + y), c + (255,) if c else (0, 0, 0, 0))
    out = next((a for a in sys.argv[1:] if a.endswith('.png')), None)
    if out:
        o = Image.new('RGBA', (256, 64), (112, 112, 108, 255)); o.alpha_composite(im.crop((0, y0, 256, y0 + 64))); o.resize((256 * 6, 64 * 6), 0).save(out)
    if 'write' in sys.argv: im.save(S)
main()
