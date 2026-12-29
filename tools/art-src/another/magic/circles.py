# 학파마다 다른 마법진. 그어지고(룬이 하나씩 켜짐) → 천천히 돌다 → 빛가루로 흩어짐
from eng import *
TAU = 2 * math.pi
def ngon(n, r, a=-math.pi / 2, step=1): return [pol(r, a + TAU * i * step / n) for i in range(n)]
def drawn(c, pts, w, b, g, closed=True):
    """선을 g만큼만 그음"""
    P = pts + ([pts[0]] if closed else []); L = [math.dist(a, q) for a, q in zip(P, P[1:])]; left = sum(L) * clamp(g); o = [P[0]]
    for (a, q), l in zip(zip(P, P[1:]), L):
        if left <= 0: break
        k = min(1, left / max(l, 1e-6)); o.append((a[0] + (q[0] - a[0]) * k, a[1] + (q[1] - a[1]) * k)); left -= l
    if len(o) > 1: c.line(o, w, b)
def phase(c, x, y, r, k, b, left=False):
    """달 모양: k 0 보름 ~ 1 그믐. left면 왼쪽이 밝음"""
    if k > .98: return
    m = -1 if left else 1; P = [(x + m * r * math.cos(v), y + r * math.sin(v)) for v in np.linspace(-math.pi / 2, math.pi / 2, 11)] + [(x + m * r * (2 * k - 1) * math.cos(v), y + r * math.sin(v)) for v in np.linspace(math.pi / 2, -math.pi / 2, 11)]; c.poly(P, b)
