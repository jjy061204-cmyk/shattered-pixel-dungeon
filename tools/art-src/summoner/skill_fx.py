# 4성 이상 소환수의 단순 평타와, 배운 기술이 터질 때의 기술별 이펙트 (12-24, 사용자 요청: '평타는 간단하게, 기술은 배운 뒤에 그 기술 관련 이펙트')
#  effects/skill/basic_{fine,coarse}.png  평타 6장 x 32줄 (48·24칸) — 모양 하나만, 줄 = SummonSignature 차례
#  effects/skill/bolt_{fine,coarse}.png   평타 투사체 4장 x 32줄 (32x16·16x8)
#  effects/skill/skill_{fine,coarse}.png  기술별 8장 x 36줄 (64·32칸, 가로 16칸 시트) — KEYS 차례 = SkillFx.java 상수. W로 칠한 줄은 기술 빛깔로 물들임
#  fine = 0.5배로 그리는 촘촘한 도트(기존 4성 여덟·5성), coarse = 굵은 도트(진화형 16종)
import math, os, sys
import numpy as np
from PIL import Image
import legend_fx as L, summon_fx as S, tone
from legend_fx import C, seg, eo, hs, n2, D, rp, S45
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'effects', 'skill')
mx = lambda a, b: tuple((x+y)//2 for x, y in zip(a, b))
def ramp(n):
    p = dict((s[0], s[1]) for s in S.SPEC)[n]; return np.array([p[0], p[1], p[2], mx(p[2], p[3]), p[3], mx(p[3], p[4]), p[4]], np.uint8)
RP = {n: ramp(n) for n in S.ORDER}; RP.update(astrea=L.BLUE, lunaris=L.GOLD, elysia=L.HOLY, garon=L.FIRE, silphina=L.WIND, barkan=L.STEEL, kael=L.RED, freya=L.ICE)
# ── 평타: 한 가지 모양
def drop(c, x, y, r, R): c.orb(x, y, r, R, True); c.shard(x, y-r*.4, -90*D, r*1.9, r*.7, R, .1, False)
def cut(ang=-42, L_=16, w=2.6): return lambda c, t, R: c.cut(0, 0, ang*D, L_, w, R, t*.95)
def claw(n=3, ang=52, L_=12): return lambda c, t, R: [c.cut((k-(n-1)/2)*6.5, -(k-(n-1)/2)*2, ang*D, L_-abs(k-(n-1)/2)*2, 1.9, R, seg(t, k*.07, .9+k*.05)) for k in range(n)]
def pop(kind):
    def f(c, t, R):
        c.al = .6; c.ring(0, 0, 4+9*eo(t), 1.8*(1-t*.6), R, 1, seg(t, .5, 1)); c.al = 1.; q = math.sin(math.pi*min(1, t*.85+.18))
        if kind == 'star': c.star(0, 0, 8.5*q, R, -90*D+t)
        elif kind == 'flake': c.flake(0, 0, 9.5*q, R, .3, False)
        elif kind == 'glint': c.glint(0, 0, 11*q, R)
        elif kind == 'flame': c.tongue(0, 8, 17*q, 5, R, t*5)
        elif kind == 'drop': [drop(c, math.cos(a)*(3+8*t), -2+math.sin(a)*(3+7*t)+5*t*t, 2.7*(1-t*.6), R) for a in (-2.5, -1.57, -.6)]
    return f
def thud(c, t, R): c.burst(0, 0, 13*eo(seg(t, 0, .35))*(1-seg(t, .4, 1)), 7, R, .3, 2, .4); c.al = .55; c.ring(0, 0, 5+10*eo(t), 2.4*(1-t), R, 1, seg(t, .5, 1)*.8); c.al = 1.
def pierce(c, t, R): c.cut(0, 0, -6*D, 16, 2.4, R, t); c.glint(6, -1, 8*(1-seg(t, .1, .8)), R)
def xcut(c, t, R): c.cut(0, 0, -45*D, 13, 2.2, R, seg(t, 0, .85)); c.cut(0, 0, 45*D, 13, 2.2, R, seg(t, .12, 1))
BASIC = dict(monolith_golem=thud, minotaur=cut(-48, 17, 3.4), harpy=claw(), siren=pop('glint'), mermaid=pop('drop'), griffin=claw(3, 58, 13), unicorn=pierce, dullahan=cut(-55, 17, 2.8), slime_king=pop('drop'), glacier_slime=pop('flake'), volcano_slime=pop('flame'), abyss_slime=thud, goblin_king=pop('flame'), earth_lord=thud, fairy_queen=pop('glint'), moon_rabbit=thud, mush_lord=pop('drop'), aurora_fly=pop('glint'), dragon_kobold=claw(3, 55), fenrir=claw(2, 60, 14), mountain_turtle=thud, elder_treant=thud, frog_king=thud, basilisk=pierce, astrea=cut(-42, 17, 2.4), lunaris=pop('star'), elysia=pop('glint'), garon=cut(-50, 18, 3.8), silphina=pierce, barkan=thud, kael=xcut, freya=pop('flake'))
def bolt(c, n, f):
    R = RP[n]; p = f/4
    if n in ('abyss_slime', 'frog_king'): return
    if n == 'silphina': L.arrow(c, 14, 0, 0, 20); return
    for i, (x, r) in enumerate(((-2, 2.3), (-7, 1.5), (-11, .95))): c.orb(x-(f % 2), math.sin(p*6.28+i)*1.1, r*max(1, c.q*.75), R, False, .1)
    if n == 'lunaris': c.star(6, 0, 6, R, p*72*D)
    elif n == 'kael': a = p*360*D; c.shard(6-math.cos(a)*6, -math.sin(a)*6, a, 12, 2.6, L.METAL, .4)
    elif n in ('freya', 'glacier_slime'): c.shard(-1, 0, 0, 14, 3.2, R, .35)
    else: c.orb(6, 0, 4.4, R, True)
# ── 배운 기술
W = np.array([(70, 70, 76), (120, 120, 128), (164, 164, 170), (198, 198, 204), (224, 224, 228), (244, 244, 246), (255, 255, 255)], np.uint8)
BLOOD = L.RED; POI = rp('0c3010', '1c7020', '48b030', '88dc48', 'bcf478', 'ecffb8', 'ffffff'); YEL = rp('604008', 'b88010', 'f0c020', 'ffe050', 'fff090', 'fffcd0', 'ffffff'); PINK = rp('5c1040', 'b02878', 'f050a0', 'ff80c0', 'ffb0dc', 'ffe0f0', 'ffffff'); HEXR = L.VIO; GOO = rp('183008', '3c6810', '70a018', 'a4cc30', 'd0ec60', 'f0ffb0', 'ffffff'); DARK = L.SHAD; BLU = L.STEEL; BRN = L.ROCK
SK = ["..#####..", ".#######.", "#########", "##..#..##", "##..#..##", "####.####", ".#######.", "..#.#.#..", "..#.#.#.."]
HT = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]
def stamp(c, g, x, y, k, R, v=.9, ol=True):
    h, w = len(g), len(g[0]); u = np.floor((c.X-x)/k+w/2).astype(int); q = np.floor((c.Y-y)/k+h/2).astype(int); ok = (u >= 0) & (u < w) & (q >= 0) & (q < h); A = np.array([[ch == '#' for ch in r] for r in g]); m = np.zeros(ok.shape, bool); m[ok] = A[q[ok], u[ok]]; c.lay(m, v-.35*(q/h), R, ol)
