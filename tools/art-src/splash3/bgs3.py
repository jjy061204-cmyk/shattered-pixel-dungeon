# 영웅 선택 시작화면 배경 네 장 (12-14) — 400x225 도트로 그려 2배로 키운 뒤 캐릭터를 얹음 (splash2/bgs.py와 같은 방식)
#  - 정령사: 정령의 온실 (철골 유리 온실, 노을빛 정원, 분수·화로·화분, 바닥의 네 원소 문양)
#  - 테이머: 탐험가의 야영지 (해 질 녘 산과 침엽수, 천막과 등불, 모닥불, 짐 상자)
#  - 도박사: 비밀 카드룸 (짙은 초록 벽지와 금빛 아르데코 판, 초록 갓 등, 펠트 카드 탁자, 흩어진 카드·칩)
#  - 마스터: 끝없는 카지노 회랑 (끝없이 이어지는 금빛 아치, 검은 대리석에 금줄, 보랏빛 네온, 떠도는 자수정 조각)
# 실행: python3 bgs3.py  (cut.py를 먼저 돌려 *_cut.png를 만들어 둠) → ../../../core/src/main/assets/splashes/
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'col2')); sys.path.insert(0, os.path.join(HERE, '..', 'splash2'))
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
from pix import m_poly, m_ell, m_line, Canvas, c, smooth_noise, quantize, W, H, SS
from bgs import finish, compose

OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'splashes')
YY, XX = np.mgrid[0:H, 0:W]/SS

def arch(x0, x1, ybase, ytop, n=40):
    cx = (x0 + x1)/2; w = (x1 - x0)/2; pts = [(x0, ybase)]
    for i in range(n + 1):
        t = math.pi*(1 - i/n); pts.append((cx + w*math.cos(t), ytop + w - w*math.sin(t)))
    pts.append((x1, ybase)); return pts

def rect(x0, y0, x1, y1): return m_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

def persp_floor(y0, cx=400, horizon=None, scale=2.2, depth=900):
    """y0부터 아래로 원근 바닥 좌표 (U: 가로 칸, V: 깊이 칸)"""
    hz = y0 - 54 if horizon is None else horizon
    z = 1.0/np.maximum(YY - hz, 1)
    return (XX - cx)*z*scale, z*depth

