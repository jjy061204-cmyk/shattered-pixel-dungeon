# 현대 도시 영화관: 집기·간판·스크린·바닥·직원·관객·아이템 그림
# 실행하면 게임 그림 파일에 바로 붙여 넣음 (같은 자리에 덮어쓰므로 여러 번 돌려도 됨)
#   modern_props.png 176~211, modern_floors.png 24~29, clerks.png 11~16줄, items.png MOD_ARMOR+8~11
import sys, random, math
sys.path.insert(0, '/home/claude/work/art2')
from PIL import Image
from px import M, render, mix
from props2 import G, mats, on_floor, counter_grid, FACADE, clerk as mkclerk, WOOD

REPO = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
ENV = REPO + 'environment/custom_tiles/'
SPR = REPO + 'sprites/'

RED = (178, 34, 46)
GOLD = (236, 190, 70)
BULB = M((255, 236, 150), 'even', lo=4, hi=5, edge=False)

def wall_bg(im):
    return Image.alpha_composite(FACADE.copy(), im)

# ---------------- 글자 (3x5) ----------------
FONT = {
    'C': ["111", "100", "100", "100", "111"], 'I': ["111", "010", "010", "010", "111"],
    'N': ["1001", "1101", "1011", "1001", "1001"], 'E': ["111", "100", "110", "100", "111"],
    'M': ["10001", "11011", "10101", "10001", "10001"], 'A': ["010", "101", "111", "101", "101"],
    'R': ["110", "101", "110", "101", "101"], 'O': ["111", "101", "101", "101", "111"],
}
def text(g, x, y, s, ch):
    for c in s:
        if c == ' ': x += 2; continue
        for yy, row in enumerate(FONT[c]):
            for xx, v in enumerate(row):
                if v == '1': g.put(x + xx, y + yy, ch)
        x += len(FONT[c][0]) + 1

# ---------------- 바깥 벽 간판 (4칸, 64x16) ----------------
def marquee():
    g = G(64, 16)
    g.rect(1, 1, 62, 14, 'Z'); g.rect(3, 3, 60, 12, 'z')
    for x in range(2, 63, 3): g.put(x, 1, 'b'); g.put(x, 14, 'b')
    for y in range(4, 13, 3): g.put(1, y, 'b'); g.put(62, y, 'b')
    # 필름 릴
    g.ell(9, 8, 4.2, 4.2, 'Y'); g.put(8, 6, 'z'); g.put(10, 6, 'z'); g.put(7, 9, 'z'); g.put(11, 9, 'z'); g.put(9, 8, 'z')
    text(g, 16, 5, 'CINEMA', 'w')   # 가로 24칸
    # 오른쪽 상영 중 표시: 붉은 빛 막대 둘
    g.hl(47, 58, 6, 'r'); g.hl(47, 58, 9, 'r'); g.put(49, 7, 'w'); g.put(52, 8, 'w'); g.put(55, 7, 'w'); g.put(57, 8, 'w')
    g.outline()
    im = render(g.art(), dict(Z=M(GOLD, 'hcyl', gloss=True), z=M((44, 18, 30), 'flat', edge=False),
                              b=BULB, Y=M(GOLD, 'sphere', gloss=True), w=M((255, 248, 226), 'even', lo=4, hi=5, edge=False),
                              r=M((236, 64, 70), 'even', lo=4, hi=5, edge=False)))
    out = Image.new('RGBA', (64, 16))
    for i in range(4):
        out.paste(wall_bg(im.crop((i * 16, 0, i * 16 + 16, 16))), (i * 16, 0))
    return [out.crop((i * 16, 0, i * 16 + 16, 16)) for i in range(4)]

