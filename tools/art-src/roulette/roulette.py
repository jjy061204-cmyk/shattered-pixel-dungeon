# 하이 롤러(도박사 두 번째 전직) 룰렛 그림 (12-19)
#  - interfaces/roulette_wheel.png : 돌아가는 판 192x192 (게임에서 1/2로 줄이고 LINEAR로 돌림)
#  - interfaces/roulette.png       : 둘레 테두리 두 장(전구 깜빡임, 108x108) · 바늘 · 가운데 덮개 (NEAREST)
#  - hero_icons 102(전직) · 103(룰렛 버튼), talent_icons 397~399(침착한 손·더블 다운·렛 잇 라이드)
# 칸 차례·각도는 actors/buffs/HighRoller.java 의 SECTORS 와 같아야 함 (위쪽 0도에서 시계 방향)
# 실행: python3 roulette.py [write]
import math, sys
import numpy as np
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/roulette/'

def hexc(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

# (이름, 색, 너비(도))  — 잭팟은 좁은 칸
JACK_W = 18.0
NORMAL_W = (360.0 - JACK_W) / 7
SECTORS = [
    ('power',  '#d23c3c', NORMAL_W),
    ('swift',  '#24a4b0', NORMAL_W),
    ('guard',  '#3c64d0', NORMAL_W),
    ('focus',  '#44a644', NORMAL_W),
    ('dodge',  '#8248c0', NORMAL_W),
    ('crit',   '#e88020', NORMAL_W),
    ('leech',  '#cc3c88', NORMAL_W),
    ('jackpot','#f0c040', JACK_W),
]

GLYPHS = {
 'power': [   # 위를 향한 칼
  "....#....",
  "...###...",
  "...###...",
  "...###...",
  "...###...",
  "...###...",
  ".#######.",
  "....#....",
  "...###...",
 ],
 'swift': [   # 겹 화살 (위로)
  "....#....",
  "...###...",
  "..##.##..",
  ".##...##.",
  "....#....",
  "...###...",
  "..##.##..",
  ".##...##.",
 ],
 'guard': [   # 방패
  ".#######.",
  ".#######.",
  ".###.###.",
  ".##...##.",
  ".###.###.",
  "..#####..",
  "...###...",
  "....#....",
 ],
 'focus': [   # 조준점
  "....#....",
  "..#####..",
  ".#..#..#.",
  ".#.....#.",
  "####.####",
  ".#.....#.",
  ".#..#..#.",
  "..#####..",
  "....#....",
 ],
 'dodge': [   # 깃털
  "......##.",
  ".....###.",
  "....####.",
  "...####..",
  "..####...",
  "..###....",
  ".##......",
  "#........",
 ],
 'crit': [    # 네 갈래 별
  "....#....",
  "....#....",
  "...###...",
  "#########",
  "...###...",
  "....#....",
  "....#....",
 ],
 'leech': [   # 핏방울
  "....#....",
  "...###...",
  "..#####..",
  ".#######.",
  ".#######.",
  ".#######.",
  "..#####..",
 ],
 'jackpot': [ # 7
  "#####",
  "....#",
  "...#.",
  "..#..",
  "..#..",
  ".#...",
  ".#...",
 ],
}

def starts():
    out, a = [], 0.0
    for s in SECTORS:
        out.append(a); a += s[2]
    return out

def mix(c, d, t):
    return tuple(c[i] * (1 - t) + d[i] * t for i in range(3))

def wheel():
    SS = 4
    N = 192 * SS
    R = 96.0 * SS
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    dx = xx - N / 2; dy = yy - N / 2
    r = np.hypot(dx, dy) / SS            # 192 기준 반지름
    th = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360   # 위 0도, 시계 방향
    img = np.zeros((N, N, 4), np.float32)
    st = starts()
    sec = np.zeros_like(th, np.int32)
    for i, s0 in enumerate(st):
        sec[th >= s0] = i
    base = np.array([hexc(s[1])[:3] for s in SECTORS], np.float32)
    col = base[sec]
    # 바깥으로 갈수록 밝게, 칸마다 살짝 결
    t = np.clip((r - 26) / 58, 0, 1)[..., None]
    col = col * (0.72 + 0.38 * t)
    # 칸 안 가운데로 은은한 광택
    mid = np.zeros_like(th)
    for i, s0 in enumerate(st):
        w = SECTORS[i][2]; c = s0 + w / 2
        d = np.abs(((th - c + 180) % 360) - 180) / (w / 2)
        mid = np.where(sec == i, d, mid)
    col = col * (1.08 - 0.14 * mid[..., None] ** 2)
    # 바깥 주머니 띠 (어둡게)
    band = (r > 84) & (r <= 95)
    col[band] = col[band] * 0.55
    img[..., :3] = col
    img[..., 3] = 255
    # 경계 금줄
    gold = np.array(hexc('#f2c64a')[:3], np.float32); goldd = np.array(hexc('#9a6a18')[:3], np.float32)
    for s0 in st:
        d = np.abs(((th - s0 + 180) % 360) - 180) * np.pi / 180 * r   # 호 길이(192 기준 px)
        m = (d < 0.9) & (r > 26) & (r < 95)
        img[m, :3] = gold
        m2 = (d >= 0.9) & (d < 1.6) & (r > 26) & (r < 95)
        img[m2, :3] = img[m2, :3] * 0.5 + goldd * 0.5
    for rr, w in ((84.5, 1.0), (26.5, 1.2)):
        m = np.abs(r - rr) < w
        img[m, :3] = gold
    # 가운데: 나무 원뿔 + 금 살 네 개 (돌아가는 게 보이게)
    cen = r <= 25.6
    wood = np.array(hexc('#5a2a16')[:3], np.float32); wood2 = np.array(hexc('#8a4a24')[:3], np.float32)
    tt = np.clip(r / 25.6, 0, 1)[..., None]
    img[cen, :3] = (wood * (1 - tt) + wood2 * tt)[cen]
    for k in range(4):
        a = k * 90 + 22.5
        d = np.abs(((th - a + 180) % 360) - 180) * np.pi / 180 * r
        m = cen & (d < 1.4) & (r > 4)
        img[m, :3] = gold
    # 칸 그림 (위쪽을 바깥으로)
    for i, (name, c, w) in enumerate(SECTORS):
        g = GLYPHS[name]
        gh, gw = len(g), max(len(x) for x in g)
        cell = 2.75 if name != 'jackpot' else 2.2
        rc = 60.0 if name != 'jackpot' else 68.0
        ca = math.radians(st[i] + w / 2)
        # 칸 좌표계: u = 접선(시계 방향), v = 바깥 방향
        ux, uy = math.cos(ca), math.sin(ca)        # 시계 방향 접선 (화면 y 아래)
        vx, vy = math.sin(ca), -math.cos(ca)       # 바깥
        px = dx / SS; py = dy / SS
        u = px * ux + py * uy
        v = px * vx + py * vy - rc
        gx = np.floor(u / cell + gw / 2).astype(np.int32)
        gy = np.floor(-v / cell + gh / 2).astype(np.int32)
        inb = (gx >= 0) & (gx < gw) & (gy >= 0) & (gy < gh)
        grid = np.zeros((gh + 2, gw + 2), bool)
        for j, row in enumerate(g):
            for k2, ch in enumerate(row):
                if ch == '#': grid[j + 1, k2 + 1] = True
        outl = np.zeros_like(grid)
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                outl |= np.roll(np.roll(grid, oy, 0), ox, 1)
        outl &= ~grid
        gxp = np.clip(gx + 1, 0, gw + 1); gyp = np.clip(gy + 1, 0, gh + 1)
        gxo = np.floor(u / cell + gw / 2 + 1).astype(np.int32); gyo = np.floor(-v / cell + gh / 2 + 1).astype(np.int32)
        inbo = (gxo >= 0) & (gxo < gw + 2) & (gyo >= 0) & (gyo < gh + 2)
        o = np.zeros_like(inbo)
        o[inbo] = outl[gyo[inbo], gxo[inbo]]
        f = np.zeros_like(inb)
        f[inb] = grid[gyp[inb], gxp[inb]]
        dark = np.array(hexc('#2a1a14')[:3], np.float32)
        img[o, :3] = dark
        fillc = np.array(hexc('#fff8e0' if name != 'jackpot' else '#c8202c')[:3], np.float32)
        img[f, :3] = fillc
    img[r > 95.2, 3] = 0
    edge = (r > 94.4) & (r <= 95.2)
    img[edge, 3] = 255 * (95.2 - r[edge]) / 0.8
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGBA')
    return im.resize((192, 192), Image.LANCZOS)

def disc_px(size, cx, cy, fn):
    im = Image.new('RGBA', (size[0], size[1]), (0, 0, 0, 0)); px = im.load()
    for y in range(size[1]):
        for x in range(size[0]):
            c = fn(x + 0.5 - cx, y + 0.5 - cy)
            if c is not None: px[x, y] = c
    return im

def rim(phase):
    S = 108; c = S / 2
    mah, mahl, mahd = hexc('#6a2a18'), hexc('#8c3e22'), hexc('#3e160c')
    G, Gd, Gl = hexc('#f0c040'), hexc('#a8781e'), hexc('#fff0a0')
    K = hexc('#1e0e08')
    on, onc, off = hexc('#ffd040'), hexc('#fff8d0'), hexc('#7a4a1c')
    bulbs = []
    for k in range(16):
        a = math.radians(k * 22.5 + 11.25)
        bulbs.append((c + 50.5 * math.sin(a), c - 50.5 * math.cos(a), (k + phase) % 2 == 0))
    def fn(x, y):
        d = math.hypot(x, y)
        if d > 54: return None
        if d < 46.6: return None
        for bx, by, lit in bulbs:
            bd = math.hypot(x + c - bx, y + c - by)
            if bd < 1.0: return onc if lit else off
            if bd < 2.1: return on if lit else hexc('#5a3414')
            if bd < 2.9: return K
        if d > 53: return K
        if d < 47.6: return Gd
        if d < 48.8: return Gl if y < 0 and x < 0 else G
        if d < 49.4: return K
        # 마호가니 + 위 왼쪽 빛
        ang = math.atan2(y, x)
        light = -math.cos(ang + math.pi * 0.75)
        return mahl if light > 0.55 else (mahd if light < -0.6 else mah)
    return disc_px((S, S), c, c, fn)

def pointer():
    rows = [
     "...kkkkkkk...",
     "..kGGGGGGGk..",
     ".kGGkRRkGGGk.",
     ".kGkRrRRkGGk.",
     ".kGkRRRRkGgk.",
     ".kGGkRRkGGgk.",
     "..kGGGGGGgk..",
     "..kGGGGGGgk..",
     "...kGGGGgk...",
     "...kGGGGgk...",
     "....kGGgk....",
     "....kGGgk....",
     ".....kGk.....",
     ".....kgk.....",
     "......k......",
    ]
    pal = {'k': hexc('#1e0e08'), 'G': hexc('#f0c040'), 'g': hexc('#a8781e'), 'R': hexc('#d8303c'), 'r': hexc('#ffb0b0')}
    im = Image.new('RGBA', (13, 16), (0, 0, 0, 0)); px = im.load()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.': px[i, j] = pal[ch]
    return im

def hub():
    G, Gd, Gl, K = hexc('#f0c040'), hexc('#a8781e'), hexc('#fff0a0'), hexc('#1e0e08')
    R, Rd, Rl = hexc('#d8303c'), hexc('#8a1820'), hexc('#ffb0b0')
    def fn(x, y):
        d = math.hypot(x, y)
        if d > 11.5: return None
        if d > 10.5: return K
        if d > 8.6: return Gl if (x + y) < -6 else (Gd if (x + y) > 7 else G)
        if d > 7.6: return K
        if d > 4.6:
            return Gd if (x + y) > 3 else G
        if d > 3.6: return K
        if x + y < -2.5: return Rl
        return Rd if x + y > 2 else R
    return disc_px((24, 24), 12, 12, fn)

# ---- 아이콘 ----
INK = hexc('#1e141c')

class C:
    def __init__(s): s.im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); s.px = s.im.load()
    def put(s, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16: s.px[x, y] = c
    def rows(s, rows, pal, ox=0, oy=0):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': s.put(ox + i, oy + j, pal[ch])
    def outline(s, col=INK):
        filled = {(x, y) for x in range(16) for y in range(16) if s.px[x, y][3] > 0}
        for x in range(16):
            for y in range(16):
                if (x, y) in filled: continue
                if any((x + dx, y + dy) in filled for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    s.px[x, y] = col

def panel(top, bottom, split=9, border=INK):
    c = C()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15): c.put(x, y, border)
            else: c.put(x, y, top if y < split else bottom)
    return c

def mini_wheel(c, cx, cy, r, cols=('#d23c3c', '#2a2236'), gold='#f0c040'):
    for y in range(16):
        for x in range(16):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= r:
                if d > r - 1.0: c.put(x, y, hexc(gold)); continue
                if d < 1.3: c.put(x, y, hexc(gold)); continue
                a = (math.degrees(math.atan2(x + 0.5 - cx, -(y + 0.5 - cy))) + 360) % 360
                k = int(a // 45)
                c.put(x, y, hexc(cols[k % 2]) if k != 0 else hexc('#3cb44a'))

def high_roller():
    c = panel(hexc('#1c5a34'), hexc('#123e24'), split=10)
    mini_wheel(c, 8, 9, 5.6)
    # 바늘
    c.rows(["kGGGk", ".kGk.", "..k.."], {'k': INK, 'G': hexc('#ffd45a')}, 6, 1)
    # 반짝임
    c.put(13, 2, hexc('#fff4c0')); c.put(12, 3, hexc('#ffd45a')); c.put(14, 3, hexc('#ffd45a')); c.put(13, 4, hexc('#ffd45a'))
    return c.im

def roulette_btn():
    c = C()
    mini_wheel(c, 8, 8.5, 6.6)
    c.rows(["GGG", ".G."], {'G': hexc('#ffd45a')}, 7, 0)
    c.outline()
    return c.im

def steady_hand():
    c = panel(hexc('#1c2c5a'), hexc('#121c40'), split=8)
    mini_wheel(c, 6.5, 7.5, 5.2)
    # 모래시계 (느리게)
    hg = ["kkkkk", "kSSSk", ".kSk.", "..k..", ".kYk.", "kYYYk", "kkkkk"]
    c.rows(hg, {'k': INK, 'S': hexc('#c8f0ff'), 'Y': hexc('#ffd45a')}, 10, 7)
    return c.im

def double_down():
    c = panel(hexc('#5a1c24'), hexc('#3e1218'), split=8)
    def chip(cx, cy, col, dark):
        for y in range(16):
            for x in range(16):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if d <= 3.6:
                    a = (math.degrees(math.atan2(x + 0.5 - cx, y + 0.5 - cy)) + 360) % 360
                    if d > 2.6: c.put(x, y, hexc('#f6f0e2') if int(a // 45) % 2 == 0 else hexc(col))
                    else: c.put(x, y, hexc(dark))
                elif d <= 4.4: c.put(x, y, INK)
    chip(5.5, 9.5, '#d8343e', '#8e1c2a')
    chip(10.5, 6.5, '#3c6cd8', '#1c3c8a')
    c.rows(["k.k", ".k.", "k.k"], {'k': hexc('#ffd45a')}, 2, 2)
    return c.im

def let_it_ride():
    c = panel(hexc('#3a1c5c'), hexc('#28123e'), split=8)
    # 해골(처치) 하나가 두 칸으로: 해골 + x2
    skull = [".kkkkk.", "kWWWWWk", "kWkWkWk", "kWWWWWk", ".kWkWk.", "..kkk.."]
    c.rows(skull, {'k': INK, 'W': hexc('#f0f0f8')}, 1, 3)
    c.rows(["k.k", ".k.", "k.k"], {'k': hexc('#ffd45a')}, 8, 8)
    c.rows(["GGG.", "...G", ".GG.", "G...", "GGGG"], {'G': hexc('#ffd45a')}, 11, 7)
    c.put(12, 2, hexc('#fff4c0')); c.put(11, 3, hexc('#ffd45a')); c.put(13, 3, hexc('#ffd45a')); c.put(12, 4, hexc('#ffd45a'))
    return c.im

if __name__ == '__main__':
    w = wheel()
    rA, rB, p, h = rim(0), rim(1), pointer(), hub()
    sheet = Image.new('RGBA', (240, 108), (0, 0, 0, 0))
    sheet.alpha_composite(rA, (0, 0)); sheet.alpha_composite(rB, (108, 0))
    sheet.alpha_composite(p, (216, 0)); sheet.alpha_composite(h, (216, 16))
    icons = [high_roller(), roulette_btn(), steady_hand(), double_down(), let_it_ride()]
    # 확인 그림: 3배, 판을 여러 각도로
    pv = Image.new('RGBA', (3 * 108 * 3 + 40, 108 * 3 + 80), (34, 30, 40, 255))
    for k, ang in enumerate((0, 17, 200)):
        canvas = Image.new('RGBA', (108, 108), (0, 0, 0, 0))
        ww = w.rotate(-ang, resample=Image.BICUBIC).resize((96, 96), Image.LANCZOS)
        canvas.alpha_composite(ww, (6, 6))
        canvas.alpha_composite(rA if k % 2 == 0 else rB, (0, 0))
        canvas.alpha_composite(h, (42, 42))
        canvas.alpha_composite(p, (48, -2))
        pv.alpha_composite(canvas.resize((324, 324), Image.NEAREST), (10 + k * 334, 10))
    for i, im in enumerate(icons):
        pv.alpha_composite(im.resize((48, 48), Image.NEAREST), (10 + i * 58, 108 * 3 + 20))
    pv.save(OUT + 'roulette_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        w.save(A + 'interfaces/roulette_wheel.png')
        sheet.save(A + 'interfaces/roulette.png')
        hi = Image.open(A + 'interfaces/hero_icons.png').convert('RGBA')
        for idx, im in ((102, icons[0]), (103, icons[1])):
            x = (idx % 8) * 16; y = (idx // 8) * 16
            hi.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); hi.alpha_composite(im, (x, y))
        hi.save(A + 'interfaces/hero_icons.png')
        ti = Image.open(A + 'interfaces/talent_icons.png').convert('RGBA')
        for idx, im in ((397, icons[2]), (398, icons[3]), (399, icons[4])):
            x = (idx % 32) * 16; y = (idx // 32) * 16
            ti.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); ti.alpha_composite(im, (x, y))
        ti.save(A + 'interfaces/talent_icons.png')
        print('written')