def sw(t, a=.0, b=.72): return math.sin(math.pi*seg(t, a-.12, b+.28))**.7 if 0 < seg(t, a-.12, b+.28) < 1 else 0
def ground(c, t, R, r=20, w=2.6, al=.6): c.al = al; c.ring(0, 14, r*eo(t), w*(1-t*.5), R, .42, seg(t, .5, 1)*.95); c.al = 1.
def bleed(c, t): c.cut(0, -4, -40*D, 17, 2.4, BLOOD, t); [drop(c, x, -2+(6+16*seg(t, a, 1)**1.6), 2.5*(1-seg(t, .7, 1)), BLOOD) for x, a in ((-7, .15), (1, .05), (8, .25)) if t > a]
def poison(c, t): c.al = .5; c.puff(0, 2, 15*eo(t), POI, seg(t, .35, 1), 3, False, .8); c.al = 1.; [c.ring(x, 10-26*seg(t, a, 1), 3.4*(1-seg(t, .75, 1))+.8, 1.6, POI, 1, 0, 1) for x, a in ((-8, .0), (3, .15), (9, .05), (-2, .3)) if t > a]
def burn(c, t): [c.tongue(x, 14, h*sw(t, a), w, L.FIRE, t*8+x) for x, h, w, a in ((-9, 17, 4.5, .05), (9, 19, 4.5, .1), (0, 28, 6.5, 0))]
def chill(c, t): ground(c, t, L.ICE); c.flake(0, -2, 15*sw(t), L.ICE, t*.7)
def roots(c, t):
    ground(c, t, L.LEAF, 18)
    for x, s_, H in ((-11, 1, 22), (11, -1, 24), (-3, -1, 17), (5, 1, 15)):
        k = sw(t, .04, .8); q = (14-c.Y)/(H*max(k, .01)); cx = x+s_*7*np.sin(np.clip(q, 0, 1)*2.6); m = (q >= 0) & (q <= 1) & (np.abs(c.X-cx) <= 2.6*(1-q*.7)); c.lay(m, .75-.4*((c.X-cx)*s_ > 0), L.LEAF, True, .3)
