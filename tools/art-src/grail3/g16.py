# 핏빛 성배 16x16 - 원작 유물(피의 성배 등)처럼 검은 외곽선, 적은 단계의 명암, 보석을 가장 크게
from PIL import Image
P = {'K': (0, 0, 0),
     'a': (214, 214, 224), 'b': (180, 180, 194), 'c': (146, 146, 162), 'd': (104, 104, 122),   # 은
     'R': (191, 40, 46), 'r': (128, 16, 22), 'q': (90, 8, 12),                                  # 피
     'G': (255, 150, 170), 'g': (214, 30, 62), 'm': (150, 10, 42), 'n': (84, 0, 24)}           # 루비
GRID = [
"................",
".KKKKKKKKKKKKKK.",
"KaRRRRRRRrrrrqdK",
"KabbbbbbbbbbccdK",
".KabbnnnnnbccdK.",
".KabnGGggmnccdK.",
".KabnGgggmnccdK.",
"..Kabnmmmnccdr..",
"...KabbbbccdK...",
"....KKabcdKK....",
".....KabcdK.....",
".....KnGmnK.....",
"....KabbccdK....",
"...KabbbbccdK...",
"...KKKKKKKKKK...",
"................"]
im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for y, row in enumerate(GRID):
    assert len(row) == 16, (y, len(row), row)
    for x, ch in enumerate(row):
        if ch in P: im.putpixel((x, y), P[ch] + ((102,) if ch == 'K' else (255,)))
im.save('grail16b.png')
spd = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png').convert('RGBA')
bg = Image.new('RGBA', (16 * 4 + 12, 16), (60, 56, 70, 255))
bg.alpha_composite(spd.crop((15 * 16, 15 * 16, 16 * 16, 16 * 16)), (0, 0))   # 원작 피의 성배
bg.alpha_composite(spd.crop((5 * 16, 15 * 16, 6 * 16, 16 * 16)), (20, 0))    # 원작 유물 예
bg.alpha_composite(im, (40, 0))
bg.resize((bg.width * 10, bg.height * 10), Image.NEAREST).save('pv.png')
