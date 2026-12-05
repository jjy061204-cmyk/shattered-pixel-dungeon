# 시작화면 배경 두 장 (400x225 도트 → 2배) + 캐릭터 그림 합성
import sys, math, random
sys.path.insert(0, '/home/claude/work/col2')
import numpy as np, cv2
from scipy import ndimage as ndi
import pix
from pix import m_poly, m_ell, m_line, Canvas, c, smooth_noise, quantize, W, H, SS
from PIL import Image

def finish(img, dust_col, seed):
    yy, xx = np.mgrid[0:H, 0:W]/SS
    r = random.Random(seed)
    for i in range(80):
        x, y = r.uniform(30, 770), r.uniform(20, 400)
        rad = r.uniform(0.6, 1.4)
        img = img + c(dust_col)[None, None, :]*np.exp(-((xx-x)**2 + (yy-y)**2)/(rad**2))[..., None]*r.uniform(0.15, 0.45)
    v = np.hypot((xx-400)/460, (yy-225)/300)
    img = img*np.clip(1.25 - v*0.9, 0.35, 1)[..., None]
    return np.clip(img, 0, 1)

def collector_bg():
    bg, relics = pix.background()
    img = finish(bg, (170, 230, 255), 4)
    # 등불의 따뜻한 빛
    yy, xx = np.mgrid[0:H, 0:W]/SS
    for lx in (262, 538):
        img = img + c((255, 150, 70))[None, None, :]*(np.exp(-(np.hypot(xx-lx, yy-170)/150)**2)*0.16)[..., None]
    return quantize(np.clip(img, 0, 1), 64, None, 10)

def vampire_bg():
    yy, xx = np.mgrid[0:H, 0:W]/SS
    img = np.zeros((H, W, 3)); img[:] = c((20, 14, 24))
    d = np.hypot((xx-400)/320, (yy-170)/240)
    img += c((60, 40, 80))[None, None, :]*(np.clip(1-d, 0, 1)**1.5)[..., None]
    cv = Canvas(img)
    # 돌벽
    stone = np.zeros((H, W))
    for row in range(0, 30):
        y0 = 18*row; off = (row % 2)*26
        for col in range(-1, 18):
            x0 = col*52 + off
            m = np.zeros((H, W), np.uint8)
            cv2.rectangle(m, (int((x0+2)*SS), int((y0+2)*SS)), (int((x0+50)*SS), int((y0+16)*SS)), 255, -1)
            stone = np.maximum(stone, m/255.0*(0.75 + 0.5*random.Random(row*77+col).random()))
    cv.img *= (0.55 + 0.45*stone)[..., None]
    cv.img *= (1 + smooth_noise(4*SS, 0.10, 3) + smooth_noise(20*SS, 0.12, 4))[..., None]
    # 큰 고딕 창: 뾰족한 아치
    def pointed(x0, x1, ybase, ytop, n=30):
        cx = (x0+x1)/2; w = (x1-x0)/2; pts = [(x0, ybase)]
        for i in range(n+1):
            t = i/n; pts.append((x0 + w*t, ybase - (ybase-ytop)*math.sin(t*math.pi/2)**0.7))
        for i in range(n+1):
            t = i/n; pts.append((cx + w*t, ytop + (ybase-ytop)*(1-math.cos(t*math.pi/2)**0.7)))
        pts.append((x1, ybase))
        return pts
    outer = m_poly(pointed(244, 556, 384, 10) + [(556, 384), (244, 384)])
    inner = m_poly(pointed(262, 538, 376, 32) + [(538, 376), (262, 376)])
    cv.part(np.clip(outer-inner, 0, 1), (72, 64, 82), bulge=8, amb=0.3, kd=0.7, tex=0.12, seed=5)
    sky = np.zeros((H, W, 3)); t = np.clip((yy-40)/330, 0, 1)
    sky[:] = c((90, 80, 150)); sky = sky*(1.05 - 0.55*t)[..., None]
    moon_d = np.hypot(xx-492, yy-118)
    sky += c((240, 230, 255))[None, None, :]*(np.exp(-(moon_d/70)**2)*0.5)[..., None]
    sky = np.where((moon_d < 34)[..., None], c((236, 230, 246))[None, None, :]*(1 - 0.08*smooth_noise(6*SS, 1, 9))[..., None], sky)
    # 먼 성 실루엣
    castle = m_poly([(262, 376), (262, 300), (290, 300), (290, 262), (304, 248), (318, 262), (318, 310), (372, 310), (372, 280),
                     (400, 280), (400, 240), (412, 226), (424, 240), (424, 300), (480, 300), (480, 266), (494, 254), (508, 266),
                     (508, 320), (538, 320), (538, 376)])
    sky = sky*(1 - 0.7*castle)[..., None] + c((30, 20, 40))[None, None, :]*(0.7*castle)[..., None]
    cv.put(inner, sky)
    # 창살 (세로 두 줄, 가로 세 줄, 위쪽 둥근 장식)
    lead = np.zeros((H, W))
    for x in (354, 446):
        lead = np.maximum(lead, m_poly([(x-3, 50), (x+3, 50), (x+3, 376), (x-3, 376)]))
    for y in (150, 240, 310):
        lead = np.maximum(lead, m_poly([(262, y-3), (538, y-3), (538, y+3), (262, y+3)]))
    lead = np.maximum(lead, np.clip(m_ell(400, 96, 36, 36) - m_ell(400, 96, 31, 31), 0, 1))
    lead *= inner
    cv.part(lead, (50, 40, 60), bulge=3, amb=0.3, kd=0.7, edge_dark=0.1)
    # 달빛 줄기
    for i in range(4):
        x0 = 280 + i*60
        beam = ndi.gaussian_filter(m_poly([(x0, 60), (x0+18, 60), (x0+90, 430), (x0+40, 430)]), 6*SS)
        cv.img += c((170, 150, 230))[None, None, :]*(beam*0.10)[..., None]
    # 붉은 커튼 (양쪽)
    for side in (-1, 1):
        def mx(x): return x if side < 0 else 800 - x
        for k, (x0, x1) in enumerate(((80, 160), (120, 236))):
            pts = [(mx(x0), -10), (mx(x1), -10)]
            for yv in range(0, 430, 20):
                sway = 10*math.sin(yv/40 + k)
                pts.append((mx(x1 + sway - yv*0.08), yv))
            pts += [(mx(x1 - 40), 430), (mx(x0 - 20), 430)]
            cur = m_poly(pts)
            cv.part(cur, (150, 24, 40) if k else (110, 16, 30), bulge=14, amb=0.32, kd=0.85, tex=0.06, seed=20+k+side)
            for j in range(5):
                fx = x0 + 12 + j*16
                cv.stroke([(mx(fx), 0), (mx(fx - 6), 200), (mx(fx - 14), 428)], 3, (60, 6, 16), 0.6, blur=1.4)
        # 커튼 끈(금색)
        cv.stroke([(mx(132), 230), (mx(200), 222)], 4, (220, 170, 70))
        # 촛대
        bx = mx(46)
        cv.part(m_poly([(bx-4, 400), (bx+4, 400), (bx+3, 250), (bx-3, 250)]), (190, 150, 70), bulge=4, spec=0.5)
        cv.part(m_poly([(bx-16, 405), (bx+16, 405), (bx+10, 396), (bx-10, 396)]), (170, 130, 60), bulge=4, spec=0.4)
        cv.part(m_poly([(bx-26, 252), (bx+26, 252), (bx+26, 258), (bx-26, 258)]), (190, 150, 70), bulge=3, spec=0.5)
        for cx in (bx-22, bx, bx+22):
            cv.part(m_poly([(cx-3, 252), (cx+3, 252), (cx+3, 230), (cx-3, 230)]), (236, 226, 210), bulge=3)
            cv.put(m_ell(cx, 224, 2.6, 5), c((255, 210, 110)))
            cv.glow(cx, 222, 40, (255, 160, 80), 0.35)
    # 바닥과 붉은 융단
    floor = yy > 400
    fl = np.zeros((H, W, 3)); t = np.clip((yy-400)/50, 0, 1)
    fl[:] = c((40, 34, 46)); fl *= (0.8 + 0.5*t)[..., None]
    carpet = (np.abs(xx-400) < 70 + (yy-400)*2.2)
    fl = np.where(carpet[..., None], c((120, 18, 34))[None, None, :]*(0.8 + 0.4*t)[..., None], fl)
    edge = (np.abs(np.abs(xx-400) - (66 + (yy-400)*2.2)) < 2.2)
    fl = np.where(edge[..., None], c((210, 160, 70))[None, None, :], fl)
    fl *= (1 + smooth_noise(6*SS, 0.10, 11))[..., None]
    fl += c((150, 130, 220))[None, None, :]*np.exp(-((xx-400)/90)**2 - ((yy-412)/16)**2)[..., None]*0.35
    cv.img = np.where(floor[..., None], fl, cv.img)
    img = finish(cv.img, (255, 170, 190), 6)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

