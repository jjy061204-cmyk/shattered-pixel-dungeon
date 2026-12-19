# 운명의 룰렛 도트판 창 움직임 확인 GIF (WndRoulette.update 흐름 그대로, 게임 안 1칸 = 3픽셀)
# 실행: python3 mock_px.py [칸번호 0~7]
import math, sys, random
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
FR = Image.open(A + 'roulette_frames.png'); PX = Image.open(A + 'roulette_px.png'); SP = Image.open(A + 'roulette_spot.png')
CH = Image.open(A + 'chrome.png').convert('RGBA')
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
JW = 18.0; NW = (360 - JW) / 7
NAMES = ['맹공', '질풍', '철벽', '정조준', '그림자 걸음', '급소', '흡혈', '잭팟']
EFF = ['주는 피해 +30%', '공격 속도 +50%', '최대 체력 25%의 보호막', '명중 +50%', '회피 +50%', '공격이 25% 확률로 피해 2배', '준 피해의 20%만큼 체력 회복', '서로 다른 버프 세 가지']
COL = [(255, 106, 106), (90, 216, 226), (122, 156, 255), (120, 220, 120), (184, 136, 240), (255, 168, 80), (255, 120, 188), (255, 224, 112)]
def sw(i): return JW if i == 7 else NW
def ss(i): return i * NW
res = int(sys.argv[1]) if len(sys.argv) > 1 else 4
random.seed(7)
Z = 3
W = 124; cx = 62; cy = 12 + 7 + 56
H = int(cy + 56 + 4 + 16 + 22 + 18 + 1)
stops = [k for k in range(72) if ss(res) + 6 <= k * 5 <= ss(res) + sw(res) - 6]
local = random.choice(stops) * 5
start = random.randrange(72) * 5
total = ((-local) % 360 - start) % 360 + 360 * 5

def nine(src, m, w, h):
    out = Image.new('RGBA', (w, h)); Wt, Ht = src.size
    for sx0, sx1, dx0, dx1 in [(0, m, 0, m), (m, Wt - m, m, w - m), (Wt - m, Wt, w - m, w)]:
        for sy0, sy1, dy0, dy1 in [(0, m, 0, m), (m, Ht - m, m, h - m), (Ht - m, Ht, h - m, h)]:
            if dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out

def frame_img(a, fast):
    k = round(a / 5) % 72 + (72 if fast else 0)
    return FR.crop(((k % 12) * 98, (k // 12) * 98, (k % 12) * 98 + 98, (k // 12) * 98 + 98))

frames = []
t = 0; prev = start; pA = 0; pV = 0; chase = 0; done = False; cel = 0; life = 0; dt = 1 / 25; tail = 0
while True:
    life += dt
    if not done:
        t += dt
        if t < 0.3: a = start - 16 * math.sin(t / 0.3 * math.pi / 2)
        else:
            k = min(1, (t - 0.3) / 3.4); inv = 1 - k
            a = start - 16 + (total + 16) * (1 - inv ** 4)
            if k >= 1: done = True; cel = 3 if res == 7 else 1.6; pV -= 120; a = start + total
        speed = abs(a - prev) / dt
        cross = sum(abs(math.floor((-prev - ss(i)) / 360) - math.floor((-a - ss(i)) / 360)) for i in range(8))
        if cross: pV -= min(28, 6 + speed * 0.02) * 14
        prev = a; fast = speed > 520 and not done
        chase += speed * dt / 20
        lights = [((i + int(chase)) % 4) == 0 for i in range(24)]
    else:
        fast = False
        if cel > 0:
            cel -= dt; per = 0.08 if res == 7 else 0.13
            lights = [int(cel / per) % 2 == 0] * 24
        else:
            lights = [((i + (0 if int(life * 2.5) % 2 == 0 else 2)) % 4) == 0 for i in range(24)]
            tail += dt
    pV += (-260 * pA - 14 * pV) * dt; pA += pV * dt; pA = max(-34, min(10, pA))
    cv = Image.new('RGBA', (W + 12, H + 12), (0, 0, 0, 0))
    cv.alpha_composite(nine(CH.crop((0, 0, 20, 20)), 6, W + 12, H + 12))
    O = 6
    cv.alpha_composite(frame_img(a, fast), (O + cx - 49, O + cy - 49))
    if done and int(life * 5) % 2 == 0: cv.alpha_composite(SP, (O + cx - 49, O + cy - 49))
    cv.alpha_composite(PX.crop((0, 0, 112, 112)), (O + cx - 56, O + cy - 56))
    for i in range(24):
        ang = math.radians(i * 15)
        bx, by = cx + 51.9 * math.sin(ang), cy - 51.9 * math.cos(ang)
        if lights[i]: cv.alpha_composite(PX.crop((118, 0, 125, 7)), (O + round(bx - 3.5), O + round(by - 3.5)))
        cv.alpha_composite(PX.crop((112, 0, 115, 3)), (O + round(bx - 1.5), O + round(by - 1.5)))
        if lights[i]: cv.alpha_composite(PX.crop((115, 0, 118, 3)), (O + round(bx - 1.5), O + round(by - 1.5)))
    cv.alpha_composite(PX.crop((112, 32, 138, 58)), (O + cx - 13, O + cy - 13))
    pi = max(0, min(4, round((pA + 30) / 10)))
    cv.alpha_composite(PX.crop((112 + pi * 24, 8, 136 + pi * 24, 32)), (O + cx - 12, O + cy - 52 - 6))
    ry = cy + 56 + 4; by = ry + 38
    if done:
        cv.alpha_composite(nine(PX.crop((170, 32, 190, 44)), 5, 70, 14), (O + (W - 70) // 2, O + ry))
    cv.alpha_composite(nine(PX.crop((138, 32, 154, 44)), 4, 72, 18), (O + (W - 72) // 2, O + by))
    big = cv.resize((cv.width * Z, cv.height * Z), Image.NEAREST)
    d = ImageDraw.Draw(big)
    def text(s, y, size, col):
        f = ImageFont.truetype(FONT, size * Z)
        d.text(((O + W / 2) * Z - d.textlength(s, font=f) / 2, (O + y) * Z), s, font=f, fill=col)
    text('운명의 룰렛', 2, 9, (255, 255, 68))
    if done:
        text(NAMES[res], ry + 1, 9, COL[res]); text(EFF[res], ry + 16, 6, (244, 232, 216))
    else:
        text('두근두근... 판이 돌고 있습니다', ry + 16, 6, (184, 168, 184))
    text('확인' if done else '건너뛰기', by + 2.5, 8, (255, 232, 160))
    frames.append(big)
    if done and tail > 0.8: break
bg = [Image.alpha_composite(Image.new('RGBA', f.size, (40, 44, 40, 255)), f).convert('RGB') for f in frames]
out = '/home/claude/work/px/roulette_px_%d.gif' % res
bg[0].save(out, save_all=True, append_images=bg[1:], duration=40, loop=0)
bg[int(len(bg) * 0.25)].save('/home/claude/work/px/rpx_fast.png'); bg[-1].save('/home/claude/work/px/rpx_end.png')
print(out, len(bg))
