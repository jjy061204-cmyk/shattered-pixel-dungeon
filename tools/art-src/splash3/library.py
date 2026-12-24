# 소환사 영웅 선택 화면 '이차원의 서고' (12-25) — 배경은 여기서 400x225 도트로 그리고, 인물은 사용자가 GPT로 뽑은 그림을 오려 얹음
#  양옆으로 멀어지는 높은 책장, 가운데 벽의 둥근 돌문 너머 이차원(보랏빛 성운과 별), 돌바닥에 새긴 소환진. 검은 로브가 묻히지 않게 인물 뒤가 가장 밝음
#  세로 휴대폰에서는 가운데 약 200칸(299~501)만 보이므로 인물의 소매 끝부터 책 끝까지 그 안에 들게 맞춤
# 실행: python3 library.py [write]  → splashes/summoner_robe.png (write 없으면 /home/claude/work/sumhero/splash.png)
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bgs3 import *
from PIL import ImageDraw, ImageFilter
SRC = os.path.join(HERE, '..', 'summoner', 'hero_guide', 'summoner_splash_src.png')
CX, GY, GR = 400, 176, 138      # 문 가운데와 반지름

# ── 책장 한 벽 (정면으로 그린 뒤 원근으로 휨)
BOOKS = [(92, 44, 60), (58, 66, 112), (70, 56, 104), (52, 86, 92), (110, 78, 52), (74, 74, 86), (44, 50, 84), (96, 88, 104)]
def shelf_tex(seed, w=560, h=620, rows=9):
    r = random.Random(seed); t = np.zeros((h, w, 3), np.uint8); wood, lit, dark = (58, 44, 52), (92, 72, 80), (22, 17, 26); t[:] = (14, 11, 20); rh = h / rows; bay = w / 4.
    for j in range(rows):
        y1 = int((j + 1) * rh); y0 = int(j * rh); x = 0
        while x < w:
            if r.random() < .10: x += r.randint(8, 26); continue        # 빈자리
            bw = r.randint(7, 15); bh = int(rh * r.uniform(.56, .80)); col = np.array(r.choice(BOOKS)) * r.uniform(.72, 1.1); top = y1 - 9 - bh
            t[top:y1 - 9, x:x + bw] = np.clip(col, 0, 255); t[top:y1 - 9, x:x + 2] = np.clip(col * 1.35, 0, 255); t[top:y1 - 9, max(0, x + bw - 2):x + bw] = col * .5; t[top:top + 2, x:x + bw] = np.clip(col * 1.5, 0, 255)
            if r.random() < .5:
                for q in (.18, .74): yy = int(top + bh * q); t[yy:yy + 3, x + 1:x + bw - 1] = (168, 140, 88) if r.random() < .5 else np.clip(col * 1.6, 0, 255)
            x += bw
        t[y1 - 9:y1, :] = wood; t[y1 - 9:y1 - 6, :] = lit; t[y1 - 2:y1, :] = dark; t[y0:y0 + 5, :] = (t[y0:y0 + 5, :] * .4).astype(np.uint8)
    for k in range(5):
        x = int(min(w - 16, k * bay)); t[:, x:x + 16] = wood; t[:, x:x + 4] = lit; t[:, x + 13:x + 16] = dark
    return t

def wall(img, seed, quad, near, far):
    """quad = 앞 위, 뒤 위, 뒤 아래, 앞 아래 (800x450 좌표). near/far = 앞뒤 밝기"""
    t = shelf_tex(seed); h, w = t.shape[:2]; S = 3
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32([(x * SS * S, y * SS * S) for x, y in quad]))
    big = cv2.warpPerspective(t, M, (W * S, H * S), flags=cv2.INTER_AREA); m = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (W * S, H * S), flags=cv2.INTER_NEAREST)
    small = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA) / 255.; mk = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA) > 127
    k = np.clip((XX - quad[0][0]) / (quad[1][0] - quad[0][0]), 0, 1); lit = near + (far - near) * k
    img[mk] = (small * lit[..., None] * np.array([.86, .84, 1.12]))[mk]

