# 어나더 마스터의 4성·5성 변형 장비 그림 (12-08)
#  도박사 뽑기 장비 30종(테마별 4성 3 + 5성)을 마스터(검정·금빛)에 맞게 다시 칠해
#  items.png 47~48줄(0부터 46~47)에 차례로 넣음. 차례는 Gacha.MASTER_ORDER와 같아야 함.
#  - 강철(무채색): 한 단계 어둡고 푸르스름한 흑철로, 가장 밝은 날끝만 흰 금빛으로
#  - 나무·가죽(갈색): 검은 옻칠로
#  - 빨강·파랑·보라·초록 같은 장식색: 금빛(밝기 차례는 그대로)
#  - 원래 금빛과 반투명 외곽선은 그대로
# 실행: python3 master_items.py [preview]
import colorsys, sys
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png'

# (0부터 센 줄, 칸)
SRC = {
 'DICE_MACE': (43, 4), 'DEALERS_RAKE': (43, 5), 'CHIP_MAIL': (43, 6),
 'JACKPOT_HAMMER': (43, 7), 'ROYAL_FLUSH': (43, 8), 'HIGH_ROLLER_SUIT': (43, 9), 'ACE_OF_SPADES': (43, 10),
 'QUEEN_OF_HEARTS': (43, 11), 'DOUBLE_OR_NOTHING': (43, 12), 'ROULETTE_SHIELD': (43, 13), 'LUCKY_SEVEN': (43, 14),
 'POKER_FACE': (43, 15),
 'TEMPEST_BOW': (44, 0), 'RAVEN_BLADE': (44, 1), 'RAVEN_MAIL': (44, 2),
 'STORMLORD_BLADE': (44, 3), 'DUSK_HALBERD': (44, 4), 'STORM_PLATE': (44, 5),
 'THUNDER_JAVELIN': (45, 0), 'STORM_AEGIS': (45, 1), 'SHADE_STILETTO': (45, 2),
 'PISTON_HAMMER': (44, 6), 'GEAR_SAW': (44, 7), 'RIVET_ARMOR': (44, 8),
 'ENGINE_BLADE': (44, 9), 'PISTON_GAUNTLET': (44, 10), 'CLOCKWORK_ARMOR': (44, 11),
 'CLOCKWORK_EXOSKELETON': (45, 5), 'FURNACE_AXE': (45, 3), 'PRESSURE_LANCE': (45, 4),
}

# Gacha.MASTER_ORDER 와 같은 차례 (테마마다 4성 셋, 5성)
ORDER = [
 'DICE_MACE', 'DEALERS_RAKE', 'CHIP_MAIL',
 'JACKPOT_HAMMER', 'ROYAL_FLUSH', 'HIGH_ROLLER_SUIT', 'ACE_OF_SPADES', 'QUEEN_OF_HEARTS',
 'DOUBLE_OR_NOTHING', 'ROULETTE_SHIELD', 'LUCKY_SEVEN', 'POKER_FACE',
 'TEMPEST_BOW', 'RAVEN_BLADE', 'RAVEN_MAIL',
 'STORMLORD_BLADE', 'DUSK_HALBERD', 'STORM_PLATE', 'THUNDER_JAVELIN', 'STORM_AEGIS', 'SHADE_STILETTO',
 'PISTON_HAMMER', 'GEAR_SAW', 'RIVET_ARMOR',
 'ENGINE_BLADE', 'PISTON_GAUNTLET', 'CLOCKWORK_ARMOR', 'CLOCKWORK_EXOSKELETON', 'FURNACE_AXE', 'PRESSURE_LANCE',
]
DST_ROW = 46


def hsv(c):
    return colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)


def rgb(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h, max(0, min(1, s)), max(0, min(1, v)))
    return int(r * 255 + .5), int(g * 255 + .5), int(b * 255 + .5)


def remap(c):
    h, s, v = hsv(c)
    deg = h * 360
    if s < 0.28:
        if v > 0.9 and s < 0.12 and c[0] > 240:
            return rgb(46 / 360, 0.22, 1.0)          # 가장 밝은 날끝 → 흰 금빛
        if v < 0.2:
            return c
        if s < 0.12 or 190 <= deg <= 260:
            # 강철 → 흑철
            return rgb(228 / 360, 0.16, 0.10 + 0.70 * v ** 1.35)
    if (deg < 14 or deg > 335) and s >= 0.4:
        return c  # 빨강(하트·칩·카드)은 그 장비의 얼굴이라 그대로
    if 38 <= deg <= 62 and s >= 0.3:
        return c  # 원래 금
    if 14 <= deg < 38 and v < 0.62:
        # 나무·가죽 → 검은 옻칠 (조금 붉은 기)
        return rgb(350 / 360, 0.28, 0.10 + 0.42 * v)
    if s < 0.28:
        return c  # 상아·흰색
    # 테마 장식색(파랑·보라·초록·구리) → 금 (밝기 차례 그대로)
    return rgb((32 + 16 * v) / 360, 0.50 + 0.38 * (1 - v), 0.26 + 0.78 * v)


def master(im):
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 200: continue  # 반투명 외곽선은 그대로
            px[x, y] = remap((r, g, b)) + (a,)
    # 마스터 표식: 왼쪽 위 빈 곳에 작은 금빛 반짝임 (비어 있을 때만)
    spark = {(2, 2): (255, 246, 196), (2, 1): (232, 186, 49), (1, 2): (232, 186, 49),
             (3, 2): (232, 186, 49), (2, 3): (232, 186, 49)}
    if all(px[x, y][3] < 200 for x, y in spark):
        for (x, y), c in spark.items():
            px[x, y] = c + (255,)
    return im


if __name__ == '__main__':
    sheet = Image.open(A).convert('RGBA')
    tiles = []
    for name in ORDER:
        row, col = SRC[name]
        tiles.append(master(sheet.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))))
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        out = Image.new('RGBA', (16 * 18 + 2, 2 * 2 * 18 + 2), (58, 48, 40, 255))
        for i, name in enumerate(ORDER):
            row, col = SRC[name]
            src = sheet.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))
            x, y = 2 + (i % 15) * 18, 2 + (i // 15) * 36
            out.alpha_composite(src, (x, y)); out.alpha_composite(tiles[i], (x, y + 18))
        out.resize((out.width * 4, out.height * 4), Image.NEAREST).save('/tmp/master_items.png')
        print('preview')
    else:
        need = (DST_ROW + 2) * 16
        if sheet.height < need:
            big = Image.new('RGBA', (256, need), (0, 0, 0, 0)); big.paste(sheet, (0, 0)); sheet = big
        for i, t in enumerate(tiles):
            x, y = (i % 16) * 16, (DST_ROW + i // 16) * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(t, (x, y))
        sheet.save(A)
        print('wrote', len(tiles), sheet.size)
