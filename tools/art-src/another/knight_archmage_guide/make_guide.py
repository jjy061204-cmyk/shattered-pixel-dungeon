# 기사단장·마도사·대마법사 게임 안 그림 GPT 참고 그림 두 장: 1 캔버스 규격(64x64칸, 한 칸 16px, 민무늬 회색 덩어리 = 크기 기준), 2 그림체 기준(5성 셋 + 소환사)
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, '../../summoner/')
C = 16; F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
g = Image.new('RGB', (1024, 1024), (226, 226, 230)); d = ImageDraw.Draw(g)
def half(y):   # 머리(3~24) · 몸통과 팔(25~46) · 다리(47~60): 옷차림은 알려 주지 않는 덩어리
    if y < 25: return 10.5 * max(0, 1 - ((y - 14) / 11) ** 2) ** .5
    if y < 47: return 11.5 - abs(y - 31) * .12
    return 8.5
for y in range(3, 61):
    w = half(y)
    for x in range(64):
        if abs(x + .5 - 32) <= w: d.rectangle([x * C, y * C, x * C + C - 1, y * C + C - 1], fill=(176, 178, 188))
for i in range(65):
    c = (196, 196, 204) if i % 8 else (150, 150, 165)
    d.line([(i * C, 0), (i * C, 1024)], fill=c); d.line([(0, i * C), (1024, i * C)], fill=c)
R = (210, 40, 40); B = (6, 3, 57, 60)
d.rectangle([B[0] * C, B[1] * C, (B[2] + 1) * C, (B[3] + 1) * C], outline=R, width=3)
d.text((B[0] * C, 12), '64 x 64 cells, 1 cell = 16px.  Red box: x 6-57, y 3-60', font=F(22), fill=R)
d.text((B[0] * C, 61 * C + 10), 'bottom line = soles (y=60).  Gray shape = size only', font=F(22), fill=(70, 70, 80))
g.save(os.path.join(H, '첨부1_캔버스규격.png'))
s = Image.new('RGB', (2000, 620), (255, 0, 255))
for i, p in enumerate(('gpt_legends/lunaris', 'gpt_legends/astrea', 'gpt_legends/barkan', 'hero_guide/summoner')):
    im = Image.open(os.path.join(S, p + '_src.png')).convert('RGB'); px = im.load(); w, h = im.size
    bg = px[4, 4]; xs = []; ys = []
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            q = px[x, y]
            if sum(abs(q[k] - bg[k]) for k in range(3)) > 120: xs.append(x); ys.append(y)
    im = im.crop((max(0, min(xs) - 8), max(0, min(ys) - 8), min(w, max(xs) + 8), min(h, max(ys) + 8)))
    k = min(480 / im.width, 580 / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    s.paste(im, (500 * i + (500 - im.width) // 2, 600 - im.height))
s.save(os.path.join(H, '첨부2_그림체기준.png'))