# ---------------- 벽 포스터 (네 장르) ----------------
def poster(kind):
    g = G()
    g.rect(2, 0, 13, 15, 'F'); g.rect(3, 1, 12, 14, 'P')
    m = dict(F=M((40, 36, 44), 'flat', gloss=True))
    if kind == 0:     # 액션: 주황 폭발, 사람 그림자
        m['P'] = M((250, 150, 50), 'sphere', light=(0.5, 0.4))
        g.ell(8, 6, 4, 3.5, 'y'); g.rect(7, 8, 8, 13, 's'); g.rect(6, 9, 9, 10, 's'); g.put(6, 13, 's'); g.put(9, 13, 's')
        m['y'] = M((255, 236, 140), 'sphere'); m['s'] = M((40, 30, 40), 'even', edge=False)
    elif kind == 1:   # 로맨스: 분홍 바탕 하트
        m['P'] = M((240, 170, 200), 'flat')
        g.ell(6.5, 6, 2.2, 2.2, 'h'); g.ell(9.5, 6, 2.2, 2.2, 'h'); g.rect(5, 7, 10, 8, 'h'); g.rect(6, 9, 9, 9, 'h'); g.hl(7, 8, 10, 'h')
        g.hl(4, 11, 12, 'w'); g.hl(5, 10, 13, 'w')
        m['h'] = M((220, 50, 80), 'sphere', gloss=True); m['w'] = M((255, 250, 250), 'even', edge=False)
    elif kind == 2:   # 공포: 어두운 초록, 빛나는 두 눈, 손자국
        m['P'] = M((40, 64, 52), 'flat')
        g.put(6, 6, 'e'); g.put(9, 6, 'e'); g.put(6, 7, 'r'); g.put(9, 7, 'r')
        g.rect(5, 10, 6, 13, 'r'); g.put(4, 10, 'r'); g.put(7, 9, 'r')
        m['e'] = M((240, 250, 160), 'even', lo=5, edge=False); m['r'] = M((150, 30, 40), 'even', edge=False)
    else:             # SF: 남색 우주, 고리 행성, 별
        m['P'] = M((40, 50, 110), 'flat')
        g.ell(8, 8, 3, 3, 'p'); g.hl(3, 12, 8, 'o'); g.put(4, 3, 'w'); g.put(11, 2, 'w'); g.put(10, 12, 'w'); g.put(4, 13, 'w')
        m['p'] = M((120, 200, 240), 'sphere', gloss=True); m['o'] = M((250, 210, 120), 'even'); m['w'] = M((255, 255, 255), 'even', lo=5, edge=False)
    g.hl(3, 12, 1, 't')
    m['t'] = M((255, 255, 255), 'even', lo=4, edge=False)
    g.outline()
    return wall_bg(render(g.art(), m))

# ---------------- 매점 계산대 위 기계 ----------------
def popcorn_counter():
    g = counter_grid()
    g.rect(3, 0, 12, 6, 'R'); g.rect(4, 1, 11, 5, 'g')
    for (x, y) in ((4, 4), (5, 3), (6, 4), (7, 5), (8, 4), (9, 3), (10, 4), (11, 5), (5, 5), (9, 5), (6, 2), (8, 3), (10, 2), (4, 5)):
        g.put(x, y, 'y')
    g.hl(3, 12, 0, 'r')
    g.outline()
    return on_floor(render(g.art(), mats(e=('T', 2), R=M((210, 40, 50), 'flat', gloss=True), r=M((250, 220, 90), 'hcyl', gloss=True),
                                         g=M((220, 236, 246), 'flat', gloss=True, edge=False), y=M((252, 236, 160), 'sphere'),
                                         w=M((170, 26, 38), 'flat'), d=('w', 1))), shadow=False)

def warmer_counter():
    g = counter_grid()
    g.rect(2, 0, 13, 5, 'm'); g.rect(3, 1, 12, 4, 'g')
    for x in (4, 8): g.rect(x, 2, x + 2, 3, 'b'); g.put(x, 2, 'h'); g.put(x + 2, 3, 'h')   # 핫도그 빵
    g.rect(11, 2, 11, 3, 'n')
    g.hl(4, 6, 2, 's'); g.hl(8, 10, 2, 's')
    g.outline()
    return on_floor(render(g.art(), mats(e=('T', 2), g=M((236, 210, 150), 'flat', gloss=True, edge=False), b=M((226, 170, 90), 'hcyl'),
                                         s=M((190, 70, 50), 'hcyl', gloss=True), h=('b', 1), n=M((250, 200, 60), 'even'),
                                         w=M((170, 26, 38), 'flat'), d=('w', 1))), shadow=False)

