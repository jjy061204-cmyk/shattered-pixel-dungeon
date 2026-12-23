# 기존 4성 8종 정밀 이펙트 (12-24, 사용자 요청) → effects/summon4/<이름>.png 1536x608
#  0,0 고유기 192x192 16장(8칸 두 줄) · 0,384 네 번째 전용타 128x128 12장 · 0,512 평타 96x96 9장 · 864,512 투사체 48x32 4장(2칸 두 줄)
#  게임에서 0.5배(SummonFx.Fine). 차례는 SummonSignature 앞 여덟.   python3 summon_fx4.py write [이름] | python3 summon_fx4.py 확인폴더 [이름]
import os, sys
from fx4_eng import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'effects', 'summon4')
STONE = ramp('1c202c', '3c4654', '66737e', '98a6ac', 'd0dcdc', 'f8ffff'); RUNE = ramp('0a3868', '1480c4', '34ccf4', '9cf4ff', 'ffffff'); DUST = ramp('4c4a50', '7c7a7c', 'aeaca8', 'dcdad0'); MOSS = ramp('1e3c1c', '3c6c28', '78a838', 'b8d860')
FIRE = ramp('5c0c0c', 'a82414', 'e85418', 'ff9c28', 'ffdc6c', 'fffce0'); BONE = ramp('6c5038', 'a88860', 'dcc494', 'fff4d8'); EMBER = ramp('701010', 'd03c14', 'ff8c24', 'ffe080')
RED = ramp('48101c', '8c1c28', 'cc3830', 'f46c44', 'ffb47c', 'fff4dc'); WIND = ramp('8c4848', 'd0807c', 'f4bcac', 'fff0e4', 'ffffff'); NAVY = ramp('181838', '30305c', '545488', '8c8cc0')
SONG = ramp('2c1868', '5434b0', '8860ec', 'b898ff', 'e8d8ff', 'ffffff'); TEAL = ramp('083c4c', '0c7c84', '28c0b4', '88f0d8', 'f0fff8'); GOLD = ramp('6c3808', 'b87418', 'f0b838', 'ffec98', 'ffffff'); PINK = ramp('841c58', 'd84890', 'ff8cbc', 'ffd0e4', 'ffffff')
SEA = ramp('0a2868', '1458ac', '2c98e4', '70d4fc', 'c4f6ff', 'ffffff'); AIR = ramp('7c5424', 'c49848', 'f0d890', 'fffce0', 'ffffff'); EAG = ramp('3c1c08', '74400f', 'b87424', 'ecb450', 'ffecb0'); HOLY = ramp('c8a0e0', 'e8ccf8', 'fff0ff', 'ffffff')
SOUL = ramp('043038', '0a6464', '14ac98', '44ecc4', 'b0ffe4', 'ffffff'); IRON = ramp('101420', '282e40', '4c5670', '8894ac', 'd4e0ec'); BLOOD = ramp('30040c', '78101c', 'c42430', 'ff6c60')
BOW = [ramp(a, b, c) for a, b, c in (('c83058', 'ff5c78', 'ffb0b8'), ('d86c18', 'ffa040', 'ffd8a0'), ('d0a818', 'ffe050', 'fff8c0'), ('28a050', '60e080', 'c8ffd0'), ('2088d0', '58c8ff', 'c8f0ff'), ('7848d0', 'a888ff', 'e0d0ff'))]
P2 = 2*math.pi
# ───── 모놀리스 골렘
GLY = ["#.#.###.#.#", "###..#..#..", ".#.###.#.#.", "#..#.#..##.", "##..#..#.##"]
def slab(k, x, base, w, H, up, lit, seed, crumble=0):
    """룬 거석: 앞면·옆면·기운 윗면, 갈라진 금, 이끼, 빛나는 룬. 땅에서 솟음"""
    if up <= .02: return
    o = H*(1-up); tl = 5+3*h(seed, 2); sd = w*.34; clip = k.Y <= base+(k.X-x)*0+1
    F = [(x-w/2, base+o), (x-w/2+1, base-H+tl+o), (x+w/2-1, base-H+o), (x+w/2, base+o)]; S = [(x+w/2, base+o), (x+w/2-1, base-H+o), (x+w/2+sd-1, base-H+4+o), (x+w/2+sd, base-2+o)]; T = [(x-w/2+1, base-H+tl+o), (x-w/2+sd+1, base-H+tl-4+o), (x+w/2+sd-1, base-H+4-6+o), (x+w/2-1, base-H+o)]
    f, s, tt = k.poly(F) & clip, k.poly(S) & clip, k.poly(T) & clip; k.lay(f | s | tt, .3, STONE, '10121c'); gr = ha(np.floor(k.X/2)+np.floor(k.Y/3)*31, seed); k.lay(s, .20+.08*(gr > .7), STONE); k.lay(f, .52-(k.Y-base)/H*.22-(gr > .82)*.12+(gr < .10)*.12+(k.X < x-w/2+2)*.2, STONE); k.lay(tt, .86, STONE)
    k.lay(k.line([(x-w*.1, base-H+o), (x+w*.08, base-H*.8+o), (x-w*.05, base-H*.66+o), (x+w*.2, base-H*.5+o)]) & f, .05, STONE)
    ms = f & (k.Y < base-H+o+tl+2+3*ha(np.floor(k.X/2), seed+5)); k.lay(ms, .35+.5*ha(k.X*3+k.Y, 1), MOSS)
    if lit > 0:
        n = max(2, int(H/17)); g = np.zeros_like(f)
        for j in range(n):
            yy = base-H*.80+o+j*H*.74/n; q = int(h(seed*7+j)*5); r = min(w*.24, 5.5); pts = [[(-1, -1), (1, 0), (-1, 1), (-1, -1)], [(0, -1), (0, 1), (1, 0), (0, -1)], [(-1, 1), (0, -1), (1, 1), (-.4, .2), (.4, .2)], [(-1, -1), (1, -1), (-1, 1), (1, 1)], [(0, -1), (1, 0), (0, 1), (-1, 0), (0, -1)]][q]
            g |= k.line([(x+a*r, yy+b*r) for a, b in pts])
        gl = np.zeros_like(g); gl[1:] |= g[:-1]; gl[:-1] |= g[1:]; gl[:, 1:] |= g[:, :-1]; gl[:, :-1] |= g[:, 1:]; k.lay(gl & f, .22+.25*lit, RUNE); k.lay(g & f, .5+.5*lit, RUNE)
def debris(k, t, n, R, G, rp, seed=0, up=1., r=6, ol='10121c', cx=0, t0=0, sq=.45):
    u = seg(t, t0, 1)
    if u <= 0 or u >= 1: return
    for i in range(n):
        a = i/n*P2+h(i, seed); sp = R*(.45+.6*h(i, seed+1)); hh = R*up*(.5+.7*h(i, seed+2)); e = .30+.70*out(u, 1.6); x = cx+math.cos(a)*sp*e; y = G+math.sin(a)*sp*sq*e-hh*4*u*(1-u); k.rock(x, y, r*(.45+.6*h(i, seed+3))*(1-inn(u, 3)*.8)*min(1, u*7), u*7*(1 if i % 2 else -1)+i, seed+i, rp, ol)
def dust(k, t, R, G, n=14, r=9, rp=DUST, ol='38343c', sq=.4, seed=0, cx=0):
    if not 0 < t < 1: return
    L = []
    for i in range(n):
        q = t/(.55+.45*h(i, seed+4))
        if q >= 1: continue
        a = i/n*P2+h(i, seed)*.3; d = R*(.45+.55*out(q)); x, y, z = cx+math.cos(a)*d, G+math.sin(a)*d*sq-9*q*h(i, 2), r*(.75+.6*h(i, seed+1))*(1-q**1.6)
        L += [(x, y, z), (x+z*.8, y+z*.25, z*.62), (x-z*.75, y+z*.2, z*.55), (x+z*.1, y-z*.55, z*.6)]
    k.puffs(L, rp, ol)
