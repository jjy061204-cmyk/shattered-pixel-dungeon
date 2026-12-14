# 미리보기: 두 겹 테두리 + 지팡이를 붙인 대기 모습을 다른 영웅들과 나란히 (크게 / 던전 안 크기 흉내)
import os, sys, math
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import art14
S = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
K2, RING = (40, 26, 30), (16, 10, 18)
def ring(img):
    a = img[..., 3] > 0
    r1 = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img = img.copy(); img[r1] = K2 + (255,)
    r2 = ndi.binary_dilation(a | r1, np.ones((3, 3))) & ~(a | r1)
    img[r2] = RING + (255,); return img
def staff(img, gx=49, gy=37):
    W, WL, WD = (190, 128, 66), (226, 172, 104), (96, 58, 32)
    a = math.radians(4)
    for i in range(-27, 27):
        x = int(round(gx + math.sin(a) * -i)); y = gy + i
        if 0 <= y < 64:
            if not (47 <= x <= 51 and 35 <= y <= 38):
                img[y, x] = WL + (255,) if i % 6 == 2 else W + (255,)
                if x + 1 < 64: img[y, x + 1] = WD + (255,)
    return img
def ours(path=None):
    m, l = art14.load(); return ring(staff(art14.render(m, l)))
def frame0(name):
    return np.array(Image.open(os.path.join(S, name)).convert('RGBA'))[:, :64]
def sheet(imgs, out, Z=5, game=False):
    W = Image.new('RGBA', (len(imgs) * (64 * Z + 8), 64 * Z), (70, 68, 80, 255))
    for i, a in enumerate(imgs):
        im = Image.fromarray(a)
        if game:
            bg = Image.new('RGBA', (64, 64), (54, 50, 46, 255)); bg.alpha_composite(im)
            im = bg.resize((45, 45), Image.BILINEAR).resize((64 * Z, 64 * Z), Image.NEAREST)
        else:
            im = im.resize((64 * Z, 64 * Z), Image.NEAREST)
        W.alpha_composite(im, (i * (64 * Z + 8), 0))
    W.save(out)
if __name__ == '__main__':
    imgs = [frame0('vampire_hd.png'), frame0('gambler_hd.png'), ours(), frame0('tamer_hd.png')]
    sheet(imgs, '/tmp/e14/pv.png', 5)
    sheet(imgs, '/tmp/e14/pvg.png', 5, game=True)
