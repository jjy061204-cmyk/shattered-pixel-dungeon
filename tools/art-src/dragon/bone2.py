# 용골 망령 (두 칸 몹) — 머리 칸과 꼬리 칸을 따로 그림, 각각 24x20 (칸 16px보다 양옆 4px씩 넘침)
#  두 그림을 나란히 놓으면 등뼈(y=10)가 이어짐. 오른쪽을 봄. 눈과 갈비뼈 속 넋불은 붉은빛.
#  머리: 0~1 대기  2~5 걷기  6~8 물기  9~12 무너짐
#  꼬리: 0~1 대기  2~5 걷기  6~8 꼬리 후려치기  9~12 무너짐
import sys, random
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/dragon')
from px2 import draw, render, sheet, preview, line, shade

W, H = 24, 20
SPINE = 10

SKULL = [
    ".GG........",   # 0  검게 탄 뿔 끝 (뒤로 휨)
    "..gGG......",   # 1
    "...bBBBB...",   # 2  정수리
    "..bBBpBBBb.",   # 3
    ".bBGGBBBBBb",   # 4  눈구멍 위
    ".bGRHGBBBBB",   # 5  붉은 눈
    ".bBGGBpBbgB",   # 6  눈구멍 아래, 콧구멍
    "..bBBBGBGBG",   # 7  윗니 줄
    "...g.B.B.B.",   # 8  이빨
    "...bbbbbbb.",   # 9  아래턱
]
JAW_OPEN = [
    "...g.B.B.B.",
    "...........",
    "...bB......",
    "....bbbbbbb",
]

def membrane(c, a, b, d, seed, holes=5):
    """뼈 a에서 b·d로 뻗은 손가락 사이에 찢어진 날개막"""
    rnd = random.Random(seed)
    xs = [a[0], b[0], d[0]]; ys = [a[1], b[1], d[1]]
    def sign(p, q, r): return (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1])
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            pt = (x + .5, y + .5)
            s1, s2, s3 = sign(pt, a, b), sign(pt, b, d), sign(pt, d, a)
            if (s1 < 0 or s2 < 0 or s3 < 0) and (s1 > 0 or s2 > 0 or s3 > 0): continue
            if (x, y) in c: continue
            # 바깥 가장자리일수록 많이 찢어짐
            far = (abs(x - a[0]) + abs(y - a[1])) / (abs(b[0] - a[0]) + abs(b[1] - a[1]) + 1)
            if rnd.random() < 0.08 + 0.45 * max(0, far - 0.55): continue
            if rnd.randrange(holes) == 0 and far > 0.3: continue
            c[(x, y)] = 'Q' if rnd.random() < 0.35 else 'P'

def spine(c, x0, x1, y=SPINE, phase=0):
    for x in range(x0, x1 + 1):
        k = (x + phase) % 3
        c[(x, y)] = 'g' if k == 2 else ('B' if k == 0 else 'p')
        if k == 0:
            c[(x, y - 1)] = 'b'
            if (x + phase) % 6 == 0: c[(x, y - 2)] = 'p'

def ribs(c, x0, x1, y=SPINE + 1, depth=3, glow=True):
    for x in range(x0, x1 + 1):
        if (x - x0) % 2 == 0:
            for d in range(depth): c[(x, y + d)] = 'B' if d < depth - 1 else 'b'
            c[(x + 1, y + depth)] = 'b'
        else:
            c[(x, y)] = 'G'
            if depth > 2: c[(x, y + 1)] = 'G'
    if glow:
        mid = (x0 + x1) // 2 | 1
        if (mid, y + 1) in c: c[(mid, y + 1)] = 'h'

def leg(c, hip, knee, ankle, toe_dir, ch_hi='B', ch_lo='b', far=False):
    a, b = (ch_lo, 'g') if far else (ch_hi, ch_lo)
    line(c, (hip[0] + 1, hip[1]), (knee[0] + 1, knee[1]), 'g' if far else 'p')
    line(c, hip, knee, a)
    line(c, knee, ankle, b)
    c[knee] = 'g' if far else 'p'
    ax, ay = ankle
    foot = 'g' if far else 'b'
    for i in range(3): c[(ax + toe_dir * i, H - 1)] = foot
    if ay < H - 1: line(c, ankle, (ax, H - 1), foot)
    if not far: c[(ax + toe_dir * 3, H - 1)] = 'p'   # 발톱 끝

def wing(c, shoulder, wrist, tips, seed):
    line(c, shoulder, wrist, 'B')
    for i in range(len(tips) - 1): membrane(c, wrist, tips[i], tips[i + 1], seed + i)
    membrane(c, wrist, tips[-1], (shoulder[0] - 2, shoulder[1]), seed + 9)
    for t in tips:
        line(c, wrist, t, 'b'); c[t] = 'p'
    c[wrist] = 'B'; c[(wrist[0] + 1, wrist[1] - 1)] = 'p'   # 날개 엄지 발톱