def library_bg():
    img = np.zeros((H, W, 3)); img[:] = c((16, 13, 26)); cv = Canvas(img)
    # 가운데 뒷벽: 짙은 돌벽돌
    bw = rect(236, 0, 564, 356); br = np.zeros((H, W, 3)); br[:] = c((46, 41, 62)); row = np.floor(YY / 16); off = (row % 2) * 17
    joint = (np.mod(YY, 16) < 2) | (np.mod(XX + off, 34) < 2); tone = ((np.floor((XX + off) / 34) * 37 + row * 53) % 7) / 7.; br *= (.82 + .30 * tone)[..., None]; br = np.where(joint[..., None], br * .5, br)
    cv.put(bw, br * (0.55 + 0.55 * np.exp(-(np.hypot(XX - CX, YY - GY) / 230) ** 2))[..., None])
    # 문 너머 이차원: 보랏빛 성운 + 가운데로 말려 드는 빛 + 별
    d = np.hypot(XX - CX, YY - GY); a = np.arctan2(YY - GY, XX - CX); sw = .5 + .5 * np.sin(3 * a + d / 17. + smooth_noise(26 * SS, 1.1, 5)); n = smooth_noise(20 * SS, .5, 6) + smooth_noise(9 * SS, .22, 7)
    q = np.clip(1 - d / GR, 0, 1); sky = c((34, 24, 78))[None, None, :] + c((96, 66, 190))[None, None, :] * (sw * .55 * (.35 + q) + .25 * n)[..., None] + c((150, 140, 255))[None, None, :] * (np.exp(-(d / 78) ** 2) * .62)[..., None] + c((210, 220, 255))[None, None, :] * (np.exp(-(d / 34) ** 2) * .25)[..., None]
    gate = m_ell(CX, GY, GR, GR); cv.put(gate, np.clip(sky, 0, 1)); r = random.Random(12)
    for i in range(70):
        ang, rad = r.uniform(0, 6.283), GR * math.sqrt(r.uniform(.05, .92)); x, y = int((CX + rad * math.cos(ang)) * SS), int((GY + rad * math.sin(ang)) * SS); b = r.uniform(.35, .9); cv.img[y, x] = np.clip(cv.img[y, x] + c((200, 206, 255)) * b, 0, 1)
        if b > .8:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): cv.img[y + dy, x + dx] = np.clip(cv.img[y + dy, x + dx] + c((120, 130, 220)) * .4, 0, 1)
    # 돌문 테: 쐐기돌 스물넷 + 안쪽 은빛 테 + 룬
    o, i_ = m_ell(CX, GY, GR + 22, GR + 22), m_ell(CX, GY, GR, GR); cv.part(np.clip(o - i_, 0, 1), (92, 86, 116), bulge=7, amb=.42, kd=.62, spec=.15)
    ring = (d > GR) & (d < GR + 22); wedge = np.abs(np.mod(a / (math.pi / 12), 1) - .5) > .455; cv.img = np.where((ring & wedge)[..., None], cv.img * .45, cv.img)
    cv.part(np.clip(m_ell(CX, GY, GR + 3, GR + 3) - m_ell(CX, GY, GR - 2, GR - 2), 0, 1), (168, 172, 200), bulge=2, spec=.5)
    for k in range(24):                                   # 룬: 쐐기돌마다 작은 획 둘셋
        t = (k + .5) * math.pi / 12 + math.pi / 24 * 0; x, y = CX + (GR + 12) * math.cos(t), GY + (GR + 12) * math.sin(t); rr = random.Random(k * 7 + 3)
        for _ in range(3):
            p = [(x + rr.choice((-4, 0, 4)), y + rr.choice((-5, 0, 5))) for _ in range(2)]
            if p[0] != p[1]: cv.put(m_line(p, 2), c((150, 128, 246)), .85)
        cv.glow(x, y, 11, (140, 110, 255), .16)
    # 양옆 책장: 앞에서 뒤로 멀어짐
    wall(cv.img, 3, [(-70, -150), (252, 10), (252, 352), (-70, 470)], .74, .60); wall(cv.img, 8, [(870, -150), (548, 10), (548, 352), (870, 470)], .74, .60)
    for x in (252, 548): cv.part(rect(x - 7, 4, x + 7, 356), (74, 62, 84), bulge=4, amb=.4, kd=.7)
    # 천장 쪽은 어둠에 잠김
    cv.img *= (0.32 + 0.68 * np.clip((YY + 40) / 170, 0, 1) ** 1.0)[..., None] * np.where(d < GR + 24, 1.0, 1.0)[..., None] + (np.where(d < GR + 24, .68 * (1 - np.clip((YY + 40) / 170, 0, 1)), 0))[..., None]
    # 바닥: 원근 돌판 + 문에서 쏟아진 빛 + 새겨진 소환진
    fy = 352; U, V = persp_floor(fy, horizon=GY + 60, scale=1.9, depth=560); fl = np.zeros((H, W, 3)); fl[:] = c((54, 48, 72)); tone = ((np.floor(U * 1.0) * 31 + np.floor(V) * 47) % 5) / 5.; fl *= (.80 + .26 * tone)[..., None]
    j = (np.mod(U, 1) < .035) | (np.mod(V, 1) < .055); fl = np.where(j[..., None], fl * .5, fl); fl *= (1 + smooth_noise(4 * SS, .07, 9))[..., None]
    fl += c((130, 104, 240))[None, None, :] * (np.exp(-((XX - CX) / 150) ** 2 - ((YY - 366) / 46) ** 2) * .34)[..., None]
    fy2 = 418; E_ = lambda rx: m_ell(CX, fy2, rx, rx * .215); band = lambda rx, t: np.clip(E_(rx) - m_ell(CX, fy2, rx - t, rx * .215 - t * .62), 0, 1)
    mark = np.maximum(np.maximum(band(218, 4.6), band(196, 3.2)), band(122, 3.4))
    for k in range(36):                                   # 두 테 사이의 눈금과 룬
        t = k * math.pi / 18; q0, q1 = (201, 210) if k % 3 else (199, 213); mark = np.maximum(mark, m_line([(CX + q0 * math.cos(t), fy2 + q0 * .215 * math.sin(t)), (CX + q1 * math.cos(t), fy2 + q1 * .215 * math.sin(t))], 3))
    for k in range(8):                                    # 안팎 테를 잇는 살과 마름모
        t = (k + .5) * math.pi / 4; P = lambda q: (CX + q * math.cos(t), fy2 + q * .215 * math.sin(t)); mark = np.maximum(mark, m_line([P(126), P(148)], 3)); mark = np.maximum(mark, m_line([P(172), P(192)], 3)); x, y = P(160); mark = np.maximum(mark, m_poly([(x - 8, y), (x, y - 4), (x + 8, y), (x, y + 4)]))
    fl = np.where((mark > .5)[..., None], c((158, 132, 255))[None, None, :] * .95, fl); near = ndi.gaussian_filter(mark, 2.6); fl += c((120, 90, 240))[None, None, :] * (near * .6)[..., None]
    edge = fy + np.maximum(0, np.abs(XX - CX) - 148) * (118 / 322.); fl *= (1 - .45 * np.exp(-np.clip(YY - edge, 0, 99) / 7))[..., None]   # 책장 밑은 그늘
    cv.img = np.where((YY > edge)[..., None], fl, cv.img); cv.part(rect(236, fy - 6, 564, fy + 3), (80, 74, 102), bulge=3, amb=.4, kd=.7)
    # 문 앞 낮은 계단 두 단
    for k, (hw, y0) in enumerate(((150, 344), (176, 354))): cv.part(rect(CX - hw, y0, CX + hw, y0 + 11), (96 - 10 * k, 90 - 10 * k, 122 - 12 * k), bulge=3, amb=.45, kd=.6)
    # 책장 앞에 매달린 푸른 등 넷
    for x, y, s in ((206, 150, 1.), (594, 150, 1.), (96, 96, 1.35), (704, 96, 1.35)):
        cv.put(m_line([(x, 0), (x, y - 16 * s)], 2), c((40, 34, 52))); cv.part(m_poly([(x - 8 * s, y - 10 * s), (x, y - 20 * s), (x + 8 * s, y - 10 * s)]), (120, 112, 140), bulge=3, spec=.3); cv.put(rect(x - 6 * s, y - 10 * s, x + 6 * s, y + 9 * s), c((96, 176, 255)))
        cv.put(m_ell(x, y + 1, 3 * s, 6 * s), c((226, 246, 255))); cv.part(rect(x - 8 * s, y + 8 * s, x + 8 * s, y + 12 * s), (120, 112, 140), bulge=2)
        for dx in (-6, 6): cv.put(rect(x + dx * s - 1, y - 10 * s, x + dx * s + 1, y + 9 * s), c((70, 64, 88)))
        cv.glow(x, y, 62 * s, (90, 150, 255), .30)
    # 떠다니는 책 넷과 낱장 몇
    def book(x, y, s, ang, col):
        ca, sa = math.cos(ang), math.sin(ang); R = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s); cv.glow(x, y, 30 * s, (140, 120, 255), .16)
        cv.part(m_poly([R(-17, -5), R(0, 4), R(17, -5), R(17, 8), R(0, 17), R(-17, 8)]), col, bulge=2, amb=.62, kd=.7); cv.put(m_line([R(0, 5), R(0, 16)], 2), c(tuple(int(v * .5) for v in col)))
        cv.put(m_poly([R(-15, -9), R(0, -1), R(0, 4), R(-15, -4)]), c((206, 202, 220))); cv.put(m_poly([R(15, -9), R(0, -1), R(0, 4), R(15, -4)]), c((164, 160, 186)))
    book(150, 250, 1.2, -.18, (84, 88, 168)); book(664, 226, 1.1, .2, (150, 82, 108)); book(222, 92, .85, .24, (88, 128, 146))
    img = finish(cv.img, (190, 180, 255), 23); return quantize(np.clip(img, 0, 1), 64, None, 10)