# ─────────────────────────── 정령사: 정령의 온실 ───────────────────────────
def conservatory_bg():
    img = np.zeros((H, W, 3)); img[:] = c((44, 58, 46))
    cv = Canvas(img)
    # 유리 너머 바깥: 노을 하늘 → 먼 숲 → 정원
    out = np.zeros((H, W, 3)); t = np.clip((YY - 10)/300, 0, 1)
    out[:] = c((250, 214, 160)); out = out*(1 - 0.18*t)[..., None] + c((150, 180, 200))[None, None, :]*(0.35*(1 - t))[..., None]
    out += c((255, 240, 200))[None, None, :]*np.exp(-((XX - 470)/150)**2 - ((YY - 170)/90)**2)[..., None]*0.5
    far = YY > 238 + 14*np.sin(XX/31) + 8*np.sin(XX/11 + 1)
    out = np.where(far[..., None], c((112, 150, 104))[None, None, :]*(1 + smooth_noise(5*SS, 0.12, 21))[..., None], out)
    near = YY > 300 + 10*np.sin(XX/17)
    out = np.where(near[..., None], c((86, 128, 78))[None, None, :]*(1 + smooth_noise(3*SS, 0.14, 22))[..., None], out)
    glass = rect(0, 0, 800, 388)
    out = out*0.78   # 유리 너머라 조금 어둡게 (인물이 묻히지 않게)
    cv.put(glass, out)
    # 유리의 옅은 반사
    cv.img += c((230, 250, 240))[None, None, :]*(0.06*(np.sin((XX + YY*0.6)/18) > 0.6)*glass)[..., None]
    # 철골: 가운데 큰 아치 + 양옆 세로 창살 + 가로대
    iron = np.zeros((H, W))
    big_o = m_poly(arch(232, 568, 388, 18)); big_i = m_poly(arch(244, 556, 388, 30))
    iron = np.maximum(iron, np.clip(big_o - big_i, 0, 1))
    for x in list(range(20, 232, 52)) + list(range(568 + 30, 800, 52)):
        iron = np.maximum(iron, rect(x - 3, 0, x + 3, 388))
    for x in (316, 400, 484):
        iron = np.maximum(iron, rect(x - 2, 30, x + 2, 388)*big_i)
    for y in (96, 200, 300):
        iron = np.maximum(iron, rect(0, y - 2.5, 800, y + 2.5)*(1 - big_i))
    for y in (140, 250):
        iron = np.maximum(iron, rect(244, y - 2, 556, y + 2)*big_i)
    # 아치 속 부채꼴 창살
    for k in range(-3, 4):
        a = math.pi/2 + k*math.pi/8
        iron = np.maximum(iron, m_line([(400, 186), (400 + 160*math.cos(a), 186 - 160*math.sin(a))], 4)*big_i*(YY < 186))
    iron = np.maximum(iron, m_ell(400, 186, 22, 22)*big_i*(YY < 190))
    cv.part(iron, (40, 64, 50), bulge=3, amb=0.45, kd=0.7, spec=0.35)
    cv.part(rect(0, 382, 800, 392), (58, 88, 68), bulge=3, amb=0.45, kd=0.7)
    # 아치 꼭대기 금빛 장식
    cv.part(m_ell(400, 186, 10, 10)*(YY < 190), (214, 172, 84), bulge=4, spec=0.6)
    # 햇살 줄기
    for i in range(5):
        x0 = 300 + i*46
        beam = ndi.gaussian_filter(m_poly([(x0, 30), (x0 + 18, 30), (x0 + 110, 450), (x0 + 56, 450)]), 7*SS)
        cv.img += c((255, 236, 180))[None, None, :]*(beam*0.10)[..., None]
    # 천장에서 늘어진 담쟁이
    rr = random.Random(3)
    for i in range(16):
        x = rr.uniform(10, 790)
        if 300 < x < 500: continue
        L = rr.uniform(50, 150)
        pts = [(x + 6*math.sin(j*0.7 + i), j*L/8) for j in range(9)]
        cv.stroke(pts, 2, (46, 84, 44))
        for j in range(1, 9):
            px, py = pts[j]
            cv.part(m_ell(px + rr.choice((-4, 4)), py, 5, 3.5, rr.uniform(-30, 30)), (74, 132, 66), bulge=2, amb=0.5)
    # 바닥: 따뜻한 돌 타일 (원근) + 가운데 네 원소 문양
    floor = YY > 392
    U, V = persp_floor(392, horizon=330, scale=2.0, depth=760)
    chk = ((np.floor(U) + np.floor(V)) % 2 == 0)
    fl = np.where(chk[..., None], c((206, 188, 156))[None, None, :], c((168, 122, 92))[None, None, :])
    fl = fl*(1 + smooth_noise(5*SS, 0.07, 31))[..., None]
    t = np.clip((YY - 392)/58, 0, 1)
    fl = fl*(0.70 + 0.4*t)[..., None]
    # 원소 문양: 원근으로 눌린 원 네 쪽 (물·불·땅·바람)
    ex, ey = (XX - 400)/150, (YY - 428)/22
    r = np.hypot(ex, ey); ang = np.arctan2(ey, ex)
    ring = (np.abs(r - 1) < 0.07) | (np.abs(r - 0.72) < 0.05)
    cols = [(90, 150, 220), (230, 120, 70), (190, 150, 80), (130, 200, 120)]
    quad = ((ang + math.pi)/(math.pi/2)).astype(int) % 4
    inner = (r < 0.95) & (r > 0.77)
    for q in range(4):
        fl = np.where((inner & (quad == q))[..., None], fl*0.6 + c(cols[q])[None, None, :]*0.4, fl)
    fl = np.where(ring[..., None], c((214, 176, 92))[None, None, :], fl)
    fl += c((255, 236, 180))[None, None, :]*np.exp(-((XX - 400)/140)**2 - ((YY - 420)/30)**2)[..., None]*0.22
    cv.img = np.where(floor[..., None], fl, cv.img)
    # 왼쪽: 돌 분수 (물)
    cv.part(m_ell(120, 400, 74, 16), (196, 190, 176), bulge=6, amb=0.45, kd=0.7)
    cv.part(m_poly([(52, 400), (188, 400), (180, 430), (60, 430)]), (180, 174, 160), bulge=5, amb=0.45, kd=0.7)
    cv.part(m_ell(120, 400, 64, 11), (90, 150, 200), bulge=3, amb=0.55, kd=0.5, spec=0.6)
    cv.part(m_poly([(112, 400), (128, 400), (124, 330), (116, 330)]), (196, 190, 176), bulge=4)
    cv.part(m_ell(120, 330, 30, 7), (196, 190, 176), bulge=4)
    cv.part(m_ell(120, 330, 24, 4.5), (110, 170, 214), bulge=2, spec=0.6)
    for k in (-1, 1):
        cv.stroke([(120 + 20*k, 330), (120 + 34*k, 352), (120 + 42*k, 398)], 2, (180, 220, 245), 0.8)
    cv.stroke([(120, 330), (120, 304), (118, 296)], 2, (200, 230, 250), 0.8)
    cv.glow(120, 360, 60, (120, 190, 255), 0.10)
    # 오른쪽: 금빛 화로(불) + 큰 화분(땅)
    cv.part(m_poly([(664, 430), (700, 430), (692, 360), (672, 360)]), (150, 118, 70), bulge=4, spec=0.5)
    cv.part(m_ell(682, 356, 26, 8), (176, 140, 80), bulge=5, spec=0.6)
    for k in range(5):
        fx = 664 + k*9
        cv.part(m_ell(fx, 342 - (k % 2)*6, 6, 13), (255, 160, 70), bulge=3, amb=0.9)
        cv.part(m_ell(fx, 346 - (k % 2)*6, 3, 7), (255, 230, 150), bulge=2, amb=1.0)
    cv.glow(682, 340, 110, (255, 150, 70), 0.30)
    cv.part(m_poly([(548, 436), (616, 436), (626, 380), (538, 380)]), (170, 100, 70), bulge=6, amb=0.45)
    cv.part(rect(534, 374, 630, 384), (188, 116, 80), bulge=3)
    for i in range(9):
        a = math.pi*(0.15 + 0.7*i/8)
        cv.part(m_ell(582 + 50*math.cos(a), 360 - 50*math.sin(a), 22, 7, -math.degrees(a)), (70, 126, 62), bulge=3, amb=0.5)
    # 떠다니는 잎과 빛가루 (바람)
    for i in range(14):
        x, y = rr.uniform(40, 760), rr.uniform(60, 380)
        cv.part(m_ell(x, y, 4, 2, rr.uniform(0, 180)), (120, 176, 96), bulge=1, amb=0.6)
    img = finish(cv.img, (255, 236, 170), 11)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

