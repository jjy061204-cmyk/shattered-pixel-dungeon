# 구현한 뽑기 창을 실제 그림(gacha.png·items.png·chrome.png)으로 짜 맞춘 목업 (게임 화면 근사, 논리 픽셀 3배)
import sys
sys.path.insert(0, '/tmp/mock')
from PIL import Image, ImageDraw, ImageFont
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
S = 3
CH = Image.open(A + 'interfaces/chrome.png').convert('RGBA')
GA = Image.open(A + 'interfaces/gacha.png').convert('RGBA')
IT = Image.open(A + 'sprites/items.png').convert('RGBA')
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(px): return ImageFont.truetype(FB, px, index=1)

def nine(src, l, t, r, b, w, h):
    sx, sy, sw, sh = src
    img = CH.crop((sx, sy, sx + sw, sy + sh))
    out = Image.new('RGBA', (w, h))
    xs = [(0, l, 0, l), (l, sw - r, l, w - r), (sw - r, sw, w - r, w)]
    ys = [(0, t, 0, t), (t, sh - b, t, h - b), (sh - b, sh, h - b, h)]
    for (a0, a1, b0, b1) in xs:
        for (c0, c1, d0, d1) in ys:
            if a1 <= a0 or c1 <= c0 or b1 <= b0 or d1 <= d0: continue
            out.paste(img.crop((a0, c0, a1, c1)).resize((b1 - b0, d1 - d0), Image.NEAREST), (b0, d0))
    return out
WINDOW = ((0, 0, 20, 20), 6, 6, 6, 6)
RED = ((38, 0, 6, 6), 2, 2, 2, 2)

def ga(x, y, w, h): return GA.crop((x, y, x + w, y + h))
def item(idx):
    x = (idx % 16) * 16; y = (idx // 16) * 16
    return IT.crop((x, y, x + 16, y + 16))
def xy(x, y): return (x - 1) + 16 * (y - 1)

class Win:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0))
        self.px.alpha_composite(nine(*WINDOW, w + 12, h + 12), (0, 0))
        self.texts = []
    def paste(self, im, x, y, scale=1, alpha=1.0):
        if scale != 1: im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        if alpha < 1:
            a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
        self.px.alpha_composite(im, (int(x) + 6, int(y) + 6))
    def rect(self, x0, y0, x1, y1, c):
        ImageDraw.Draw(self.px).rectangle((x0 + 6, y0 + 6, x1 + 6, y1 + 6), fill=c)
    def button(self, x, y, w, h):
        self.px.alpha_composite(nine(*RED, w, h), (x + 6, y + 6))
    def text(self, x, y, s, size, color=(255, 255, 255), anchor='la'):
        self.texts.append((x + 6, y + 6, s, size, color, anchor))
    def render(self):
        big = self.px.resize((self.px.width * S, self.px.height * S), Image.NEAREST)
        d = ImageDraw.Draw(big)
        for (x, y, s, size, color, anchor) in self.texts:
            d.text((x * S, y * S), s, font=font(size * S), fill=color, anchor=anchor)
        return big

def banner_page(win, idx, x0, y0, vw, name, tag, sub, feats, hl=(255, 233, 168)):
    left = (160 - vw) // 2
    win.paste(ga(left, idx * 80, vw, 80), x0, y0)
    ox = min(x0 + 114 - left, x0 + vw - (37 if len(feats) > 1 else 27)); oy = y0 + 40
    halo = ga(206, 68, 50, 50)
    tint = (156, 240, 255) if idx == 1 else (255, 224, 138)
    hl_im = Image.new('RGBA', halo.size, tint + (0,)); hl_im.putalpha(halo.split()[3].point(lambda v: int(v * 0.5)))
    win.paste(hl_im, ox - 25, oy - 25)
    if len(feats) == 1:
        win.paste(item(feats[0]), ox - 24, oy - 24, 3)
    else:
        for i, f in enumerate(feats):
            dx = (i - 1) * 18; dy = abs(i - 1) * 6
            win.paste(item(f), ox + dx - 16, oy + dy - 16, 2)
    win.paste(ga(160, 68 + idx * 10, 46, 10), x0 + 4, y0 + 4)
    win.text(x0 + 4 + 23, y0 + 4 + 5, tag, 6, (255, 255, 255), 'mm')
    tx = x0 + 17
    win.rect(tx - 3, y0 + 16, tx + 52, y0 + 46, (0, 0, 0, 90))
    win.text(tx, y0 + 18, name, 9, hl)
    lines = sub.split('\n')
    for i, l in enumerate(lines):
        win.text(tx, y0 + 31 + i * 8, l, 6, (255, 220, 120) if i == 1 else (255, 255, 255))
    # 테두리
    win.rect(x0, y0, x0 + vw - 1, y0, (26, 12, 20, 255)); win.rect(x0, y0 + 79, x0 + vw - 1, y0 + 79, (26, 12, 20, 255))
    win.rect(x0, y0, x0, y0 + 79, (26, 12, 20, 255)); win.rect(x0 + vw - 1, y0, x0 + vw - 1, y0 + 79, (26, 12, 20, 255))
    g = (200, 150, 60, 220)
    win.rect(x0 + 1, y0 + 1, x0 + vw - 2, y0 + 1, g); win.rect(x0 + 1, y0 + 78, x0 + vw - 2, y0 + 78, g)
    win.rect(x0 + 1, y0 + 1, x0 + 1, y0 + 78, g); win.rect(x0 + vw - 2, y0 + 1, x0 + vw - 2, y0 + 78, g)
    win.paste(ga(220, 30, 11, 13), x0 + 3, y0 + 33)
    win.paste(ga(231, 30, 11, 13), x0 + vw - 14, y0 + 33)

