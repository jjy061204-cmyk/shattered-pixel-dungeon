import numpy as np, cv2
from PIL import Image
def base(src, H=44, colors=40, pre=True, sat=1.25, gamma=0.85, sharp=1.6):
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getchannel('A').getbbox())
    a = np.array(im).astype(np.float32)
    rgb = a[..., :3]
    if pre:
        k = im.height / H
        bl = cv2.GaussianBlur(rgb, (0, 0), k*0.8)
        rgb = np.clip(rgb + (rgb - bl)*1.2, 0, 255)              # 원본 크기에서 국소 대비를 키움
        hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1]*sat, 0, 255)
        rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
        rgb = 255*np.power(rgb/255, gamma)                          # 어두운 옷을 조금 밝게
    w = int(round(im.width*H/im.height))
    al = a[..., 3]
    pm = rgb*(al[..., None]/255)
    pm = cv2.resize(pm, (w, H), interpolation=cv2.INTER_AREA)
    al2 = cv2.resize(al, (w, H), interpolation=cv2.INTER_AREA)
    rgb2 = pm/np.maximum(al2[..., None]/255, 1e-3)
    bl = cv2.GaussianBlur(rgb2, (0, 0), 0.7)
    rgb2 = np.clip(rgb2*sharp - bl*(sharp-1), 0, 255)
    mask = al2 > 120
    px = rgb2[mask].astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5)
    _, lab, cen = cv2.kmeans(px, colors, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    q = np.zeros_like(rgb2); q[mask] = cen[lab.ravel()]
    # 외톨이 점 정리: 상하좌우 이웃 넷과 모두 다르고 이웃 중 같은 색이 셋 이상이면 그 색으로
    for _ in range(2):
        qq = q.copy()
        for y in range(1, H-1):
            for x in range(1, w-1):
                if not mask[y, x]: continue
                nb = [tuple(q[y+dy, x+dx]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if mask[y+dy, x+dx]]
                if len(nb) < 4 or tuple(q[y, x]) in nb: continue
                from collections import Counter
                col, cnt = Counter(nb).most_common(1)[0]
                if cnt >= 2: qq[y, x] = col
        q = qq
    out = np.zeros((H+4, w+4, 4), np.uint8)
    out[2:2+H, 2:2+w, :3] = q; out[2:2+H, 2:2+w, 3] = np.where(mask, 255, 0)
    m = out[..., 3] > 0
    ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m
    out[ring] = (18, 12, 20, 255)
    return out
if __name__ == '__main__':
    pv = Image.new('RGBA', (60*6, 52), (56, 54, 62, 255))
    i = 0
    for src in ('/home/claude/work/splash2/col_src.png', '/home/claude/work/splash2/vamp_src.png'):
        for pre in (False, True):
            b = base(src, pre=pre); pv.alpha_composite(Image.fromarray(b), (i*60+4, 2)); i += 1
        b = base(src, pre=True, colors=56, gamma=0.75, sat=1.35, sharp=1.9); pv.alpha_composite(Image.fromarray(b), (i*60+4, 2)); i += 1
    pv.resize((pv.width*5, pv.height*5), Image.NEAREST).save('variants.png')