def motif(c, s, r, g, b, t):
    if s == 'arcane':
        drawn(c, ngon(3, r), .9, b * .8, g); drawn(c, ngon(3, r, math.pi / 2), .9, b * .8, g); c.ring(r * .5, .8, b * .55 * g)
        for x, y in ngon(6, r): c.disc(x, y, 1.5 * g, b)
        c.spark(0, 0, r * .42 * g, b * .95)
    elif s == 'fire':
        drawn(c, ngon(3, r), .9, b * .75, g); drawn(c, ngon(3, r * .5, math.pi / 2), .8, b * .6, g)
        for i in range(3): a = -math.pi / 2 + i * TAU / 3 + math.pi / 3; x, y = pol(r * .62, a); c.trail([(x + 3 * math.sin(k * .9 + i) * (k / 6), y + 3 - 11 * k / 6 * g) for k in range(7)], 2.4, .5, b, b * .5)
        flame(c, 0, r * .3, r * .62 * g, r * .2, 2 * math.sin(t * 14), b)
    elif s == 'ice':
        for i in range(6):
            a = -math.pi / 2 + i * TAU / 6; e = pol(r * g, a); c.line([(0, 0), e], .9, b * .85)
            for q, l in ((.45, .3), (.7, .22)):
                if g > q:
                    x, y = pol(r * q, a)
                    for d in (-1, 1): c.line([(x, y), (x + r * l * math.cos(a + d * 1.0), y + r * l * math.sin(a + d * 1.0))], .8, b * .75)
            c.spark(*e, 3.2 * g, b, a)
        drawn(c, ngon(6, r * .3), .8, b * .6, g)
    elif s == 'storm':
        drawn(c, ngon(3, r, math.pi / 2), .9, b * .7, g); z = [(3, -r * .72), (-5, -1), (1, -1), (-3, r * .66), (6, -r * .1), (1, -r * .1)]
        if g > .5: c.poly(z, b * (.95 if int(t * 24) % 3 else .7))
        for i in range(3): a = math.pi / 2 + i * TAU / 3 + math.pi / 3; p, q = pol(r * .5, a), pol(r * 1.0, a); c.line(bolt(p, q, int(t * 18) + i, .3, 3), .9, b * .85 * g)
    elif s == 'earth':
        drawn(c, ngon(4, r, -math.pi / 4), 1., b * .8, g); drawn(c, ngon(4, r * .82, -math.pi / 2), .9, b * .65, g); c.line([(-r * .3, 0), (r * .3, 0)], .8, b * .6 * g); c.line([(0, -r * .3), (0, r * .3)], .8, b * .6 * g)
        for x, y in ngon(4, r, -math.pi / 4): c.poly([(x, y - 3 * g), (x + 2.4 * g, y), (x, y + 3 * g), (x - 2.4 * g, y)], b)
        drawn(c, ngon(4, r * .3, -math.pi / 4), .9, b * .9, g)
    elif s == 'steel':
        for i in range(8): a = i * TAU / 8 - math.pi / 2; L = r * (1. if i % 2 == 0 else .66) * g; c.poly([pol(r * .22, a - .32), pol(L, a), pol(r * .22, a + .32)], b * (.62 if i % 2 else .8)); c.line([pol(r * .24, a), pol(L * .92, a)], .6, b)
        c.ring(r * .22, 1., b * .8 * g); c.disc(0, 0, 1.6 * g, b)
    elif s == 'wind':
        for i in range(3):
            P = [pol(r * (.1 + .9 * u), i * TAU / 3 + 3.6 * u - t * 5) for u in np.linspace(0, g, 18)]; c.trail(P, .5, 2.2, b * .5, b * .95)
            P = [pol(r * (.25 + .6 * u), i * TAU / 3 + 1.1 + 2.6 * u - t * 5) for u in np.linspace(0, g, 12)]; c.trail(P, .4, 1.1, b * .35, b * .7)
    elif s == 'star':
        V = ngon(8, r); drawn(c, ngon(8, r, step=3), .7, b * .5, g)
        for i, (x, y) in enumerate(V):
            if i / 8 <= g: c.spark(x, y, 4.2 if i % 2 == 0 else 2.8, b * (1 if (i + int(t * 14)) % 4 else .75), 0, .2)
        c.star(0, 0, r * .3 * g, b, t * 1.2); c.ring(r * .46, .7, b * .45 * g)
    elif s == 'eclipse':                                                  # 이지러지는 달 여덟과 가운데의 월식
        for j in range(8):
            if j / 8 <= g: x, y = pol(r * .8, j * TAU / 8 - math.pi / 2); k = j / 4 if j <= 4 else (8 - j) / 4; phase(c, x, y, r * .17 + 1.2, 1 - k, b * .62, j > 4); c.ring(r * .17 + 1.2, .5, b * .5, cx=x, cy=y)
        c.ring(r * .42 * g, 1.5, b * .95); c.ring(r * .5 * g, .7, b * .5)
        for j in range(12): a = j * TAU / 12 + t * 2; c.line([pol(r * .46 * g, a), pol(r * (.62 if j % 2 else .56) * g, a)], .9, b * .8)
    elif s == 'water':                                                    # 겹겹이 번지는 물결과 물방울 셋
        for j in range(3): q = (t * 1.3 + j / 3) % 1; c.ring(r * .92 * q * g, 1.1 * (1 - q) + .5, b * .8 * math.sin(math.pi * min(1, q + .15)))
        for i in range(3):
            a = -math.pi / 2 + i * TAU / 3; x, y = pol(r * .66, a); c.poly([(x, y - 6.4 * g), (x + 3.4 * g, y + .6), (x + 2.2 * g, y + 3.6 * g), (x - 2.2 * g, y + 3.6 * g), (x - 3.4 * g, y + .6)], b * .95); P = [pol(r * (.98 + .07 * math.sin(v * 9)), a + math.pi / 3 + (v - .5) * 1.5) for v in np.linspace(0, g, 16)]; len(P) > 1 and c.line(P, 1.2, b * .85)
    elif s == 'luna':                                                     # 큰 초승달과 네 갈래 별 셋, 바깥을 도는 달무리
        k = clamp(g * 1.2); m = r * .66; P = [(m * math.cos(v) * k, m * math.sin(v) * k) for v in np.linspace(.75, TAU - .75, 22)] + [(m * .34 * k + m * .78 * math.cos(v) * k, m * .78 * math.sin(v) * k) for v in np.linspace(TAU - 1.05, 1.05, 18)]; c.poly(P, b * .82); c.line(P[:22], .8, b); c.ring(r * .86, .6, b * .5 * g)
        for i in range(3): a = -.62 + .62 * i; c.spark(*pol(r * (.62 if i != 1 else .4), a), (4.4 if i == 1 else 3.) * g, b, 0, .2)
    elif s == 'sol':                                                      # 해: 둥근 해와 길고 짧은 햇살 열둘
        c.disc(0, 0, r * .30 * g, b * .95); c.ring(r * .40, .8, b * .7 * g)
        for j in range(12): a = j * TAU / 12 + t * .8; L = r * (.98 if j % 2 == 0 else .70) * g; c.poly([pol(r * .46, a - .15), pol(L, a), pol(r * .46, a + .15)], b * (.8 if j % 2 == 0 else .6)) if L > r * .47 else None
    elif s == 'battle':                                                   # 마름모 안에서 엇갈린 두 칼
        drawn(c, ngon(4, r), .9, b * .7, g); drawn(c, ngon(4, r * .72, -math.pi / 4), .7, b * .45, g)
        for sg in (1, -1):
            a = -math.pi / 2 + sg * .72; T = lambda u, v: (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)); L = r * .74 * g; c.poly([T(L, 0), T(L * .8, 1.9), T(-r * .34, 1.9), T(-r * .34, -1.9), T(L * .8, -1.9)], b * .85); c.line([T(-r * .36, -4.4), T(-r * .36, 4.4)], 1.1, b); c.line([T(-r * .36, 0), T(-r * .6, 0)], 1.1, b * .8)
    elif s == 'grand':                                                    # 열한 꼭짓점의 별과 다섯 갈래 별, 테두리를 도는 구슬
        drawn(c, ngon(5, r * .84, t * 2, 2), .9, b * .85, g); c.ring(r * .84, .6, b * .45 * g); c.ring(r * .34, .8, b * .6 * g); c.spark(0, 0, r * .46 * g, b, -t * 2, .13); [c.disc(*pol(r, j * TAU / 11 - math.pi / 2), 1.7 * clamp(g * 11 - j), b) for j in range(11)]
