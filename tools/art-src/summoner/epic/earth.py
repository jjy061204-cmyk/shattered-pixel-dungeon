# 대지의 상급 정령 (12-24, 예전 '대지의 정령왕' — 정령사의 정령왕과 겹쳐 왕관·수염을 빼고 작게 다시 그림)
#  떠 있는 바위 정령: 깎인 바위 판(facet) 몸통 + 호박 수정 핵 + 이끼 덮인 어깨 + 떠 있는 주먹, 아래는 점점 작아지는 돌 꼬리
#  계통(땅 정령 → 바위 정령 → 대지 정령)의 이끼 정수리·호박 수정·아래로 뾰족한 몸을 이어받음. 게임 안 0.5배
from eng4 import *
W, H = 68, 66
M = dict(
 st=ramp('#1e1218','#40282c','#6a4838','#966c4a','#bc9264','#dcb884','#f6e2b6'),
 dk=ramp('#1a1018','#322028','#503634','#745240','#96704e','#b49264','#d2b88a'),
 moss=ramp('#101e16','#1e3a22','#305a28','#4c8030','#78a83c','#a8cc52','#dcee90'),
 amb=ramp('#4a1c0c','#8a3a0c','#c86412','#f09622','#ffc246','#ffe890','#fffce4'),
 leaf=ramp('#14301a','#205028','#34782c','#58a236','#8ccc4a','#c4ea74','#f0fcb8'),
)
A0 = hx('#ffe890'); A1 = hx('#ffc246'); A2 = hx('#f09622'); A3 = hx('#c86412'); DK = hx('#2a161c')
def rock(c, pts, mat='st', lb=0.0, k=.52, off=(-.6, -1.0), amp=.24, top=.05, sh=.26, R=3.0, cracks=(), tex=.05):
    """깎인 바위: 바깥 모서리마다 면을 하나씩 두고(빛을 보는 쪽은 밝게) 가운데 판을 얹음"""
    cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
    c.poly([(x, y, 's') for x, y in pts], mat, smooth=False, R=R, lb=lb, shadow=sh, gain=.45, pat=noise(tex, 2.2, len(pts)+int(cx)) if tex else None)
    q = [(cx+off[0]+(x-cx)*k, cy+off[1]+(y-cy)*k) for x, y in pts]; n = len(pts)
    # 관절 변환으로 돌아간 만큼 빛 방향도 맞춤
    r = math.atan2(c.T[1, 0], c.T[0, 0])
    for i in range(n):
        a, b = pts[i], pts[(i+1) % n]; ex, ey = b[0]-a[0], b[1]-a[1]; L = math.hypot(ex, ey)+1e-6; nx, ny = ey/L, -ex/L
        if (nx*((a[0]+b[0])/2-cx)+ny*((a[1]+b[1])/2-cy)) < 0: nx, ny = -nx, -ny
        wx, wy = nx*math.cos(r)-ny*math.sin(r), nx*math.sin(r)+ny*math.cos(r)
        c._mod(c._fill([[a, b, q[(i+1) % n], q[i]]]), amp*(-.50*wx-.86*wy)-.02, False)
    c._mod(c._fill([q]), top, False)
    for z in cracks: c.line(z, .34, -.30)
def crystal(c, x, y, ang, ln, wd, lb=0.0, sh=.12):
    """육각 수정 기둥: 왼쪽 면 밝고 오른쪽 면 어두움"""
    with c.at(x, y, ang):
        c.poly([(-wd, 1, 's'), (-wd, -ln*.66, 's'), (-wd*.1, -ln, 's'), (wd, -ln*.62, 's'), (wd, 1, 's')], 'amb', smooth=False, R=2, lb=lb+.02, shadow=sh, gain=.3)
        c._mod(c._fill([[(-wd, 1), (-wd, -ln*.66), (-wd*.1, -ln), (-wd*.05, 1)]]), .20, False)
        c._mod(c._fill([[(wd*.3, 1), (wd*.3, -ln*.8), (wd, -ln*.62), (wd, 1)]]), -.20, False)
