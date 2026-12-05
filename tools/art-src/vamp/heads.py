# 영웅 도트 세밀화: 직접 찍은 머리(머리카락·눈·장식)를 프레임마다 머리 위치를 찾아 붙이고, 옷은 색을 갈아 끼움
from PIL import Image
SP = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
FW, FH, NF = 12, 15, 21
DYING = range(8, 13)

def frame(sheet, row, f):
    return {(x, y): sheet.getpixel((f*FW+x, row*FH+y)) for y in range(FH) for x in range(FW)}

def classify(p, hair, skin):
    if p[3] == 0: return None
    if p[:3] in hair: return 'h'
    if p[:3] in skin: return 's'
    if p[:3] == (0, 0, 0): return 'e'
    return None

def find_offset(tmpl, px, hair, skin):
    best, bo = -1, (0, 0)
    for dy in range(-2, 5):
        for dx in range(-3, 4):
            sc = 0
            for (x, y), k in tmpl.items():
                q = px.get((x+dx, y+dy))
                if q is not None and classify(q, hair, skin) == k: sc += 2 if k == 'e' else 1
            if sc > best: best, bo = sc, (dx, dy)
    return bo, best

def stamp(out, grid, pal, ox, oy, only_empty=False, clear=None):
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            q = (x+ox, y+oy)
            if not (0 <= q[0] < FW and 0 <= q[1] < FH): continue
            if ch == '.':
                if clear and out[q][3] and out[q][:3] in clear: out[q] = (0, 0, 0, 0)
                continue
            if only_empty and out[q][3]: continue
            out[q] = pal[ch] + (255,)