DIR = dict(grand=1.3, luna=.5, sol=.9, battle=-1., arcane=1, fire=1, ice=.5, storm=-1.6, earth=.35, steel=.8, wind=-2., star=.6, eclipse=-.8, water=1.2); NUM = dict(grand=22, luna=12, sol=12, battle=16, arcane=16, fire=15, ice=18, storm=14, earth=16, steel=16, wind=12, star=16, eclipse=12, water=14)
def circle(c, s, R, t, b=1., still=False, seed=0):
    """t 0~1: 그어짐 .38 → 머묾 → .62부터 흩어짐. still이면 흩어지지 않음(자리에 남는 마법)"""
    g = 1 if still else ease(t / .38, 1.6); f = 1 if still else 1 - clamp((t - .62) / .38); B = b * f ** .65; R = R * (1 + .07 * (1 - f)); w = DIR[s] * t * 1.1; band = 9. if R > 30 else 6.5; n = (NUM[s] - 4 if R < 60 else NUM[s] + 6) if R > 30 else 8; r1 = R - band
    c.glow(0, 0, R * .8, .2 * B * g, .5)
    c.ring(R, 1.1, B * .9, w, w + TAU * g); (R > 60) and c.ring(R - 3.4, .5, B * .42, -w, -w + TAU * g); c.ring(r1, .8, B * .7, -w, -w + TAU * g)
    for i in range(n):
        if i / n <= g: a = w * .8 + i * TAU / n; new = clamp(1 - (g - i / n) * 4) if g < 1 else 0; glyph(c, i * 3 + seed + len(s), *pol(R - band * .56, a), 2.6 if R < 60 else 3., a + math.pi / 2, B * (.72 + .28 * new), .7)
    x, y, r, sx, sy = c.T; c.T = (x, y, r + (-w * .7 if s not in ('fire', 'storm', 'eclipse', 'luna', 'battle') else 0), sx, sy); motif(c, s, r1 - 1.5, g if still else clamp(g * 1.25 - .2), B, t); c.T = (x, y, r, sx, sy)
    if not still and t > .55: burst(c, (t - .55) / .45, 14, R * .8, R * 1.18, 2., .7, .9 * b, 3, .4, kind='disc')
def standing(c, s, R, t):
    """손 앞에 선 납작한 마법진: 두 고리와 눈금만 (영혼의 마법궁의 마법진처럼)"""
    g = ease(t / .4, 1.8); f = 1 - clamp((t - .5) / .5); R = R * (.55 + .45 * g) * (1 + .1 * (1 - f)); B = f ** .7
    c.ring(R, 1.5, B * .92); c.ring(R * .62, 1.1, B * .7); w = DIR[s] * t * 2.4; n = 8 if s != 'eclipse' else 12
    for i in range(n): a = w + i * TAU / n; c.line([pol(R * .74, a), pol(R * .88, a)], 1.3, B * (.95 if i % 2 == 0 else .7))
    c.disc(0, 0, R * .3 * f, B)
