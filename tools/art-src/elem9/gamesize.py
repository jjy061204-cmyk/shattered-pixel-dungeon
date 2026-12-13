# 게임 속 크기(약 1/2.3)로 줄여 다른 영웅과 나란히 보기
import sys, numpy as np
from PIL import Image
import down as D
def game(imgs, path, s=28, k=6):
    o = Image.new('RGBA', (len(imgs) * (s * k + 4), s * k + 2), (60, 54, 58, 255))
    for i, im in enumerate(imgs):
        o.alpha_composite(Image.fromarray(im).resize((s, s), Image.LANCZOS).resize((s * k, s * k), Image.NEAREST), (i * (s * k + 4), 1))
    o.save(path)
if __name__ == '__main__':
    import build as B
    o = np.load('base.npy')
    game(D.others() + [D.ring(o, B.LINE)], sys.argv[1] if len(sys.argv) > 1 else '/tmp/elem9_game.png')
