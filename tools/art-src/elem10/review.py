# 시트의 동작을 크게 펼쳐 보기: python3 review.py idle,blink [배율] [한 줄 칸 수] [저장 경로]
import json, sys, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
s = Image.open(os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'elementalist_hd.png')); F = 64
idx = json.load(open(os.path.join(HERE, 'index.json')))
names = sys.argv[1].split(',')
Z = int(sys.argv[2]) if len(sys.argv) > 2 else 3
fr = [i for n in names for i in idx[n]]
cols = min(len(fr), int(sys.argv[3]) if len(sys.argv) > 3 else 8); rows = (len(fr) + cols - 1) // cols
out = Image.new('RGBA', (cols * F * Z, rows * F * Z), (61, 59, 72, 255))
for k, i in enumerate(fr):
    out.alpha_composite(s.crop((i * F, 0, i * F + F, F)).resize((F * Z, F * Z), Image.NEAREST), ((k % cols) * F * Z, (k // cols) * F * Z))
path = sys.argv[4] if len(sys.argv) > 4 else '/tmp/elem9_rv_' + '_'.join(names) + '.png'
out.save(path); print(path)
