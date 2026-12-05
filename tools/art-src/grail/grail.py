# 핏빛 성배 아이템 도트 (16x16): 왼쪽 위에서 빛, 은잔의 명암·피의 수면 반사·보석 광택
from PIL import Image
P = {
    'K': (40, 14, 24),                                                   # 외곽선
    'W': (255, 255, 255), 'a': (214, 218, 232), 'b': (162, 166, 186), 'c': (110, 112, 136), 'd': (66, 64, 88),   # 은
    'H': (255, 150, 160), 'R': (214, 36, 58), 'r': (150, 16, 38), 'q': (92, 6, 24),                              # 피
    'G': (255, 196, 206), 'g': (220, 30, 64), 'n': (120, 0, 30),                                                # 보석
}
GRID = [
    "................",
    "..KKKKKKKKKKKK..",
    ".KWaaaaabbbbccK.",
    ".KarHRRRRRrrqcK.",
    ".KarRRRRRrrqqdK.",
    "..KaaaabbbbccK..",
    "..KWabbgGbbcdK..",
    "..KaabgnngbcdK..",
    "...KabbggbbcK...",
    "....KKabbcKK....",
    ".....KaWbcK.....",
    "......KgnK......",
    ".....KabcdK.....",
    "...KKaabbccKK...",
    "..KWaabbbbccdK..",
    "...KKKKKKKKKK...",
]
# 잔 옆으로 흘러내린 핏방울
DRIP = {(11, 5): 'R', (11, 6): 'r', (12, 5): 'r'}
im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for y, row in enumerate(GRID):
    assert len(row) == 16, (y, len(row))
    for x, ch in enumerate(row):
        if ch in P: im.putpixel((x, y), P[ch] + (255,))
for (x, y), ch in DRIP.items(): im.putpixel((x, y), P[ch] + (255,))
im.save('grail16.png')
bg = Image.new('RGBA', (16*3 + 8, 16), (52, 46, 40, 255))
bg.alpha_composite(im, (0, 0))
old = Image.open('/home/claude/work/vamp/grail.png'); bg.alpha_composite(old, (20, 0))
bg.resize((bg.width*16, 16*16), Image.NEAREST).save('grail_pv.png')
