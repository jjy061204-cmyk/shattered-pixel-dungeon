# 마법 기사 대기 동작 추가: "혼자 귀여운 포즈를 연습하다가 얼굴이 빨개지며 그만둠"
# 원칙: 몸·얼굴 그림은 원본 그대로(부위를 잘라 옮기지 않음). 움직임은 그림 전체를 한 덩어리로만
#  (살짝 뒤돌아보기=좌우 반전, 통통 뛰기=위로 이동, 고개 갸웃=위로 갈수록 1~2칸 기울이기).
#  얼굴은 새로 찍지 않고, 볼·피부 칸에 붉은 기운만 덧칠함. 눈 칸은 건드리지 않음.
#  귀여운 소품(하트, 고양이 귀, 작은 하트)은 에테르 점토가 모여 빚어지는 것으로 표현.
import math, json, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/work/mk')
import anim2 as A
from anim2 import F, full, sway_at, put, star, shift, ETH, DARK_E, EY, EX

# ── 얼굴 붉어짐 ──
EYE_PX = {(30, 33), (31, 33), (36, 32), (30, 32), (31, 32), (29, 33)}
FACE = [(x, y) for y in range(31, 36) for x in range(28, 38)]
CHEEK_L = [(30, 34), (31, 34)]
CHEEK_R = [(35, 34), (36, 34)]


def mix(c, t, k):
    return tuple(int(round(c[i] + (t[i] - c[i]) * k)) for i in range(3))


def blush(img, level):
    """level 0~3: 볼부터 붉어져 얼굴 전체로 번짐 (피부 칸만, 눈·속눈썹은 그대로)"""
    if level <= 0:
        return img
    out = img.copy()
    src = A.BODY_SRC
    for (x, y) in FACE:
        if (x, y) in EYE_PX or out[y, x, 3] == 0:
            continue
        c = tuple(int(v) for v in out[y, x, :3])
        lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
        if lum < 120:           # 속눈썹·머리카락 그림자
            continue
        k = {1: 0.0, 2: 0.2, 3: 0.48}[level]
        if y == 35:
            k = {1: 0.0, 2: 0.28, 3: 0.52}[level]
        if k > 0:
            out[y, x, :3] = mix(c, (255, 140, 165), k)
    ck = {1: (0.5, (255, 130, 160)), 2: (0.8, (242, 96, 130)), 3: (0.92, (226, 62, 104))}[level]
    for (x, y) in CHEEK_L + CHEEK_R:
        c = tuple(int(v) for v in img[y, x, :3])
        out[y, x, :3] = mix(c, ck[1], ck[0])
    if level >= 3:   # 볼 아래까지 번짐
        for (x, y) in [(31, 35), (35, 35), (32, 34), (34, 34)]:
            c = tuple(int(v) for v in out[y, x, :3])
            out[y, x, :3] = mix(c, (236, 90, 125), 0.55)
    return out


