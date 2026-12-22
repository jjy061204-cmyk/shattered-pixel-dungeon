# 제미나이 그림(1024x1024, 한 칸 16px, 64x64칸)을 칸 그대로 읽기
import os, sys
import numpy as np
from PIL import Image
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'gpt_legends'))
import down
def read(name):
    a = np.asarray(Image.open(os.path.join(HERE, name + '_src.png')).convert('RGB')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; bg = (r > 226) & (b > 226) & (g < 130) & (abs(r - b) < 22)      # 마젠타 바탕(과 그 위의 옅은 무늬)만
    c = a.shape[1] / 64; o = np.zeros((64, 64, 4), np.uint8)
    for j in range(64):
        for i in range(64):
            ya, yb, xa, xb = (int(round(v)) for v in ((j + .22) * c, (j + .78) * c, (i + .22) * c, (i + .78) * c))
            m = ~bg[ya:yb, xa:xb].reshape(-1); v = a[ya:yb, xa:xb].reshape(-1, 3)
            if m.mean() < .5: continue
            v = v[m]; q = v // 16; k = Counter(map(tuple, q)).most_common(1)[0][0]
            o[j, i, :3] = np.median(v[np.abs(q - k).max(1) <= 1], 0); o[j, i, 3] = 255
    return o
if __name__ == '__main__':
    from PIL import ImageDraw
    for n in sys.argv[1:]:
        s = Image.open(n + '_src.png').convert('RGB'); a = np.asarray(s).astype(int)
        g = np.abs(np.diff(a, axis=1)).sum(2).sum(0); print(n, s.size, '칸 경계', np.bincount((np.argsort(-g)[:150] + 1) % 16, minlength=16))
        o = read(n); k = 24; im = Image.new('RGB', (64 * k + 24, 64 * k + 24), (96, 96, 108)); d = ImageDraw.Draw(im)
        for y in range(64):
            for x in range(64):
                if o[y, x, 3]: d.rectangle([24 + x * k, 24 + y * k, 24 + x * k + k - 2, 24 + y * k + k - 2], fill=tuple(int(v) for v in o[y, x, :3]))
        for v in range(64):
            d.text((27 + v * k, 6), str(v), fill=(255, 255, 0)); d.text((4, 30 + v * k), str(v), fill=(255, 255, 0))
            if v % 5 == 0: d.line([24 + v * k - 1, 24, 24 + v * k - 1, 64 * k + 24], fill=(255, 255, 0)); d.line([24, 24 + v * k - 1, 64 * k + 24, 24 + v * k - 1], fill=(255, 255, 0))
        im.save('/home/claude/work/gem/g_%s.png' % n)
