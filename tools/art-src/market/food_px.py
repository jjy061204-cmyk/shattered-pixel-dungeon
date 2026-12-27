# 현대 도시 음식·편의점 상품 도트, 원작식 (12-28, 사용자 요청: 퀄리티는 높이되 원작 녹픽던과 비슷한 방식은 유지)
#  원작 아이템의 규칙 그대로 — 1배 굵기, 몸은 14x14칸 안, 둘레에 검정 40% 외곽선 한 겹(대각선까지),
#  안쪽에 검은 윤곽선을 긋지 않음, 재질마다 서너 단의 평평한 빛깔, 빛은 왼쪽 위. 디더·번짐·그라데이션 없음
#  g(이름, 글자 격자, 빛깔=바꿀 것) — 글자는 PAL의 재질. 같은 모양은 틀(can·carton·bag…)에 빛깔과 딱지만 바꿔 씀
from PIL import Image
PAL = dict(
 W='#ffffff', w='#ece6d6', v='#cdc4b0', u='#a0937c',                      # 흰 것 (원작 비상식량 천의 빛깔 쪽)
 M='#e2e4e6', m='#b8bcc0', n='#888e94', N='#5c6268',                      # 쇠·회색
 A='#ecc06c', B='#d69a4c', C='#b87440', D='#8c5530', E='#5c3620',         # 빵·껍질 (원작 파이)
 F='#ffd070', G='#eca438', H='#c87a24', I='#94501a',                      # 튀김
 R='#e04949', r='#b02c30', S='#ff9080', T='#741a20',                      # 빨강 (원작 고기)
 L='#a4dc54', l='#62b022', K='#3f8a12', k='#245c14',                      # 초록
 Y='#fff08a', y='#ffd42a', Z='#dca010', z='#a06a08',                      # 노랑
 O='#ffb454', o='#f58220', P='#c4560e',                                   # 주황
 p='#ffc8d8', q='#f494b0', Q='#cc5c84', x='#8c3054',                      # 분홍
 V='#c8a4f0', U='#8c5ccc', t='#5a3494',                                   # 보라
 b='#c0e8fc', c='#6cb6ec', d='#3278c4', e='#1e4884',                      # 파랑
 g='#a87444', h='#7c4a2a', i='#522e1a', j='#301a0e',                      # 갈색
 f='#54745a', a='#3a5440', s='#263a2c')                                   # 김
ICON = {}
hx = lambda c: tuple(int(c[k:k+2], 16) for k in (1, 3, 5)) + ((int(c[7:9], 16),) if len(c) > 7 else (255,))
def rows(t): return [r.strip() for r in t.strip('\n').split('\n')]
def over(base, top, x=0, y=0):
    """격자 위에 격자를 얹음 ('.'은 비침)"""
    B = [list(r) for r in (base if isinstance(base, list) else rows(base))]; w = max(map(len, B)); B = [r + ['.'] * (w - len(r)) for r in B]
    for j, r in enumerate(top if isinstance(top, list) else rows(top)):
        for i, ch in enumerate(r):
            if ch != '.' and 0 <= y+j < len(B) and 0 <= x+i < w: B[y+j][x+i] = '.' if ch == '_' else ch
    return [''.join(r) for r in B]
def draw(grid, **pal):
    G = grid if isinstance(grid, list) else rows(grid); P = {**PAL, **pal}; w = max(map(len, G)); h = len(G)
    im = Image.new('RGBA', (w + 2, h + 2), (0, 0, 0, 0)); px = im.load(); on = set()
    for y, r in enumerate(G):
        for x, ch in enumerate(r):
            if ch != '.': px[x+1, y+1] = hx(P[ch]); on.add((x+1, y+1))
    for (x, y) in on:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (x+dx, y+dy) not in on: px[x+dx, y+dy] = (0, 0, 0, 102)
    return im
def g(name, grid, **pal):
    G = grid if isinstance(grid, list) else rows(grid)
    assert max(map(len, G)) <= 14 and len(G) <= 14, (name, max(map(len, G)), len(G))
    ICON[name] = draw(G, **pal)
def sheet(names=None, cols=14, z=6, bg=(150, 140, 125)):
    names = names or list(ICON); r = (len(names) + cols - 1) // cols; o = Image.new('RGBA', (cols*18*z, r*18*z), bg + (255,))
    for i, n in enumerate(names):
        im = ICON[n]; o.alpha_composite(im.resize((im.width*z, im.height*z), 0), ((i % cols)*18*z + (18-im.width)*z//2, (i//cols)*18*z + (18-im.height)*z//2))
    return o.convert('RGB')
