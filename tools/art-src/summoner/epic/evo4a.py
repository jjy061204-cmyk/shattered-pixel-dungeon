# 진화형 4성 (12-23) 1: 슬라임 넷과 네발짐승 넷 — 슬라임 대왕·빙하·화산·심연 / 달빛 뿔토끼·펜리르·산악 거북·바실리스크
from eng4 import *
GOLD = ramp('#2a1408','#6a3a10','#a4661a','#d89a2c','#f4c84c','#ffe88a','#fffbd8')
RED = ramp('#26060e','#5a1020','#8e1c2a','#c43238','#e85c50','#ff9a80','#ffe0d0')
STEEL = ramp('#10121e','#2c3248','#4e5872','#7e8aa6','#aebad0','#dce6f4','#ffffff')
def base(W=88, H=72, dx=2, dy=0):
    dy += 16; c = Canvas(W+24, H+16); c.T = np.array([[1, 0, dx], [0, 1, dy], [0, 0, 1.0]]); c.fx0 = c.T.copy(); return c      # fx0: 이펙트 좌표의 기준 (evo4.py)
def crystal(c, x, y, ang, ln, wd, m='ice', lb=0.0):
    a = math.radians(ang); u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
    P = lambda t, s: (x+u[0]*ln*t+n[0]*wd*s, y+u[1]*ln*t+n[1]*wd*s, 's')
    c.poly([P(0, -.8), P(.68, -1), P(1, 0), P(.74, 1), P(0, .8)], m, smooth=False, flat=.62+lb, shadow=.18)
    c.poly([P(0, .15), P(.72, .25), P(1, 0), P(.74, 1), P(0, .8)], m, smooth=False, flat=.36+lb, line=False, shadow=0, clip=True)
    c.poly([P(.05, -.55), P(.64, -.62), P(.8, -.35), P(.6, -.2), P(.05, -.2)], m, smooth=False, flat=.9+lb, line=False, shadow=0, clip=True)
def eyeball(c, x, y, r, iris, lid=1.0, dark='ink'):
    c.ell(x, y, r*1.25, r*1.25*max(.25, lid), dark, flat=.1, shadow=0, line=False)
    if lid > .4:
        c.ell(x, y, r, r*lid, iris, R=r, line=False, shadow=0); c.ell(x+r*.2, y, r*.32, r*.75*lid, dark, flat=.05, line=False, shadow=0)
        c.ell(x-r*.3, y-r*.4*lid, max(.5, r*.24), max(.5, r*.24), 'wht', flat=.95, line=False, shadow=0)
INK = [hx('#0a0612')]*7; WHT = [hx('#ffffff')]*7

# ───────── 슬라임
DOME = [(7, 69, 's'), (4.6, 60), (7, 47), (15, 35.6), (28, 28.4), (42, 26.6), (56, 28.6), (69, 36), (77, 47.4), (79.4, 60), (77, 69, 's'), (66, 70, 's'), (18, 70, 's')]
def dome(c, m='sl', pts=DOME, **k):
    k.setdefault('R', 20); return c.poly(pts, m, shadow=0, **k)
def gloss(c, dl=.34):
    c.blob([(15, 45), (20, 37), (29, 32.4), (35, 32.4), (30, 36), (23, 41), (19, 49)], dl, soft=False); c.blob([(14.6, 53), (17, 50.6), (18.4, 54), (16, 57)], dl, soft=False)
    c.line([(12, 63, 1.2), (28, 67, 1.6), (50, 67.4, 1.6), (70, 64, 1.2)], 0, -.16, soft=True); c.line([(74, 48, .6), (76, 57, 1), (73, 64, .6)], 0, +.18, soft=True)
def sq(c, p):
    return c.at(0, p.get('by', 0), p.get('lean', 0), 42, 70, sx=p.get('sx', 1), sy=p.get('sy', 1))
def mixr(r, col, k): return [tuple(int(a*(1-k)+b*k) for a, b in zip(x, hx(col))) for x in r]
GR = ramp('#04300c','#0a5a18','#128a26','#22c03a','#58e85c','#a4ff94','#f0ffe4')
M_KING = dict(sl=GR, gold=GOLD, red=RED, ink=INK, wht=WHT, i_st=mixr(STEEL, '#22c03a', .42), i_gd=mixr(GOLD, '#22c03a', .30), i_bn=mixr(ramp('#2a2018','#6a5a48','#a49478','#d8ccb0','#f0e8d4','#ffffff','#ffffff'), '#22c03a', .34),
              i_wd=mixr(ramp('#1c0e08','#4a2a14','#744422','#9c6434','#c08a50','#e0b47c','#ffe4b8'), '#22c03a', .34), gem=ramp('#10103c','#1c2c80','#2c58c8','#4c94f0','#94ccff','#e0f4ff','#ffffff'), fur=ramp('#3a3038','#80727c','#b8aab0','#e4dad8','#f8f2ee','#ffffff','#ffffff'), _alpha=dict(sl=222))