# 찢어진 날개: B 팔뼈, b 손가락뼈, P/Q 날개막 (가장자리는 물결 모양으로 뜯김)
WING = [
    "bbb.......",   # 0  첫째 손가락 끝
    "pPPbbbp...",   # 1  손목 발톱(p)
    ".PQPPPB...",   # 2  손목
    ".PPPbbB...",   # 3
    "pPbbQPPB..",   # 4  둘째 손가락
    "bb.QPPQB..",   # 5
    "..bPPQPB..",   # 6
    "..PbPQPB..",   # 7
    "...bQPPPB.",   # 8  셋째 손가락
    "..b.P..PB.",   # 9  어깨
]
WING_UP = [
    "b.........",
    "bbbbp.....",
    "PPQPbBp...",
    ".PPQPPB...",
    "pbbbbPB...",
    "bQPPQPPB..",
    "..PbbPPB..",
    "...PbQPB..",
    "...bPQPPB.",
    "..b.P..PB.",
]

# ───── 머리 칸 ─────
def head(bob=0, legs=0, wingup=0, skull_dx=0, jaw=False, eye='H', glow='h'):
    c = {}
    # 먼 쪽 앞다리 (어둡게)
    fl = [((7, 11), (8, 14), (7, 17)), ((7, 11), (9, 14), (9, 17)), ((7, 11), (8, 14), (7, 17)), ((7, 11), (7, 14), (5, 17))][legs]
    leg(c, *fl, 1, far=True)
    # 날개 (몸 뒤) — 손도트 격자, 어깨 (8,9)
    draw(c, WING_UP if wingup else WING, 0, bob)
    # 등뼈·갈비뼈
    spine(c, 0, 9, SPINE + bob)
    ribs(c, 1, 8, SPINE + 1 + bob, 3)
    # 어깨뼈
    for p in ((8, 10), (9, 10), (10, 10), (9, 11), (10, 11)): c[(p[0], p[1] + bob)] = 'p'
    c[(10, 10 + bob)] = 'B'
    # 가까운 앞다리
    nl = [((10, 11), (12, 14), (11, 17)), ((10, 11), (11, 14), (13, 17)), ((10, 11), (12, 14), (11, 17)), ((10, 11), (10, 14), (9, 17))][legs]
    leg(c, (nl[0][0], nl[0][1] + bob), nl[1], nl[2], 1)
    # 목뼈 (마디마다 어두운 틈)
    pts = line(c, (10, 9 + bob), (14, 6 + bob + (1 if skull_dx < 0 else 0)), 'B')
    pts2 = line(c, (10, 10 + bob), (15, 7 + bob), 'b', over=False)
    for i, p in enumerate(pts):
        if i % 2 == 1: c[(p[0], p[1] - 1)] = 'g'
    # 두개골
    sx, sy = 13 + skull_dx, bob
    rows = SKULL if not jaw else SKULL[:8] + JAW_OPEN
    draw(c, rows, sx, sy)
    c[(sx + 3, sy + 5)] = 'R'; c[(sx + 4, sy + 5)] = eye
    # 갈비뼈 속 넋불
    for (x, y), ch in list(c.items()):
        if ch == 'h': c[(x, y)] = glow
    return c

def head_frames():
    fr = []
    fr.append(head())
    fr.append(head(bob=1, eye='R', glow='q'))
    for i in range(4):
        fr.append(head(bob=i % 2, legs=i, wingup=i % 2))
    fr.append(head(skull_dx=-1, wingup=1))                    # 물기 준비: 고개를 당김
    fr.append(head(skull_dx=1, jaw=True, glow='R'))            # 덥석
    fr.append(head(skull_dx=0, jaw=True))
    fr += collapse(head(), 11)
    return [render(shade(f, keep='GRHhgPQ'), W, H) for f in fr]

# ───── 꼬리 칸 ─────
def tail_curve(c, pts, thick=2):
    """꼬리뼈: 위는 밝은 마디, 아래는 그늘과 마디 틈, 등에는 작은 가시, 끝은 뼈 칼날"""
    seg = []
    for i in range(len(pts) - 1): seg += line(c, pts[i], pts[i + 1], 'B')[:-1]
    seg.append(pts[-1])
    n = len(seg)
    for i, (x, y) in enumerate(seg):
        c[(x, y)] = 'B' if i % 2 == 0 else 'p'
        if thick > 1 and i < n * 4 // 5 and (x, y + 1) not in seg:
            c[(x, y + 1)] = 'g' if i % 3 == 2 else 'b'
        if i % 2 == 1 and i < n - 2 and (x, y - 1) not in c and (x, y - 1) not in seg:
            c[(x, y - 1)] = 'b'
    return seg

def blade(c, tip, prev):
    dx = 1 if tip[0] > prev[0] else (-1 if tip[0] < prev[0] else 0)
    dy = 1 if tip[1] > prev[1] else (-1 if tip[1] < prev[1] else 0)
    x, y = tip
    c[(x + dx, y + dy)] = 'B'
    c[(x + dy, y - dx)] = 'p'; c[(x - dy, y + dx)] = 'b'
    c[(x + dy + dx, y - dx + dy)] = 'B'