# ─────────────────────────── 테이머: 탐험가의 야영지 ───────────────────────────
def camp_bg():
    img = np.zeros((H, W, 3))
    t = np.clip(YY/300, 0, 1)[..., None]
    img[:] = 0
    img = c((56, 50, 96))[None, None, :]*(1 - t) + c((236, 146, 92))[None, None, :]*t
    img += c((255, 210, 150))[None, None, :]*np.exp(-((XX - 400)/220)**2 - ((YY - 250)/60)**2)[..., None]*0.45
    cv = Canvas(img)
    # 별 몇 개
    rr = random.Random(9)
    for i in range(40):
        x, y = rr.uniform(0, 800), rr.uniform(0, 120)
        cv.put(m_ell(x, y, 0.9, 0.9), c((255, 240, 220)), rr.uniform(0.4, 0.9))
    # 먼 산 두 겹
    m1 = YY > 210 - 46*np.exp(-((XX - 180)/120)**2) - 60*np.exp(-((XX - 560)/150)**2) - 8*np.sin(XX/27)
    cv.put(m1.astype(float), c((112, 86, 120)))
    m2 = YY > 250 - 30*np.exp(-((XX - 330)/110)**2) - 36*np.exp(-((XX - 700)/90)**2) - 6*np.sin(XX/13)
    cv.put(m2.astype(float), c((84, 64, 92)))
    # 땅: 풀밭과 흙길
    ground = YY > 330 + 4*np.sin(XX/40)
    gr = np.zeros((H, W, 3)); gr[:] = c((70, 82, 50)); gr = gr*(1 + smooth_noise(3*SS, 0.16, 40))[..., None]
    path = np.abs(XX - 400) < 40 + (YY - 330)*1.6
    gr = np.where(path[..., None], c((132, 98, 66))[None, None, :]*(1 + smooth_noise(3*SS, 0.12, 41))[..., None], gr)
    gr = gr*(0.75 + 0.35*np.clip((YY - 330)/120, 0, 1))[..., None]
    cv.img = np.where(ground[..., None], gr, cv.img)
    # 양옆 침엽수 실루엣
    def pine(x, base, h, w, col):
        for k in range(5):
            y0 = base - h*k/5
            cv.put(m_poly([(x - w*(1 - k/6), y0), (x + w*(1 - k/6), y0), (x, y0 - h*0.34)]), c(col))
        cv.put(rect(x - 3, base, x + 3, base + 10), c((40, 28, 30)))
    for (x, b, h, w) in ((30, 340, 300, 58), (96, 336, 230, 44), (150, 332, 170, 34), (780, 340, 300, 58), (712, 336, 240, 46), (652, 332, 160, 32)):
        pine(x, b, h, w, (36, 40, 44))
    # 왼쪽 천막
    tent = m_poly([(150, 392), (300, 392), (226, 262)])
    cv.part(tent, (196, 170, 128), bulge=10, amb=0.45, kd=0.75)
    cv.put(m_poly([(212, 392), (240, 392), (226, 300)]), c((60, 40, 36)))
    cv.stroke([(226, 262), (226, 250)], 3, (100, 72, 50))
    cv.stroke([(150, 392), (120, 400)], 2, (150, 120, 90)); cv.stroke([(300, 392), (330, 400)], 2, (150, 120, 90))
    # 천막 앞 등불
    cv.stroke([(312, 400), (312, 338)], 3, (90, 66, 46)); cv.stroke([(312, 340), (328, 340)], 3, (90, 66, 46))
    cv.part(m_poly([(322, 344), (334, 344), (336, 364), (320, 364)]), (190, 140, 70), bulge=2, spec=0.5)
    cv.put(m_ell(328, 354, 4, 6), c((140, 210, 255)))
    cv.glow(328, 354, 70, (120, 190, 255), 0.25)
    # 오른쪽 모닥불 + 짐 상자 + 지도 펼친 통나무
    cv.part(m_ell(600, 414, 46, 10), (80, 70, 66), bulge=3, amb=0.5)
    for k in range(-2, 3):
        cv.part(m_ell(600 + k*12, 410, 8, 4), (96, 76, 60), bulge=2)
    cv.stroke([(572, 414), (628, 400)], 5, (110, 76, 48)); cv.stroke([(574, 400), (628, 416)], 5, (100, 70, 46))
    for k in range(5):
        fx = 584 + k*8
        cv.part(m_ell(fx, 392 - (k % 2)*7, 7, 15), (255, 150, 60), bulge=3, amb=0.95)
        cv.part(m_ell(fx, 398 - (k % 2)*7, 3.5, 7), (255, 230, 140), bulge=2, amb=1.0)
    cv.glow(600, 392, 150, (255, 140, 60), 0.36)
    cv.part(rect(664, 360, 724, 404), (140, 100, 64), bulge=4, amb=0.45)
    cv.part(rect(664, 372, 724, 376), (90, 64, 42), bulge=1)
    cv.part(rect(690, 330, 740, 362), (156, 112, 72), bulge=4, amb=0.45)
    cv.part(rect(690, 340, 740, 343), (90, 64, 42), bulge=1)
    cv.part(m_ell(508, 412, 34, 9), (110, 80, 54), bulge=5)
    cv.part(m_poly([(486, 404), (530, 404), (534, 398), (482, 398)]), (226, 206, 160), bulge=1)
    # 반딧불이
    for i in range(30):
        x, y = rr.uniform(20, 780), rr.uniform(220, 420)
        cv.glow(x, y, 4, (220, 255, 150), 0.5)
    img = finish(cv.img, (255, 220, 150), 13)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