def build(base, head, pal, hair, skin, recolor, tail=None, tail_y=8, extra=None):
    src = Image.open(SP + base + '.png').convert('RGBA')
    sheet = src.copy()
    t0 = frame(src, 0, 0)
    tmpl = {(x, y): classify(p, hair, skin) for (x, y), p in t0.items() if y < 8 and classify(p, hair, skin)}
    for row in range(src.height // FH):
        for f in range(NF):
            px = frame(src, row, f)
            out = dict(px)
            recolor(out, px, row, f, frame(src, 0, f))
            if f not in DYING:
                #머리 위치는 맨몸 줄(0번)의 같은 프레임에서 찾음 (모든 줄이 같은 자세를 씀)
                (dx, dy), sc = find_offset(tmpl, frame(src, 0, f), hair, skin)
                if sc >= len(tmpl)*0.45:
                    # 원래 머리카락은 지우고 새 머리를 찍음
                    for (x, y), p in list(out.items()):
                        if y < 9 and p[3] and (p[:3] in hair): out[(x, y)] = (0, 0, 0, 0)
                    stamp(out, head, pal, dx, dy)
                    if tail: stamp(out, tail, pal, dx, dy + tail_y, only_empty=True)
                    if extra: extra(out, row, f, dx, dy)
            for (x, y), c in out.items():
                sheet.putpixel((f*FW+x, row*FH+y), c)
    return sheet

def preview(sheet, name, rows=(0, 6, 3, 9)):
    pv = Image.new('RGBA', (13*11, 17*len(rows)), (52, 46, 40, 255))
    for i, row in enumerate(rows):
        for j, f in enumerate([0, 1, 2, 3, 4, 5, 13, 14, 15, 16, 19]):
            pv.alpha_composite(sheet.crop((f*12, row*15, f*12+12, row*15+15)), (j*13+1, i*17+1))
    pv.resize((pv.width*7, pv.height*7), Image.NEAREST).save(name)

# ───────── 유물수집가 (도적 뼈대) ─────────
R_HAIR = {(98, 55, 9), (133, 73, 12), (171, 94, 16), (184, 136, 55), (209, 155, 63)}
R_SKIN = {(220, 180, 151), (255, 218, 191), (184, 151, 120), (190, 127, 89), (133, 89, 56), (255, 186, 143)}
C_HEAD = [
    "....d..h.H..",
    "...dhHdHHh..",
    "..dhBLlBLlB.",
    "..dhhHhHSHHq",
    "..dhSsESSEsq",
    "..qsSSSSSSsq",
    "...qsSSmSsq.",
    "....qsssq...",
]
C_PAL = {'H': (228, 228, 240), 'h': (178, 178, 198), 'd': (108, 106, 132), 'S': (240, 214, 198), 's': (204, 170, 156),
         'q': (150, 112, 108), 'E': (72, 72, 88), 'B': (204, 158, 72), 'L': (40, 40, 56), 'l': (150, 162, 200), 'm': (186, 128, 120)}
C_SKIN_MAP = {(220, 180, 151): (226, 196, 182), (255, 218, 191): (240, 214, 198), (184, 151, 120): (198, 164, 150),
              (190, 127, 89): (176, 132, 120), (133, 89, 56): (120, 86, 84), (255, 186, 143): (244, 204, 186)}
# 전용 외투(6번 줄): 검은 외투 + 흰 안감, 흰 셔츠·붉은 넥타이, 놋쇠 버클
COAT = {(28, 28, 28): (22, 16, 22), (42, 42, 42): (36, 28, 36), (60, 60, 60): (52, 42, 50), (85, 85, 85): (70, 58, 66),
        (104, 104, 104): (92, 78, 86), (124, 124, 124): (226, 220, 214), (214, 214, 214): (210, 166, 80)}
MASK = {(52, 0, 20), (126, 0, 42), (153, 8, 92), (115, 11, 72), (179, 0, 104)}

def c_recolor(out, px, row, f, b0):
    for k, p in px.items():
        if not p[3]: continue
        c = p[:3]
        if c in C_SKIN_MAP: out[k] = C_SKIN_MAP[c] + (255,)
        if row == 6:
            if c in COAT: out[k] = COAT[c] + (255,)
            elif c in MASK:
                below = px.get((k[0], k[1]+1))
                if below and below[3] and below[:3] in COAT:
                    out[k] = (236, 232, 228, 255)          # 흰 깃
                else:
                    q = b0[k]
                    out[k] = (C_SKIN_MAP.get(q[:3], q[:3]) + (255,)) if q[3] else (0, 0, 0, 0)

def c_extra(out, row, f, dx, dy):
    if row != 6: return
    # 붉은 넥타이와 놋쇠 단추 (목 아래 가운데)
    for (x, y, col) in ((7, 7, (170, 24, 40)), (7, 8, (150, 20, 34)), (7, 9, (120, 16, 30))):
        q = (x+dx, y+dy)
        if q in out and out[q][3]: out[q] = col + (255,)

# ───────── 뱀파이어 (사냥꾼 뼈대) ─────────
H_HAIR = {(158, 121, 28), (200, 186, 35), (226, 218, 95), (249, 237, 67)}
H_SKIN = {(255, 218, 191), (220, 180, 151), (184, 151, 120), (190, 127, 89), (133, 89, 56), (255, 186, 143)}
V_HEAD = [
    "..dhHHHh....",
    ".dRrHHHHHh..",
    ".drRhHHHHHHh",
    ".dhhHSSSSHHh",
    ".dhpSSESSESh",
    ".dh.sSSSSSsh",
    ".dh..sSmSs.h",
    ".dh...qssq..",
]
V_TAIL = [
    ".dh.",
    "dhH.",
    ".dhh",
    "dhH.",
    ".dhd",
    "..d.",
]
V_PAL = {'H': (222, 220, 236), 'h': (172, 168, 194), 'd': (108, 104, 134), 'S': (246, 222, 212), 's': (212, 180, 176),
         'q': (170, 132, 140), 'E': (220, 28, 48), 'R': (216, 30, 50), 'r': (128, 12, 30), 'p': (236, 208, 204), 'm': (184, 92, 104)}
V_SKIN_MAP = {(255, 218, 191): (248, 230, 224), (220, 180, 151): (226, 200, 198), (184, 151, 120): (194, 164, 170),
              (190, 127, 89): (172, 130, 140), (133, 89, 56): (118, 84, 100), (255, 186, 143): (246, 214, 214)}
UNDER = {(179, 179, 179): (96, 34, 50), (204, 204, 204): (124, 40, 58), (255, 255, 255): (150, 46, 66), (126, 126, 126): (52, 18, 30)}
DRESS = {(1, 73, 102): (30, 12, 20), (18, 136, 161): (132, 22, 40), (16, 111, 147): (46, 18, 30), (244, 255, 128): (232, 192, 96),
         (1, 48, 85): (24, 8, 14), (130, 202, 156): (236, 230, 230), (107, 179, 143): (196, 186, 190), (14, 87, 125): (92, 16, 32),
         (1, 30, 61): (16, 6, 10)}

def v_recolor(out, px, row, f, b0):
    for k, p in px.items():
        if not p[3]: continue
        c = p[:3]
        if c in V_SKIN_MAP: out[k] = V_SKIN_MAP[c] + (255,)
        elif c in UNDER and row != 6: out[k] = UNDER[c] + (255,)
        if row == 6:
            if k[1] < 7 and p != b0[k] and c in DRESS and f not in DYING:
                q = b0[k]
                out[k] = (V_SKIN_MAP.get(q[:3], q[:3]) + (255,)) if q[3] else (0, 0, 0, 0)
            elif c in DRESS:
                out[k] = DRESS[c] + (255,)
            elif c[2] > c[0] + 40 and c[1] > c[0] + 20:
                out[k] = (46, 18, 30, 255)

def v_extra(out, row, f, dx, dy):
    if row != 6: return
    # 가슴의 흰 주름 장식과 붉은 보석 브로치
    for (x, y, col) in ((7, 8, (240, 236, 236)), (8, 8, (210, 204, 208)), (7, 9, (226, 222, 224)), (8, 9, (240, 236, 236)), (7, 7, (200, 24, 44))):
        q = (x+dx, y+dy)
        if q in out and out[q][3]: out[q] = col + (255,)

if __name__ == '__main__':
    cs = build('rogue', C_HEAD, C_PAL, R_HAIR, R_SKIN, c_recolor, extra=c_extra)
    cs.save('collector_new.png'); preview(cs, 'col_pv.png')
    vs = build('huntress', V_HEAD, V_PAL, H_HAIR, H_SKIN, v_recolor, tail=V_TAIL, tail_y=8, extra=v_extra)
    vs.save('vampire_new.png'); preview(vs, 'vamp_pv.png')
