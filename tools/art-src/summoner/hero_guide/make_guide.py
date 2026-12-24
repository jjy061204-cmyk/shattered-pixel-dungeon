# 소환사 영웅(검은 후드 로브) GPT 참고 그림 두 장: 1 캔버스 규격(64x64칸, 한 칸 16px, 민무늬 회색 덩어리 = 크기 기준), 2 그림체 기준(완성된 5성 셋)
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '../../../../core/src/main/assets/')
C = 16; F = lambda s: ImageFont.truetype(os.path.join(A, 'fonts/pixel_font.ttf') if not os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
g = Image.new('RGB', (1024, 1024), (226, 226, 230)); d = ImageDraw.Draw(g)
# 크기만 알려 주는 민무늬 덩어리 (테이머 그림자를 쓰면 모자·코트 모양이 따라올 수 있어 뺌 — 사용자: 테이머 원본과 아예 다른 느낌)
for y in range(3, 61):
    if y < 25: w = 11.5 * max(0, 1 - ((y - 14) / 11.5) ** 2) ** .5
    else: w = 8 + (y - 25) * 9.5 / 35
    for x in range(64):
        if abs(x + .5 - 32) <= w: d.rectangle([x * C, y * C, x * C + C - 1, y * C + C - 1], fill=(176, 178, 188))
for i in range(65): d.line([(i * C, 0), (i * C, 1024)], fill=(196, 196, 204) if i % 8 else (150, 150, 165)); d.line([(0, i * C), (1024, i * C)], fill=(196, 196, 204) if i % 8 else (150, 150, 165))
R = (210, 40, 40); B = (10, 3, 53, 60)
d.rectangle([B[0] * C, B[1] * C, (B[2] + 1) * C, (B[3] + 1) * C], outline=R, width=3)
d.text((B[0] * C, 12), '64 x 64 cells, 1 cell = 16px.  Red box: x 10-53, y 3-60', font=F(22), fill=R)
d.text((B[0] * C, 61 * C + 10), 'bottom line = robe hem (y=60).  Gray shape = size only', font=F(22), fill=(70, 70, 80))
g.save(os.path.join(H, '첨부1_캔버스규격.png'))
s = Image.new('RGB', (1800, 700), (255, 0, 255))
for i, n in enumerate(('lunaris', 'elysia', 'astrea')):
    im = Image.open(os.path.join(H, f'../gpt_legends/{n}_src.png')).convert('RGB'); w, h = im.size
    im = im.crop((int(w * .22), int(h * .2), int(w * .82), int(h * .88))); im = im.resize((600, int(600 * im.size[1] / im.size[0])), Image.LANCZOS); s.paste(im.crop((0, 0, 600, 700)), (600 * i, 0))
s.save(os.path.join(H, '첨부2_그림체기준.png'))