def glow(c, pts, r, gl=0): c.limb([(x, y, r) for x, y in pts], 'amb', flat=.62+.2*gl, line=False, shadow=0)
def mossy(c, pts, lb=.03, seed=3): c.poly(pts, 'moss', R=2.0, pat=noise(.13, 1.5, seed), lb=lb, shadow=.2)
def fist(c, x, y, s, mat, lb, gl, op=0):
    """주먹: 손등 바위 + 손가락 셋. s=1이면 엄지가 오른쪽"""
    f = lambda dx: x+s*dx
    for i, dx in enumerate((-3.6, -.4, 2.8)):
        rock(c, [(f(dx-1.5), y+4.2), (f(dx+1.5), y+4.2), (f(dx+1.7), y+7.4+op*.6), (f(dx+.5), y+8.8+op), (f(dx-1.2), y+8.2+op)], mat, lb-.05-.03*i, k=.4, amp=.18, sh=.1, R=1.6, tex=0)
    rock(c, [(f(4.2), y+1.4), (f(6.4), y+2.6), (f(6.2), y+5.8), (f(4.4), y+6.4), (f(3.4), y+4)], mat, lb-.02, k=.4, amp=.2, sh=.14, R=1.6, tex=0)
    rock(c, [(f(-5.4), y+1.6), (f(-3.2), y-3), (f(1.8), y-3.8), (f(4.8), y-.8), (f(4.8), y+4), (f(2), y+5.4), (f(-3.6), y+5.2)], mat, lb+.03, k=.5, R=2.6, cracks=([(f(-2.6), y-2.2), (f(-3.2), y+.6)],))
    c.stamp(f(0)-1, y-.4, ['.a.', 'aWa', '.a.'] if gl < 1 else ['aWa', 'WWW', 'aWa'], {'a': A2 if gl < 1 else A1, 'W': A0})
def arm(c, p, far):
    g = p.get; s = -1 if far else 1; mat = 'dk' if far else 'st'; lb = .02 if far else .04; gl = g('gl', 0)
    x, y = (45, 25) if far else (15, 26); k = 'c' if far else 'a'
    fx, fy = g(k+'x', 0), g(k+'y', 0)
    with c.at(0, 0, g(k+'r', 0), x, y):
        hx0, hy0 = (x+2.8, y+14) if far else (x-3.2, y+15.4)
        glow(c, [(x+(1 if far else -1), y+4), (hx0+fx*.7, hy0-4+fy*.7)], .8, gl)                 # 어깨와 주먹을 잇는 호박빛 줄기
        ex, ey = (x+hx0)/2+(.6 if far else -.6)+fx*.45, (y+hy0)/2+.8+fy*.45
        rock(c, [(ex-3.4, ey-1.6), (ex-.6, ey-3), (ex+3.2, ey-2), (ex+3.2, ey+1.4), (ex+.4, ey+2.8), (ex-3, ey+1.8)], mat, lb-.04, k=.46, R=2)
        with c.at(0, 0, g(k+'w', 0), hx0+fx, hy0+fy): fist(c, hx0+fx, hy0+fy, s, mat, lb, gl, g('op', 0))
def flower(c, x, y): c.stamp(x-1, y-1, ['.w.', 'wyw', '.w.'], {'w': hx('#f4f0dc'), 'y': hx('#f0a830')})
def shoulder(c, p, far):
    g = p.get; gl = g('gl', 0); d = g('sy', 0)*(1 if far else .8)
    if far:
        crystal(c, 49.2, 19+d, 34, 5.6, 1.3, -.08); crystal(c, 46, 17.6+d, 13, 7.6, 1.5, -.05)
        rock(c, [(39, 22+d), (42, 17.8+d), (47, 17.4+d), (50.6, 20.6+d), (51, 25+d), (47.6, 28.4+d), (42, 28.2+d)], 'dk', .02, cracks=([(47.2, 19+d), (48.2, 22+d), (47, 24+d)],))
        mossy(c, [(40, 21.2+d), (42.4, 17.2+d), (47, 16.6+d), (50.8, 19.8+d), (50.6, 22+d, 's'), (48.8, 20.2+d), (47.4, 22.8+d, 's'), (45.8, 20+d), (44, 21.8+d, 's'), (42.6, 20.2+d), (41, 23.2+d, 's')], -.02, 5)
    else:
        crystal(c, 9.2, 20.4+d, -36, 5.8, 1.4, 0); crystal(c, 12.2, 17.8+d, -14, 8.6, 1.8, .02); crystal(c, 16.4, 17.8+d, 10, 5.8, 1.4, 0)
        rock(c, [(7.2, 25+d), (9.4, 19.6+d), (14.4, 17.4+d), (20, 19+d), (23.2, 23.6+d), (22.2, 28.6+d), (17, 31.4+d), (10.6, 30.6+d)], 'st', .06, cracks=([(18.6, 21+d), (17, 24.4+d), (18.6, 27+d)], [(10.6, 25+d), (12.2, 28+d)]))
        mossy(c, [(8, 23.8+d), (9.8, 19+d), (14.4, 16.6+d), (20.4, 18.2+d), (23, 22.2+d), (22.2, 24.6+d, 's'), (20.4, 21.8+d), (19, 24.6+d, 's'), (17, 21.4+d), (15.4, 25.4+d, 's'), (13.4, 21.6+d), (11.6, 24+d, 's'), (10.2, 22.2+d), (8.8, 26.2+d, 's')], .05, 3)
        flower(c, 19, 20+d)