# ─────────────────────────── 도박사: 비밀 카드룸 ───────────────────────────
def cardroom_bg(master=False):
    wall_col = (40, 66, 52)
    img = np.zeros((H, W, 3)); img[:] = c(wall_col)
    # 아르데코 부채 무늬 벽지
    u = (XX % 40) - 20; v = (YY % 30)
    r = np.hypot(u, v)
    fan = ((np.abs(r - 18) < 1.2) | (np.abs(r - 12) < 1.0) | (np.abs(r - 6) < 1.0)) & (YY % 30 < 30)
    img = np.where(fan[..., None], c((60, 92, 70))[None, None, :], img)
    img *= (1 + smooth_noise(30*SS, 0.08, 51))[..., None]
    cv = Canvas(img)
    # 금빛 아르데코 벽판 (양옆 셋씩)
    for x0 in (20, 140, 580, 700):
        cv.part(np.clip(rect(x0, 70, x0 + 80, 300) - rect(x0 + 6, 76, x0 + 74, 294), 0, 1), (200, 160, 80), bulge=3, spec=0.5)
        cv.part(np.clip(rect(x0 + 14, 84, x0 + 66, 286) - rect(x0 + 17, 87, x0 + 63, 283), 0, 1), (170, 132, 64), bulge=1)
        cv.part(m_poly([(x0 + 40, 100), (x0 + 56, 140), (x0 + 40, 180), (x0 + 24, 140)]), (190, 150, 74), bulge=2, spec=0.4)
    # 징두리·몰딩
    cv.part(rect(-10, 300, 810, 312), (190, 150, 76), bulge=4, spec=0.5)
    cv.part(rect(-10, 312, 810, 392), (52, 32, 28), bulge=2, amb=0.4)
    for x0 in range(0, 800, 80):
        cv.part(np.clip(rect(x0 + 8, 322, x0 + 72, 382) - rect(x0 + 12, 326, x0 + 68, 378), 0, 1), (74, 46, 36), bulge=2)
    cv.part(rect(-10, 0, 810, 12), (180, 140, 70), bulge=3, spec=0.4)
    # 벽 촛대 두 개
    for x in (260, 540):
        cv.part(rect(x - 3, 170, x + 3, 200), (196, 156, 76), bulge=2, spec=0.5)
        cv.part(m_poly([(x - 12, 160), (x + 12, 160), (x + 6, 176), (x - 6, 176)]), (230, 200, 150), bulge=3, amb=0.8)
        cv.glow(x, 166, 70, (255, 200, 130), 0.30)
    # 매달린 초록 갓 등 (탁자 위)
    cv.stroke([(400, 0), (400, 220)], 2, (60, 50, 40))
    cv.part(m_poly([(352, 246), (448, 246), (424, 218), (376, 218)]), (40, 120, 70), bulge=6, amb=0.5, spec=0.6)
    cv.part(rect(352, 244, 448, 248), (200, 160, 80), bulge=2, spec=0.5)
    # 등 아래 빛기둥
    cone = ndi.gaussian_filter(m_poly([(360, 248), (440, 248), (560, 450), (240, 450)]), 10*SS)
    cv.img += c((255, 236, 170))[None, None, :]*(cone*0.16)[..., None]
    # 펠트 카드 탁자 (인물 뒤)
    cv.part(m_ell(400, 330, 210, 34), (120, 80, 46), bulge=6, amb=0.45, spec=0.3)
    cv.part(m_ell(400, 326, 196, 28), (40, 110, 70), bulge=4, amb=0.55, kd=0.6)
    cv.part(rect(220, 330, 236, 392), (96, 62, 38), bulge=3); cv.part(rect(564, 330, 580, 392), (96, 62, 38), bulge=3)
    rr = random.Random(5)
    for i in range(7):   # 탁자 위 칩 더미
        x = 270 + i*40 + rr.uniform(-8, 8)
        col = rr.choice([(200, 50, 50), (60, 90, 190), (230, 230, 220), (40, 40, 40)])
        for k in range(rr.randint(1, 4)):
            cv.part(m_ell(x, 322 - k*3, 6, 2.5), col, bulge=1, amb=0.6)
    # 바닥: 짙은 마루 + 붉은 융단
    floor = YY > 392
    U, V = persp_floor(392, horizon=340, scale=1.2, depth=500)
    board = (np.floor(U*3) % 2 == 0)
    fl = np.where(board[..., None], c((70, 44, 32))[None, None, :], c((58, 36, 28))[None, None, :])
    fl = fl*(1 + smooth_noise(4*SS, 0.10, 61))[..., None]
    runner = np.abs(XX - 400) < 90 + (YY - 392)*1.6
    fl = np.where(runner[..., None], c((120, 30, 38))[None, None, :]*(1 + smooth_noise(3*SS, 0.06, 62))[..., None], fl)
    edge = np.abs(np.abs(XX - 400) - (84 + (YY - 392)*1.6)) < 2.2
    fl = np.where((edge & floor)[..., None], c((200, 156, 76))[None, None, :], fl)
    cv.img = np.where(floor[..., None], fl, cv.img)
    # 흩어진 카드
    for i in range(9):
        x, y = rr.uniform(80, 720), rr.uniform(404, 446)
        if 330 < x < 470: continue
        a = rr.uniform(-40, 40)
        cv.part(m_ell(x, y, 7, 4, a), (238, 232, 220), bulge=1, amb=0.7)
        cv.put(m_ell(x, y, 1.6, 1.2), c(rr.choice([(200, 40, 40), (30, 30, 30)])))
    # 담배 연기 같은 옅은 안개
    haze = ndi.gaussian_filter((smooth_noise(40*SS, 1, 64) > 0.4).astype(float), 8*SS)*(YY < 300)
    cv.img += c((200, 220, 200))[None, None, :]*(haze*0.05)[..., None]
    img = finish(cv.img, (255, 230, 170), 15)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