def king(p):
    c = base(); g = p.get
    with sq(c, p):
        c.ell(8, 67, 6, 3.4, 'sl', R=3); c.ell(77, 67.4, 6, 3, 'sl', R=3)
        dome(c, pat=grad(42, 30, 42, 70, .06, -.10)); c.blob([(24, 48), (42, 40), (62, 48), (60, 63), (42, 67), (22, 62)], -.13)
        w = g('jig', 0)
        # 삼킨 보물: 검·방패·해골·금화
        with c.at(0, w, -58, 56, 56):
            c.poly([(54.6, 40, 's'), (56, 37, 's'), (57.4, 40, 's'), (57.4, 56, 's'), (54.6, 56, 's')], 'i_st', smooth=False, R=1.4, line=True, shadow=.1); c.limb([(52, 56.6, 1), (60, 56.6, 1)], 'i_gd', R=1); c.limb([(56, 57, .9), (56, 62, .9)], 'i_wd', R=1)
        with c.at(0, -w*.7, 14, 24, 57):
            c.poly([(18, 51, 's'), (24, 49.4), (30, 51, 's'), (29.6, 57), (24, 63, 's'), (18.4, 57)], 'i_wd', R=3, shadow=.1); c.line([(24, 50), (24, 62)], .7, +.25); c.line([(18.6, 55), (29.4, 55)], .7, +.25); c.ell(24, 55, 2, 2, 'i_gd', R=2, shadow=.1)
        c.ell(40, 60+w*.6, 4.4, 3.8, 'i_bn', R=3, shadow=.1); c.poly([(37.6, 62), (43, 62), (42.4, 65.4), (38.4, 65.4)], 'i_bn', R=2, shadow=0, line=False)
        c.stamp(38, 59+w*.6, ['K.K', 'K.K', '.k.'], {'K': hx('#0a3a14'), 'k': hx('#1c6a28')})
        for x, y in ((50, 64), (54, 65.4), (33, 65), (66, 60), (47, 66)): c.ell(x, y-w*.3, 2, 1.7, 'i_gd', R=1.6, shadow=.1)
        for x, y, r in ((16, 60, 1.6), (68, 50, 2), (62, 44, 1.2), (34, 52, 1.2)): c.ell(x, y+w, r, r, 'sl', flat=.72, line=False, shadow=0)
        gloss(c)
        # 눈
        for x in (45, 60):
            if g('blink'): c.limb([(x-3, 44.6, .9), (x+3, 44.6, .9)], 'ink', flat=.1, line=False, shadow=0)
            else:
                c.poly([(x-3.4, 40.6), (x, 39), (x+3.2, 40.8), (x+3, 47), (x, 49), (x-3.2, 47)], 'ink', flat=.1, line=False, shadow=0); c.ell(x-1, 42, 1.3, 1.5, 'wht', flat=.9, line=False, shadow=0)
        c.line([(41, 38.6, .7), (48, 40.6, .8)], 0, -.4); c.line([(64, 38.8, .7), (57.4, 40.8, .8)], 0, -.4)
        # 왕관
        with c.at(0, g('hy', 0), g('hr', 0)-5, 42, 28):
            c.ell(42, 24, 15, 5, 'gold', lb=-.24, R=4)
            c.poly([(28, 23), (30, 13), (42, 9.6), (54, 13), (56, 23), (42, 27)], 'red', R=8, shadow=.1)
            for q in ([(35, 24), (35, 13)], [(49, 24), (49, 13)]): c.line(q, .5, -.22)
            c.poly([(26, 30, 's'), (22.6, 10, 's'), (31, 20, 's'), (34, 7, 's'), (39, 19.6, 's'), (42, 3.4, 's'), (45, 19.6, 's'), (50, 7, 's'), (53, 20, 's'), (61.4, 10, 's'), (58, 30, 's'), (42, 33.4)], 'gold', smooth=False, R=5, shadow=.3)
            for x, y in ((22.6, 9.6), (34, 6.4), (42, 2.8), (50, 6.4), (61.4, 9.6)): c.ell(x, y, 2, 2, 'gold', R=1.8, lb=.15)
            c.limb([(26.4, 30, 2.4), (42, 33, 2.6), (57.6, 30, 2.4)], 'fur', R=2.4, pat=fur(80, amp=.2, wd=1.4))
            c.poly([(42, 20.6, 's'), (45, 24.4, 's'), (42, 28.2, 's'), (39, 24.4, 's')], 'gem', smooth=False, R=2.4, shadow=.2); c.ell(32, 24, 1.8, 2, 'red', R=1.6, shadow=.2, lb=.1); c.ell(52, 24, 1.8, 2, 'red', R=1.6, shadow=.2, lb=.1)
    return c
BL = ramp('#06204e','#0c3c8a','#165cba','#2a8ae6','#66bafa','#b0e2ff','#f4fcff')
ICE = ramp('#123a78','#2a68b4','#4c9ae0','#84c8f8','#b8e6ff','#e4f8ff','#ffffff')
M_GLAC = dict(sl=BL, ice=ICE, ink=INK, wht=WHT, snow=ramp('#3c5a8c','#7c9cc8','#acc8e8','#d8ecfa','#f2faff','#ffffff','#ffffff'), eye=ramp('#041c40','#0c6cb0','#24b4e8','#70ecff','#c0fcff','#ffffff','#ffffff'), _alpha=dict(sl=226))
def glacier(p):
    c = base(); g = p.get; up = g('gl', 0)*3
    with sq(c, p):
        for x, y, a, l, w in ((14, 44, -140, 20, 4.6), (22, 38, -122, 28+up, 6), (64, 38, -52, 26+up, 5.6), (72, 46, -36, 18, 4.4), (33, 32, -106, 32+up, 6.6), (54, 32, -72, 31+up, 6.4), (43, 30, -90, 38+up, 7.4)): crystal(c, x, y, a, l, w, lb=-.05 if x in (14, 72) else 0)
        c.ell(8, 67, 6, 3.4, 'sl', R=3); c.ell(77, 67.4, 6, 3, 'sl', R=3)
        dome(c, pat=grad(42, 30, 42, 70, .06, -.12)); c.blob([(24, 48), (42, 42), (62, 48), (60, 63), (42, 67), (22, 62)], -.12); gloss(c)
        # 몸속에 언 결정
        w = g('jig', 0)
        for x, y, r in ((22, 58, 4.6), (64, 61, 3.8), (33, 65, 2.8)):
            for a in (0, 60, 120): c.limb([(x-r*math.cos(math.radians(a)), y+w-r*math.sin(math.radians(a)), .7), (x+r*math.cos(math.radians(a)), y+w+r*math.sin(math.radians(a)), .7)], 'ice', flat=.75, line=False, shadow=0)
        # 눈 덮인 정수리와 고드름
        c.poly([(12, 40), (19, 32), (30, 26.6), (42, 24.6), (55, 26.6), (66, 32), (73, 41, 's'), (68, 40), (65, 48, 's'), (61, 38.6), (57, 41, 's'), (53, 36), (49, 43.6, 's'), (45, 36), (40, 40, 's'), (36, 36), (31, 47, 's'), (27, 38), (22, 43, 's'), (18.6, 39), (13, 46, 's')], 'snow', R=6, shadow=.3, pat=noise(.06, 2.6))
        for x in (40, 58):
            if g('blink'): c.limb([(x-3.4, 52.4, .9), (x+3.4, 52.4, .9)], 'ink', flat=.1, line=False, shadow=0)
            else:
                c.poly([(x-5, 48.4 if x < 50 else 50.6), (x+4.6, 50.6 if x < 50 else 48.4), (x+3.6, 55), (x-3.6, 55)], 'ink', flat=.1, line=False, shadow=0); c.poly([(x-3.2, 50 if x < 50 else 51.2), (x+3, 51.2 if x < 50 else 50), (x+2.4, 54), (x-2.4, 54)], 'eye', R=2.4, lb=.2, line=False, shadow=0)
    return c
