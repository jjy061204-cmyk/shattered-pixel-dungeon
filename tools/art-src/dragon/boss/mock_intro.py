# 25층 고룡 입장 컷씬 확인 그림: 횃불이 켜지기 전 · 절반 · 다 켜지고 포효 (게임을 돌리지 않고 어림으로)
#  python3 mock_intro.py 출력.png
import sys, os, math
sys.argv = [sys.argv[0], '/tmp/_mock_empty.png', 'empty'] + sys.argv[1:]
OUT = sys.argv[3] if len(sys.argv) > 3 else '/tmp/mock_intro.png'
import mock_boss as mb
from PIL import Image, ImageDraw, ImageFilter, ImageFont

A = mb.A
TORCH = Image.open(A + 'environment/custom_tiles/dragon_torch.png').convert('RGBA')
# 자바 DragonBossLevel.TORCHES 와 같은 차례 (x, y, 기둥?, 켜지는 물결)
TORCHES = []
for k, y in enumerate((23, 19, 15, 11, 7)):
    TORCHES += [(1, y, True, k), (29, y, True, k)]
for k, x in enumerate((3, 6, 9, 12)):
    TORCHES += [(x, 2, False, 5 + k), (30 - x, 2, False, 5 + k)]

def scene(lit_wave, dragon_frame, hero=(15, 24), fog=True):
    im = mb.im.copy()
    # 횃불
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for (x, y, post, w) in TORCHES:
        on = w <= lit_wave
        idx = (3 if on else 2) if post else (1 if on else 0)
        im.alpha_composite(TORCH.crop((idx * 16, 0, idx * 16 + 16, 32)), (x * 16, y * 16 - 16))
        if on:
            cx, cy = x * 16 + 8, (y * 16 - 10) if post else (y * 16 + 4)
            for r in range(18, 0, -3):
                gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 190, 110, int(4 + (18 - r) * 1.2)))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(3)))
    fl = ImageDraw.Draw(im)
    for (x, y, post, w) in TORCHES:
        if w <= lit_wave:
            cx, cy = x * 16 + 8, (y * 16 - 12) if post else (y * 16 + 2)
            for dy, wdt, col in ((0, 3, (255, 140, 40)), (-2, 2, (255, 200, 80)), (-4, 1, (255, 240, 180))):
                fl.rectangle([cx - wdt, cy + dy - 1, cx + wdt - 1, cy + dy], fill=col)
    # 고룡
    mb.im = im
    mb.dragon(15, 14, dragon_frame, 1)
    mb.put_hero(*hero)
    im = mb.im
    # 시야: 영웅 둘레 8칸 + 켜진 횃불 둘레 5칸만 보이고 나머지는 어둡게
    if fog:
        dark = Image.new('RGBA', im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dark)
        lits = [(x, y) for (x, y, p, w) in TORCHES if w <= lit_wave]
        for cy in range(mb.H):
            for cx in range(mb.W):
                seen = math.hypot(cx - hero[0], cy - hero[1]) <= 8
                if lit_wave >= 8: seen = seen or cy <= 25
                else: seen = seen or any(math.hypot(cx - lx, cy - ly) <= 5 for lx, ly in lits)
                if not seen: dd.rectangle([cx * 16, cy * 16, cx * 16 + 15, cy * 16 + 15], fill=(8, 6, 10, 170))
        im = Image.alpha_composite(im, dark)
    return im

def main():
    a = scene(-1, 68)
    b = scene(4, 70)
    c = scene(8, 78)
    w, h = a.size
    crop = (0, 0, w, 27 * 16)
    a, b, c = (x.crop(crop) for x in (a, b, c))
    out = Image.new('RGBA', (a.width * 3 + 20, a.height + 24), (20, 18, 24, 255))
    d = ImageDraw.Draw(out)
    for i, (img, t) in enumerate(((a, '1. 들어서면: 어둠 속에 잠든 고룡'), (b, '2. 입구 쪽부터 횃불이 켜짐'), (c, '3. 다 켜지면 포효'))):
        out.alpha_composite(img, (i * (a.width + 10), 24))
        d.text((i * (a.width + 10) + 4, 4), t, fill=(255, 255, 255), font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 14))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save(OUT)
    print('saved', OUT)

if __name__ == '__main__':
    main()

# ── 움직이는 확인 그림: python3 mock_intro.py 출력.png gif → 출력.gif (자바 DragonIntro 시간표를 흉내)
WAVE0, GAP = 0.6, 0.28
T_WAKE = WAVE0 + GAP * 8 + 0.5
T_ROAR = T_WAKE + 0.75
T_END = T_ROAR + 1.75 + 0.7
ROAR = [76, 77, 78, 79, 78, 79, 78, 79, 78, 79, 80, 81]

def dragon_frame(t):
    if t < T_WAKE: return [68, 69, 70, 71][int(t * 2) % 4]
    if t < T_ROAR: return [72, 73, 74, 75][min(3, int((t - T_WAKE) * 6))]
    k = int((t - T_ROAR) * 7)
    if k < len(ROAR): return ROAR[k]
    return int((t - T_ROAR - len(ROAR) / 7) * 6) % 8

def gif(path):
    import random
    random.seed(3)
    frames = []
    t = 0.0
    while t < T_END + 0.6:
        wave = -1
        while wave + 1 < 9 and t >= WAVE0 + (wave + 1) * GAP: wave += 1
        img = scene(wave, dragon_frame(t), fog=True)
        if t >= T_ROAR and t < T_ROAR + 1.6:
            # 포효 흔들림
            dx = random.randint(-4, 4); dy = random.randint(-3, 3)
            img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy))
        frames.append(img.crop((0, 0, img.width, 27 * 16)).convert('RGB').resize((img.width * 5 // 4, 27 * 16 * 5 // 4), Image.NEAREST).quantize(160, method=Image.Quantize.MEDIANCUT))
        t += 0.1
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=100, loop=0)
    print('saved', path, len(frames))

if __name__ == '__main__' and len(sys.argv) > 4 and sys.argv[4] == 'gif':
    gif(OUT.replace('.png', '.gif'))
