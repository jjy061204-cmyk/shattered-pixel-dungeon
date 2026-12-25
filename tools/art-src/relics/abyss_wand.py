# 나락의 마법 막대 2판 (12-26, 사용자 요청: 이름값을 하는 외형으로): 뿔 돋은 해골이 턱을 벌려 나락을 토해 냄. 글자 격자 손도트, 원작과 같은 굵기로 크게(20x20)
#  items_hd.png 첫 줄 5~8번 칸 (넉 장: 아가리 속 빛과 눈빛이 숨 쉬듯 일렁임, ItemSpriteSheet.HD).  python3 abyss_wand.py [write] [확인.png]
import os, sys
from PIL import Image
P = dict(W='ffffff', w='d9d9d9', l='bfbfbf', d='8a8492', D='5e5868', k='08060c', h='2c2036', H='5c4468', i='8a6c98', v='5a3a7c', a='34204c', b='1a1022', p='f03c68', q='981c48', r='ff3c60', t='f4f0f6', u='7c54a4', s='c02c54', R='ff8ca0')
G = '''..i..............i..
.iH..............Hi.
.Hh..............hH.
.HHh...wwwwww...hHh.
..HHhiwWWWWwwlihHH..
...hHHWWWWwwwwHHh...
.....wWWwwwwwwld....
.....kkWwwwwlkkD....
.....WkkkwwkkklD....
.....wkrkwwkrklD....
.....lwkkddkkwdD....
......lwdkkdwdD.....
......tktkktktD.....
......kkkkkkkkD.....
.....lk123456kD.....
....Hlk789ABCkD.....
...HvdkDEFGHIkD.....
..hvab.tktktD.......
.Hvab...dddD........
.ab.................'''.split('\n')
# 아가리 속 여섯 칸 세 줄 (넉 장): 안으로 빨려드는 소용돌이
M = ['avvvva' 'vqpqva' 'avvvak', 'avuvva' 'vspsva' 'kavvak', 'avvuva' 'vqRsuk' 'avvvak', 'aavvva' 'uspqva' 'avuvak']
EYE = 'rrsr'; DRIP = [(), ((6, 17, 'a'),), ((6, 17, 'v'), (6, 18, 'a')), ((6, 18, 'v'), (6, 19, 'a'))]
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
KEY = '123456789ABCDEFGHI'
def frame(f):
    on = {}
    for y, r in enumerate(G):
        for x, ch in enumerate(r):
            if ch == '.': continue
            if ch in '123456789' or (ch in 'ABCDEFGHI' and 14 <= y <= 16 and 6 < x < 13): ch = M[f][KEY.index(ch)]
            elif ch == 'r': ch = EYE[f]
            on[x, y] = P[ch]
    for x, y, ch in DRIP[f]: on[x, y] = P[ch]
    o = Image.new('RGBA', (20, 20))
    for x, y in on:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = (x + i, y + j)
                if 0 <= q[0] < 20 and 0 <= q[1] < 20 and q not in on: o.putpixel(q, (0, 0, 0, 102))
    for q, c in on.items(): o.putpixel(q, hx(c))
    return o
if __name__ == '__main__':
    fr = [frame(f) for f in range(4)]
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            W = Image.new('RGBA', (22 * 4 + 2, 22), (90, 86, 80, 255)); [W.alpha_composite(i, (1 + k * 22, 1)) for k, i in enumerate(fr)]; W.resize((W.width * 14, W.height * 14), 0).save(a)
    if 'write' in sys.argv:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 3, 'core', 'src', 'main', 'assets', 'sprites', 'items_hd.png'); it = Image.open(p).convert('RGBA')
        for k, i in enumerate(fr): it.paste(Image.new('RGBA', (32, 32)), (128 + k * 32, 0)); it.paste(i, (128 + k * 32, 0))
        it.save(p)
