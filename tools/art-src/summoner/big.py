# 진화형 4성 1배 도트 엔진 (12-23 밤): 원작 몬스터처럼 굵은 칸으로 한 칸씩 찍는 큰 몬스터
#  그림 = 겹(layer) 여러 장. 겹마다 재질 글자 격자를 px3로 칠하고 저마다 외곽선을 두른 뒤 포갬 → 겹친 곳도 또렷함
#  동작은 겹을 칸 단위로 옮기기·기울이기(줄마다 한 칸씩 밀기)·돌리기로 만듦. 48장(SummonSprite.Epic 차례): 0-5 대기·6-13 걷기·14-19 공격·20-25 쓰러짐·26-35 특별·36-41 둘째 공격(atk2)·42-47 시전(cast)
import math, os, re, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px3
from px3 import parse
HERE = os.path.dirname(os.path.abspath(__file__)); MAIN = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main')
OUT = os.path.join(MAIN, 'assets', 'sprites', 'summons')
sn = lambda t: math.sin(2*math.pi*t)
def R(v): return int(math.floor(v+.5))
def mirror(rows, w, ox=0):
    """왼쪽 그림(w칸 폭)을 좌우로 뒤집음"""
    return [r.ljust(w, '.')[:w][::-1] for r in rows]
def ellipses(L, W, H, grid=None):
    """(글자, cx, cy, rx, ry) 를 차례로 칠한 격자"""
    g = [list((grid[y] if grid and y < len(grid) else '').ljust(W, '.')) for y in range(H)]
    for ch, cx, cy, rx, ry in L:
        for y in range(H):
            for x in range(W):
                if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1: g[y][x] = ch
    return [''.join(r) for r in g]
# ── 겹 변형 (글자 칸 dict → dict)
def move(c, dx, dy): return {(x+dx, y+dy): v for (x, y), v in c.items()} if dx or dy else c
def shearx(c, k, py, up=True):
    """py 줄에서 멀수록 가로로 밀기 (k: 한 줄마다)"""
    return {(x+R((py-y)*k if (y < py) == up or not up else 0), y): v for (x, y), v in c.items()} if k else c
def sheary(c, k, px, side=-1):
    """px 열에서 side 쪽으로 멀수록 세로로 밀기 (꼬리·날개)"""
    return {(x, y+R(max(0, (x-px)*side)*k)): v for (x, y), v in c.items()} if k else c
def rot(c, a, px, py):
    if not a: return c
    r = math.radians(a); ca, sa = math.cos(r), math.sin(r); xs = [p[0] for p in c]; ys = [p[1] for p in c]; m = int(max(max(abs(x-px) for x in xs), max(abs(y-py) for y in ys))*1.5)+2; o = {}
    for y in range(int(py)-m, int(py)+m+1):
        for x in range(int(px)-m, int(px)+m+1):
            u, v = x-px, y-py; q = (R(u*ca+v*sa+px), R(-u*sa+v*ca+py))
            if q in c: o[(x, y)] = c[q]
    return o
def stretch(c, sx, sy, px, py):
    if sx == 1 and sy == 1: return c
    xs = [p[0] for p in c]; ys = [p[1] for p in c]; o = {}
    for y in range(R(py+(min(ys)-py)*sy)-1, R(py+(max(ys)-py)*sy)+2):
        for x in range(R(px+(min(xs)-px)*sx)-1, R(px+(max(xs)-px)*sx)+2):
            q = (R(px+(x-px)/sx), R(py+(y-py)/sy))
            if q in c: o[(x, y)] = c[q]
    return o
def legs(c, L, t, amp=2, lift=1):
    """다리 상자 L = [(x0, x1, y0, 차례 0~1)]: 아래로 갈수록 많이 밀리고, 앞으로 나갈 때 발을 듦"""
    out = {}; y1 = max(y for _, y in c); mv = {}
    for (x, y), v in c.items():
        for x0, x1, y0, ph in L:
            if x0 <= x <= x1 and y >= y0:
                s = sn(t+ph); up = math.cos(2*math.pi*(t+ph)) > .3; d = R(amp*s*(y-y0+1)/(y1-y0+1)); mv[(x+d, y-(lift if up and y > y0 else 0))] = v; break
        else: out[(x, y)] = v
    out.update(mv); return out

