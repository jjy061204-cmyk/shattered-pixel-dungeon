# 4성 이상 소환수 32종의 전용 이펙트 (12-24) — 원작 굵기 도트, 반투명·번짐 없이 딱딱한 빛깔 넷
#  effects/summon_hit.png  평타  32x32 x 7장 x 32줄 / effects/summon_bolt.png 투사체·혀·촉수 24x16 x 4장 x 32줄
#  effects/summon_ult.png  고유기 64x64 x 10장 x 32줄 / effects/summon_skill.png 고유 기술 공용(기술 빛깔로 물들임) 48x48 x 8장 x 8줄
#  줄 차례 = SummonSignature enum 차례 (ORDER).   python3 summon_fx.py write | python3 summon_fx.py 확인.png
import math, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tone
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'effects')
def hx(s): return (int(s[:2], 16), int(s[2:4], 16), int(s[4:], 16))
def H(a, b=0): return ((a*73856093) ^ (b*19349663) ^ 0x5bd1e995) % 1000/1000
# 작은 조각 (1 짙음 2 바탕 3 밝음 4 흰빛)
BIT = {
 'rock': ["2321", "2221", ".11."], 'pebble': ["32", "21"], 'leaf': [".33.", "3321", ".21."], 'feather': ["..4", ".32", "321", "21."], 'petal': ["33.", "342", ".21"], 'note': [".34", ".3.", "23.", "22."], 'star': [".4.", "434", ".4."], 'snow': ["4.4", ".3.", "4.4"],
 'drop': [".4.", "332", "221"], 'bubble': [".3.", "3.4", ".3."], 'flame': ["..3.", ".33.", "2432", ".22."], 'spore': ["32", "21"], 'shard': ["..4", ".32", "32.", "1.."], 'spark': ["4", "3", "2"], 'bone': ["4.4", ".3.", "3.3"], 'coin': [".4.", "343", ".2."], 'slime': [".4.", "3322", ".21."], 'cross': [".4.", "444", ".4."],
 'moon': [".44", "43.", ".44"], 'eye': [".33.", "3143", ".33."], 'heart': ["4.4", "343", ".3."], 'blood': [".3", "32", "21"], 'dust': ["3"], 'scale': ["34", "23"], 'light': [".3.", "343", ".3."], 'arrow': ["..4", "334", "..4"], 'void': ["12", "31"], 'rune': ["4.4", "4.4", ".4."]}
