# 원본 그림의 얼굴을 줄일 때, 칸마다 '눈에 띄는 색'(속눈썹의 검정, 눈동자의 녹색, 반짝임의 흰색, 입의 붉은색)이
# 일정 비율 이상 있으면 그 색을 고르는 방식 → 평균을 내서 눈이 흐려지는 것을 막음 (손으로 찍지 않고 원본에서 바로 뽑음)
import numpy as np, cv2
from PIL import Image
F = 64
o = np.array(Image.open('/home/claude/work/elem2/src.png')).astype(np.float32)
al = o[..., 3] / 255.0
ys, xs = np.where(al > 0.5); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
rgb = o[Y0:Y1, X0:X1, :3]; al = al[Y0:Y1, X0:X1]
H = 60; k = rgb.shape[0] / H; W = int(round(rgb.shape[1] / k)); ox, oy = (F - W)//2, F - 1 - H
hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
lum = rgb[..., 0]*0.3 + rgb[..., 1]*0.59 + rgb[..., 2]*0.11
# 특징 색 종류
LASH = (lum < 70)
IRIS = (hsv[..., 0] >= 35) & (hsv[..., 0] <= 90) & (hsv[..., 1] > 60) & (lum > 60) & (lum < 200)
SHINE = (lum > 238) & (hsv[..., 1] < 25)
MOUTH = ((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 110) & (lum < 170)
def face(x0, x1, y0, y1, thr):
    out = {}
    for Y in range(y0, y1):
        for X in range(x0, x1):
            sy0 = int((Y - oy)*k); sy1 = int((Y - oy + 1)*k); sx0 = int((X - ox)*k); sx1 = int((X - ox + 1)*k)
            blk = slice(sy0, sy1), slice(sx0, sx1)
            n = (sy1 - sy0)*(sx1 - sx0)
            choice = None
            for name, mask, t in (('mouth', MOUTH, thr['mouth']), ('shine', SHINE, thr['shine']), ('iris', IRIS, thr['iris']), ('lash', LASH, thr['lash'])):
                f = mask[blk].mean()
                if f >= t:
                    c = np.median(rgb[blk][mask[blk]], 0)
                    choice = (name, c); break
            out[(X, Y)] = choice
    return out
if __name__ == '__main__':
    base = np.array(Image.open('/home/claude/work/elem3/elementalist_hd.png'))[:, :64].copy()
    area = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_AREA)
    variants = []
    for thr in ({'mouth': 0.25, 'shine': 0.18, 'iris': 0.30, 'lash': 0.40},
                {'mouth': 0.20, 'shine': 0.12, 'iris': 0.22, 'lash': 0.32},
                {'mouth': 0.15, 'shine': 0.10, 'iris': 0.18, 'lash': 0.28}):
        fr = base.copy()
        # 얼굴 피부 부분은 원본 평균색으로 다시 깔고 (예전 손질 지움), 특징 색만 골라 얹음
        for Y in range(16, 24):
            for X in range(28, 41):
                fr[Y, X, :3] = np.clip(area[Y - oy, X - ox], 0, 255)
        for (X, Y), ch in face(28, 41, 16, 24, thr).items():
            if ch: fr[Y, X, :3] = np.clip(ch[1], 0, 255)
        variants.append(fr)
    Z = 16
    src_face = Image.fromarray(o[..., :3].astype(np.uint8)).crop((int(X0 + (26-ox)*k), int(Y0 + (13-oy)*k), int(X0 + (43-ox)*k), int(Y0 + (26-oy)*k))).resize((17*Z, 13*Z), Image.LANCZOS)
    row = [src_face, Image.fromarray(base).crop((26, 13, 43, 26)).resize((17*Z, 13*Z), Image.NEAREST)]
    for i, v in enumerate(variants):
        Image.fromarray(v).save(f'sal{i}.png')
        row.append(Image.fromarray(v).crop((26, 13, 43, 26)).resize((17*Z, 13*Z), Image.NEAREST))
    out = Image.new('RGB', (len(row)*(17*Z + 6), 13*Z), (0, 0, 0))
    for i, r in enumerate(row): out.paste(r.convert('RGB'), (i*(17*Z + 6), 0))
    out.save('sal_cands.png')
    # 실제 크기 비교
    out2 = Image.new('RGBA', (64*3*4 + 30, 64*3), (61, 59, 72, 255))
    for i, v in enumerate([base] + variants):
        out2.alpha_composite(Image.fromarray(v).resize((192, 192), Image.NEAREST), (i*(192 + 10), 0))
    out2.save('sal_3x.png')