def soda_counter():
    g = counter_grid()
    g.rect(3, 0, 12, 6, 'D'); g.rect(4, 1, 11, 3, 'L')
    for x in (5, 8, 11): g.vl(x - 1, 4, 5, 'f')
    g.put(5, 1, 'c'); g.put(7, 1, 'o'); g.put(9, 1, 'u'); g.put(11, 1, 'c')
    g.rect(13, 2, 14, 6, 'p'); g.hl(13, 14, 1, 'q')                   # 컵 쌓음
    g.outline()
    return on_floor(render(g.art(), mats(e=('T', 2), L=M((40, 60, 80), 'flat', edge=False), c=M((230, 60, 60), 'even'),
                                         o=M((250, 160, 60), 'even'), u=M((80, 200, 240), 'even'),
                                         p=M((250, 250, 246), 'cyl', gloss=True), q=M((220, 50, 60), 'even'),
                                         w=M((170, 26, 38), 'flat'), d=('w', 1))), shadow=False)

def ticket_counter():
    g = counter_grid()
    g.rect(3, 0, 12, 5, 'D'); g.rect(4, 1, 11, 4, 's')
    g.hl(5, 10, 2, 'W'); g.rect(5, 3, 6, 3, 'y'); g.rect(8, 3, 10, 3, 'G')
    g.outline()
    return on_floor(render(g.art(), mats(e=('T', 2), s=M((50, 70, 120), 'flat', gloss=True, edge=False), y=M((250, 200, 80), 'even'),
                                         G=M((240, 80, 90), 'even'), w=M((170, 26, 38), 'flat'), d=('w', 1))), shadow=False)

def red_counter():
    g = counter_grid()
    g.outline()
    return on_floor(render(g.art(), mats(e=('T', 2), w=M((170, 26, 38), 'flat'), d=('w', 1))), shadow=False)

def standee(kind):
    """세워 둔 영화 홍보판 (받침 위 큰 그림)"""
    g = G()
    g.rect(3, 0, 12, 11, 'F'); g.rect(4, 1, 11, 10, 'P')
    g.vl(7, 12, 13, 'f'); g.vl(8, 12, 13, 'f'); g.hl(5, 10, 14, 'D')
    cols = [((250, 150, 60), (60, 40, 50)), ((120, 200, 240), (255, 250, 230)), ((230, 120, 170), (255, 240, 120))][kind]
    m = mats(F=M((30, 30, 36), 'flat', gloss=True), P=M(cols[0], 'sphere', light=(0.4, 0.3)), q=M(cols[1], 'even', edge=False))
    if kind == 0:
        g.rect(7, 4, 8, 9, 'q'); g.rect(6, 5, 9, 6, 'q'); g.put(7, 3, 'q'); g.put(8, 3, 'q')
    elif kind == 1:
        g.ell(8, 5, 2.5, 2.5, 'q'); g.hl(5, 10, 8, 'q')
    else:
        g.put(6, 4, 'q'); g.put(9, 4, 'q'); g.hl(6, 9, 7, 'q'); g.put(5, 6, 'q'); g.put(10, 6, 'q')
    g.outline()
    return on_floor(render(g.art(), m))

def sofa(right):
    """대기석 긴 소파 (두 칸, 붉은 벨벳)"""
    g = G(32, 16)
    g.rect(1, 3, 30, 8, 'B'); g.rect(1, 9, 30, 12, 'S'); g.rect(0, 6, 2, 13, 'A'); g.rect(29, 6, 31, 13, 'A')
    g.vl(15, 4, 8, 'b'); g.vl(16, 4, 8, 'b'); g.vl(15, 9, 12, 's'); g.vl(16, 9, 12, 's')
    g.vl(3, 14, 15, 'f'); g.vl(28, 14, 15, 'f')
    g.outline()
    im = render(g.art(), mats(B=M((190, 40, 56), 'flat', gloss=True), b=('B', 2), S=M((210, 56, 70), 'top', gloss=True), s=('S', 2),
                              A=M((150, 30, 44), 'cyl', gloss=True)))
    half = im.crop((16, 0, 32, 16)) if right else im.crop((0, 0, 16, 16))
    return on_floor(half)

def claw_machine():
    g = G()
    g.rect(2, 0, 13, 15, 'K'); g.rect(3, 1, 12, 8, 'g'); g.rect(3, 10, 12, 14, 'k')
    g.hl(3, 12, 1, 'Y'); g.vl(8, 2, 4, 'f'); g.put(7, 5, 'f'); g.put(9, 5, 'f')
    for (x, y, c) in ((4, 7, 'a'), (5, 7, 'a'), (6, 8, 'b'), (7, 8, 'b'), (10, 7, 'c'), (11, 7, 'c'), (9, 8, 'a'), (4, 8, 'c')):
        g.put(x, y, c)
    g.rect(5, 11, 6, 12, 'J'); g.put(10, 11, 'r'); g.rect(9, 13, 11, 13, 'D')
    g.outline()
    return on_floor(render(g.art(), mats(K=M((240, 120, 170), 'flat', gloss=True), k=('K', 2), g=M((210, 236, 250), 'flat', gloss=True, edge=False),
                                         Y=M((255, 230, 120), 'even', lo=4, edge=False), a=M((250, 230, 120), 'sphere'),
                                         b=M((150, 210, 250), 'sphere'), c=M((250, 170, 200), 'sphere'),
                                         J=M((60, 60, 70), 'cyl'), r=M((230, 60, 60), 'sphere', gloss=True))))

