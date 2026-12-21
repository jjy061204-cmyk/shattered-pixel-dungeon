# 소환수 시트를 모두 만들어 sprites/summons/<이름>.png 로 씀 + 확인용 모음
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'summons')
GLOW = {'G': (255, 250, 210), 'g': (255, 214, 130)}

def all_specs():
    specs = {}
    for mod in ('tier1', 'tier2', 'tier3', 'tier4', 'tier5'):
        try: m = __import__(mod)
        except ImportError: continue
        specs.update(m.SPECS)
    return specs

def main(preview=None):
    os.makedirs(OUT, exist_ok=True)
    sheets = []
    for name, s in all_specs().items():
        for k in ('A', 'B', 'C'):
            if k in s:
                for i, r in enumerate(s[k]):
                    if len(r) != s['W']: print('WARN', name, k, i, len(r))
        pal = dict(GLOW); pal.update(s['pal']); s = dict(s); s['pal'] = pal
        sh = px.build(s)
        sh.save(os.path.join(OUT, name + '.png'))
        sheets.append((name, sh))
    if preview:
        k = 4
        W = max(sh.width for _, sh in sheets) * k + 10
        Hh = sum(sh.height * k + 6 for _, sh in sheets) + 6
        pv = Image.new('RGBA', (W, Hh), (70, 66, 80, 255)); y = 4
        for _, sh in sheets:
            pv.alpha_composite(sh.resize((sh.width * k, sh.height * k), Image.NEAREST), (5, y)); y += sh.height * k + 6
        pv.save(preview)
    print(len(sheets), 'sheets')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
