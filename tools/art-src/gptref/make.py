# GPT에게 넘길 수정 광맥 타일 참고 이미지와 배치 입력 시트
from PIL import Image, ImageDraw, ImageFont

SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_caves_crystal.png'
CUR = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/tiles_crystal_vein.png'
OUT = '/home/claude/work/gptref/'
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(n): return ImageFont.truetype(FONT, n, index=1)
MAG = (255, 0, 255, 255)
BG = (30, 28, 34, 255)
WHITE = (240, 240, 240, 255)
GREY = (170, 170, 180, 255)

orig = Image.open(SRC).convert('RGBA')
cur = Image.open(CUR).convert('RGBA')
def t(i, s=orig): return s.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def obj(raised, over, s=orig):
    im = Image.new('RGBA', (16, 32), (0, 0, 0, 0))
    im.alpha_composite(t(over, s), (0, 0)); im.alpha_composite(t(raised, s), (0, 16))
    return im
def on(im, bg):
    b = Image.new('RGBA', im.size, bg); b.alpha_composite(im); return b
def up(im, k): return im.resize((im.width * k, im.height * k), Image.NEAREST)

def text(d, xy, s, n=22, fill=WHITE, anchor='la'):
    d.text(xy, s, font=font(n), fill=fill, anchor=anchor)

