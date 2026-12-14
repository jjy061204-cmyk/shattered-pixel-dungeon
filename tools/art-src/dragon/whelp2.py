# 새끼 비룡 (15x14, 리퍼 악마와 같은 칸 배치 17장) — 네 발로 걷는 작은 비룡, 접은 금빛 날개
#  0~2 대기  3~8 달리기  9 웅크림(도약 준비)  10 물기  11 할퀴기  12 도약  13~16 쓰러짐
# (예전) 용골 망령 22x18 한 칸판 — 12-15부터 bone2.py를 씀
#  0~1 대기  2~5 걷기  6~8 물기  9~12 무너짐
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/dragon')
from px2 import draw, render, sheet, preview, shade, scales

W, H = 15, 14
BASE = [
    "..........oo...",   # 0  금빛 뿔 두 개 (뒤로)
    "...........oy..",   # 1
    "..........wWWw.",   # 2  머리
    ".........wSRWWs",   # 3  눈, 긴 주둥이
    ".........swwsss",   # 4  턱
    "........sWw....",   # 5  목
    "...n.y.sWy.....",   # 6  접은 날개 끝 / 등 가시
    "..nMMyWWWs.....",   # 7  접은 금빛 날개
    "yssmMMWWWWs....",   # 8  긴 꼬리, 끝은 금빛 가시
    ".ossmWWWWWWs...",   # 9
    "....ssyoyoss...",   # 10 금빛 배
]
LEGS = [
    "...sS...sS.....",   # 11
    "...s....s......",   # 12
    "...oY...oY.....",   # 13
]

def base(legs=LEGS):
    c = draw({}, BASE); draw(c, legs, 0, 11); return c

def mv(c, dx, dy, cond):
    out = {}
    for (x, y), ch in c.items():
        if cond(x, y, ch): out[(x + dx, y + dy)] = ch
    for (x, y), ch in c.items():
        if not cond(x, y, ch) and (x, y) not in out: out[(x, y)] = ch
    return out

HEAD = lambda x, y, ch: x >= 9 and y <= 6

def whelp_frames():
    fr = []
    fr.append(base())
    fr.append(mv(base(), 0, 1, HEAD))                               # 고개 끄덕
    c = base(); c.pop((0, 8)); c.pop((1, 9)); c[(0, 7)] = 'y'; c[(1, 8)] = 'o'; fr.append(c)   # 꼬리 까딱
    runs = [
        ["..sS....sS.....", ".s.......s.....", ".oo......oo...."],
        ["...sS..sS......", "...s...s.......", "..oo..oo......."],
        ["....sS..sS.....", "....s....s.....", "...oo....oo...."],
        ["...sS...sS.....", "..s......s.....", ".oo.......oo..."],
        ["..sS...sS......", "..s....s.......", ".oo...oo......."],
        ["...sS....sS....", "....s.....s....", "...oo.....oo..."],
    ]
    for i, lg in enumerate(runs):
        c = base(lg)
        if i % 2: c = mv(c, 0, -1, lambda x, y, ch: y <= 10)
        fr.append(c)
    # 9 웅크림: 몸을 낮추고 날개를 들어 올림
    c = mv(base(), 0, 1, lambda x, y, ch: y <= 10)
    for p in ((2, 5), (3, 5), (2, 4)): c[p] = 'n'
    for p in ((3, 6), (4, 6), (3, 4)): c[p] = 'M'
    fr.append(c)
    # 10 물기: 머리가 앞으로, 입을 벌림
    c = mv(base(), 1, 0, HEAD)
    for p in ((12, 4), (13, 4), (14, 4)): c[p] = 'K'
    c[(14, 5)] = 'y'; c[(13, 5)] = 'y'; c[(12, 5)] = 'y'
    fr.append(c)
    # 11 할퀴기: 앞다리를 들어 올림
    c = base(["...sS..........", "...s.....sS....", "...oo.....yoo.."])
    c[(10, 10)] = 's'; c[(11, 11)] = 's'
    fr.append(c)
    # 12 도약: 몸을 쭉 뻗고 날개를 펼침
    c = {}
    draw(c, [
        "..n........oo..",
        "..Mn........oy.",
        "..MMn......wWWw",
        "..MMMn....wWRWW",
        "...MMMmy.swwsss",
        "....mMMWWWw....",
        "yssswWWWWWWs...",
        ".o..sWWWWWWs...",
        "....ssyyyyss...",
        ".sS.......sS...",
        "oo.........oo..",
    ], 0, 1)
    fr.append(c)
    # 13~16 쓰러짐: 옆으로 쓰러져 날개가 늘어짐
    for k in range(4):
        c = {}
        for (x, y), ch in base().items():
            ny = min(13, y + 2 + k)
            if k >= 2 and x >= 9: ny = min(13, ny + 1)
            if k == 3 and ch == 'R': ch = 'S'
            c[(x, ny)] = ch
        fr.append(c)
    return [render(shade(scales(f)), W, H) for f in fr]

