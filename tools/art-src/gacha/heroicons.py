# 운명의 딜러 전직 아이콘(hero_icons 100), 뽑기 버튼 아이콘(101), 특성 아이콘(talent_icons 372~374)
import math, sys
from PIL import Image
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/gacha/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

K = hexc('#000000')
INK = hexc('#1e141c')

class C:
    def __init__(s): s.im = Image.new('RGBA', (16, 16), (0,0,0,0)); s.px = s.im.load()
    def put(s, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16: s.px[x, y] = c
    def rows(s, rows, pal, ox=0, oy=0):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': s.put(ox+i, oy+j, pal[ch])
    def outline(s, col=K):
        filled = {(x, y) for x in range(16) for y in range(16) if s.px[x, y][3] > 0}
        for x in range(16):
            for y in range(16):
                if (x, y) in filled: continue
                if any((x+dx, y+dy) in filled for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    s.px[x, y] = col

def panel(top, bottom, split=9, border=K):
    c = C()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15): c.put(x, y, border)
            else: c.put(x, y, top if y < split else bottom)
    return c

CARD_R = ["kkkkk", "kWWWk", "kWRWk", "kRRRk", "kWRWk", "kWWWk", "kkkkk"]
CARD_B = ["kkkkk", "kWWWk", "kWKWk", "kKKKk", "kWKWk", "kWWWk", "kkkkk"]
CARD_H = ["kkkkk", "kWWWk", "kRWRk", "kRRRk", "kWRWk", "kWWWk", "kkkkk"]
STAR5 = [".....", "..Y..", ".YYY.", "YYYYY", ".YYY.", ".Y.Y."]
PAL = {'k': INK, 'W': hexc('#f6f0e2'), 'R': hexc('#d8343e'), 'K': hexc('#2a2236'), 'Y': hexc('#ffd45a'),
       'y': hexc('#c8901e'), 'G': hexc('#f0c04a'), 'g': hexc('#a8781e'), 'B': hexc('#5aa8f0'), 'L': hexc('#c8f0ff')}

def fate_dealer():
    c = panel(hexc('#6a1c36'), hexc('#441024'))
    # 금빛 별 (위)
    c.rows(["..Y..", ".YYY.", "YYYYY", ".YYY.", ".Y.Y."], PAL, 6, 1)
    c.put(8, 2, hexc('#fff4c0'))
    # 부채꼴 카드 세 장
    c.rows(CARD_B, PAL, 2, 7)
    c.rows(CARD_R, PAL, 9, 7)
    c.rows(CARD_H, PAL, 5, 6)
    return c.im

def gacha_btn():
    c = C()
    cx, cy, r = 7.5, 7.5, 6.6
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, y - cy)
            if d <= r:
                ang = math.atan2(y - cy, x - cx)
                if d > r - 1.6:
                    # 칩 테두리: 흰 눈금 8개
                    mark = int(((ang + math.pi) / (2 * math.pi)) * 16 + 0.5) % 2 == 0
                    c.put(x, y, hexc('#f6f0e2') if mark else hexc('#d8343e'))
                elif d > r - 2.6:
                    c.put(x, y, hexc('#8e1c2a'))
                else:
                    c.put(x, y, hexc('#c02c38'))
    c.rows(STAR5, {'Y': hexc('#ffd45a')}, 5, 4)
    c.put(7, 6, hexc('#fff4c0')); c.put(7, 5, hexc('#fff4c0'))
    c.outline()
    return c.im

