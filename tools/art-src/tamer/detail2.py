import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
from warp3m import build, paint, MATS, RAMP
from detail import smooth, outline2
from post import big
LINE = (30, 17, 25)
GROUP = {'hatcloth': 'hat', 'hatband': 'band', 'lens': 'band', 'brass': None, 'hair': 'hair', 'skin': 'skin', 'shirt': 'shirt',
         'tie': None, 'coat': 'coat', 'leather': 'leather', 'capsule': None, 'glow': None, 'boot': 'boot', 'sock': 'sock', 'line': 'line'}
def boundary_lines(M, img):
    lum = img[..., :3].astype(float) @ np.array([0.3, 0.59, 0.11])
    mark = np.zeros((64, 64), bool)
    for y in range(64):
        for x in range(64):
            if M[y, x] <= 0: continue
            g = GROUP[MATS[M[y, x]]]
            if g is None: continue
            for dx, dy in ((1, 0), (0, 1)):
                X, Y = x + dx, y + dy
                if X >= 64 or Y >= 64 or M[Y, X] <= 0: continue
                h = GROUP[MATS[M[Y, X]]]
                if h is None or h == g: continue
                if {g, h} == {'skin', 'hair'} and y >= 19: continue   # 얼굴 둘레는 눈 손질 때 따로
                # 어두운 쪽에 선
                if lum[y, x] <= lum[Y, X]: mark[y, x] = True
                else: mark[Y, X] = True
    return mark
def highlight(M, T, img):
    """재질 덩어리의 윗면(위 칸이 다른 재질·빈칸)은 한 단계 밝게: 형태가 또렷해짐"""
    o = img.copy()
    for y in range(1, 64):
        for x in range(64):
            m = M[y, x]
            if m <= 0: continue
            n = MATS[m]
            if n not in ('coat', 'hatcloth', 'hair', 'boot', 'leather'): continue
            if M[y - 1, x] != m:
                ramp = RAMP[n]; rl = ramp @ np.array([0.3, 0.59, 0.11])
                cur = int(np.abs(rl - (o[y, x, :3].astype(float) @ np.array([0.3, 0.59, 0.11]))).argmin())
                o[y, x, :3] = ramp[min(len(ramp) - 1, cur + 1)]
    return o
def make(th=0.55, con=1.3, lines=True, hl=True):
    M, T = build(line_th=th, bx_bot=0.052)
    M, T = smooth(M, T)
    img = paint(M, T, con)
    img[M == 0, :3] = LINE
    if hl: img = highlight(M, T, img)
    if lines:
        mk = boundary_lines(M, img)
        img[mk & (img[..., 3] > 0), :3] = LINE
    return M, T, img
if __name__ == '__main__':
    outs = []
    for th, con, ln, hl in ((0.55, 1.3, True, False), (0.55, 1.3, True, True), (0.45, 1.35, True, True)):
        M, T, img = make(th, con, ln, hl)
        outs.append(outline2(img))
    v = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0, 0, 64, 64)))
    W = Image.new('RGBA', (4 * 404, 404), (226, 226, 232, 255))
    for i, f in enumerate([v] + outs): W.alpha_composite(big(f), (i * 404, 0))
    W.save('cmp_detail2.png')
    big(outs[1], 10).save('d2_big.png')
