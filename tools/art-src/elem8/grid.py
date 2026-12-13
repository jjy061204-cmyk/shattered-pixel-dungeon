# 64칸 그림을 크게 + 8칸 격자·번호로 보기
import sys, numpy as np
from PIL import Image, ImageDraw
def grid(a, path, k=12, bg=(110, 106, 118)):
    W = 64 * k + 20
    o = Image.new('RGBA', (W, W), bg + (255,))
    o.alpha_composite(Image.fromarray(a).resize((64 * k, 64 * k), Image.NEAREST), (20, 20))
    d = ImageDraw.Draw(o)
    for i in range(0, 65, 4):
        c = (255, 255, 255, 110) if i % 8 == 0 else (255, 255, 255, 40)
        d.line([(20 + i * k, 20), (20 + i * k, W)], fill=c); d.line([(20, 20 + i * k), (W, 20 + i * k)], fill=c)
        if i % 8 == 0 and i < 64:
            d.text((22 + i * k, 4), str(i), fill=(255, 255, 255, 255)); d.text((2, 22 + i * k), str(i), fill=(255, 255, 255, 255))
    o.save(path)
if __name__ == '__main__':
    grid(np.load(sys.argv[1]), sys.argv[2])
