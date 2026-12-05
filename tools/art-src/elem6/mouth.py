# 입: 원본 그림에서 입이 있는 칸(35,21)(36,21)과 그 아래 칸을 원본 픽셀로 다시 계산 (손으로 고른 색 없음)
#  - 입 칸: 그 칸 안 원본의 입술 색 평균과 피부 색 평균을 섞음 (입이 차지한 만큼보다 조금 진하게)
#  - 아래 칸: 그 칸 안 원본 피부 픽셀 평균 (지난번 한 줄 아래에 잘못 찍힌 빨간 입 제거)
import numpy as np, cv2
from PIL import Image
o = np.array(Image.open('/home/claude/work/elem2/src.png')).astype(np.float32)
rgb = o[..., :3]; al = o[..., 3]/255
X0, Y0, k = 225, 377, 14.1833
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
lum = r*0.3 + g*0.59 + b*0.11
hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(float)
mouth = (((hsv[..., 0] > 165) | (hsv[..., 0] < 4)) & (hsv[..., 1] > 90) & (lum > 60) & (lum < 190))
skin = (lum >= 170) & ~mouth
def cell(gx, gy):
    x0 = int(round(X0 + (gx-8)*k)); x1 = int(round(X0 + (gx-7)*k)); y0 = int(round(Y0 + (gy-3)*k)); y1 = int(round(Y0 + (gy-2)*k))
    return (slice(y0, y1), slice(x0, x1))
f = np.array(Image.open('/home/claude/work/elem5/frame0.png'))
new = f.copy()
for gx in (35, 36):
    sl = cell(gx, 21)
    mc = rgb[sl][mouth[sl]].mean(0); sc = rgb[sl][skin[sl]].mean(0)
    frac = mouth[sl].mean()
    w = min(1.0, frac*2.2)            # 입이 칸의 1/4쯤이면 절반 넘게 입 색
    new[21, gx, :3] = np.clip(mc*w + sc*(1 - w), 0, 255)
    print('mouth cell', gx, 'frac %.2f' % frac, new[21, gx, :3])
for gx in (35, 36):
    sl = cell(gx, 22)
    new[22, gx, :3] = np.clip(rgb[sl][skin[sl]].mean(0), 0, 255)
    print('skin cell', gx, new[22, gx, :3])
Image.fromarray(new).save('frame0_mouth.png')
from PIL import ImageDraw
Z = 26; gx0, gx1, gy0, gy1 = 27, 42, 15, 25
src = Image.open('/home/claude/work/elem2/src.png').convert('RGBA')
crop = src.crop((int(X0 + (gx0-8)*k), int(Y0 + (gy0-3)*k), int(X0 + (gx1-8)*k), int(Y0 + (gy1-3)*k)))
bg = Image.new('RGBA', crop.size, (61, 59, 72, 255)); bg.alpha_composite(crop); A = bg.resize(((gx1-gx0)*Z, (gy1-gy0)*Z), Image.LANCZOS)
def z(a):
    im = Image.fromarray(a).crop((gx0, gy0, gx1, gy1)); bb = Image.new('RGBA', im.size, (61, 59, 72, 255)); bb.alpha_composite(im); return bb.resize(A.size, Image.NEAREST)
out = Image.new('RGBA', (A.width*3 + 20, A.height), (0, 0, 0, 255))
out.paste(A, (0, 0)); out.paste(z(f), (A.width + 10, 0)); out.paste(z(new), (A.width*2 + 20, 0)); out.save('mouth_check.png')
small = Image.new('RGBA', (64*3*2 + 10, 64*3), (61, 59, 72, 255))
small.alpha_composite(Image.fromarray(f).resize((192, 192), Image.NEAREST), (0, 0)); small.alpha_composite(Image.fromarray(new).resize((192, 192), Image.NEAREST), (202, 0))
small.save('mouth_small.png')
