# 마도사의 마나 바 interfaces/mana_bar.png 160x32 (12-25) — 원작 체력바 틀의 빛깔과 비스듬한 끝을 그대로 따름 (좌표는 ui/StatusPane)
#  작은 틀 (0,0,48x6)·채움 (0,8,44x4) / 큰 화면 틀 (0,16,132x9)·채움 (0,25,128x7)
import os
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces', 'mana_bar.png')
DK, LT, MD, OUTER = (0x55, 0x59, 0x50), (0xa3, 0xa6, 0x95), (0x8f, 0x93, 0x84), (0x7b, 0x80, 0x73)
IN = [(0x25, 0x27, 0x21), (0x24, 0x26, 0x20), (0x23, 0x25, 0x1f), (0x22, 0x24, 0x1e)]; IN2 = [(0x2a, 0x2c, 0x25), (0x2a, 0x2c, 0x25), (0x29, 0x2b, 0x24), (0x22, 0x24, 0x1e)]
im = Image.new('RGBA', (160, 32)); px = lambda x, y, c: im.putpixel((x, y), c + (255,))
for r in range(4):
    e = 45 - r                                   # 밝은 끝 칸
    px(0, r, DK)
    for x in range(1, e): px(x, r, IN[r] if x in (1, e - 1) or r == 0 else IN2[r])
    px(e, r, MD if r else OUTER); px(e + 1, r, DK)
px(0, 4, DK)
for x in range(1, 42): px(x, 4, LT)
px(42, 4, DK)
for x in range(1, 42): px(x, 5, DK)
BL = [(0x62, 0xb4, 0xf0), (0x34, 0x74, 0xc8), (0x2a, 0x56, 0xa4), (0x22, 0x42, 0x86)]
for r in range(4):
    for x in range(44 - r): px(x, 8 + r, BL[r])
# 큰 화면
for r in range(7):
    px(0, 16 + r, OUTER); px(1, 16 + r, DK)
    for x in range(2, 130): px(x, 16 + r, IN[min(3, r // 2)] if x in (2, 129) or r in (0, 6) else IN2[min(2, r // 2)])
    px(130, 16 + r, LT); px(131, 16 + r, DK)
for x in range(1, 130): px(x, 23, LT)
px(0, 23, OUTER); px(130, 23, DK)
for x in range(1, 130): px(x, 24, DK)
BB = [(0x62, 0xb4, 0xf0), (0x46, 0x90, 0xdc), (0x38, 0x78, 0xca), (0x30, 0x66, 0xb6), (0x2a, 0x56, 0xa4), (0x25, 0x4a, 0x94), (0x20, 0x3e, 0x80)]
for r in range(7):
    for x in range(128):
        if r in (0, 6) and x in (0, 127): continue
        px(x, 25 + r, BB[r])
im.save(OUT)