RS = ramp('#3a0806','#7c140a','#b82a10','#ee5218','#ff8c30','#ffcc64','#fff6c8')
ROCK = ramp('#120a12','#2c1e26','#48343a','#6a4e4c','#8e6e64','#b8988a','#e8d0c0')
LAVA = ramp('#7c1404','#c83408','#f46a10','#ffa428','#ffd458','#fff4a8','#ffffff')
M_VOLC = dict(sl=RS, rock=ROCK, lava=LAVA, ink=INK, wht=WHT, smoke=ramp('#221c28','#3a3240','#544a58','#746878','#968a98','#b8aeb8','#d8d0d8'), _alpha=dict(sl=235))
def volcano(p):
    c = base(); g = p.get; k = g('fl', 0); e = g('gl', 0)
    with sq(c, p):
        # 연기와 불기둥
        for x, y, r in ((34+k, 1-e*5, 5), (45-k, -5-e*6, 6.4), (54+k, 2-e*4, 4.6)): c.ell(x, y, r, r*.8, 'smoke', R=r, shadow=.1, line=False)
        c.poly([(34, 18), (31+k, 8-e*3, 's'), (36.6, 10), (38-k, 0-e*7, 's'), (42, 7-e*3), (46+k, -4-e*9, 's'), (48.6, 8), (54-k, 3-e*4, 's'), (52, 18)], 'lava', R=5, lb=.12, shadow=0)
        c.poly([(38, 18), (39, 9-e*2, 's'), (43, 11), (46, 5-e*5, 's'), (48, 18)], 'lava', R=3, lb=.34, shadow=0, line=False)
        c.ell(8, 67, 6, 3.4, 'sl', R=3); c.ell(77, 67.4, 6, 3, 'sl', R=3)
        dome(c, pat=grad(42, 40, 42, 70, .0, .08)); c.line([(12, 63, 1.4), (28, 67, 1.6), (50, 67.4, 1.6), (70, 64, 1.4)], 0, +.2, soft=True)
        for x, y, r in ((14, 60, 1.8), (70, 58, 2), (30, 65, 1.5), (55, 66, 1.4)): c.ell(x, y+g('jig', 0), r, r, 'lava', flat=.8, line=False, shadow=0)
        # 산: 층진 바위 껍질
        c.poly([(6, 56), (10, 44), (20, 34), (28, 20), (33, 14), (42, 17), (52, 14), (57, 21), (65, 34), (75, 45), (79, 57, 's'), (72, 55), (68, 62, 's'), (61, 56), (55, 64, 's'), (47, 58), (40, 65, 's'), (33, 57), (27, 63, 's'), (20, 56), (13, 63, 's')], 'rock', R=9, shadow=.34, pat=add(noise(.10, 2.6), noise(.06, 5, 3)))
        for q in ([(20, 36), (25, 44), (21, 54)], [(64, 36), (60, 43), (66, 52)], [(33, 24), (30, 32)], [(55, 24), (59, 33)], [(12, 47), (18, 49)], [(70, 46), (72, 52)]): c.line(q, .6, -.26)
        for q in ([(17, 41), (24, 33)], [(28, 27), (32, 19)], [(60, 31), (56, 24)], [(35, 45), (40, 42)]): c.line(q, .7, +.2)
        c.ell(42.6, 16.6, 10.4, 3.2, 'lava', lb=.16, R=3, shadow=.1)
        # 흘러내리는 용암
        for P in ([(35, 17, 2.2), (32, 27, 1.8), (35, 35, 2), (30, 43, 1.7), (31, 52, 2.4)], [(45, 18, 2.4), (46, 28, 1.8), (43, 34, 1.8)], [(51, 17, 2), (56, 28, 1.6), (62, 38, 1.8), (64, 48, 2.4)]): c.limb(P, 'lava', R=2, lb=.1+.1*e, shadow=.1)
        # 틈새의 눈
        for x, s in ((38, 1), (53, -1)):
            c.poly([(x-6, 41-s*2.4), (x+6, 41+s*2.4), (x+4.4, 48), (x-4.4, 48)], 'ink', flat=.1, line=False, shadow=0)
            if g('blink'): c.limb([(x-3, 45, .8), (x+3, 45, .8)], 'lava', flat=.5, line=False, shadow=0)
            else: c.poly([(x-3.8, 42-s*1.2), (x+3.8, 42+s*1.2), (x+2.8, 46.8), (x-2.8, 46.8)], 'lava', flat=.78, line=False, shadow=0); c.ell(x+.6, 44.4, 1, 1.6, 'ink', flat=.1, line=False, shadow=0)
        for i, (x, y) in enumerate(((30, -6), (58, -4), (24, 4), (62, 8), (40, -14))): c.ell(x+k*(1 if i % 2 else -1), y-e*7-abs(k)*1.5, 1.2, 1.2, 'lava', flat=.8, line=False, shadow=0, glow=True)
    return c
BK = ramp('#07040f','#150e28','#251a44','#3a2a66','#5a4490','#8c74c4','#d4c4ff')
M_ABYS = dict(sl=BK, ink=INK, wht=WHT, e1=ramp('#200430','#5c0c7c','#9c24c4','#d050f0','#f498ff','#ffd8ff','#ffffff'), e2=ramp('#380418','#880c34','#d42050','#ff5c70','#ffa0a0','#ffe0dc','#ffffff'),
              maw=ramp('#0a0214','#24063c','#4a0c70','#7c1ca8','#b040dc','#e488ff','#ffffff'), tooth=ramp('#2c2438','#6c6078','#a89cb0','#dcd4dc','#f8f4f4','#ffffff','#ffffff'), _alpha=dict(sl=240))
def tent(c, x0, y0, s, ph, L=1.0, lb=0):
    P = []; n = 7
    for i in range(n):
        t = i/(n-1); P.append((x0+s*(4+16*t*L+3*math.sin(ph+t*4.4)*t), y0-30*L*t+8*t*t+4*math.sin(ph*1.0+t*3)*t, 4.4*(1-t)+.9))
    x, y, _ = P[-1]; P += [(x+s*1.8, y-3.4, .9), (x-s*1.2, y-6, .8), (x-s*3.6, y-4.2, .6)]
    c.limb(P, 'sl', R=3.4, lb=lb, shadow=.2)
    for i in range(1, 6): c.ell(P[i][0]-s*P[i][2]*.42, P[i][1]+.4, max(.7, P[i][2]*.34), max(.7, P[i][2]*.34), 'e1', flat=.42, line=False, shadow=0)
def abyss(p):
    c = base(); g = p.get; t = g('tn', 0); o = g('mw', .5)
    with sq(c, p):
        tent(c, 24, 38, -1, t+1.4, .95, -.08); tent(c, 60, 38, 1, t+2.6, .95, -.08)
        dome(c, pat=grad(42, 28, 42, 70, .10, -.10)); gloss(c, .2)
        # 별이 뜬 몸속
        for i, (x, y) in enumerate(((13, 58), (72, 55), (24, 66), (62, 65), (33, 33), (52, 33), (68, 44), (18, 47), (46, 68), (76, 63))):
            c.ell(x, y, .7, .7, ('wht', 'e1', 'e1')[(i+g('tw', 0)) % 3], flat=.7, line=False, shadow=0)
        # 입: 보랏빛 소용돌이
        c.poly([(20, 55-o*2), (30, 51-o*3), (43, 50-o*4), (56, 51-o*3), (66, 55-o*2), (60, 61+o*3), (43, 63+o*5), (26, 61+o*3)], 'ink', flat=.1, shadow=0)
        c.poly([(24, 56-o), (43, 53-o*3), (62, 56-o), (56, 60+o*2), (43, 61+o*4), (30, 60+o*2)], 'maw', R=8, line=False, shadow=0, lb=-.05)
        c.poly([(33, 57), (43, 55-o), (53, 57), (43, 60+o*2)], 'maw', R=4, lb=.3, line=False, shadow=0)
        for i in range(8):
            x = 25+i*5; d = abs(x-43)/20; y = 53-o*3.4+d*d*3; c.poly([(x-2, y, 's'), (x+2, y, 's'), (x, y+4.6+o, 's')], 'tooth', smooth=False, R=1.4, shadow=.1)
            if i < 7: x += 2.5; y = 62+o*4-d*d*3.4; c.poly([(x-1.8, y, 's'), (x+1.8, y, 's'), (x, y-4-o, 's')], 'tooth', smooth=False, R=1.4, shadow=.1)
        # 눈 여럿
        b = .2 if g('blink') else 1
        eyeball(c, 43, 38, 5.4, 'e1', b)
        for x, y, r, m, k in ((28, 42, 3, 'e2', 1), (58, 42, 3, 'e2', 1), (20, 50.4, 1.9, 'e1', 0), (67, 50.4, 1.9, 'e1', 0), (35, 31.6, 1.8, 'e2', 0), (51, 31.6, 1.8, 'e2', 0)): eyeball(c, x, y, r, m, b if k else 1)
        tent(c, 12, 62, -1, t, .62, .05); tent(c, 73, 62, 1, t+.8, .62, .05)
    return c

