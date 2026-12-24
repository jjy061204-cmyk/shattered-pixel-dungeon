# 영혼의 마법궁 (12-25, 사용자 요청 '기존 영혼의 활을 크고 멋있게') — 변형하지 않은 영혼의 활이 30레벨에 진화한 모습
#  원작 활과 같은 자세(시위가 왼쪽 아래, 활대가 오른쪽 위)·같은 도트 굵기·같은 반투명 검은 외곽선으로 21x21에 크게 찍음 (다른 물건은 16x16)
#  sprites/items_hd.png 셋째 줄 여덟 칸: 활(핵과 시위의 빛이 숨 쉬듯 흐름) · 넷째 줄 네 칸: 마법 화살. 게임에서는 줄이지 않고 1배로 그림 (ItemSpriteSheet.HD의 '보이는 크기')
#  python3 arcane_bow.py [확인그림.png]
import os, sys, math
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
hx = lambda s, a=255: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
N = 20
# 활대 위쪽 절반만 그리고(x+y<=19) 오른쪽 위 대각선으로 접어 아래쪽을 만듦
HALF = [
 ".yg......w..........",
 ".gGw..w..wv.........",
 "..wwvvwv.wiv.....y..",
 "....pviiwviv.g..g...",
 "......ppiiivgGcc....",
 "........pppigccW....",
 "...........ppcc.....",
]
PAL = {'w': 'dfe6ff', 'v': '9aa4f0', 'i': '5a5cc8', 'p': '34307c', 'g': 'ffd86a', 'G': 'b8802c', 'y': 'fff0b0', 'c': '4ff0ff', 'C': '1f9fd0', 'W': 'ffffff'}
LOW = {'w': 'b4bcf0', 'v': '7a80d8', 'i': '4848ac', 'p': '282464', 'g': 'e0b048', 'G': '94601c', 'y': 'ffe08a', 'c': '38c8ec', 'C': '1f80b8', 'W': 'ffffff'}      # 아래쪽 활대는 한 단 그늘
def mix(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)

def bow(f, n=8):
    im = Image.new('RGBA', (N + 1, N + 1)); px = {}
    for y, r in enumerate(HALF):
        for x, k in enumerate(r):
            if k == '.' or x + y > N - 1: continue
            px[(x, y)] = hx(PAL[k])
            m = (N - 1 - y, N - 1 - x)
            if m != (x, y): px[m] = hx(LOW[k])
    ph = f / n * 2 * math.pi; b = .5 + .5 * math.cos(ph)
    # 핵: 빛이 숨 쉼
    for (x, y), base in {(14, 5): 1., (13, 5): .6, (14, 4): .72, (14, 6): .42, (15, 5): .5, (13, 4): .35, (15, 4): .45, (15, 6): .2, (13, 6): .15}.items():
        px[(x, y)] = mix(hx('1a84d0'), hx('ffffff'), min(1, base * (.6 + .4 * b)))
    # 활대 곁을 떠도는 작은 빛 둘 (번갈아 반짝임)
    for q, o in (((13, 1), 0), ((18, 6), .5)):
        k = max(0, math.cos(2 * math.pi * (f / n - o)))
        if k > .3: px[q] = mix(hx('2f8fd8'), hx('d8ffff'), k)
    # 시위: 활 끝에서 끝까지, 밝은 토막 하나가 흘러감
    st = [(i, i) for i in range(2, 18)]
    for j, (x, y) in enumerate(st):
        d = abs(((j / len(st)) - f / n + .5) % 1 - .5); c = mix(hx('2fc4e8'), hx('f0ffff'), max(0, 1 - d * 5))
        px.setdefault((x, y), c[:3] + (210,))
    px = {(x, y + 1): c for (x, y), c in px.items()}                   # 위·오른쪽 날에도 외곽선이 들어갈 자리
    for q, c in px.items(): im.putpixel(q, c)
    for (x, y) in px:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if 0 <= q[0] <= N and 0 <= q[1] <= N and im.getpixel(q)[3] == 0 and im.getpixel((x, y))[3] == 255: im.putpixel(q, (8, 6, 24, 130))
    return im

# 화살은 이펙트와 같은 맑고 비치는 푸른빛 (글자마다 빛깔과 불투명도 — 촉의 심지만 또렷하게)
LIGHT = {'W': ('ecfcff', 245), 'c': ('4cd0ff', 215), 'C': ('1c90ff', 185), 'w': ('9cecff', 200), 'v': ('3cbcff', 150)}
def arrow(f, n=4):
    # 대각선(오른쪽 위로 날아감). a = 그림 끝에서 뒤로 간 거리, p = 축에서 벗어난 거리. 3판: 눈에 띄는 건 명중 쪽이므로 화살은 짧고 날렵한 빛살 하나로 (그림 한가운데가 화살 한가운데)
    im = Image.new('RGBA', (N, N))
    for y in range(N):
        for x in range(N):
            a = ((N - 1 - x) + y) / 2 - 2; p = (x + y - (N - 1)) / 2; q = abs(p); k = None
            if a < 0: continue
            if a <= 5 and q <= (a * .6 if a < 2.6 else (5.2 - a) * .6): k = 'W' if q <= .5 and a < 4 else ('c' if p <= 0 else 'C')      # 촉
            elif 3 < a < 15.5 and q <= .5: k = 'w' if p <= 0 else 'c'                                                                     # 대
            elif 11.5 <= a <= 15 and .5 < q <= (a - 11) * .5: k = 'v'                                                                     # 깃
            if not k: continue
            t = 1 - a / 15.5; d = abs((t - f / n + .5) % 1 - .5); col, al = LIGHT[k]; c = mix(hx(col), hx('ffffff'), max(0, .45 - d * 2.2))
            im.putpixel((x, y), c[:3] + (int(al * (1 if a < 7 else max(.3, 1 - (a - 7) * .085))),))
    return im

def main(pv=None):
    p = A + 'sprites/items_hd.png'; it = Image.open(p).convert('RGBA'); out = Image.new('RGBA', (256, 128)); out.paste(it.crop((0, 0, 256, 64)))
    bows = [bow(f) for f in range(8)]; arr = [arrow(f) for f in range(4)]
    for i, b in enumerate(bows): out.paste(b, (i * 32, 64))
    for i, b in enumerate(arr): out.paste(b, (i * 32, 96))
    out.save(p)
    if pv:
        S = 10; ref = Image.open(A + 'sprites/items.png').convert('RGBA').crop((0, 144, 16, 160)); cells = [ref] + bows[::2] + arr[:2]
        w = Image.new('RGBA', (len(cells) * 24 * S, 24 * S), (84, 80, 72, 255))
        for i, c in enumerate(cells): b = c.resize((c.width * S, c.height * S), 0); w.alpha_composite(b, (i * 24 * S + 2 * S, 2 * S))
        w.save(pv)
if __name__ == '__main__': main(*sys.argv[1:2])