ICON = {
 'golem': ["..222222..", ".23333332.", "2333333332", "2344334432", "2333333332", ".23322332.", "..222222..", ".2.2222.2."],
 'axe': ["...22....", ".233222..", "2334322..", "2344432..", "2334322..", ".233222..", "...22....", "...11....", "...11....", "...11....", "...11...."],
 'feather': ["......34", "....3443", "...34432", "..34432.", ".344322.", ".343221.", "34322...", "322.....", "2.......", "1......."],
 'note': ["...4444444", "...4333334", "...4.....4", "...4.....4", "...4.....4", ".334...334", "3334..3334", "333...333."],
 'trident': ["4..4..4", "4..4..4", "43.4.34", ".43434.", "..343..", "...3...", "...3...", "...2...", "...2...", "...2..."],
 'wing': ["......4444", "...4444433", ".444433322", "4433332222", ".33222211.", "..2221....", "...21....."],
 'horn': [".....4", "....43", "...443", "..4432", "..3432", ".34432", ".33322", "344332", "333221"],
 'skull': ["..44444..", ".4444444.", "444444444", "411444114", "411444114", "444414444", ".4444444.", "..4.4.4..", "..4.4.4.."],
 'crown': ["4...4...4", "43.444.34", "444444444", "434434434", "333333333", "222222222"],
 'snow': ["....4....", "..4.4.4..", "...444...", ".4..4..4.", "444444444", ".4..4..4.", "...444...", "..4.4.4..", "....4...."],
 'flame': ["....3....", "...33..3.", ".3.343.3.", ".3344333.", "334444433", "344444443", "334444433", ".3344433.", "..33333.."],
 'eye': ["....33333....", "..334414433..", ".33444144433.", "3344441444433", ".33444144433.", "..334414433..", "....33333...."],
 'fist': [".444444..", "44344344.", "443443444", "443443444", "444444444", ".44444444", "..444444.", "..22222.."],
 'flower': ["...444...", ".4433344.", "443444344", "434222434", "434212434", "443444344", ".4433344.", "...444..."],
 'moon': ["...4444..", "..4443...", ".4443....", ".444.....", ".444.....", ".4443....", "..4443..4", "...444444", ".....444."],
 'shroom': ["...44444...", ".444334444.", "44433444344", "43344444334", "44444444444", "...33333...", "...32323...", "...33333..."],
 'aurora': ["4....4....4", "43..343..34", "343.343.343", ".34343434.", ".233232332.", "..2.232.2..", "....2.2...."],
 'dragon': ["....4..4....", "...44.44....", "..44444444..", ".44444144444", "444444444444", "44444433333.", "4444.4.4.4..", ".44443333...", "..4444......"],
 'wolf': ["..4.....4..", "..44...44..", "..444.444..", ".444444444.", ".411444114.", ".444444444.", "..4444444..", "...44144...", "...4.4.4...", "....444...."],
 'mount': [".....4.....", "....444....", "...44444...", "..4334344..", ".333323333.", "33332223333", "33222222233"],
 'tree': ["...4444...", ".44444444.", "4444344444", "4434444344", ".44444444.", "...2222...", "....22....", "...2222..."],
 'lotus': ["....44....", ".4..44..4.", ".44.44.44.", "4.444444.4", "4444444444", ".44444444.", "...3333..."],
 'snake': ["..4444....", ".444144...", ".4444443..", "..444.....", "...444....", "....444.44", ".....44444", "4444.4444.", ".444444..."],
 'sword': ["....4....", "....4....", "...444...", "...444...", "...434...", "...434...", "...434...", "...434...", ".2222222.", "....2....", "....2....", "....2...."],
 'star': ["....4....", "....4....", "...444...", "444444444", ".4444444.", "..44444..", "..44.44..", ".44...44."],
 'cross': ["...444...", "...444...", "...444...", "444444444", "444444444", "...444...", "...444...", "...444...", "...444...", "...444..."],
 'bow': ["..444.....", "....44...4", ".....44.44", "444444444.", "444444444.", ".....44.44", "....44...4", "..444....."],
 'shield': ["444444444", "433343334", "433343334", "444444444", "433343334", ".4333334.", ".4433344.", "..44444..", "....4...."],
 'dagger': ["4.......4", "44.....44", ".44...44.", "..44.44..", "...444...", "..44.44..", ".22...22.", "22.....22"],
}
class C:
    def __init__(s, n, pal): s.n, s.im, s.pal, s.c = n, Image.new('RGBA', (n, n)), pal, n/2
    def put(s, x, y, v, fade=0.0):
        x, y = int(math.floor(x)), int(math.floor(y))
        if v <= 0 or not (0 <= x < s.n and 0 <= y < s.n): return
        if fade > 0 and H(x*3+7, y*5+1) < fade: return
        s.im.putpixel((x, y), s.pal[min(4, int(v))]+(255,))
    def disc(s, x, y, r, v, fade=0):
        for a in range(-int(r)-1, int(r)+2):
            for b in range(-int(r)-1, int(r)+2):
                if a*a+b*b <= r*r+.2: s.put(x+a, y+b, v, fade)
    def stamp(s, g, x, y, fade=0, flash=False, flip=False, k=1, dim=0):
        w = max(len(r) for r in g); h = len(g)
        for j, r in enumerate(g):
            r = r.ljust(w, '.'); r = r[::-1] if flip else r
            for i, ch in enumerate(r):
                if ch == '.': continue
                for a in range(k):
                    for b in range(k): s.put(x-w*k/2+i*k+a, y-h*k/2+j*k+b, 4 if flash else max(1, int(ch)-dim), fade)
    def outline(s, col):
        q = s.im.copy()
        for y in range(s.n):
            for x in range(s.n):
                if s.im.getpixel((x, y))[3] == 0 and any(0 <= x+a < s.n and 0 <= y+b < s.n and s.im.getpixel((x+a, y+b))[3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): q.putpixel((x, y), col+(255,))
        s.im = q
# ── 모양들. t: 0→1, S: 크기
def ease(t): return 1-(1-t)**2.2
def slash(c, t, S, a0=-150, a1=30, w=.34, cx=0, cy=0, sq=.8):
    """초승달 베기: 앞머리가 밝고 꼬리가 가늘어지며 흩어짐"""
    head = min(1, t*2.1); tail = max(0, t*1.7-.7)
    for q in range(260):
        u = q/259
        if not tail <= u <= head: continue
        a = math.radians(a0+(a1-a0)*u); th = w*S*math.sin(math.pi*min(1, max(.02, (u-tail)/max(.05, 1-tail)*.96)))**.7*(1-t*.35)
        for r in range(int(th*2)+1):
            rr = S-r*.5; v = 4 if r*.5 < th*.42 else 3 if r*.5 < th*.72 else 2
            c.put(c.c+cx+rr*math.cos(a), c.c+cy+rr*sq*math.sin(a), v, max(0, t-.62)*1.9)
def claws(c, t, S, n=3, ang=35, sp=.42):
    for k in range(n):
        d = (k-(n-1)/2)*S*sp; tt = min(1, max(0, t*1.5-k*.12)); a = math.radians(ang); L = S*1.7
        h, tl = min(1, tt*1.9), max(0, tt*1.7-.75)
        for q in range(90):
            u = q/89
            if tl <= u <= h:
                x = c.c+math.cos(a)*(u-.5)*L-math.sin(a)*d+3*math.sin(u*3.1)*.6; y = c.c+math.sin(a)*(u-.5)*L+math.cos(a)*d; r = 1.7*math.sin(math.pi*min(1, u+.05))
                for z in range(-2, 3):
                    if abs(z) <= r: c.put(x-math.sin(a)*z, y+math.cos(a)*z, 4 if abs(z) < 1 else 3 if z < 0 else 2, max(0, tt-.6)*2)
def bite(c, t, S):
    g = S*.85*(1-ease(min(1, t*2.4))) if t < .45 else (t-.45)*3
    for sd in (-1, 1):
        for k in range(5):
            x = c.c+(k-2)*S*.38; h = S*(.62 if k in (1, 3) else .42); 
            for q in range(int(h)+1):
                w = (1-q/h)*S*.19
                for z in range(-3, 4):
                    if abs(z) <= w: c.put(x+z, c.c+sd*(g+S*.62)-sd*q*1.0-sd*S*.1, 4 if z < 0 or w < 1 else 3, max(0, t-.6)*2.2)
        for q in range(int(S*1.9)): c.put(c.c-S*.95+q, c.c+sd*(g+S*.62), 2, max(0, t-.6)*2.2)
def impact(c, t, S, n=8, rot=0):
    r0, r1 = S*ease(max(0, t*1.3-.35)), S*ease(min(1, t*1.5))
    for k in range(n):
        a = rot+k*2*math.pi/n; L = r1*(1 if k % 2 == 0 else .66)
        for q in range(40):
            r = r0+(L-r0)*q/39
            if r > L: break
            w = 1.6*(1-q/39)*(1-t)
            for z in (-1, 0, 1):
                if abs(z) <= w+.35: c.put(c.c+math.cos(a)*r-math.sin(a)*z, c.c+math.sin(a)*r+math.cos(a)*z, 4 if q < 18 else 3 if q < 30 else 2, max(0, t-.6)*2)
    if t < .35: c.disc(c.c, c.c, S*.34*(1-t), 4)
def ring(c, t, S, sq=.62, w=3.2, cy=0, v0=4):
    r = S*ease(t); th = max(.6, w*(1-t))
    for q in range(int(r*9)+8):
        a = q/(int(r*9)+8)*2*math.pi
        for z in range(int(th*2)+1): c.put(c.c+(r-z*.5)*math.cos(a), c.c+cy+(r-z*.5)*sq*math.sin(a), v0 if z*.5 < th*.4 else 3 if z*.5 < th*.75 else 2, max(0, t-.55)*1.9)
def bits(c, t, S, kind, n=8, grav=.25, seed=0, rise=0, spin=False, r0=.15, k=1):
    for i in range(n):
        a = (i+H(i, seed)*.7)/n*2*math.pi; sp = .62+.5*H(i*7, seed+3); r = S*(r0+ease(t)*sp*(1-r0)); a2 = a+(t*2.2 if spin else 0)
        x, y = c.c+math.cos(a2)*r, c.c+math.sin(a2)*r*.8+grav*S*t*t*1.4-rise*S*t
        if t > .55+.45*H(i, 9): continue
        c.stamp(BIT[kind], x, y, max(0, t-.7)*2.2, flip=i % 2 == 1, k=k, dim=1 if t > .75 else 0)
def pillar(c, t, S, w=.36, wob=1.5):
    h = c.n*.92*ease(min(1, t*2.2)); W = S*w*(1-max(0, t-.55)*1.9)
    if W <= .4: return
    base = c.n*.86
    for q in range(int(h)):
        y = base-q; ww = W*(1.0+.16*math.sin(q*.55-t*18))+(S*.22*max(0, 1-q/6))
        for x in range(-int(ww)-1, int(ww)+2):
            if abs(x) <= ww: c.put(c.c+x+wob*math.sin(q*.25+t*9)*.4, y, 4 if abs(x) < ww*.42 else 3 if abs(x) < ww*.75 else 2, max(0, t-.6)*2+max(0, q/h-.75)*1.4)
def spikes(c, t, S, n=9, tall=.8, lean=.35, seed=0):
    """땅에서 솟는 뾰족한 것(얼음·바위·뿌리): 둥글게 놓고 뒤에서 앞으로"""
    L = sorted([(math.sin(i/n*2*math.pi), i) for i in range(n)])
    for sy, i in L+[(0.05, 99)]:
        a = i/n*2*math.pi if i != 99 else 0; r = S*.72 if i != 99 else 0; x0, y0 = c.c+math.cos(a)*r, c.c+S*.30+sy*S*.40
        tt = min(1, max(0, t*2.1-(.25+.25*H(i, seed) if i != 99 else 0))); dn = max(0, t-.72)*3.4; h = S*tall*(.72+.45*H(i, seed+5))*(1.35 if i == 99 else 1)*(ease(tt)-dn)
        if h <= 1: continue
        w = S*(.17 if i != 99 else .22)
        for q in range(int(h)+1):
            u = q/h; ww = w*(1-u)**.85; X = x0+math.cos(a)*lean*q*(i != 99)
            for z in range(-6, 7):
                if abs(z) <= ww: c.put(X+z, y0-q, 4 if z < -ww*.25 else 3 if z < ww*.35 else 2)
def swirl(c, t, S, arms=3, turns=1.25, sg=1):
    for m in range(arms):
        for q in range(120):
            u = q/119; r = S*u*ease(min(1, t*1.6)); a = m*2*math.pi/arms+sg*(u*turns*2*math.pi-t*7); w = 2.0*(1-u*.6)*(1-t*.6)
            for z in range(-2, 3):
                if abs(z) <= w: c.put(c.c+math.cos(a)*(r+z), c.c+math.sin(a)*(r+z)*.72, 4 if abs(z) < .8 else 3 if z < 0 else 2, max(0, t-.6)*2+max(0, u-.8)*1.2)
def sigil(c, t, S, n=6, sq=.5, cy=0):
    """바닥 마법진: 두 겹 고리와 룬"""
    f = max(0, t-.75)*3.4; k = ease(min(1, t*2.4))
    for R in (S*k, S*k*.74):
        for q in range(int(R*8)+6): a = q/(int(R*8)+6)*2*math.pi; c.put(c.c+R*math.cos(a), c.c+cy+R*sq*math.sin(a), 3, f)
    for q in range(n):
        for b in range(26):
            u = b/25; a0, a1 = [z*2*math.pi/n*(1 if n % 2 else 1)+t*1.4 for z in (q, q+(2 if n > 4 else 1))]; R = S*k*.74
            c.put(c.c+R*(math.cos(a0)*(1-u)+math.cos(a1)*u), c.c+cy+R*sq*(math.sin(a0)*(1-u)+math.sin(a1)*u), 2, f)
def splash(c, t, S, n=9):
    """물·점액 왕관: 둘레로 솟았다 떨어지는 물기둥"""
    ring(c, t, S, .45, 3, S*.32, 4)
    for i in range(n):
        a = i/n*2*math.pi; r = S*(.35+.5*t); h = S*(.95 if i % 2 else .65)*math.sin(math.pi*min(1, t*1.15)); x0, y0 = c.c+math.cos(a)*r, c.c+S*.32+math.sin(a)*r*.45
        for q in range(int(max(0, h))):
            u = q/max(1, h); w = 1.9*(1-u)+(1.2 if u > .82 else 0)
            for z in range(-2, 3):
                if abs(z) <= w: c.put(x0+z+math.cos(a)*q*.35, y0-q, 4 if z < 0 else 3 if z == 0 else 2, max(0, t-.75)*2.6)
def beam(c, t, S, w=.30):
    """가로로 뻗는 빛줄기 (줄 공격의 끝 폭발에도 씀)"""
    W = S*w*(math.sin(math.pi*min(1, t*1.05))**.6)
    for x in range(c.n):
        for z in range(-int(W)-1, int(W)+2):
            ww = W*(1+.14*math.sin(x*.5+t*22))
            if abs(z) <= ww: c.put(x, c.c+z, 4 if abs(z) < ww*.45 else 3 if abs(z) < ww*.78 else 2, max(0, t-.6)*2)
def icon(c, t, name, k=2, y=-4, hold=.75):
    g = ICON[name]
    if t < .06 or t > .97: return
    kk = k if t > .12 else max(1, k-1); c.stamp(g, c.c, c.c+y-3*ease(t), max(0, t-hold)*3.6, flash=t < .22, k=kk)
def stab(c, t, S, n=1, ang=0):
    for m in range(n):
        d = (m-(n-1)/2)*5; tt = min(1, max(0, t*1.4-m*.14)); a = math.radians(ang); L = S*2.1; h, tl = min(1, tt*2.3), max(0, tt*1.9-.8)
        for q in range(110):
            u = q/109
            if tl <= u <= h:
                w = 2.6*math.sin(math.pi*u**.6)*(1-tt*.4); x = c.c+math.cos(a)*(u-.55)*L-math.sin(a)*d; y = c.c+math.sin(a)*(u-.55)*L+math.cos(a)*d
                for z in range(-3, 4):
                    if abs(z) <= w: c.put(x-math.sin(a)*z, y+math.cos(a)*z, 4 if abs(z) < w*.5 else 3 if abs(z) < w*.8 else 2, max(0, tt-.6)*2)
def bolt_fx(c, t, S, n=4, seed=0):
    sd = seed+int(t*14)
    for m in range(n):
        a = m*2*math.pi/n+.4; x, y = c.c, c.c
        for q in range(7):
            nx = c.c+math.cos(a)*S*(q+1)/7+(H(m*9+q, sd)-.5)*S*.4; ny = c.c+math.sin(a)*S*(q+1)/7+(H(m*5+q, sd+4)-.5)*S*.4
            for b in range(9): u = b/8; c.put(x+(nx-x)*u, y+(ny-y)*u, 4 if q < 4 else 3, max(0, t-.6)*2); c.put(x+(nx-x)*u+1, y+(ny-y)*u, 2, max(0, t-.5)*2)
            x, y = nx, ny
def vines(c, t, S, n=5):
    k = ease(min(1, t*1.8)); f = max(0, t-.72)*3
    for m in range(n):
        a0 = m*2*math.pi/n
        for q in range(int(70*k)):
            u = q/69; r = S*(1-u*.72); a = a0+u*3.6; x, y = c.c+math.cos(a)*r, c.c+math.sin(a)*r*.8
            for z in (0, 1): c.put(x+z, y, 3 if z == 0 else 2, f); 
            c.put(x, y+1, 1, f)
            if q % 14 == 6: c.stamp(BIT['leaf'], x, y-2, f, flip=m % 2 == 0)

# ── 종마다: 빛깔(외곽·짙음·바탕·밝음·흰빛), 평타(모양들), 조각, 투사체, 고유기(시간창, 모양…)
def P(*a): return [hx(x) for x in a]
Z = 1.0
SPEC = [
 ('monolith_golem', P('12131e', '3c4c60', '6c8090', '90f4ff', 'e8ffff'), lambda c, t: (impact(c, t, 13, 8, .3), bits(c, t, 14, 'rock', 6)), 'rock', lambda c, t: (sigil(c, t, 28, 6, .5, 10), spikes(c, t, 26, 9, .8), bits(c, t, 28, 'rock', 9, .5), icon(c, t, 'golem', 2, -12))),
 ('minotaur', P('240c08', '8c2c18', 'dc5c24', 'ffb454', 'fff4d0'), lambda c, t: (slash(c, t, 14, -140, 50, .44), bits(c, t, 13, 'spark', 5)), 'shard', lambda c, t: (slash(c, t, 29, -160, 20, .3), slash(c, max(0, t-.18)/.82, 27, 200, 20, .3), impact(c, max(0, t-.3)/.7, 24, 10), icon(c, t, 'axe', 2, -6))),
 ('harpy', P('28101c', 'a04c50', 'e88c78', 'ffd0a8', 'fffaf0'), lambda c, t: (claws(c, t, 13, 3, 40), bits(c, t, 14, 'feather', 5, .4)), 'feather', lambda c, t: (swirl(c, t, 29, 3), bits(c, t, 30, 'feather', 14, .15, spin=True), bits(c, max(0, t-.2)/.8, 24, 'feather', 9, .1, 5, spin=True), icon(c, t, 'wing', 2, -4))),
 ('siren', P('14103c', '4c34a4', '8c64e0', 'c4a8fc', 'f4ecff'), lambda c, t: (ring(c, t, 13, .9), bits(c, t, 14, 'note', 4, -.2)), 'note', lambda c, t: (ring(c, t, 30, .7), ring(c, max(0, t-.2)/.8, 28, .7), ring(c, max(0, t-.4)/.6, 24, .7), bits(c, t, 28, 'note', 10, -.2, spin=True), icon(c, t, 'note', 2, -6))),
 ('mermaid', P('082c54', '1c6cb4', '48b4e8', '9ce8fc', 'f4ffff'), lambda c, t: (splash(c, t, 12, 7), bits(c, t, 13, 'bubble', 4, -.3)), 'bubble', lambda c, t: (splash(c, t, 28, 13), bits(c, t, 28, 'bubble', 12, -.4), icon(c, t, 'trident', 2, -8))),
 ('griffin', P('2c1408', '9c5c1c', 'e0a43c', 'ffe08c', 'ffffff'), lambda c, t: (claws(c, t, 14, 3, 55), impact(c, t, 9, 6)), 'feather', lambda c, t: (claws(c, t, 28, 4, 60, .34), impact(c, max(0, t-.2)/.8, 28, 12), bits(c, t, 28, 'feather', 9, .3), icon(c, t, 'wing', 2, -10))),
 ('unicorn', P('3c2458', 'd06cb8', 'ff9cd4', 'a8f0ff', 'ffffff'), lambda c, t: (stab(c, t, 13, 1, -25), bits(c, t, 14, 'star', 5, -.1)), 'star', lambda c, t: (pillar(c, t, 26, .4), ring(c, t, 29, .5, 3, 18), bits(c, t, 29, 'star', 12, -.5), icon(c, t, 'horn', 2, -6))),
 ('dullahan', P('041c1c', '0c6c5c', '2cc498', '88fcd0', 'f0fff8'), lambda c, t: (slash(c, t, 15, -120, 70, .3), bits(c, t, 12, 'dust', 6, -.5)), 'void', lambda c, t: (slash(c, max(0, t-.35)/.65, 30, -100, 100, .22, sq=1), sigil(c, t, 26, 6, .5, 14), bits(c, t, 28, 'bone', 8, -.4), icon(c, t, 'skull', 2, -10, .6))),
 ('slime_king', P('04300c', '128a26', '3cd048', 'a4ff94', 'fffcc0'), lambda c, t: (splash(c, t, 13, 8), bits(c, t, 14, 'slime', 4, .5)), 'slime', lambda c, t: (splash(c, t, 29, 14), bits(c, t, 30, 'slime', 10, .6), bits(c, t, 26, 'coin', 7, .5, 3), icon(c, t, 'crown', 3, -14))),
 ('glacier_slime', P('0c2c64', '2c74c8', '64b8f4', 'b8ecff', 'ffffff'), lambda c, t: (spikes(c, t, 13, 5, .9), bits(c, t, 14, 'snow', 4, .1)), 'shard', lambda c, t: (spikes(c, t, 29, 13, 1.0), ring(c, t, 30, .5, 3, 10), bits(c, t, 28, 'snow', 10, .1), icon(c, t, 'snow', 2, -14, .5))),
 ('volcano_slime', P('3c0806', 'b82a10', 'f46a10', 'ffc048', 'fff6c8'), lambda c, t: (impact(c, t, 13, 8), bits(c, t, 14, 'flame', 6, .3)), 'flame', lambda c, t: (pillar(c, t, 28, .5, 3), ring(c, t, 30, .45, 4, 18), bits(c, t, 30, 'rock', 8, .8), bits(c, t, 29, 'flame', 10, .5, 4))),
 ('abyss_slime', P('0a0418', '4a1c74', '9034c8', 'e07cf4', 'fff0ff'), lambda c, t: (swirl(c, t, 14, 3, .8), bits(c, t, 12, 'void', 5, 0)), 'void', lambda c, t: (swirl(c, t, 30, 5, 1.4), ring(c, 1-t, 30, .72, 3), bits(c, 1-t, 28, 'void', 12, 0), icon(c, t, 'eye', 3, 0))),
 ('goblin_king', P('0c2c10', '1c7c20', '4cd03c', 'b0ff74', 'faffd8'), lambda c, t: (impact(c, t, 12, 6, .5), bits(c, t, 14, 'flame', 5, -.3)), 'flame', lambda c, t: (impact(c, max(0, t-.15)/.85, 29, 12), ring(c, t, 30, .6), bits(c, t, 30, 'flame', 14, -.2), icon(c, t, 'skull', 3, -4, .55))),
 ('earth_lord', P('1c0c08', '6c4428', 'a8743c', 'ffb83c', 'fff4c0'), lambda c, t: (impact(c, t, 13, 6), bits(c, t, 14, 'rock', 7, .5)), 'rock', lambda c, t: (spikes(c, t, 29, 11, .9), ring(c, t, 30, .5, 5, 10), bits(c, t, 30, 'rock', 12, .6), icon(c, max(0, t-.08), 'fist', 2, -16, .5))),
 ('fairy_queen', P('5c1c58', 'c84c98', 'ff90c8', 'ffd0e8', 'fffce0'), lambda c, t: (ring(c, t, 12, .9, 2), bits(c, t, 14, 'petal', 6, .1)), 'petal', lambda c, t: (sigil(c, t, 29, 8, .55, 6), bits(c, t, 30, 'petal', 14, -.1, spin=True), bits(c, max(0, t-.2)/.8, 26, 'star', 8, -.4, 6), icon(c, t, 'flower', 3, -4))),
 ('moon_rabbit', P('1c1448', '5444b4', '8c80e8', 'c8d8ff', 'fffff0'), lambda c, t: (slash(c, t, 14, 160, -30, .4), bits(c, t, 13, 'star', 4, 0)), 'moon', lambda c, t: (slash(c, t, 30, 170, -10, .34, sq=1), slash(c, max(0, t-.2)/.8, 28, -170, 10, .3, sq=1), bits(c, t, 29, 'star', 11, 0), icon(c, t, 'moon', 3, 0))),
 ('mush_lord', P('2c0c38', '8c2c88', 'd45cb4', '70e8c0', 'f0fff0'), lambda c, t: (bits(c, t, 14, 'spore', 14, -.2), ring(c, t, 11, .8, 2, 0, 3)), 'spore', lambda c, t: (ring(c, t, 30, .6, 4), bits(c, t, 31, 'spore', 26, -.3, k=1), bits(c, max(0, t-.15)/.85, 27, 'bubble', 12, -.4, 5), icon(c, t, 'shroom', 3, -4))),
 ('aurora_fly', P('0c2c48', '1c94a0', '54e8b4', 'c8a0ff', 'fffff0'), lambda c, t: (impact(c, t, 14, 8, .4), bits(c, t, 13, 'light', 5, -.1)), 'light', lambda c, t: (beam(c, t, 28, .34), impact(c, max(0, t-.1)/.9, 28, 12), bits(c, t, 29, 'light', 11, -.2), icon(c, t, 'aurora', 2, -12))),
 ('dragon_kobold', P('3c0808', 'c03010', 'f87820', 'ffc850', 'fff8d0'), lambda c, t: (slash(c, t, 14, -130, 60, .4), bits(c, t, 14, 'flame', 5, .1)), 'flame', lambda c, t: (beam(c, t, 30, .42), bits(c, t, 30, 'flame', 14, 0), icon(c, t, 'dragon', 2, -8))),
 ('fenrir', P('0c1434', '3860b0', '78b8f0', 'c4f0ff', 'ffffff'), lambda c, t: (bite(c, t, 12), bits(c, t, 14, 'shard', 5, .3)), 'shard', lambda c, t: (ring(c, t, 30, .75), ring(c, max(0, t-.25)/.75, 29, .75), bits(c, t, 30, 'shard', 12, .1), icon(c, t, 'wolf', 3, -2))),
 ('mountain_turtle', P('142414', '4c7030', '88b048', 'cce078', 'fffff0'), lambda c, t: (impact(c, t, 12, 6), bits(c, t, 14, 'leaf', 6, .3)), 'rock', lambda c, t: (sigil(c, t, 30, 6, .5, 12), spikes(c, t, 24, 7, .5), bits(c, t, 29, 'leaf', 10, -.1), icon(c, t, 'mount', 3, -8))),
 ('elder_treant', P('0c2410', '3c6c24', '74ac3c', 'bce468', 'ffd0e4'), lambda c, t: (vines(c, t, 13, 3), bits(c, t, 14, 'leaf', 5, .2)), 'leaf', lambda c, t: (vines(c, t, 30, 7), spikes(c, max(0, t-.1)/.9, 26, 8, .6), bits(c, t, 30, 'leaf', 13, 0), icon(c, t, 'tree', 2, -14))),
 ('frog_king', P('341028', 'b03c74', 'f478a4', 'ffb8d0', 'f0ffc0'), lambda c, t: (impact(c, t, 11, 6, .2), bits(c, t, 14, 'drop', 6, .5)), 'lash', lambda c, t: (splash(c, t, 28, 12), impact(c, t, 24, 8), bits(c, t, 29, 'petal', 9, .2), icon(c, t, 'lotus', 3, -8))),
 ('basilisk', P('1c0c2c', '6c3098', 'b05cdc', 'd8e070', 'fffff0'), lambda c, t: (stab(c, t, 13, 2, 30), bits(c, t, 13, 'drop', 5, .5)), 'drop', lambda c, t: (ring(c, 1-t, 30, .75, 3), bits(c, t, 28, 'scale', 12, .2), icon(c, t, 'eye', 4, 0, .55), icon(c, max(0, t-.5)*2, 'snake', 2, 2))),
 ('astrea', P('142050', '4870d0', '90b8fc', 'd8ecff', 'fff8c8'), lambda c, t: (slash(c, t, 15, -160, 20, .26, sq=1), slash(c, max(0, t-.25)/.75, 14, 160, -20, .22, sq=1)), 'light', lambda c, t: (beam(c, t, 30, .16), slash(c, t, 30, -170, 10, .2, sq=1), slash(c, max(0, t-.15)/.85, 30, 170, -10, .2, sq=1), bits(c, t, 30, 'star', 9, 0), icon(c, t, 'sword', 2, -4, .6))),
 ('lunaris', P('1c0c40', '6034b0', 'a078f0', 'd4c0ff', 'fff8a8'), lambda c, t: (impact(c, t, 13, 5, -1.57), bits(c, t, 14, 'star', 6, .1)), 'star', lambda c, t: (sigil(c, t, 29, 8, .6, 4), impact(c, max(0, t-.2)/.8, 28, 10, .3), bits(c, t, 30, 'star', 14, .3), icon(c, t, 'star', 3, -6))),
 ('elysia', P('6c4810', 'd8a030', 'ffd868', 'fff0b0', 'ffffff'), lambda c, t: (impact(c, t, 13, 4, 0), bits(c, t, 13, 'light', 5, -.4)), 'cross', lambda c, t: (pillar(c, t, 30, .5), ring(c, t, 30, .45, 3, 18), bits(c, t, 29, 'cross', 10, -.6), icon(c, t, 'cross', 2, -8))),
 ('garon', P('30080c', 'b0282c', 'f0583c', 'ffb068', 'fff4e0'), lambda c, t: (slash(c, t, 15, -100, 90, .46, sq=1), bits(c, t, 14, 'rock', 5, .5)), 'shard', lambda c, t: (slash(c, t, 31, -110, 100, .4, sq=1), impact(c, max(0, t-.3)/.7, 28, 12), spikes(c, max(0, t-.25)/.75, 24, 7, .5), bits(c, t, 30, 'rock', 9, .6))),
 ('silphina', P('0c3018', '2c8c44', '6cdc70', 'c0fca0', 'ffffff'), lambda c, t: (stab(c, t, 14, 2, -8), bits(c, t, 13, 'leaf', 4, .1)), 'arrow', lambda c, t: (beam(c, t, 28, .2), stab(c, t, 29, 5, 0), bits(c, t, 30, 'leaf', 12, 0, spin=True), icon(c, t, 'bow', 2, -14))),
 ('barkan', P('141c38', '4c6098', '8ca4d8', 'd4e0fc', 'ffe898'), lambda c, t: (impact(c, t, 13, 4, .78), ring(c, t, 12, 1, 2)), 'shard', lambda c, t: (ring(c, t, 30, .8, 4), ring(c, max(0, t-.2)/.8, 26, .8, 3), impact(c, max(0, t-.3)/.7, 28, 8), icon(c, t, 'shield', 4, 0))),
 ('kael', P('140c24', '503078', '8c58c8', 'c8a0f8', 'ff5c78'), lambda c, t: (slash(c, t, 14, -140, 40, .2, sq=1), slash(c, max(0, t-.18)/.82, 14, -40, 140, .2, sq=1)), 'dagger', lambda c, t: (claws(c, t, 28, 5, 45, .24), claws(c, max(0, t-.2)/.8, 28, 5, -45, .24), bits(c, t, 28, 'blood', 9, .5), icon(c, t, 'dagger', 3, 0, .6))),
 ('freya', P('0c3468', '3c8cd4', '84d0f8', 'd0f4ff', 'ffffff'), lambda c, t: (impact(c, t, 13, 6, 0), bits(c, t, 14, 'snow', 5, .1)), 'snow', lambda c, t: (sigil(c, t, 30, 6, .6, 4), spikes(c, max(0, t-.1)/.9, 28, 11, .8), bits(c, t, 31, 'snow', 14, 0, spin=True), icon(c, t, 'snow', 3, -6))),
]
ORDER = [s[0] for s in SPEC]
def frame(fn, n, t, pal, ol=True):
    c = C(n, pal); fn(c, t)
    if ol and t < .8: c.outline(pal[0])
    return c.im
DAG = ["22.........", "2233333333.", "22444444444", "2233333333.", "22........."]
def bolt(kind, pal, f):
    im = Image.new('RGBA', (24, 16)); q = lambda x, y, v: im.putpixel((int(x), int(y)), pal[v]+(255,)) if 0 <= x < 24 and 0 <= y < 16 and v > 0 else None
    if kind == 'lash':                                 # 혀·촉수: 가로로 늘여 쓰는 띠 (끝 8칸은 뭉툭한 끝)
        for x in range(24):
            r = 2 if x < 16 else 4 if 18 <= x <= 21 else 3
            for z in range(-r, r+1): q(x, 8+z, 1 if abs(z) == r else 3 if z < 0 else 2 if z > 0 else 4 if (x+f) % 6 < 2 else 3)
        return im
    g = DAG if kind == 'dagger' else BIT[kind]; big = 1 if kind == 'dagger' else 2; w = max(len(r) for r in g)
    # 꼬리: 머리에서 뒤로 가늘어지는 불꼬리
    for x in range(14):
        r = 3.2*(x/13)**.8; wob = math.sin(x*.9+f*1.57)*1.1
        for z in range(-4, 5):
            if abs(z) <= r and (x > 5 or (x+f+z) % 2): q(x+1, 8+z*.9+wob*(1-x/13), 4 if abs(z) < r*.35 and x > 7 else 3 if abs(z) < r*.7 else 2)
    ox = 21-w*big; oy = 8-len(g)*big/2
    if kind != 'dagger':
        for a in range(-6, 7):
            for b in range(-6, 7):
                if a*a+b*b <= 30+(f % 2)*6: q(15+a, 8+b, 1 if a*a+b*b > 22 else 2)
        ox = 15-w*big/2
    for j, r in enumerate(g):
        for i, ch in enumerate(r):
            if ch != '.':
                for a in range(big):
                    for b in range(big): q(ox+i*big+a, oy+j*big+b, int(ch))
    return im
# ── 고유 기술 공용 (흰 그림을 기술 빛깔로 물들임)
WHITE = [(40, 40, 40), (150, 150, 150), (200, 200, 200), (236, 236, 236), (255, 255, 255)]
SKILL = [
 lambda c, t: (ring(c, t, 23, .7, 4), ring(c, max(0, t-.25)/.75, 20, .7, 3), bits(c, t, 22, 'spark', 8, 0)),                    # 0 둘레로 퍼짐
 lambda c, t: (ring(c, min(1, t*1.6), 20, 1.0, 2.5), ring(c, min(1, max(0, t-.1)*1.6), 17, 1.0, 1.5), bits(c, t, 20, 'star', 5, -.3)),   # 1 보호막
 lambda c, t: (bits(c, t, 18, 'cross', 7, -.7), bits(c, max(0, t-.2)/.8, 16, 'light', 6, -.8, 5), ring(c, t, 18, .4, 2, 14)),     # 2 회복
 lambda c, t: (stab(c, t, 21, 3, 0), bits(c, t, 18, 'dust', 9, .2)),                                                             # 3 돌진
 lambda c, t: (impact(c, t, 22, 8, .2), slash(c, t, 20, -140, 40, .3)),                                                          # 4 강한 일격
 lambda c, t: (bolt_fx(c, t, 22, 5), impact(c, t, 11, 6)),                                                                       # 5 연쇄
 lambda c, t: (ring(c, t, 23, 1, 2), ring(c, max(0, t-.18)/.82, 22, 1, 2), ring(c, max(0, t-.36)/.64, 20, 1, 2)),                # 6 울음·도발
 lambda c, t: (splash(c, t, 20, 9), bits(c, t, 22, 'drop', 7, .5)),                                                              # 7 뱉기·흡수
]
def make():
    n = len(SPEC); hit, ult, bo, sk = Image.new('RGBA', (32*7, 32*n)), Image.new('RGBA', (64*10, 64*n)), Image.new('RGBA', (24*4, 16*n)), Image.new('RGBA', (48*8, 48*8))
    for j, (name, pal, h, b, u) in enumerate(SPEC):
        for i in range(7): hit.paste(frame(h, 32, (i+.6)/7, pal), (i*32, j*32))
        for i in range(10): ult.paste(frame(u, 64, (i+.6)/10, pal), (i*64, j*64))
        for i in range(4): bo.paste(bolt('lash' if name in ('frog_king', 'abyss_slime') else b, pal, i), (i*24, j*16))
    for j, f in enumerate(SKILL):
        for i in range(8): sk.paste(frame(f, 48, (i+.6)/8, WHITE), (i*48, j*48))
    return hit, ult, bo, sk
if __name__ == '__main__':
    hit, ult, bo, sk = make()
    if sys.argv[1] == 'write':
        for n, im in (('hit', hit), ('ult', ult), ('bolt', bo), ('skill', sk)): tone.sheet(im, *dict(hit=(32, 32), ult=(64, 64), bolt=(24, 16), skill=(48, 48))[n]).save(os.path.join(OUT, 'summon_%s.png' % n))
    else:
        k = 2; W = (3*34+3*66+26)*k; pv = Image.new('RGBA', (W*4, 8*66*k), (62, 58, 70, 255))
        for j in range(32):
            X, Y = (j//8)*W, (j % 8)*66*k
            for a, f in enumerate((1, 3, 5)): q = hit.crop((f*32, j*32, f*32+32, j*32+32)); pv.alpha_composite(q.resize((64, 64), 0), (X+a*34*k, Y+32))
            for a, f in enumerate((2, 4, 6)): q = ult.crop((f*64, j*64, f*64+64, j*64+64)); pv.alpha_composite(q.resize((128, 128), 0), (X+(3*34+a*66)*k, Y))
            pv.alpha_composite(bo.crop((0, j*16, 24, j*16+16)).resize((48, 32), 0), (X+(3*34+3*66)*k, Y+48))
        pv.save(sys.argv[1]); sk.resize((768, 768), 0).save(sys.argv[1].replace('.png', '_sk.png'))