def golem_hit(k, t):
    k.cracks(40, .95, 0, seg(t, 0, .35), RUNE, STONE[:1], 7, 3, fade=seg(t, .4, .85)) if t < .85 else None; k.burst(t, 38, 11, RUNE, rot=.2, ol='0a3868'); k.ring(36*out(t), 1, 0, 6*(1-t), STONE, .3, .95, brk=t*.8); debris(k, t, 9, 36, 4, STONE, 2, .5, 7, sq=.9)
def golem_big(k, t):
    G = 30; k.cracks(60, .42, G, seg(t, 0, .3), RUNE, STONE[:1], 11, 5, w=2, fade=seg(t, .5, 1)) if t < .92 else None; k.ring(60*out(t), .42, G, 11*(1-t), RUNE, .2, 1, brk=t*.7)
    up = out(seg(t, .04, .30))*(1-inn(seg(t, .66, .95)))
    for x, y, w, H, s in ((-30, -6, 13, 34, 1), (28, -7, 13, 40, 2), (-2, 2, 18, 58, 3)): slab(k, x, G+y, w, H, up, .5+.5*math.sin(t*20), s)
    dust(k, seg(t, .02, .8), 46, G+4, 14, 9); debris(k, t, 11, 54, G, STONE, 8, .9, 8, t0=.05)
def golem_ult(k, t):
    G = 42; k.circle(88, .40, G, out(seg(t, 0, .22)), RUNE, t*1.1, (6, 2), 20, seg(t, .78, .98))
    if t > .2: k.cracks(84, .40, G, seg(t, .2, .4), RUNE, STONE[:1], 12, 9, w=2, fade=seg(t, .6, .95)) if t < .9 else None
    L = [(-50, -20, 17, 58, .20, 1), (2, -30, 20, 84, .14, 2), (50, -19, 17, 62, .24, 3), (-66, 6, 18, 48, .30, 4), (66, 7, 18, 50, .32, 5), (-30, 24, 23, 74, .36, 6), (32, 26, 23, 68, .40, 7)]
    for x, y, w, H, t0, s in L:
        up = out(seg(t, t0, t0+.13), 3)*(1-inn(seg(t, .82, 1), 1.6)); slab(k, x, G+y, w, H, up, .35+.65*seg(t, .48, .58)*(1-seg(t, .75, .9)), s)
        if t0 < t < t0+.34: u = seg(t, t0, t0+.34); k.puffs([(x+(i-2)*w*.33*(1+u), G+y+2-3*h(i, s)*u, 7*(1-u)*(.6+.6*h(i, s+3))) for i in range(5)], DUST, '38343c')
    if t > .5: u = seg(t, .5, .85); k.ring(94*out(u), .40, G, 10*(1-u), RUNE, .3, 1, brk=u*.6); k.beam(0, G+2, 12*math.sin(math.pi*cl(u*1.05)), -90, t, RUNE, lo=.2)
    debris(k, seg(t, .40, 1), 14, 82, G, STONE, 21, .8, 9)
# ───── 미노타우로스
def bull(k, x, y, z, t=0):
    """불길로 된 황소 머리: 휘어 오르는 뿔·넓은 이마·주둥이·코뚜레, 정수리와 볼에 타오르는 갈기"""
    X, Y = (k.X-x)/z, (k.Y-y)/z; ol = '3c0808'; AX = np.abs(X)
    for i, (a, w, H0) in enumerate(((-15, 6, 24), (15, 6, 24), (-9, 7, 31), (9, 7, 31), (0, 8, 36))): k.flame(x+a*z, y+(-2 if abs(a) > 10 else -7)*z, w*z, H0*z, t+i*.13, FIRE, ol, i, a*.012)
    for s in (-1, 1):                                  # 뿔: 옆으로 나갔다가 위로 말림
        L = []
        for i in range(34): u = i/33; L.append((s*(9+17*math.sin(u*2.05)), -8+5*math.sin(u*3.0)-29*u**1.9, 4.6*(1-u)**.75+.5))
        m = np.zeros_like(k.a); lv = np.zeros(k.a.shape)
        for i, (hx0, hy, r) in enumerate(L): q = (X-hx0)**2+(Y-hy)**2 <= r*r; m |= q; lv[q] = .30+.62*i/33-((Y[q]-hy)*.5+(X[q]-hx0)*.35)/r*.24-.16*(i % 6 == 0 and i < 22)
        k.lay(m, lv, BONE, ol)
    for s in (-1, 1): m = k.poly([(x+p*z*s, y+q*z) for p, q in ((10, -6), (17, -9), (23, -5), (18, 0), (11, 1))]); k.lay(m, .42-(Y+4)*.04, FIRE, ol); k.lay(k.poly([(x+p*z*s, y+q*z) for p, q in ((13, -5), (19, -5.5), (15, -2))]), .15, FIRE)
    f = (AX <= 12.5-np.clip(Y+6, 0, 9)*.38-np.clip(-7-Y, 0, 9)*.9) & (Y > -14) & (Y < 5); f |= (AX <= 9.2-np.clip(Y-2, 0, 10)*.18) & (Y >= 1) & (Y < 13); st = ha(np.floor(X*1.4+np.sin(Y*.5)), 4)
    k.lay(f, .66-AX/13*.38-np.clip(Y, 0, 10)*.018+(st-.5)*.16+.12*(AX < 2.2), FIRE, ol); mz = (X/9.6)**2+((Y-13)/6.6)**2 <= 1; k.lay(mz, .80-((X*.35+(Y-13)*.75)/8)*.36, ramp('8c3018', 'd87038', 'ffbc78', 'fff0c8'), ol)
    for s in (-1, 1):
        k.lay(((X-s*4.4)/2.3)**2+((Y-12.2)/1.9)**2 <= 1, 0, FIRE); br = (X*s > 2.6) & (X*s < 11.4) & (Y > -1.8-(X*s-2.6)*.50) & (Y < 1.6-(X*s-2.6)*.42); k.lay(br & (Y < -.4-(X*s-2.6)*.50), 0, FIRE); k.lay(br & (Y >= -.4-(X*s-2.6)*.50), 1, FIRE)
    d = np.hypot(X, (Y-18.5)); k.lay((d < 4.9) & (d > 3) & (Y > 15.4), .72-.4*X/5, GOLD, ol); k.lay((AX < 6) & (np.abs(Y-16.2+AX*.12) < .55), .05, FIRE)
def embers(k, t, n, R, G, rp=EMBER, seed=0, rise=30, cx=0):
    for i in range(n):
        q = h(i, seed)*.4; u = seg(t, q, q+.6)
        if 0 < u < 1: a = h(i, seed+1)*P2; x = cx+math.cos(a)*R*(.3+.7*u)*h(i, 4)+3*math.sin(u*9+i); y = G+math.sin(a)*R*.4*h(i, 4)-rise*(u+.3)*(.5+h(i, 5)); k.lay(k.ell(x, y, 1.9*(1-u)+.7), 1-u*.6, rp)
def axe(k, x, y, z, rot):
    c, d = math.cos(rot), math.sin(rot); H = lambda p: [(x+(a*c-b*d)*z, y+(a*d+b*c)*z) for a, b in p]; k.lay(k.poly(H([(-1.4, -14), (1.4, -14), (1.4, 26), (-1.4, 26)])), .4, BONE, '20100c')
    for s in (-1, 1): m = k.poly(H([(s*2, -9), (s*9, -15), (s*14, -14), (s*16, -5), (s*14, 4), (s*9, 5), (s*2, -1)])); u = ((k.X-x)*c+(k.Y-y)*d)/z*s; k.lay(m, .34+np.clip((u-6)/10, 0, 1)*.7, IRON, '20100c')
    k.lay(k.poly(H([(-3, -10), (3, -10), (3, 0), (-3, 0)])), .6, GOLD, '20100c')
def mino_hit(k, t):
    k.slash(t, 35, -140, 55, .46, FIRE, -4, 2, .86, ol='4c0808'); k.burst(seg(t, .22, 1), 24, 9, FIRE, 12, 14, seed=3); embers(k, t, 12, 40, 14, seed=2, rise=22)
