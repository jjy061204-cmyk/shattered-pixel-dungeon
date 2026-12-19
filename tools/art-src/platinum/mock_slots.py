# 슬롯머신 창 확인 그림 (WndSlots 배치 그대로, 게임 안 1칸 = 3픽셀) — 왼쪽: 당기기 전, 오른쪽: 7 셋 당첨·레버 내림
import math
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
SM = Image.open(A + 'interfaces/slot_machine.png'); SL = Image.open(A + 'interfaces/slots.png'); PX = Image.open(A + 'interfaces/roulette_px.png')
CH = Image.open(A + 'interfaces/chrome.png').convert('RGBA')
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
PF = A + 'fonts/pixel_font.ttf'
Z = 3; W = 130; MX = 1
WIN = [(18, 32, 43, 73), (45, 32, 70, 73), (72, 32, 97, 73)]
BULBS = [(10, 26), (13, 18), (21, 13), (38, 10), (48, 6), (67, 6), (79, 10), (96, 13), (103, 18), (106, 26)]
STRIP = ['CHERRY', 'BELL', 'BAR', 'CHERRY', 'CLOVER', 'BELL', 'SEVEN', 'CHERRY', 'BAR', 'PLATINUM', 'BELL', 'CLOVER']
def nine(src, m, w, h):
    out = Image.new('RGBA', (w, h)); Wt, Ht = src.size
    for sx0, sx1, dx0, dx1 in [(0, m, 0, m), (m, Wt - m, m, w - m), (Wt - m, Wt, w - m, w)]:
        for sy0, sy1, dy0, dy1 in [(0, m, 0, m), (m, Ht - m, m, h - m), (Ht - m, Ht, h - m, h)]:
            if dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out
def window(ks, lever, lit, result, lcd):
    H = 106 + 3 + 9 + 17 + 16 + 20 + 15
    cv = Image.new('RGBA', (W + 12, H + 12)); O = 6
    cv.alpha_composite(nine(CH.crop((0, 0, 20, 20)), 6, W + 12, H + 12))
    for i, (x0, y0, x1, y1) in enumerate(WIN):
        ww, wh = x1 - x0 + 1, y1 - y0 + 1
        cv.paste((244, 238, 220, 255), (O + MX + x0, O + y0, O + MX + x1 + 1, O + y1 + 1))
        top = int((ks[i] * 16 + 8 - wh / 2) % 192)
        cv.alpha_composite(SL.crop((0, top, 16, top + wh)), (O + MX + x0 + (ww - 16) // 2, O + y0))
    cv.alpha_composite(SM.crop((0, 0, 108, 106)), (O + MX, O))
    pl = Image.new('RGBA', (WIN[2][2] - WIN[0][0] + 1, 1), (224, 40, 56, 170))
    cv.alpha_composite(pl, (O + MX + WIN[0][0], O + WIN[0][1] + 21))
    cv.alpha_composite(SM.crop((108 + lever * 20, 0, 128 + lever * 20, 106)), (O + MX + 108, O))
    for i, (bx, by) in enumerate(BULBS):
        if lit[i]: cv.alpha_composite(PX.crop((118, 0, 125, 7)), (O + MX + bx - 3, O + by - 3))
        else: cv.alpha_composite(SM.crop((168, 0, 173, 5)), (O + MX + bx - 2, O + by - 2))
    y = 106 + 3 + 9 + 17
    bw = (W - 6) / 4
    for i in range(4):
        cv.alpha_composite(nine(PX.crop((138, 32, 154, 44)), 4, round(bw), 14), (O + round(i * (bw + 2)), O + y))
    cv.alpha_composite(nine(PX.crop((138, 32, 154, 44)), 4, W, 18), (O, O + y + 16))
    cv.alpha_composite(nine(PX.crop((138, 32, 154, 44)), 4, W // 2 - 1, 15), (O, O + y + 36))
    cv.alpha_composite(nine(PX.crop((138, 32, 154, 44)), 4, W // 2 - 1, 15), (O + W // 2 + 1, O + y + 36))
    big = cv.resize((cv.width * Z, cv.height * Z), Image.NEAREST)
    d = ImageDraw.Draw(big)
    def text(s, x, y, size, col, center=None, font=FONT):
        f = ImageFont.truetype(font, int(size * Z))
        if center is not None: x = center - d.textlength(s, font=f) / Z / 2
        d.text(((O + x) * Z, (O + y) * Z), s, font=f, fill=col)
    text('BET 100', MX + 15, 79, 5, (255, 216, 96), font=PF)
    if lcd: text(lcd, MX + 98 - 5 * len(lcd) * 0.6, 79, 5, (216, 240, 255), font=PF)
    text('금화 1240 · 플래티넘 칩 37', 0, 106 + 3, 6, (255, 255, 255), center=W / 2)
    text(result[0], 0, 106 + 12, 7, result[1], center=W / 2)
    for i, b in enumerate(('50', '100', '250', '500')):
        text(b, 0, y + 2, 7, (255, 255, 102) if i == 1 else (184, 154, 138), center=round(i * (bw + 2)) + bw / 2)
    text('레버 당기기 (금화 100)', 0, y + 19, 8, (255, 232, 160), center=W / 2)
    text('배당표', 0, y + 38, 7, (255, 232, 160), center=W / 4)
    text('플래티넘 상점', 0, y + 38, 7, (255, 232, 160), center=W * 3 / 4)
    return big
a = window([4, 9, 1], 0, [i % 2 == 0 for i in range(10)], ('판돈을 고르고 레버를 당기세요', (184, 168, 184)), '')
b = window([6, 6, 6], 2, [True] * 10, ('7 · 7 · 7  플래티넘 칩 +400', (255, 224, 96)), 'WIN 400')
c = Image.new('RGBA', (a.width * 2 + 20, a.height), (40, 44, 40, 255)); c.alpha_composite(a, (0, 0)); c.alpha_composite(b, (a.width + 20, 0))
c.save('/home/claude/work/px/mock_slots.png'); print('ok')