# ───────── 네발짐승
def leg(c, x, y0, fx, fy, r, m, lb, hind, paw=None, G=69, pw=1.0, claws=None, band=None):
    h = G-y0; pm = paw or m; F = (x+fx, G+fy)
    if hind: P = [(x, y0, r*1.7), (x+3+fx*.35, y0+h*.40+fy*.3, r*1.15), (x-2.6+fx*.85, y0+h*.68+fy*.8, r*.72), (F[0]-.4, F[1]-3, r*.7)]
    else: P = [(x, y0, r*1.45), (x-1.4+fx*.2, y0+h*.38+fy*.35, r*1.05), (x+.4+fx*.72, y0+h*.68+fy*.8, r*.78), (F[0], F[1]-3, r*.72)]
    c.limb(P, m, R=r*1.3, lb=lb, shadow=.16)
    if band: c.limb([(P[2][0]*.4+P[3][0]*.6-r, P[2][1]*.4+P[3][1]*.6, 1.4), (P[2][0]*.4+P[3][0]*.6+r, P[2][1]*.4+P[3][1]*.6, 1.4)], band, R=1.4)
    c.poly([(F[0]-r*1.0, F[1]-3.4), (F[0]+r*.6*pw, F[1]-4), (F[0]+r*1.9*pw, F[1]-1.6), (F[0]+r*1.9*pw, F[1]), (F[0]-r*1.0, F[1])], pm, R=2.4, lb=lb+.06, shadow=.1)
    for k in (.55, 1.25):
        c.line([(F[0]+r*k*pw, F[1]-1.8), (F[0]+r*k*pw+.2, F[1])], .3, -.34)
        if claws: c.poly([(F[0]+r*(k+.2)*pw, F[1]-1.6, 's'), (F[0]+r*(k+.75)*pw, F[1]-1.2, 's'), (F[0]+r*(k+1.0)*pw, F[1]+.6, 's')], claws, smooth=False, R=1, line=False, shadow=0)
def jag(c, inner, outer, m, deep=.45, **k):
    # 뾰족한 털 다발: inner(안쪽 길)과 outer(끝점들) 사이를 톱니로 채움. 다발마다 결을 한 줄씩
    n = len(outer); I = cr(inner, closed=False, n=8)
    def at(t): return I[min(len(I)-1, int(round(t*(len(I)-1))))]
    P = [p for p in inner]
    for i in range(n-1, -1, -1):
        P.append((outer[i][0], outer[i][1], 's'))
        if i:
            mx, my = (outer[i][0]+outer[i-1][0])/2, (outer[i][1]+outer[i-1][1])/2; q = at((i-.5)/(n-1)); P.append((mx+(q[0]-mx)*deep, my+(q[1]-my)*deep))
    k.setdefault('R', 5); c.poly(P, m, **k)
    for i in range(n):
        q = at(i/(n-1)); o = outer[i]; c.line([(o[0]*.25+q[0]*.75, o[1]*.25+q[1]*.75, .3), (o[0]*.8+q[0]*.2, o[1]*.8+q[1]*.2, .5)], 0, +.15)
        if i:
            mx, my = (outer[i][0]+outer[i-1][0])/2, (outer[i][1]+outer[i-1][1])/2; q = at((i-.5)/(n-1)); c.line([(mx+(q[0]-mx)*deep, my+(q[1]-my)*deep), (mx+(q[0]-mx)*.86, my+(q[1]-my)*.86)], .45, -.26)
def tuft(c, L, m, wd=2.4, lb=0, **k):
    for x, y, a, l in L: c.feather(x, y, a, l, wd, m, shaft=False, lb=lb, **k)