def compose(bg, art_path, out, height=430, feet=442, shadow=0.55):
    small = (np.clip(bg, 0, 1)*255).astype(np.uint8)
    big = Image.fromarray(cv2.resize(small, (800, 450), interpolation=cv2.INTER_NEAREST)).convert('RGBA')
    art = Image.open(art_path).convert('RGBA')
    box = art.getchannel('A').getbbox(); art = art.crop(box)
    k = height / art.height
    art = art.resize((int(art.width*k), height), Image.LANCZOS)
    # 발밑 그림자
    sh = Image.new('L', (800, 450), 0)
    import PIL.ImageDraw as D, PIL.ImageFilter as F
    D.Draw(sh).ellipse((400-art.width*0.38, feet-9, 400+art.width*0.38, feet+7), fill=int(255*shadow))
    sh = sh.filter(F.GaussianBlur(6))
    dark = Image.new('RGBA', (800, 450), (0, 0, 0, 255)); dark.putalpha(sh)
    big.alpha_composite(dark)
    # 테두리를 살짝 어둡게 해 배경과 구분
    a = art.getchannel('A')
    glow = Image.new('RGBA', art.size, (10, 6, 16, 0)); glow.putalpha(a.filter(F.MaxFilter(5)).point(lambda v: int(v*0.5)))
    x0 = 400 - art.width//2; y0 = feet - art.height
    big.alpha_composite(glow, (x0, y0)); big.alpha_composite(art, (x0, y0))
    big.convert('RGB').save(out)

if __name__ == '__main__':
    compose(collector_bg(), 'col_src.png', 'collector_splash.png', height=430, feet=444)
    compose(vampire_bg(), 'vamp_src.png', 'vampire_splash.png', height=432, feet=446)
