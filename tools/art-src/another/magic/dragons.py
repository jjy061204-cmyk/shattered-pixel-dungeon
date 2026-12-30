# 서부 쌍검술의 오의 '쌍룡 회천' (12-31 새 판, 사용자 요청: 반투명하고 깔끔하게) → effects/sword/wj_ring(청룡)·wg_ring(황룡)·w_fang(무는 순간). 코드는 effects/TwinDragons
#  옆모습의 용 한 마리가 영웅의 둘레를 도는 모습을 통째로 찍음 — 토막을 이어 붙이지 않으므로 비쳐도 겹친 자국이 없음. 원작과 같은 1배 굵기
#  빛깔은 부위마다 한 가지 (등 = 짙게, 배 = 옅게, 뿔·수염 = 밝게), 비침 0.42~0.8, 검은 외곽선 없음
#  장 차례: 나타나는 12장(몸이 자라며 바깥으로) → 도는 반지름 셋(29·33.5·38) x 반 바퀴 20장. 나머지 반 바퀴는 위아래·좌우를 뒤집음 (물결도 반 바퀴마다 되풀이되게 맞춤)
from eng import *
W, Q, RISE, HALF, RADII, TILT = 104, 8, 12, 20, (29., 33.5, 38.), .92          # TwinDragons의 상수와 맞출 것
PAL = dict(j=dict(fill='28b4bc', back='1688a0', belly='8cecdc', rim='c8fff0', mane='e4fffa'), g=dict(fill='f0a428', back='d0701c', belly='ffe088', rim='fff4c0', mane='fff8dc'))
def dragon(P, th, R, grown=1.):
    """th: 머리의 각도, R: 도는 반지름(도트), grown: 몸이 드러난 만큼"""
    LEN = 69 * grown
    def pt(s, u): a = th - s / R; r = R + u + 1.1 * math.sin(s * .13 - 2 * th) * min(1, max(0, s) / 16.); return W / 2 + r * math.cos(a), W / 2 + r * math.sin(a) * TILT      # s: 머리(0)에서 꼬리 쪽으로, u: 바깥쪽
    def m(polys):
        o = np.zeros((W * Q, W * Q), np.uint8); [cv2.fillPoly(o, [np.round(np.array([pt(*q) for q in p]) * Q * 16).astype(np.int32)], 255, cv2.LINE_8, 4) for p in polys]; return o.reshape(W, Q, W, Q).mean((1, 3)) / 255
    wd = lambda s: 3.6 * min(1, .8 + .2 * s / 14) * (1 - max(0, (s - 30) / (LEN - 30 if LEN > 31 else 1))) ** .75 + .35 if s < LEN else 0
    S = np.linspace(0, LEN, 70); band = lambda a, b: [[(s, wd(s) * a) for s in S] + [(s, wd(s) * b) for s in S[::-1]]]; H = lambda pts: [(-x, u) for x, u in pts]
    skull = H([(-3, 3.2), (1, 4.6), (4, 5.), (6.5, 3.9), (9, 3.), (12, 3.4), (14.4, 2.6), (15, 1.2), (13.6, .4), (7, -.4), (4, -2), (-3, -3.2)]); jaw = H([(1, -2.6), (5, -1.6), (9, -2.4), (12.4, -2.3), (12, -3.6), (8, -4.2), (3, -4.4), (-1, -3.4)])
    brow = H([(1, 4.4), (4, 4.8), (6.5, 3.7), (9, 2.8), (12, 3.2), (12, 2.), (7, 2.2), (2, 2.8)]); whisker = H([(13.4, 2.6), (15.5, 5.2), (12.5, 8.4), (7, 10.2), (12.2, 7.6), (14.2, 5.2), (12.6, 3.)])
    horn = [H([(3.4, 4.2), (-1, 6.6), (-6, 8.), (-12, 8.2), (-6, 6.6), (-1, 4.8), (1, 3.8)]), H([(-3, 7.2), (-6.5, 10.4), (-4.4, 7.)])]
    mane = [H([(1, 1.5), (-5, 5.2), (-11, 5.4), (-6, 2.6)]), H([(0, -.5), (-6, -.6), (-13, 1.4), (-6, 2.4)]), H([(1, -2.5), (-4, -5.4), (-10, -6.4), (-5, -2.4)])]
    fins = [[(s, wd(s) * .7), (s + 1.6, wd(s) + .9), (s + 5.4, wd(s) + 2.7 * wd(s) / 3.4), (s + 4.4, wd(s) * .7)] for s in np.arange(10, LEN - 14, 8.)]
    tail = [[(LEN - 7, .6), (LEN - 1, 3.6), (LEN + 7, 4.6), (LEN + 3, 1.6), (LEN + 10, .4), (LEN + 3, -1.2), (LEN + 6, -3.6), (LEN - 2, -2.6), (LEN - 7, -.6)]]
    def leg(s, w): return [[(s - 2, -w * .5), (s + 2, -w * .5), (s + 2.6, -w - 2.4), (s - 1.2, -w - 4.6), (s - 4.6, -w - 4.4), (s - 4.2, -w - 3.4), (s - 1.6, -w - 3.2), (s - .4, -w - 2.2)], [(s - 1, -w - 4), (s - 3, -w - 6.4), (s + .6, -w - 4.4)]]
    o = np.zeros((W, W, 4), np.float32)
    def put(polys, col, al, cut=.5):
        if polys: o[m(polys) >= cut] = hx(col) + (al * 255,)
    put((leg(20, wd(20)) if LEN > 34 else []) + (leg(42, wd(42)) if LEN > 56 else []), P['fill'], .42); put(fins, P['back'], .42, .42); put(tail, P['mane'], .42)
    put(band(1, -1), P['fill'], .44); put(band(1, .38), P['back'], .46); put(band(-.35, -1), P['belly'], .50); put(mane, P['mane'], .46, .45); put(horn, P['rim'], .80, .42)
    put([skull, jaw], P['fill'], .58); put([brow], P['belly'], .70); put([jaw], P['belly'], .62); put([whisker], P['rim'], .75, .3); e = pt(-5.2, 2.6); o[int(e[1]), int(e[0])] = 255
    return np.round(o).astype(np.uint8)
def install(fx):
    step = math.pi / HALF
    for q, P in PAL.items():
        def ring(c, t, i, P=P):
            if i < RISE: k = ease((i + 1) / RISE, 1.6); return dragon(P, i * step, 9 + 20 * k, .12 + .88 * k)
            i -= RISE; return dragon(P, i % HALF * step, RADII[i // HALF])
        fx('w%s_ring' % q, W * 2, W * 2, RISE + HALF * len(RADII), .025, 'sea', .25, ss=1)(ring)
    # 무는 순간: 두 용이 적을 휘감아 스치는 가는 초승달 둘 (청룡 위, 황룡 아래)
    @fx('w_fang', 92, 92, 11, .03, 'sea', .3)
    def _(c, t, i):
        g = ease(t / .45, 1.8); q = clamp((t - .4) / .6); f = (1 - q) ** .6; o = None
        for k, lad in ((0, 'sea'), (1, 'gold')): e = like(c); a = k * math.pi - 2.6; e.moon(30 - 7 * g, 6.2 * f, a + 2.3 * q ** 1.4, a + 2.9 * g, .8 * f); x = e.out(lad, 1.4); o = x if o is None else over(o, x)
        return o
