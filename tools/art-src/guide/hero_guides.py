# GPT에게 영웅 인게임 도트를 다시 뽑게 할 때 붙이는 가이드 그림
#  guide1_기준_뱀파이어.png : 뱀파이어의 소개 일러스트 → 인게임 64x64 도트 (크기·비율·자세·도트 밀도 기준선)
#  guide2_<영웅>.png         : 그 영웅의 소개 일러스트(디자인 원본) · 지금 인게임 도트(고칠 대상) · 뱀파이어 기준을 같은 눈금으로 나란히
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), '../../../core/src/main/assets')
OUT = '/tmp/guides'
os.makedirs(OUT, exist_ok=True)
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(sz, bold=True): return ImageFont.truetype(FB if bold else FR, sz, index=1)
BG = (34, 32, 40); PANEL = (52, 50, 62); TXT = (236, 234, 240); SUB = (178, 176, 190)
LINE = {'top': (255, 110, 110), 'eye': (110, 200, 255), 'chin': (255, 210, 90), 'feet': (130, 230, 130)}
# 뱀파이어 기준 (64칸 좌표)
V = {'top': 7, 'eye': 25, 'chin': 29, 'feet': 63}
# 소개 일러스트에서 인물이 있는 부분 (800x450 기준)
CROP = {'vampire': (270, 0, 520, 450), 'tamer': (270, 0, 530, 450), 'magic_knight': (250, 10, 550, 450), 'gambler': (215, 20, 520, 450)}
NAME = {'vampire': '뱀파이어', 'tamer': '테이머', 'magic_knight': '마법 기사', 'gambler': '도박사'}

def sprite(n):
    return Image.open(f'{ROOT}/sprites/{n}_hd.png').convert('RGBA').crop((0, 0, 64, 64))

def splash(n, h):
    s = Image.open(f'{ROOT}/splashes/{n}.png').convert('RGB').crop(CROP[n])
    return s.resize((round(s.width * h / s.height), h), Image.LANCZOS)

def big(spr, k, guides=True, grid=True, lines=V):
    """k배 확대 + 8칸 눈금 + 기준선"""
    S = 64 * k
    im = Image.new('RGBA', (S, S), (196, 196, 206, 255))
    d = ImageDraw.Draw(im)
    for i in range(0, 64, 2):   # 바둑판 (투명 표시)
        for j in range(0, 64, 2):
            if (i + j) // 2 % 2: d.rectangle((i * k, j * k, (i + 2) * k - 1, (j + 2) * k - 1), fill=(210, 210, 220, 255))
    im.alpha_composite(spr.resize((S, S), Image.NEAREST))
    d = ImageDraw.Draw(im)
    if grid:
        for i in range(0, 65, 8):
            c = (90, 90, 110, 160)
            d.line([(i * k, 0), (i * k, S)], fill=c); d.line([(0, i * k), (S, i * k)], fill=c)
    if guides:
        for key, y in lines.items():
            yy = S - 5 if key == 'feet' else y * k
            for x in range(0, S, 10): d.line([(x, yy), (x + 5, yy)], fill=LINE[key] + (255,), width=3)
    d.rectangle((0, 0, S - 1, S - 1), outline=(20, 20, 26, 255), width=2)
    return im

def label(d, xy, text, sz=24, col=TXT, bold=True, anchor='la'):
    d.text(xy, text, font=font(sz, bold), fill=col, anchor=anchor)

