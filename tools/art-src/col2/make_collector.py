# 유물수집가 도트: 도적의 동작 프레임을 뼈대로, 머리·고글·목걸이·전용 외투를 새로 그림
from PIL import Image
import colorsys
SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/rogue.png'
FW, FH, NF = 12, 15, 21

HAIR = {(98, 55, 9): (58, 54, 82), (133, 73, 12): (92, 90, 124), (171, 94, 16): (138, 140, 172),
        (184, 136, 55): (176, 180, 206), (209, 155, 63): (220, 224, 240)}
SKIN = {(220, 180, 151), (255, 218, 191), (184, 151, 120), (255, 186, 143)}
STRAP = (74, 46, 28)
RIM = (214, 168, 70)
LENS = (120, 226, 232)
LENS2 = (70, 170, 196)
GEM = (255, 196, 70)
CHAIN = (190, 140, 50)

# 전용 외투: 짙은 남색 코트 + 금빛 테두리, 호박색 목도리
COAT = [(16, 18, 40), (28, 32, 66), (42, 50, 98), (62, 74, 134), (92, 108, 170)]
SCARF = [(120, 62, 14), (176, 102, 24), (226, 152, 46), (250, 204, 104)]
TRIM = (222, 180, 84)
MASK = {(52, 0, 20): 0, (126, 0, 42): 1, (153, 8, 92): 2, (115, 11, 72): 1, (179, 0, 104): 3}
COATMAP = {(28, 28, 28): (14, 16, 34), (42, 42, 42): (22, 26, 56), (60, 60, 60): (32, 38, 80), (85, 85, 85): (44, 54, 104),
           (104, 104, 104): (62, 76, 140), (124, 124, 124): (84, 102, 170), (214, 214, 214): (232, 190, 92)}
BOOTS = {(28, 28, 28): (26, 16, 10), (42, 42, 42): (44, 28, 16), (60, 60, 60): (58, 38, 22), (85, 85, 85): (74, 48, 28),
         (104, 104, 104): (98, 66, 40), (124, 124, 124): (120, 84, 52), (214, 214, 214): (200, 160, 80)}
GREY = set(COATMAP)
LEATHER = [(30, 18, 12), (56, 36, 22), (84, 56, 34), (116, 80, 50)]

def lum(p): return 0.3*p[0] + 0.59*p[1] + 0.11*p[2]
def ramp(stops, t):
    t = max(0.0, min(0.999, t)); return stops[int(t*len(stops))]

def frame_px(sheet, row, f):
    return {(x, y): sheet.getpixel((f*FW+x, row*FH+y)) for y in range(FH) for x in range(FW)}

def head_info(px):
    """앞머리(피부 바로 위의 머리카락) 줄과 머리 뒤쪽 끝 찾기"""
    fr = [(x, y) for (x, y), p in px.items() if p[3] and p[:3] in HAIR and y+1 < FH
          and px[(x, y+1)][3] and px[(x, y+1)][:3] in SKIN]
    if not fr: return None
    fy = max(set(y for _, y in fr), key=lambda yy: sum(1 for _, y in fr if y == yy))
    xs = sorted(x for x, y in fr if y == fy)
    hair = [(x, y) for (x, y), p in px.items() if p[3] and p[:3] in HAIR]
    bx = min(x for x, y in hair)
    return fy, xs, bx

def paint(sheet, row, f, base_row0):
    px = frame_px(sheet, row, f)
    info = head_info(px)
    out = dict(px)
    # 은빛 머리
    for k, p in px.items():
        if p[3] and p[:3] in HAIR: out[k] = HAIR[p[:3]] + (255,)
    dying = 8 <= f <= 12
    if info and not dying:
        fy, xs, bx = info
        front = max(xs)
        # 머리 뒤로 묶은 짧은 꽁지
        for y in (fy+1, fy+2):
            if (bx, y) in px and px[(bx, y)][3] and px[(bx, y)][:3] in HAIR and (bx-1, y) in px and px[(bx-1, y)][3] == 0:
                out[(bx-1, y)] = (HAIR[(98, 55, 9)] if y == fy+2 else HAIR[(133, 73, 12)]) + (255,)
        # 이마 위로 올려 쓴 고글: 앞쪽부터 렌즈-테-렌즈-테, 나머지는 가죽끈
        hair_row = sorted(x for (x, y), p in px.items() if y == fy and p[3] and p[:3] in HAIR)
        for x in hair_row:
            d = front - x
            c = {0: LENS, 1: RIM, 2: LENS2, 3: RIM}.get(d, STRAP)
            out[(x, fy)] = c + (255,)
        # 호박 목걸이
        gx, gy = front - 3, fy + 6
        if (gx, gy) in out and out[(gx, gy)][3]:
            out[(gx, gy)] = GEM + (255,)
            if (gx-1, gy-1) in out and out[(gx-1, gy-1)][3]: out[(gx-1, gy-1)] = CHAIN + (255,)
    if row == 6:
        # 도적 전용 갑옷의 색을 하나하나 바꿔 그림 (원래 음영을 그대로 살림)
        b0 = frame_px(sheet, 0, f)
        ys = [y for (x, y), p in px.items() if p[3]]
        bottom = max(ys) if ys else 14
        for (x, y), p in px.items():
            if not p[3]: continue
            c = p[:3]
            if c in MASK:
                below = px.get((x, y+1))
                if below is not None and below[3] and below[:3] in GREY:
                    out[(x, y)] = SCARF[min(3, MASK[c])] + (255,)       # 목에 두른 호박색 목도리
                else:
                    q = b0[(x, y)]                                    # 얼굴을 가린 복면은 벗김
                    out[(x, y)] = (HAIR[q[:3]] + (255,)) if (q[3] and q[:3] in HAIR) else q
            elif c in GREY:
                legs = y >= bottom - 1 and not dying
                out[(x, y)] = (BOOTS if legs else COATMAP)[c] + (255,)
    for (x, y), c in out.items():
        sheet.putpixel((f*FW+x, row*FH+y), c)

def build():
    src = Image.open(SRC).convert('RGBA')
    sheet = src.copy()
    rows = src.height // FH
    # 6번 줄은 0번 줄(맨몸)과 비교해야 하므로, 원본에서 정보를 읽고 결과는 sheet에 씀
    for row in range(rows):
        for f in range(NF):
            tmp = src.copy()
            paint(tmp, row, f, 0)
            sheet.paste(tmp.crop((f*FW, row*FH, f*FW+FW, row*FH+FH)), (f*FW, row*FH))
    return sheet

if __name__ == '__main__':
    sh = build()
    sh.save('collector.png')
    pv = Image.new('RGBA', (sh.width, sh.height), (52, 46, 40, 255)); pv.alpha_composite(sh)
    pv.crop((0, 0, 252, 105)).resize((252*5, 105*5), Image.NEAREST).save('collector_pv.png')
