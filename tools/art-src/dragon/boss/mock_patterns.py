# 고룡 패턴 확인 그림: 패턴마다 예고 칸(주홍)과 전용 이펙트(가운데 프레임)를 보스 방 위에 겹침
#  python3 mock_patterns.py 출력.png
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
subprocess.run([sys.executable, os.path.join(HERE, 'mock_boss.py'), '/tmp/_room.png', 'empty'], check=True, capture_output=True)
room = Image.open('/tmp/_room.png').convert('RGBA')
sheet = Image.open(A + 'sprites/dragon_boss.png').convert('RGBA')
fx = Image.open(A + 'effects/dragon_fx.png').convert('RGBA')
hero = Image.open(A + 'sprites/warrior.png').convert('RGBA').crop((0, 0, 12, 15))
FW, FH, AX, BY = 232, 208, 145, 193   # 게임 안에서는 2/3배
SC = 2 / 3
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 13)
CX, CY = 15, 14

def dragon(im, frame, facing=1):
    r, c = divmod(frame, 8)
    f = sheet.crop((c * FW, r * FH, (c + 1) * FW, (r + 1) * FH)).resize((round(FW * SC), round(FH * SC)), Image.LANCZOS)
    ax = AX
    if facing < 0: f = f.transpose(Image.FLIP_LEFT_RIGHT); ax = FW - AX
    im.alpha_composite(f, (int((CX + 0.5) * 16 - ax * SC), int((CY + 3) * 16 - 3 - BY * SC)))

def warn(im, cells):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for (x, y) in cells:
        d.rectangle([x * 16 + 1, y * 16 + 1, x * 16 + 14, y * 16 + 14], fill=(255, 90, 30, 80), outline=(255, 90, 30, 220))
    im.alpha_composite(ov)

def effect(im, row, cells, flipx=False, flipy=False, frame=2):
    f = fx.crop((frame * 32, row * 32, frame * 32 + 32, row * 32 + 32)).resize((16, 16), Image.LANCZOS)
    if flipx: f = f.transpose(Image.FLIP_LEFT_RIGHT)
    if flipy: f = f.transpose(Image.FLIP_TOP_BOTTOM)
    for (x, y) in cells: im.alpha_composite(f, (x * 16, y * 16))

def put_hero(im, x, y): im.alpha_composite(hero, (x * 16 + 2, y * 16 + 1))

def arrow(im, a, b, col=(120, 220, 255, 255)):
    d = ImageDraw.Draw(im)
    d.line([(a[0] * 16 + 8, a[1] * 16 + 8), (b[0] * 16 + 8, b[1] * 16 + 8)], fill=col, width=2)
    d.ellipse([b[0] * 16 + 5, b[1] * 16 + 5, b[0] * 16 + 11, b[1] * 16 + 11], fill=col)

def rel(fx, dy): return (CX + fx, CY + dy)

P = []
def panel(title, frame, cells, row, hero_at, flipy=False, move=None, extra=None):
    im = room.copy()
    if extra: extra(im)
    warn(im, cells)
    dragon(im, frame)
    effect(im, row, cells, flipy=flipy)
    put_hero(im, *hero_at)
    if move: arrow(im, hero_at, move)
    crop = im.crop(((CX - 9) * 16, (CY - 8) * 16, (CX + 10) * 16, (CY + 7) * 16)).resize((19 * 16 * 2, 15 * 16 * 2), Image.NEAREST)
    d = ImageDraw.Draw(crop)
    d.text((6, 4), title, fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
    P.append(crop)

# 앞: 물기 (영웅 칸 ±1)
panel('앞 · 물기 (1턴) → 한 칸 물러나면 피함', 17, [rel(3, d) for d in (-1, 0, 1)], 0, rel(3, 0), move=rel(4, 0))
# 앞: 불꽃 혀 (영웅 줄로 곧게 6칸, 지나간 자리는 잠시 탐)
panel('앞 · 불꽃 혀 (1턴) → 옆 줄로 비키면 피함', 55, [rel(f, 1) for f in range(3, 9)], 5, rel(3, 1), move=rel(3, 2))
# 옆 앞: 할퀴기 (아래 줄 5칸)
panel('옆 앞 · 할퀴기 (1턴) → 한 칸 아래로', 22, [rel(f, 3) for f in range(-1, 4)], 1, rel(1, 3), move=rel(1, 4))
# 옆 뒤: 날개 치기 (2줄 x 3칸, 2칸 밀침)
panel('옆 뒤 · 날개 치기 (1턴) → 옆으로 비킴 (맞으면 2칸 밀림)', 26, [rel(f, d) for f in (-3, -2, -1) for d in (3, 4)], 2, rel(-1, 3), flipy=True, move=rel(0, 4))
# 뒤: 꼬리 (세로 7칸)
panel('뒤 · 꼬리 휘두르기 (1턴) → 한 칸 뒤로', 30, [rel(-3, d) for d in range(-3, 4)], 3, rel(-3, 0), move=rel(-4, 0))
# 멀리 앞: 앞발 내려찍기 (2턴, 짓밟는 두 줄 + 충격파 한 줄)
panel('앞 멀리 · 앞발 내려찍기 (2턴) → 두 칸 비키면 피함', 53, [rel(f, d) for f in (3, 4, 5) for d in range(-2, 3)], 4, rel(4, 0), move=rel(6, 0))
# 멀리: 불씨탄 (십자)
hx, hy = CX - 7, CY + 5
cross = [(hx, hy)] + [(hx + dx * k, hy + dy * k) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) for k in (1, 2)]
panel('멀리 · 불씨탄 (1턴) → 대각선으로 비킴', 17, cross, 5, (hx, hy), move=(hx + 1, hy + 1))

W = P[0].width; H = P[0].height
cols = 2; rows = (len(P) + 1) // 2
out = Image.new('RGBA', (W * cols + 10, H * rows + 10 * (rows - 1)), (20, 18, 22, 255))
for i, p in enumerate(P):
    out.alpha_composite(p, ((i % cols) * (W + 10), (i // cols) * (H + 10)))
out.save(sys.argv[1])
print('saved', sys.argv[1])
