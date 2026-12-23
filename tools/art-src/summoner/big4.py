# 진화형 4성 1배 도트 4: 슬라임 대왕·빙하·화산·심연 — 원작 슬라임 짜임(짙은 외곽선 한 줄 + 반투명 몸 + 비스듬한 빛)을 크게, 얹는 것은 px3 손도트
from big import *
from slimes2 import PAL, put
def dome(w, h):
    m = {}
    for r in range(h):
        t = (r+.5)/h; k = (1-(1-min(1, t/.86))**2.3)**.56; ww = max(6, R(w*k/2)*2)
        if h > 8: ww -= {h-1: 4, h-2: 2}.get(r, 0)      # 바닥 모서리를 둥글게
        elif r == h-1: ww = w-2
        for x in range(-ww//2, ww//2): m[(x, r-h+1)] = 1
    return m
class Slime(Beast):
    scale = '1f'
    """spec: 몸 (너비, 높이), 몸속 inner(그림 겹 격자), 위 top(격자, 중심 x, 몸 꼭대기에서 아래로 겹치는 칸), face(격자, 꼭대기에서 떨어진 칸)"""
    def __init__(s, name, pal, W, H, mat, fix, back=None, top=None, inner=(), face=None, shell=None, blink=None, open_=None, deco=None, glow='q', lift=1):
        m = dict(px3.LIB); m.update(mat); f = dict(px3.FIX); f.update(fix)
        for k in fix: m.pop(k, None)
        s.name, s.pal, s.w, s.h, s.back, s.top, s.inner, s.face, s.shell, s.blink, s.open, s.deco = name, PAL[pal], W, H, back, top, inner, face, shell, blink or {}, open_, deco
        s.spec = dict(mat=m, fix=f, glow=glow)
    def lay(s, im, grid, x, y, sub=None, rel=None):
        c = parse(grid, x, y)
        if sub: c = {p: sub.get(v, v) for p, v in c.items()}
        im.alpha_composite(px3.render(c, s.spec, im.width, im.height))
    def frame(s, kind, i, n, Wd=96, Hd=84):
        # 원작 동작: 숨쉬기, 통통 뛰기, 뛰어올라 덮치기, 납작해지며 쓰러짐
        dw, dh, up, lean = {'idle': ((0, 0, 0), (0, 0, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 0, 0)), 'run': ((0, 0, 0), (2, -2, 0), (-2, 2, 0), (-4, 3, 3), (-4, 3, 5), (-2, 2, 3), (2, -2, 0), (0, 0, 0)),
            'atk': ((2, -2, 0), (-2, 2, 2), (-4, 3, 7), (4, -4, 0), (2, -2, 0), (0, 0, 0)), 'die': ((2, -3, 0), (4, -6, 0), (4, -9, 0), (6, -11, 0), (6, -13, 0), (6, -14, 0)),
            'spec': ((0, 0, 0), (2, -1, 0), (2, -2, 0), (0, 1, 0), (-2, 2, 0), (0, 0, 0), (2, -1, 0), (0, 1, 0), (-2, 1, 0), (0, 0, 0))}[kind][i]+((-1, -2, 2, 4, 2, 0)[i] if kind == 'atk' else 0,)
        w, h = s.w+dw, max(4, s.h+dh); im = Image.new('RGBA', (Wd, Hd)); cx, bot = 48+lean, 74-up*1; m = dome(w, h); top = bot-h+1; al = (255, 255, 235, 200, 150, 100)[i] if kind == 'die' else 255
        k = i/n; sink = 0 if kind != 'die' else (0, 1, 2, 3, 4, 5)[i]
        if s.back: s.lay(im, *s.back(s, cx, top+sink, kind, i, k))
        line, fill, li = s.pal
        body = Image.new('RGBA', im.size)
        for (x, r) in m:
            X, Y = cx+x, bot+r; e = any((x+a, r+b) not in m for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); v = (r+h)/h
            if e: put(body, X, Y, line+(255,)); continue
            c = fill[:3]; q = 1.0 if v < .5 else .88 if v < .78 else .74
            if (x+r) % 2 and (abs(v-.5) < .04 or abs(v-.78) < .04): q -= .07
            if not any((x+a, r+b) not in m for a, b in ((0, -2), (-1, -1), (-2, 0))) or v > .6: pass
            else: c = tuple(R(a*.6+b*.4) for a, b in zip(fill[:3], li))      # 왼쪽 위 안쪽 테두리 빛
            put(body, X, Y, tuple(R(z*q) for z in c)+(min(255, fill[3]+45),))
        im.alpha_composite(body)
        jig = R(1.2*sn(k*(1 if kind == 'idle' else 2)))
        for g, x, y, a in s.inner:                               # 몸속: 몸빛과 섞어 잠긴 듯이
            if h < y+6: continue
            l = Image.new('RGBA', im.size); s.lay(l, g, cx+x, bot-y+(jig if x % 2 else -jig)); l.putalpha(l.getchannel('A').point(lambda z: R(z*a)))
            msk = Image.new('L', im.size)
            for (xx, r) in m:
                if all((xx+p, r+q) in m for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))): msk.putpixel((cx+xx, bot+r), 255)
            im.paste(Image.alpha_composite(im, l), (0, 0), msk)
        if s.shell: s.lay(im, *s.shell(s, cx, top, bot, w, h, kind, i))
        if li and not s.shell:
            for a, b in ((-w//4-1, 3), (-w//4, 2), (-w//4+1, 2), (-w//4-2, 4), (-w//4-3, 6)): 
                if h > 10: put(im, cx+a, top+b, li+(255,))
        shut = kind == 'die' or (kind == 'idle' and i == 5)
        if s.face and h > 7:
            g, dy = (s.open or s.face) if (kind == 'atk' and i in (2, 3)) or (kind == 'spec' and 3 <= i <= 6) else s.face
            s.lay(im, g, cx-len(g[0])//2, top+max(1, dy+dh//2-(2 if kind == 'die' else 0)), s.blink if shut else None)
        if s.top: g, dy = s.top; s.lay(im, g, cx-len(g[0])//2, top-len(g)+dy+sink)
        if s.deco: s.deco(s, im, cx, top, bot, kind, i)
        if al < 255: im.putalpha(im.getchannel('A').point(lambda v: v*al//255))
        return im
    def frames(s): return [s.frame(k, i, n) for k, n in (('idle', 6), ('run', 8), ('atk', 6), ('die', 6), ('spec', 10)) for i in range(n)]

KING = Slime('slime_king', 'green', 32, 19, {'R': ((196, 44, 60), 'cloth'), 'f': ((228, 230, 242), 'fur light'), 'y': ((206, 146, 48),), 'S': ((224, 220, 196),)}, {'o': (90, 170, 255), 'r': (240, 70, 90), 'K': (10, 34, 16), 'x': (255, 255, 255), 'k': (60, 60, 50)},
    top=([
"..Y......Y......Y..", "..YY....YYY....YY..", "Y.YY..Y.YYY.Y..YY.Y", "YYYYY.YYYYYYY.YYYYY", ".YYYYYYYYYYYYYYYYY.", ".YRYYrYYYoYYYrYYRY.", ".YYYYYYYoooYYYYYYY.", ".yyyyyyyyoyyyyyyyy.", ".fffffffffffffffff.", "..fffffffffffffff.."], 2),
    inner=((["..I..", "..I..", "..I..", "..I..", "..I..", "YYYYY", "..W..", "..W.."], 6, 11, .62), (["WWWWW", "WYYYW", "WYYYW", ".WYW.", "..W.."], -12, 9, .62), ([".SSS.", "SkSkS", "SSSSS", ".SkS."], -3, 6, .7), (["YY", "YY"], 1, 4, .7), (["YY", "YY"], 12, 5, .7), (["YY", "YY"], -7, 3, .7)),
    face=(["KK....KK", "Kx....Kx", "KK....KK", "KK....KK"], 5), blink={'x': 'K'})
KING.blink = {'x': 'K'}
ICEM = {'I': ((150, 214, 255), 'shine'), 'J': ((98, 168, 236), 'shine'), 'w': ((224, 236, 250), 'light')}
def crystals(spec, cx, top, kind, i, k):
    g = [
"..............I..............", ".............III.............", ".......I.....III.....I.......", "......III...IIJJI...III......", "......IIJ...IIJJI...IIJ......", "......IIJ..IIIJJI..IIIJ......",
"..I...IIJJ.IIIJJI..IIJJ...I..", ".III..IIJJ.IIIJJII.IIJJ..III.", ".IIJ..IIIJ.IIIJJJI.IIJJ..IIJ.", ".IIJJ.IIIJJIIIJJJIIIIJ..IIIJ.", "..IIJ..IIJJIIIJJJIIIJJ..IIJ..", "..IIJJ.IIJJIIIJJJIIIJJ.IIJJ..", "...IIJJIIJJIIIJJJIIIJJIIIJ...", "...IIIJIIIJIIIJJJIIIJJIIJJ...", "....IIJIIIJIIIJJJIIIJIIIJ....", "....IIIJIIJIIIJJJIIIJIIJ....."]
    return g, cx-14, top-12+(1 if kind == 'run' and i in (3, 4, 5) else 0)
def snowcap(s, cx, top, bot, w, h, kind, i):
    m = dome(w, h); g = {}
    for (x, r) in m:
        v = r+h-1; d = (3, 5, 4, 3, 6, 4, 3, 5, 3, 4, 7, 4)[(x+48) % 12] if h > 9 else 2
        if v < d: g[(cx+x, bot+r)] = 'w'
    xs = [p[0] for p in g]; ys = [p[1] for p in g]
    return [''.join(g.get((x, y), '.') for x in range(min(xs), max(xs)+1)) for y in range(min(ys), max(ys)+1)], min(xs), min(ys)
GLAC = Slime('slime_glacier', 'blue', 32, 19, ICEM, {'e': (170, 246, 255), 'K': (8, 30, 72), 'x': (255, 255, 255)}, back=crystals, shell=snowcap, inner=((["x.x.x", ".xxx.", "xxxxx", ".xxx.", "x.x.x"], -13, 8, .85), (["x.x", ".x.", "x.x"], 10, 5, .85), (["x.x", ".x.", "x.x"], -1, 4, .85)),
    face=(["KKK......KKK", "KeeK....KeeK", ".KKK....KKK."], 9), blink={'e': 'J'})
def volc_shell(s, cx, top, bot, w, h, kind, i):
    # 바위 산: 분화구에서 흘러내리는 용암. 납작해지면 같이 낮아짐
    H = max(5, h+6); g = {}
    for r in range(H-3):
        v = r/(H-3); hw = 5+(w/2-5)*(v**1.25); edge = (0, 1, 2, 1, 0, 2, 3, 1)
        for x in range(-int(hw), int(hw)+1):
            if r > H-3-4+edge[(x+40) % 8]*1.2: continue
            g[(cx+x, bot-H+1+r)] = 'S' if (x*7+r*3) % 23 else 's'
    lv = [(-3, 0), (-3, 1), (-4, 2), (-4, 3), (-5, 4), (-4, 5), (-4, 6), (-5, 7), (-6, 8), (-6, 9), (-6, 10), (-7, 11), (1, 0), (1, 1), (0, 2), (1, 3), (1, 4), (1, 5), (4, 0), (4, 1), (5, 2), (6, 3), (6, 4), (7, 5), (8, 6), (8, 7), (8, 8), (9, 9), (10, 10), (10, 11), (10, 12)]
    for x, r in lv:
        for d in (0, 1):
            p = (cx+x+d, bot-H+1+r)
            if p in g: g[p] = 'q' if (r+i) % 4 else 'Q'
    for x in range(-4, 5): g[(cx+x, bot-H+1)] = 'Q' if abs(x) < 3 else 'q'
    xs = [p[0] for p in g]; ys = [p[1] for p in g]
    return [''.join(g.get((x, y), '.') for x in range(min(xs), max(xs)+1)) for y in range(min(ys), max(ys)+1)], min(xs), min(ys)
FL = [["....q....", "..q.qq...", "..qqqq.q.", ".qqQQqqq.", ".qQQQQqq.", "qqQxxQQq."], ["...q.....", "...qq..q.", ".q.qqq.q.", ".qqQQqqq.", ".qQQQQQq.", ".qQxxQQqq"], [".....q...", ".q..qq...", ".qq.qqq..", ".qqqQQqq.", ".qQQQQqq.", "qqQQxxQq."]]
def volc_deco(s, im, cx, top, bot, kind, i):
    H = im.height; t = min(y for y in range(H) for x in range(cx-3, cx+4) if im.getpixel((x, y))[3])
    f = FL[i % 3]; big = kind in ('spec', 'atk') and 2 <= i <= 6
    if kind == 'die' and i > 1: return
    # 연기 → 불꽃 → 불티
    sm = [["..kk..", ".kkkk.", "kkkkk.", ".kkkkk"], [".kk...", "kkkkk.", ".kkkkk", "..kkk."]][i % 2]; s.lay(im, sm, cx-6+i % 2, t-11-(2 if big else 0)); s.lay(im, sm, cx+1-i % 2, t-9-(2 if big else 0))
    s.lay(im, f, cx-4, t-5)
    if big: s.lay(im, f, cx-4, t-8)
    for a, b in ((-8, 3), (7, 5), (-5, 9), (9, 1), (3, 12)): put(im, cx+a, t-b-(i*2 % 5)-(3 if big else 0), (255, 196, 80, 255))
VOLC = Slime('slime_volcano', 'red', 32, 18, {'S': ((116, 88, 82), 'stone'), 's': ((80, 58, 60),), 'k': ((120, 112, 124),)}, {'q': (255, 116, 32), 'Q': (255, 206, 84), 'x': (255, 250, 214), 'e': (255, 214, 90), 'K': (40, 18, 22)}, shell=volc_shell, inner=(),
    face=(["KKK......KKK", "KeeKK..KKeeK", ".KeeK..KeeK.", "..KKK..KKK.."], 6), blink={'e': 's'}, deco=volc_deco, glow='qQx')
def tent(spec, cx, top, kind, i, k):
    a = [["pp................................pp", "pTp..............................pTp", ".TT..............................TT.", ".TTT............................TTT.", "..TT............................TT..", "..TTT..........................TTT..", "...TPT........................TPT...", "...TTTT......................TTTT...", "....TPTT....................TTPT....", "....TTTTT..................TTTTT....", ".....TTPTT................TTPTT.....", "......TTTTT..............TTTTT......", ".......TTTTT............TTTTT......."],
         [".pp..............................pp.", "pTT..............................TTp", "pTT..............................TTp", ".TT..............................TT.", ".TTT............................TTT.", "..TTT..........................TTT..", "..TPT..........................TPT..", "...TTTT......................TTTT...", "....TPTT....................TTPT....", "....TTTTT..................TTTTT....", ".....TTPTT................TTPTT.....", "......TTTTT..............TTTTT......", ".......TTTTT............TTTTT......."]][(i//2) % 2]
    return a, cx-18, top-7
AB_FACE = ["......rr....KKKK....rr......", ".....rRxr..KpppxK..rRxr.....", ".rr..rRRr.KpppKKpK.rRRr..rr.", ".rx...rr..KpppKKpK..rr...rx.", "...........KppppK...........", "............KKKK............", "...KKKKKKKKKKKKKKKKKKKKKK...", "...KtKtttKttKttKttKtttKtK...", "...KKqqtqqqtqqqqtqqqtqqKK...", "....KqtqqttqqttqqttqqtqK....", ".....KKKtttKttttKtttKKK.....", "........KKKKKKKKKKKK........"]
AB_OPEN = AB_FACE[:6]+["..KKKKKKKKKKKKKKKKKKKKKKKK..", "..KtKtttKttKttKttKttKtttKtK.", "..KqqqtqqqtqqqqqtqqqtqqqqqK.", "..KqqqqQQQQQQQQQQQQQqqqqqK..", "...KqqqqQQQQQQQQQQQqqqqqK...", "...KqtqqqtqqqtqqqtqqqtqqK...", "....KKtttKtttKtttKtttKKK....", "......KKKKKKKKKKKKKKKK......"]
ABYS = Slime('slime_abyss', 'black', 34, 21, {'T': ((92, 70, 140), 'shine'), 'P': ((206, 110, 236),), 't': ((236, 232, 224),)}, {'p': (190, 90, 246), 'x': (255, 240, 255), 'K': (12, 6, 22), 'r': (150, 20, 60), 'R': (250, 84, 110), 'q': (110, 34, 160), 'Q': (214, 120, 255)}, back=tent,
    face=(AB_FACE, 4), open_=(AB_OPEN, 3), blink={'p': 'T', 'x': 'T', 'R': 'r'}, glow='')
ALL = None
def everything():
    import big1, big2, big3
    return [KING, GLAC, VOLC, ABYS, big1.FENRIR, big1.MOON, big1.MOUNT, big1.BASIL, big2.GOB, big2.MUSH, big2.DRAG, big2.FROG, big3.QUEEN, big3.EARTH, big3.TREE, big3.AURORA]
if __name__ == '__main__':
    # python3 big4.py write [이름…] : 게임 파일로 / 없으면 /home/claude/work/big 에 확인 그림
    a = sys.argv[1:]; L = [b for b in everything() if not [x for x in a if x != 'write'] or b.name in a]
    if 'write' in a:
        for b in L: print(b.name, sheet(b)[1])
    else: stand(L, '/home/claude/work/big_all.png', k=6); contact(L[:8], '/home/claude/work/bc1.png'); contact(L[8:], '/home/claude/work/bc2.png')