def draw(p):
    c = Canvas(W, H); g = p.get; gl = g('gl', 0); c.T = np.array([[1, 0, 2], [0, 1, 4], [0, 0, 1.0]])
    by = g('by', 0); tw = g('tw', 0); sp = g('sp', 0)      # sp: 돌 꼬리가 벌어진 만큼
    with c.at(0, by, g('lean', 0), 30, 42):
        arm(c, p, 1); shoulder(c, p, 1)
        # 돌 꼬리 (아래로 갈수록 작고 흔들림)
        glow(c, [(30, 39), (30+tw*.4, 45+sp*.5), (28.8+tw, 52+sp)], 1.0, gl)
        x, y = 27.8+tw*1.25, 53.4+sp*1.3; rock(c, [(x-2.2, y-1.6), (x+.6, y-2.6), (x+2.4, y-.8), (x+.4, y+2.8), (x-1.2, y+1.2)], 'dk', .02, k=.4, R=1.8, tex=0)
        x, y = 29.2+tw*.8, 48.4+sp*.8; rock(c, [(x-4.2, y-1.4), (x-1.6, y-3), (x+3, y-2.6), (x+4.2, y-.2), (x+1.8, y+2.6), (x-2, y+2.4)], 'dk', .05, k=.44, R=2)
        x, y = 30+tw*.4, 42.8+sp*.4; rock(c, [(x-6.6, y-2), (x-3, y-4.4), (x+4.2, y-4.2), (x+6.8, y-1.4), (x+4.2, y+2.8), (x-1, y+4), (x-4.8, y+2.2)], 'st', 0, k=.48, R=2.6, cracks=([(x+2, y-3), (x+1, y), (x+2.6, y+2)],))
        # 몸통: 허리 → 가슴판
        rock(c, [(21.6, 32), (39, 32), (40, 35.4), (35, 40), (26, 40), (21, 35.4)], 'dk', .06, k=.5, R=2.6)
        rock(c, [(17.6, 23), (22, 18.8), (38, 18.8), (43, 22.6), (42.4, 28.8), (38.4, 34.2), (31, 36.6), (23.8, 34.4), (18.2, 29.2)], 'st', .08, k=.6, amp=.26, R=4, cracks=([(21.4, 21), (23.4, 24), (21.6, 26.4)], [(40, 24.6), (37.6, 26.8), (39, 29.6)]))
        # 가슴의 핵: 호박 수정이 박힌 틈과 갈라져 뻗는 빛줄기
        for z in ([(30.8, 29), (27, 32.4), (25, 32.8)], [(30.8, 29), (34.8, 32.6), (36.6, 32)], [(30.8, 28), (25.6, 26.8), (23.4, 28.4)], [(30.8, 28), (36.4, 26.4), (38.4, 27.6)], [(30.8, 32), (31.2, 36.8), (30.4, 39)]): glow(c, z, .46, gl)
        c.poly([(30.8, 22.6, 's'), (34.8, 26.6, 's'), (34.2, 30.6, 's'), (30.8, 34, 's'), (27.4, 30.6, 's'), (26.8, 26.6, 's')], 'dk', smooth=False, flat=.1, line=False, shadow=.1)
        c.poly([(30.8, 23.8, 's'), (33.8, 27, 's'), (33.2, 30.2, 's'), (30.8, 32.8, 's'), (28.4, 30.2, 's'), (27.8, 27, 's')], 'amb', smooth=False, R=2.6, lb=.10+.12*gl, line=False, shadow=0, gain=.5)
        c._mod(c._fill([[(30.8, 23.8), (30.8, 28), (27.8, 27)], [(27.8, 27), (30.8, 28), (30, 32)]]), .2, False); c._mod(c._fill([[(33.8, 27), (30.8, 28), (30.8, 32.8), (33.2, 30.2)]]), -.14, False)
        # 머리: 턱돌 위에 투구 같은 이마돌, 깊은 눈구멍
        with c.at(g('hx', 0), g('hy', 0), g('hr', 0), 33, 21):
            rock(c, [(26.6, 15.6), (40, 15.4), (39.4, 19.6), (36.4, 23), (31.6, 23), (27.8, 20)], 'st', -.04, k=.55, R=2.2, sh=.34, amp=.2)      # 턱
            c.line([(31.6, 20.4), (34, 20), (36.6, 20.6)], .32, -.34)
            rock(c, [(25, 14.4), (26, 9.6), (29.6, 6.4), (36, 5.8), (40.2, 8.8), (41.8, 13.6), (41, 15.4), (34.6, 14.4), (26.4, 15.8)], 'st', .12, k=.55, R=3, cracks=([(36.2, 7), (37.4, 9.4), (36, 11)],))
            e = {'W': A0, 'a': A1, 'o': A2, 'd': A3, 'K': DK, 'k': hx('#3c262a')}
            c.stamp(28, 14, [('KKKKK.KKKKK', 'KKKKK.KKKKK', '.KKK...KKK.'), ('KKKKK.KKKKK', 'KoWWa.KoWWa', '.KKK...KKK.'), ('KoWWa.KoWWa', 'aWWWW.aWWWW', '.oao...oao.')][1 if not gl else 2] if not g('blink', 0) else ('KKKKK.KKKKK', 'KKddK.KKddK', '.KKK...KKK.'), e)
            # 이끼: 정수리에서 뒤로 넘어가며 흘러내림
            mossy(c, [(24.6, 14), (25.2, 9.4), (28.8, 5.6), (35, 4.4), (39.4, 6.6), (39.6, 8.4, 's'), (36.4, 7.6), (34.6, 9.8, 's'), (32.6, 7.8), (30.6, 11.4, 's'), (29.2, 9.8), (27.6, 13.2, 's'), (26.8, 12), (25.2, 18.4, 's'), (24.2, 16.4)], .07, 7)
            s = g('lf', 0)          # 정수리의 새싹
            c.poly([(32.6+s*.2, 5.2, 's'), (30.4+s*.5, 2.2+s*.2), (27+s*.8, 2.4+s*.7, 's'), (29.4+s*.5, 5+s*.3)], 'leaf', R=1.6, lb=.06, shadow=.1); c.poly([(32.6+s*.2, 5, 's'), (34.4+s*.6, 1.2-s*.2), (38+s*.8, .6-s*.6, 's'), (36.4+s*.6, 3.6-s*.3)], 'leaf', R=1.6, lb=.12, shadow=.1)
        shoulder(c, p, 0); arm(c, p, 0)
    # 떠도는 잔돌
    for (x, y, k) in g('peb', []): c.stamp(x, y, [['.ab', 'abc', '.c.'], ['ab', 'bc'], ['aW', 'oa'], ['a']][k], {'a': hx('#b68c5e'), 'b': hx('#8e6648'), 'c': hx('#3c262a'), 'W': A0, 'o': A2} if k != 2 else {'a': A1, 'W': A0, 'o': A3})
    return c
if __name__ == '__main__':
    a = draw({}).render(M); im = Image.fromarray(a); print(im.getbbox(), im.size); f = im.crop(im.getbbox()); print(f.size)
    o = Image.new('RGBA', (1500, 900), (70, 66, 80, 255)); o.alpha_composite(f.resize((f.width*14, f.height*14), 0), (20, 20))
    o.alpha_composite(f.resize((f.width*6, f.height*6), 0), (900, 60)); g = Image.new('RGBA', o.size, (46, 34, 32, 255)); o.paste((46, 34, 32, 255), (900, 500, 1500, 900)); o.alpha_composite(f.resize((f.width*4, f.height*4), 0), (930, 540)); o.alpha_composite(f.resize((f.width*2, f.height*2), 0), (1250, 640))
    o.save('/tmp/earth.png')