def photo_booth(right):
    """네 컷 사진 부스 (두 칸): 왼쪽 커튼 입구, 오른쪽 화면과 사진 나오는 곳"""
    g = G(32, 16)
    g.rect(1, 0, 30, 15, 'W'); g.hl(1, 30, 0, 'p'); g.hl(1, 30, 1, 'p')
    g.rect(3, 3, 14, 15, 'C')
    for x in range(4, 14, 3): g.vl(x, 3, 15, 'c')
    g.rect(18, 3, 27, 9, 'D'); g.rect(19, 4, 26, 8, 's'); g.ell(22.5, 6.5, 1.6, 1.6, 'e')
    g.rect(19, 11, 21, 15, 'f')
    for i, y in enumerate((11, 12, 13, 14)): g.put(24, y, 'abcd'[i]); g.put(25, y, 'abcd'[i])
    g.outline()
    im = render(g.art(), mats(W=M((250, 248, 244), 'flat', gloss=True), p=M((240, 120, 170), 'hcyl', gloss=True),
                              C=M((70, 70, 84), 'flat'), c=M((50, 50, 60), 'even', edge=False), s=M((130, 200, 240), 'flat', gloss=True, edge=False),
                              e=M((40, 40, 50), 'sphere', gloss=True), a=M((250, 200, 210), 'even'), b=M((200, 230, 250), 'even'),
                              d=M((250, 236, 160), 'even')))
    half = im.crop((16, 0, 32, 16)) if right else im.crop((0, 0, 16, 16))
    return on_floor(half)

# ---------------- 상영관: 스크린(6칸 x 2줄)과 커튼 ----------------
def screen_and_curtains():
    """가로 8칸(커튼 1 + 스크린 6 + 커튼 1) x 세로 2칸. 위 줄은 벽, 아래 줄은 무대 앞"""
    g = G(128, 32)
    # 무대
    g.rect(0, 26, 127, 31, 'T'); g.hl(0, 127, 26, 't')
    # 스크린 틀
    g.rect(17, 1, 110, 25, 'K'); g.rect(19, 3, 108, 23, 'S')
    # 커튼 (붉은 주름)
    for side in (0, 1):
        x0 = 0 if side == 0 else 112
        g.rect(x0, 0, x0 + 15, 27, 'C')
        for x in range(x0 + 1, x0 + 16, 3): g.vl(x, 0, 27, 'c')
        g.hl(x0, x0 + 15, 0, 'V'); g.hl(x0, x0 + 15, 1, 'V')
        tie = x0 + (12 if side == 0 else 3)
        g.rect(tie, 15, tie + 1, 16, 'Y')
    g.hl(0, 127, 0, 'V')
    g.outline()
    m = dict(T=M((90, 56, 40), 'flat'), t=M((130, 90, 60), 'even'), K=M((24, 22, 28), 'flat'),
             S=M((232, 236, 240), 'flat', edge=False), C=M((176, 30, 44), 'cyl', gloss=True), c=M((120, 18, 30), 'even', edge=False),
             V=M((140, 22, 36), 'hcyl', gloss=True), Y=M(GOLD, 'sphere', gloss=True))
    im = render(g.art(), m)
    # 스크린 속 장면: 노을 바다와 돛단배, 위쪽은 빛이 바램
    px = im.load()
    for y in range(3, 24):
        for x in range(19, 109):
            t = (y - 3) / 20.0
            if y < 15:
                c = mix((250, 186, 120), (120, 110, 190), 1 - t * 1.5 if t < 0.66 else 0)
            else:
                c = mix((60, 80, 140), (30, 40, 90), (y - 15) / 8.0)
            # 해
            if (x - 70) ** 2 + ((y - 14) * 1.3) ** 2 < 30 and y <= 14: c = (255, 230, 170)
            if y > 15 and abs(x - 70) < 8 - (y - 15) and (x + y) % 3 == 0: c = (250, 200, 150)
            # 배
            if 38 <= x <= 50 and 18 <= y <= 19 and x - 38 >= (y - 18): c = (30, 24, 34)
            if x == 44 and 10 <= y <= 17: c = (30, 24, 34)
            if 45 <= x <= 49 and 11 <= y <= 17 and (x - 45) <= (y - 11) * 0.7: c = (240, 236, 220)
            px[x, y] = c + (255,)
    # 위 줄은 벽 위에 그림
    top = Image.alpha_composite(Image.new('RGBA', (128, 16)), im.crop((0, 0, 128, 16)))
    tops = [wall_bg(top.crop((i * 16, 0, i * 16 + 16, 16))) for i in range(8)]
    bots = [im.crop((i * 16, 16, i * 16 + 16, 32)) for i in range(8)]
    return tops, bots

