# native.py 확인용 확대 그림: python3 zoom.py 이름 출력.png 프레임…
import sys, numpy as np
from PIL import Image
import native
st, m = native.build(sys.argv[1]); fr = [int(v) for v in sys.argv[3:]]; k = 8; n, h, w = st.shape[:3]; c = 4
im = Image.new('RGBA', (w * k * c, h * k * ((len(fr) + c - 1) // c)), (62, 58, 72, 255))
for i, f in enumerate(fr): im.alpha_composite(Image.fromarray(st[f]).resize((w * k, h * k), 0), ((i % c) * w * k, (i // c) * h * k))
if im.width > 2400: im = im.resize((im.width * 5 // 8, im.height * 5 // 8), Image.BOX)
im.convert('RGB').save(sys.argv[2])
