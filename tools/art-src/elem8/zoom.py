# 64칸 그림의 일부를 크게 + 칸 번호로 보기
import sys, numpy as np
from PIL import Image, ImageDraw
def zoom(a, box, path, k=24, bg=(110, 106, 118)):
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1]
    W, H = (x1 - x0) * k, (y1 - y0) * k
    o = Image.new('RGBA', (W + 24, H + 24), bg + (255,))
    o.alpha_composite(Image.fromarray(sub).resize((W, H), Image.NEAREST), (24, 24))
    d = ImageDraw.Draw(o)
    for i in range(x1 - x0 + 1):
        d.line([(24 + i * k, 24), (24 + i * k, H + 24)], fill=(255, 255, 255, 60))
        if i < x1 - x0: d.text((26 + i * k, 6), str(x0 + i), fill=(255, 255, 255, 255))
    for j in range(y1 - y0 + 1):
        d.line([(24, 24 + j * k), (W + 24, 24 + j * k)], fill=(255, 255, 255, 60))
        if j < y1 - y0: d.text((2, 28 + j * k), str(y0 + j), fill=(255, 255, 255, 255))
    o.save(path)
if __name__ == '__main__':
    zoom(np.load(sys.argv[1]), tuple(int(v) for v in sys.argv[2].split(',')), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 24)