WF = ramp('#080a18','#161c38','#26305a','#3c4a82','#5a6cac','#8c9cd4','#ccd8fa')
WM = ramp('#1c2c50','#46649c','#7ca0d0','#b4d4f0','#dceefc','#ffffff','#ffffff')
M_FEN = dict(f=WF, m=WM, ink=INK, wht=WHT, st=STEEL, claw=ramp('#1a1c2c','#4c5068','#8c90a8','#c8ccd8','#f0f2f8','#ffffff','#ffffff'), rune=ramp('#043448','#0c6c94','#18a8d4','#50e0fc','#a8f8ff','#ecffff','#ffffff'), mouth=ramp('#2a0410','#5c1020','#942030','#c84450','#ec7c7c','#ffb8b0','#ffffff'))
def fenrir(p):
    c = base(96, 74, 6, 2); g = p.get; tl = g('ta', 0); hs = g('hs', 0); by = g('by', 0)
    with c.at(0, by, g('lean', 0), 42, 46):
        c.poly([(23, 37), (14, 32+tl*.6), (4, 26+tl, 's'), (5, 32+tl), (-4, 33+tl*1.2, 's'), (0, 38+tl), (-5, 43+tl*1.2, 's'), (3, 44+tl), (1, 50+tl, 's'), (10, 48+tl*.5), (22, 47)], 'f', R=6, lb=-.02, pat=fur(190, amp=.16, wd=1.6))
        c.poly([(4, 26+tl), (8, 33+tl), (6, 38+tl, 's'), (9, 41+tl), (7, 47+tl), (-6, 52+tl), (-8, 30+tl)], 'm', R=5, clip=True, line=False, shadow=0, lb=.02)
    with c.at(0, by*.5):
        leg(c, 28, 45, g('h0', 4)+3, g('h0y', 0), 3.3, 'f', -.14, True, 'f', claws='claw'); leg(c, 56, 47, g('f0', 5)+2, g('f0y', 0), 3.3, 'f', -.14, False, 'f', claws='claw')
    with c.at(0, by, g('lean', 0), 42, 46):
        c.poly([(16, 44), (19, 36), (28, 33), (40, 34), (50, 29), (62, 33), (65, 44), (59, 53), (48, 55), (36, 51), (26, 53), (18, 51)], 'f', R=10, pat=fur(172, amp=.17, ln=4, wd=1.6), shadow=.2)
        jag(c, [(22, 37), (34, 36), (48, 33)], [(16, 30), (24, 27), (32, 27.4), (40, 26)], 'm', R=3.4, lb=-.02, deep=.55, shadow=.2)
        c.poly([(29, 49), (38, 48), (48, 52), (54, 54), (46, 57, 's'), (43, 53.6), (38, 55, 's'), (35, 51.6)], 'm', R=3, lb=-.16, pat=fur(100))
        for q in ([(26, 41), (30, 38), (29, 44), (33, 41)], [(39, 41), (42, 37.6), (42.4, 45)]):
            c.limb([(x, y, .75) for x, y in q], 'rune', n=1, flat=.62+.2*g('gl', 0), line=False, shadow=0)
    with c.at(0, by*.5):
        leg(c, 23, 45, g('h1', -1), g('h1y', 0), 3.7, 'f', .03, True, 'f', claws='claw', band='st'); leg(c, 51, 47, g('f1', 0), g('f1y', 0), 3.7, 'f', .03, False, 'f', claws='claw', band='st')
    with c.at(0, by, g('lean', 0), 42, 46):
        # 서릿빛 갈기
        jag(c, [(56, 18), (50, 30), (52, 44), (64, 48)], [(47+hs*.5, 9), (39+hs, 15), (34+hs, 24), (31+hs, 34), (33+hs*.8, 44), (39+hs*.6, 53), (47, 59), (56, 60), (64, 55)], 'm', R=9, lb=-.04, shadow=.3, deep=.42)
        jag(c, [(58, 18), (55, 30), (57, 41), (66, 43)], [(51+hs*.4, 13), (45+hs*.8, 21), (42+hs*.8, 30), (43+hs*.6, 40), (49+hs*.4, 48), (57, 52), (65, 49)], 'm', R=8, lb=.06, shadow=.24, deep=.45)
        # 목의 끊어진 사슬
        c.limb([(50, 41, 2), (57, 46, 2.2), (64, 44, 2)], 'st', R=2, shadow=.3)
        for x, y in ((57, 50), (58.4+hs*.4, 53.6), (57.6+hs*.8, 57)): c.ell(x, y, 1.7, 2.1, 'st', R=1.4, shadow=.14)
        with c.at(g('hx', 0), g('hy', 0), g('hr', 0), 58, 34):
            c.poly([(55, 20), (54, 6, 's'), (61, 13), (63, 20)], 'f', R=3, lb=-.1); c.poly([(56.4, 17), (56, 9.6, 's'), (60, 15)], 'm', flat=.3, clip=True, line=False, shadow=0)
            o = g('bk', 0)
            c.poly([(64, 34), (72, 35+o*.6), (80, 34+o*1.2), (81, 36.4+o*1.3), (74, 39.6+o), (64, 40)], 'f', R=3, lb=-.1)
            if o > .5:
                c.poly([(66, 33), (80, 32), (79, 35+o*1.1), (68, 37+o*.6)], 'mouth', R=3, line=False, shadow=0)
                for x in (71, 75, 78): c.poly([(x-1, 35.6+o*1.0, 's'), (x+1, 35.6+o*1.0, 's'), (x, 33+o*.8, 's')], 'wht', smooth=False, flat=.8, line=False, shadow=0)
            c.poly([(52, 30), (53, 20), (60, 15), (68, 17.6), (73, 23), (82, 26.6), (85.4, 29), (84, 33), (76, 35), (68, 36.4), (60, 39), (54, 36)], 'f', R=7, lb=.08, shadow=.3, pat=fur(190, amp=.12))
            c.poly([(62, 33), (68, 28.6), (76, 29.6), (83, 31.6), (76, 35), (68, 36.4), (62, 38)], 'm', clip=True, R=4, line=False, shadow=0, lb=-.05)
            c.poly([(82, 25.6), (86.4, 27), (86, 30.4), (82.6, 30)], 'ink', R=2, flat=.1, shadow=0)
            for x in (72, 77): c.poly([(x, 34.4, 's'), (x+2.4, 34, 's'), (x+1.2, 38, 's')], 'wht', smooth=False, flat=.8, line=False, shadow=.1)
            c.poly([(57, 19), (62, 3.4, 's'), (67, 14), (66, 20)], 'f', R=3, lb=.05); c.poly([(60, 16), (62.6, 7.6, 's'), (65, 15)], 'm', flat=.45, clip=True, line=False, shadow=0)
            c.line([(66, 20), (73, 23.6)], .6, -.25)
            c.stamp(64, 20, ['KKK....', 'KKKKKK.', '.WRRRKK', '..RWRK.', '...KK..'] if not g('blink') else ['.......', 'KK.....', '.KKKKKK', '.......'], {'K': hx('#080a18'), 'W': hx('#ecffff'), 'R': hx('#50e0fc')})
            c.poly([(60, 23), (63, 20.6), (64, 24, 's'), (61.6, 28, 's')], 'rune', flat=.6+.2*g('gl', 0), smooth=False, line=False, shadow=0)
    return c
RW = ramp('#2c2450','#6c64a0','#a49ccc','#d4d0ec','#f0eefc','#ffffff','#ffffff')
M_MOON = dict(f=RW, ink=INK, wht=WHT, pink=ramp('#5c2448','#a0487c','#d878a4','#f4a8c4','#ffd0e0','#ffecf2','#ffffff'), cr=ramp('#1c2c6c','#3c5cb4','#6c94ec','#a0c8ff','#d4ecff','#ffffff','#ffffff'), gold=GOLD,
              nt=ramp('#120c34','#241c60','#3c3090','#5c4cc0','#8c7ce4','#c0b4ff','#f0ecff'))
