from PIL import Image, ImageDraw, ImageFont
CUR = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_crystal_vein.png'
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(n): return ImageFont.truetype(FONT, n, index=1)
MAG = (255, 0, 255, 255); BG = (30, 28, 34, 255); W_ = (235, 235, 240, 255); HI = (150, 200, 255, 255)
sh = Image.open(CUR).convert('RGBA')
def t(i): return sh.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def obj(r, o):
    im = Image.new('RGBA', (16, 32), (0, 0, 0, 0)); im.alpha_composite(t(o), (0, 0)); im.alpha_composite(t(r), (0, 16)); return im
def on(im):
    b = Image.new('RGBA', im.size, MAG); b.alpha_composite(im); return b
S = 6; TS = 16 * S; GX = 24
rows = [
    ('벽면 (가로로 이어 붙음 · 맨 위 4픽셀은 벽 윗단)', [(80, '1 기본 벽'), (96, '2 다른 무늬 벽'), (104, '3 이음 벽(왼쪽 수정맥)'), (105, '4 이음 벽(오른쪽)'),
        (106, '5 이음 벽(양쪽)'), (84, '6 수정맥 벽'), (100, '7 수정맥 벽 2'), (88, '8 문 위 벽'), (92, '9 책장')]),
    ('바닥 (상하좌우로 섞여 깔림)', [(0, '10 기본 바닥'), (6, '11 흔한 변형'), (12, '12 드문 변형'), (1, '13 돋아난 수정'), (7, '14 돋아난 수정 2'),
        (2, '15 수정 새싹'), (8, '16 수정 새싹 2'), (4, '17 수정판 바닥'), (10, '18 수정판 바닥 2')]),
    ('수정이 번진 바닥 가장자리 · 낭떠러지', [(138, '19 위쪽에 수정맥'), (139, '20 오른쪽에'), (141, '21 아래쪽에'), (249, '22 왼쪽에'),
        (25, '23 낭떠러지(바닥)'), (26, '24 낭떠러지(수정판)'), (27, '25 낭떠러지(벽)')]),
    ('바닥 시설', [(16, '26 입구 사다리'), (22, '27 입구 사다리 2'), (17, '28 출구 구멍'), (18, '29 우물'), (19, '30 빈 우물'), (20, '31 받침대')]),
]
objs = [((122, 234), '32 수정 덤불'), ((125, 237), '33 수정 덤불 2'), ((123, 235), '34 부서진 덤불'), ((126, 238), '35 부서진 덤불 2'),
        ((128, 240), '36 석상'), ((129, 241), '37 수정 석상'), ((121, 233), '38 방책'), ((132, 244), '39 수정 기둥')]
im = Image.new('RGBA', (1536, 1024 + 360), BG); d = ImageDraw.Draw(im)
d.text((20, 10), '수정 광맥 타일 전체 (지금 게임 그림 · 한 픽셀 = 6×6 · 자주색 = 투명)', font=font(24), fill=W_)
y = 52; colw = 150
for title, items in rows:
    d.text((20, y), title, font=font(19), fill=HI); y += 30
    for k, (i, lab) in enumerate(items):
        x = 20 + k * (colw + 10)
        im.alpha_composite(on(t(i)).resize((TS, TS), Image.NEAREST), (x, y))
        d.text((x, y + TS + 4), lab, font=font(15), fill=W_)
    y += TS + 34
d.text((20, y), '사물 (아래 16픽셀은 선 칸, 위 16픽셀은 윗칸에 겹침)', font=font(19), fill=HI); y += 30
for k, ((r, o), lab) in enumerate(objs):
    x = 20 + k * (colw + 30)
    im.alpha_composite(on(obj(r, o)).resize((TS, 2 * TS), Image.NEAREST), (x, y))
    d.text((x, y + 2 * TS + 4), lab, font=font(15), fill=W_)
y += 2 * TS + 34
im = im.crop((0, 0, 1536, y + 6)); im.save('1_수정광맥_타일전체.png'); print(im.size)
room = Image.open('/home/claude/work/cv16/crystal_vein_v6.png').convert('RGBA')
m = Image.new('RGBA', (room.width + 40, room.height + 70), BG); d = ImageDraw.Draw(m)
d.text((20, 14), '지금 타일로 만든 방 예시 (3배 확대 · 칸 크기 48픽셀)', font=font(24), fill=W_)
m.alpha_composite(room, (20, 56)); m.save('2_수정광맥_맵예시.png'); print(m.size)