JACK = xy(1, 44) + 7; ROYAL = xy(1, 44) + 8; SUIT = xy(1, 44) + 9
DICE = xy(1, 44) + 4; RAKE = xy(1, 44) + 5; CHIPM = xy(1, 44) + 6

def main_window(bidx, name, tag, sub, feats, note, guaranteed=False):
    W, H = 150, 186
    w = Win(W, H)
    w.text(0, 1, '행운의 뽑기', 9, (255, 255, 68))
    w.paste(ga(211, 30, 9, 9), W - 24, 2)
    w.text(W - 13, 1, '23', 8, (255, 224, 128))
    banner_page(w, bidx, 0, 14, W, name, tag, sub, feats)
    # 쪽 점
    x = (W - 15) // 2
    for i in range(3):
        if i == bidx: w.paste(ga(194, 44, 5, 3), x, 97); x += 7
        else: w.paste(ga(190, 44, 3, 3), x, 97); x += 5
    w.text(W / 2, 103, '5성 5% · 4성 15% · 3성 80%', 6, (255, 255, 255), 'ma')
    w.text(W / 2, 112, '5성 확정까지 37회 · 4성 이상 확정까지 6회', 6, (255, 255, 255), 'ma')
    w.text(W / 2, 120, note, 6, (255, 255, 68) if guaranteed else (255, 255, 255), 'ma')
    w.text(W / 2, 130, '다음 칩: 적 7/10 · 챔피언 1/3', 6, (255, 255, 255), 'ma')
    half = (W - 2) // 2
    w.button(0, 141, half, 14); w.text(half / 2, 148, '확률 정보', 7, (255, 255, 255), 'mm')
    w.button(half + 2, 141, half, 14); w.text(half + 2 + half / 2, 148, '뽑기 기록', 7, (255, 255, 255), 'mm')
    w.button(0, 157, half, 18); w.paste(ga(211, 30, 9, 9), 8, 161); w.text(half / 2 + 6, 166, '1회 뽑기 (1)', 7, (255, 255, 255), 'mm')
    w.button(half + 2, 157, half, 18); w.paste(ga(211, 30, 9, 9), half + 8, 161); w.text(half + 2 + half / 2 + 6, 166, '10회 뽑기 (10)', 7, (255, 224, 128), 'mm')
    return w

def reveal_window():
    W = 150
    w = Win(W, 118)
    w.text(W / 2, 1, '로열 카지노', 9, (255, 255, 68), 'ma')
    POT = xy(1, 30) if False else None
    res = [(3, xy(9, 2) + 0), (3, xy(1, 22) + 2), (4, DICE), (3, xy(1, 24) + 4), (3, xy(1, 33) + 0),
           (3, xy(1, 22) + 5), (5, JACK), (3, xy(1, 23) + 1), (4, xy(1, 9) + 3), (3, xy(1, 33) + 3)]
    for i, (s, im) in enumerate(res):
        row, col = i // 5, i % 5
        x = 12 + col * 26; y = 17 + row * 34
        if s >= 4:
            gl = ga(160, 30, 30, 38)
            col_t = (255, 212, 90) if s == 5 else (200, 140, 255)
            t = Image.new('RGBA', gl.size, col_t + (0,)); t.putalpha(gl.split()[3].point(lambda v: int(v * 0.55)))
            w.paste(t, x - 4, y - 4)
        w.paste(ga(182 + (s - 3) * 22, 0, 22, 30), x, y)
        w.paste(item(im), x + 3, y + 4)
        sw = s * 4 + 1
        sx = x + 11 - sw // 2
        for k in range(s):
            w.paste(ga(190 + (5 - s) * 5, 37, 5, 5), sx + k * 4, y + 22)
    w.text(W / 2, 90, '카드를 누르면 아이템 정보를 봅니다', 6, (170, 170, 170), 'ma')
    half = (W - 2) // 2
    w.button(0, 100, half, 18); w.text(half / 2, 109, '확인', 8, (255, 255, 255), 'mm')
    w.button(half + 2, 100, half, 18); w.paste(ga(211, 30, 9, 9), half + 10, 104); w.text(half + 2 + half / 2 + 5, 109, '10회 더 (10)', 8, (255, 255, 255), 'mm')
    return w