def moon(p):
    c = base(92, 74, 4, 2); g = p.get; by = g('by', 0); hs = g('hs', 0); ta = g('ta', 0)
    with c.at(0, by, g('lean', 0), 40, 50):
        # 밤하늘 꼬리구름
        for x, y, r in ((13, 47+ta*.5, 7), (8, 41+ta, 5.4), (12, 35+ta*1.3, 4.6), (7, 30+ta*1.6, 3.2)): c.ell(x, y, r, r*.92, 'nt', R=r, lb=.02, shadow=.12)
        for x, y in ((11, 45), (15, 49), (7, 40), (12, 34)): c.ell(x, y+ta*.8, .75, .75, 'gold', flat=.9, line=False, shadow=0)
    with c.at(0, by*.5):
        leg(c, 32, 50, g('h0', 4)+4, g('h0y', 0), 3.4, 'f', -.13, True, pw=1.5); leg(c, 55, 51, g('f0', 5)+2, g('f0y', 0), 2.5, 'f', -.13, False)
    with c.at(0, by, g('lean', 0), 40, 50):
        c.poly([(14, 52), (17, 41), (26, 34.6), (37, 36), (47, 37), (58, 36), (63, 44), (60, 54), (50, 58), (38, 57), (26, 61), (17, 60)], 'f', R=11, pat=fur(170, amp=.10, ln=4), shadow=.2)
        # 안장 천: 밤하늘과 초승달
        c.poly([(27, 34, 's'), (38, 35.4), (47, 36.6, 's'), (49, 49, 's'), (44, 54), (37, 56, 's'), (31, 53), (25, 48, 's')], 'nt', R=8, shadow=.26); c.limb([(25.4, 47.6, .9), (31, 53, .9), (37, 55.6, .9), (44, 53.6, .9), (48.6, 48.8, .9)], 'gold', R=1, shadow=.1)
        c.poly([(40, 40, 's'), (35, 41), (33, 45), (35.4, 49), (41, 50, 's'), (37.6, 47.6), (37, 43)], 'gold', R=2, lb=.12, shadow=.1)
        for x, y in ((43, 42), (44.6, 47), (30, 40)): c.ell(x, y, .8, .8, 'gold', flat=.95, line=False, shadow=0)
    with c.at(0, by*.5):
        leg(c, 24, 50, g('h1', -1)+4, g('h1y', 0), 4.2, 'f', .03, True, pw=1.5); leg(c, 52, 51, g('f1', 0), g('f1y', 0), 2.8, 'f', .03, False)
    with c.at(0, by, g('lean', 0), 40, 50):
        jag(c, [(54, 30), (54, 38), (60, 43), (68, 42)], [(46+hs*.6, 32), (43+hs*.7, 40), (46+hs*.6, 48), (52+hs*.4, 54), (59, 57), (66, 53)], 'f', R=7, lb=.03, shadow=.28, deep=.5)
        with c.at(g('hx', 0), g('hy', 0), g('hr', 0), 58, 38):
            # 귀 둘 (먼 쪽·가까운 쪽)
            for dx, a, lb in ((4, -8, -.12), (0, 0, .03)):
                with c.at(dx, 0, a+hs*2.4-(g('er', 0)), 56, 26):
                    c.poly([(53, 28), (47, 18), (41, 6), (39, -5, 's'), (47, 0), (54, 11), (60, 24)], 'f', R=4, lb=lb, shadow=.22); c.poly([(54, 22), (48.6, 12), (43, 1, 's'), (49.6, 7), (56, 20)], 'pink', R=3, clip=True, line=False, shadow=0, lb=-.04)
            c.poly([(48, 36), (49, 27), (55, 21.6), (64, 22), (71, 27), (75, 33), (74, 39), (67, 43), (58, 44), (51, 42)], 'f', R=9, lb=.08, shadow=.28)
            c.poly([(66, 34), (74, 33), (75.4, 37), (71, 41.4), (65, 40.6)], 'f', R=3, lb=.12, shadow=.06)
            c.stamp(73, 33, ['PP', 'Pp'], {'P': hx('#e87ca4'), 'p': hx('#a84878')}); c.line([(74, 37), (71, 39)], .4, -.3)
            c.stamp(61, 28, ['.KKK.', 'KVVWK', 'KVVVK', 'KvvvK', '.KKK.'] if not g('blink') else ['.....', '.....', 'K...K', '.KKK.', '.....'], {'K': hx('#1c1040'), 'V': hx('#7c50e0'), 'v': hx('#c8a0ff'), 'W': hx('#ffffff')})
            c.stamp(58, 35, ['pp.', '.pp'], {'p': hx('#ffb8d0')})
            # 가지 친 수정 뿔
            crystal(c, 66, 17, -14, 12, 2.2, 'cr', -.02); crystal(c, 70, 9.6, -112, 12, 2.2, 'cr', -.02); crystal(c, 71, 8, -24, 11, 2, 'cr', -.02); crystal(c, 62.6, 24, -62, 32, 3.2, 'cr', .04); c.ell(63.4, 23.6, 3.2, 2, 'gold', R=2, ang=30)
            c.poly([(58, 24.4, 's'), (55.6, 25), (55, 28), (57, 30.4, 's'), (56.8, 27)], 'gold', flat=.7, line=False, shadow=0)
    for i, (x, y) in enumerate(g('sp', [])): c.stamp(x, y, [['.W.', 'WWW', '.W.'], ['W']][i % 2], {'W': hx('#fff4b0')})
    return c
TS = ramp('#0c160c','#1c3018','#345026','#527436','#7c9c4c','#b0c874','#e8f4b4')
SH = ramp('#141014','#2e2624','#4e4238','#726454','#988a74','#c0b49c','#ece4d0')
M_MTN = dict(f=TS, sh=SH, ink=INK, wht=WHT, snow=ramp('#4c5c84','#8ca0c4','#bccce4','#e0ecf8','#f8fcff','#ffffff','#ffffff'), moss=ramp('#0c1c10','#1c3c1c','#305c24','#4c8430','#78ac40','#b0d464','#e8f8a8'), wat=ramp('#0c3868','#1c64a8','#3498dc','#6cc8f8','#b4ecff','#f0fcff','#ffffff'),
             bel=ramp('#2c1c0c','#64481e','#987234','#c8a050','#e8cc80','#fcecb8','#ffffff'), claw=ramp('#2a2018','#6a5a48','#a49478','#d8ccb0','#f0e8d4','#ffffff','#ffffff'), wd=ramp('#1c0e08','#4a2a14','#744422','#9c6434','#c08a50','#e0b47c','#ffe4b8'))
