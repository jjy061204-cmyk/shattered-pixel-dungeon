# 정령 탄 그림 18종 (12x12, 북동쪽을 향함 — 게임이 날아가는 방향으로 돌려 줌)
import math, random
from PIL import Image

N = 12
U = (1/math.sqrt(2), -1/math.sqrt(2))   # 앞(북동)
V = (1/math.sqrt(2),  1/math.sqrt(2))   # 옆

def hexc(c, a=255): return ((c>>16)&255, (c>>8)&255, c&255, a)

def new(): return Image.new('RGBA', (N, N), (0,0,0,0))

def quant(field, pal, img=None):
    """field[y][x] 0..1 -> 팔레트 단계. pal: [(threshold, rgba), ...] 높은 것부터"""
    img = img or new(); px = img.load()
    for y in range(N):
        for x in range(N):
            v = field[y][x]
            for th, col in pal:
                if v >= th:
                    px[x, y] = col; break
    return img

def comet(hx, hy, R, L, taper=1.3, flick=0.0, seed=1, tailw=1.0, tail_drop=0.85):
    rnd = random.Random(seed)
    f = [[0.0]*N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            px, py = x+0.5, y+0.5
            dx, dy = px-hx, py-hy
            r = math.hypot(dx, dy)
            ih = max(0.0, 1 - r/R)
            a = -(dx*U[0] + dy*U[1])
            b = dx*V[0] + dy*V[1]
            it = 0.0
            if a > 0 and a < L:
                w = R*tailw*(1 - a/L)**taper
                if w > 0.05:
                    it = max(0.0, 1 - abs(b)/w) * (1 - a/L) * tail_drop
                    if flick: it *= 1 + flick*(rnd.random()-0.5)
            f[y][x] = max(ih, it)
    return f

def poly_mask(pts, ss=8):
    """다각형 안쪽 비율 (0..1) — 8배 표본"""
    def inside(x, y):
        c = False; n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 > y) != (y2 > y):
                xi = x1 + (y-y1)*(x2-x1)/(y2-y1)
                if x < xi: c = not c
        return c
    m = [[0.0]*N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            k = 0
            for sy in range(ss):
                for sx in range(ss):
                    if inside(x+(sx+0.5)/ss, y+(sy+0.5)/ss): k += 1
            m[y][x] = k/(ss*ss)
    return m

def rot(cx, cy, pts):
    """북동쪽 기준 좌표 (앞=a, 옆=b) -> 화면 좌표"""
    return [(cx + a*U[0] + b*V[0], cy + a*U[1] + b*V[1]) for a, b in pts]

def put(img, x, y, c):
    if 0 <= x < N and 0 <= y < N: img.load()[x, y] = c

def halo(img, col, alpha=90):
    """테두리 바깥 한 칸에 은은한 빛"""
    px = img.load(); out = img.copy(); po = out.load()
    for y in range(N):
        for x in range(N):
            if px[x, y][3] > 0: continue
            near = 0
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                xx, yy = x+dx, y+dy
                if 0 <= xx < N and 0 <= yy < N and px[xx, yy][3] >= 200: near += 1
            if near: po[x, y] = hexc(col, alpha)
    return out

# ───────── 정령별 ─────────
def fire():
    f = comet(7.6, 4.4, 3.2, 8.5, taper=1.0, flick=0.7, seed=3, tailw=1.1)
    pal = [(0.82, hexc(0xFFF4C0)), (0.62, hexc(0xFFD050)), (0.40, hexc(0xFF8833)), (0.22, hexc(0xD8481C)), (0.10, hexc(0xA82810, 150))]
    return quant(f, pal)

def flame():
    f = comet(7.8, 4.2, 3.7, 9.5, taper=0.9, flick=0.9, seed=7, tailw=1.25)
    pal = [(0.80, hexc(0xFFFFFF)), (0.62, hexc(0xFFE070)), (0.44, hexc(0xFF7020)), (0.26, hexc(0xFF3311)), (0.11, hexc(0xB01808, 170))]
    return quant(f, pal)

def salamander():
    img = flame()
    # 불씨 몇 점
    for x, y, c in ((2,5,0xFFD050),(5,9,0xFFB040),(1,8,0xFF7020),(9,1,0xFFF4C0)):
        put(img, x, y, hexc(c))
    return img

def water():
    f = comet(7.4, 4.6, 3.0, 6.5, taper=1.6, seed=2, tailw=0.9, tail_drop=0.7)
    pal = [(0.86, hexc(0xF0FCFF)), (0.6, hexc(0x9AD8FF)), (0.38, hexc(0x55B8FF)), (0.18, hexc(0x2A78D0)), (0.08, hexc(0x2A78D0, 120))]
    img = quant(f, pal)
    # 물방울 꼬리: 떨어진 작은 방울
    put(img, 2, 9, hexc(0x55B8FF)); put(img, 1, 10, hexc(0x2A78D0, 160)); put(img, 4, 10, hexc(0x9AD8FF, 200))
    return img

def undine():
    f = comet(7.6, 4.4, 3.6, 8.0, taper=1.2, seed=5, tailw=1.15, tail_drop=0.8)
    pal = [(0.84, hexc(0xFFFFFF)), (0.62, hexc(0xA8E4FF)), (0.42, hexc(0x3FA8FF)), (0.22, hexc(0x1E5FC0)), (0.09, hexc(0x1E5FC0, 140))]
    img = quant(f, pal)
    # 물마루 (흰 거품)
    for x, y in ((5,3),(6,2),(4,4)): put(img, x, y, hexc(0xE8FAFF))
    return img

def dark():
    f = comet(7.5, 4.5, 3.3, 8.0, taper=1.4, flick=0.5, seed=11, tailw=1.0)
    img = new(); px = img.load()
    for y in range(N):
        for x in range(N):
            v = f[y][x]
            if v >= 0.70: px[x, y] = hexc(0x1A0C2A)        # 검은 속
            elif v >= 0.50: px[x, y] = hexc(0x4A2C7A)
            elif v >= 0.30: px[x, y] = hexc(0x8A66CC)
            elif v >= 0.14: px[x, y] = hexc(0xB89AF0, 200)
            elif v >= 0.07: px[x, y] = hexc(0x8A66CC, 110)
    return img

def shard(len_f, len_b, wid, light, mid, darkc, core, seed=0):
    # 앞뒤로 뾰족한 마름모 (앞쪽이 더 길게)
    cx, cy = 6.0, 6.0
    pts = rot(cx, cy, [(len_f, 0), (0, wid), (-len_b, 0), (0, -wid)])
    m = poly_mask(pts)
    img = new(); px = img.load()
    for y in range(N):
        for x in range(N):
            if m[y][x] < 0.35: continue
            dx, dy = x+0.5-cx, y+0.5-cy
            b = dx*V[0] + dy*V[1]
            a = dx*U[0] + dy*U[1]
            col = light if b < 0 else mid           # 위쪽 면은 밝게
            if abs(b) < 0.55 and a > -len_b*0.6: col = core   # 가운데 능선
            if m[y][x] < 0.75: col = darkc
            px[x, y] = hexc(col)
    return halo(img, mid, 80)

def frost():
    return shard(6.2, 3.6, 2.4, 0xDFF8FF, 0x99E6FF, 0x5AA8D8, 0xFFFFFF)

def ice():
    return shard(4.6, 2.6, 2.0, 0xE8FAFF, 0xBFEFFF, 0x7FC0E0, 0xFFFFFF)

def nature():
    # 나뭇잎: 끝이 뾰족한 타원 + 잎맥
    cx, cy = 6.0, 6.0
    pts = []
    for i in range(24):
        t = i/24*2*math.pi
        a = 5.2*math.cos(t)
        b = 2.4*math.sin(t)*(0.55 + 0.45*abs(math.cos(t/2)))   # 뒤쪽이 조금 통통
        pts.append((a, b))
    m = poly_mask(rot(cx, cy, pts))
    img = new(); px = img.load()
    for y in range(N):
        for x in range(N):
            if m[y][x] < 0.4: continue
            dx, dy = x+0.5-cx, y+0.5-cy
            b = dx*V[0] + dy*V[1]
            col = 0x8CF060 if b < 0 else 0x55DD33
            if m[y][x] < 0.8: col = 0x2E9A22
            px[x, y] = hexc(col)
    # 잎맥 + 꼭지
    for t in range(-4, 5):
        x = int(cx + t*U[0]*0.95); y = int(cy + t*U[1]*0.95)
        if px[x, y][3]: px[x, y] = hexc(0xD8FFB0)
    put(img, 1, 10, hexc(0x2E9A22)); put(img, 2, 9, hexc(0x2E9A22))
    return halo(img, 0x55DD33, 70)

def wind(col_l=0xF4FFFA, col_m=0xD8FFF0, col_d=0x8CC8B0, big=False):
    # 초승달 바람 칼날 (안쪽이 앞을 봄)
    img = new(); px = img.load()
    cx, cy = 5.0, 7.0
    R1, R2 = (5.8, 3.6) if big else (5.0, 3.2)
    off = 1.8
    for y in range(N):
        for x in range(N):
            dx, dy = x+0.5-cx, y+0.5-cy
            r = math.hypot(dx, dy)
            # 앞쪽 반원만
            a = dx*U[0] + dy*U[1]
            # 두 번째 원(안쪽을 파냄)은 뒤로 물러남
            dx2, dy2 = dx + off*U[0], dy + off*U[1]
            r2 = math.hypot(dx2, dy2)
            if r <= R1 and r2 > R2 and a > -0.6:
                edge = R1 - r
                col = col_l if edge > 1.6 else (col_m if edge > 0.7 else col_d)
                px[x, y] = hexc(col)
    if big:
        # 두 번째 작은 칼날
        for x, y in ((2,9),(3,10),(1,8)): put(img, x, y, hexc(col_m, 200))
    return halo(img, col_m, 70)

def sylph():
    return wind(0xF0FFF6, 0x9CFFC8, 0x4CC890, big=True)

def shock():
    img = new()
    path = [(10,1),(6,5),(8,6),(3,10),(1,11)]
    core = hexc(0xFFFFFF); mid = hexc(0xFFF566); edge = hexc(0xE0B020)
    def line(p, q, c):
        (x0,y0),(x1,y1) = p, q
        n = max(abs(x1-x0), abs(y1-y0))
        for i in range(n+1):
            put(img, round(x0+(x1-x0)*i/n), round(y0+(y1-y0)*i/n), c)
    # 두꺼운 노란 줄기 → 흰 심
    for (p, q) in zip(path, path[1:]):
        for ox, oy in ((1,0),(0,1),(-1,0),(0,-1)):
            line((p[0]+ox, p[1]+oy), (q[0]+ox, q[1]+oy), mid)
    for (p, q) in zip(path, path[1:]):
        line(p, q, core)
    img = halo(img, 0xE0B020, 150)
    return img

def rock(base=0x9A9AA6, light=0xCFCFD8, darkc=0x5E5E6A, seed=4):
    pts = rot(6.0, 6.0, [(4.4, -0.6), (2.6, 2.8), (-1.2, 3.4), (-3.8, 1.0), (-3.2, -2.6), (0.4, -3.6)])
    m = poly_mask(pts)
    img = new(); px = img.load()
    for y in range(N):
        for x in range(N):
            if m[y][x] < 0.45: continue
            dx, dy = x+0.5-6, y+0.5-6
            light_side = (dx - dy) > 1.2      # 북동(위·오른쪽)이 밝음
            dark_side = (dx - dy) < -2.6
            col = light if light_side else (darkc if dark_side else base)
            if m[y][x] < 0.8: col = darkc
            px[x, y] = hexc(col)
    # 금(균열)
    put(img, 5, 6, hexc(darkc)); put(img, 6, 7, hexc(darkc))
    return img

def earth():
    img = rock(0xB08850, 0xD8B078, 0x6E5030)
    # 위에 풀 한 줌 (땅 아이콘처럼)
    for x, y in ((7,2),(8,2),(9,3),(6,3)): put(img, x, y, hexc(0x55C030))
    put(img, 8, 1, hexc(0x8CE060))
    return img

def gnome():
    img = rock(0xD9A55A, 0xF6D08C, 0x8A6030)
    # 박힌 수정
    for x, y, c in ((6,5,0xBFF4FF),(7,4,0xFFFFFF),(5,6,0x7FD0F0)): put(img, x, y, hexc(c))
    return halo(img, 0xD9A55A, 70)

def gold():
    # 반짝이는 네 갈래 별 (가운데 동전)
    img = new()
    c = 5.5
    for y in range(N):
        for x in range(N):
            dx, dy = abs(x - c), abs(y - c)
            # 별 모양: |x|^0.5 + |y|^0.5 <= k
            v = math.sqrt(dx) + math.sqrt(dy)
            if v <= 1.1: put(img, x, y, hexc(0xFFFFFF))
            elif v <= 1.9: put(img, x, y, hexc(0xFFF0A0))
            elif v <= 2.6: put(img, x, y, hexc(0xFFD54A))
            elif v <= 3.0: put(img, x, y, hexc(0xD09A20))
    return halo(img, 0xFFD54A, 90)

def chaos():
    img = new(); px = img.load()
    c = 5.5
    cols = [0xFF5A7A, 0xFFD54A, 0x55E0FF, 0xB070FF]
    for y in range(N):
        for x in range(N):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            if r <= 4.2:
                ang = (math.atan2(dy, dx) + math.pi) / (2*math.pi)
                col = cols[int(ang*4) % 4]
                if r <= 1.3: col = 0xFFFFFF
                elif r >= 3.4: col = 0x6A2AA0
                px[x, y] = hexc(col)
    return halo(img, 0xD077FF, 110)

def rune():
    img = new(); px = img.load()
    c = 5.5
    for y in range(N):
        for x in range(N):
            d = abs(x - c) + abs(y - c)
            if d <= 5.0:
                px[x, y] = hexc(0x1E8C80 if d > 4.0 else 0x3FE0C8)
    # 가운데 룬 글자 (밝은 획)
    for x, y in ((5,3),(5,4),(5,5),(5,6),(5,7),(6,4),(4,6),(6,6),(4,4)):
        put(img, x, y, hexc(0xE8FFFA))
    return halo(img, 0x3FE0C8, 100)


def teardrop(hx, hy, R, L, light, mid, darkc, core, edge_alpha=255):
    img = new(); px = img.load()
    for y in range(N):
        for x in range(N):
            pxx, pyy = x+0.5, y+0.5
            dx, dy = pxx-hx, pyy-hy
            r = math.hypot(dx, dy)
            a = -(dx*U[0] + dy*U[1])
            b = dx*V[0] + dy*V[1]
            inside = r <= R or (0 < a < L and abs(b) <= R*(1 - a/L)**1.15)
            if not inside: continue
            # 빛은 왼쪽 위에서
            lx, ly = hx-1.1, hy-1.0
            lr = math.hypot(pxx-lx, pyy-ly)
            edge = (r > R-0.9) if a <= 0 else (abs(b) > R*(1 - a/L)**1.15 - 0.9)
            if lr < 0.9: col = core
            elif edge and (dx + dy) > 0: col = darkc
            elif lr < 2.2: col = light
            else: col = mid
            px[x, y] = hexc(col)
    return img

def water():
    img = teardrop(7.0, 5.0, 2.9, 5.8, 0x9AD8FF, 0x55B8FF, 0x2A78D0, 0xF0FCFF)
    # 뒤로 흩어지는 작은 물방울
    put(img, 1, 10, hexc(0x55B8FF, 220)); put(img, 3, 11, hexc(0x9AD8FF, 170))
    return halo(img, 0x55B8FF, 70)

def undine():
    img = teardrop(7.2, 4.8, 3.5, 8.0, 0xA8E4FF, 0x3FA8FF, 0x1E5FC0, 0xFFFFFF)
    # 물마루 (흰 거품) + 물방울
    for x, y in ((9,2),(10,3),(8,2)): put(img, x, y, hexc(0xE8FAFF))
    put(img, 0, 11, hexc(0x3FA8FF, 200)); put(img, 2, 11, hexc(0xA8E4FF, 160))
    return halo(img, 0x3FA8FF, 80)

def dark():
    f = comet(7.5, 4.5, 3.2, 9.0, taper=0.8, flick=1.1, seed=13, tailw=1.45)
    img = new(); px = img.load()
    for y in range(N):
        for x in range(N):
            v = f[y][x]
            if v >= 0.72: px[x, y] = hexc(0x14081F)        # 검은 속
            elif v >= 0.52: px[x, y] = hexc(0x3C2266)
            elif v >= 0.32: px[x, y] = hexc(0x7A56C0)
            elif v >= 0.16: px[x, y] = hexc(0xA88AE8, 210)
            elif v >= 0.07: px[x, y] = hexc(0x8A66CC, 120)
    return img

def arcs(radii, col_l, col_m, col_d, cx=3.2, cy=8.8, span=58):
    img = new(); px = img.load()
    base = math.degrees(math.atan2(U[1], U[0]))
    for y in range(N):
        for x in range(N):
            dx, dy = x+0.5-cx, y+0.5-cy
            r = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx)) - base
            ang = (ang + 180) % 360 - 180
            if abs(ang) > span: continue
            for k, R in enumerate(radii):
                d = abs(r - R)
                w = 0.78 - 0.45*abs(ang)/span          # 가운데가 두툼, 끝은 가늘게
                if d <= w:
                    mid_part = abs(ang) < span*0.45
                    col = col_l if (mid_part and k == len(radii)-1) else (col_m if abs(ang) < span*0.8 else col_d)
                    a = 255 if k == len(radii)-1 else 200
                    px[x, y] = hexc(col, a)
                    break
    return img