def para(c, t):
    for a in range(3):
        if (int(t*8)+a) % 4 != 3: b = a*2.1+int(t*8)*.6; c.poly([(math.cos(b+(j % 2-.5)*.5)*j*5, -2+math.sin(b+(j % 2-.5)*.5)*j*4.4) for j in range(5)], 2.4, YEL, .95, True)
    c.glint(0, -2, 11*(1-t), YEL)
def terror(c, t): c.al = .55; c.puff(0, -2, 17*eo(t), DARK, seg(t, .4, 1), 2, False, .6); c.al = 1.; stamp(c, SK, 0, -3-4*t, 1.9*max(.3, sw(t)), W) if sw(t) > .3 else None
def hexed(c, t):
    k = eo(seg(t, 0, .5)); f = seg(t, .6, 1); c.ring(0, 0, 17*k, 1.6, HEXR, 1, f, 2)
    for g in (0, 1):
        P = [(math.cos((a*120+g*60-90)*D+t*.8)*15*k, math.sin((a*120+g*60-90)*D+t*.8)*15*k) for a in range(4)]
        if f < .8: c.poly(P, 1.2, HEXR, .85-f*.4, False, False)
def charm(c, t): [stamp(c, HT, x+2*math.sin(t*6+x), 9-24*seg(t, a, 1), k*max(.4, sw(t, a, .85)), PINK) for x, a, k in ((-8, .1, 1.5), (7, .22, 1.3), (0, 0, 2.1)) if t > a and sw(t, a, .85) > .25]
def blind(c, t): c.al = .5; c.lay(np.hypot(c.X, c.Y) <= 17*eo(t)*(1-seg(t, .5, 1)), .7, YEL); c.al = 1.; c.glint(0, -2, 24*sw(t, 0, .5), YEL, 0, 1, True)
def vertigo(c, t):
    m = np.zeros(c.X.shape, bool); r = np.hypot(c.X, (c.Y+4)/.6); a = np.arctan2((c.Y+4)/.6, c.X); m = (np.mod(r-(a+t*9)/(2*math.pi)*8, 8) < 2.6) & (r < 18*eo(t)*(1-seg(t, .7, 1)*.4)) & (n2(c.X*.3, c.Y*.3, 2) > seg(t, .6, 1)); c.al = .69; c.lay(m, .8, HEXR); c.al = 1.; [c.star(math.cos(b+t*7)*17, -4+math.sin(b+t*7)*9, 3.6*sw(t), YEL) for b in (0, 2.1, 4.2)]