def regular_customer():
    c = panel(hexc('#1c4a2c'), hexc('#123620'), split=8, border=INK)
    # 칩 더미 (옆에서 본 모습)
    def chip(x0, y, col, dark):
        for x in range(x0, x0 + 8):
            c.put(x, y, hexc('#f6f0e2') if (x - x0) in (2, 5) else col)
            c.put(x, y + 1, dark)
    for i, (col, dark) in enumerate([(hexc('#d8343e'), hexc('#8e1c2a')), (hexc('#3c6cd8'), hexc('#1c3c8a')),
                                     (hexc('#d8343e'), hexc('#8e1c2a')), (hexc('#3a3446'), hexc('#1a1622'))]):
        chip(2, 12 - i * 2, col, dark)
    for y in range(5, 14):
        c.put(1, y, INK); c.put(10, y, INK)
    for x in range(2, 10): c.put(x, 4, INK)
    # 위로 화살표 (칩이 더 빨리 쌓임)
    arrow = ["...k...", "..kGk..", ".kGGGk.", "kGGGGGk", "kkGGGkk", ".kGGGk.", ".kkkkk."]
    c.rows(arrow, {'k': INK, 'G': hexc('#f0c04a')}, 9, 1)
    c.put(12, 2, hexc('#fff4c0'))
    return c.im

def card_counting():
    c = panel(hexc('#1c2c5a'), hexc('#121c40'), split=8, border=INK)
    # 카드 두 장
    c.rows(["kkkkkk", "kWWWWk", "kWKWWk", "kKKKWk", "kWKWWk", "kWWWWk", "kWWWWk", "kkkkkk"], PAL, 2, 4)
    c.rows(["kkkkkk", "kWWWWk", "kRWRWk", "kRRRWk", "kWRWWk", "kWWWWk", "kWWWWk", "kkkkkk"], PAL, 5, 6)
    # 돋보기
    ring = ["..ggg..", ".gLLLg.", "gLLWLLg", "gLLLLLg", ".gLLLg.", "..ggg.."]
    c.rows(ring, {'g': hexc('#f0c04a'), 'L': hexc('#9adcff'), 'W': hexc('#ffffff')}, 8, 1)
    c.put(9, 7, hexc('#a8781e')); c.put(8, 8, hexc('#a8781e')); c.put(7, 9, hexc('#6e4a14'))
    return c.im

def bonus_card():
    c = panel(hexc('#3a1c5c'), hexc('#28123e'), split=8, border=INK)
    c.rows(["kkkkkk", "kWWWWk", "kWKWWk", "kKKKWk", "kWKWWk", "kWWWWk", "kWWWWk", "kWWWWk", "kkkkkk"], PAL, 2, 5)
    c.rows(["kkkkkk", "kWWWWk", "kWRWWk", "kRRRWk", "kWRWWk", "kWWWWk", "kWWWWk", "kWWWWk", "kkkkkk"], PAL, 5, 4)
    # 금빛 + 배지
    badge = [".kkkkk.", "kGGYGGk", "kGGYGGk", "kYYYYYk", "kGGYGGk", "kGGYGGk", ".kkkkk."]
    c.rows(badge, {'k': INK, 'G': hexc('#e0a830'), 'Y': hexc('#fff4c0')}, 8, 1)
    return c.im

ICONS = {'fate_dealer': fate_dealer, 'gacha_btn': gacha_btn, 'regular_customer': regular_customer,
         'card_counting': card_counting, 'bonus_card': bonus_card}

if __name__ == '__main__':
    ims = [f() for f in ICONS.values()]
    sc = 10
    pv = Image.new('RGBA', (len(ims) * (16 * sc + 10) + 10, 16 * sc + 20), (60, 56, 70, 255))
    for i, im in enumerate(ims):
        pv.alpha_composite(im.resize((16 * sc, 16 * sc), Image.NEAREST), (10 + i * (16 * sc + 10), 10))
    pv.save(OUT + 'heroicons_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        hi = Image.open(A + 'interfaces/hero_icons.png').convert('RGBA')
        for idx, im in ((100, ims[0]), (101, ims[1])):
            x = (idx % 8) * 16; y = (idx // 8) * 16
            hi.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); hi.alpha_composite(im, (x, y))
        hi.save(A + 'interfaces/hero_icons.png')
        ti = Image.open(A + 'interfaces/talent_icons.png').convert('RGBA')
        for idx, im in ((372, ims[2]), (373, ims[3]), (374, ims[4])):
            x = (idx % 32) * 16; y = (idx // 32) * 16
            ti.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); ti.alpha_composite(im, (x, y))
        ti.save(A + 'interfaces/talent_icons.png')
        print('written')