def mountain(p):
    c = base(98, 74, 4, 4); g = p.get; by = g('by', 0)
    def peak(x, y, w, h, lb, snow=True):
        c.poly([(x-w, y, 's'), (x-w*.55, y-h*.42, 's'), (x-w*.3, y-h*.6, 's'), (x, y-h, 's'), (x+w*.25, y-h*.66, 's'), (x+w*.6, y-h*.38, 's'), (x+w, y, 's')], 'sh', smooth=False, R=7, lb=lb, pat=noise(.10, 2.4, int(x)), shadow=.24)
        c.poly([(x, y-h), (x+w*.25, y-h*.66), (x+w*.6, y-h*.38), (x+w, y), (x+w*.2, y), (x+w*.06, y-h*.5)], 'sh', smooth=False, flat=.30+lb, clip=True, line=False, shadow=0)
        if snow: c.poly([(x, y-h-1, 's'), (x+w*.34, y-h*.56, 's'), (x+w*.16, y-h*.62, 's'), (x+w*.04, y-h*.46, 's'), (x-w*.12, y-h*.60, 's'), (x-w*.36, y-h*.48, 's'), (x-w*.32, y-h*.62, 's')], 'snow', smooth=False, R=3, clip=True, line=False, shadow=0, lb=.02)
    with c.at(0, by*.5):
        for x, f, fy in ((29, g('h0', 2), g('h0y', 0)), (65, g('f0', 3), g('f0y', 0))): c.limb([(x, 50, 7), (x+1+f*.4, 58+fy*.6, 6), (x+1+f, 65+fy, 5.4)], 'f', R=6, lb=-.16, pat=scallop(3.6, .16))
    with c.at(0, by, g('lean', 0), 44, 54):
        t = g('ta', 0); c.poly([(12, 50), (5, 53+t), (0, 58+t, 's'), (7, 59+t), (16, 57)], 'f', R=3, lb=-.05, pat=scallop(3, .16))
        # 산봉우리
        peak(24, 34, 15, 25, -.06); peak(64, 34, 15, 23, -.04); peak(43, 36, 20, 41, .04)
        c.limb([(45, 5, .9), (47, 14, 1.2), (45, 20, 1.4), (48, 29, 1.8), (47, 36, 2.6)], 'wat', R=2, lb=.12, shadow=.1)
        # 등딱지
        c.poly([(7, 50), (9, 40), (18, 32.6), (30, 30), (44, 32), (58, 30), (70, 33), (79, 41), (81, 50), (70, 55), (44, 57), (18, 55)], 'sh', R=11, lb=.0, shadow=.3, pat=noise(.07, 3))
        for q in ([(22, 33), (20, 42), (24, 53)], [(38, 32), (35, 43), (38, 55)], [(56, 32), (54, 43), (56, 55)], [(70, 34), (71, 43), (68, 53)], [(9, 43), (20, 42), (35, 43), (54, 43), (71, 43), (79, 44)]): c.line(q, .6, -.28)
        for x, y in ((14, 38), (28, 37), (45, 37.6), (63, 37), (75, 39.6), (15, 48), (29, 49), (46, 50), (62, 49), (75, 48)): c.line([(x-3, y-.6), (x+2.4, y-1.4)], .8, +.16)
        c.poly([(8, 44), (10, 37), (19, 31), (31, 28.6), (44, 31), (58, 28.6), (70, 31.6), (79, 39.6), (80, 44, 's'), (75, 41), (72, 46, 's'), (67, 38), (62, 42, 's'), (56, 36), (50, 41, 's'), (44, 37), (37, 43, 's'), (31, 36), (25, 41, 's'), (20, 37), (15, 43, 's'), (12, 41)], 'moss', R=4, shadow=.2, pat=noise(.14, 1.8, 3))
        # 나무 몇 그루
        for x, y, s in ((14, 34, 1), (31, 30, .85), (56, 30, .9), (73, 34.6, 1)):
            c.limb([(x, y, .9), (x, y-3, .8)], 'wd', R=1)
            for k in (0, 1, 2): c.poly([(x-(4.4-k)*s, y-1.6-k*3*s, 's'), (x, y-(8.4+k*3)*s, 's'), (x+(4.4-k)*s, y-1.6-k*3*s, 's')], 'moss', smooth=False, R=2.4, lb=-.06+k*.05, shadow=.16)
        c.poly([(7, 50), (18, 55), (44, 57.4), (70, 55), (81, 50), (79, 56), (66, 61), (44, 62.6), (22, 61), (9, 56)], 'bel', R=4, shadow=.24, pat=scallop(6, .12))
    with c.at(0, by, g('lean', 0), 44, 54):
        with c.at(g('hx', 0), g('hy', 0), g('hr', 0), 74, 50):
            c.limb([(72, 50, 6.4), (79, 47, 6), (84, 43, 5.4)], 'f', R=6, lb=-.02, pat=scallop(3.2, .18, 0), shadow=.3)
            o = g('bk', 0)
            if o: c.poly([(84, 44), (94, 45+o), (95, 47.4+o), (86, 49+o*.6)], 'f', R=2.4, lb=-.14)
            c.poly([(77, 38), (80, 31.6), (87, 30.4), (93.4, 34), (97, 40), (96.4, 45), (90, 46.6), (81, 47)], 'f', R=6, lb=.08, shadow=.28, pat=noise(.05, 2))
            c.line([(86, 44), (92, 42.6), (96.6, 43)], .5, -.34); c.poly([(94, 38, 's'), (98.4, 41), (97.4, 45.6, 's'), (94.4, 43)], 'claw', R=2, lb=-.04)
            for x, y, a, l in ((81, 33, -150, 9), (85, 31, -128, 10)): c.feather(x, y, a, l, 1.7, 'claw', shaft=False, R=1.8)
            c.stamp(88, 35, ['KKK.', '.YKY', '.YYY'] if not g('blink') else ['....', 'KKKK', '....'], {'K': hx('#0c160c'), 'Y': hx('#ffc840')})
            for x, l in ((84, 8), (87, 10), (90, 7)): c.feather(x, 46.4, 100, l, 1.5, 'moss', shaft=False, lb=.05)
    with c.at(0, by*.5):
        for x, f, fy in ((21, g('h1', -1), g('h1y', 0)), (58, g('f1', 0), g('f1y', 0))):
            c.limb([(x, 52, 7.6), (x+f*.4, 60+fy*.6, 6.8), (x+f, 65.6+fy, 6.4)], 'f', R=7, lb=.03, pat=scallop(3.8, .18), shadow=.26)
            for k in (-4, 0, 4): c.poly([(x+f+k-1.6, 67.6+fy, 's'), (x+f+k, 65.6+fy), (x+f+k+1.8, 67.6+fy, 's'), (x+f+k+1.6, 71.6+fy), (x+f+k-1.4, 71.6+fy)], 'claw', R=1.6, shadow=.12)
    return c
BF = ramp('#0c1410','#143024','#1c5038','#2c7a4c','#50a860','#94d484','#e0f8b8')
M_BAS = dict(f=BF, ink=INK, wht=WHT, w=ramp('#180a28','#381858','#5c2c88','#8848b8','#b478dc','#dcb0f8','#f8e8ff'), mem=ramp('#28081c','#5c1434','#942448','#c84058','#e87874','#ffb8a0','#ffecd8'), comb=RED, beak=ramp('#2a1206','#74380a','#b86a10','#f0a01c','#ffcc48','#ffec98','#ffffff'), gold=GOLD,
             bel=ramp('#2c240c','#64581e','#988c34','#c8c050','#e8e080','#fcf8b8','#ffffff'), claw=ramp('#1a1c2c','#4c5068','#8c90a8','#c8ccd8','#f0f2f8','#ffffff','#ffffff'), rf=ramp('#1c1408','#54400c','#947414','#d0ac28','#f0d858','#fff4a4','#ffffff'))
def batwing(c, sx, sy, k, lb, a=0):
    # 뼈 셋 + 피막 (sx, sy 어깨, k 크기, a 회전)
    with c.at(0, 0, a, sx, sy):
        S, E, W_ = (sx, sy), (sx-7*k, sy-15*k), (sx-14*k, sy-26*k); T = [(sx-36*k, sy-24*k), (sx-36*k, sy-8*k), (sx-26*k, sy+5*k), (sx-10*k, sy+8*k)]
        c.poly([S, E, W_+('s',), T[0]+('s',), (sx-30*k, sy-14*k), T[1]+('s',), (sx-27*k, sy-4*k), T[2]+('s',), (sx-16*k, sy+1*k), T[3]+('s',)], 'mem', R=8, lb=lb-.02, shadow=.18)
        for t in T[:3]: c.limb([(W_[0], W_[1], 1.3*k), (t[0]*.5+W_[0]*.5, t[1]*.5+W_[1]*.5-1, 1.0*k), (t[0], t[1], .5)], 'w', R=1.4, lb=lb+.02, shadow=.16)
        c.limb([S+(2.8*k,), E+(2.2*k,), W_+(1.7*k,)], 'w', R=2.6, lb=lb+.08, shadow=.2); c.feather(W_[0], W_[1], -70, 7*k, 1.3*k, 'claw', shaft=False, R=1.4)
