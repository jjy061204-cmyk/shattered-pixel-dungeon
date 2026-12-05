# 진조의 왕관: 도트로 직접 찍듯이 그린 4장 (24x14 + 둘레 여백 2칸 = 28x18 칸)
# 가시 8개(높은 것·낮은 것이 번갈아)가 띠를 따라 돌고, 앞쪽은 밝게·뒤쪽은 어둡게, 외곽선은 4방향 1칸
import math
from PIL import Image
SIL = [(61, 41, 55), (100, 80, 99), (137, 114, 138), (173, 147, 170), (213, 195, 209), (247, 239, 243)]
GEM = [(43, 11, 24), (81, 16, 34), (130, 20, 44), (196, 40, 64), (240, 150, 165)]
OUT = (16, 10, 18)
W, H, PAD = 24, 14, 2
CX, R, BAND = 11.5, 10.5, 10

def frame(phi):
    px = {}
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H: px[(x, y)] = c
    spikes = []
    for i in range(8):
        th = i * math.pi / 4 + phi
        spikes.append((math.cos(th), math.sin(th), i % 2 == 0))
    # 뒤쪽 가시 (띠 위로 보이는 부분만, 어둡게)
    for cz, sx, tall in spikes:
        if cz >= 0: continue
        x0 = CX + R * sx; h = 6 if tall else 3
        for dy in range(1, h + 1):
            w = (1.4 if tall else 1.0) * (1 - (dy - 1) / h)
            for x in range(int(round(x0 - w)), int(round(x0 + w)) + 1):
                put(x, BAND - dy, SIL[1])
    # 띠 (위 줄 밝게, 아래 줄 어둡게, 왼쪽이 빛)
    for y in range(BAND, BAND + 3):
        inset = 1 if y == BAND + 2 else 0
        for x in range(1 + inset, W - 1 - inset):
            t = (x - CX) / R
            if y == BAND: c = SIL[4] if t < 0.3 else SIL[3]
            elif y == BAND + 1: c = SIL[3] if t < -0.2 else (SIL[2] if t < 0.6 else SIL[1])
            else: c = SIL[2] if t < 0 else SIL[1]
            put(x, y, c)
    # 앞쪽 가시와 띠의 보석
    for cz, sx, tall in sorted(spikes, key=lambda s: s[0]):
        if cz < 0: continue
        x0 = CX + R * sx; h = 7 if tall else 4
        base = (1.8 if tall else 1.2) * max(0.55, cz)
        for dy in range(1, h + 1):
            w = base * (1 - (dy - 1) / h)
            xs = range(int(round(x0 - w)), int(round(x0 + w)) + 1)
            for x in xs:
                put(x, BAND - dy, SIL[4] if x < x0 else SIL[2])
        put(int(round(x0)), BAND - h, SIL[5])                 # 끝의 진주
        if tall and cz > 0.3:
            gx = int(round(x0))
            put(gx, BAND + 1, GEM[3]); put(gx, BAND + 2, GEM[1])
            if cz > 0.6:
                put(gx - 1, BAND + 1, GEM[4]); put(gx - 1, BAND + 2, GEM[2]); put(gx + 1, BAND + 1, GEM[2])
    im = Image.new('RGBA', (W + PAD * 2, H + PAD * 2), (0, 0, 0, 0))
    for (x, y), c in px.items(): im.putpixel((x + PAD, y + PAD), c + (255,))
    o = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y))[3]: continue
            if any(0 <= x + dx < im.width and 0 <= y + dy < im.height and im.getpixel((x + dx, y + dy))[3]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o.putpixel((x, y), OUT + (255,))
    return o

frames = [frame(k * math.pi / 8) for k in range(4)]
CW, CH = frames[0].size
sheet = Image.new('RGBA', (CW * 4, CH), (0, 0, 0, 0))
for k, f in enumerate(frames): sheet.paste(f, (k * CW, 0))
sheet.save('vampire_crown_2d.png')
hero = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').convert('RGBA').crop((0, 0, 64, 64))
pv = Image.new('RGBA', (64 * 4, 76), (52, 48, 60, 255))
for k, f in enumerate(frames):
    pv.alpha_composite(hero, (k * 64, 12)); pv.alpha_composite(f, (k * 64 + 31 - CW // 2, 12 + 10 - CH + 2))
pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save('crown2d_pv.png')
print(CW, CH)