def cripple(c, t): [c.poly(L.crackpts(a*D, 21*eo(seg(t, 0, .4)), i, 5, .5, 11), 3*(1-seg(t, .7, 1)*.8), BRN, .1) for i, a in enumerate((20, 95, 160, 235, 310))]; stamp(c, ["..#..", "..#..", "#####", ".###.", "..#.."], 0, -14+18*eo(seg(t, 0, .5)), 2.5, W, .85) if t < .8 else None
def vuln(c, t):
    g = 5*seg(t, .35, 1)
    for s_ in (-1, 1): q = C(c.w, c.h, c.q); L.shield(q, s_*g*1.4, -1+g*g*.3, 16*min(1, sw(t)+.1), 1, seg(t, .7, 1)*.9); m = (q.a[..., 3] > 0) & (((c.X-s_*g*1.4)+2.5*np.sign(np.sin(c.Y*.7)))*s_ > .6); c.a[m] = q.a[m]
def weak(c, t): [stamp(c, ["#...#", "##.##", ".###.", "..#.."], x, -13+22*seg(t, a, 1), 2.1, BLU, .85) for x, a in ((-8, .1), (8, .2), (0, 0)) if a < t < a+.72]
def ooze(c, t): c.al = .69; c.puff(0, 10, 13*eo(t), GOO, seg(t, .6, 1), 4, False, .8); c.al = 1.; [drop(c, x*(1+t*.6), 4-15*math.sin(math.pi*seg(t, a, .9+a*.3)), 2.8*(1-seg(t, .8, 1)), GOO) for x, a in ((-9, .05), (0, 0), (9, .12))]
# W: 기술 빛깔로 물들이는 줄
def strike(c, t): c.cut(-1, 0, -48*D, 18, 2.8, W, seg(t, 0, .8)); c.cut(2, 1, -24*D, 18, 2.8, W, seg(t, .2, 1))
def sweep(c, t): k = eo(seg(t, 0, .5), 1.6); c.slash(-10, 0, 25, (-95+185*k)*D, min(k*2.8, 2.2)+.01, 8, W, 0, .62, 1, seg(t, .45, 1), 3, 0, False, .1, .6)
def chain(c, t): [c.poly([(math.cos(b)*j*6.5+3*(hs(j, a+int(t*8))-.5)*2, math.sin(b)*j*6.5*.8+3*(hs(j+9, a+int(t*8))-.5)*2) for j in range(5)], 2.4*(1-seg(t, .5, 1)*.8), W, .95, True) for a, b in enumerate((-.4, 2.6, 1.2))] if t < .85 else None; c.glint(0, 0, 10*(1-t), W)
def execute(c, t): y = -30+30*eo(seg(t, 0, .3)); c.cut(0, 0, 90*D, 25, 4.6, W, t); c.glint(0, 6, 17*sw(t, .1, .5), W, 0, .6); ground(c, seg(t, .2, 1), W, 17)
def pulse(c, t): [ground(c, seg(t, a, .75+a), W, 28, 3.4) for a in (0, .25) if t > a]
def quake(c, t): [c.poly(L.crackpts(i*60*D+.3, 27*eo(seg(t, 0, .4)), i, 5, .5, 12), 3*(1-seg(t, .7, 1)*.8), BRN, .1) for i in range(6)]; ground(c, t, W, 28, 3); [c.rock(math.cos(a)*(6+16*t), 8-20*math.sin(math.pi*seg(t, 0, .85))*(.6+.4*hs(i, 2)), 3.4*(1-seg(t, .75, 1)), i, t*6) for i, a in enumerate((2.6, 1.9, 1.1, .4)) if t < .9]
def ward(c, t): k = eo(seg(t, 0, .35)); f = seg(t, .65, 1); r = np.hypot(c.X, c.Y); c.lay((r <= 19*k) & (n2(c.X*.3, c.Y*.3, 1) > f), .5, W, False, .3, al=np.where(r > 19*k-2.2, .95, .22)); c.lay((np.abs(np.hypot(c.X, c.Y)-14*k) < 1.3) & (np.arctan2(c.Y, c.X) < -1.75) & (np.arctan2(c.Y, c.X) > -2.75) & (f < .5), 1., W, al=.85)
def guard(c, t):
    k = eo(seg(t, 0, .3)); f = seg(t, .65, 1); h = 18*k; u, v = c.X/max(h, 1), c.Y/max(h, 1); lim = np.where(v < .05, .72, .72*np.sqrt(np.clip(1-((v-.05)/.95)**2, 0, 1))); m = (np.abs(u) <= lim) & (v >= -.85) & (v <= 1) & (n2(c.X*.3, c.Y*.3, 4) > f); ed = np.minimum(np.minimum(lim-np.abs(u), v+.85), (1-v)*.8)
    c.lay(m, .85-.4*(u*.6+v*.5), W, True, .4, al=np.where(ed < .17, .95, .42)); c.lay(m & (ed > .24) & ((np.abs(u) < .10) | (np.abs(v+.14) < .10)), .95, W)