# ── 인물 오려 내기: 마젠타가 섞인 만큼 비치게 하고 그 빛깔을 뺌. 책은 세로 화면에 다 들도록 몸 쪽으로 조금 옮김
BOOK_DX = -34
def cut():
    a = np.asarray(Image.open(SRC).convert('RGB')).astype(float); m = np.clip((np.minimum(a[..., 0], a[..., 2]) - a[..., 1]) / 250., 0, 1); al = 1 - m; al[al > .93] = 1; al[al < .07] = 0
    F = np.clip((a - (1 - al[..., None]) * np.array([252., 2, 250])) / np.maximum(al, .05)[..., None], 0, 255); h, w = al.shape; yy, xx = np.mgrid[0:h, 0:w]
    ring = (np.hypot(xx - 815, yy - 415) < 64) & (yy < 478) & (al < 1); g = F[ring].mean(1, keepdims=True) / 255.; F[ring] = np.clip(np.array([176, 140, 255.]) * (1 - g ** 3) + 255 * g ** 3, 0, 255); al[ring] = np.clip(al[ring] * 1.25, 0, 1)
    o = np.dstack([F, al * 255]).astype(np.uint8); lab, n = ndi.label(al > .5); sz = ndi.sum(al > .5, lab, range(1, n + 1)); body = lab == 1 + int(np.argmax(sz))
    keep = ndi.binary_dilation(body, iterations=3) | ((xx > 660) & (xx < 950) & (yy > 280) & (yy < 604)); o[~keep] = 0; o[o[..., 3] < 30] = 0       # 바탕의 옅은 얼룩을 지움
    book = (xx > 660) & (yy < 604) & ~((xx < 690) & (yy > 566)); bk = o.copy(); bk[~book] = 0; rest = o.copy(); rest[book] = 0
    base = Image.fromarray(rest); sh = Image.new('RGBA', base.size); sh.paste(Image.fromarray(bk), (BOOK_DX, 0)); base.alpha_composite(sh); return base