def mino_big(k, t):
    G = 34; dust(k, seg(t, 0, .8), 46, G, 12, 9); k.slash(seg(t, .02, .9), 46, 120, 285, .42, BONE, 6, 4, 1.05, ol='4c2c18', strands=.4); k.slash(seg(t, .02, .9), 46, 60, -105, .42, BONE, -6, 4, 1.05, ol='4c2c18', strands=.4)
    k.burst(seg(t, .15, .95), 52, 14, FIRE, 0, 0, seed=8, ol='5c0c0c'); debris(k, t, 9, 50, G, STONE, 4, .9, 7); embers(k, t, 18, 56, 20, seed=5, rise=44)
def maze(k, R, sq, cy, pr, rp, rot, fade):
    M = np.zeros_like(k.a); F = lambda r, a: (r*math.cos(a), cy+r*sq*math.sin(a))
    for j in range(5):
        r = R*(1-j*.18); g = rot*(1 if j % 2 else -1)+j*1.9; n = int(64*cl(pr*1.4-j*.1)); 
        for s in range(2): a0 = g+s*math.pi+.22; L = (math.pi-.44)*n/64; M |= k.line([F(r, a0+L*i/30) for i in range(31)], 2) if n > 2 else False
        if j < 4 and pr > .5+j*.1:
            for s in range(3): a = g+.5+s*2.1; M |= k.line([F(r, a), F(r-R*.18, a)], 2)
    if fade > 0: M &= ha(np.floor((k.X+k.Y*2)/3), 5) > fade
    k.lay(M, .95-np.hypot(k.X, (k.Y-cy)/sq)/R*.45, rp, None if fade > .3 else '5c0c0c')
def mino_ult(k, t):
    G = 42; maze(k, 90, .40, G, out(seg(t, 0, .24)), FIRE, t*.5, seg(t, .72, .98))
    if .14 < t < .46: u = seg(t, .14, .46); z = 1.1+1.5*out(u, 1.6); dust(k, u, 60, G, 12, 9); bull(k, 0, 6+4*u, z*.86, t)
    if t > .42: u = seg(t, .42, .98); k.cracks(86, .40, G, seg(u, 0, .3), FIRE, FIRE[:1], 12, 4, w=2, fade=seg(u, .5, 1)) if u < .95 else None; dust(k, seg(u, 0, .75), 76, G, 18, 12)
    k.slash(seg(t, .42, .86), 70, -165, 35, .42, FIRE, 0, 12, .82, ol='5c0c0c'); k.slash(seg(t, .52, .98), 68, -15, -215, .38, FIRE, 0, 12, .82, ol='5c0c0c')
    if .44 < t < .74: u = seg(t, .44, .74); axe(k, 0, -8, 1.9*(1-.25*u), -.9+u*4.4)
    k.burst(seg(t, .46, .92), 76, 16, FIRE, 0, 20, .8, seed=2, ol='5c0c0c', core=False); debris(k, seg(t, .44, 1), 12, 84, G, STONE, 31, .8, 8); embers(k, seg(t, .3, 1), 34, 88, 34, seed=9, rise=72)
# ───── 하피
def claws(k, t, R, n, sp, rp, ol, rot=0, w=.17, cx=0, cy=0, dl=.07):
    for i in range(n): d = (i-(n-1)/2)*sp; k.slash(seg(t, i*dl, .74+i*dl), R, -62, 62, w, rp, cx-R*.82*math.cos(math.radians(rot))-d*math.cos(math.radians(rot)), cy-R*.82*math.sin(math.radians(rot))-d*math.sin(math.radians(rot)), 1, rot, ol, strands=.55)
def plumes(k, t, n, R, rp, ol, seed=0, L=22, W=4.4, cx=0, cy=0, grav=20, spin=1.):
    for i in range(n):
        u = seg(t, h(i, seed)*.14, .8+.2*h(i, seed+1))
        if not 0 < u < 1: continue
        a = (i+.6*h(i, seed+2))/n*P2; r = R*(.18+.82*out(u, 1.7))*(.7+.4*h(i, seed+3)); x, y = cx+math.cos(a)*r, cy+math.sin(a)*r*.85+grav*u*u; k.feather(x, y, math.degrees(a)+180+40*spin*math.sin(u*5+i)*u, L*(.75+.4*h(i, 8))*(1-inn(u, 4)), W*(1-inn(u, 5)), rp, ol, .16*(1 if i % 2 else -1))
def harpy_hit(k, t): claws(k, t, 46, 3, 14, RED, '48101c', 28); plumes(k, t, 6, 40, RED, '30081a', 1, 17, 3.6)
def harpy_big(k, t):
    claws(k, seg(t, 0, .72), 62, 3, 17, RED, '48101c', 35, .2); claws(k, seg(t, .22, .98), 62, 3, 17, WIND, '8c2c34', 145, .15)
    for i in range(9): u = seg(t, .16+i*.022, .72+i*.03); a = -160+i*17.5; r = 10+50*out(u, 2); (0 < u < 1) and k.feather(math.cos(math.radians(a))*r, 26+math.sin(math.radians(a))*r, a, 27*(1-inn(u, 4)), 4.2, RED if i % 2 else NAVY, '30081a')
    k.burst(seg(t, .3, .9), 40, 10, WIND, seed=6)
def tornado(k, t, base, H, r0, r1, rp, ol, amt, front=True):
    """회오리: 깔때기 겉면을 감아 오르는 바람 결 (뒤쪽 결은 어둡게)"""
    if amt <= .03: return
    u = (base-k.Y)/(H*amt); U = np.clip(u, 0, 1); cx = (np.sin(U*4.2-t*12)*9*U+np.sin(U*9+t*17)*2.5)*amt; r = (r0+(r1-r0)*U**1.5)*(.4+.6*amt)*(1+.07*np.sin(U*31-t*30)); x = (k.X-cx)/r; ins = (np.abs(x) <= 1) & (u >= 0) & (u <= 1-.05*np.sin(k.X*.23+t*21)-.05); th = np.arcsin(np.clip(x, -1, 1))/math.pi
    if not front: ph = np.mod(-th*1.1+U*7.5-t*9, 1); k.lay(ins & (ph < .55), .10+.14*ph, rp); return
    y2 = U*8.5+th*1.35*(1+U*.4)+t*10; row = np.floor(y2); ph = y2-row; w = .30+.42*ha(row, 3); gap = np.mod(th*.9+ha(row, 7)-t*5, 1) < .16; m = ins & (ph < w) & ~gap; k.lay(m, 1.05-ph/w*.62-np.abs(x)**3*.28+.10*(ha(np.floor(ph/w*4)+row*7, 2)-.5), rp, ol)
def harpy_ult(k, t):
    G = 46; am = out(seg(t, 0, .24))*(1-inn(seg(t, .72, .96))); dust(k, seg(t, .02, .9), 72, G, 16, 9, WIND, '8c4848')
    if t < .9: k.ring(80*(.5+.5*out(t)), .36, G, 6*(1-t), RED, .3, .9, brk=.45)
    F = []
    for i in range(20):
        u = seg(t, .06+h(i, 1)*.18, .80); a = i*2.4+t*15; y = G-8-118*h(i, 2)*(.3+.7*u); r = (26+58*(G-y)/126)*(1.0+.12*math.sin(i)); F.append((math.sin(a), math.cos(a)*r, y+math.sin(a)*r*.28, a, u))
    tornado(k, t, G, 134, 15, 70, WIND, None, am, False)
    for z, x, y, a, u in sorted(F): (z < 0 and 0 < u < 1) and k.feather(x, y, 180*(math.cos(a) < 0)+22*math.sin(a*2), 21, 3.8, NAVY, '100c24', .15)
    tornado(k, t, G, 134, 15, 70, WIND, '8c3c40', am)
    for z, x, y, a, u in sorted(F): (z >= 0 and 0 < u < 1) and k.feather(x, y, 180*(z > 0)+24*math.sin(a*2), 27, 5, RED, '30081a', .15)
    if t > .70: plumes(k, seg(t, .70, 1), 18, 92, RED, '30081a', 5, 30, 5.4, 0, -14, 34)
    for i in range(3): claws(k, seg(t, .30+i*.13, .62+i*.13), 58, 3, 14, RED, '48101c', (30, 150, 85)[i], .18, (-26, 30, 0)[i], (6, -22, -4)[i])
