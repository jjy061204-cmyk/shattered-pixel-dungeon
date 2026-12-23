# 5성 공격 이펙트 확인 GIF: LegendFx·SummonSprite의 시간표와 자리를 그대로 흉내 (근접1 → 근접2 → 원거리 → 네 번째 마무리).   python3 mock_legend_fx.py 출력.gif [이름…]
import math, os, re, sys
from PIL import Image
import legend_fx as L
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main'); A = lambda p: Image.open(os.path.join(M, 'assets', p)).convert('RGBA')
J = open(os.path.join(M, 'java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java')).read()
CASTER = ('lunaris', 'elysia', 'silphina', 'freya'); FAR = CASTER+('kael',); Z = 4; W, H = 88, 66; DT = .05; bolt = A('effects/legend/bolt.png'); rat = A('sprites/rat.png').crop((0, 0, 16, 15))
def zoom(i, s): return i.resize((max(1, round(i.width*s*Z)), max(1, round(i.height*s*Z))), 0)
def clip(n):
    m = re.search(r'legend_%s\.png", (\d+), (\d+), (\d+), (\d+), ([\d.]+)f' % n, J); w, h, sc = (int(m[1]), int(m[2]), float(m[5])) if m else (48, 48, .5); sh = A('sprites/summons/legend_%s.png' % n); fx = A('effects/legend/%s.png' % n); j = L.ORDER.index(n)
    atk = [14, 15, 16, 17, 18, 19] if m else [13, 14, 15, 0]; fps = 14 if m else 15; hit = len(atk)/fps; ev = [(0., 'a', 0), (1.0, 'a', 1)]+([(2.0, 'z', 0)] if n in FAR else [])+[(3.0 if n in FAR else 2.0, 'f', 0)]; T = ev[-1][0]+1.35; out = []
    for k in range(int(T/DT)):
        t = k*DT; c = Image.new('RGBA', (W*Z, H*Z), (68, 64, 74, 255)); now = [e for e in ev if e[0] <= t+1e-6][-1]; u = t-now[0]; kind = now[1]; X0 = 26; X1 = X0+(38 if kind == 'z' else 16); Y = 40
        for gx in range(-1, W//16+2):       # 바닥 칸
            for gy in range(-1, H//16+2):
                if (gx+gy) % 2: c.paste((74, 70, 80, 255), (int((X0-8+gx*16)*Z), int((Y-8-32+gy*16)*Z), int((X0+8+gx*16)*Z), int((Y+8-32+gy*16)*Z)))
        def put(i, x, y): q = Image.new('RGBA', c.size); q.paste(i, (round(x*Z-i.width/2), round(y*Z-i.height/2))); c.alpha_composite(q)
        fi = int(u*fps); fr = atk[fi] if fi < len(atk) else 0; col = sh.width//w; sp = zoom(sh.crop(((fr % col)*w, (fr//col)*h, (fr % col+1)*w, (fr//col+1)*h)), sc); body = zoom(rat, 1).transpose(0)
        put(body, X1, Y+7-7.5); put(sp, X0, Y+7-sp.height/Z/2)
        def show(row, x, y, t0, dur):
            f = int((u-t0)/dur)
            if u >= t0 and f < 14: put(zoom(fx.crop((f*128, row*128, f*128+128, row*128+128)), .5), x, y)
        d = .028
        if kind in 'af': show(now[2] if n not in CASTER else 0, X0+16, Y-3, .02 if n == 'garon' else .12 if m else .03, d)
        if kind == 'a': show(2, X1, Y-3, hit, .032)
        if kind == 'f': show(3, X1, Y-4, hit, .052)
        if kind == 'z':
            if n in CASTER: show(1, X0+(0 if n == 'silphina' else 1), Y-(3 if n == 'silphina' else 0), 0, .03)
            sp_ = {'silphina': 380, 'kael': 300}.get(n, 230); fly = (X1-X0)/sp_
            if u < fly: f = int(u/.045) % 6; b = bolt.crop((f*64, j*32, f*64+64, j*32+32)); q = zoom(b, .5); put(q, X0+(X1-X0)*u/fly-7, Y-2)
            else: show(2, X1, Y-3, fly, .032)
        out.append(c)
    return out
if __name__ == '__main__':
    names = sys.argv[2:] or L.ORDER; C = [clip(n) for n in names]; N = max(map(len, C)); cols = 2 if len(names) > 1 else 1; rows = (len(names)+cols-1)//cols; F = []
    for k in range(N):
        im = Image.new('RGB', (W*Z*cols, H*Z*rows)); [im.paste(c[k % len(c)].convert('RGB'), ((i % cols)*W*Z, (i//cols)*H*Z)) for i, c in enumerate(C)]; F.append(im)
    P = [f.quantize(200, dither=0) for f in F]; P[0].save(sys.argv[1], save_all=True, append_images=P[1:], duration=int(DT*1000), loop=0)
    T = (5, 11, 25, 44, 50, 72); st = Image.new('RGB', (W*2*len(T), H*2*len(names)))
    for i, c in enumerate(C):
        for k, t in enumerate(T): st.paste(c[t % len(c)].convert('RGB').resize((W*2, H*2), 0), (k*W*2, i*H*2))
    st.save(sys.argv[1].replace('.gif', '_still.png'))