def legend(d, x, y, items, sz=20):
    for key, text in items:
        d.line([(x, y + sz // 2 + 2), (x + 34, y + sz // 2 + 2)], fill=LINE[key], width=4)
        label(d, (x + 44, y), text, sz, TXT, False); y += sz + 12
    return y

# ── 가이드 1: 기준 (뱀파이어) ──
def guide1():
    W, H = 1600, 900
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    label(d, (40, 26), '기준: 뱀파이어 — 소개 일러스트 → 인게임 도트 (64×64)', 36)
    label(d, (40, 78), '모든 영웅의 인게임 그림은 이 크기·비율·자세·도트 밀도를 따릅니다.', 22, SUB, False)
    sp = splash('vampire', 640)
    im.paste(sp, (40, 130)); label(d, (40 + sp.width // 2, 784), '① 소개 일러스트 (디자인)', 22, anchor='ma')
    # 화살표
    ax = 40 + sp.width + 30
    d.polygon([(ax, 440), (ax + 60, 440), (ax + 60, 420), (ax + 100, 450), (ax + 60, 480), (ax + 60, 460), (ax, 460)], fill=(200, 200, 215))
    k = 10
    bx = ax + 130
    b = big(sprite('vampire'), k)
    im.paste(b, (bx, 130), b); label(d, (bx + 320, 784), '② 인게임 도트 (10배 확대, 눈금 8칸)', 22, anchor='ma')
    # 실제 크기
    rx = bx + 640 + 40
    s1 = sprite('vampire')
    tile = Image.new('RGBA', (64, 64), (196, 196, 206, 255)); tile.alpha_composite(s1)
    im.paste(tile, (rx, 130)); label(d, (rx, 200), '실제 크기', 18, SUB, False)
    t2 = tile.resize((128, 128), Image.NEAREST); im.paste(t2, (rx, 230)); label(d, (rx, 362), '2배', 18, SUB, False)
    y = legend(d, rx, 410, [('top', '머리 꼭대기: 위에서 7칸'), ('eye', '눈: 25칸'), ('chin', '턱: 29칸'), ('feet', '발바닥: 63칸 (맨 아래)')], 18)
    notes = ['· 키 약 57칸, 머리(꼭대기~턱)가 키의 약 40%',
             '· 정면(살짝 3/4), 두 발로 똑바로 선 자세',
             '· 팔은 몸 옆, 소품은 허리 높이에서',
             '· 1칸짜리 짙은 테두리, 흐림·번짐 없음',
             '· 재질마다 3~4단 음영, 빛은 왼쪽 위',
             '· 배경 투명, 그림자·글자 없음']
    y += 10
    for t in notes:
        label(d, (rx, y), t, 17, TXT, False); y += 28
    im.save(f'{OUT}/guide1_기준_뱀파이어.png')

# ── 가이드 2: 영웅별 ──
PROBLEM = {
    'tamer': ['캡슐을 든 손이 머리 옆까지 올라가 소개 그림 자세와 비슷함 → 팔을 내리고 캡슐은 허리 높이',
              '몸 가로폭이 좁고 작아 보임 (뱀파이어 대비) → 같은 키·덩치로'],
    'magic_knight': ['64칸 안에서 키가 49칸으로 작음 (머리 꼭대기 14칸) → 7칸부터 시작해 57칸 키로',
                     '몸에 붙은 푸른 마법 불꽃이 몸 윤곽을 흐림 → 이펙트 없이 몸만'],
    'gambler': ['GPT 그림을 줄여 만든 도트라 점이 지저분하고 얼굴이 뭉개짐 → 깔끔한 도트로',
                '모자 리본이 왼쪽으로 크게 튀어나옴 → 모자 장식은 머리 위에 모아서'],
}
KEEP = {
    'tamer': '주황 단발, 노란 눈, 고글 달린 베이지 캡, 베이지 트렌치코트, 흰 셔츠·빨간 넥타이, 큰 배낭(침낭 말이), 랜턴, 갈색 장갑, 푸른 빛 캡슐, 검은 치마, 갈색 부츠',
    'magic_knight': '하늘빛 단발, 보라 눈, 검은 리본, 검은 망토(금테), 흰 프릴 블라우스·치마, 검은 리본 타이, 검은 롱부츠(금 장식)',
    'gambler': '검은 실크해트(초록 장미·리본), 긴 검은 머리, 뾰족 귀, 초록 눈, 흰 블라우스·초록 리본 타이, 금 버클 코르셋, 금테 검은 코트(초록 안감), 초록 체크 치마, 검은 스타킹, 트럼프 카드',
}
def guide2(n):
    W, H = 1600, 900
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    label(d, (40, 26), f'{NAME[n]} — 인게임 도트 다시 그리기 가이드', 36)
    label(d, (40, 78), '③의 크기·비율·자세·도트 밀도로, ①의 디자인을 그대로 옮겨 그립니다. ②는 지금 그림(고칠 대상).', 22, SUB, False)
    sp = splash(n, 560)
    im.paste(sp, (40, 130)); label(d, (40 + sp.width // 2, 700), '① 디자인 원본', 22, anchor='ma')
    k = 8
    x2 = 40 + sp.width + 40
    b2 = big(sprite(n), k); im.paste(b2, (x2, 130), b2); label(d, (x2 + 256, 652), '② 지금 인게임 도트', 22, anchor='ma')
    x3 = x2 + 512 + 30
    b3 = big(sprite('vampire'), k); im.paste(b3, (x3, 130), b3); label(d, (x3 + 256, 652), '③ 기준 (뱀파이어)', 22, anchor='ma')
    legend(d, x2, 690, [('top', '머리 꼭대기 7칸'), ('eye', '눈 25칸')], 18)
    legend(d, x2 + 260, 690, [('chin', '턱 29칸'), ('feet', '발바닥 63칸')], 18)
    y = 770
    label(d, (40, y), '고칠 점', 22, (255, 200, 120)); y += 34
    for t in PROBLEM[n]:
        label(d, (40, y), '· ' + t, 18, TXT, False); y += 28
    label(d, (40, y + 4), '유지할 디자인: ' + KEEP[n], 16, SUB, False)
    im.save(f'{OUT}/guide2_{NAME[n].replace(" ", "")}.png')

if __name__ == '__main__':
    guide1()
    for n in ('tamer', 'magic_knight', 'gambler'): guide2(n)
    print(os.listdir(OUT))

# ── 가이드 2(한 장에 셋): 하루 첨부 한도가 2장이라 세 영웅을 한 장에 ──
SHORT = {
    'tamer': ['캡슐은 허리 높이로 내림', '뱀파이어와 같은 키·덩치'],
    'magic_knight': ['키 49칸 → 7칸부터 57칸 키로', '몸 둘레 마법 불꽃 없이'],
    'gambler': ['점·얼굴을 깔끔하게', '모자 리본은 머리 위로 모음', '카드는 허리 옆에 쥔 손'],
}
def guide2_all():
    W, H = 1600, 900
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    label(d, (40, 22), '테이머 · 마법 기사 · 도박사 — 디자인 원본(위)과 지금 인게임 도트(아래, 고칠 대상)', 30)
    label(d, (40, 66), '세 명 모두 첫 번째 이미지(뱀파이어)의 크기·비율·자세·도트 밀도로 다시 그립니다. 디자인은 위의 일러스트를 따릅니다.', 19, SUB, False)
    colw = (W - 80) // 3
    for i, n in enumerate(('tamer', 'magic_knight', 'gambler')):
        x0 = 40 + i * colw
        d.rectangle((x0 + 6, 104, x0 + colw - 10, H - 20), fill=PANEL)
        label(d, (x0 + colw // 2, 112), f'{i + 1}. {NAME[n]}', 26, anchor='ma')
        sp = splash(n, 330)
        if sp.width > colw - 40:
            sp = sp.resize((colw - 40, round(sp.height * (colw - 40) / sp.width)), Image.LANCZOS)
        im.paste(sp, (x0 + (colw - sp.width) // 2, 152))
        k = 4
        b = big(sprite(n), k)
        bx = x0 + 22; by = 152 + 330 + 12
        im.paste(b, (bx, by), b)
        label(d, (bx + 256 + 14, by), '지금 그림', 18, SUB, False)
        label(d, (bx + 256 + 14, by + 26), '(고칠 대상)', 16, SUB, False)
        y = by + 256 + 14
        for t in SHORT[n]:
            label(d, (bx, y), '· ' + t, 18, TXT, False); y += 30
    im.save(f'{OUT}/guide2_세영웅.png')

if __name__ == '__main__':
    guide2_all()