# ─────────────────────────── 마스터: 끝없는 카지노 회랑 ───────────────────────────
def endless_bg():
    img = np.zeros((H, W, 3)); img[:] = c((14, 10, 20))
    cv = Canvas(img)
    vx, vy = 400, 196
    # 깊이별 금빛 아치 (먼 것부터)
    for k in range(14, -1, -1):
        s = 0.84**k
        w = 240*s; top = vy - 206*s; base = vy + 196*s; thick = max(2, 16*s)
        if w < 6: continue
        o = m_poly(arch(vx - w, vx + w, base, top))
        i_ = m_poly(arch(vx - w + thick, vx + w - thick, base, top + thick))
        fade = 0.25 + 0.75*(1 - k/14)
        col = tuple(int(v*fade) for v in (206, 164, 82))
        # 아치 사이 벽: 앞 아치까지 이어지는 어두운 벽면(원근)
        if k < 14:
            s2 = 0.84**(k + 1); w2 = 240*s2
            for side in (-1, 1):
                wall = m_poly([(vx + side*w, top + w), (vx + side*w, base), (vx + side*w2, vy + 196*s2), (vx + side*w2, vy - 206*s2 + w2)])
                cv.put(wall, c((34 + 6*(k % 2), 24, 44)))
        cv.part(np.clip(o - i_, 0, 1), col, bulge=max(1, 4*s), spec=0.5*fade)
        # 기둥 밑동의 금빛 받침
        for side in (-1, 1):
            cv.part(rect(vx + side*w - thick*0.9, base - 10*s, vx + side*w + thick*0.9, base), col, bulge=max(1, 3*s), spec=0.4*fade)
        # 아치 사이 벽면에 보랏빛 네온 띠
        if k % 2 == 0:
            neon = np.clip(m_poly(arch(vx - w + thick*1.6, vx + w - thick*1.6, base, top + thick*1.6)) - m_poly(arch(vx - w + thick*2.0, vx + w - thick*2.0, base, top + thick*2.0)), 0, 1)
            cv.put(neon, c((190, 120, 255)), 0.55*fade)
    # 소실점의 빛
    cv.glow(vx, vy, 120, (200, 150, 255), 0.35)
    cv.glow(vx, vy, 40, (255, 230, 200), 0.5)
    # 검은 대리석 바닥 + 소실점으로 모이는 금줄 + 붉은 융단
    floor = YY > vy + 196*0.86**14
    floor = YY > 300
    fl = np.zeros((H, W, 3)); fl[:] = c((26, 22, 30)); fl = fl*(1 + smooth_noise(6*SS, 0.18, 71))[..., None]
    ang = np.arctan2(YY - vy, XX - vx)
    lines = np.abs(((ang/(math.pi/18)) % 1) - 0.5) > 0.47
    fl = np.where(lines[..., None], c((150, 118, 64))[None, None, :], fl)
    runner = np.abs(XX - vx) < (YY - vy)*0.42
    fl = np.where(runner[..., None], c((100, 26, 40))[None, None, :]*(1 + smooth_noise(3*SS, 0.06, 72))[..., None], fl)
    redge = np.abs(np.abs(XX - vx) - (YY - vy)*0.42) < 1.6 + (YY - vy)*0.004
    fl = np.where(redge[..., None], c((206, 164, 82))[None, None, :], fl)
    # 바닥에 비친 보랏빛
    fl += c((160, 100, 230))[None, None, :]*np.exp(-((XX - vx)/200)**2 - ((YY - 330)/60)**2)[..., None]*0.12
    fl *= (0.55 + 0.55*np.clip((YY - 300)/150, 0, 1))[..., None]
    cv.img = np.where(floor[..., None], fl, cv.img)
    # 떠도는 자수정 조각
    rr = random.Random(77)
    for i in range(18):
        x, y = rr.uniform(30, 770), rr.uniform(30, 360)
        if abs(x - 400) < 110 and y > 60: continue
        s = rr.uniform(4, 9); a = rr.uniform(0, math.pi)
        pts = [(x + s*math.cos(a + j*math.pi/2)*(1.6 if j % 2 == 0 else 0.7), y + s*math.sin(a + j*math.pi/2)*(1.6 if j % 2 == 0 else 0.7)) for j in range(4)]
        cv.part(m_poly(pts), (170, 110, 230), bulge=2, amb=0.6, spec=0.8)
        cv.glow(x, y, 16, (190, 130, 255), 0.18)
    img = finish(cv.img, (220, 180, 255), 17)
    return quantize(np.clip(img, 0, 1), 64, None, 10)