# ───── 세이렌
def waves(k, t, n, R, rp, ol=None, a=70, cx=-30, cy=0, rot=0):
    for i in range(n):
        u = seg(t, i*.13, .55+i*.13)
        if not 0 < u < 1: continue
        r = R*(.25+.9*out(u, 1.5)); x, y = k.X-cx, k.Y-cy; c, d = math.cos(rot), math.sin(rot); x, y = x*c+y*d, -x*d+y*c; q = np.hypot(x, y); th = np.degrees(np.abs(np.arctan2(y, x))); w = 7*(1-u)*np.clip(1-(th/a)**2, 0, 1)**.6; m = (th < a) & (r-q >= 0) & (r-q <= w); k.lay(m, 1.02-(r-q)/np.maximum(w, .3)*.55-u*.2, rp, ol)
def notes(k, t, n, R, seed=0, z=3.4, cx=0, cy=0, rise=16):
    for i in range(n):
        u = seg(t, h(i, seed)*.25, .75+.25*h(i, seed+1))
        if 0 < u < 1: a = (i+.5*h(i, seed+2))/n*P2; r = R*(.3+.7*out(u, 1.6)); k.note(cx+math.cos(a)*r, cy+math.sin(a)*r*.8-rise*u, z*(.8+.4*h(i, 3))*(1-inn(u, 4)), (SONG, TEAL, PINK)[i % 3], '180c48', i % 2 == 0, .3*math.sin(u*8+i))