def wind():
    img = arcs([3.8, 6.6], 0xFFFFFF, 0xD8FFF0, 0x8CC8B0, span=52)
    return halo(img, 0xD8FFF0, 60)

def sylph():
    img = arcs([3.0, 5.6, 8.2], 0xF0FFF6, 0x9CFFC8, 0x4CC890)
    return halo(img, 0x9CFFC8, 70)

def gold():
    img = new()
    c = 5.5
    for y in range(N):
        for x in range(N):
            dx, dy = abs(x - c), abs(y - c)
            v = math.sqrt(dx) + math.sqrt(dy)
            if v <= 1.0: put(img, x, y, hexc(0xFFFFFF))
            elif v <= 1.65: put(img, x, y, hexc(0xFFF0A0))
            elif v <= 2.25: put(img, x, y, hexc(0xFFD54A))
            elif v <= 2.6: put(img, x, y, hexc(0xC89020))
    return halo(img, 0xFFD54A, 90)

def frost():
    return shard(6.8, 4.2, 2.1, 0xDFF8FF, 0x99E6FF, 0x5AA8D8, 0xFFFFFF)

SPIRITS = ['WATER','WIND','NATURE','FIRE','EARTH','ROCK','GOLD','DARK','FLAME','FROST','SHOCK','CHAOS','RUNE','UNDINE','SALAMANDER','GNOME','SYLPH','ICE']
MAKE = {'WATER':water,'WIND':wind,'NATURE':nature,'FIRE':fire,'EARTH':earth,'ROCK':rock,'GOLD':gold,'DARK':dark,
        'FLAME':flame,'FROST':frost,'SHOCK':shock,'CHAOS':chaos,'RUNE':rune,'UNDINE':undine,'SALAMANDER':salamander,
        'GNOME':gnome,'SYLPH':sylph,'ICE':ice}

def all_bolts():
    return [MAKE[s]() for s in SPIRITS]

if __name__ == '__main__':
    bolts = all_bolts()
    S = 10
    sheet = Image.new('RGBA', ((N+2)*S*9, (N+2)*S*2), (34, 30, 28, 255))
    for i, b in enumerate(bolts):
        x = (i % 9) * (N+2) * S + S; y = (i // 9) * (N+2) * S + S
        sheet.alpha_composite(b.resize((N*S, N*S), Image.NEAREST), (x, y))
    sheet.convert('RGB').save('/home/claude/work/bolt/bolts_sheet.png')