# ─────────────── 참고 1: 원작 광산 타일 역할표 ───────────────
def ref_roles():
    K = 6
    sections = [
        ('벽면 (벽 칸의 앞면, 0~3줄은 벽 윗단)', [(80, '기본 벽'), (96, '다른 무늬 벽'), (84, '금맥 벽 → 수정맥 벽'), (100, '금맥 벽 2 → 수정맥 벽 2'),
                                         (88, '문 위 벽'), (92, '책장'), (108, '책장 2')]),
        ('바닥', [(0, '기본 바닥'), (6, '흔한 변형'), (12, '드문 변형'), (1, '자갈 → 결정 더께'), (7, '자갈 2 → 결정 더께 2'),
                (2, '이끼(풀) → 결정 싹'), (8, '이끼 2 → 결정 싹 2'), (4, '철판(특수 바닥) → 결정판'), (10, '철판 2 → 결정판 2')]),
        ('낭떠러지 단면', [(25, '바닥 가장자리'), (26, '특수 바닥 가장자리'), (27, '벽 가장자리')]),
        ('바닥 시설', [(16, '입구 사다리'), (22, '입구 사다리 2'), (17, '출구 구멍'), (18, '우물'), (19, '빈 우물'), (20, '받침대')]),
    ]
    objects = [((122, 234), '버섯 덤불 → 결정 덤불'), ((125, 237), '버섯 덤불 2 → 결정 덤불 2'), ((123, 235), '밟힌 덤불 → 부서진 결정'),
               ((126, 238), '밟힌 덤불 2'), ((128, 240), '석상'), ((129, 241), '특수 석상 → 수정 석상'), ((121, 233), '방책'),
               ((132, 244), '원작 수정 (그대로 씀)')]
    W = 1600
    cell = 16 * K
    colw = 200
    H = 60
    for name, items in sections:
        rows = (len(items) + 6) // 7
        H += 46 + rows * (cell + 56)
    H += 46 + 32 * K + 60 + 30
    im = Image.new('RGBA', (W, H), BG); d = ImageDraw.Draw(im)
    text(d, (24, 14), '참고 1 · 원작 광산 타일과 수정 광맥에서의 역할 (원작 픽셀 그대로 6배 확대)', 28)
    y = 60
    for name, items in sections:
        text(d, (24, y), name, 24, (150, 200, 255, 255)); y += 40
        for k, (i, lab) in enumerate(items):
            cx = 24 + (k % 7) * (colw + 22); cy = y + (k // 7) * (cell + 56)
            im.alpha_composite(up(on(t(i), MAG), K), (cx, cy))
            text(d, (cx, cy + cell + 6), lab, 18, WHITE)
        y += ((len(items) + 6) // 7) * (cell + 56) + 6
    text(d, (24, y), '사물 (아래 16줄은 제 칸, 위 16줄은 윗칸에 걸침 · 자주색 = 투명)', 24, (150, 200, 255, 255)); y += 40
    for k, ((r, o), lab) in enumerate(objects):
        cx = 24 + k * (colw - 6)
        im.alpha_composite(up(on(obj(r, o), MAG), K), (cx, y))
        for line, s in enumerate(lab.split(' → ')):
            text(d, (cx, y + 32 * K + 6 + line * 22), s if line == 0 else '→ ' + s, 17, WHITE)
    im.save(OUT + 'ref1_원작광산_타일역할.png')

# ─────────────── 참고 2: 원작 수정 스프라이트와 색 ───────────────
def hx(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
PAL = [
    ('수정 파랑 (주색)', ['b2f2ff', '9becfc', '66b3ff', '586edb', '4f62c4']),
    ('수정 파랑 그늘 (바닥·덩어리용)', ['39468d', '293366', '1c2347']),
    ('수정 초록 (포인트)', ['99ff34', '7bf700', '2ee62e', '00b33b', '02a437']),
    ('수정 빨강 (포인트)', ['ffc34d', 'febc39', 'ff7f00', 'b31e00', 'a01b00']),
    ('광산 바위', ['958d89', '86817e', '6a6662', '5f5b59', '555250']),
    ('광산 바닥', ['302c2a', '2c2927', '292423', '23211f']),
    ('수정 밑 그늘', ['100e0d', '030303']),
    ('투명 표시', ['ff00ff']),
]
def ref_crystal():
    K = 12
    W, H = 1600, 1000
    im = Image.new('RGBA', (W, H), BG); d = ImageDraw.Draw(im)
    text(d, (24, 14), '참고 2 · 원작 수정 채굴 퀘스트의 수정 (이 그림체와 색을 기준으로)', 28)
    x = 24
    for (r, o, lab) in ((132, 244, '푸른 수정'), (133, 244, '푸른 수정 2'), (134, 245, '초록 수정'), (136, 246, '붉은 수정')):
        im.alpha_composite(up(on(obj(r, o), MAG), K), (x, 64))
        text(d, (x, 64 + 32 * K + 8), lab, 20)
        x += 16 * K + 24
    # 그림체 설명
    tx = x + 10
    notes = ['· 빛은 왼쪽 위에서 옴', '· 결정 기둥은 왼쪽 면이 가장 밝고', '  가운데 → 오른쪽으로 갈수록 어두움', '· 끝은 한 점에서 벌어지는 뾰족한 모양',
             '· 몸통은 줄마다 밝은 칸이 번갈아 결이 보임', '· 굵은 기둥 하나 + 비스듬한 곁가지 + 자잘한 조각', '· 밑동엔 검은 그늘 몇 칸',
             '· 외곽선(검은 테두리) 없음', '· 흐림·빛 번짐 효과 없이 칸 단위 색만']
    for n, s in enumerate(notes): text(d, (tx, 70 + n * 34), s, 21)
    y = 64 + 32 * K + 50
    text(d, (24, y), '색 (이 색들 위주로, 필요하면 사이 색만 조금 추가)', 24, (150, 200, 255, 255)); y += 44
    for n, (lab, cols) in enumerate(PAL):
        cx = 24 + (n % 2) * 780; cy = y + (n // 2) * 92
        text(d, (cx, cy), lab, 19)
        for k, c in enumerate(cols):
            d.rectangle([cx + k * 140, cy + 28, cx + k * 140 + 60, cy + 70], fill=hx(c))
            text(d, (cx + k * 140 + 66, cy + 40), '#' + c, 16, GREY)
    im.save(OUT + 'ref2_원작수정_색.png')

# ─────────────── 참고 3: 현재 버전 (방 모의 화면) ───────────────
def ref_current():
    room = Image.open('/home/claude/work/cv16/crystal_vein_preview3.png').convert('RGBA')
    W = room.width; H = room.height + 70
    im = Image.new('RGBA', (W, H), BG); d = ImageDraw.Draw(im)
    text(d, (20, 14), '참고 3 · 지금 게임에 들어간 수정 광맥 (개선 대상 · 방 하나를 3배로 그린 모의 화면)', 26)
    im.alpha_composite(room, (0, 70))
    im.save(OUT + 'ref3_현재버전_모의화면.png')

# ─────────────── 참고 4: 타일 구조 ───────────────
def ref_anatomy():
    K = 10
    W, H = 1600, 1040
    im = Image.new('RGBA', (W, H), BG); d = ImageDraw.Draw(im)
    text(d, (24, 14), '참고 4 · 타일이 게임에서 쓰이는 방식', 28)
    # (가) 벽면
    x0, y0 = 24, 80
    text(d, (x0, y0 - 6), '(가) 벽면 한 칸 (16×16)', 22, (150, 200, 255, 255))
    im.alpha_composite(up(t(80), K), (x0, y0 + 30))
    d.rectangle([x0 + 16 * K + 8, y0 + 30, x0 + 16 * K + 14, y0 + 30 + 4 * K], fill=(255, 210, 90, 255))
    text(d, (x0 + 16 * K + 22, y0 + 30), '0~3줄: 벽 윗단 (밝은 테)', 18)
    d.rectangle([x0 + 16 * K + 8, y0 + 30 + 4 * K + 4, x0 + 16 * K + 14, y0 + 30 + 16 * K], fill=(120, 200, 255, 255))
    text(d, (x0 + 16 * K + 22, y0 + 30 + 4 * K + 6), '4~15줄: 벽 앞면', 18)
    text(d, (x0 + 16 * K + 22, y0 + 30 + 4 * K + 34), '맨 아래줄 바로 밑이 바닥', 18, GREY)
    # (나) 가로 이어 붙이기
    x1 = 640
    text(d, (x1, y0 - 6), '(나) 벽면은 가로로 끝없이 이어 붙음 → 좌우 가장자리가 자연스럽게 이어져야 함', 22, (150, 200, 255, 255))
    strip = Image.new('RGBA', (16 * 5, 16), (0, 0, 0, 0))
    for k, i in enumerate((80, 96, 84, 80, 96)): strip.alpha_composite(t(i), (k * 16, 0))
    im.alpha_composite(up(strip, K), (x1, y0 + 30))
    for k in range(1, 5): d.line([x1 + k * 16 * K, y0 + 30, x1 + k * 16 * K, y0 + 30 + 16 * K], fill=(255, 255, 255, 90), width=1)
    text(d, (x1, y0 + 30 + 16 * K + 8), '기본 벽 · 다른 무늬 벽 · 금맥 벽이 아무 순서로나 붙음 (흰 선 = 칸 경계, 실제로는 없음)', 18, GREY)
    # (다) 바닥 3×3
    y1 = 400
    text(d, (x0, y1 - 6), '(다) 바닥은 상하좌우로 섞여 깔림', 22, (150, 200, 255, 255))
    text(d, (x0, y1 + 22), '기본 47.5% · 흔한 변형 47.5% · 드문 변형 5% → 경계가 보이면 안 됨', 18, GREY)
    grid = Image.new('RGBA', (16 * 4, 16 * 3), (0, 0, 0, 0))
    import random
    rnd = random.Random(4)
    for gy in range(3):
        for gx in range(4):
            r = rnd.random(); i = 12 if r < .05 else 6 if r < .52 else 0
            grid.alpha_composite(t(i), (gx * 16, gy * 16))
    im.alpha_composite(up(grid, 6), (x0, y1 + 56))
    # (라) 사물
    x2 = 640
    text(d, (x2, y1 - 6), '(라) 사물 칸: 아래 16줄은 제 칸(바닥 포함), 위 16줄은 윗칸 위에 겹쳐 그려짐', 22, (150, 200, 255, 255))
    for k, (r, o) in enumerate(((122, 234), (128, 240), (132, 244))):
        o_im = up(on(obj(r, o), MAG), 8)
        im.alpha_composite(o_im, (x2 + k * 180, y1 + 30))
        d.line([x2 + k * 180, y1 + 30 + 16 * 8, x2 + k * 180 + 16 * 8, y1 + 30 + 16 * 8], fill=(255, 255, 255, 255), width=2)
    text(d, (x2, y1 + 30 + 32 * 8 + 8), '흰 선 위 = 윗칸에 걸치는 부분 (자주색은 투명), 흰 선 아래 = 사물이 선 칸', 18, GREY)
    # (마) 빛
    y2 = 800
    text(d, (x0, y2), '(마) 공통 규칙', 22, (150, 200, 255, 255))
    rules = ['· 한 칸 = 16×16 픽셀. 입력 시트에서는 한 픽셀이 16×16 (사물 시트는 12×12) 크기의 정사각형 덩어리로 확대되어 있음',
             '· 빛은 왼쪽 위에서. 원작처럼 외곽선 없이 명암만으로 형태를 냄',
             '· 흐림, 부드러운 그라데이션, 빛 번짐 효과 금지. 빛 번짐은 수정 둘레 1~2칸 색을 푸르스름하게 바꾸는 식으로만',
             '· 자주색(#FF00FF)은 투명. 칸 사이 자주색 여백과 빈 칸은 그대로 둠']
    for n, s in enumerate(rules): text(d, (x0, y2 + 40 + n * 34), s, 19)
    im.save(OUT + 'ref4_타일구조.png')

# ─────────────── 배치 입력 시트 ───────────────
def batch(name, slots, K, gutter, size=(1536, 1024), cols=None, obj_slots=False):
    """slots: 타일 번호 또는 (raised, overhang). 자주색 바탕에 원작 그림을 칸 크기 그대로 확대해 배치"""
    W, H = size
    sw, sh = 16 * K, (32 if obj_slots else 16) * K
    n = len(slots)
    cols = cols or n
    rows = (n + cols - 1) // cols
    gw = cols * sw + (cols - 1) * gutter
    gh = rows * sh + (rows - 1) * gutter
    ox, oy = (W - gw) // 2, (H - gh) // 2
    im = Image.new('RGBA', (W, H), MAG)
    boxes = []
    for k, s in enumerate(slots):
        if s is None: continue
        x = ox + (k % cols) * (sw + gutter); y = oy + (k // cols) * (sh + gutter)
        tile_im = obj(*s) if obj_slots else t(s)
        im.alpha_composite(up(on(tile_im, MAG), K), (x, y))
        boxes.append((k, x, y, sw, sh))
    im.save(OUT + name)
    return boxes

ref_roles(); ref_crystal(); ref_current(); ref_anatomy()
B1 = batch('batch1_벽면_입력.png', [80, 96, 84, 100, 88, 92, 108, None], 16, 64, cols=4)
B2 = batch('batch2_바닥_입력.png', [0, 6, 12, 1, 7, 2, 8, 4, 10, 25, 26, 27], 16, 48, cols=4)
B3 = batch('batch3_바닥시설_입력.png', [16, 22, 17, 18, 19, 20], 16, 64, cols=3)
B4 = batch('batch4_사물_입력.png', [(122, 234), (125, 237), (123, 235), (126, 238), (128, 240), (129, 241), (121, 233)], 12, 24, obj_slots=True)
import json
json.dump({'b1': B1, 'b2': B2, 'b3': B3, 'b4': B4}, open(OUT + 'slots.json', 'w'))
print('ok')