def speaker():
    g = G()
    g.rect(4, 0, 11, 14, 'D')
    g.ell(8, 4, 2.4, 2.4, 'c'); g.ell(8, 10, 3, 3, 'c'); g.put(8, 4, 'h'); g.put(8, 10, 'h')
    g.hl(4, 11, 15, 'b')
    g.outline()
    return on_floor(render(g.art(), mats(D=M((48, 48, 56), 'flat', gloss=True), c=M((26, 26, 32), 'sphere'), h=M((90, 90, 100), 'even'))))

def seat(kind=0):
    """뒤에서 본 붉은 상영관 의자 (지나갈 수 있음)"""
    g = G()
    g.rect(2, 2, 13, 11, 'B'); g.rect(3, 3, 12, 4, 'b')
    g.rect(0, 7, 1, 14, 'A'); g.rect(14, 7, 15, 14, 'A'); g.rect(3, 12, 12, 14, 'S')
    g.put(0, 6, 'c'); g.put(15, 6, 'c')
    g.outline()
    col = [(176, 34, 48), (150, 40, 110)][kind]
    return on_floor(render(g.art(), mats(B=M(col, 'flat', gloss=True), b=('B', 4), A=M((50, 44, 52), 'cyl', gloss=True),
                                         S=M(tuple(int(v * 0.7) for v in col), 'flat'), c=M((90, 90, 100), 'even'))))

