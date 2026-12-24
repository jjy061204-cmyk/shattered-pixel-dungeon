# 영혼의 마법궁 이펙트 확인 그림: 게임 화면(5배 확대)을 오린 배경 위에 방향별 명중·치명타를 게임과 같은 겹치기(보통 + 빛 섞기)로 올림
#  python3 mock_arcane.py 배경.png 출력.png "[(x,y),…]" [각도…]   (좌표는 5배 전 칸, 각도마다 한 줄. 뒤집는 규칙은 ArcaneBowFX.aim과 같음)
import os, sys, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'; Z = 5
SH = {n: Image.open(A + 'effects/arcane_%s.png' % n).convert('RGBA') for n in ('hit', 'crit', 'shot')}; SZ = {'hit': 64, 'crit': 72, 'shot': 32}
def cell(name, f, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); a = math.degrees(math.atan2(abs(s), abs(c))); r = round(a / 5.625); z = SZ[name]
    im = SH[name].crop((f * z, r * z, f * z + z, r * z + z))
    if c < -1e-6: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if s < -1e-6: im = im.transpose(Image.FLIP_TOP_BOTTOM)
    return im
def put(bg, sp, cx, cy):
    sp = sp.resize((sp.width * Z, sp.height * Z), 0); lay = Image.new('RGBA', (bg.shape[1], bg.shape[0])); lay.paste(sp, (round(cx * Z - sp.width / 2), round(cy * Z - sp.height / 2))); l = np.asarray(lay).astype(float); a = l[..., 3:] / 255
    return np.minimum(255, bg * (1 - a) + 2 * l[..., :3] * a)
if __name__ == '__main__':
    bg = Image.open(sys.argv[1]).convert('RGB'); pts = eval(sys.argv[3]); degs = [float(d) for d in sys.argv[4:]] or [0, 180, 90, 45]; fr = [0, 1, 2, 3, 4, 6, 8]
    o = Image.new('RGB', (bg.width * len(fr), bg.height * len(degs)))
    for j, d in enumerate(degs):
        for i, f in enumerate(fr):
            a = np.asarray(bg).astype(float)
            for k, (x, y) in enumerate(pts): a = put(a, cell('crit' if k else 'hit', f, d), x, y)
            o.paste(Image.fromarray(a.astype(np.uint8)), (i * bg.width, j * bg.height))
    o.save(sys.argv[2])
