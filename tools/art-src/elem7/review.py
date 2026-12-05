import json, sys
from PIL import Image
s = Image.open('elementalist_hd.png'); F = 64
idx = json.load(open('index.json'))
names = sys.argv[1].split(',')
Z = int(sys.argv[2]) if len(sys.argv) > 2 else 3
fr = [i for n in names for i in idx[n]]
cols = min(len(fr), int(sys.argv[3]) if len(sys.argv) > 3 else 8); rows = (len(fr) + cols - 1)//cols
out = Image.new('RGBA', (cols*F*Z, rows*F*Z), (61, 59, 72, 255))
for k, i in enumerate(fr):
    out.alpha_composite(s.crop((i*F, 0, i*F + F, F)).resize((F*Z, F*Z), Image.NEAREST), ((k % cols)*F*Z, (k//cols)*F*Z))
out.save('rv_' + '_'.join(names) + '.png'); print('rv_' + '_'.join(names) + '.png')
