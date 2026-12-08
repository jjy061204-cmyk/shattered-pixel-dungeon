# 어나더 마스터의 4·5성 '평행세계' 변형 장비 그림 (12-08 밤, master_items.py를 대신함)
#  원래 모양은 남기고, 테마마다 평행세계 빛깔로 바꾼 뒤 한쪽(오른쪽 위)에서 다른 세계의 빛이 비치는 테두리,
#  둘레에 떠도는 차원 조각을 더함. items.png 47~48줄(0부터 46~47), 차례는 Gacha.masterOrder().
#  - 카지노: 빨강 → 네온 보라, 초록 펠트 → 짙은 청록, 강철 → 흑철, 나무 → 검은 옻칠, 금은 그대로 / 빛: 보라
#  - 폭풍의 성: 푸른 번개 → 붉은 번개, 보라 → 자홍, 강철 → 흑철 / 빛: 진홍
#  - 스팀펑크: 황동 → 은, 구리 → 녹청(청록), 강철 → 흑철 / 빛: 청록
# 실행: python3 parallel_items.py [preview]
import colorsys, sys
from PIL import Image
from master_items import A, SRC as _SRC, ORDER as _ORDER, DST_ROW

# 낡은 도서관 · 외계 기술 (12-08 밤, items.png 50줄) — Gacha.masterOrder() 차례대로 이어 붙임
NEW = ['QUILL_DAGGER', 'TOME_MACE', 'LIBRARIAN_ROBE', 'FORBIDDEN_GRIMOIRE', 'CANDLE_STAFF', 'BOOKMARK_RAPIER',
       'ARCHIVE_PLATE', 'RUNE_BOOKMARK', 'PLASMA_CUTTER', 'GRAVITY_DISC', 'ENERGY_SUIT', 'PHOTON_BLADE',
       'GRAVITY_HAMMER', 'NANO_ARMOR', 'QUANTUM_SPEAR', 'PLASMA_GRENADE']
SRC = dict(_SRC)
for i, n in enumerate(NEW): SRC[n] = (49, i)
ORDER = list(_ORDER) + NEW

THEME = {}
for i, n in enumerate(ORDER):
    THEME[n] = 'casino' if i < 12 else ('storm' if i < 21 else ('steam' if i < 30 else ('library' if i < 38 else 'alien')))

ACCENT = {   # (테두리 빛, 조각 밝은 색, 조각 어두운 색)
    'casino': ((196, 120, 255), (236, 206, 255), (120, 60, 190)),
    'storm':  ((255, 70, 80), (255, 196, 180), (150, 20, 40)),
    'steam':  ((80, 220, 200), (200, 255, 240), (30, 120, 120)),
    'library': ((120, 200, 255), (210, 240, 255), (40, 90, 170)),   # 이차원 도서관: 하늘빛
    'alien':  ((255, 90, 200), (255, 210, 240), (150, 30, 110)),     # 외계 함선: 자홍
}


def hsv(c):
    return colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)


def rgb(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1, max(0, min(1, s)), max(0, min(1, v)))
    return int(r * 255 + .5), int(g * 255 + .5), int(b * 255 + .5)


def steel(v):
    return rgb(240 / 360, 0.18, 0.09 + 0.74 * v ** 1.3)


def remap(c, theme):
    h, s, v = hsv(c); deg = h * 360
    grey = s < 0.14 or (s < 0.45 and 200 <= deg <= 250 and v < 0.8)
    if grey:
        if v > 0.92 and s < 0.1: return rgb(270 / 360 if theme == 'casino' else (0 if theme == 'storm' else 170 / 360), 0.12, 1.0)
        if v < 0.18: return c
        return steel(v)
    if theme == 'casino':
        if deg < 20 or deg > 330:   # 빨강 → 네온 보라
            return rgb(285 / 360, min(1, s + 0.05), min(1, v * 1.05))
        if 70 <= deg <= 170:        # 초록 펠트 → 청록
            return rgb(178 / 360, s, v * 0.85)
        if 20 <= deg < 38 and v < 0.65:  # 나무 → 검은 옻칠
            return rgb(320 / 360, 0.25, 0.10 + 0.40 * v)
        return c
    if theme == 'storm':
        if 180 <= deg <= 250:       # 푸른 번개 → 붉은 번개
            return rgb((2 + 20 * (1 - v)) / 360 * -1 + 1 if False else 355 / 360, min(1, s * 1.1 + 0.1), v)
        if 250 < deg <= 320:        # 보라 → 자홍
            return rgb(330 / 360, s, v)
        if 20 <= deg < 38 and v < 0.65:
            return rgb(350 / 360, 0.25, 0.10 + 0.40 * v)
        return c
    if theme == 'library':
        if 38 <= deg <= 58 and s >= 0.5 and v >= 0.7:  # 금은 그대로
            return c
        if 15 <= deg < 60 and s >= 0.2:             # 가죽·나무 → 짙은 쪽빛, 양피지 → 옅은 라일락
            return rgb(255 / 360, min(1, s * 0.8), v * 0.85) if v < 0.75 else rgb(265 / 360, 0.18, v)
        if 200 <= deg <= 260:                       # 남색 로브 → 보라
            return rgb(280 / 360, s, v)
        if 260 < deg <= 320:                        # 보랏빛 룬 → 하늘빛
            return rgb(195 / 360, s, min(1, v * 1.1))
        if deg < 15 or deg > 330:                   # 붉은 끈 → 보라
            return rgb(290 / 360, s, v)
        return c
    if theme == 'alien':
        if 80 <= deg < 170:                         # 초록 에너지 → 자홍
            return rgb(318 / 360, s, v)
        if 170 <= deg <= 250 and s > 0.3:           # 하늘빛 → 보라
            return rgb(272 / 360, s, v)
        if 290 <= deg <= 345:                       # 자홍 빛의 날 → 초록
            return rgb(140 / 360, s, v)
        return c
    # steam
    if 36 <= deg <= 56:             # 황동 → 은 (밝기 그대로, 살짝 푸른)
        return rgb(205 / 360, 0.10 + 0.08 * (1 - v), min(1, v * 1.08))
    if 8 <= deg < 36:               # 구리 → 녹청
        return rgb(170 / 360, min(1, s * 0.9), v * 0.9)
    return c


