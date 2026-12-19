# 플래티넘 라운지 창 확인 그림 (WndPlatinumShop 배치를 그대로 옮겨 그림, 게임 안 1칸 = 3픽셀)
# 실행: python3 mock_shop.py [land]
import sys
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
Z = 3
UI = Image.open(A + 'interfaces/platinum_shop.png').convert('RGBA')
KEEP = Image.open(A + 'interfaces/platinum_keeper.png').convert('RGBA')
ITEMS = Image.open(A + 'sprites/items.png').convert('RGBA')
CHROME = Image.open(A + 'interfaces/chrome.png').convert('RGBA')
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'

def nine(r, w, h):
    x, y, W, H, m = r
    src = UI.crop((x, y, x + W, y + H))
    out = Image.new('RGBA', (w, h))
    def part(sx0, sy0, sx1, sy1, dx0, dy0, dx1, dy1):
        if dx1 <= dx0 or dy1 <= dy0: return
        out.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    xs = [(0, m, 0, m), (m, W - m, m, w - m), (W - m, W, w - m, w)]
    ys = [(0, m, 0, m), (m, H - m, m, h - m), (H - m, H, h - m, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            part(sx0, sy0, sx1, sy1, dx0, dy0, dx1, dy1)
    return out

class Canvas:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.im = Image.new('RGBA', (w * Z, h * Z), (0, 0, 0, 0))
    def img(s, im, x, y, scale=1.0):
        im2 = im.resize((max(1, round(im.width * scale * Z)), max(1, round(im.height * scale * Z))), Image.NEAREST)
        s.im.alpha_composite(im2, (round(x * Z), round(y * Z)))
    def text(s, t, x, y, size, color, maxw=None, center_w=None):
        f = ImageFont.truetype(FONT, int(size * Z))
        d = ImageDraw.Draw(s.im)
        lines = []
        for para in t.split('\n'):
            cur = ''
            for ch in para:
                if maxw and d.textlength(cur + ch, font=f) > maxw * Z and cur:
                    lines.append(cur); cur = ch
                else: cur += ch
            lines.append(cur)
        lh = size * Z * 1.15
        wmax = max(d.textlength(l, font=f) for l in lines) / Z
        if center_w is not None: x = x + (center_w - wmax) / 2
        for i, l in enumerate(lines):
            d.text((x * Z, y * Z + i * lh - size * Z * 0.15), l, font=f, fill=color)
        return wmax, len(lines) * lh / Z

def item(idx):
    x, y = (idx % 16) * 16, (idx // 16) * 16
    return ITEMS.crop((x, y, x + 16, y + 16))

MOD_PLAT = 50 * 16
IDX = {'TONIC_REVERSAL': 0, 'TONIC_FORTUNE': 1, 'TONIC_LASTSTAND': 2, 'TONIC_FOCUS': 3, 'ARCANA': 4, 'ANKH': 5,
       'WHET': 6, 'FEATHER': 7, 'RIBBON': 8, 'CHIP': 9, 'BELL': 10, 'KNOT': 11, 'FANG': 12,
       'T_FIRE': 13, 'T_POISON': 14, 'T_PARA': 15, 'T_FROST': 16, 'T_SHOCK': 17, 'PCHIP': 18}
def pitem(k): return item(MOD_PLAT + IDX[k])
CAT = [('PCHIP', '전체'), ('TONIC_FORTUNE', '영약'), ('ARCANA', '카드'), ('CHIP', '부착물'), ('ANKH', '앙크'), ('T_FIRE', '부적')]
CATALOG = [('TONIC_REVERSAL', '역전의 영약', 18), ('TONIC_FORTUNE', '행운의 영약', 15), ('TONIC_LASTSTAND', '배수진의 영약', 30),
           ('TONIC_FOCUS', '필중의 영약', 20), ('ARCANA', '1회용 아르카나 카드', 22), ('WHET', '숫돌 조각', 45), ('FEATHER', '행운의 깃털', 40),
           ('RIBBON', '처형인의 리본', 45)]
PANEL = (0, 0, 24, 24, 5); CARD = (24, 0, 24, 24, 4); CARD_SEL = (48, 0, 24, 24, 4); TAB = (72, 0, 16, 14, 3); TAB_SEL = (88, 0, 16, 14, 3)
BTN = (104, 0, 24, 16, 5); BUBBLE = (152, 0, 16, 16, 4); PILL = (184, 0, 16, 11, 4)
GOLD = (255, 216, 96); CREAM = (244, 232, 216); DIM = (154, 138, 152)
CHIPS = 37

def bubble(c, sx, bottom, sw, top, msg, tail=True):
    tmp = Canvas(200, 80)
    mw, mh = tmp.text(msg, 0, 0, 6, (0, 0, 0), maxw=sw - 10)
    bh = max(18, min(bottom - top, mh + 10))
    sy = bottom - bh
    c.img(nine((0, 32, 24, 20, 7), int(sw), int(bh)), sx, sy)
    if tail: c.img(UI.crop((24, 38, 31, 45)), sx - 5, bottom - 13)
    c.text(msg, sx + 5, sy + (bh - mh) / 2 + 0.5, 6, (74, 42, 42), maxw=sw - 10)
    tw, _ = tmp.text('바니', 0, 0, 5, (0, 0, 0))
    c.img(nine((32, 32, 14, 9, 4), int(tw + 8), 9), sx + 4, sy - 5)
    c.text('바니', sx + 8, sy - 4.5, 5, (255, 232, 160))

def header_h(c, x, y, w, h):
    c.img(nine(PANEL, w, h), x, y)
    c.img(KEEP, x + 2, y + h - 51, 0.5)
    c.text('래빗 홀', x + 60, y + 4, 8, GOLD)
    bubble(c, x + 63, y + h - 3, w - 66, y + 19, MSG)
    pill(c, x + w - 4, y + 3)

MSG = '칩만 있으면 뭐든 드릴게요. 금화는 사양이에요!'

def pill(c, right, y):
    tmp = Canvas(60, 20)
    tw, _ = tmp.text(str(CHIPS), 0, 0, 7, (0, 0, 0))
    pw = tw + 17
    c.img(nine(PILL, int(pw), 11), right - pw, y)
    c.img(UI.crop((176, 0, 183, 7)), right - pw + 3, y + 2)
    c.text(str(CHIPS), right - pw + 12, y + 0.5, 7, (232, 240, 255))

def body(c, x, y, rows, detail_xywh, dh=56):
    tw = (128 - 5) / 6
    for i, (k, n) in enumerate(CAT):
        tx = x + i * (tw + 1)
        c.img(nine(TAB_SEL if i == 0 else TAB, int(tw), 18), tx, y)
        ic = pitem(k)
        if i != 0: ic = Image.blend(Image.new('RGBA', ic.size, (0, 0, 0, 0)), ic, 0.6)
        c.img(ic, tx + (tw - 16) / 2, y + 1)
    gy = y + 20
    gap = (128 - 4 * 30) / 3
    for n in range(rows * 4):
        k, name, price = CATALOG[n % len(CATALOG)]
        cx, cy = x + (n % 4) * (30 + gap), gy + (n // 4) * 34
        c.img(nine(CARD_SEL if n == 1 else CARD, 30, 32), cx, cy)
        c.img(pitem(k), cx + 7, cy + 3)
        ps = str(price)
        tmp = Canvas(60, 20); pw, _ = tmp.text(ps, 0, 0, 6, (0, 0, 0))
        tot = 9 + pw
        c.img(UI.crop((176, 0, 183, 7)), cx + (30 - tot) / 2, cy + 22)
        c.text(ps, cx + (30 - tot) / 2 + 9, cy + 21.5, 6, (232, 240, 255) if price <= CHIPS else (255, 106, 106))
        if n == 2: c.text('x2', cx + 22, cy + 2, 5, GOLD)
    py = gy + rows * 34
    c.text('전체 · 18종', x + 1, py + 1, 6, DIM)
    c.text('<', x + 128 - 38, py - 1, 8, GOLD); c.text('1/3', x + 128 - 28, py + 1, 6, CREAM); c.text('>', x + 128 - 8, py - 1, 8, GOLD)
    dx, dy, dw = detail_xywh
    c.img(nine(PANEL, int(dw), dh), dx, dy)
    c.img(pitem('TONIC_FORTUNE'), dx + 6, dy + 5)
    c.text('행운의 영약', dx + 25, dy + 5, 7, GOLD)
    c.text('영약 · 마시면 곧바로', dx + 25, dy + 15, 5, DIM)
    c.text('150턴 동안 쓰러뜨린 적이 금화를 떨어뜨림.', dx + 6, dy + 22, 6, CREAM, maxw=dw - 12)
    by = dy + dh - 16
    c.img(UI.crop((176, 0, 183, 7)), dx + 6, by + 4)
    c.text('15', dx + 15, by + 3, 8, (232, 240, 255))
    c.text('보유 0', dx + 30, by + 5, 5, DIM)
    bw = min(44, dw / 2 - 4)
    c.img(nine(BTN, int(bw), 13), dx + dw - bw - 5, by)
    c.text('사기', dx + dw - bw - 5, by + 3, 6, (58, 32, 8), center_w=bw)

def chrome(w, h):
    # 원작 창 틀 (chrome.png 왼쪽 위 20x20, 여백 6)
    src = CHROME.crop((0, 0, 20, 20))
    out = Image.new('RGBA', ((w + 12) * Z, (h + 12) * Z))
    m = 6
    big = Image.new('RGBA', (w + 12, h + 12))
    for sx0, sx1, dx0, dx1 in [(0, m, 0, m), (m, 20 - m, m, w + 12 - m), (20 - m, 20, w + 12 - m, w + 12)]:
        for sy0, sy1, dy0, dy1 in [(0, m, 0, m), (m, 20 - m, m, h + 12 - m), (20 - m, 20, h + 12 - m, h + 12)]:
            big.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return big.resize(((w + 12) * Z, (h + 12) * Z), Image.NEAREST)

if __name__ == '__main__':
    land = len(sys.argv) > 1 and sys.argv[1] == 'land'
    if not land:
        W, rows = 128, 2
        H = int(62 + 20 + rows * 34 + 10 + 52)
        c = Canvas(W, H)
        header_h(c, 0, 0, 128, 60)
        body(c, 0, 62, rows, (0, 62 + 20 + rows * 34 + 10, 128), 52)
    else:
        W, H = 88 + 4 + 128, 94 + 2 + 66
        c = Canvas(W, H)
        c.img(nine(PANEL, 88, 94), 0, 0)
        c.text('래빗 홀', 5, 4, 8, GOLD)
        pill(c, 84, 3)
        c.img(KEEP, (88 - 55) / 2, 15, 0.5)
        bubble(c, 4, 91, 80, 20, MSG, tail=False)
        rows = max(2, min(4, int((H - 20 - 10) / 34)))
        body(c, 92, 0, rows, (0, 96, 88), 66)
    out = Image.new('RGBA', ((W + 12) * Z + 40, (H + 12) * Z + 40), (40, 44, 40, 255))
    out.alpha_composite(chrome(W, H), (20, 20))
    out.alpha_composite(c.im, (20 + 6 * Z, 20 + 6 * Z))
    out.save('/home/claude/work/px2/mock_shop_%s.png' % ('land' if land else 'port'))
