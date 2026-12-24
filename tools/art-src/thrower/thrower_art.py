# 사냥꾼 투척수 아이콘 (12-25) — 원작 사냥꾼 전직 아이콘 문법: 한 빛깔 바탕 + 검은 외곽선의 큼직한 모양, 특성은 같은 그림 + 오른쪽 아래 작은 표식
#  hero_icons 118(전직)·119(투척 슬롯 버튼, 바탕 없음) · talent_icons 420~422.  python3 thrower_art.py [확인그림.png]
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'interfaces') + '/'
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
P = dict(W='ffffff', w='c8ccd4', s='8a92a2', g='ffd24a', G='b8801c', b='9a5a2a', B='6a3a18', y='ffe890', Y='d8a83c', r='e83a3a', R='9c1c24', c='f0e8d8', n='6adc5a', N='2c9030')
BG = '8a4a1e'

# 오른쪽 위로 날아가는 검과 빠르기 줄
SWORD = ["................",
         "...........WWw..",
         "..........WWWs..",
         "..y......WWws...",
         ".y......WWws....",
         "y......WWws.....",
         "......WWws......",
         "..gg.WWws.......",
         "...ggWws........",
         "....ggs.......y.",
         "...bbgg......y..",
         "..bb..gg....y...",
         ".bb.............",
         "GG.........y....",
         "..........y.....",
         ".........y......"]
MARK = {
 420: ["..nn..", ".n..n.", "n....n", "nnn..n", "nn..n.", "n.nn.."],       # 돌아오는 화살표
 421: ["..g...", ".ggg..", "ggggg.", "..g...", "..g...", "..g..."],       # 위 화살표 (강화)
 422: ["..c...", "..c...", ".WWw..", "WrrrR.", "WrrrR.", ".RRR.."],       # 물약
}

def cells(rows): return {(x, y): P[k] for y, r in enumerate(rows) for x, k in enumerate(r) if k != '.'}

def draw(im, px, lines=()):
    for (x, y) in px:
        if px[(x, y)] in lines: continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in px and 0 <= q[0] < 16 and 0 <= q[1] < 16: im.putpixel(q, (0, 0, 0, 255))
    for q, c in px.items(): im.putpixel(q, hx(c))
    return im

def base(bg=True):
    im = Image.new('RGBA', (16, 16), hx(BG) if bg else (0, 0, 0, 0))
    return draw(im, cells(SWORD), (P['y'],))

def talent(k):
    im = base(); m = cells(MARK[k]); m = {(x + 9, y + 9): c for (x, y), c in m.items()}
    for y in range(8, 16):
        for x in range(8, 16):
            if im.getpixel((x, y))[:3] == hx(P['y'])[:3]: im.putpixel((x, y), hx(BG))     # 표식 자리의 빠르기 줄은 지움
    return draw(im, m)

def main(pv=None):
    h = Image.open(A + 'hero_icons.png').convert('RGBA'); t = Image.open(A + 'talent_icons.png').convert('RGBA')
    out = [(h, 118, 8, base()), (h, 119, 8, base(False))] + [(t, k, 32, talent(k)) for k in MARK]
    for sh, k, n, im in out:
        x, y = k % n * 16, k // n * 16; sh.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); sh.alpha_composite(im, (x, y))
    h.save(A + 'hero_icons.png'); t.save(A + 'talent_icons.png')
    if pv:
        S = Image.new('RGBA', (18 * 8 * len(out), 18 * 8), (60, 56, 64, 255))
        for i, (_, _, _, im) in enumerate(out): S.alpha_composite(im.resize((128, 128), 0), (i * 144 + 8, 8))
        S.save(pv)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
