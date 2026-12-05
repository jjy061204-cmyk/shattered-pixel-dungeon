# 뱀파이어 도트: 사냥꾼의 동작 프레임을 뼈대로 은발 장발·붉은 눈·창백한 피부·검붉은 고딕 드레스로 다시 칠함
from PIL import Image
SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/huntress.png'
FW, FH, NF = 12, 15, 21

HAIR = {(158, 121, 28): (92, 88, 120), (200, 186, 35): (146, 144, 176), (226, 218, 95): (190, 190, 214), (249, 237, 67): (222, 222, 238)}
HAIR_DARK = (84, 80, 108)
SKIN = {(255, 218, 191): (246, 222, 212), (220, 180, 151): (222, 190, 184), (184, 151, 120): (186, 154, 158),
        (190, 127, 89): (170, 126, 138), (133, 89, 56): (116, 80, 96), (255, 186, 143): (248, 214, 214)}
EYE = (214, 24, 44)
UNDER = {(179, 179, 179): (96, 34, 50), (204, 204, 204): (124, 40, 58), (255, 255, 255): (150, 46, 66), (126, 126, 126): (52, 18, 30)}
# 전용 옷(6번 줄): 사냥꾼의 청록 망토 → 검붉은 고딕 드레스
DRESS = {(1, 73, 102): (30, 12, 20), (18, 136, 161): (132, 22, 40), (16, 111, 147): (46, 18, 30), (244, 255, 128): (232, 192, 96),
         (1, 48, 85): (30, 10, 18), (130, 202, 156): (226, 214, 214), (107, 179, 143): (184, 170, 176), (14, 87, 125): (92, 16, 32),
         (1, 30, 61): (18, 6, 12)}
ROSE = (204, 20, 40); ROSE_D = (120, 8, 24); LEAF = (40, 70, 40)

def px_of(sheet, row, f):
    return {(x, y): sheet.getpixel((f*FW+x, row*FH+y)) for y in range(FH) for x in range(FW)}

def paint(src, row, f):
    px = px_of(src, row, f)
    base0 = px_of(src, 0, f)
    out = dict(px)
    dying = 8 <= f <= 12
    # 6번 줄은 두건을 벗기고(0번 줄 머리로 되돌림) 나머지를 드레스로
    if row == 6:
        for (x, y), p in px.items():
            if not p[3]: continue
            if y < 7 and p != base0[(x, y)] and p[:3] in DRESS and not dying:
                out[(x, y)] = base0[(x, y)]
            elif p[:3] in DRESS:
                out[(x, y)] = DRESS[p[:3]] + (255,)
            elif p[2] > p[0] + 40 and p[1] > p[0] + 20:          # 남은 청록 조각
                out[(x, y)] = (46, 18, 30, 255)
    cur = out
    hair = [(x, y) for (x, y), p in cur.items() if p[3] and p[:3] in HAIR and y < 8]
    for k, p in list(cur.items()):
        if not p[3]: continue
        c = p[:3]
        if c in HAIR and k[1] < 9: out[k] = HAIR[c] + (255,)
        elif c in SKIN: out[k] = SKIN[c] + (255,)
        elif c == (0, 0, 0) and k[1] < 8 and not dying: out[k] = EYE + (255,)
        elif c in UNDER and row != 6: out[k] = UNDER[c] + (255,)
    if hair and not dying:
        bx = min(x for x, y in hair)
        top = min(y for x, y in hair)
        hb = max(y for x, y in hair if x == bx)
        # 등 뒤로 늘어진 긴 머리
        for i, y in enumerate(range(hb+1, min(FH-2, hb+8))):
            for x in (bx, bx-1) if i >= 2 else (bx,):
                if 0 <= x < FW and out.get((x, y), (0, 0, 0, 0))[3] == 0:
                    col = HAIR[(200, 186, 35)] if (x == bx and i < 4) else HAIR[(158, 121, 28)] if i < 6 else HAIR_DARK
                    out[(x, y)] = col + (255,)
        # 머리 옆의 붉은 장미 장식
        for (dx, dy, col) in ((0, 1, ROSE), (1, 1, ROSE_D), (0, 2, ROSE_D), (-1, 2, LEAF)):
            q = (bx+1+dx, top+dy)
            if 0 <= q[0] < FW and out.get(q, (0, 0, 0, 0))[3] and out[q][:3] in HAIR.values():
                out[q] = col + (255,)
    return out

def build():
    src = Image.open(SRC).convert('RGBA')
    sheet = src.copy()
    for row in range(src.height // FH):
        for f in range(NF):
            for (x, y), c in paint(src, row, f).items():
                sheet.putpixel((f*FW+x, row*FH+y), c)
    return sheet

if __name__ == '__main__':
    sh = build()
    sh.save('vampire.png')
    pv = Image.new('RGBA', (13*10, 15*3+6), (52, 46, 40, 255))
    for i, row in enumerate([0, 6, 3]):
        for j, f in enumerate([0, 1, 2, 3, 4, 5, 13, 14, 15, 19]):
            pv.alpha_composite(sh.crop((f*12, row*15, f*12+12, row*15+15)), (j*13, i*17+1))
    pv.resize((pv.width*8, pv.height*8), Image.NEAREST).save('zoom.png')
