# 마법 기사 시작화면: 달빛 드는 별빛 기사단의 홀 (남빛 돌벽·고딕 아치 창 너머 별밤과 초승달·별 보석 문장 깃발·바닥의 마법진)
import sys, math, random
sys.path.insert(0, '/home/claude/work/col2'); sys.path.insert(0, '/home/claude/work/splash2')
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
from pix import m_poly, m_ell, m_line, Canvas, c, smooth_noise, quantize, W, H, SS
from bgs import finish, compose

def hall_bg():
    yy, xx = np.mgrid[0:H, 0:W]/SS
    img = np.zeros((H, W, 3)); img[:] = c((30, 30, 62))
    # 돌벽 (엇갈린 돌 블록)
    by = (yy % 36); row = (yy // 36).astype(int); bx = ((xx + (row % 2)*30) % 60)
    mortar = (by < 2.5) | (bx < 2.5)
    img = np.where(mortar[..., None], c((18, 18, 40))[None, None, :], img)
    img *= (1 + smooth_noise(6*SS, 0.14, 3))[..., None]
    cv = Canvas(img)
    # 가운데 고딕 아치 창
    def gothic(x0, x1, ybase, ytop, n=30):
        cx = (x0 + x1)/2; w = x1 - x0; pts = [(x0, ybase)]
        for i in range(n + 1):           # 왼쪽 호: 오른쪽 끝을 중심으로
            t = math.pi - (math.pi/3)*i/n; pts.append((x1 + w*math.cos(t), ytop + w*math.sin(math.pi/3) - w*math.sin(t)))
        for i in range(n + 1):           # 오른쪽 호
            t = (math.pi/3) - (math.pi/3)*i/n; pts.append((x0 + w*math.cos(t), ytop + w*math.sin(math.pi/3) - w*math.sin(t)))
        pts.append((x1, ybase)); return pts
    outer = m_poly(gothic(276, 524, 392, 16)); inner = m_poly(gothic(292, 508, 384, 34))
    cv.part(np.clip(outer - inner, 0, 1), (120, 124, 170), bulge=6, amb=0.45, kd=0.65, spec=0.3)
    sky = np.zeros((H, W, 3)); t = np.clip((yy - 30)/360, 0, 1)
    sky[:] = c((26, 34, 92)); sky = sky*(1.0 + 0.6*t)[..., None]
    rnd = random.Random(7)
    for i in range(120):
        sx, sy = rnd.uniform(292, 508), rnd.uniform(40, 360); r = rnd.uniform(0.6, 1.5)
        sky += c((235, 235, 255))[None, None, :]*np.exp(-((xx - sx)**2 + (yy - sy)**2)/(r**2))[..., None]*rnd.uniform(0.5, 1.0)
    moon = (np.hypot(xx - 440, yy - 96) < 30) & ~(np.hypot(xx - 454, yy - 86) < 26)
    sky = np.where(moon[..., None], c((250, 246, 226))[None, None, :], sky)
    sky += c((200, 210, 255))[None, None, :]*np.exp(-(np.hypot(xx - 440, yy - 96)/70)**2)[..., None]*0.25
    cv.put(inner, sky)
    lead = np.zeros((H, W))
    for x in (364, 436):
        lead = np.maximum(lead, m_poly([(x - 3, 40), (x + 3, 40), (x + 3, 384), (x - 3, 384)]))
    for y in (150, 250, 320):
        lead = np.maximum(lead, m_poly([(290, y - 3), (510, y - 3), (510, y + 3), (290, y + 3)]))
    cv.part(lead*inner, (150, 156, 200), bulge=2, amb=0.55, kd=0.5)
    # 달빛 줄기
    for i in range(3):
        x0 = 330 + i*60
        beam = ndi.gaussian_filter(m_poly([(x0, 60), (x0 + 26, 60), (x0 + 90, 450), (x0 + 30, 450)]), 7*SS)
        cv.img += c((190, 200, 255))[None, None, :]*(beam*0.10)[..., None]
    # 별 보석 문장 깃발 (양옆)
    for side in (-1, 1):
        def mx(x): return x if side < 0 else 800 - x
        cv.part(m_poly([(mx(120), 20), (mx(132), 20), (mx(132), 30), (mx(120), 30)]), (200, 170, 90), bulge=3, spec=0.5)
        ban = m_poly([(mx(100), 26), (mx(206), 26), (mx(206), 300), (mx(153), 270), (mx(100), 300)])
        cv.part(ban, (40, 56, 140), bulge=12, amb=0.35, kd=0.8, tex=0.04, seed=40 + side)
        trim = np.clip(ban - m_poly([(mx(106), 26), (mx(200), 26), (mx(200), 292), (mx(153), 263), (mx(106), 292)]), 0, 1)
        cv.part(trim, (206, 176, 96), bulge=2, spec=0.5)
        # 별 보석 문장
        cx, cy = mx(153), 130
        star = np.zeros((H, W))
        pts = []
        for k in range(8):
            r = 34 if k % 2 == 0 else 12
            a = -math.pi/2 + k*math.pi/4
            pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
        cv.part(m_poly(pts), (214, 186, 110), bulge=5, spec=0.6)
        cv.part(m_ell(cx, cy, 9, 11), (70, 120, 255), bulge=6, spec=0.9)
        cv.glow(cx, cy, 30, (120, 160, 255), 0.25)
    # 바닥: 윤이 나는 어두운 돌 + 희미한 마법진
    floor = yy > 392
    fl = np.zeros((H, W, 3)); fl[:] = c((34, 32, 66)); fl *= (1 + smooth_noise(4*SS, 0.10, 11))[..., None]
    fl += c((120, 130, 220))[None, None, :]*np.exp(-((xx - 400)/120)**2 - ((yy - 400)/30)**2)[..., None]*0.25
    cv.img = np.where(floor[..., None], fl, cv.img)
    cv.part(m_poly([(-10, 388), (810, 388), (810, 396), (-10, 396)]), (90, 92, 140), bulge=3, spec=0.3)
    ring = np.zeros((H, W))
    for rr in (150, 118):
        e = np.abs(np.hypot((xx - 400)/rr, (yy - 438)/(rr*0.16)) - 1) < 0.035
        ring = np.maximum(ring, e.astype(float))
    ring = ndi.gaussian_filter(ring*floor, 0.6)
    cv.img += c((170, 140, 255))[None, None, :]*(ring*0.8)[..., None]
    img = finish(cv.img, (200, 190, 255), 21)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

if __name__ == '__main__':
    compose(hall_bg(), 'full.png', 'magic_knight_splash.png', height=360, feet=442)