# ── 소품: 하트 ──
HEARTS = {
    2: [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."],
    3: [".###.###.", "#########", "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."],
    4: [".####.####.", "###########", "###########", "###########", "###########", ".#########.",
        "..#######..", "...#####...", "....###....", ".....#....."],
    5: ["..###...###..", ".#####.#####.", "#############", "#############", "#############", "#############",
        ".###########.", "..#########..", "...#######...", "....#####....", ".....###.....", "......#......"],
}


def heart(img, cx, cy, s, t=0, cols=None):
    """s: 크기(2~5). 점토 빛깔 하트, 짙은 보라 테두리, 왼쪽 위 하얀 반짝임"""
    pal = cols or [(255, 182, 232), (214, 150, 236), (196, 164, 255), (124, 170, 255)]
    pat = HEARTS[int(round(min(5, max(2, s))))]
    h, w = len(pat), len(pat[0])
    x0, y0 = int(round(cx - w / 2.0)), int(round(cy - h / 2.0))
    pts = {(x0 + i, y0 + j) for j, row in enumerate(pat) for i, ch in enumerate(row) if ch == '#'}
    for (x, y) in pts:
        edge = any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if edge:
            put(img, x, y, DARK_E)
        else:
            put(img, x, y, pal[int((x * 0.5 + y * 0.7 + t)) % len(pal)])
    # 반짝임: 왼쪽 볼록한 곳
    if w >= 9:
        put(img, x0 + 2, y0 + 2, (255, 255, 255)); put(img, x0 + 2, y0 + 3, (250, 236, 255))
        if w >= 11: put(img, x0 + 3, y0 + 2, (250, 236, 255))
    elif w >= 7:
        put(img, x0 + 2, y0 + 1, (255, 255, 255))
    return pts


def mini_heart(img, x, y, c=(255, 150, 210)):
    pat = [".#.#.", "#####", ".###.", "..#.."]
    for j, row in enumerate(pat):
        for i, ch in enumerate(row):
            if ch == '#':
                put(img, x + i, y + j, c)
    put(img, x + 1, y + 1, (255, 236, 248))


# ── 소품: 점토로 빚은 고양이 귀 ──
def tri_fill(p0, p1, p2):
    xs = [p[0] for p in (p0, p1, p2)]; ys = [p[1] for p in (p0, p1, p2)]
    out = set()

    def sgn(a, b, c):
        return (a[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (a[1] - c[1])
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            p = (x + 0.5, y + 0.5)
            d1, d2, d3 = sgn(p, p0, p1), sgn(p, p1, p2), sgn(p, p2, p0)
            neg = d1 < 0 or d2 < 0 or d3 < 0
            pos = d1 > 0 or d2 > 0 or d3 > 0
            if not (neg and pos):
                out.add((x, y))
    return out


def ears(img, droop=0, wiggle=0, scale=1.0):
    """머리 위 양쪽에 에테르 점토 고양이 귀. droop: 바깥으로 처짐, wiggle: 오른쪽 귀 끝이 까딱"""
    s = scale
    L = [(int(round(20 - droop * 2)), int(round(19 - 8 * s + droop * 2))), (19, 20), (27, 16)]
    R = [(int(round(40 + droop * 2 + wiggle)), int(round(19 - 8 * s + droop * 2 + abs(wiggle)))), (32, 16), (40, 20)]
    for tri, inner_c in ((L, (255, 176, 226)), (R, (255, 176, 226))):
        if s <= 0.2:
            continue
        pts = tri_fill(*tri)
        for (x, y) in pts:
            edge = any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, -1)))
            if edge:
                put(img, x, y, DARK_E)
            else:
                put(img, x, y, ETH[(x + y) % 3] if (x + y) % 4 else (236, 232, 255))
        # 귀 안쪽 분홍
        ax, ay = tri[0]
        bx = (tri[1][0] + tri[2][0]) / 2.0
        by = (tri[1][1] + tri[2][1]) / 2.0
        for k in range(2, 6):
            f = k / 7.0
            px, py = ax + (bx - ax) * f, ay + (by - ay) * f
            if (int(round(px)), int(round(py))) in pts:
                put(img, px, py, inner_c)
        put(img, ax, ay + 1 if (ax, ay + 1) in pts else ay, (250, 240, 255))


def orbs(img, pts, t=0):
    for (x, y, r) in pts:
        A.orb(img, x, y, r, t)