def siren_hit(k, t): waves(k, t, 4, 58, SONG, '2c1868', 58, -34, 0); k.burst(seg(t, .2, .9), 20, 8, SONG, 6, 0); notes(k, t, 5, 34, 2, 3.2, 4)
def staff3d(k, t, base, H, R, amt, front, rp=SONG, turns=1.6, ph=0):
    """오선 띠: 둘레를 감아 오르는 다섯 줄과 그 위 음표"""
    N = 150; pts = []
    for j in range(int(N*amt)): u = j/N; a = u*turns*P2-t*5+ph; r = R*(.55+.45*math.sin(math.pi*(.18+.72*u))); pts.append((math.sin(a), math.cos(a)*r, base-u*H+math.sin(a)*r*.30, u))
    for l in range(5):
        run = []
        for z, x, y, u in pts+[(9, 0, 0, 0)]:
            ok = z != 9 and (z >= 0) == front
            if ok: run.append((x, y+(l-2)*3.6*(1-.25*u)))
            elif len(run) > 1: k.lay(k.line(run), (.98 if l == 2 else .84) if front else .42, rp, '2c1868' if front else None); run = []
            else: run = []
    for j in range(9, len(pts), 17):
        z, x, y, u = pts[j]
        if (z >= 0) == front: k.note(x, y-3, 3.7 if front else 2.6, (TEAL, PINK, GOLD)[(j//17) % 3], '180c48', j % 2 == 0)
def siren_big(k, t):
    G = 34; [k.ring(56*out(seg(t, d, .7+d)), .38, G, 6*(1-seg(t, d, .7+d)), SEA, .3, .95, brk=.25*t) for d in (0, .15, .3)]; am = out(seg(t, 0, .45)); f = seg(t, .74, 1)
    if f < 1: staff3d(k, t, G-6, 66, 44, am*(1-f), 0); waves(k, seg(t, .1, .9), 4, 46, SONG, '2c1868', 179, 0, -4); staff3d(k, t, G-6, 66, 44, am*(1-f), 1)
    notes(k, seg(t, .55, 1), 9, 56, 7, 4, 0, -8)
def harp(k, x, y, z, t, a):
    """금빛 하프: 앞기둥·물결치는 목·비스듬한 울림통, 조개와 진주 장식"""
    X, Y = (k.X-x)/z, (k.Y-y)/z; ol = '4c2404'
    def tube(L, lo, hi):
        m = np.zeros_like(k.a); lv = np.zeros(k.a.shape)
        for hx0, hy, r in L: q = (X-hx0)**2+(Y-hy)**2 <= r*r; m |= q; lv[q] = hi-((X[q]-hx0)*.7+(Y[q]-hy)*.5)/r*(hi-lo)*.5-(hi-lo)*.25
        k.lay(m, lv, GOLD, ol)
    N = 40; neck = lambda u: (-20+38*u, -30+15*u**.8-7*math.sin(u*4.6)); box = lambda u: (-17+35*u, 27-40*u)
    k.lay(k.poly([(x-19*z, y-26*z), (x+18*z, y-14*z), (x-15*z, y+27*z)]), .10, SONG)
    for i in range(10): u = .10+i*.088; p, q = neck(u), box(u); b = math.sin(t*60+i*1.3)*1.1*a; k.lay(k.line([(x+p[0]*z, y+p[1]*z), (x+((p[0]+q[0])/2+b)*z, y+(p[1]+q[1])/2*z), (x+q[0]*z, y+q[1]*z)]), .98 if i % 3 else .7, TEAL)
    tube([(*box(i/N), 4.4-2*i/N) for i in range(N+1)], .30, .86); tube([(-20-3.5*math.sin(i/N*math.pi), -30+58*i/N, 2.2+.9*(i in (6, 7, 33, 34))) for i in range(N+1)], .35, .95); tube([(*neck(i/N), 2.9-.5*math.sin(i/N*3.1)) for i in range(N+1)], .4, 1)
    tube([(-20+4.4*math.cos(q/12*5.4+2.2)*(1-q/26), -33+4.4*math.sin(q/12*5.4+2.2)*(1-q/26), 1.5) for q in range(13)], .4, 1); tube([(-20+i*1.0, 30, 3) for i in range(9)], .3, .9)
    for i in range(5): an = -math.pi/2+(i-2)*.42; k.lay(k.poly([(x-20*z, y-30*z), (x+(-20+math.cos(an-.2)*8)*z, y+(-31+math.sin(an-.2)*8)*z), (x+(-20+math.cos(an+.2)*8)*z, y+(-31+math.sin(an+.2)*8)*z)]), .8-.12*(i % 2), PINK, '601040')
    k.ball(x-20*z, y-31*z, 2.4*z, HOLY, ol)
def siren_ult(k, t):
    G = 42; f = seg(t, .80, 1); k.lay(k.ell(0, G, 88*out(seg(t, 0, .25))*(1-inn(f)), 34*out(seg(t, 0, .25))*(1-inn(f))), .16+.10*(np.mod(np.hypot(k.X, (k.Y-G)/.39)-t*110, 26) < 5)+.16*(np.mod(np.hypot(k.X, (k.Y-G)/.39)-t*110, 26) < 2), SEA, '0a2868')
    for d in (0, .16, .32, .48): u = seg(t, d, d+.5); k.ring(94*out(u), .39, G, 9*(1-u), (SEA, SONG)[int(d*6) % 2], .3, 1, brk=u*.5)
    am = out(seg(t, .06, .44)); staff3d(k, t, G-6, 104, 80, am*(1-f), 0, turns=1.35)
    a = out(seg(t, .12, .26), 3)
    if a > 0 and t < .88:
        for i in range(12): an = i/12*P2+t*2.4; r1 = 58*a; k.lay(k.poly([(0, -4), (math.cos(an-.07)*r1, -4+math.sin(an-.07)*r1), (math.cos(an+.07)*r1, -4+math.sin(an+.07)*r1)]), .55-.3*np.hypot(k.X, k.Y+4)/58, SONG)
        harp(k, 2, -4, 1.12*a*(1-seg(t, .78, .88)*.9), t, 1)
    for d in (.36, .60): waves(k, seg(t, d, d+.36), 1, 84, SONG, '2c1868', 179, 0, -4)
    staff3d(k, t, G-6, 104, 80, am*(1-f), 1, turns=1.35)
    for i in range(11): u = seg(t, .34+h(i, 1)*.3, .72+h(i, 2)*.28); (0 < u < 1) and k.heart((h(i, 3)-.5)*150+5*math.sin(u*8+i), G-10-88*u*(.5+h(i, 4)*.6), 6.5*math.sin(math.pi*u)**.5*(.7+.5*h(i, 5)), PINK, '601040')
    if t > .74: notes(k, seg(t, .74, 1), 14, 90, 4, 4.6, 0, -10, 20)
# ───── 인어
def trident(k, x, y, z, rot, rp=GOLD, ol='4c2404', L=40):
    c, d = math.cos(rot), math.sin(rot); H = lambda p: [(x+(a*c-b*d)*z, y+(a*d+b*c)*z) for a, b in p]; m = k.poly(H([(-L, -1.1), (0, -1.1), (0, 1.1), (-L, 1.1)])); m |= k.poly(H([(0, -1.6), (16, -1.2), (21, 0), (16, 1.2), (0, 1.6)]))
    for s in (-1, 1): m |= k.poly(H([(-1, s*1), (2, s*7), (6, s*8.6), (14, s*8), (18, s*6.6), (13, s*5.8), (6, s*5.4), (4, s*3), (4, 0)]))
    u = (-(k.X-x)*d+(k.Y-y)*c)/z; k.lay(m, .74-.16*np.sign(np.sin(u*.9))+np.clip(((k.X-x)*c+(k.Y-y)*d)/z/60, -.2, .25), rp, ol); k.ball(*H([(0, 0)])[0], 2.6*z, SEA, ol)
def bubbles(k, t, n, R, G, seed=0, rise=40, r=5, cx=0):
    for i in range(n):
        u = seg(t, h(i, seed)*.4, .6+h(i, seed+1)*.4)
        if 0 < u < 1: k.bubble(cx+(h(i, seed+2)-.5)*2*R+4*math.sin(u*7+i), G-rise*u*(.6+.7*h(i, seed+3)), r*(.5+.8*h(i, seed+4))*min(1, u*4)*(1 if u < .85 else 0), SEA)
def mermaid_hit(k, t):
    k.splash(seg(t, .12, 1), 30, 8, 16, SEA, '0a2868', 13, 1.05, 2); u = out(seg(t, 0, .25)); (t < .5) and trident(k, -16+16*u-14*seg(t, .3, .5), 0, 1.15, 0, L=24); k.burst(seg(t, .16, .75), 26, 10, SEA, 16, 0, seed=4); bubbles(k, t, 7, 38, 26, 3, 50, 4)
def mermaid_big(k, t):
    G = 36; [k.ring(56*out(seg(t, d, .7+d)), .40, G, 7*(1-seg(t, d, .7+d)), SEA, .3, 1) for d in (0, .18)]; r = 46*out(seg(t, .02, .3), 3); f = seg(t, .74, .84)
    if f == 0:
        d = np.hypot(k.X, k.Y); wv = np.sin(np.arctan2(k.Y, k.X)*3+t*20)*.8; rr = r+wv; k.lay((d <= rr) & (d > rr-4.5), .5-.45*(k.X+k.Y)/(r+1)/1.4, SEA, '0a2868'); k.lay((d <= rr-7) & (d > rr-9.5) & (k.X+k.Y < -r*.55), .95, SEA); k.lay((d <= rr-7) & (d > rr-9) & (k.X+k.Y > r*.75), .55, SEA); k.lay(k.ell(-r*.42, -r*.5, 6, 3.4), 1, SEA)
        for i in range(6): a = i/6*P2+t*4; k.drop(math.cos(a)*r*.62, math.sin(a)*r*.5+3, 4.2, SEA, '0a2868')
        k.spark(0, 0, 25*math.sin(math.pi*seg(t, .2, .74)), SEA); k.heart(0, 0, 10*out(seg(t, .2, .4), 3), PINK, '601040')
    else: k.splash(seg(t, .72, 1), 52, 0, 18, SEA, '0a2868', 16, .9, 5); k.burst(seg(t, .72, 1), 56, 14, SEA, seed=1)
    bubbles(k, t, 14, 56, G, 9, 78, 5)
def wave(k, side, x, base, H, t, rp=SEA, ol='0a2868'):
    """말려드는 큰 파도: 몸·결·물거품 갈기"""
    if H < 6: return
    q = (k.X-x)*side; y = (base-k.Y)/H; back = -H*.80*np.clip(1-y, 0, 1)**.62-H*.02; front = H*(.16+.34*np.clip(y, 0, 1)**2.2-.42*np.sin(np.pi*np.clip(y*1.08, 0, 1))**1.4+.30*(1-np.clip(y, 0, 1))**3); m = (y >= 0) & (y <= 1) & (q >= back) & (q <= front); cx, cy, r = x+side*H*.26, base-H*.76, H*.27; d = np.hypot(k.X-cx, k.Y-cy); an = np.degrees(np.arctan2(cy-k.Y, (k.X-cx)*side)); curl = (d <= r) & (d >= r*.60) & ((an > -62) & (an < 180)); m |= curl
    v = (front-q)/np.maximum(front-back, 1); ln = np.mod(v*6.5-t*5+.35*np.sin(y*6), 1); k.lay(m, np.where(curl, .50+.35*(d > r*.84), .74-v*.52+.10*y+.20*(ln < .22)-.10*(ln > .8)), rp, ol)
    k.puffs([(x-side*H*(.76-i*.092), base-1-2*h(i, 1), H*(.05+.035*h(i, 2))) for i in range(12)], ramp('70d4fc', 'c4f6ff', 'ffffff'), '2c98e4')
    F = []
    for i in range(13): a = math.radians(-58+i*17); rr = r*(1.0+.10*math.sin(i*2+t*20)); F.append((cx+side*math.cos(a)*rr, cy-math.sin(a)*rr, H*(.045+.035*h(i, 3))))
    k.puffs(F, ramp('70d4fc', 'c4f6ff', 'ffffff'), '2c98e4')
def mermaid_ult(k, t):
    G = 48; f = seg(t, .84, 1); k.lay(k.ell(0, G, 90*out(seg(t, 0, .2))*(1-f), 34*out(seg(t, 0, .2))*(1-f)), .20+.14*(np.mod(np.hypot(k.X, (k.Y-G)/.38)+t*120, 22) < 4), SEA, '0a2868'); u = out(seg(t, .02, .34), 1.8); d = 1-inn(seg(t, .44, .62))
    if t > .40: b = seg(t, .40, .92); k.beam(0, G+2, 25*math.sin(math.pi*cl(.12+b*.9))**.7, -96, t, SEA, '0a2868', 70, .25)
    if d > .02: wave(k, 1, -74+34*u, G+10, 84*u*d, t); wave(k, -1, 74-34*u, G+10, 84*u*d, t)
    if t > .36: v = seg(t, .36, .54); (t < .86) and trident(k, 0, -46+52*inn(v, 1.7)-6*seg(t, .8, .86), 1.7, math.pi/2, L=30)
    if t > .52: k.splash(seg(t, .52, .98), 84, 0, G, SEA, '0a2868', 21, .78, 3, .38); k.ring(94*out(seg(t, .52, .95)), .38, G, 10*(1-seg(t, .52, .95)), SEA, .3, 1)
    bubbles(k, seg(t, .1, 1), 26, 84, G, 4, 120, 6)
    for i in range(12): u = seg(t, .45+h(i, 1)*.25, .8+h(i, 2)*.2); (0 < u < 1) and k.spark((h(i, 3)-.5)*160, -70+h(i, 4)*110, 9*math.sin(math.pi*u), SEA)
# ───── 그리핀
def talon(k, x, y, z, grip):
    """위에서 움켜쥐는 황금 발"""
    H = lambda p: [(x+q[0]*z, y+q[1]*z) for q in p]
    for s, l in ((-1, 0), (1, 0), (0, 1)):
        sp = s*(20-11*grip); K1 = [(s*3-3, -18), (sp*1.05-3, -5+l*3), (sp*1.15-2.4, 6+l*4), (sp*1.15+2.4, 6+l*4), (sp*1.05+3.4, -5+l*3), (s*3+3, -18)]; k.lay(k.poly(H(K1)), .62-.25*((k.X-x)/z-sp)/6-.14*(np.mod(k.Y/z, 5) < 1.2), GOLD, '3c1c08'); tip = sp*(1.15-.6*grip); k.lay(k.poly(H([(sp*1.15-3, 5+l*4), (sp*1.15+3, 5+l*4), ((sp*1.15+tip)/2+1.4*(1 if s >= 0 else -1), 14+l*4), (tip, 21+l*4), ((sp*1.15+tip)/2-2, 13+l*4)])), .35+.5*((k.Y-y)/z < 11+l*4), IRON, '10080c')
    k.lay(k.poly(H([(-6, -44), (6, -44), (6, -17), (-6, -17)])), .6-.3*(k.X-x)/(8*z)-.16*(np.mod(k.Y/z, 6) < 1.4), GOLD, '3c1c08'); [k.feather(x+i*4*z, y-46*z, 90+i*9, 17*z, 4.4*z, EAG, '241004') for i in (-2, 2, -1, 1, 0)]
def griffin_hit(k, t): claws(k, t, 48, 4, 13, GOLD, '5c3008', 32, .20, dl=.05); k.burst(seg(t, .2, .9), 26, 9, GOLD, 4, 2, seed=2); plumes(k, t, 5, 40, EAG, '241004', 3, 19, 4)
def griffin_big(k, t):
    G = 32; u = inn(seg(t, 0, .30), 1.6)
    if t > .26: v = seg(t, .26, 1); k.cracks(58, .42, G, seg(v, 0, .3), GOLD, EAG[:1], 11, 3, w=2, fade=seg(v, .4, .9)) if v < .9 else None; k.ring(60*out(v), .42, G, 10*(1-v), GOLD, .3, 1, brk=v*.5); dust(k, seg(v, 0, .8), 48, G, 14, 9, AIR, '7c5424')
    if t < .80: talon(k, 0, -62+58*u-60*inn(seg(t, .62, .80)), 1.35, seg(t, .22, .34))
    k.burst(seg(t, .27, .85), 58, 15, GOLD, 0, 14, seed=5, ol='7c4010', core=False); plumes(k, seg(t, .25, 1), 9, 58, EAG, '241004', 6, 23, 4.6, 0, 4)
def comet(k, x, y, z, t):
    """내리꽂는 그리핀: 빛 꼬리·접은 두 날개·부리"""
    a = math.radians(118); c, d = math.cos(a), math.sin(a); u = (k.X-x)*c+(k.Y-y)*d; w = -(k.X-x)*d+(k.Y-y)*c; L = 120*z; q = np.clip(-u/L, 0, 1); st = ha(np.floor(w/2), 3); k.lay((u <= 6) & (-u <= L*(.55+.45*st)) & (np.abs(w) <= 21*z*(1-q)**.6*np.minimum(1, .3+(-u+10)/18/z)), 1.0-np.abs(w)/(22*z)*.5-q*.45+st*.1, GOLD, '7c4010')
    H = lambda p: [(x+(m*c-n*d)*z, y+(m*d+n*c)*z) for m, n in p]
    for s in (-1, 1):
        for i in range(5): b = H([(2-i*4, s*4)])[0]; k.feather(*b, 118+180-s*(20+i*7), (42-i*5)*z, 5*z, EAG, '241004', s*.12)
    k.lay(k.poly(H([(16, 0), (9, -7), (-12, -6), (-22, 0), (-12, 6), (9, 7)])), .62-w/(9*z)*.35, EAG, '241004'); k.lay(k.poly(H([(18, -5), (20, 5), (10, 8), (6, 0), (10, -8)])), .85, ramp('b0a090', 'e8dcc8', 'ffffff'), '241004'); k.lay(k.poly(H([(18, -4), (31, 0), (18, 4)])), .75, GOLD, '241004'); k.lay(k.ell(*H([(16, 2)])[0], 1.5*z), 0, IRON)
def griffin_ult(k, t):
    G = 48; b = seg(t, 0, .40)
    if t < .40: w = 32*math.sin(math.pi*cl(.1+b*.9))**.6; q = np.clip((k.Y+96)/(96+G), 0, 1); x = np.abs(k.X)/(w*(.45+.55*q)); k.lay((x <= 1) & (k.Y < G) & (np.mod(np.floor(k.X/(3+5*q))+int(t*30), 3) > 0), .55-.3*x, AIR); k.ring(40+44*(1-out(b)), .38, G, 3, GOLD, .5, 1); k.ring(26+30*(1-out(b)), .38, G, 2, GOLD, .5, 1)
    if .10 < t < .42: u = inn(seg(t, .10, .42), 1.5); comet(k, 58*(1-u), -108+(G+92)*u, 1.35, t)
    if t > .40:
        v = seg(t, .40, 1); k.lay(k.ell(0, G, 66*out(seg(v, 0, .2)), 23*out(seg(v, 0, .2))), .1, EAG) if v < .8 else None; k.cracks(90, .38, G, seg(v, 0, .22), GOLD, EAG[:1], 14, 6, w=2, fade=seg(v, .5, .95)) if v < .92 else None
        for d in (0, .14): k.ring(94*out(seg(v, d, .8+d)), .38, G, 14*(1-seg(v, d, .8+d)), GOLD, .25, 1, brk=v*.5)
        dust(k, seg(v, 0, .75), 80, G+2, 20, 12, AIR, '7c5424'); wv = out(seg(v, .03, .28), 2.6); fl = 1-inn(seg(v, .62, .92))
        if fl > .05: k.wing(-7, G-12, -1, wv*fl, 92*(.35+.65*wv), GOLD, '7c4010', 10); k.wing(7, G-12, 1, wv*fl, 92*(.35+.65*wv), GOLD, '7c4010', 10); k.beam(0, G, 15*fl, -96, t, GOLD, lo=.3)
        k.burst(seg(v, 0, .7), 88, 18, GOLD, 0, G-14, .8, seed=3, ol='7c4010'); debris(k, v, 14, 88, G, EAG, 41, .9, 8, '241004'); plumes(k, seg(v, .1, 1), 14, 88, EAG, '241004', 13, 27, 5.2, 0, -6, 44)
# ───── 유니콘
def horn(k, x, y, z, rot, a=1.):
    c, d = math.cos(rot), math.sin(rot); u = ((k.X-x)*c+(k.Y-y)*d)/z; w = (-(k.X-x)*d+(k.Y-y)*c)/z; pr = 6*(1-np.clip(u/52, 0, 1)); m = (u >= 0) & (u <= 52) & (np.abs(w) <= pr); sp = np.mod(u+w*1.1, 8.5); k.lay(m, .82-w/np.maximum(pr, .5)*.22-.42*(sp < 1.7), ramp('8c60b8', 'c8a0e8', 'f4e0ff', 'ffffff'), '4c2c78'); k.lay(m & (sp > 1.7) & (sp < 3.6), .42+.2*(w < 0), GOLD)
def stars(k, t, n, R, seed=0, r=8, cx=0, cy=0, up=14, pal=None):
    for i in range(n):
        u = seg(t, h(i, seed)*.35, .65+.35*h(i, seed+1))
        if 0 < u < 1: a = (i+h(i, seed+2))/n*P2; q = R*(.25+.75*out(u, 1.6))*(.6+.5*h(i, seed+3)); k.spark(cx+math.cos(a)*q, cy+math.sin(a)*q*.85-up*u, r*(.5+.7*h(i, seed+4))*math.sin(math.pi*u)**.7, (pal or BOW)[i % len(pal or BOW)])
def bow(k, R, w, cx, cy, a0, a1, sq=1., ol='58306c', wob=0):
    x, y = k.X-cx, (cy-k.Y)/sq; r = np.hypot(x, y); th = np.degrees(np.arctan2(y, x)); m = (th >= min(a0, a1)) & (th <= max(a0, a1)); al = m & (r <= R) & (r > R-w*6); k.lay(al, .5, BOW[0], ol)
    for i in range(6): v = (R-i*w-r)/w; k.lay(m & (v >= 0) & (v <= 1), .95-.55*v+.12*(np.mod(th*2-wob*300, 40) < 6), BOW[i])
def unicorn_hit(k, t):
    u = out(seg(t, 0, .28)); [k.slash(seg(t, .02+i*.02, .95), 45-i*3.6, -200, -20, .10, BOW[i], 0, 20, .95, strands=.2) for i in range(6)]
    if t < .55: horn(k, -44+18*u-10*seg(t, .35, .55), 12-7*u, .92, -.32)
    k.burst(seg(t, .18, .85), 32, 12, HOLY, 24, -14, seed=2, ol='c878b8'); stars(k, t, 9, 40, 3, 9)
def unicorn_big(k, t):
    G = 32; f = 1-inn(seg(t, .76, .98)); a = out(seg(t, .02, .34)); k.ring(58*out(t), .40, G, 8*(1-t), HOLY, .2, 1)
    if f > .02: bow(k, 58, 3.4*f+.3, 0, G-2, 180-180*a, 180, 1.05, wob=t); [k.puffs([(x+i*7, G+1-(3 if i % 2 else 0), 8.5*f*(1 if i % 2 else .8)) for i in range(-2, 3)], ramp('c8a8e8', 'f0dcff', 'ffffff'), '8c60b8') for x in ((-48,) if a < .95 else (-48, 48))]
    q = seg(t, .22, .82)
    if 0 < q < 1:
        z = 24*out(q*3, 3)*(1-inn(seg(q, .7, 1))); P = [(math.sin(i/6*P2)*z, -2-math.cos(i/6*P2)*z*1.1) for i in range(6)]; m = k.poly(P); k.lay(m, .55-.35*((k.X)+(k.Y))/30, HOLY, 'b06cc0'); k.lay(k.line(P+P[:1], 2), .85, GOLD); [k.lay(k.line([(0, -2), p]), .75, HOLY) for p in P]; k.spark(0, -2, z*.9, GOLD)
    stars(k, t, 18, 58, 5, 10, 0, 0, 24)
def blossom(k, x, y, r, rot, n, rp, ol, sq=1.):
    for i in range(n): a = rot+i/n*P2; cx, cy = x+math.cos(a)*r*.56, y+math.sin(a)*r*.56*sq; X, Y = k.X-cx, (k.Y-cy)/sq; u, v = X*math.cos(a)+Y*math.sin(a), -X*math.sin(a)+Y*math.cos(a); k.lay((u/(r*.46))**2+(v/(r*.27))**2 <= 1, .5+u/r*.8-.2*(np.abs(v) < .8), rp, ol)
def unicorn_ult(k, t):
    G = 46; f = 1-inn(seg(t, .80, .98)); k.circle(88, .40, G, out(seg(t, 0, .24)), GOLD, t*1.2, (8, 3), 20, 1-f, lv=.7); a = out(seg(t, .12, .42), 1.8)
    if f > .02 and a > 0: bow(k, 90, 4.6*f, 0, G-4, 180-180*a, 180, 1.32, wob=t); bow(k, 60, 3*f, 0, G-4, 0, 180*a, 1.32, wob=-t)
    if a > .1 and f > .05: [k.puffs([(x+i*9, G-2-(4 if i % 2 else 0), 10.5*f*(1 if i % 2 else .78)*min(1, a*2)) for i in range(-2, 3)], ramp('c8a8e8', 'f0dcff', 'ffffff'), '8c60b8') for x in ((-74, 74) if a > .9 else (-74,))]
    if t > .22 and f > .02: k.beam(0, G+2, 23*out(seg(t, .22, .36))*f, -96, t, HOLY, 'c890d8', 50, .1)
    if t > .30 and f > .05: z = out(seg(t, .30, .44), 3)*f; blossom(k, 0, G, 48*z, t*1.5, 8, PINK, '841c58', .42); blossom(k, 0, G-2, 29*z, -t*1.5, 6, HOLY, 'b06cc0', .42); horn(k, 0, G-6+8*(1-z), 1.55*z, -math.pi/2)
    for d in (.30, .46, .62): u = seg(t, d, d+.36); k.ring(94*out(u), .40, G, 7*(1-u), HOLY, .2, 1)
    stars(k, seg(t, .15, 1), 34, 94, 8, 13, 0, -14, 34)
    for i in range(9): u = seg(t, .38+h(i, 1)*.25, .78+h(i, 2)*.22); (0 < u < 1) and k.heart((h(i, 3)-.5)*150, G-20-78*u, 6.5*math.sin(math.pi*u)**.5, PINK, '601040')
# ───── 듀라한
def ghost(k, x, y, r, t, seed=0, side=1, L=2.6):
    """넋: 해골 얼굴 + 뒤로 흩날리는 넋불"""
    if r < 3: return
    P = [(x-side*0, y)]
    for j in range(16):
        u = j/15; xx = x+math.sin(u*5-t*12+seed)*r*.6*u; yy = y+u*r*L; q = r*(1.02-u*.92); k.lay(k.ell(xx, yy, q, q), .62-u*.45, SOUL, '043038') if j == 0 else k.lay(k.ell(xx, yy, q, q), .60-u*.42+.18*(np.abs(k.X-xx) < q*.35), SOUL)
    k.flame(x, y+r*.1, r*1.12, r*1.9, t, SOUL, '043038', seed); k.skull(x, y, r*.92, ramp('14746c', '7cd8c0', 'd8fff0', 'ffffff'), BLOOD[2:], '04242c', .22*(.5+.5*math.sin(t*18+seed)), side)
def dull_hit(k, t):
    k.slash(t, 36, -122, 70, .40, SOUL, -6, 0, .95, ol='043038'); [k.flame(math.cos(a)*30-4, 12+math.sin(a)*24, 5, 20*math.sin(math.pi*seg(t, .15+i*.05, .75+i*.05)), t, SOUL, '043038', i) for i, a in enumerate((-.9, -.3, .3, .9))]; k.slash(seg(t, .08, .9), 38, -110, 66, .07, BLOOD, -6, 0, .95)
def dull_big(k, t):
    G = 34; k.ring(56*(1-out(t)*.7), .40, G, 6, SOUL, .2, .8, brk=t); q = seg(t, .06, .92)
    k.slash(seg(t, 0, .6), 58, 200, 340, .26, SOUL, 0, 8, 1, ol='043038')
    for i in range(8): u = seg(t, .08+i*.03, .72+i*.03); a = i/8*P2+u*3; r = 56*(1-out(u, 1.5)); (0 < u < 1) and k.flame(math.cos(a)*r, 10+math.sin(a)*r*.6, 6.5*(1-u*.3), 26*(1-u*.4), t, SOUL, '043038', i)
    ghost(k, 0, 10-34*out(q), 19*out(seg(q, 0, .3), 3)*(1-inn(seg(q, .72, 1))), t, 2)
def scythe(k, x, y, z, rot, a=1.):
    c, d = math.cos(rot), math.sin(rot); H = lambda p: [(x+(m*c-n*d)*z, y+(m*d+n*c)*z) for m, n in p]; k.lay(k.poly(H([(-1.5, -30), (1.5, -30), (2.4, 0), (1.2, 34), (-1.2, 34), (0, 0)])), .4, IRON, '04141c')
    P = [(-3, -31), (8, -37), (22, -36), (35, -28), (44, -14), (46, -4), (38, -14), (28, -21), (16, -24), (4, -24), (-3, -25)]; m = k.poly(H(P)); u, v = ((k.X-x)*c+(k.Y-y)*d)/z, (-(k.X-x)*d+(k.Y-y)*c)/z; e = np.hypot((u-8)/40, (v+0)/37); k.lay(m, .28+.42*(e < .80)+.25*(e < .70)+.12*(np.mod(u*1.0+v, 9) < 1.4), SOUL, '04141c'); k.lay(k.poly(H([(-5, -33), (3, -34), (4, -23), (-5, -23)])), .55, IRON, '04141c'); k.lay(k.ell(*H([(-.5, -28)])[0], 2.2*z), .9, BLOOD)
def dull_ult(k, t):
    G = 46; f = seg(t, .80, .98); k.lay(k.ell(0, G, 80*out(seg(t, 0, .2)), 31*out(seg(t, 0, .2))), .02, IRON) if t < .84 else None; k.circle(88, .40, G, out(seg(t, 0, .22)), SOUL, -t*1.3, (5, 2), 20, f)
    for i in range(14): a = i/14*P2+.2; s = math.sin(a); hh = 30*math.sin(math.pi*seg(t, .10+.10*h(i), .86))*(.8+.5*h(i, 2)); (s < 0) and k.flame(math.cos(a)*86, G+s*34, 7.5, hh, t, SOUL, '043038', i)
    for i, (x, r, d) in enumerate(((-54, 14, .18), (54, 14, .24), (-28, 11, .32), (30, 11, .36))): u = seg(t, d, .94); ghost(k, x+6*math.sin(t*9+i), G-8-(70+16*(i % 2))*out(u, 1.4), r*out(seg(u, 0, .22), 3)*(1-inn(seg(u, .80, 1))), t, i, 1 if x < 0 else -1)
    q = seg(t, .26, .48); w = seg(t, .48, .60)
    if .22 < t < .82: scythe(k, -6+8*w, 4, 1.55*out(seg(t, .22, .34), 3)*(1-inn(seg(t, .74, .82))), -1.25+.35*q-(-2.7)*out(w, 2) if t > .48 else -1.25-.35*q)
    k.slash(seg(t, .47, .90), 72, -170, 60, .36, SOUL, 0, 10, .84, ol='043038'); k.slash(seg(t, .50, .92), 62, -160, 50, .06, BLOOD, 0, 10, .84)
    if t > .54: v = seg(t, .54, .80); L = 92*out(v, 3); ww = 3.4*(1-v); k.lay((np.abs(k.Y+k.X*.34-4) < ww*(1-np.clip(np.abs(k.X)/L, 0, 1))**.5) & (np.abs(k.X) < L), 1, SOUL, '043038') if v < 1 else None; k.ring(94*out(seg(t, .54, 1)), .40, G, 10*(1-seg(t, .54, 1)), SOUL, .2, 1, brk=.3)
    for i in range(14): a = i/14*P2+.2; s = math.sin(a); hh = 34*math.sin(math.pi*seg(t, .10+.10*h(i), .86))*(.8+.5*h(i, 2)); (s >= 0) and k.flame(math.cos(a)*86, G+s*34, 8, hh, t, SOUL, '043038', i)
    embers(k, seg(t, .2, 1), 26, 88, G, SOUL, 7, 84)
# ───── 투사체 48x32 (머리가 오른쪽, 축 30,16)
def bolt(k, i, name):
    t = i/4
    if name == 'siren':
        for j in range(3): r = 9+j*6-(i % 4)*1.5; x = np.hypot(k.X-9, k.Y); th = np.degrees(np.abs(np.arctan2(k.Y, -(k.X-9)))); k.lay((th < 52-j*7) & (np.abs(x-r) < 1.4-j*.25), .9-j*.2, SONG)
        k.note(6, 1, 4.6, TEAL if i % 2 else PINK, '180c48', True, .12*math.sin(i*1.57)); return
    if name == 'mermaid':
        u = (k.X+20)/36; w = 7.5*np.clip(u, 0, 1)**.9+np.sin(k.X*.55+i*1.57)*1.3; k.lay((u >= 0) & (np.abs(k.Y) <= w) & (k.X < 7), .9-np.abs(k.Y)/9*.5-.25*(np.mod(k.X*1.1+np.abs(k.Y)-i*3, 9) < 3), SEA, '0a2868'); k.ball(8, 0, 8, SEA, '0a2868'); k.lay(k.ell(5, -3.4, 2.4, 1.6), 1, SEA); [k.bubble(-17+j*8, (-9, 9, -10)[j]+((i+j) % 2), 2.6, SEA) for j in range(3)]; return
    if name == 'unicorn':
        for j in range(6): y0 = (j-2.5)*2.3; k.lay((k.X > -22+((i+j) % 4)*2) & (k.X < 8) & (np.abs(k.Y-y0*(.45+.55*(k.X+22)/30)-np.sin(k.X*.3+i*1.57)*1.2) < 1.25), .55+.4*(k.X+22)/30, BOW[j])
        k.spark(8, 0, 14-(i % 2)*2, HOLY); k.ball(8, 0, 4.5, HOLY, 'c878b8'); return
    rp, ol = {'monolith_golem': (STONE, '10121c'), 'minotaur': (FIRE, '5c0c0c'), 'harpy': (RED, '30081a'), 'griffin': (EAG, '241004'), 'dullahan': (SOUL, '043038')}[name]
    tr = {'monolith_golem': RUNE, 'harpy': WIND, 'griffin': GOLD}.get(name, rp); u = np.clip((k.X+22)/30, 0, 1); st = ha(np.floor(k.Y/1.6), i % 2); k.lay((k.X > -22+12*st) & (k.X < 7) & (np.abs(k.Y) < 6.5*u**.8), .95-np.abs(k.Y)/8*.6-(1-u)*.3, tr)
    if name == 'monolith_golem': k.rock(8, 0, 10, i*1.57, 3, rp, ol)
    elif name in ('harpy', 'griffin'): k.feather(-14, 0, 0, 33, 5.6, rp, ol, .04*(i % 2))
    elif name == 'dullahan': k.skull(7, -1, 8, ramp('14746c', '7cd8c0', 'd8fff0', 'ffffff'), BLOOD[2:], '04242c', .15*(i % 2))
    else: k.ball(8, 0, 8, rp, ol)
SET = [('monolith_golem', golem_hit, golem_big, golem_ult), ('minotaur', mino_hit, mino_big, mino_ult), ('harpy', harpy_hit, harpy_big, harpy_ult), ('siren', siren_hit, siren_big, siren_ult), ('mermaid', mermaid_hit, mermaid_big, mermaid_ult), ('griffin', griffin_hit, griffin_big, griffin_ult), ('unicorn', unicorn_hit, unicorn_big, unicorn_ult), ('dullahan', dull_hit, dull_big, dull_ult)]
def fr(f, n, i, N): k = K(n); f(k, (i+.55)/N); return k.img()
def sheet(S):
    name, a, b, c = S; im = Image.new('RGBA', (1536, 608))
    for i in range(16): im.paste(fr(c, 192, i, 16), (i % 8*192, i//8*192))
    for i in range(12): im.paste(fr(b, 128, i, 12), (i*128, 384))
    for i in range(9): im.paste(fr(a, 96, i, 9), (i*96, 512))
    for i in range(4): k = K(48, 32); bolt(k, i, name); im.paste(k.img(), (864+i % 2*48, 512+i//2*32))
    return im
if __name__ == '__main__':
    wr = sys.argv[1] == 'write'; d = OUT if wr else sys.argv[1]; os.makedirs(d, exist_ok=True)
    for S in SET:
        if sys.argv[2:] and S[0] not in sys.argv[2:]: continue
        im = sheet(S)
        import tone; o = Image.new('RGBA', im.size)        # 반투명하고 짙게: 고유기·전용타·평타·투사체 따로
        for box in ((0, 0, 1536, 384), (0, 384, 1536, 512), (0, 512, 864, 608), (864, 512, 960, 576)): q = im.crop(box); o.paste(tone.sheet(q, q.width, q.height), box[:2])
        im = o
        if not wr: bg = Image.new('RGBA', im.size, (66, 62, 74, 255)); bg.alpha_composite(im); im = bg
        im.save(os.path.join(d, S[0]+'.png')); print(S[0])