# ───── 용골 망령 ─────
BW, BH = 22, 18
BONE = [
    "..b..b................",   # 0  찢어진 날개뼈 끝
    ".b..b..b.........GG...",   # 1  / 검게 탄 뿔
    ".bg.bg.b.........bBG..",   # 2  날개막 조각(회색)
    "..bgbgb.........bBBBb.",   # 3  두개골
    "...bbbb........bBTGBBB",   # 4  넋불 눈, 주둥이
    "....bbb........bGBBbGb",   # 5  이빨
    ".....bb.......bB.bBGB.",   # 6  아래턱
    "......bb.....bB.......",   # 7  목뼈
    "......bBBbbbbB........",   # 8  등뼈
    "..bb.bBGBGBGBb........",   # 9  갈비뼈
    ".b..bBGBGBGBGb........",   # 10
    "b....bBGBGBGBb........",   # 11 꼬리뼈
    "......bbBbbBb.........",   # 12 골반
    "......bB..bB..........",   # 13 다리뼈
    ".....bB...bB..........",   # 14
    ".....b....b...........",   # 15
    "....bbb..bbb..........",   # 16 발뼈
    "......................",   # 17
]

def bone_frames():
    fr = []
    b0 = lambda: draw({}, BONE)
    fr.append(b0())
    c = mv(b0(), 0, 1, lambda x, y, ch: x >= 13 and y <= 7)       # 두개골 덜컥
    c[(17, 4)] = 't'; fr.append(c)
    walk = [
        ["......bB..bB..........", ".....bB....bB.........", "....bb......bb........", "...bbb.....bbb........"],
        ["......bB..bB..........", "......bB..bB..........", "......b...b...........", ".....bbb.bbb.........."],
        ["......bB..bB..........", ".......bB.bB..........", "........b.b...........", ".......bbbbbb........."],
        ["......bB..bB..........", ".....bB...bB..........", "....b.....b...........", "...bbb...bbb.........."],
    ]
    for i, lg in enumerate(walk):
        c = b0()
        for y in range(13, 18):
            for x in range(BW): c.pop((x, y), None)
        draw(c, lg, 0, 13)
        if i % 2: c = mv(c, 0, -1, lambda x, y, ch: y <= 12)
        fr.append(c)
    # 물기: 두개골이 앞으로 튀어나가며 턱을 벌림
    for k in range(3):
        d = [0, 1, 0][k]
        c = mv(b0(), d, 0, lambda x, y, ch: x >= 13 and y <= 7)
        if k == 1:
            for p in ((19, 6), (20, 6), (21, 6)): c[p] = 'K'
            c[(20, 7)] = 'b'; c[(21, 7)] = 'b'
            c[(18, 4)] = 'T'
        fr.append(c)
    # 무너짐: 뼈가 아래로 흩어져 무더기
    import random
    rnd = random.Random(4)
    for k in range(4):
        c = {}
        for (x, y), ch in b0().items():
            if ch in 'Tt' and k >= 2: ch = 'g'
            drop = min(17 - y, (k + 1) * 3 + rnd.randrange(0, 2 + k))
            nx = x + (rnd.choice((-1, 0, 1)) if k >= 2 else 0)
            if 0 <= nx < BW: c[(nx, y + max(0, drop))] = ch
        fr.append(c)
    return [render(f, BW, BH) for f in fr]

if __name__ == '__main__':
    A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
    w = sheet(whelp_frames(), W, H)
    # WhelpSprite는 리퍼 악마 그림의 칸 좌표(256x16 기준)를 그대로 쓰므로 그림 크기를 똑같이 맞춤
    from PIL import Image
    pad = Image.new('RGBA', (256, 16), (0, 0, 0, 0)); pad.alpha_composite(w, (0, 0)); pad.save(A + 'dn_whelp.png')
    # 용골 망령은 12-15부터 bone2.py (두 칸 몹)
    preview([w], sys.argv[1] if len(sys.argv) > 1 else '/tmp/wb.png', 6)