def tail(bob=0, legs=0, curve=None, glow='h'):
    c = {}
    # 먼 쪽 뒷다리
    fl = [((11, 11), (13, 14), (10, 17)), ((11, 11), (12, 14), (12, 17)), ((11, 11), (13, 14), (10, 17)), ((11, 11), (14, 14), (8, 17))][legs]
    leg(c, (fl[0][0], fl[0][1] + bob), fl[1], fl[2], 1, far=True)
    # 꼬리
    if curve is None: curve = [(9, 10), (6, 11), (3, 12), (1, 11)]
    curve = [(x, y + bob) for x, y in curve]
    seg = tail_curve(c, curve)
    blade(c, curve[-1], curve[-2])
    # 등뼈 (머리 칸 쪽으로 이어짐)
    spine(c, 10, 23, SPINE + bob, phase=1)
    ribs(c, 17, 22, SPINE + 1 + bob, 2, glow=False)
    # 골반
    draw(c, ["..pBBb.", ".bBBpBb", "bBGGBBp", ".bBGBb.", "..bBb..", "...b..."], 9, 8 + bob)
    # 가까운 뒷다리 (허벅지 굵게)
    nl = [((13, 11), (15, 14), (12, 17)), ((13, 11), (14, 14), (14, 17)), ((13, 11), (15, 14), (12, 17)), ((13, 11), (16, 14), (10, 17))][legs]
    hip = (nl[0][0], nl[0][1] + bob)
    line(c, (hip[0] - 1, hip[1]), (nl[1][0] - 1, nl[1][1]), 'p')
    leg(c, hip, nl[1], nl[2], 1)
    return c

def tail_frames():
    fr = []
    fr.append(tail())
    fr.append(tail(bob=0, curve=[(9, 10), (6, 10), (3, 10), (1, 8)]))
    for i in range(4):
        sway = [(9, 10), (6, 11), (3, 12), (1, 11 - (i % 2) * 2)]
        fr.append(tail(bob=i % 2, legs=i, curve=sway))
    # 꼬리 후려치기: 꼬리 쪽(그림 왼쪽)의 적을 침 — 자바에서 공격할 때 그림을 반대로 돌림
    fr.append(tail(curve=[(9, 10), (8, 6), (6, 3), (4, 1)]))                      # 꼬리를 높이 치켜듦
    c = tail(curve=[(9, 10), (6, 12), (3, 13), (1, 14)])                         # 낮게 휘둘러 후려침
    for p in ((2, 10), (4, 9), (1, 12), (6, 8)): c.setdefault(p, 'b')            # 휘두른 자국
    fr.append(c)
    fr.append(tail(curve=[(9, 10), (6, 10), (3, 10), (1, 9)]))
    fr += collapse(tail(), 23)
    return [render(shade(f, keep='GRHhgPQ'), W, H) for f in fr]

def dump(c):
    for y in range(H): print(''.join(c.get((x, y), '.') for x in range(W)))

def collapse(base, seed):
    rnd = random.Random(seed)
    out = []
    for k in range(4):
        c = {}
        for (x, y), ch in sorted(base.items(), key=lambda t: -t[0][1]):
            if ch in 'RHh' and k >= 1: ch = 'q' if k == 1 else 'g'
            if ch in 'PQ' and k >= 2: continue                 # 날개막은 바스러져 사라짐
            drop = min(H - 1 - y, (k + 1) * 3 + rnd.randrange(0, 2 + k))
            nx = x + (rnd.choice((-1, 0, 1)) if k >= 2 else 0)
            ny = y + max(0, drop)
            if k == 3 and ny < H - 4: ny = H - 4 + rnd.randrange(3)
            if 0 <= nx < W and (nx, ny) not in c: c[(nx, ny)] = ch
        out.append(c)
    return out

if __name__ == '__main__':
    A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
    h = sheet(head_frames(), W, H); h.save(A + 'dn_bone_dragon.png')
    t = sheet(tail_frames(), W, H); t.save(A + 'dn_bone_tail.png')
    # 나란히 놓았을 때 이어지는지 (꼬리 칸 + 머리 칸, 16px 간격)
    from PIL import Image
    pair = Image.new('RGBA', (W + 16 + 8, H), (0, 0, 0, 0))
    pair.alpha_composite(t.crop((0, 0, W, H)), (0, 0)); pair.alpha_composite(h.crop((0, 0, W, H)), (16, 0))
    pair2 = Image.new('RGBA', (W + 16 + 8, H), (0, 0, 0, 0))
    pair2.alpha_composite(t.crop((W * 7, 0, W * 8, H)), (0, 0)); pair2.alpha_composite(h.crop((W * 7, 0, W * 8, H)), (16, 0))
    preview([h, t, pair, pair2], sys.argv[1] if len(sys.argv) > 1 else '/tmp/bone.png', 5)