# ── 김 (부끄러움) ──
def puff(img, cx, cy, r, a=230):
    """뭉게뭉게 김: 동그라미 셋이 겹친 작은 구름 (빈 칸에만)"""
    blobs = [(cx, cy, r), (cx - r * 0.85, cy + r * 0.45, r * 0.72), (cx + r * 0.85, cy + r * 0.35, r * 0.78)]
    pix = {}
    for (bx, by, br) in blobs:
        for y in range(int(by - br - 1), int(by + br + 2)):
            for x in range(int(bx - br - 1), int(bx + br + 2)):
                d = math.hypot(x - bx, y - by)
                if d <= br + 0.35:
                    pix[(x, y)] = min(pix.get((x, y), 9), d - br)
    for (x, y), e in pix.items():
        edge = any((x + dx, y + dy) not in pix for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        under = (x, y + 1) not in pix
        c = (214, 208, 234) if edge else ((236, 232, 248) if under else (252, 250, 255))
        if 0 <= x < F and 0 <= y < F and img[y, x, 3] == 0:
            img[y, x] = c + (a if not edge else int(a * 0.85),)


def sweat(img, x, y):
    put(img, x, y, (236, 248, 255)); put(img, x, y + 1, (170, 214, 255)); put(img, x - 1, y + 1, (236, 248, 255))
    put(img, x, y + 2, (120, 170, 240)); put(img, x - 1, y + 2, (170, 214, 255)); put(img, x + 1, y + 1, (120, 170, 240))


# ── 그림 전체 변형 ──
def lean(img, top):
    """발은 그대로, 위로 갈수록 top칸까지 기울임 (고개 갸웃)"""
    if top == 0:
        return img
    out = np.zeros_like(img)
    for y in range(F):
        d = int(round(top * max(0, (62 - y)) / 48.0))
        if d > 0:
            out[y, d:] = img[y, :F - d]
        elif d < 0:
            out[y, :F + d] = img[y, -d:]
        else:
            out[y] = img[y]
    return out


def flip(img):
    return img[:, ::-1].copy()


def head_xy(tf, x=30, y=16):
    """몸 좌표 (x,y)가 변형 뒤 어디로 가는지 (김·땀방울 위치용)"""
    fl, top, dx, dy = tf
    d = int(round(top * max(0, (62 - y)) / 48.0))
    x2 = x + d + dx
    y2 = y + dy
    if fl:
        x2 = F - 1 - x2
    return x2, y2


def present(keep, seed=5):
    rng = np.random.RandomState(seed)
    order = rng.permutation(len(EY))
    k = int(len(EY) * keep)
    m = np.zeros((F, F), bool)
    sel = order[:k]
    m[EY[sel], EX[sel]] = True
    return m


def frame(t, eye=None, keep=1.0, boost=0.0, bl=0, props=None, tf=(False, 0, 0, 0), after=None, n=12):
    img = full(t, n, sway_at(t, n), eye, boost, None if keep >= 1 else present(keep))
    img = blush(img, bl)
    if props:
        props(img)
    fl, top, dx, dy = tf
    img = lean(img, top)
    if dx or dy:
        img = shift(img, dx, dy)
    if fl:
        img = flip(img)
    if after:
        after(img, tf)
    return img


HX, HY = 45, 39   # 하트 자리 (손 앞, 원래 점토가 일렁이던 쪽)


def cute():
    fr = []
    # A. 슬쩍 뒤돌아보며 아무도 없는지 확인
    fr.append(frame(0))                                                     # 0
    fr.append(frame(1, tf=(True, 0, 0, 0)))                                 # 1 뒤돌아봄
    fr.append(frame(2, tf=(True, 0, 0, 0)))                                 # 2
    fr.append(frame(3, eye='half'))                                         # 3 다시 앞: 눈을 가늘게 (좋아, 아무도 없어)
    # B. 점토를 끌어모아 하트 → 통통 뛰며 갸웃
    fr.append(frame(4, keep=0.6, boost=0.2,
                    props=lambda im: orbs(im, [(HX, HY, 1.6)], 4)))         # 4
    fr.append(frame(5, keep=0.25, boost=0.25,
                    props=lambda im: (orbs(im, [(HX, HY, 2.6)], 5), star(im, 50, 34, 1), star(im, 40, 44, 1))))  # 5
    fr.append(frame(6, keep=0.0, props=lambda im: heart(im, HX, HY, 2, 6)))                 # 6 작은 하트
    fr.append(frame(7, keep=0.0, props=lambda im: heart(im, HX, HY, 3, 7),
                    tf=(False, 0, 0, 1)))                                                      # 7 살짝 웅크림
    fr.append(frame(8, eye='closed', keep=0.0,
                    props=lambda im: (heart(im, HX, HY, 4, 8), star(im, 52, 31, 1), star(im, 39, 47, 1)),
                    tf=(False, 2, 0, -2)))                                                     # 8 통! 갸웃+눈웃음
    fr.append(frame(9, eye='closed', keep=0.0,
                    props=lambda im: (heart(im, HX, HY, 5, 9), star(im, 53, 33, 2)),
                    tf=(False, 2, 0, 0)))                                                      # 9 착지, 하트 두근
    fr.append(frame(10, eye='closed', keep=0.0,
                    props=lambda im: (heart(im, HX, HY, 4, 10), star(im, 51, 30, 1), star(im, 40, 34, 1)),
                    tf=(False, 2, 0, 0)))                                                      # 10
    # C. 더 귀엽게: 하트가 둘로 나뉘어 머리 위 고양이 귀가 됨
    fr.append(frame(11, keep=0.0,
                    props=lambda im: orbs(im, [(38, 30, 2.0), (30, 26, 2.0)], 11),
                    tf=(False, 1, 0, 0)))                                                      # 11 하트가 쪼개져 위로
    fr.append(frame(0, keep=0.0, props=lambda im: ears(im, scale=0.55)))                      # 12 귀가 돋아남
    fr.append(frame(1, eye='closed', keep=0.0,
                    props=lambda im: (ears(im), mini_heart(im, 39, 29)),
                    tf=(False, -2, 0, -1)))                                                    # 13 반대로 갸웃 + 작은 하트
    fr.append(frame(2, eye='closed', keep=0.0,
                    props=lambda im: (ears(im, wiggle=1), mini_heart(im, 39, 29)),
                    tf=(False, -2, 0, 0), after=lambda im, tf: star(im, 47, 18, 1)))           # 14 귀 까딱
    fr.append(frame(3, eye='closed', keep=0.0,
                    props=lambda im: (ears(im), mini_heart(im, 39, 28, (255, 170, 220))),
                    tf=(False, -2, 0, 0), after=lambda im, tf: (star(im, 12, 20, 1), star(im, 49, 22, 2))))  # 15
    # D. 문득 정신이 듦 → 볼부터 빨개짐
    fr.append(frame(4, keep=0.0, bl=1, props=lambda im: (ears(im), mini_heart(im, 39, 29))))  # 16 멈칫
    fr.append(frame(5, keep=0.0, bl=2, props=lambda im: (ears(im, droop=0.5), sweat(im, 41, 22))))   # 17
    fr.append(frame(6, keep=0.0, bl=3, props=lambda im: (ears(im, droop=1.0), sweat(im, 41, 23)),
                    tf=(False, 0, 1, 0),
                    after=lambda im, tf: (puff(im, *head_xy(tf, 24, 11), 1.8), puff(im, *head_xy(tf, 37, 10), 1.6))))  # 18 화끈
    fr.append(frame(7, keep=0.0, bl=3, props=lambda im: (ears(im, droop=1.2), sweat(im, 41, 24)),
                    tf=(False, 0, -1, 0),
                    after=lambda im, tf: (puff(im, *head_xy(tf, 23, 8), 2.4), puff(im, *head_xy(tf, 38, 7), 2.2),
                                          puff(im, *head_xy(tf, 31, 10), 1.5))))                                           # 19 부들부들
    # E. 그만둠: 귀가 펑 흩어지고, 고개를 돌려 버림
    def popped(im):
        for (x, y, r) in [(19, 9, 1), (23, 6, 1), (41, 9, 1), (37, 5, 2), (45, 14, 1), (16, 15, 1)]:
            star(im, x, y, r, (255, 196, 240) if r == 2 else (236, 232, 255))
    fr.append(frame(8, eye='closed', keep=0.0, bl=3, props=popped, tf=(False, 0, 0, 1),
                    after=lambda im, tf: (puff(im, *head_xy(tf, 24, 5), 2.6), puff(im, *head_xy(tf, 38, 4), 2.4))))  # 20 펑!
    fr.append(frame(9, eye='closed', keep=0.3, boost=-0.3, bl=3, tf=(True, 0, 0, 1),
                    after=lambda im, tf: (puff(im, *head_xy(tf, 26, 9), 2.0), puff(im, *head_xy(tf, 36, 4), 2.6))))  # 21 홱 돌아섬
    fr.append(frame(10, keep=0.7, boost=-0.2, bl=3, tf=(True, 0, 0, 0),
                    after=lambda im, tf: (puff(im, *head_xy(tf, 25, 5), 2.5), puff(im, *head_xy(tf, 37, 2), 2.0))))  # 22
    fr.append(frame(11, keep=1.0, bl=2, tf=(True, 0, 0, 0),
                    after=lambda im, tf: puff(im, *head_xy(tf, 30, 3), 2.0, 150)))                                    # 23
    fr.append(frame(0, eye='half', bl=2))                                    # 24 다시 앞, 아무 일 없었던 척
    fr.append(frame(1, bl=1))                                                # 25
    return fr


# 재생 순서 (같은 장면을 겹쳐 잠깐 머무름)
CUTE_SEQ = [0, 1, 2, 2, 1, 3, 3, 4, 5, 6, 7, 8, 9, 10, 9, 10, 11, 12, 13, 14, 15, 14, 15, 16, 16, 17, 18, 19, 18, 19,
            20, 21, 22, 22, 23, 23, 24, 24, 25, 25]

COLS = 32

if __name__ == '__main__':
    allf = []
    index = {}
    for name, fn in A.LAYOUT:
        f = fn()
        index[name] = list(range(len(allf), len(allf) + len(f)))
        allf += f
    c = cute()
    index['cute'] = list(range(len(allf), len(allf) + len(c)))
    allf += c
    import attack3
    atk = attack3.attack()
    index['attack3'] = list(range(len(allf), len(allf) + len(atk)))
    allf += atk
    import walk3
    wk = walk3.walk()
    index['walk3'] = list(range(len(allf), len(allf) + len(wk)))
    allf += wk
    import pickle
    for nm in ('die', 'read', 'operate'):
        g = pickle.load(open('/home/claude/work/mk/gpt/%s_final.pkl' % nm, 'rb'))
        index['gpt_' + nm] = list(range(len(allf), len(allf) + len(g)))
        allf += g
    n = len(allf)
    rows = (n + COLS - 1) // COLS
    sheet = np.zeros((F * rows, F * COLS, 4), np.uint8)
    for i, f in enumerate(allf):
        r, cc = divmod(i, COLS)
        sheet[r * F:(r + 1) * F, cc * F:(cc + 1) * F] = f
    Image.fromarray(sheet).save('magic_knight_hd3.png')
    json.dump(index, open('index3.json', 'w'))
    print({k: (v[0], v[-1]) for k, v in index.items()}, 'total', n, 'sheet', sheet.shape)
    # 미리보기
    S = 4
    base = index['cute'][0]
    pv = Image.new('RGBA', (13 * F * S, 2 * F * S), (54, 50, 48, 255))
    for i in range(len(c)):
        im = Image.fromarray(c[i]).resize((F * S, F * S), Image.NEAREST)
        pv.alpha_composite(im, ((i % 13) * F * S, (i // 13) * F * S))
    pv.save('cute_frames.png')
    gif = []
    for k in CUTE_SEQ:
        bg = Image.new('RGBA', (F * 4, F * 4), (54, 50, 48, 255))
        bg.alpha_composite(Image.fromarray(c[k]).resize((F * 4, F * 4), Image.NEAREST))
        gif.append(bg.convert('RGB'))
    gif[0].save('cute.gif', save_all=True, append_images=gif[1:], duration=110, loop=0)
