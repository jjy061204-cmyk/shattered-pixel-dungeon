# 정령사 시작화면: 숲속 샘터 배경(400x225 도트 → 2배) + 캐릭터 그림
import sys, math, random
sys.path.insert(0, '/home/claude/work/col2'); sys.path.insert(0, '/home/claude/work/splash2')
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
import pix
from pix import m_poly, m_ell, m_line, Canvas, c, smooth_noise, quantize, W, H, SS
from bgs import finish, compose

def elem_bg():
    yy, xx = np.mgrid[0:H, 0:W]/SS
    img = np.zeros((H, W, 3)); img[:] = c((14, 26, 22))
    d = np.hypot((xx-400)/340, (yy-150)/260)
    img += c((70, 120, 80))[None, None, :]*(np.clip(1-d, 0, 1)**1.4)[..., None]
    cv = Canvas(img)
    # 먼 숲: 옅은 나무줄기 여러 겹
    rng = random.Random(3)
    for layer, (col, n, w0, a) in enumerate((((60, 96, 70), 14, 10, 0.55), ((40, 70, 50), 10, 16, 0.8))):
        for i in range(n):
            x = rng.uniform(150, 650); w = w0*rng.uniform(0.7, 1.3)
            if abs(x - 400) < 70 + layer*40: continue
            trunk = m_poly([(x-w, 380), (x+w, 380), (x+w*0.7, -10), (x-w*0.7, -10)])
            cv.img = cv.img*(1 - a*trunk)[..., None] + c(col)[None, None, :]*(a*trunk)[..., None]
    # 위에서 내려오는 빛줄기
    for i in range(5):
        x0 = 300 + i*45
        beam = ndi.gaussian_filter(m_poly([(x0, -10), (x0+16, -10), (x0+70, 430), (x0+30, 430)]), 7*SS)
        cv.img += c((200, 240, 170))[None, None, :]*(beam*0.11)[..., None]
    # 양쪽 큰 고목 (뿌리와 이끼)
    for side in (-1, 1):
        def mx(x): return x if side < 0 else 800 - x
        pts = [(mx(-20), -10), (mx(150), -10)]
        for yv in range(0, 400, 20):
            pts.append((mx(150 - 24*math.sin(yv/90) + (12 if yv > 300 else 0) + max(0, yv-320)*0.9), yv))
        pts += [(mx(260), 410), (mx(-20), 410)]
        trunk = m_poly(pts)
        cv.part(trunk, (96, 74, 56), bulge=22, amb=0.36, kd=0.85, tex=0.08, seed=30+side)
        for j in range(7):
            fx = 20 + j*18
            cv.stroke([(mx(fx), 0), (mx(fx + 8), 200), (mx(fx + 4 + j*3), 400)], 2.5, (40, 28, 22), 0.55, blur=1.2)
        moss = trunk * np.clip(smooth_noise(5*SS, 1.2, 40+side) - 0.25 + (1 - yy/420)*0.0 + np.clip((yy-250)/300, 0, 0.4), 0, 1)
        cv.img = cv.img*(1 - 0.45*moss)[..., None] + c((96, 150, 64))[None, None, :]*(0.45*moss)[..., None]
        # 늘어진 덩굴과 잎
        for k in range(4):
            x0 = 160 + k*30
            path = [(mx(x0 + 6*math.sin(t/30 + k)), t) for t in range(-10, 120 + k*35, 10)]
            cv.stroke(path, 2.0, (60, 110, 50), 0.9, blur=0.6)
            for (px, py) in path[2::2]:
                cv.part(m_ell(px + (4 if (py//10) % 2 else -4), py, 5, 3, 30 if (py//10) % 2 else -30), (100, 170, 70), bulge=3, amb=0.5)
    # 위쪽 잎 그늘
    canopy = np.clip(smooth_noise(14*SS, 1.0, 7)*1.3 + 0.2 - yy/200, 0, 1)
    cv.img = cv.img*(1 - 0.75*canopy)[..., None] + c((30, 60, 36))[None, None, :]*(0.75*canopy)[..., None]
    # 바닥: 풀밭과 가운데 맑은 샘
    floor = yy > 372
    fl = np.zeros((H, W, 3)); t = np.clip((yy-372)/80, 0, 1)
    fl[:] = c((54, 96, 46)); fl *= (0.75 + 0.5*t)[..., None]
    fl *= (1 + smooth_noise(4*SS, 0.16, 12))[..., None]
    pond = ((xx-400)/250)**2 + ((yy-432)/30)**2 < 1
    water = np.zeros((H, W, 3)); water[:] = c((70, 150, 170))
    water *= (0.75 + 0.35*np.sin(xx/9 + yy/3)*0.3 + 0.3*t)[..., None]
    water += c((220, 250, 255))[None, None, :]*(np.exp(-((xx-400)/160)**2 - ((yy-428)/8)**2)*0.35)[..., None]
    fl = np.where(pond[..., None], water, fl)
    rim = np.abs(((xx-400)/250)**2 + ((yy-432)/30)**2 - 1) < 0.07
    fl = np.where(rim[..., None], c((120, 120, 100))[None, None, :], fl)
    cv.img = np.where(floor[..., None], fl, cv.img)
    # 풀잎
    for i in range(140):
        gx = rng.uniform(0, 800)
        if abs(gx - 400) < 230: 
            if rng.random() < 0.8: continue
        gy = rng.uniform(380, 452); h = rng.uniform(10, 26)
        cv.stroke([(gx, gy), (gx + rng.uniform(-6, 6), gy - h)], 1.6, (90 + rng.randint(0, 40), 160, 70), 0.9, blur=0.4)
    # 정령 빛: 물(푸른), 바람·자연(초록), 불(주황)
    for i in range(26):
        col = ((130, 210, 255), (170, 255, 140), (255, 170, 80), (220, 255, 220))[i % 4]
        x = rng.uniform(60, 740); y = rng.uniform(60, 400)
        if abs(x - 400) < 110 and y > 80: x += 200 if x > 400 else -200
        cv.glow(x, y, rng.uniform(14, 28), col, 0.45)
        cv.put(m_ell(x, y, 1.6, 1.6), c((255, 255, 240)))
    img = finish(cv.img, (220, 255, 200), 9)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

if __name__ == '__main__':
    src = np.array(Image.open('src.png').convert('RGBA'))
    rgb = src[..., :3].astype(int)
    light = rgb.min(2) >= 236
    lab, _ = ndi.label(light)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    src[np.isin(lab, list(border)), 3] = 0
    Image.fromarray(src).save('elem_src_cut.png')
    compose(elem_bg(), 'elem_src_cut.png', 'elementalist_splash.png', height=420, feet=440)
