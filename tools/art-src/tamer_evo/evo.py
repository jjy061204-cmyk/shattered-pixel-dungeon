"""테이머 진화형 시트 만들기 → sprites/evolved/<이름>.png (한 줄, 원래 몬스터와 같은 장 차례)
 python3 evo.py [write] [확인.png] [이름…]"""
import sys, os
from px import *
import forms1
MODS = [forms1]
try:
    import forms2; MODS.append(forms2)
except ImportError: pass
FORMS = {f.__name__: f for m in MODS for f in m.ALL}

if __name__ == '__main__':
    a = sys.argv[1:]; write = 'write' in a; png = [x for x in a if x.endswith('.png')]; names = [x for x in a if x in FORMS] or list(FORMS)
    rows = []
    for n in names:
        fr, w, hh, ox, oy = FORMS[n](); im, lost = sheet(fr, w, hh, ox, oy); print(n, (w, hh), len(fr), 'lost', lost); rows.append((n, im, w))
        if write:
            os.makedirs(os.path.join(SPR, 'evolved'), exist_ok=True); im.save(os.path.join(SPR, 'evolved', n + '.png'))
    if png:
        from PIL import ImageDraw
        z = 5; W = max(im.width + im.width // w * 2 for _, im, w in rows) * z; H = sum(im.height * z + 12 for _, im, _ in rows)
        o = Image.new('RGB', (W, H), (74, 72, 66)); d = ImageDraw.Draw(o); y = 0
        for n, im, w in rows:
            d.text((2, y), n, fill=(255, 255, 130))
            for i in range(im.width // w):
                fr = im.crop((i * w, 0, i * w + w, im.height)).resize((w * z, im.height * z), Image.NEAREST); o.paste(fr, (i * (w + 2) * z, y + 10), fr)
            y += im.height * z + 12
        o.save(png[0]); print(o.size)