if __name__ == '__main__':
    a = main_window(0, '로열 카지노', '픽업', '5성 전용 장비\n잭팟 확률 UP!', [JACK], '5성이 나오면 절반은 픽업 장비').render()
    b = main_window(1, '골동품 경매', '유물 픽업', '강화 유물\n시간의 모래시계\n확률 UP!', [xy(1, 16) + 4], '다음 5성은 픽업 확정!', True).render()
    c = main_window(2, '행운의 테이블', '상시', '언제나 열려 있는\n상시 뽑기', [JACK, ROYAL, SUIT], '5성은 전용 장비와 유물이 반반').render()
    d = reveal_window().render()
    pad = 24
    Wt = a.width * 3 + d.width + pad * 5
    Ht = max(a.height, d.height) + pad * 2
    out = Image.new('RGBA', (Wt, Ht), (34, 30, 40, 255))
    x = pad
    for im in (a, b, c):
        out.alpha_composite(im, (x, pad)); x += im.width + pad
    out.alpha_composite(d, (x, pad + (a.height - d.height) // 2))
    out.save('/home/claude/mock/gacha_impl.png')
    print(out.size)


# ---- 2차: 배너 다섯 장 + 도감의 뽑기 전용 목록 ----
ACE = xy(1, 44) + 10; QUEEN = xy(1, 44) + 11; DOUBLE = xy(1, 44) + 12
ROUL = xy(1, 44) + 13; SEVEN7 = xy(1, 44) + 14; POKER = xy(1, 44) + 15

def banner_only(bidx, name, tag, sub, feats):
    W = 150
    w = Win(W, 80)
    banner_page(w, bidx, 0, 0, W, name, tag, sub, feats)
    return w

def catalog_mock():
    W, H = 150, 150
    w = Win(W, H)
    # 위쪽 다섯 칸 버튼 (장비·소모품·도감·기록·뽑기 전용)
    bw = W // 5
    icons = [xy(1, 1) + 1, xy(1, 1) + 10, None, None, JACK]
    for i in range(5):
        w.button(i * bw, 0, bw, 18)
        if icons[i] is not None:
            w.paste(item(icons[i]), i * bw + bw // 2 - 8, 1)
    w.text(W / 2, 22, '도박사 뽑기 전용 (4/12)', 9, (255, 255, 68), 'ma')
    w.text(1, 36, '운명의 딜러가 행운 칩 뽑기로만 얻을 수 있는', 6, (220, 220, 220))
    w.text(1, 44, '장비입니다. 얻으면 그림과 설명이 채워집니다.', 6, (220, 220, 220))
    def row(y, label, its, seen):
        w.text(1, y, label, 7, (255, 255, 68))
        y += 11
        for k, im in enumerate(its):
            cx = 1 + (k % 6) * 25; cy = y + (k // 6) * 22
            w.rect(cx, cy, cx + 22, cy + 19, (40, 36, 46, 255))
            ic = item(im)
            if not seen[k]:
                a = ic.split()[3]; blk = Image.new('RGBA', ic.size, (60, 56, 70, 255)); blk.putalpha(a); ic = blk
            w.paste(ic, cx + 3, cy + 2)
        return y + ((len(its) + 5) // 6) * 22
    y = row(55, '4성 특수 장비 (2/3):', [DICE, RAKE, CHIPM], [True, False, True])
    row(y + 2, '5성 전용 장비 (2/9):', [JACK, ROYAL, SUIT, ACE, QUEEN, DOUBLE, ROUL, SEVEN7, POKER],
        [True, False, False, False, True, False, False, False, False])
    return w

def make_strip():
    b = [banner_only(0, '로열 카지노', '픽업', '5성 전용 장비\n스페이드 에이스\n확률 UP!', [ACE]).render(),
         banner_only(3, '황금 룰렛', '픽업', '5성 전용 장비\n하트 퀸 확률 UP!', [QUEEN]).render(),
         banner_only(4, 'VIP 라운지', '픽업', '5성 전용 장비\n더블 오어 낫싱\n확률 UP!', [DOUBLE]).render(),
         banner_only(1, '골동품 경매', '유물 픽업', '강화 유물\n시간의 모래시계\n확률 UP!', [xy(1, 16) + 4]).render(),
         banner_only(2, '행운의 테이블', '상시', '언제나 열려 있는\n상시 뽑기', [ACE, QUEEN, DOUBLE]).render()]
    cat = catalog_mock().render()
    pad = 20
    bw, bh = b[0].width, b[0].height
    Wt = bw * 3 + cat.width + pad * 5
    Ht = max(bh * 2 + pad * 3, cat.height + pad * 2)
    out = Image.new('RGBA', (Wt, Ht), (34, 30, 40, 255))
    for i, im in enumerate(b):
        r, c = divmod(i, 3)
        out.alpha_composite(im, (pad + c * (bw + pad), pad + r * (bh + pad)))
    out.alpha_composite(cat, (pad * 4 + bw * 3, pad))
    out.save('/home/claude/mock/gacha_banners5.png')
    print(out.size)

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'strip':
    make_strip()


# ---- 3차 (12-07 저녁): 테마 배너 셋(카지노·폭풍의 성·스팀펑크) + 유물 전용 + 통상, 도감 ----
ITEM3 = [xy(1, 45) + i for i in range(13)]
T_BOW, R_BLADE, R_MAIL, S_LORD, D_HAL, S_PLATE, P_HAM, G_SAW, R_ARM, E_BLADE, P_GAUNT, C_ARM, S_ARROW = ITEM3

def catalog_mock3():
    W, H = 150, 196
    w = Win(W, H)
    bw = W // 5
    icons = [xy(1, 1) + 1, xy(1, 1) + 10, None, None, JACK]
    for i in range(5):
        w.button(i * bw, 0, bw, 18)
        if icons[i] is not None:
            w.paste(item(icons[i]), i * bw + bw // 2 - 8, 1)
    w.text(W / 2, 22, '도박사 뽑기 전용 (7/24)', 9, (255, 255, 68), 'ma')
    w.text(1, 36, '운명의 딜러가 행운 칩 뽑기로만 얻을 수 있는', 6, (220, 220, 220))
    w.text(1, 44, '장비입니다. 얻으면 그림과 설명이 채워집니다.', 6, (220, 220, 220))
    def row(y, label, its, seen):
        w.text(1, y, label, 7, (255, 255, 68))
        y += 11
        for k, im in enumerate(its):
            cx = 1 + (k % 6) * 25; cy = y + (k // 6) * 22
            w.rect(cx, cy, cx + 22, cy + 19, (40, 36, 46, 255))
            ic = item(im)
            if not seen[k]:
                a = ic.split()[3]; blk = Image.new('RGBA', ic.size, (60, 56, 70, 255)); blk.putalpha(a); ic = blk
            w.paste(ic, cx + 3, cy + 2)
        return y + ((len(its) + 5) // 6) * 22
    four = [DICE, RAKE, CHIPM, T_BOW, R_BLADE, R_MAIL, P_HAM, G_SAW, R_ARM]
    five = [JACK, ROYAL, SUIT, ACE, QUEEN, DOUBLE, ROUL, SEVEN7, POKER, S_LORD, D_HAL, S_PLATE, E_BLADE, P_GAUNT, C_ARM]
    y = row(55, '4성 특수 장비 (4/9):', four, [True, False, True, True, False, False, True, False, False])
    row(y + 2, '5성 전용 장비 (3/15):', five, [True] + [False] * 3 + [True] + [False] * 7 + [True, False, False])
    return w

def make_strip3():
    b = [banner_only(0, '로열 카지노', '픽업', '5성 전용 장비\n룰렛 확률 UP!', [ROUL]).render(),
         banner_only(3, '폭풍의 성', '픽업', '5성 전용 장비\n폭풍 군주의 대검\n확률 UP!', [S_LORD]).render(),
         banner_only(4, '스팀펑크 공방', '픽업', '5성 전용 장비\n엔진 대검 확률 UP!', [E_BLADE]).render(),
         banner_only(1, '골동품 경매', '유물 전용', '강화 유물\n시간의 모래시계\n확률 UP!', [xy(1, 16) + 4]).render(),
         banner_only(2, '행운의 테이블', '통상', '모든 테마가 나오는\n통상 뽑기', [ROUL, S_LORD, E_BLADE]).render()]
    cat = catalog_mock3().render()
    pad = 20
    bw, bh = b[0].width, b[0].height
    Wt = bw * 3 + cat.width + pad * 5
    Ht = max(bh * 2 + pad * 3, cat.height + pad * 2)
    out = Image.new('RGBA', (Wt, Ht), (34, 30, 40, 255))
    for i, im in enumerate(b):
        r, c = divmod(i, 3)
        out.alpha_composite(im, (pad + c * (bw + pad), pad + r * (bh + pad)))
    out.alpha_composite(cat, (pad * 4 + bw * 3, pad))
    out.save('/home/claude/mock/gacha_banners_v3.png')
    print(out.size)

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'strip3':
    make_strip3()