def put(bg, art, height=378, feet=441, left=300):
    big = Image.fromarray(cv2.resize((np.clip(bg, 0, 1) * 255).astype(np.uint8), (800, 450), interpolation=cv2.INTER_NEAREST)).convert('RGBA'); box = art.getchannel('A').getbbox(); k = height / (box[3] - box[1])
    s = art.crop(box); s = s.resize((round(s.width * k), height), Image.BOX); x0 = left - round((218 - box[0]) * k); y0 = feet - height; A = s.getchannel('A')
    dark = Image.new('L', (800, 450), 0); ImageDraw.Draw(dark).ellipse((x0 + s.width * .02, feet - 12, x0 + s.width * .98, feet + 8), fill=150); d = Image.new('RGBA', (800, 450), (4, 2, 10, 255)); d.putalpha(dark.filter(ImageFilter.GaussianBlur(6))); big.alpha_composite(d)
    L = Image.new('L', (800, 450), 0); L.paste(A, (x0, y0)); halo = Image.new('RGBA', (800, 450), (150, 136, 255, 255)); halo.putalpha(L.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .55))); big.alpha_composite(halo); big.alpha_composite(s, (x0, y0)); return big.convert('RGB')

if __name__ == '__main__':
    im = put(library_bg(), cut()); out = os.path.join(OUT, 'summoner_robe.png') if 'write' in sys.argv else '/home/claude/work/sumhero/splash.png'; im.save(out); print(out)
    v = Image.new('RGB', (800 * 2, 450 * 2)); v.paste(im.resize((1600, 900), 0), (0, 0)); v.save('/home/claude/work/sumhero/splash2x.png'); im.crop((299, 0, 501, 450)).resize((606, 1350), 0).save('/home/claude/work/sumhero/splash_port.png')