def basilisk(p):
    c = base(98, 80, 10, 6); g = p.get; by = g('by', 0); wa = g('wa', 0); ta = g('ta', 0)
    with c.at(0, by, g('lean', 0), 42, 48):
        batwing(c, 48, 34, .86, -.14, wa*.8+16)
        # 뱀 꼬리
        c.limb([(30, 47, 7), (20, 52+ta*.3, 5.6), (10, 56+ta*.5, 4.4), (1, 53+ta, 3.4), (-3, 44+ta*1.3, 2.6), (2, 37+ta*1.5, 2), (8, 38+ta*1.7, 1.4)], 'f', R=5, lb=-.02, pat=scallop(3.2, .2, 0))
        c.poly([(7, 36+ta*1.7), (12, 32+ta*1.7, 's'), (13, 38+ta*1.7), (17, 40+ta*1.7, 's'), (9, 42+ta*1.7)], 'w', R=2.4)
        for x, y, a in ((22, 47, -118), (15, 51, -112), (8, 52, -104), (2, 48.6, -150)): c.feather(x, y+ta*.6, a, 6, 1.7, 'w', shaft=False, R=1.8)
    with c.at(0, by*.4):
        chick(c, 47, g('f0', 5), g('f0y', 0), -.12)
    with c.at(0, by, g('lean', 0), 42, 48):
        c.poly([(24, 46), (27, 37), (36, 32), (47, 31), (57, 30), (62, 38), (60, 48), (52, 56), (40, 57), (29, 54)], 'f', R=10, pat=scallop(3.8, .2, 150), shadow=.22)
        c.poly([(56, 34), (62, 38), (60, 48), (52, 56), (44, 57.4), (50, 50), (54, 43)], 'bel', clip=True, R=6, line=False, shadow=0)
        for y in (40, 44, 48, 52): c.line([(53-(y-40)*.5, y+1.4), (62-(y-40)*.4, y-.4)], .45, -.24)
    with c.at(0, by*.4):
        chick(c, 38, g('f1', -1), g('f1y', 0), .05)
    with c.at(0, by, g('lean', 0), 42, 48):
        # 목과 금빛 목깃
        c.limb([(54, 40, 8.6), (59, 30, 7), (61, 21, 6)], 'f', R=7, lb=.02, pat=scallop(3.2, .18, 110), shadow=.24)
        for i in range(7): c.feather(51+i*2.3, 33+abs(i-3)*-.4+2, 158-i*21+g('hs', 0)*2, 12, 2.7, 'rf', shaft=False, lb=.0+(i % 2)*.05, shadow=.22)
        for i in range(6): c.feather(54+i*2.0, 28, 160-i*24+g('hs', 0)*2, 9, 2.4, 'rf', shaft=False, lb=.1, shadow=.18)
        with c.at(g('hx', 0), g('hy', 0), g('hr', 0), 61, 22):
            o = g('bk', 0)
            # 볏은 왕관처럼
            for x, y, a, l in ((55, 13, -152, 9), (57, 11, -128, 12), (60, 9.6, -104, 14), (64, 10, -82, 12), (67, 11.4, -62, 8)): c.feather(x, y, a, l, 2.6, 'comb', shaft=False, R=2.6)
            if o: c.poly([(68, 19), (76, 21+o*.7), (80, 24+o, 's'), (74, 25+o), (67, 24)], 'beak', R=2, lb=-.14)
            c.poly([(52, 20), (53, 13), (59, 9), (66, 9.6), (71, 14), (71, 20), (66, 25), (57, 26)], 'f', R=7, lb=.10, shadow=.26, pat=noise(.05, 2))
            c.limb([(54, 13.6, 1.7), (60, 10.6, 1.9), (67, 12, 1.7)], 'gold', R=1.8, shadow=.2); c.ell(60.4, 10.6, 1.4, 1.5, 'mem', R=1.4, lb=.1, shadow=.1)
            c.poly([(68, 13), (74, 12.6), (81, 16), (84.6, 23, 's'), (79, 20.8), (73, 21.4), (68, 20)], 'beak', R=3.6, lb=.04, shadow=.16); c.stamp(75, 15, ['X'], {'X': hx('#74380a')})
            c.poly([(66, 24), (70, 24), (71, 30+g('hs', 0)*.4), (68, 32.6+g('hs', 0)*.4), (65.4, 29)], 'comb', R=2.4)
            c.stamp(61, 14, ['KKKK..', '.KPWKK', '.KPkPK', '..KKK.'] if not g('blink') else ['......', '......', '.KKKKK', '......'], {'K': hx('#0c1410'), 'P': hx('#f050c8'), 'W': hx('#ffe0ff'), 'k': hx('#400830')})
        batwing(c, 42, 37, 1.0, .03, wa)
    return c
def chick(c, x, f, fy, lb):
    c.poly([(x-6, 46), (x+6, 45), (x+6.4+f*.2, 53), (x+2+f*.4, 58+fy*.4), (x-3+f*.4, 57+fy*.4), (x-6, 52)], 'f', R=5, lb=lb, pat=scallop(3.2, .18))
    X = x+f; c.limb([(x+f*.4, 56+fy*.4, 2.3), (X-1.6, 61+fy*.8, 1.8), (X, 66+fy, 1.8)], 'beak', R=2, lb=lb)
    for dx in (-5, 3, 7): c.limb([(X, 66.4+fy, 1.6), (X+dx*.6, 67+fy, 1.4), (X+dx, 69+fy, 1.0)], 'beak', R=1.5, lb=lb+.05, shadow=.08); c.limb([(X+dx, 69+fy, .9), (X+dx*1.3, 70+fy, .4)], 'claw', R=.8, line=False, shadow=0)
SP = dict(slime_king=(M_KING, king), slime_glacier=(M_GLAC, glacier), slime_volcano=(M_VOLC, volcano), slime_abyss=(M_ABYS, abyss), fenrir=(M_FEN, fenrir), moon_rabbit=(M_MOON, moon), mountain_turtle=(M_MTN, mountain), basilisk=(M_BAS, basilisk))
if __name__ == '__main__':
    import sys
    ims = []
    for n, (M, f) in SP.items():
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        ims.append(f({}).render(M))
    H = max(i.shape[0] for i in ims); W = max(i.shape[1] for i in ims); k = 4
    s = Image.new('RGBA', (W*k*min(4, len(ims)), H*k*((len(ims)+3)//4)), (70, 66, 80, 255))
    for j, i in enumerate(ims): s.alpha_composite(Image.fromarray(i).resize((i.shape[1]*k, i.shape[0]*k), 0), ((j % 4)*W*k, (j//4)*H*k))
    s.save('/home/claude/work/evo4a.png')