def heal(c, t): [stamp(c, [".#.", "###", ".#."], x, 11-24*seg(t, a, 1), k*max(.5, sw(t, a, .8)), W, 1.) for x, a, k in ((-9, .12, 2.6), (8, .22, 2.3), (0, 0, 3.6)) if t > a and sw(t, a, .8) > .3]; ground(c, t, W, 16, 2, .45)
def dash(c, t): [c.streak(-22+30*eo(t)*(.7+.3*hs(i, 1)), y, 0, 0, (18+10*hs(i, 2))*(1-t*.8), 2, W, .5, 1.) for i, y in enumerate((-9, -3, 3, 9))]; c.glint(14, 0, 12*sw(t, .2, .7), W)
def roar(c, t): c.al = .69; [c.ring(0, 0, 7+17*eo(seg(t, a, .7+a)), 2.6*(1-seg(t, a, .8+a)*.6), W, 1, 0, 1, g*math.pi, 1, False, 5.5, 1.57) for a in (0, .2) for g in (0, 1) if a < t < a+.78]; c.al = 1.
def knock(c, t): c.burst(-6, 0, 13*(1-seg(t, .2, .8))*eo(seg(t, 0, .2)), 7, W, .3, 2, .4); [stamp(c, ["#..", ".#.", "..#", ".#.", "#.."], 4+j*7+12*eo(t), 0, 2.6, W, .9) for j in range(2) if .1+j*.1 < t < .85]
def spit(c, t): [drop(c, math.cos(a)*(4+13*eo(t)), math.sin(a)*(4+11*eo(t))+8*t*t, 3*(1-t*.7), W) for a in (-2.7, -2, -1.2, -.4, .5, 2.6)]; c.orb(0, 0, 8*(1-seg(t, 0, .5)), W)
def thorn(c, t): [c.shard(math.cos(a)*(7+7*eo(t)), math.sin(a)*(7+7*eo(t)), a, 11*sw(t), 2.6, W, .25) for a in [i*45*D for i in range(8)]]
def drain(c, t): [c.orb(math.cos(a+t*2)*22*(1-eo(t)), math.sin(a+t*2)*17*(1-eo(t)), 2.8*(1-t*.4), W, True) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]; c.glint(0, 0, 14*seg(t, .4, .7)*(1-seg(t, .75, 1)), W)
def coin(c, t): [(lambda x, y, w: (c.lay(((c.X-x)/w)**2+((c.Y-y)/4.4)**2 <= 1, .75-.3*(c.X-x)/w, L.GOLD, True, .3)))(x*(1+t), 8-22*math.sin(math.pi*seg(t, a, 1)), 1.6+2.8*abs(math.cos(t*9+x))) for x, a in ((-7, .1), (1, 0), (7, .18)) if a < t < .95]
def rage(c, t): [c.tongue(x, 15, h*sw(t, a, .8), w, W, t*8+x) for x, h, w, a in ((-12, 18, 4, .08), (12, 18, 4, .12), (-5, 26, 5, 0), (5, 27, 5, .04))]
def mark(c, t): k = 1+.9*(1-eo(seg(t, 0, .4))); f = seg(t, .75, 1); c.ring(0, 0, 13*k, 2, W, 1, f, 1); [c.lay((np.abs(c.loc(0, 0, a)[1]) < 1.1) & (c.loc(0, 0, a)[0] > 8*k) & (c.loc(0, 0, a)[0] < 19*k) & (f < .7), 1., W) for a in (0, 90*D, 180*D, 270*D)]; c.orb(0, 0, 2.4*(1-f), W, False)
def vanish(c, t): c.al = .6; [c.puff(math.cos(a)*11*eo(t), 4+math.sin(a)*7*eo(t)-6*t, 9*(1-t*.3), DARK, seg(t, .25, 1), i, False, .6) for i, a in enumerate((0, 1.2, 2.5, 3.8, 5))]; c.al = 1.
def counter(c, t): c.al = .69; c.ring(0, 0, 16*eo(seg(t, 0, .4)), 3, W, 1, seg(t, .5, 1), 2, 0, 1, False, -1.1, 2.2); c.al = 1.; c.glint(9, -5, 17*sw(t, .05, .5), W, 0, 1, True)
def spark(c, t): c.glint(0, 0, 15*sw(t, 0, .6), W, 0, 1, True); c.bits(t, 5, 22, lambda x, y, a, s, i: c.glint(x, y, 4*s, W), 2)
KEYS = ['bleed', 'poison', 'burn', 'chill', 'roots', 'para', 'terror', 'hexed', 'charm', 'blind', 'vertigo', 'cripple', 'vuln', 'weak', 'ooze', 'strike', 'sweep', 'chain', 'execute', 'pulse', 'quake', 'ward', 'guard', 'heal', 'dash', 'roar', 'knock', 'spit', 'thorn', 'drain', 'coin', 'rage', 'mark', 'vanish', 'counter', 'spark']
def sheets(q):
    a, b, s = 48//q, (32//q, 16//q), 64//q; B = Image.new('RGBA', (a*6, a*32)); O = Image.new('RGBA', (b[0]*4, b[1]*32)); K = Image.new('RGBA', (s*16, s*18)); im = lambda c: Image.fromarray(c.a)
    for j, n in enumerate(S.ORDER):
        for f in range(6): c = C(a, a, q); BASIC[n](c, (f+.6)/6, RP[n]); B.paste(im(c), (f*a, j*a))
        for f in range(4): c = C(*b, q); bolt(c, n, f); O.paste(im(c), (f*b[0], j*b[1]))
    for j, k in enumerate(KEYS):
        for f in range(8): c = C(s, s, q); globals()[k](c, (f+.6)/8); i = j*8+f; K.paste(im(c), (i % 16*s, i//16*s))
    return B, O, K
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); R = {q: sheets(q) for q in (1, 2)}
    if sys.argv[1] == 'write':
        for q, t in ((1, 'fine'), (2, 'coarse')): [tone.sheet(im, *((48//q, 48//q, 6) if n == 'basic' else (32//q, 16//q, 4) if n == 'bolt' else (64//q, 64//q, 8))).save(os.path.join(OUT, '%s_%s.png' % (n, t))) for n, im in zip(('basic', 'bolt', 'skill'), R[q])]
    else:
        z = 3; P = Image.new('RGBA', (1800, 1560), (66, 62, 74, 255))
        for j in range(36):
            X, Y = j % 9*200, j//9*200
            for k, f in enumerate((1, 3, 5)): i = j*8+f; P.alpha_composite(R[1][2].crop((i % 16*64, i//16*64, i % 16*64+64, i//16*64+64)).resize((96, 96), 0), (X+k*52-10+0, Y)); P.alpha_composite(R[2][2].crop((i % 16*32, i//16*32, i % 16*32+32, i//16*32+32)).resize((96, 96), 0), (X+k*52-10, Y+98)) if 0 else None
            for k, f in enumerate((2, 4)): i = j*8+f; P.alpha_composite(R[2][2].crop((i % 16*32, i//16*32, i % 16*32+32, i//16*32+32)).resize((96, 96), 0), (X+k*80, Y+98))
        for j in range(32):
            X, Y = j % 8*225, 810+j//8*185; cs = 8 <= j < 24; B, O, _ = R[2 if cs else 1]; a = 24 if cs else 48
            for k, f in enumerate((1, 2, 4)): P.alpha_composite(B.crop((f*a, j*a, f*a+a, j*a+a)).resize((96, 96), 0), (X+k*72-12+12*(k == 0), Y))
            P.alpha_composite(O.crop((0, j*a//3, a*2//3, j*a//3+a//3)).resize((96, 48), 0), (X+40, Y+100))
        P.convert('RGB').save(sys.argv[1])
