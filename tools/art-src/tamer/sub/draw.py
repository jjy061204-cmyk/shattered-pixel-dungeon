# 테이머 전직(무리 지휘관·탐험가) 아이콘, 특성 아이콘 6개, 도구가방·도구 꾸러미 아이템 그림
from PIL import Image
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/tamer/sub/'

def paint(img, ox, oy, rows, pal):
    px = img.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '.': continue
            px[ox + x, oy + y] = pal[ch] + (255,) if len(pal[ch]) == 3 else pal[ch]

# ── 아이템
ITEM_PAL = {
    'K': (38, 24, 20), 'L': (204, 140, 78), 'M': (164, 100, 50), 'D': (112, 64, 30), 'S': (236, 192, 130),
    'Y': (246, 210, 90), 'y': (176, 128, 40), 'G': (220, 224, 232), 'g': (140, 146, 160),
    'C': (160, 220, 210), 'c': (100, 172, 164), 'e': (60, 120, 114), 'T': (240, 216, 150), 't': (190, 160, 100),
}
TOOLBAG = [
    "..........KK..",
    ".........KGgK.",
    "...KKKK..KGgK.",
    "..KD..DK.KgK..",
    ".KKKKKKKKKgKK.",
    "KLLLLLLLLLLLLK",
    "KLSSSSSSSSSSLK",
    "KMMMMMKYYKMMMK",
    "KMMMMMKYyKMMMK",
    "KDMMMMMKKMMMDK",
    "KDMMMMMMMMMMDK",
    "KDDDDDDDDDDDDK",
    ".KKKKKKKKKKKK.",
]
PARCEL = [
    "...KKK...",
    "..KTtK...",
    ".KKKKKKK.",
    "KCCCTCCCK",
    "KCccTccCK",
    "KTTTTTTTK",
    "KcccTcceK",
    "KeeeTeeeK",
    ".KKKKKKK.",
]

# ── 전직 아이콘 (16x16, 원작처럼 단색 배경 + 검은 외곽선)
def tile(bg, bg2):
    t = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = t.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                px[x, y] = (0, 0, 0, 255)
            else:
                px[x, y] = bg + (255,) if y < 9 else bg2 + (255,)
    return t

CAP_PAL = {'k': (30, 20, 28), 'W': (250, 246, 248), 'w': (214, 204, 212), 'b': (119, 203, 240), 'B': (200, 240, 255),
           'g': (150, 134, 150), 'd': (104, 90, 104), 'n': (60, 44, 56)}
CAPSULE = [
    "..kkk..",
    ".kWWWk.",
    "kWWWWwk",
    "knnBnnk",
    "kggbgdk",
    ".kggdk.",
    "..kkk..",
]
def packmaster():
    t = tile((40, 128, 132), (34, 112, 118))
    paint(t, 4, 1, CAPSULE, CAP_PAL)
    paint(t, 1, 7, CAPSULE, CAP_PAL)
    paint(t, 8, 7, CAPSULE, CAP_PAL)
    return t

EXP_PAL = dict(ITEM_PAL)
def explorer():
    t = tile((176, 112, 52), (156, 96, 42))
    paint(t, 1, 2, TOOLBAG, EXP_PAL)
    return t

# ── 특성 아이콘: 테이머 특성처럼 캡슐 + 오른쪽 위 배지
def talent(sym, bg, fg, fg2):
    tal = Image.open(A + 'interfaces/talent_icons.png').convert('RGBA')
    base = tal.crop((0, 0, 0, 0))
    i = 352; x = (i % 32) * 16; y = (i // 32) * 16
    base = tal.crop((x, y, x + 16, y + 16)).copy()
    px = base.load()
    dark = tuple(max(0, int(c * 0.55)) for c in bg)
    for yy in range(1, 8):
        for xx in range(8, 15):
            px[xx, yy] = bg + (255,)
    for yy, r in enumerate(sym):
        for xx, ch in enumerate(r):
            if ch == 'W': px[9 + xx, 2 + yy] = fg + (255,)
            elif ch == 'w': px[9 + xx, 2 + yy] = fg2 + (255,)
            elif ch == 'k': px[9 + xx, 2 + yy] = dark + (255,)
    return base

SYMS = {
    'LARGER_PACK': (["..W..", "..W..", "WWWWW", "..W..", "..W.."], (40, 130, 150), (200, 255, 250), (140, 220, 220)),
    'PACK_HUNT':   (["W.W.W", "W.W.W", "w.w.w", ".W.W.", "....."], (176, 64, 40), (255, 220, 180), (230, 150, 110)),
    'PACK_MORALE': (["WWWW.", "WWWw.", "WWWWw", "W....", "W...."], (150, 56, 120), (255, 200, 240), (220, 140, 200)),
    'BIGGER_BAG':  (["..W..", ".W.W.", "WWWWW", "WWwWW", "WWWWW"], (130, 80, 36), (250, 214, 150), (240, 190, 70)),
    'QUICK_REFILL':(["..WW.", ".WW..", "WWWW.", "..WW.", ".WW.."], (44, 92, 176), (210, 236, 255), (150, 200, 255)),
    'DOUBLE_DIP':  (["WW...", "Ww...", ".....", "...WW", "...Ww"], (170, 136, 30), (255, 246, 190), (240, 210, 110)),
}
ORDER = ['LARGER_PACK', 'PACK_HUNT', 'PACK_MORALE', 'BIGGER_BAG', 'QUICK_REFILL', 'DOUBLE_DIP']

if __name__ == '__main__':
    import sys
    write = len(sys.argv) > 1 and sys.argv[1] == 'write'
    icons = [packmaster(), explorer()]
    tals = [talent(*SYMS[k]) for k in ORDER]
    bag = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); paint(bag, 0, 0, TOOLBAG, ITEM_PAL)
    par = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); paint(par, 0, 0, PARCEL, ITEM_PAL)
    allimgs = icons + tals + [bag, par]
    pv = Image.new('RGBA', (len(allimgs) * 104, 104), (40, 40, 48, 255))
    for k, im in enumerate(allimgs):
        big = im.resize((96, 96), Image.NEAREST); pv.paste(big, (k * 104 + 4, 4), big)
    pv.save(OUT + 'pv.png')
    if write:
        h = Image.open(A + 'interfaces/hero_icons.png').convert('RGBA')
        for idx, im in ((70, icons[0]), (71, icons[1])):
            h.paste(im, ((idx % 8) * 16, (idx // 8) * 16))
        h.save(A + 'interfaces/hero_icons.png')
        t = Image.open(A + 'interfaces/talent_icons.png').convert('RGBA')
        for k, im in enumerate(tals):
            idx = 363 + k
            t.paste(im, ((idx % 32) * 16, (idx // 32) * 16))
        t.save(A + 'interfaces/talent_icons.png')
        it = Image.open(A + 'sprites/items.png').convert('RGBA')
        it.paste(bag, (224, 528)); it.paste(par, (240, 528))
        it.save(A + 'sprites/items.png')
        print('written')
