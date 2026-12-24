# 진화형 4성 1배 도트 4: 슬라임 대왕·빙하·화산·심연 — 원작 슬라임 짜임(짙은 외곽선 한 줄 + 반투명 몸 + 비스듬한 빛)을 크게, 얹는 것은 px3 손도트
from big import *
import slimes2
from slimes2 import PAL, put, liquid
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
    def __init__(s, name, pal, W, H, mat, fix, back=None, top=None, inner=(), face=None, shell=None, blink=None, open_=None, deco=None, glow='q', lift=1, skin=None, puddle=None, flat=False):
        s.skin, s.puddle, s.flat = skin, puddle, flat
        m = dict(px3.LIB); m.update(mat); f = dict(px3.FIX); f.update(fix)
        for k in fix: m.pop(k, None)
        s.name, s.pn, s.pal, s.w, s.h, s.back, s.top, s.inner, s.face, s.shell, s.blink, s.open, s.deco = name, pal, PAL[pal], W, H, back, top, inner, face, shell, blink or {}, open_, deco
        s.spec = dict(mat=m, fix=f, glow=glow)
    def lay(s, im, grid, x, y, sub=None, rel=None):
        c = parse(grid, x, y)
        if sub: c = {p: sub.get(v, v) for p, v in c.items()}
        im.alpha_composite(px3.render(c, s.spec, im.width, im.height))
    def frame(s, kind, i, n, Wd=96, Hd=84):
        # 원작 동작: 숨쉬기, 통통 뛰기, 뛰어올라 덮치기, 납작해지며 쓰러짐
        dw, dh, up, lean = {'idle': ((0, 0, 0), (0, 0, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 0, 0)), 'run': ((0, 0, 0), (2, -2, 0), (-2, 2, 0), (-4, 3, 3), (-4, 3, 5), (-2, 2, 3), (2, -2, 0), (0, 0, 0)),
            'atk': ((2, -2, 0), (-2, 2, 2), (-4, 3, 7), (4, -4, 0), (2, -2, 0), (0, 0, 0)), 'die': ((2, -3, 0), (4, -6, 0), (4, -9, 0), (6, -11, 0), (6, -13, 0), (6, -14, 0)),
            'atk2': ((3, -3, 0), (4, -5, 0), (6, -4, 0), (10, -6, 0), (6, -3, 0), (2, -1, 0)), 'cast': ((2, -2, 0), (-2, 3, 0), (-4, 5, 0), (4, -4, 0), (2, -2, 0), (0, 0, 0)),
            'spec': ((0, 0, 0), (2, -1, 0), (2, -2, 0), (0, 1, 0), (-2, 2, 0), (0, 0, 0), (2, -1, 0), (0, 1, 0), (-2, 1, 0), (0, 0, 0))}[kind][i]+({'atk': (-1, -2, 2, 4, 2, 0), 'atk2': (-1, -3, 5, 9, 5, 1), 'cast': (0, -1, -1, 2, 1, 0)}[kind][i] if kind in ('atk', 'atk2', 'cast') else 0,)
        w, h = s.w+dw, max(4, s.h+dh); im = Image.new('RGBA', (Wd, Hd)); cx, bot = 48+lean, 74-up*1; m = dome(w, h); top = bot-h+1; al = (255, 255, 235, 200, 150, 100)[i] if kind == 'die' else 255
        k = i/n; sink = 0 if kind != 'die' else (0, 1, 2, 3, 4, 5)[i]
        if s.back:
            bk = s.back(s, cx, top+sink, kind, i, k)
            for b0 in (bk if isinstance(bk, list) else [bk]): s.lay(im, *b0)
        li = s.pal[2]; body = Image.new('RGBA', im.size); ph = {'idle': i/6, 'run': i/8, 'spec': i/5}.get(kind, i/6)
        cells = {(cx+x, bot+r): 1 for x, r in m}
        if s.skin: s.skin(s, body, cells, cx, bot, w, h, kind, i, ph)
        else: liquid(body, cells, cx, bot, w, h, s.pn, ph, 240)
        if kind != 'die' or i < 4:                              # 바닥에 번진 웅덩이와 튄 방울
            pc = (slimes2.LIQ[s.pn][1], slimes2.LIQ[s.pn][3], s.pal[0]) if not s.skin else s.puddle
            for q in range(-w//2-1, w//2+1):
                if up == 0 and im.getpixel((cx+q, bot))[3] == 0 and (abs(q) > w//2-4): put(im, cx+q, bot, (pc[0] if (q*3) % 7 else pc[1])+(235,))
            if kind in ('run', 'atk', 'atk2') and up > 0:
                for q, (a, c) in enumerate(((-w//2, 1), (w//2-1, 2), (-w//4, 3), (w//4, 2))): put(im, cx+a+(q % 2), bot+c+min(3, up//2), pc[1]+(255,)); put(im, cx+a+(q % 2), bot+c+1+min(3, up//2), pc[0]+(255,))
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
        shut = kind == 'die' or (kind == 'idle' and i == 5)
        if s.face and h > 7:
            if kind == 'die' and s.flat: s_face = (['KK......KK', '.KKKKKKKK.'], 6)
            g, dy = s_face if kind == 'die' and s.flat else (s.open or s.face) if (kind == 'atk' and i in (2, 3)) or (kind == 'atk2' and i in (1, 2, 3)) or (kind == 'cast' and i in (2, 3, 4)) or (kind == 'spec' and 3 <= i <= 6) else s.face
            fy = top+max(1, dy+dh//2-(2 if kind == 'die' else 0))
            if s.flat:                                          # 외곽선 없이 그대로 (작은 이목구비가 뭉치지 않게)
                for j, r in enumerate(g):
                    for q, ch in enumerate(r):
                        v = s.blink.get(ch, ch) if shut else ch
                        if ch not in '. ' and (cx-len(r)//2+q, fy+j) in cells: put(im, cx-len(r)//2+q, fy+j, tuple(s.spec['fix'][v][:3])+(255,))
            else: s.lay(im, g, cx-len(g[0])//2, fy, s.blink if shut else None)
        if s.top: g, dy = s.top; s.lay(im, g, cx-len(g[0])//2, top-len(g)+dy+sink)
        if s.deco: s.deco(s, im, cx, top, bot, kind, i)
        if al < 255: im.putalpha(im.getchannel('A').point(lambda v: v*al//255))
        return im
    def frames(s): return [s.frame(k, i, n) for k, n in (('idle', 6), ('run', 8), ('atk', 6), ('die', 6), ('spec', 10), ('atk2', 6), ('cast', 6)) for i in range(n)]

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
# ── 화산 슬라임 2판: 녹은 용암 몸(가운데가 하얗게 달아오름) + 떠다니는 검은 암석 판 + 흑요석 뿔 + 타오르는 불꽃 갈기
MAG = [(92, 10, 14), (150, 22, 14), (206, 46, 14), (246, 92, 22), (255, 150, 40), (255, 206, 88), (255, 244, 190)]
def magma(s, im, m, cx, bot, w, h, kind, i, ph):
    N4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); top = bot-h+1
    for (x, y) in m:
        if any((x+a, y+b) not in m for a, b in N4): put(im, x, y, (70, 10, 16, 255)); continue
        u, v = (x-cx+.5)/(w/2), (y-top+.5)/h; r = math.hypot(u*.95, (v-.66)*1.5)
        t = 5.6-r*4.9+.75*math.sin(u*6+v*7+ph*6.283)*math.cos(v*9-u*4)                          # 뜨거운 속에서 바깥으로, 흐르는 물결
        if any((x+a*2, y+b*2) not in m for a, b in N4): t = min(t, 1.6)
        f = math.floor(t); t = f+(1 if t-f > .6 or (t-f > .4 and (x+y) % 2) else 0); put(im, x, y, MAG[max(0, min(6, t))]+(255,))
    # 떠다니는 암석 판: 조각마다 윗빛·바탕·그늘, 둘레는 달아오름
    if h > 8:
        for a, b, g in ((-.62, .40, ["..aab.", ".aabbc", "abbbcc", ".bccc."]), (.60, .36, [".aab..", "aabbc.", "abbbcc", ".bccc.", "..cc.."]), (-.80, .74, [".aab", "abbc", ".cc."]), (.84, .72, ["aab.", "abbc", ".ccc"]), (-.30, .90, ["aabbb", ".bccc"]), (.36, .90, [".aabb", "bbccc"])):
            X, Y = R(cx+a*w/2-2), R(top+b*h-1+.8*math.sin((ph+a)*6.283))
            for j, row in enumerate(g):
                for k, ch in enumerate(row):
                    if ch != '.' and (X+k, Y+j) in m:
                        put(im, X+k, Y+j, {'a': (140, 104, 98), 'b': (84, 58, 62), 'c': (46, 30, 40)}[ch]+(255,))
def mane(s, cx, top, kind, i, k):
    """불꽃 갈기: 혀 여덟이 저마다 흔들리며 솟음 (바깥 주황 → 안쪽 노랑 → 흰빛)"""
    c = {}; hot = kind in ('spec', 'cast', 'atk2', 'atk') and 1 <= i <= 6; ph = i*(1/6 if kind != 'run' else 1/8)
    for q, (bx, L, r0) in enumerate(((-12, 9, 2.6), (-8.5, 14, 3.2), (-4.5, 12, 3.2), (0, 18, 4.0), (4.5, 13, 3.2), (8.5, 15, 3.2), (12, 9, 2.6))):
        L = L*(1+.16*math.sin((ph*2+q*.37)*6.283))+(4 if hot else 0)
        for st in range(33):
            t = st/32; x = bx*(1+.18*t)+1.7*math.sin(t*4.4+(ph+q*.29)*6.283)*t; y = 5-L*t; r = r0*(1-t)**.75
            for a in range(-5, 6):
                for b in range(-2, 3):
                    d = math.hypot(a, b*1.2)
                    if d <= r+.25:
                        v = 'x' if d < r*.30 and t < .35 else 'Q' if d < r*.62 and t < .72 else 'q'; p = (R(cx+x+a), R(top+y+b))
                        if 'qQx'.index(v) >= 'qQx'.index(c.get(p, 'q')): c[p] = v
    xs = [p[0] for p in c]; ys = [p[1] for p in c]
    return [''.join(c.get((x, y), '.') for x in range(min(xs), max(xs)+1)) for y in range(min(ys), max(ys)+1)], min(xs), min(ys)
CROWN = ["S......................S", "SS....................SS", "SSs..................sSS", ".SSs................sSS.", ".SSSs....s..ss..s..sSSS.", "..SSSSssSSssSSssSSSSSS..", "....SSSS..SSSS..SSSS...."]
def volc_deco(s, im, cx, top, bot, kind, i):
    if kind == 'die' and i > 2: return
    for q in range(6): put(im, cx+(-13, 12, -9, 9, -5, 15)[q]+((i+q) % 3-1), top-4-((i*3+q*5) % 13), ((255, 196, 80), (255, 130, 40), (255, 240, 180))[q % 3]+(255,))
VOLC = Slime('slime_volcano', 'red', 32, 20, {'S': ((92, 70, 80), 'shine'), 's': ((62, 44, 56),)}, {'q': (255, 110, 30), 'Q': (255, 196, 70), 'x': (255, 250, 214), 'e': (255, 252, 220), 'K': (48, 10, 18), 'm': (255, 224, 120)}, back=mane, top=(CROWN, 4),
    face=(["KK..........KK", ".KKK......KKK.", ".KeeK....KeeK.", "..KeK....KeK..", "..............", "..K........K..", "..KKmKKKKmKK..", "...KKKmmKKK..."], 7),
    open_=(["KK..........KK", ".KKK......KKK.", ".KeeK....KeeK.", "..KeK....KeK..", "..KKKKKKKKKK..", ".KKmKKmmKKmKK.", ".KxxxxxxxxxxK.", ".KKxxxxxxxxKK.", "..KKmKKKKmKK..", "....KKKKKK...."], 6), blink={'e': 'K'}, deco=volc_deco, glow='qQx', skin=magma, flat=True, puddle=((206, 46, 14), (255, 150, 40), (70, 10, 16)))
# ── 심연의 슬라임 2판: 먹빛 액체 속의 밤하늘, 커다란 외눈, 휘감는 촉수, 떠도는 공허 조각
NEB = [(10, 6, 24), (20, 12, 44), (36, 20, 74), (64, 32, 116), (112, 46, 158), (176, 72, 190), (244, 140, 214)]
def galaxy(s, im, m, cx, bot, w, h, kind, i, ph):
    N4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); top = bot-h+1
    for (x, y) in m:
        if any((x+a, y+b) not in m for a, b in N4): put(im, x, y, (8, 4, 18, 255)); continue
        u, v = (x-cx+.5)/(w/2), (y-top+.5)/h; an = math.atan2((v-.5)*1.4, u); r = math.hypot(u, (v-.5)*1.4)
        t = 1.5+3.1*max(0, math.sin(an*2+r*6.0-ph*6.283))*max(0, 1-r*.62)+.8*max(0, 1-r*1.2)      # 소용돌이 은하
        d2 = any((x+a*2, y+b*2) not in m for a, b in N4)
        if d2: t = 3.2 if (u*.75+v*.95 > 1.1) or (u < -.2 and v < .45) else 1.0                  # 젖은 테두리 빛
        f = math.floor(t); t = f+(1 if t-f > .6 or (t-f > .42 and (x+y) % 2) else 0); put(im, x, y, NEB[max(0, min(6, t))]+(255,))
    for q in range(16):                                                                            # 별
        x, y = cx+((q*37+5) % (w-6))-w//2+3, top+3+((q*23+7) % max(1, h-5))
        if (x, y) in m and (x+1, y) in m and (x-1, y) in m and (q+i) % 5: put(im, x, y, ((255, 255, 255), (170, 200, 255), (255, 190, 236))[q % 3]+(255,))
    for a, b in ((-.52, 2), (-.46, 2), (-.40, 2), (-.58, 3), (-.64, 4)):                           # 젖은 반짝임
        x, y = R(cx+a*w/2), top+b+1
        if (x, y) in m and h > 9: put(im, x, y, (216, 190, 255, 255))
def tents(spec, cx, top, kind, i, k):
    """촉수 넷: 저마다 따로 그려 외곽선이 살아 있게. 몸 옆에서 나와 바깥으로 휘었다가 끝이 말림"""
    out = []; ph = {'idle': i/6, 'run': i/8, 'spec': i/5}.get(kind, i/6); reach = {'atk2': (0, -3, 5, 9, 5, 1), 'atk': (0, 2, 3, -2, 0, 0), 'cast': (0, 3, 5, 2, 1, 0)}.get(kind, (0,)*10)[i]
    for sd, bx, by, L, out_, w0, f in ((-1, 5, 5, 15, 5, 2.0, .3), (1, 5, 5, 15, 5, 2.0, .8), (-1, 13, 15, 20, 9, 2.7, 0), (1, 13, 15, 20, 9, 2.7, .5)):
        c = {}; an = 0; x, y = sd*bx, by; ang = -90+sd*38; n = 44; stp = L/n*1.35
        for q in range(n+1):
            t = q/n; wob = 26*math.sin((ph+f)*6.283+t*3.2)*t
            a = math.radians(-90+sd*(46-70*t)+sd*wob*.6 if t < .68 else -90+sd*(46-70*.68)+sd*wob*.6-sd*(t-.68)*560); x += math.cos(a)*stp*(1+reach*.05*(sd > 0)); y += math.sin(a)*stp
            r = w0*(1-t)**.62+.6
            for p in range(-4, 5):
                for z in range(-4, 5):
                    if p*p+z*z <= r*r+.2: c.setdefault((R(cx+x+p), R(top+y+z)), 'T')
            if q % 7 == 3 and t < .8: c[(R(cx+x-sd*(r-.8)), R(top+y+.4))] = 'P'
        xs = [p[0] for p in c]; ys = [p[1] for p in c]
        out.append(([''.join(c.get((x, y), '.') for x in range(min(xs), max(xs)+1)) for y in range(min(ys), max(ys)+1)], min(xs), min(ys)))
    return out
def abys_deco(s, im, cx, top, bot, kind, i):
    if kind == 'die' and i > 2: return
    for q in range(5):                                                                             # 떠도는 공허 조각
        a = (i/6+q/5)*6.283; x, y = R(cx+math.cos(a)*(19+q % 2*2)), R(top+5+math.sin(a)*4-q % 2*3)
        if math.sin(a) < .2 or q % 2: put(im, x, y, (206, 120, 255, 255)); put(im, x+1, y, (120, 60, 190, 255)); put(im, x, y+1, (120, 60, 190, 255))
EYE = ["....KKKKKKKK....", "..KKpppppppppKK.", ".KpppPPPPPPPpppK", "KpppPPQKKQPPPppK", "KwppPQQKKQQPPppK", "KwwpPQQKKQQPPpwK", "KpwpPPQKKQPPPpwK", ".KppppPPPPPppppK", "..KKppppppppKKK.", "....KKKKKKKK...."]
HALF = ["................", "................", "....KKKKKKKK....", "..KKKKKKKKKKKK..", ".KKwpPQKKQPppKK.", "KKKKKKKKKKKKKKKK", ".KKwwpppppwwKK..", "...KKKKKKKKKK..."]
JAW = EYE[:8]+[".KKKppppppppKKK.", "KxKKKKKKKKKKKKxK", "KKxKxKKxKxKKxKKK", ".KqqqqqqqqqqqqK.", "..KxKqxKKxqKxK..", "...KKKKKKKKKK..."]
ABYS = Slime('slime_abyss', 'black', 33, 21, {'T': ((84, 58, 138), 'shine')}, {'P': (226, 96, 232), 'Q': (255, 190, 250), 'p': (140, 60, 196), 'w': (238, 226, 250), 'x': (250, 240, 255), 'K': (10, 4, 20), 'q': (120, 30, 150)}, back=tents,
    face=(EYE, 5), open_=(JAW, 4), blink={'P': 'p', 'Q': 'p', 'w': 'p', 'p': 'K'}, deco=abys_deco, glow='', skin=galaxy, flat=True, puddle=((20, 12, 44), (112, 46, 158), (8, 4, 18)))
ALL = None
def everything():
    import big1, big2, big3
    return [KING, GLAC, VOLC, ABYS, big1.FENRIR, big1.MOON, big1.MOUNT, big1.BASIL, big2.GOB, big2.MUSH, big2.DRAG, big2.FROG, big3.AURORA]      # 요정 여왕은 12-24부터 gem_epics/gem.py (나노바나나 그림)
if __name__ == '__main__':
    # python3 big4.py write [이름…] : 게임 파일로 / 없으면 /home/claude/work/big 에 확인 그림
    a = sys.argv[1:]; L = [b for b in everything() if not [x for x in a if x != 'write'] or b.name in a]
    if 'write' in a:
        for b in L: print(b.name, sheet(b)[1])
    else: stand(L, '/home/claude/work/big_all.png', k=6); contact(L[:8], '/home/claude/work/bc1.png', k=2); contact(L[8:], '/home/claude/work/bc2.png', k=2)
