# 시작화면용 캐릭터 오려 내기 (12-14)
#  - 정령사: 사용자가 준 GPT 그림(연회색 단색 배경) → elem_cut.png
#  - 테이머: 지금 splashes/tamer.png(어두운 단색 그러데이션 배경)에서 배경을 추정해 오려 냄 → tamer_cut.png
#  - 도박사: ../gambler/cut.png 그대로, 마스터: 그것을 master_recolor.gold로 금빛으로 → master_cut.png
# 실행: python3 cut.py <GPT 정령사 그림 경로>
import sys, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
sys.path.insert(0, '../another')
ROOT = '../../../core/src/main/assets/'

def fill_small_holes(m, maxsize):
    holes = ndi.binary_fill_holes(m) & ~m
    lab, n = ndi.label(holes)
    if n == 0: return m
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    small = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s <= maxsize])
    return m | small

def matte(img, bg, t0, t1, keep_big=True, holes=None):
    """배경과의 색 차이로 알파를 만들고(부드러운 경계), 배경색을 빼서 전경색을 되살림"""
    I = img.astype(np.float32); B = bg.astype(np.float32)
    d = np.sqrt(((I - B)**2).sum(2))
    a = np.clip((d - t0)/(t1 - t0), 0, 1)
    if keep_big:
        core = a > 0.5
        lab, n = ndi.label(ndi.binary_dilation(core, iterations=6))
        sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
        keep = np.zeros_like(core)
        for i, s in enumerate(sizes):
            if s > 400: keep |= lab == i + 1
        a = a*keep
    # 속은 꽉 채움 (배경색과 비슷한 색이 안쪽에 있어도 구멍 나지 않게)
    solid = ndi.binary_fill_holes(a > 0.5) if holes is None else fill_small_holes(a > 0.5, holes)
    solid = ndi.binary_erosion(solid, iterations=2)
    a = np.where(solid, 1.0, a)
    aa = np.maximum(a, 1e-3)[..., None]
    F = np.clip((I - (1 - a[..., None])*B)/aa, 0, 255)
    out = np.dstack([F, a*255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')

def elem(path):
    im = np.array(Image.open(path).convert('RGB'))
    bg = np.zeros_like(im); bg[:] = np.median(np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3)]), 0)
    out = matte(im, bg, 10, 34, keep_big=False)
    a = np.array(out)[..., 3]
    # 테두리 쪽 잡티 없앰
    lab, n = ndi.label(a > 20)
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    o = np.array(out)
    for i, s in enumerate(sizes):
        if s < 60: o[lab == i + 1, 3] = 0
    o[o[..., 3] < 24, 3] = 0
    Image.fromarray(o).save('elem_cut.png'); print('elem_cut', Image.fromarray(o).getbbox())

def tamer():
    im = np.array(Image.open(ROOT + 'splashes/tamer.png').convert('RGB'))
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32)
    # 인물: 윤곽선이 많은 곳을 메워 덩어리로
    edge = cv2.Canny(im, 30, 90) > 0
    blob = ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_dilation(edge, iterations=3), iterations=8))
    lab, n = ndi.label(blob)
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    fig = lab == (np.argmax(sizes) + 1)
    # 그 둘레 배경을 매끈하게 메워 배경 추정
    mask = ndi.binary_dilation(fig, iterations=10).astype(np.uint8)*255
    small = cv2.resize(im, (200, 112), interpolation=cv2.INTER_AREA)
    msmall = cv2.resize(mask, (200, 112), interpolation=cv2.INTER_NEAREST)
    bgs = cv2.inpaint(small, msmall, 12, cv2.INPAINT_TELEA)
    bgs = cv2.GaussianBlur(bgs, (0, 0), 3)
    bg = cv2.resize(bgs, (800, 450), interpolation=cv2.INTER_CUBIC)
    out = matte(im, bg, 20, 21, holes=40)   # 픽셀 그림이라 경계를 또렷하게 (흐린 빛무리는 합성 때 다시 그림)
    o = np.array(out)
    # 배경 + 푸른 빛무리(포획구·등불) 또는 그림자로 설명되는 픽셀은 배경으로
    I = im.astype(np.float32); B = bg.astype(np.float32)
    G = np.array([70, 160, 255], np.float32)
    t = np.clip(((I - B)*G).sum(2)/(G*G).sum(), 0, None)
    res = np.sqrt(((I - B - t[..., None]*G)**2).sum(2))
    glowbg = (res < 14) & (t > 0.02)
    # 그림자: 배경을 어둡게 한 색 (아래쪽 발밑만)
    yy = np.mgrid[0:450, 0:800][0]
    k = (I*B).sum(2)/np.maximum((B*B).sum(2), 1)
    res2 = np.sqrt(((I - k[..., None]*B)**2).sum(2))
    shadow = (res2 < 6) & (k > 0.25) & (k < 0.95) & (yy > 415)
    o[glowbg | shadow, 3] = 0
    keep = o[..., 3] > 0
    keep = ndi.binary_opening(keep, iterations=1) | ndi.binary_erosion(keep, iterations=0)
    # 인물 덩어리 + 둘레(빛무리)만
    near = ndi.binary_dilation(fig, iterations=14)
    o[..., 3] = np.where(near, o[..., 3], 0)
    Image.fromarray(o).save('tamer_cut.png'); print('tamer_cut', Image.fromarray(o).getbbox())

def gambler_master():
    from master_recolor import gold
    im = Image.open('../gambler/cut.png').convert('RGBA')
    im.save('gambler_cut.png')
    px = im.load(); cache = {}
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0: continue
            k = (r, g, b)
            if k not in cache: cache[k] = gold(r, g, b)
            if cache[k]: px[x, y] = cache[k] + (a,)
    im.save('master_cut.png'); print('master_cut')

if __name__ == '__main__':
    elem(sys.argv[1]); tamer(); gambler_master()
