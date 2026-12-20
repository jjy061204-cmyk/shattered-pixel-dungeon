# 플래티넘 라운지 창 4판 확인 그림 (WndPlatinumShop 12-20 저녁 배치를 그대로 옮김, 게임 안 1칸 = 3픽셀)
# 실행: python3 mock_shop4.py [land]
import sys
from PIL import Image
import mock_shop as M
from mock_shop import Canvas, UI, KEEP, CHROME, Z

A = M.A
LOUNGE = Image.open(A + 'interfaces/platinum_lounge.png').convert('RGBA')
UI2 = Image.open(A + 'interfaces/platinum_shop.png').convert('RGBA')
ITEMS = Image.open(A + 'sprites/items.png').convert('RGBA')

def nine(r, w, h):
    x, y, W, H, l, t, rr, b = r
    w, h = int(round(w)), int(round(h))
    src = UI2.crop((x, y, x + W, y + H))
    out = Image.new('RGBA', (w, h))
    xs = [(0, l, 0, l), (l, W - rr, l, w - rr), (W - rr, W, w - rr, w)]
    ys = [(0, t, 0, t), (t, H - b, t, h - b), (H - b, H, h - b, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if dx1 <= dx0 or dy1 <= dy0 or sx1 <= sx0 or sy1 <= sy0: continue
            out.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out

PANEL = (0, 0, 24, 24, 7, 7, 7, 7); SLOT = (24, 0, 20, 20, 4, 4, 4, 4); SLOT_SEL = (44, 0, 20, 20, 5, 5, 5, 5)
TAB = (64, 0, 12, 16, 3, 4, 3, 2); TAB_SEL = (76, 0, 12, 18, 3, 4, 3, 3); BTN = (88, 0, 16, 14, 4, 4, 4, 4)
PILL = (136, 0, 14, 11, 4, 4, 4, 4); INSET = (150, 0, 14, 14, 4, 4, 4, 4); GRID = (184, 0, 24, 24, 6, 6, 6, 6)
DIV = (208, 0, 24, 3, 4, 0, 4, 0); SOLD = (208, 4, 14, 9, 4, 4, 4, 4); PRICE = (232, 0, 12, 9, 4, 4, 4, 4); HAVE = (232, 10, 10, 7, 3, 3, 3, 3)
GOLD = (255, 216, 96); CREAM = (244, 232, 216); DIM = (168, 148, 158); CHIPC = (232, 240, 255); RED = (255, 106, 106)
CHIPS = 64

def it(n):
    i = 50 * 16 + n
    x, y = (i % 16) * 16, (i // 16) * 16
    return ITEMS.crop((x, y, x + 16, y + 16))

CATS = [18, 1, 20, 23, 8, 13, 29]
CATALOG = [(0, 18), (1, 15), (2, 30), (3, 20), (19, 35), (20, 12), (21, 16), (22, 18), (4, 22), (23, 14), (24, 16), (25, 10)]
CHIP = UI2.crop((176, 0, 183, 7))

def tw_(s, size):
    return Canvas(200, 40).text(s, 0, 0, size, (0, 0, 0))

def pill(c, right, y):
    w, _ = tw_(str(CHIPS), 7)
    pw = w + 17
    c.img(nine(PILL, pw, 11), right - pw, y)
    c.img(CHIP, right - pw + 3, y + 2)
    c.text(str(CHIPS), right - pw + 12, y + 0.5, 7, CHIPC)

from PIL import ImageFont, ImageDraw
FONT = ImageFont.truetype(M.FONT, 7 * Z)

def lines_for(t, maxw):
    out, cur = [], ''
    for ch in t:
        if cur and FONT.getlength(cur + ch) / Z > maxw: out.append(cur); cur = ch
        else: cur += ch
    out.append(cur); return out

def bubble(c, sx, bottom, sw, top, msg, tail, tag):
    # 원래 글꼴(검은 테두리) + 크림색 글자, 어두운 말풍선 — WndPlatinumShop.say 와 같은 여백
    ls = lines_for(msg, sw - 12)
    mh = 9 * len(ls) - 2
    bh = max(18, min(bottom - top, mh + 12)); sy = bottom - bh
    c.img(M.nine((0, 32, 24, 20, 7), int(sw), int(bh)), sx, sy)
    if tail: c.img(UI2.crop((24, 38, 31, 45)), sx - 5, bottom - 13)
    d = ImageDraw.Draw(c.im)
    ty = sy + (bh - mh) / 2 + 1
    for i, l in enumerate(ls):
        d.text((round((sx + 6) * Z), round((ty + i * 9 - 1.5) * Z)), l, font=FONT, fill=(255, 242, 220),
               stroke_width=Z // 2 + 1, stroke_fill=(0, 0, 0))
    tw, _ = tw_(tag, 6)
    c.img(M.nine((32, 32, 14, 9, 4), int(tw + 8), 11), sx + 4, sy - 6)
    c.text(tag, sx + 8, sy - 5.5, 6, (255, 232, 160))

MSG = '여긴 칩으로만 계산해요. 금화는 슬롯에서 바꿔 오세요.'
MSG2 = '칩이 조금 모자라요. 슬롯 한 판 더 돌려 보실래요?'

def tabs_grid(c, tx0, ty, gx, gy, gw, gh, rows, sel=0, port=False):
    span = 128 - 6; tw = 16; gap = (span - 7 * tw) / 6
    for i, ic in enumerate(CATS):
        if i == sel: continue
        x = tx0 + i * (tw + gap)
        c.img(nine(TAB, tw, 14), x, ty + 2)
        icon = Image.blend(Image.new('RGBA', (16, 16)), it(ic), 0.55)
        c.img(icon, x, ty + 2 - 1)
    c.img(nine(GRID, gw, gh), gx, gy)
    x = tx0 + sel * (tw + gap)
    c.img(nine(TAB_SEL, tw, 19), x, ty)
    c.img(it(CATS[sel]), x, ty + 1 - 1)
    gap2 = (gw - 10 - 4 * 28) / 3
    for n in range(rows * 4):
        k, price = CATALOG[n % len(CATALOG)]
        cx, cy = gx + 5 + (n % 4) * (28 + gap2), gy + 5 + (n // 4) * 32
        c.img(nine(SLOT_SEL if n == 1 else SLOT, 28, 30), cx, cy)
        sold = (n == 4)
        icon = it(k)
        if sold: icon = Image.blend(Image.new('RGBA', (16, 16)), icon, 0.35)
        c.img(icon, cx + 6, cy + 3)
        c.img(nine(PRICE, 24, 9), cx + 2, cy + 19)
        ps = str(price); pw, _ = tw_(ps, 6)
        tot = 9 + pw; px = cx + (28 - tot) / 2
        c.img(CHIP, px, cy + 20)
        c.text(ps, px + 9, cy + 19.3, 6, DIM if sold else (CHIPC if price <= CHIPS else RED))
        if sold:
            c.img(nine(SOLD, 26, 9), cx + 1, cy + 6)
            c.text('품절', cx, cy + 6.5, 5, (255, 240, 224), center_w=28)
        if n == 2:
            hw, _ = tw_('x2', 5)
            c.img(nine(HAVE, hw + 4, 7), cx + 28 - hw - 5, cy + 1)
            c.text('x2', cx + 28 - hw - 3, cy + 0.7, 5, GOLD)
    py = gy + gh - 13
    c.img(nine(DIV, gw - 10, 3), gx + 5, py - 3)
    if port:
        w, _ = tw_(str(CHIPS), 7); pw = w + 17
        c.img(nine(PILL, pw, 11), gx + 6, py - 1); c.img(CHIP, gx + 9, py + 1); c.text(str(CHIPS), gx + 18, py - 0.5, 7, CHIPC)
    else: c.text('전체 · 30종', gx + 7, py, 6, DIM)
    right = gx + gw - 7
    c.img(UI2.crop((214, 14, 219, 21)), right - 7, py + 1)
    pw, _ = tw_('1/3', 6)
    c.text('1/3', right - 9 - 3 - pw, py, 6, CREAM)
    c.img(UI2.crop((220, 14, 225, 21)), right - 9 - 3 - pw - 3 - 7, py + 1)

def detail(c, dx, dy, dw, dh):
    narrow = dw < 100
    c.img(nine(PANEL, dw, dh), dx, dy)
    c.img(nine(INSET, 20, 20), dx + 6, dy + 6)
    c.img(it(1), dx + 8, dy + 8)
    _, nh = c.text('행운의 영약', dx + 30, dy + 6, 7, GOLD, maxw=dw - 36)
    tag = '영약 · 마시면 곧바로' + (' · 보유 0' if narrow else '')
    _, th = c.text(tag, dx + 30, dy + 6 + nh + 2, 5, DIM, maxw=dw - 36)
    divy = max(dy + 28, dy + 6 + nh + 2 + th + 2)
    c.img(nine(DIV, dw - 12, 3), dx + 6, divy)
    c.text('150턴 동안 쓰러뜨린 적이 금화를 떨어뜨림.', dx + 7, divy + 5, 6, CREAM, maxw=dw - 14)
    by = dy + dh - 19
    pw_, _ = tw_('15', 7)
    pw = 3 + 7 + 2 + pw_ + 4
    c.img(nine(PILL, pw, 12), dx + 6, by + 1)
    c.img(CHIP, dx + 9, by + 3)
    c.text('15', dx + 18, by + 1.5, 7, CHIPC)
    if not narrow: c.text('보유 0', dx + 6 + pw + 4, by + 3.5, 5, DIM)
    bw = 36 if narrow else 46
    c.img(nine(BTN, bw, 14), dx + dw - bw - 6, by)
    c.text('사기', dx + dw - bw - 6, by + 2.5, 6, (58, 32, 8), center_w=bw)

def port():
    rows = 3
    gh = rows * 32 + 19
    H = int(78 + gh + 2 + 62)
    c = Canvas(128, H)
    c.img(nine(PANEL, 128, 60), 0, 0)
    c.img(LOUNGE.crop((0, 0, 120, 52)), 4, 4)
    c.img(KEEP, 4, 6, 0.5)
    bubble(c, 46, 55, 77, 11, MSG2, True, '바니 - 상점 주인')
    tabs_grid(c, 3, 62, 0, 78, 128, gh, rows, port=True)
    detail(c, 0, 78 + gh + 2, 128, 62)
    return c

def land():
    headH = 94; H = headH + 2 + 74
    c = Canvas(88 + 4 + 128, H)
    c.img(nine(PANEL, 88, headH), 0, 0)
    c.img(LOUNGE.crop((128, 86 - (headH - 8), 208, 86)), 4, 4)
    c.text('래빗 홀', 7, 6, 7, GOLD)
    pill(c, 82, 5)
    c.img(KEEP, (88 - 55) / 2, 16, 0.5)
    bubble(c, 5, headH - 5, 78, 20, MSG2, False, '바니 - 상점 주인')
    detail(c, 0, headH + 2, 88, 74)
    gh = H - 16; rows = max(2, min(4, int((gh - 19) // 32)))
    tabs_grid(c, 92 + 3, 0, 92, 16, 128, gh, rows)
    return c

if __name__ == '__main__':
    is_land = len(sys.argv) > 1 and sys.argv[1] == 'land'
    c = land() if is_land else port()
    W, H = c.w + 12, c.h + 12
    out = M.chrome(c.w, c.h)
    out.alpha_composite(c.im, (6 * Z, 6 * Z))
    bg = Image.new('RGBA', out.size, (24, 22, 28, 255)); bg.alpha_composite(out)
    bg.save('/home/claude/work/px3/mock4_%s.png' % ('land' if is_land else 'port'))
