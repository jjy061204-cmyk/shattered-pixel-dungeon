# 운명의 룰렛 2판 창 움직임 확인 GIF (WndRoulette.update 흐름을 그대로 따라 그림, 게임 안 1칸 = 3픽셀)
# 실행: python3 mock_spin.py [칸번호 0~7]
import math, sys, random
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
W = Image.open(A + 'roulette_wheel.png'); B = Image.open(A + 'roulette_blur.png'); R = Image.open(A + 'roulette_rim.png')
P = Image.open(A + 'roulette_parts.png'); WE = Image.open(A + 'roulette_wedge.png')
CH = Image.open(A + 'chrome.png').convert('RGBA')
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
JW = 18.0; NW = (360 - JW) / 7
NAMES = ['맹공', '질풍', '철벽', '정조준', '그림자 걸음', '급소', '흡혈', '잭팟']
EFF = ['주는 피해 +30%', '공격 속도 +50%', '최대 체력 25%의 보호막', '명중 +50%', '회피 +50%', '공격이 25% 확률로 피해 2배', '준 피해의 20%만큼 체력 회복', '서로 다른 버프 세 가지']
COL = [(255, 106, 106), (90, 216, 226), (122, 156, 255), (120, 220, 120), (184, 136, 240), (255, 168, 80), (255, 120, 188), (255, 224, 112)]
def sw(i): return JW if i == 7 else NW
def ss(i): return i * NW
res = int(sys.argv[1]) if len(sys.argv) > 1 else 4
random.seed(5)
Wd, Hd = 124, 0
cx, cy = 62, 12 + 7 + 56
Hd = int(cy + 56 + 4 + 16 + 22 + 18 + 1)
bulb_off = P.crop((0, 0, 18, 18)); bulb_on = P.crop((18, 0, 36, 18)); glow = P.crop((36, 0, 78, 42))
ptr = P.crop((78, 0, 126, 66)); hub = P.crop((126, 0, 222, 96)); gloss = P.crop((224, 30, 512, 318))
btn = P.crop((222, 0, 252, 24)); rib = P.crop((282, 0, 330, 24))
wedge = WE.crop((288 if res == 7 else 0, 0, 288 * (2 if res == 7 else 1), 288))

def nine(src, m, w, h):
    out = Image.new('RGBA', (w, h)); Wt, Ht = src.size
    for sx0, sx1, dx0, dx1 in [(0, m, 0, m), (m, Wt - m, m, w - m), (Wt - m, Wt, w - m, w)]:
        for sy0, sy1, dy0, dy1 in [(0, m, 0, m), (m, Ht - m, m, h - m), (Ht - m, Ht, h - m, h)]:
            if dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out

def rot_paste(cv, im, ox, oy, px, py, ang):
    # (ox,oy)=그림 안 회전 중심, (px,py)=화면(3배) 위치, ang 시계 방향
    big = Image.new('RGBA', (im.width * 2, im.height * 2)); big.alpha_composite(im, (im.width - ox, im.height - oy))
    r = big.rotate(-ang, resample=Image.BICUBIC, center=(im.width, im.height))
    cv.alpha_composite(r, (int(px - im.width), int(py - im.height)))

def text(d, s, x, y, size, col, center=None):
    f = ImageFont.truetype(FONT, size * 3)
    if center is not None:
        x = center - d.textlength(s, font=f) / 2
    d.text((x, y), s, font=f, fill=col)