def build(src, theme, seed):
    im = src.copy(); px = im.load()
    solid = lambda x, y: 0 <= x < 16 and 0 <= y < 16 and px[x, y][3] >= 200
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a >= 200: px[x, y] = remap((r, g, b), theme) + (a,)
    glow, light, dark = ACCENT[theme]
    S = {(x, y) for x in range(16) for y in range(16) if solid(x, y)}
    # 다른 세계의 빛: 오른쪽 위가 비어 있는 테두리 칸을 빛깔 쪽으로 섞음
    for (x, y) in S:
        if (x + 1, y - 1) not in S and ((x + 1, y) not in S or (x, y - 1) not in S):
            r, g, b, a = px[x, y]
            px[x, y] = (int(r * .45 + glow[0] * .55), int(g * .45 + glow[1] * .55), int(b * .45 + glow[2] * .55), a)
    # 바깥 외곽선 중 오른쪽 위 쪽은 빛나는 외곽선
    for y in range(16):
        for x in range(16):
            if (x, y) in S: continue
            if (x - 1, y + 1) in S and px[x, y][3] > 0:
                px[x, y] = glow + (150,)
    # 떠도는 차원 조각: 실루엣에서 두 칸 떨어진 빈 칸 중 몇 곳 (그림마다 다르게)
    cands = []
    for y in range(1, 15):
        for x in range(1, 15):
            if px[x, y][3] != 0: continue
            near = any((x + dx, y + dy) in S for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2))
            touch = any((x + dx, y + dy) in S or px[min(15, max(0, x + dx)), min(15, max(0, y + dy))][3] > 0
                        for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy))
            if near and not touch: cands.append((x, y))
    cands.sort(key=lambda p: ((p[0] * 7 + p[1] * 13 + seed * 5) % 17, p))
    placed = []
    for (x, y) in cands:
        if len(placed) >= 2: break
        if any(abs(x - a) + abs(y - b) < 5 for a, b in placed): continue
        if not (0 <= x + 1 < 16 and y - 1 >= 0) or px[x + 1, y - 1][3] != 0: continue
        px[x, y] = dark + (255,); px[x + 1, y - 1] = light + (255,)
        placed.append((x, y))
    return im


def tiles():
    sheet = Image.open(A).convert('RGBA')
    out = []
    for i, name in enumerate(ORDER):
        row, col = SRC[name]
        src = sheet.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))
        out.append((src, build(src, THEME[name], i)))
    return out


if __name__ == '__main__':
    ts = tiles()
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        out = Image.new('RGBA', (15 * 18 + 2, ((len(ts) + 14) // 15) * 36 + 2), (58, 48, 40, 255))
        for i, (src, t) in enumerate(ts):
            x, y = 2 + (i % 15) * 18, 2 + (i // 15) * 36
            out.alpha_composite(src, (x, y)); out.alpha_composite(t, (x, y + 18))
        out.resize((out.width * 4, out.height * 4), Image.NEAREST).save('/tmp/parallel_items.png')
        print('preview')
    else:
        sheet = Image.open(A).convert('RGBA')
        for i, (src, t) in enumerate(ts):
            x, y = (i % 16) * 16, (DST_ROW + i // 16) * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(t, (x, y))
        sheet.save(A)
        print('wrote', len(ts))