# ---------------- 바닥 ----------------
def floors():
    out = {}
    def tile(fn):
        im = Image.new('RGBA', (16, 16)); p = im.load()
        for y in range(16):
            for x in range(16): p[x, y] = fn(x, y) + (255,)
        return im
    def lobby(x, y, v=0):
        d = abs((x + 4) % 8 - 4) + abs((y + 4) % 8 - 4)
        if d == 4: return (214, 170, 70)
        if d == 3: return (110, 20, 34)
        c = (150, 30, 44) if d > 1 else (176, 120, 60)
        if (x * 7 + y * 5 + v) % 11 == 0: c = mix(c, (0, 0, 0), 0.12)
        return c
    out[24] = tile(lambda x, y: lobby(x, y))
    out[25] = tile(lambda x, y: lobby(x, y, 3))
    def dark(x, y):
        c = (46, 44, 60)
        if (x * 3 + y * 7) % 13 == 0: c = (56, 54, 72)
        if (x * 5 + y * 3) % 17 == 0: c = (38, 36, 50)
        return c
    out[26] = tile(dark)
    def aisle(x, y):
        c = (60, 50, 62)
        if (x * 3 + y * 7) % 13 == 0: c = (70, 60, 74)
        if x in (0, 15): c = (40, 36, 48)
        if x in (1, 14) and y in (7, 8): c = (255, 214, 110)
        return c
    out[27] = tile(aisle)
    def mat(x, y):
        if x in (0, 15) or y in (0, 15): return (40, 30, 34)
        if x in (1, 14) or y in (1, 14): return (190, 40, 50)
        return (40, 36, 40) if (x + y) % 2 else (52, 46, 50)
    out[28] = tile(mat)
    def stage(x, y):
        c = (110, 72, 50)
        if y % 4 == 3: c = (84, 54, 38)
        if (x + (y // 4) * 5) % 8 == 7: c = (90, 60, 42)
        return c
    out[29] = tile(stage)
    return out

# ---------------- 직원·관객 (14x14) ----------------
STAFF = [
    # 매표원: 붉은 조끼와 나비넥타이, 단정한 검은 머리, 붉은 모자
    ("""
....kkkkkk....
...kRRRRRRk...
..kRRRYRRRRk..
.kkrrrrrrrrrk.
..kHsssssHk...
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kAAAbbAAAk..
.kVVVAbbAVVVk.
.ksVVVyyVVVsk.
..kVVVVVVVVk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(R=M((200, 40, 50), 'flat', gloss=True), r=M((150, 26, 36), 'even'), Y=M(GOLD, 'even'), H=M((40, 34, 40), 'flat'),
          A=M((248, 248, 250), 'flat'), b=M((30, 26, 34), 'even'), V=M((190, 36, 50), 'flat', gloss=True), y=M(GOLD, 'even'),
          P=M((36, 34, 44), 'flat'), O=M((30, 28, 34), 'even'))),
    # 매점 직원: 줄무늬 종이 모자, 붉은 앞치마
    ("""
...kWWWWWWk...
...kRWRWRWk...
..kWRWRWRWRk..
..kHHHHHHHHk..
..kHsssssHHk..
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kABBBBBBBBAk.
.ksBBByyBBBsk.
..kBBBBBBBBk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(W=M((250, 250, 248), 'flat'), R=M((220, 50, 60), 'even'), H=M((150, 90, 50), 'flat', gloss=True),
          A=M((250, 244, 230), 'flat'), B=M((206, 44, 56), 'flat', gloss=True), y=M(GOLD, 'even'),
          P=M((50, 50, 60), 'flat'), O=M((40, 32, 32), 'even'))),
    # 관객 1: 긴 검은 머리, 노란 니트
    ("""
....kkkkkk....
...kHHHHHHk...
..kHHHHHHHHk..
..kHHHHHHHHk..
..kHssssssHk..
.kHseesseesHk.
.kHssssssssHk.
.kHHkssmmskHk.
..kAAAAAAAAk..
.kAAAAAAAAAAk.
.ksAAAAAAAAsk.
..kAAAAAAAAk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((36, 30, 40), 'flat', gloss=True), A=M((240, 200, 80), 'flat', gloss=True),
          P=M((70, 90, 140), 'flat'), O=M((240, 240, 236), 'even'))),
    # 관객 2: 짧은 갈색 머리, 회색 후드티, 3D 안경
    ("""
.....kkkk.....
...kkHHHHkk...
..kHHHHHHHHk..
..kHHHHHHHHk..
..kHssssssHk..
..kRRRsBBBsk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kAAAAddAAAAk.
.ksAAAddAAAsk.
..kAAAAAAAAk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((120, 80, 50), 'flat', gloss=True), R=M((230, 60, 60), 'even'), B=M((70, 150, 240), 'even'),
          A=M((150, 150, 160), 'flat', gloss=True), d=M((110, 110, 120), 'even'),
          P=M((50, 54, 70), 'flat'), O=M((200, 60, 60), 'even'))),
    # 관객 3: 단발 금발, 초록 코트
    ("""
....kkkkkk....
...kHHHHHHk...
..kHHHHHHHHk..
..kHHssssHHk..
..kHssssssHk..
..kseesseesk..
..kHssssssHk..
...kssmmssk...
..kAAAAAAAAk..
.kAAAAnnAAAAk.
.ksAAAnnAAAsk.
..kAAAAAAAAk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(H=M((240, 206, 110), 'flat', gloss=True), A=M((60, 130, 90), 'flat', gloss=True), n=M((230, 220, 200), 'even'),
          P=M((40, 40, 50), 'flat'), O=M((90, 60, 40), 'even'))),
    # 관객 4: 야구 모자, 남색 점퍼
    ("""
....kkkkkk....
...kCCCCCCk...
..kCCCCCCCCk..
.kccccccccc...
..kHsssssHk...
..kseesseesk..
..kssssssssk..
...kssmmssk...
..kAAAAAAAAk..
.kAAAwAAwAAAk.
.ksAAAAAAAAsk.
..kAAAAAAAAk..
...kPPkkPPk...
...kOOk.kOOk..
""", dict(C=M((60, 70, 160), 'flat', gloss=True), c=M((40, 46, 110), 'even'), H=M((40, 34, 40), 'flat'),
          A=M((40, 50, 90), 'flat', gloss=True), w=M((250, 250, 250), 'even'),
          P=M((70, 70, 80), 'flat'), O=M((240, 240, 240), 'even'))),
]

# ---------------- 아이템 (16x16) ----------------
def item_popcorn():
    g = G()
    for y in range(6, 15):
        w = 4 + (y - 6) // 3
        x0 = 8 - (6 - (y - 6) // 3)
        x0 = 3 + (y - 6) // 3; x1 = 12 - (y - 6) // 3
        for x in range(x0, x1 + 1): g.put(x, y, 'R' if ((x - x0) // 2) % 2 == 0 else 'W')
    rnd = random.Random(3)
    for (x, y, r) in ((4, 5, 1.6), (7, 4, 2), (10, 4, 1.8), (12, 5, 1.4), (5, 3, 1.4), (9, 2, 1.6), (6, 2, 1.2), (11, 3, 1.2)):
        g.ell(x + 0.5, y + 0.5, r, r, 'y')
    for i in range(10):
        x, y = rnd.randrange(3, 13), rnd.randrange(1, 6)
        if g.get(x, y) == 'y': g.put(x, y, 'Y')
    g.outline()
    return render(g.art(), dict(R=M((220, 46, 56), 'cyl', gloss=True), W=M((250, 250, 246), 'cyl', gloss=True),
                                y=M((252, 236, 170), 'sphere', gloss=True), Y=M((236, 190, 90), 'even', edge=False)))

def item_nachos():
    g = G()
    g.rect(1, 9, 14, 13, 'T'); g.hl(2, 13, 14, 'T')
    for (x0, y0, f) in ((3, 4, 1), (7, 3, 0), (10, 5, 1), (5, 6, 0), (9, 7, 1)):
        for k in range(4):
            g.hl(x0 + (k if f else 0), x0 + 3 - (0 if f else k), y0 + k, 'N')
    g.ell(8, 7.5, 3, 1.4, 'C')
    g.outline()
    return render(g.art(), dict(T=M((40, 40, 46), 'flat', gloss=True), N=M((240, 196, 90), 'flat', gloss=True),
                                C=M((255, 214, 60), 'sphere', gloss=True)))

def item_hotdog():
    g = G()
    g.ell(8, 9, 7, 3.2, 'B'); g.ell(8, 7, 6.6, 2, 'S'); g.hl(2, 14, 7, 'S')
    for x in range(3, 14):
        g.put(x, 6 + (x % 2), 'm')
    g.outline()
    return render(g.art(), dict(B=M((226, 170, 90), 'hcyl', gloss=True), S=M((190, 70, 50), 'hcyl', gloss=True),
                                m=M((250, 210, 50), 'even', edge=False)))

def item_ticket():
    g = G()
    g.rect(1, 4, 14, 12, 'P'); g.rect(1, 4, 4, 12, 'R')
    for y in range(4, 13, 2): g.put(5, y, '.')
    g.put(0, 8, '.'); g.put(15, 8, '.')
    g.hl(7, 12, 6, 'D'); g.hl(7, 10, 8, 'D'); g.hl(7, 12, 10, 'd')
    g.put(2, 7, 'Y'); g.put(3, 8, 'Y'); g.put(2, 9, 'Y'); g.put(2, 8, 'Y')
    g.outline()
    return render(g.art(), dict(P=M((250, 244, 226), 'flat', gloss=True), R=M((210, 40, 54), 'flat', gloss=True),
                                D=M((80, 70, 80), 'even', edge=False), d=M((200, 60, 70), 'even', edge=False), Y=M(GOLD, 'even', edge=False)))

# ---------------- 바깥 영화 포스터 광고판 (도시 기물, 16x30) ----------------
def lightbox(kind):
    g = G(16, 30)
    g.rect(1, 0, 14, 21, 'F'); g.rect(2, 1, 13, 20, 'L')
    g.vl(3, 22, 28, 'f'); g.vl(12, 22, 28, 'f'); g.hl(1, 14, 29, 'D')
    p = poster(kind).crop((3, 1, 13, 15)).resize((10, 18), Image.NEAREST)
    g.outline()
    im = render(g.art(), mats(F=M((40, 40, 48), 'flat', gloss=True), L=M((255, 250, 230), 'even', lo=5, edge=False)))
    im.alpha_composite(p, (3, 2))
    return im

def build():
    props = {}
    for i, t in enumerate(marquee()): props[176 + i] = t
    for k in range(4): props[180 + k] = poster(k)
    props[184] = popcorn_counter(); props[185] = warmer_counter(); props[186] = soda_counter()
    props[187] = standee(0); props[188] = sofa(False); props[189] = sofa(True)
    props[190] = claw_machine(); props[191] = photo_booth(False); props[192] = photo_booth(True)
    tops, bots = screen_and_curtains()
    for i in range(8): props[193 + i] = tops[i]; props[201 + i] = bots[i]
    props[209] = speaker(); props[210] = seat(0); props[211] = seat(1)
    props[212] = ticket_counter(); props[213] = red_counter(); props[214] = standee(1); props[215] = standee(2)
    return props

STAFF_ROW0 = 11
ITEM_SLOTS = {'POPCORN': 8, 'NACHOS': 9, 'HOTDOG': 10, 'MOVIE_TICKET': 11}   # MOD_ARMOR + n

def install():
    ps = Image.open(ENV + 'modern_props.png').convert('RGBA')
    for i, im in build().items():
        box = ((i % 16) * 16, (i // 16) * 16)
        ps.paste(Image.new('RGBA', (16, 16)), box); ps.paste(im, box)
    ps.save(ENV + 'modern_props.png')
    fl = Image.open(ENV + 'modern_floors.png').convert('RGBA')
    for i, im in floors().items():
        fl.paste(im, ((i % 16) * 16, (i // 16) * 16))
    fl.save(ENV + 'modern_floors.png')
    cs = Image.open(SPR + 'clerks.png').convert('RGBA')
    rows = STAFF_ROW0 + len(STAFF)
    if cs.height < rows * 14:
        n = Image.new('RGBA', (28, rows * 14)); n.paste(cs, (0, 0)); cs = n
    for r, (art, ex) in enumerate(STAFF):
        y = (STAFF_ROW0 + r) * 14
        a = mkclerk(art, ex, True); b = mkclerk(art, ex, False)
        assert a.size == (14, 14), (r, a.size)
        cs.paste(Image.new('RGBA', (28, 14)), (0, y)); cs.paste(a, (0, y)); cs.paste(b, (14, y))
    cs.save(SPR + 'clerks.png')
    it = Image.open(SPR + 'items.png').convert('RGBA')
    fns = {'POPCORN': item_popcorn, 'NACHOS': item_nachos, 'HOTDOG': item_hotdog, 'MOVIE_TICKET': item_ticket}
    base = 36 * 16      # MOD_ARMOR = xy(1, 37)
    for k, n in ITEM_SLOTS.items():
        im = fns[k](); bb = im.getbbox(); im = im.crop(bb)
        i = base + n
        x, y = (i % 16) * 16, (i // 16) * 16
        it.paste(Image.new('RGBA', (16, 16)), (x, y))
        it.paste(im, (x, y))          # assignItemRect 는 칸 왼쪽 위 기준
        print(k, im.size)
    it.save(SPR + 'items.png')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        S = 5
        props = build()
        pv = Image.new('RGBA', (16 * 16 * S + 20, 6 * 16 * S + 20), (70, 66, 74, 255))
        for n, (i, im) in enumerate(sorted(props.items())):
            pv.alpha_composite(im.resize((16 * S, 16 * S), Image.NEAREST), (10 + (n % 16) * 16 * S, 10 + (n // 16) * 16 * S))
        fl = floors()
        for n, (i, im) in enumerate(sorted(fl.items())):
            pv.alpha_composite(im.resize((16 * S, 16 * S), Image.NEAREST), (10 + n * 16 * S, 10 + 3 * 16 * S))
        for r, (art, ex) in enumerate(STAFF):
            pv.alpha_composite(mkclerk(art, ex, False).resize((14 * S, 14 * S), Image.NEAREST), (10 + r * 16 * S, 10 + 4 * 16 * S))
        for n, fn in enumerate((item_popcorn, item_nachos, item_hotdog, item_ticket)):
            pv.alpha_composite(fn().resize((16 * S, 16 * S), Image.NEAREST), (10 + (8 + n) * 16 * S, 10 + 4 * 16 * S))
        for k in range(3):
            lb = lightbox(k)
            pv.alpha_composite(lb.resize((16 * S, 30 * S), Image.NEAREST), (10 + (12 + k) * 16 * S, 10 + 4 * 16 * S - 20))
        pv.save(sys.argv[2])
    else:
        install()