class Beast:
    scale = '0.75f'          # 게임 안 배율 (슬라임은 1f). 화면에서는 도트 한 칸이 정수 픽셀이 되게 SummonSprite.Epic.snap이 맞춤
    """spec: layers=[(이름, 격자, ox, oy)] 뒤 → 앞, mat·fix·glow, blink={글자:글자}, pose(이름, 종류, i, n) → 겹마다 변형 함수"""
    def __init__(s, name, layers, mat, fix, pose, blink=None, alt=None, waist=18, glow='', tint=None, noao='', nool='', post=None):
        s.name, s.pose, s.blink, s.alt, s.waist, s.post = name, pose, blink or {}, alt or {}, waist, post
        m = dict(px3.LIB); m.update(mat); f = dict(px3.FIX); f.update(fix)
        for k in fix: m.pop(k, None)          # 고정색 글자가 공용 재질 글자와 겹치면 고정색이 이김
        s.spec = dict(mat=m, fix=f, glow=glow, noao=noao, nooutline=nool)
        s.layers = [(n, parse(g, x, y)) for n, g, x, y in layers]; s.alts = {k: parse(g, x, y) for k, (g, x, y) in s.alt.items()}
        s.y1 = max(p[1] for _, c in s.layers for p in c)
    def frame(s, kind, i, n, W=96, H=80, ox=30, oy=34):
        im = Image.new('RGBA', (W, H)); P = s.pose(s, kind, i, n); al = P.get('alpha', 255); sq = P.get('squash')
        L = s.layers
        if kind == 'atk2': L = [q for q in L if q[0] == 'weap']+[q for q in L if q[0] != 'weap']      # 무기 말고 다른 것으로 칠 때는 무기를 몸 뒤로
        for nm, c in L:
            if P.get('swap', {}).get(nm): c = s.alts[P['swap'][nm]]
            if P.get('blink'): c = {p: s.blink.get(v, v) for p, v in c.items()}
            f = P.get(nm)
            if f: c = f(c)
            if c is None or not c: continue
            if 'all' in P: c = P['all'](c)
            if sq: c = stretch(c, 1+(1-sq)*.25, sq, 15, s.y1)
            lay = px3.render(move(c, ox, oy), s.spec, W, H)
            if s.post: lay = s.post(lay)
            im.alpha_composite(lay)
        for (x, y, col) in P.get('dots', []): im.putpixel((x+ox, y+oy), tuple(col)+(255,))
        if al < 255: im.putalpha(im.getchannel('A').point(lambda v: v*al//255))
        return im
    def frames(s): return [s.frame(k, i, n) for k, n in (('idle', 6), ('run', 8), ('atk', 6), ('die', 6), ('spec', 10), ('atk2', 6), ('cast', 6)) for i in range(n)]
def die(i): return dict(squash=(.92, .78, .62, .46, .34, .24)[i], alpha=(255, 255, 235, 205, 165, 110)[i], blink=1)

def sheet(b, write=True, prev='/home/claude/work/big'):
    F = b.frames(); os.makedirs(prev, exist_ok=True)
    bx = [f.getbbox() for f in F]; I = [bx[i] for i in range(6)]; ix0, iy0, ix1, iy1 = min(q[0] for q in I), min(q[1] for q in I), max(q[2] for q in I), max(q[3] for q in I)
    rest = [bx[i] for i in range(len(F)) if not 20 <= i < 26]; x0, y0, x1, y1 = min(q[0] for q in rest), min(q[1] for q in rest), max(q[2] for q in rest), max(max(q[3] for q in rest), iy1)
    cx = (ix0+ix1)/2; hw = math.ceil(max(cx-x0, x1-cx)); X = int(math.floor(cx-hw)); w = 2*hw+(1 if (ix0+ix1) % 2 else 0); h = y1-y0
    s = Image.new('RGBA', (w*12, h*4))
    for i, f in enumerate(F): s.paste(f.crop((X, y0, X+w, y1)), ((i % 12)*w, (i//12)*h))
    s.save(os.path.join(prev, b.name+'.png')); info = (w, h, ix1-ix0, iy1-iy0)
    if write:
        s.save(os.path.join(OUT, b.name+'.png')); jp = os.path.join(MAIN, 'java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java'); j = open(jp).read()
        j, k = re.subn(r'("sprites/summons/%s\.png", )[^)]*\)' % b.name, r'\g<1>%d, %d, %d, %d, %s )' % (info+(b.scale,)), j); assert k == 1, b.name; open(jp, 'w').write(j)
    return s, info
def contact(L, path, fr=(0, 3, 8, 16, 17, 23, 31, 37, 38, 39, 40, 43, 44, 45), k=3):
    S = [sheet(b, False) for b in L]; W = max(i[0] for _, i in S)*k+4; H = sum(i[1]*k+6 for _, i in S)
    im = Image.new('RGBA', (W*len(fr), H), (70, 66, 80, 255)); y = 0
    for s, (w, h, *_) in S:
        for j, f in enumerate(fr): im.alpha_composite(s.crop(((f % 12)*w, (f//12)*h, (f % 12+1)*w, (f//12+1)*h)).resize((w*k, h*k), 0), (j*W, y))
        y += h*k+6
    im.save(path)
def stand(L, path, k=8, cols=4):
    F = [b.frame('idle', 0, 6) for b in L]; F = [f.crop(f.getbbox()) for f in F]; W = max(f.width for f in F)*k+24; rows = [F[i:i+cols] for i in range(0, len(F), cols)]; hs = [max(f.height for f in r)*k+24 for r in rows]
    im = Image.new('RGBA', (W*cols, sum(hs)), (70, 66, 80, 255)); y = 0
    for r, h in zip(rows, hs):
        for j, f in enumerate(r): im.alpha_composite(f.resize((f.width*k, f.height*k), 0), (j*W+(W-f.width*k)//2, y+h-12-f.height*k))
        y += h
    im.save(path)
def line(x0, y0, x1, y1):
    n = max(abs(x1-x0), abs(y1-y0), 1); return [(R(x0+(x1-x0)*i/n), R(y0+(y1-y0)*i/n)) for i in range(n+1)]
def dragonwing(W, H, sh, wr, tips, bone='v', mem='uU', sag=.22, thick=True):
    """용 날개: 어깨 sh → 손목 wr → 끝점들로 뼈가 부챗살, 사이는 피막(아래 가장자리는 안쪽으로 오목)"""
    c = {}; P = list(tips)+[sh]
    for i in range(len(P)-1):
        a, b = P[i], P[i+1]; mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2; m = (mx+(wr[0]-mx)*sag*1.6, my+(wr[1]-my)*sag*1.6)
        E = [((1-t)**2*a[0]+2*t*(1-t)*m[0]+t*t*b[0], (1-t)**2*a[1]+2*t*(1-t)*m[1]+t*t*b[1]) for t in [k/40 for k in range(41)]]
        for e in E:
            for q in line(wr[0], wr[1], R(e[0]), R(e[1])): c[q] = mem[i % len(mem)]
        for (x, y) in list(c):       # 부챗살 사이 빈칸 메움
            for d in ((1, 0), (0, 1)):
                q, r = (x+d[0], y+d[1]), (x+2*d[0], y+2*d[1])
                if q not in c and r in c: c[q] = c[r]
    for t in tips:
        for q in line(wr[0], wr[1], *t): c[q] = bone
    for q in line(wr[0], wr[1], *sh):
        c[q] = bone
        if thick: c[(q[0]+1, q[1])] = bone
    c[(wr[0], wr[1]-1)] = bone; c[(wr[0]+1, wr[1]-2)] = bone
    return [''.join(c.get((x, y), '.') for x in range(W)) for y in range(H)]
