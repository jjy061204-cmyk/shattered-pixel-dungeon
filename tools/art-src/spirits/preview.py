import sys, importlib
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/work/spirits')

def show(modname, size, out, scale=4, frames=None):
    mod = importlib.import_module(modname)
    fr = mod.row()
    idx = frames if frames is not None else range(len(fr))
    idx = list(idx)
    cols = min(12, len(idx)); rows = (len(idx)+cols-1)//cols
    pv = Image.new('RGBA', (cols*size*scale, rows*size*scale), (52, 56, 64, 255))
    for n, i in enumerate(idx):
        im = Image.fromarray(fr[i], 'RGBA').resize((size*scale, size*scale), Image.NEAREST)
        pv.alpha_composite(im, ((n % cols)*size*scale, (n//cols)*size*scale))
    pv.save(out)

if __name__ == '__main__':
    show(sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
