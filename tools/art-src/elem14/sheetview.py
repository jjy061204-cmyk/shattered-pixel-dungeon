# 동작 시트 보기: 프레임들을 줄 맞춰 크게
import sys, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'elementalist_hd.png')
def view(frames, out, Z=3, per=10, bg=(54, 50, 46)):
    S = np.array(Image.open(OUT).convert('RGBA'))
    n = len(frames); rows = (n + per - 1) // per
    W = Image.new('RGBA', (per * 64 * Z, rows * 64 * Z), bg + (255,))
    for i, f in enumerate(frames):
        im = Image.fromarray(S[:, f * 64:(f + 1) * 64]).resize((64 * Z, 64 * Z), Image.NEAREST)
        W.alpha_composite(im, ((i % per) * 64 * Z, (i // per) * 64 * Z))
    W.save(out)
if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    view(list(range(a, b)), sys.argv[3] if len(sys.argv) > 3 else '/tmp/e14/sheet.png')
