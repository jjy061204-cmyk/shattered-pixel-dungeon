# 정령사 시작화면: 귀족 저택의 응접실 (와인빛 다마스크 벽지·나무 징두리 판·햇살 드는 아치 창·초록 벨벳 커튼·샹들리에·체크무늬 대리석 바닥)
import sys, math, random
sys.path.insert(0, '/home/claude/work/col2'); sys.path.insert(0, '/home/claude/work/splash2')
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
import pix
from pix import m_poly, m_ell, m_line, Canvas, c, smooth_noise, quantize, W, H, SS
from bgs import finish, compose

def mansion_bg():
    yy, xx = np.mgrid[0:H, 0:W]/SS
    img = np.zeros((H, W, 3)); img[:] = c((104, 36, 50))
    # 다마스크 무늬: 마름모 격자 속 꽃 모양
    u = (xx % 48) - 24; v = (yy % 64) - 32
    u2 = ((xx + 24) % 48) - 24; v2 = ((yy + 32) % 64) - 32
    def motif(u, v):
        r = np.hypot(u/1.0, v/1.35)
        petal = (np.abs(np.cos(np.arctan2(v, u)*3)) * 9 + 4) > r
        stem = (np.abs(u) < 1.6) & (np.abs(v) < 16)
        return (petal | stem) & (r < 14)
    pat = motif(u, v) | (np.hypot(u2, v2) < 3.2)
    img = np.where(pat[..., None], c((150, 70, 64))[None, None, :], img)
    img *= (1 + smooth_noise(30*SS, 0.10, 2))[..., None]
    cv = Canvas(img)
    # 징두리 판 (호두나무)
    wains = (yy > 292) & (yy <= 384)
    wood = np.zeros((H, W, 3)); wood[:] = c((78, 46, 34)); wood *= (1 + smooth_noise(3*SS, 0.12, 5))[..., None]
    cv.img = np.where(wains[..., None], wood, cv.img)
    for x0 in range(-20, 820, 110):
        if 250 < x0 + 50 < 550: continue
        outer = m_poly([(x0 + 8, 310), (x0 + 100, 310), (x0 + 100, 372), (x0 + 8, 372)])
        inner = m_poly([(x0 + 16, 318), (x0 + 92, 318), (x0 + 92, 364), (x0 + 16, 364)])
        cv.part(np.clip(outer - inner, 0, 1), (104, 64, 44), bulge=3, amb=0.4, kd=0.7)
    cv.part(m_poly([(-10, 286), (810, 286), (810, 296), (-10, 296)]), (196, 150, 74), bulge=4, spec=0.5)   # 금빛 몰딩
    cv.part(m_poly([(-10, 0), (810, 0), (810, 14), (-10, 14)]), (186, 142, 72), bulge=4, spec=0.4)        # 천장 몰딩
    # 가운데 아치 창 (햇살 드는 정원)
    def arch(x0, x1, ybase, ytop, n=40):
        cx = (x0 + x1)/2; w = (x1 - x0)/2; pts = [(x0, ybase)]
        for i in range(n + 1):
            t = math.pi*(1 - i/n); pts.append((cx + w*math.cos(t), ytop + w - w*math.sin(t)))
        pts.append((x1, ybase)); return pts
    outer = m_poly(arch(282, 518, 386, 30))
    inner = m_poly(arch(298, 502, 378, 46))
    cv.part(np.clip(outer - inner, 0, 1), (232, 222, 200), bulge=6, amb=0.5, kd=0.6, spec=0.3)
    sky = np.zeros((H, W, 3)); t = np.clip((yy - 46)/300, 0, 1)
    sky[:] = c((150, 200, 240)); sky = sky*(1.08 - 0.25*t)[..., None]
    sky += c((255, 250, 220))[None, None, :]*np.exp(-((xx - 440)/90)**2 - ((yy - 110)/70)**2)[..., None]*0.55
    trees = (yy > 230 + 18*np.sin(xx/23) + 10*np.sin(xx/9))
    sky = np.where(trees[..., None], c((70, 130, 70))[None, None, :]*(1 + smooth_noise(4*SS, 0.18, 8))[..., None], sky)
    hedge = yy > 320
    sky = np.where(hedge[..., None], c((96, 150, 80))[None, None, :]*(1 + smooth_noise(3*SS, 0.12, 9))[..., None], sky)
    cv.put(inner, sky)
    lead = np.zeros((H, W))
    for x in (366, 434):
        lead = np.maximum(lead, m_poly([(x - 3, 40), (x + 3, 40), (x + 3, 380), (x - 3, 380)]))
    for y in (150, 240, 310):
        lead = np.maximum(lead, m_poly([(290, y - 3), (510, y - 3), (510, y + 3), (290, y + 3)]))
    cv.part(lead*inner, (236, 228, 210), bulge=2, amb=0.55, kd=0.5)
    # 햇살 줄기
    for i in range(4):
        x0 = 316 + i*52
        beam = ndi.gaussian_filter(m_poly([(x0, 60), (x0 + 22, 60), (x0 + 120, 450), (x0 + 60, 450)]), 7*SS)
        cv.img += c((255, 236, 180))[None, None, :]*(beam*0.12)[..., None]
    # 초록 벨벳 커튼과 금빛 술
    for side in (-1, 1):
        def mx(x): return x if side < 0 else 800 - x
        pts = [(mx(236), 4), (mx(312), 4)]
        for yv in range(0, 410, 18):
            narrow = 28*math.exp(-((yv - 220)/70)**2)
            pts.append((mx(312 - narrow + 4*math.sin(yv/30)), yv))
        pts += [(mx(296), 410), (mx(222), 410)]
        cur = m_poly(pts)
        cv.part(cur, (40, 96, 62), bulge=14, amb=0.32, kd=0.85, tex=0.05, seed=30 + side)
        for j in range(4):
            fx = 246 + j*16
            cv.stroke([(mx(fx), 4), (mx(fx + 4), 200), (mx(fx - 2), 408)], 3, (20, 54, 34), 0.6, blur=1.2)
        cv.stroke([(mx(250), 214), (mx(292), 222)], 4, (214, 168, 72))
        cv.part(m_ell(mx(284), 236, 6, 11), (214, 168, 72), bulge=4, spec=0.5)
    # 커튼 위 주름 덮개
    val = m_poly([(226, 4), (574, 4), (574, 34)] + [(574 - i*29, 34 + 12*(i % 2)) for i in range(13)] + [(226, 34)])
    cv.part(val, (36, 88, 56), bulge=8, amb=0.35, kd=0.8)
    cv.stroke([(226, 32), (574, 32)], 3, (214, 168, 72))
    # 양쪽 벽의 금빛 액자 초상화와 촛대
    for side in (-1, 1):
        def mx(x): return x if side < 0 else 800 - x
        fx0, fx1 = sorted((mx(64), mx(184)))
        frame = m_poly([(fx0, 70), (fx1, 70), (fx1, 236), (fx0, 236)])
        canvas_ = m_poly([(fx0 + 12, 82), (fx1 - 12, 82), (fx1 - 12, 224), (fx0 + 12, 224)])
        cv.part(np.clip(frame - canvas_, 0, 1), (206, 160, 72), bulge=6, spec=0.6)
        # 액자 속 풍경화 (노을 하늘·언덕·나무)
        pc = np.zeros((H, W, 3)); tt = np.clip((yy - 82)/142, 0, 1)
        pc[:] = c((236, 190, 140)); pc = pc*(1 - 0.35*tt)[..., None] + c((120, 140, 190))[None, None, :]*(0.35*(1 - tt))[..., None]
        hill = yy > 176 + 12*np.sin((xx - fx0)/14 + side)
        pc = np.where(hill[..., None], c((78, 110, 62))[None, None, :]*(1 + smooth_noise(4*SS, 0.15, 50 + side))[..., None], pc)
        cv.put(canvas_, pc)
        cx = (fx0 + fx1)/2 + 14*side
        cv.part(m_poly([(cx - 2, 190), (cx + 2, 190), (cx + 2, 160), (cx - 2, 160)])*canvas_, (70, 50, 36), bulge=1)
        cv.part(m_ell(cx, 150, 13, 15)*canvas_, (60, 96, 52), bulge=5, amb=0.4)
        cv.img = cv.img*(1 - 0.12*canvas_)[..., None]   # 오래된 그림처럼 살짝 어둡게
        bx = mx(214)
        cv.part(m_poly([(bx - 3, 200), (bx + 3, 200), (bx + 3, 170), (bx - 3, 170)]), (200, 156, 74), bulge=3, spec=0.5)
        cv.part(m_poly([(bx - 14, 172), (bx + 14, 172), (bx + 14, 177), (bx - 14, 177)]), (200, 156, 74), bulge=3, spec=0.5)
        for ccx in (bx - 10, bx + 10):
            cv.part(m_poly([(ccx - 2.5, 172), (ccx + 2.5, 172), (ccx + 2.5, 156), (ccx - 2.5, 156)]), (240, 232, 214), bulge=2)
            cv.put(m_ell(ccx, 151, 2.2, 4.4), c((255, 214, 120)))
            cv.glow(ccx, 150, 34, (255, 170, 90), 0.32)
    # 샹들리에
    cv.stroke([(400, 0), (400, 34)], 3, (200, 156, 74))
    cv.part(m_ell(400, 50, 46, 10), (206, 160, 72), bulge=6, spec=0.6)
    for i in range(7):
        cx = 400 + (i - 3)*15
        cv.part(m_ell(cx, 62, 2.5, 6), (230, 240, 255), bulge=2, spec=0.8)   # 수정 장식
    for i in range(5):
        cx = 400 + (i - 2)*21
        cv.part(m_poly([(cx - 2.5, 42), (cx + 2.5, 42), (cx + 2.5, 30), (cx - 2.5, 30)]), (240, 232, 214), bulge=2)
        cv.put(m_ell(cx, 26, 2.2, 4.2), c((255, 214, 120)))
        cv.glow(cx, 26, 40, (255, 190, 110), 0.3)
    cv.glow(400, 46, 160, (255, 200, 130), 0.12)
    # 체크무늬 대리석 바닥 (원근)
    floor = yy > 384
    z = 1.0/np.maximum(yy - 330, 1)
    U = (xx - 400)*z*2.2; V = z*900
    chk = ((np.floor(U) + np.floor(V)) % 2 == 0)
    fl = np.where(chk[..., None], c((226, 214, 192))[None, None, :], c((112, 72, 70))[None, None, :])
    fl = fl*(1 + smooth_noise(5*SS, 0.08, 12))[..., None]
    t = np.clip((yy - 384)/66, 0, 1)
    fl = fl*(0.72 + 0.4*t)[..., None]
    runner = np.abs(xx - 400) < 64 + (yy - 384)*1.9
    fl = np.where(runner[..., None], c((120, 30, 44))[None, None, :]*(0.8 + 0.35*t)[..., None], fl)
    edge = np.abs(np.abs(xx - 400) - (60 + (yy - 384)*1.9)) < 2.4
    fl = np.where((edge & floor)[..., None], c((214, 170, 80))[None, None, :], fl)
    fl += c((255, 236, 180))[None, None, :]*np.exp(-((xx - 400)/120)**2 - ((yy - 410)/26)**2)[..., None]*0.25
    cv.img = np.where(floor[..., None], fl, cv.img)
    img = finish(cv.img, (255, 220, 150), 7)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

if __name__ == '__main__':
    compose(mansion_bg(), 'elem_src_cut.png', 'elementalist_splash.png', height=350, feet=440)