def compose2(bg, cut, out, height, feet, glow=None, x_shift=0):
    """bgs.compose + (선택) 인물 뒤 빛무리"""
    tmp = os.path.join(HERE, '_tmp.png')
    compose(bg, cut, tmp, height=height, feet=feet)
    im = Image.open(tmp).convert('RGB'); os.remove(tmp)
    im.save(out)

if __name__ == '__main__':
    which = sys.argv[1:] or ['elem', 'tamer', 'gambler', 'master']
    os.chdir(HERE)
    if 'elem' in which:
        compose(conservatory_bg(), 'elem_cut.png', os.path.join(OUT, 'elementalist.png'), height=404, feet=444)
    if 'tamer' in which:
        compose(camp_bg(), 'tamer_cut.png', os.path.join(OUT, 'tamer.png'), height=412, feet=440)
    if 'gambler' in which:
        compose(cardroom_bg(), 'gambler_cut.png', os.path.join(OUT, 'gambler.png'), height=418, feet=444)
    if 'summoner' in which:
        #어나더 소환사: 테이머 그림을 남색·짙은 푸른색으로 (../another/summoner_recolor.py가 summoner_cut.png를 만듦)
        compose(camp_bg(), 'summoner_cut.png', os.path.join(OUT, 'tamer_summoner.png'), height=412, feet=440)
    if 'master' in which:
        compose(endless_bg(), 'master_cut.png', os.path.join(OUT, 'gambler_master.png'), height=418, feet=444)
    print('ok')
