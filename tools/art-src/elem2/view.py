exec(open('retouch.py').read().split("if __name__ == '__main__':")[0])
from PIL import Image
import numpy as np, cv2, sys
fr = np.array(Image.open(sys.argv[1])); fr = retouch(fr)
Image.fromarray(fr).save(sys.argv[2].replace('.png', '_raw.png'))
a = fr[..., 3] > 0
ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
v = fr.copy(); v[ring] = (16, 10, 18, 255)
bg = Image.new('RGBA', (64, 64), (70, 66, 80, 255)); bg.alpha_composite(Image.fromarray(v))
big = bg.resize((640, 640), Image.NEAREST)
s = Image.new('RGBA', (640 + 138, 640), (70, 66, 80, 255)); s.paste(big, (0, 0)); s.paste(bg.resize((128, 128), Image.NEAREST), (650, 0)); s.paste(bg, (650, 140))
s.save(sys.argv[2])