margin = sw(res) * 0.18
local = ss(res) + margin + random.random() * (sw(res) - 2 * margin)
start = random.random() * 360
end = (-local) % 360
diff = (end - start) % 360
total = diff + 360 * 5
frames = []; durs = []
dt = 1 / 25
t = 0; prev = start; pA = 0; pV = 0; chase = 0; done = False; cel = 0; life = 0
while True:
    life += dt
    if not done:
        t += dt
        if t < 0.3:
            a = start - 16 * math.sin(t / 0.3 * math.pi / 2)
        else:
            k = min(1, (t - 0.3) / 3.4); inv = 1 - k
            a = start - 16 + (total + 16) * (1 - inv ** 4)
            if k >= 1: done = True; cel = 3 if res == 7 else 1.6; pV -= 120
        speed = abs(a - prev) / dt
        cross = 0
        for i in range(8):
            b = ss(i); cross += abs(math.floor((-prev - b) / 360) - math.floor((-a - b) / 360))
        if cross: pV -= min(28, 6 + speed * 0.02) * 14
        prev = a
        blur_a = max(0, min(0.85, (speed - 220) / 700))
        chase += speed * dt / 20
        lights = [((i + int(chase)) % 4) == 0 for i in range(24)]
    else:
        blur_a = 0
        if cel > 0:
            cel -= dt; per = 0.08 if res == 7 else 0.13
            on = int(cel / per) % 2 == 0
            lights = [on] * 24
        else:
            lights = [((i + (0 if int(life * 2.5) % 2 == 0 else 2)) % 4) == 0 for i in range(24)]
    pV += (-260 * pA - 14 * pV) * dt; pA += pV * dt; pA = max(-34, min(10, pA))
    # 그리기
    cv = Image.new('RGBA', ((Wd + 12) * 3, (Hd + 12) * 3), (0, 0, 0, 0))
    # 창 틀
    src = CH.crop((0, 0, 20, 20)); fr = Image.new('RGBA', (Wd + 12, Hd + 12))
    for sx0, sx1, dx0, dx1 in [(0, 6, 0, 6), (6, 14, 6, Wd + 6), (14, 20, Wd + 6, Wd + 12)]:
        for sy0, sy1, dy0, dy1 in [(0, 6, 0, 6), (6, 14, 6, Hd + 6), (14, 20, Hd + 6, Hd + 12)]:
            fr.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    cv.alpha_composite(fr.resize(cv.size, Image.NEAREST))
    O = 18
    X = lambda v: O + v * 3
    wh = W.rotate(-a, resample=Image.BICUBIC)
    if blur_a > 0: wh = Image.blend(wh, B.rotate(-a, resample=Image.BICUBIC), blur_a)
    cv.alpha_composite(wh, (int(X(cx) - 144), int(X(cy) - 144)))
    if done:
        wg = wedge.rotate(-(a + ss(res) + sw(res) / 2), resample=Image.BICUBIC)
        al = 0.55 + 0.35 * math.sin(life * 6)
        wg.putalpha(wg.getchannel('A').point(lambda v: int(v * al)))
        cv.alpha_composite(wg, (int(X(cx) - 144), int(X(cy) - 144)))
    cv.alpha_composite(gloss, (int(X(cx) - 144), int(X(cy) - 144)))
    cv.alpha_composite(R, (int(X(cx) - 168), int(X(cy) - 168)))
    for i in range(24):
        ang = math.radians(i * 15)
        bx, by = X(cx) + 155 * math.sin(ang), X(cy) - 155 * math.cos(ang)
        if lights[i]: cv.alpha_composite(glow, (int(bx - 21), int(by - 21)))
        cv.alpha_composite(bulb_on if lights[i] else bulb_off, (int(bx - 9), int(by - 9)))
    cv.alpha_composite(hub, (int(X(cx) - 48), int(X(cy) - 48)))
    rot_paste(cv, ptr, 24, 10, X(cx), X(cy - 59), pA)
    d = ImageDraw.Draw(cv)
    text(d, '운명의 룰렛', 0, X(2), 9, (255, 255, 68), center=X(Wd / 2))
    ry = cy + 56 + 4
    if done:
        tw = d.textlength(NAMES[res], font=ImageFont.truetype(FONT, 27)) / 3
        rw = max(60, tw + 18)
        cv.alpha_composite(nine(rib, 8, int(rw * 3), 45), (int(X((Wd - rw) / 2)), int(X(ry))))
        text(d, NAMES[res], 0, X(ry + 1), 9, COL[res], center=X(Wd / 2))
        text(d, EFF[res], 0, X(ry + 16), 6, (244, 232, 216), center=X(Wd / 2))
    else:
        text(d, '두근두근... 판이 돌고 있습니다', 0, X(ry + 16), 6, (184, 168, 184), center=X(Wd / 2))
    by = ry + 16 + 22
    cv.alpha_composite(nine(btn, 7, 72 * 3, 54), (int(X((Wd - 72) / 2)), int(X(by))))
    text(d, '확인' if done else '건너뛰기', 0, X(by + 2.5), 8, (255, 232, 160), center=X(Wd / 2))
    frames.append(cv.resize((cv.width * 2 // 3, cv.height * 2 // 3), Image.LANCZOS))
    if done and cel <= -1.2: break
    if done and cel <= 0: cel -= dt
out = '/home/claude/work/roulette/spin_%d.gif' % res
bg = [Image.alpha_composite(Image.new('RGBA', f.size, (40, 44, 40, 255)), f).convert('RGB') for f in frames]
bg[0].save(out, save_all=True, append_images=bg[1:], duration=40, loop=0)
bg[int(len(bg) * 0.2)].save('/home/claude/work/roulette/spin_fast.png'); bg[-1].save('/home/claude/work/roulette/spin_end.png')
print(out, len(bg))
