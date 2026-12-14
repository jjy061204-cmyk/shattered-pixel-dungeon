# 와이번 (20x18, 오른쪽을 봄) 손도트
#  0~3 날갯짓 대기(위·가운데·아래·가운데)  4~5 물기  6~7 숨 들이마시기(목을 젖히고 입에 불빛)  8~10 쓰러짐
import sys, math
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/dragon')
from px2 import draw, render, sheet, preview, shade, scales

W, H = 20, 18

BODY = [
    "....................",   # 0
    "............o.......",   # 1  뿔 끝 (뒤로 휨)
    ".............oy.....",   # 2
    ".............swWWw..",   # 3  머리
    ".............wSRWWsW",   # 4  눈·긴 주둥이
    ".............swWWsss",   # 5
    "...........swW.yWy..",   # 6  금빛 아래턱
    "..........swW.......",   # 7  목
    ".........swW........",   # 8
    "...y.ywWsWWs........",   # 9  작은 몸
    "..swwwWsWWsWs.......",   # 10 꼬리 시작
    ".ss..syoyoyys.......",   # 11 배 금빛
    "yo.....sS.ss........",   # 12 꼬리 끝 가시 / 접은 다리
    "yy.....oY.oY........",   # 13
    "....................",   # 14
    "....................",   # 15
    "....................",   # 16
    "....................",   # 17
]

def head_variant(c, kind):
    """kind: 'bite' 입 벌림, 'inhale' 목을 젖히고 입에 불빛, 'idle'"""
    if kind == 'bite':
        for p in ((16, 5), (17, 5), (18, 5), (19, 5)): c[p] = 'K'
        c[(19, 5)] = 'f'
        for p in ((15, 6), (16, 6), (17, 6), (18, 6)): c[p] = 'y'
    if kind == 'inhale':
        # 머리를 한 칸 위·뒤로
        moved = {}
        for (x, y), ch in list(c.items()):
            if 12 <= x <= 19 and 1 <= y <= 6:
                moved[(x - 1, y - 1)] = ch; del c[(x, y)]
        c.update(moved)
        for (x, y) in ((16, 4), (17, 4), (18, 4)): c[(x, y)] = 'F'
        c[(18, 3)] = 'f'
        c[(12, 6)] = 'w'

def wing(c, pose):
    """어깨(10,9)에서 뻗는 박쥐 날개. pose: 위로 펼침 / 가운데 / 아래로 접음"""
    sx, sy = 9, 9
    if pose == 'up':
        tip, wrist = (1, 0), (6, 3)
        trail = [(1, 0), (0, 4), (2, 5), (2, 8), (4, 8), (6, 9)]
    elif pose == 'mid':
        tip, wrist = (0, 3), (5, 6)
        trail = [(0, 3), (0, 7), (2, 8), (2, 10), (4, 9), (6, 10)]
    else:  # down
        tip, wrist = (2, 16), (6, 11)
        trail = [(2, 16), (4, 15), (5, 13), (7, 15), (8, 12), (9, 11)]
    # 막 채우기: 손목·끝·뒷날 가장자리로 된 다각형
    poly = [(sx, sy), wrist, tip] + trail[1:] + [(sx - 1, sy + 1)]
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    def inside(px, py):
        n = len(poly); j = n - 1; ins = False
        for i in range(n):
            xi, yi = poly[i]; xj, yj = poly[j]
            if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi: ins = not ins
            j = i
        return ins
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            if inside(x + 0.5, y + 0.5) and (x, y) not in c:
                # 앞날에 가까울수록 밝게
                c[(x, y)] = 'M' if (abs(y - sy) + abs(x - sx)) < 6 else 'm'
    # 뒷날 물결: 가장자리 칸을 어둡게
    for (x, y) in list(c.items()):
        pass
    for i in range(len(trail) - 1):
        (x0, y0), (x1, y1) = trail[i], trail[i + 1]
        for t in range(6):
            x = round(x0 + (x1 - x0) * t / 5); y = round(y0 + (y1 - y0) * t / 5)
            if c.get((x, y)) in ('M', 'm'): c[(x, y)] = 'n'
    # 날개뼈: 어깨→손목 (흰 비늘), 손목→끝·손목→뒷날 마디 (금)
    def line(a, b, ch, over=True):
        (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for t in range(n + 1):
            p = (round(x0 + (x1 - x0) * t / n), round(y0 + (y1 - y0) * t / n))
            if over or p not in c: c[p] = ch
    line((sx, sy), wrist, 'w')
    line(wrist, tip, 'y')
    for k in (2, 3):
        if k < len(trail): line(wrist, trail[k], 'o')
    c[wrist] = 'W'
    c[(wrist[0] - 1, wrist[1] - 1)] = 'Y'   # 엄지 발톱

def frame(wpose, head='idle', fall=0):
    c = {}
    if wpose == 'down':
        draw(c, BODY); wing(c, wpose)      # 접은 날개는 몸 앞
    else:
        wing(c, wpose); draw(c, BODY)      # 펼친 날개는 몸 뒤
    head_variant(c, head)
    if fall:
        # 쓰러짐: 아래로 내려앉고 날개가 처짐
        c = {(x, y + fall): ch for (x, y), ch in c.items()}
    return render(shade(scales(c)), W, H)

def die_frame(k):
    """떨어져 누움: 날개를 접고 아래로, 머리는 점점 숙임"""
    c = {}
    draw(c, BODY); wing(c, 'down')
    out = {}
    for (x, y), ch in c.items():
        dy = 3 + k
        if x >= 12: dy += min(k, 2)          # 머리·목이 더 처짐
        out[(x, min(17, y + dy))] = ch
    if k == 2:
        out = {p: ch for p, ch in out.items() if ch not in 'R'}
    return render(shade(scales(out)), W, H)

def build():
    frames = [frame('up'), frame('mid'), frame('down'), frame('mid'),
              frame('mid', 'bite'), frame('up', 'bite'),
              frame('up', 'inhale'), frame('mid', 'inhale'),
              die_frame(0), die_frame(1), die_frame(2)]
    return sheet(frames, W, H)

if __name__ == '__main__':
    s = build()
    s.save('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/dn_wyvern.png')
    preview([s], sys.argv[1] if len(sys.argv) > 1 else '/tmp/wy.png', 7)
