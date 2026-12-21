# 소환수 손도트 3판 엔진 (12-21): 재질 글자 격자 → 녹픽던식 명암 그림 → 13장 동작 시트
#  격자 글자는 '재질'이고 색은 엔진이 칠함:
#   - 재질마다 6단 빛깔 사다리(어두울수록 푸른·보랏빛, 밝을수록 노란빛으로 색상이 옮겨감)
#   - 덩어리(같은 재질이 이어진 곳)마다 가장자리까지 거리로 높이를 만들고, 그 기울기로 빛(위·약간 앞쪽)을 받음
#   - 다른 재질 아래(턱 밑·옷 아래)는 그늘, 몸 아래쪽은 조금 어둡게
#   - 바깥 외곽선은 닿은 재질의 가장 짙은 빛을 더 어둡게(검정 일색이 아님), 아래·뒤쪽은 더 짙게
#   - 고정색 글자(눈·보석·빛)는 칠하지 않음, 'K'는 안쪽 먹선
#  시트 칸 차례 (SummonSprite와 맞출 것): 0-1 대기, 2-5 걷기, 6-8 공격, 9-12 쓰러짐
import colorsys, math
from PIL import Image

INK = (28, 20, 30)

def _mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

def ramp(base, shine=False, cool=0.62, warm=0.13):
    """6단: 0 가장 짙음 … 3 바탕(base 근처) … 5 반짝임"""
    r, g, b = [v / 255 for v in base[:3]]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    out = []
    for i, (dl, dh, ds) in enumerate(((-0.30, 0.06, 0.06), (-0.20, 0.04, 0.05), (-0.10, 0.02, 0.02),
                                      (0.0, 0.0, 0.0), (0.10, -0.025, -0.02), (0.21 if shine else 0.17, -0.04, -0.08))):
        # 그늘은 cool(푸른 보라) 쪽으로, 빛은 warm(노랑) 쪽으로 색상을 끌어당김
        tgt = cool if dh > 0 else warm
        d = ((tgt - h + 0.5) % 1.0) - 0.5
        hh = (h + max(-abs(dh), min(abs(dh), d)) * (1 if s > 0.08 else 0)) % 1.0
        ll = max(0.03, min(0.97, l * (1 + dl * 1.55) if dl < 0 else l + dl * (1 - l) * 1.6))
        ss = max(0.0, min(1.0, s + ds))
        rr, gg, bb = colorsys.hls_to_rgb(hh, ll, ss)
        out.append((round(rr * 255), round(gg * 255), round(bb * 255)))
    return out

def ramp8(base, shine=False, cool=0.64, warm=0.12):
    """8단 (12-22 2판): 0 가장 짙음 … 4 바탕 … 7 반짝임 — 비슷한 색조를 여럿 써서 명암을 곱게"""
    r, g, b = [v / 255 for v in base[:3]]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    steps = ((-0.36, 0.075, 0.07), (-0.28, 0.06, 0.06), (-0.19, 0.04, 0.04), (-0.095, 0.02, 0.02), (0.0, 0.0, 0.0),
             (0.07, -0.015, -0.01), (0.14, -0.03, -0.04), (0.25 if shine else 0.2, -0.045, -0.09))
    out = []
    for dl, dh, ds in steps:
        tgt = cool if dh > 0 else warm
        d = ((tgt - h + 0.5) % 1.0) - 0.5
        lim = abs(dh) * (0.45 if 0.07 < h < 0.22 else 1.0)   # 노랑·주황은 그늘에서 붉게 타지 않게 조금만
        hh = (h + max(-lim, min(lim, d)) * (1 if s > 0.08 else 0)) % 1.0
        ll = max(0.03, min(0.97, l * (1 + dl * 1.5) if dl < 0 else l + dl * (1 - l) * 1.6))
        # 채도가 높은 빛깔은 그늘에서 채도를 낮춤 (진흙빛·빨강으로 뭉개지지 않게)
        ss = s + ds if (s < 0.6 or dl >= 0) else s + dl * 0.9
        ss = max(0.0, min(1.0, ss))
        rr, gg, bb = colorsys.hls_to_rgb(hh, ll, ss)
        out.append((round(rr * 255), round(gg * 255), round(bb * 255)))
    return out

def _hash(x, y):
    return ((x * 73856093) ^ (y * 19349663) ^ 0x5bd1e995) & 0xffff

def parse(rows, dx=0, dy=0):
    c = {}
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ': continue
            c[(x + dx, y + dy)] = ch
    return c

# ───── 그림 변형 (동작용)
def shift(c, dx, dy, cond=None):
    out = {}
    for (x, y), ch in c.items():
        if cond is None or cond(x, y, ch): out[(x + dx, y + dy)] = ch
        else: out[(x, y)] = ch
    return _clean(out, c, cond, dx, dy)

def _clean(out, c, cond, dx, dy):
    # 옮긴 칸이 안 옮긴 칸을 덮으면 옮긴 쪽이 이김
    if cond is None: return out
    res = {}
    for (x, y), ch in c.items():
        if not cond(x, y, ch): res[(x, y)] = ch
    for (x, y), ch in c.items():
        if cond(x, y, ch): res[(x + dx, y + dy)] = ch
    return res

def lean(c, top, waist, amount):
    out = {}
    for (x, y), ch in sorted(c.items(), key=lambda t: t[0][1], reverse=True):
        if y < waist:
            k = round(amount * (waist - y) / max(1, waist - top))
            out[(x + k, y)] = ch
        else: out[(x, y)] = ch
    return out

def squash(c, k, slide=0.35):
    """바닥에 붙인 채 세로로 k배 (k<1 눌림, k>1 늘어남). 빈 줄이 생기지 않게 거꾸로 뽑음"""
    ys = [y for (_, y) in c]
    if not ys: return c
    bot, top = max(ys), min(ys)
    out = {}
    ntop = bot - round((bot - top) * k)
    for ny in range(ntop, bot + 1):
        sy = bot - round((bot - ny) / k) if k else bot
        sy = max(top, min(bot, sy))
        dx = round((bot - ny) * (1 - k) * slide)
        for (x, y), ch in c.items():
            if y == sy: out[(x + dx, ny)] = ch
    return out

def bob(c, waist):
    """허리 위를 한 칸 올리고 허리 줄을 늘여 틈을 메움 (걸을 때 몸이 오르내림)"""
    out = {}
    for (x, y), ch in c.items():
        if y < waist: out[(x, y - 1)] = ch
        else: out[(x, y)] = ch
    for (x, y), ch in c.items():
        if y == waist - 1 and (x, y) not in out: out[(x, y)] = ch
    return out

def replace(c, a, b):
    return {p: (b if ch in a else ch) for p, ch in c.items()}

def overlay(c, rows, dx=0, dy=0):
    """'#'는 지움, 그 밖의 글자는 덮음"""
    out = dict(c)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '.' or ch == ' ': continue
            if ch == '#': out.pop((x + dx, y + dy), None)
            else: out[(x + dx, y + dy)] = ch
    return out

# ───── 칠하기
LIGHT = (0.30, -0.82, 0.50)   # 위 + 살짝 앞(오른쪽)에서

def _regions(c, mats):
    seen, regs = set(), []
    for p, ch in c.items():
        if p in seen or ch not in mats: continue
        st, reg = [p], []
        seen.add(p)
        while st:
            q = st.pop(); reg.append(q)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (q[0] + d[0], q[1] + d[1])
                if n not in seen and c.get(n) == ch:
                    seen.add(n); st.append(n)
        regs.append(reg)
    return regs

def shade(c, spec):
    """칸마다 (재질, 단계) → 색. 반환 dict (x,y)->rgba"""
    mats = spec['mat']          # 글자 -> (색, 'shine'|'' , 선택: 밝기 치우침)
    fix = spec.get('fix', {})   # 글자 -> 색(rgba 가능)
    hq = spec.get('hq', True)
    ramps = {k: (ramp8 if hq else ramp)(v[0], 'shine' in (v[1] if len(v) > 1 else '')) for k, v in mats.items()}
    for k, v in spec.get('ramps', {}).items(): ramps[k] = v
    ys = [y for (_, y) in c] or [0]
    y0, y1 = min(ys), max(ys)
    col = {}
    fixed_pos = {p for p, ch in c.items() if ch not in mats}
    for reg in _regions(c, mats):
        rs = set(reg)
        rs_ext = rs | fixed_pos
        ch = c[reg[0]]
        info = mats[ch]
        flags = info[1] if len(info) > 1 else ''
        bias = info[2] if len(info) > 2 else 0.0
        # 덩어리 안 거리 (가장자리 1)
        dist = {p: 1 for p in reg if any((p[0] + d[0], p[1] + d[1]) not in rs_ext for d in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        frontier = list(dist); k = 1
        while frontier:
            nxt = []
            for p in frontier:
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (p[0] + d[0], p[1] + d[1])
                    if n in rs and n not in dist:
                        dist[n] = k + 1; nxt.append(n)
            frontier = nxt; k += 1
        for p in reg:
            if p not in dist: dist[p] = 1
        cap = 3.0 if 'flat' not in flags else 1.5
        def H(q):
            if q not in rs_ext: return 0.0
            return math.sqrt(min(dist.get(q, 2), cap) / cap)
        for p in reg:
            x, y = p
            gx = (H((x + 1, y)) - H((x - 1, y))) * 0.5
            gy = (H((x, y + 1)) - H((x, y - 1))) * 0.5
            nx, ny, nz = -gx * 1.6, -gy * 1.6, 0.55
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            b = (nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) / ln
            b -= 0.50   # 평평한 면이 바탕 단계가 되게
            small = len(reg) <= 3
            if small: b = 0.08 if c.get((x, y - 1)) is None else 0.0
            # 몸 전체 위아래 기울기
            if y1 > y0 and not small: b -= 0.14 * ((y - y0) / (y1 - y0) - 0.45)
            # 다른 재질 아래는 그늘 (덮어 쓴 겹)
            above = c.get((x, y - 1))
            if not small and above is not None and above != ch and above in mats and above not in spec.get('noao', ''):
                b -= 0.24
            b += bias
            if not hq:
                t = 3 + b * 4.2
                hi = 5 if 'shine' in flags else 4
                lo = 1 if 'soft' in flags else 0
                if 'face' in flags: lo, t = 2, t + 0.6
                t = int(round(max(lo, min(hi, t))))
                col[p] = ramps[ch][t] + (255,)
                continue
            big = len(reg) >= 10
            hsh = _hash(x, y)
            # 재질 결 (털·비늘·돌·천·잎·쇠)
            if big and not small:
                inner = all((x + d[0], y + d[1]) in rs for d in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if 'fur' in flags and inner:
                    if (x * 3 + y * 5) % 7 in (0, 3): b -= 0.2
                    elif (x + 2 * y) % 5 == 0: b += 0.14
                if 'scale' in flags and inner and (x + 2 * (y % 2)) % 4 == 0: b -= 0.17
                if 'stone' in flags:
                    if hsh % 7 == 0: b -= 0.26
                    elif hsh % 7 == 1: b += 0.18
                if 'cloth' in flags and inner and x % 4 == 1: b -= 0.11
                if 'leaf' in flags:
                    if hsh % 5 == 0: b += 0.17
                    elif hsh % 5 == 1: b -= 0.17
                if 'metal' in flags: b *= 1.3
            # 뒤쪽 테두리 빛 (오른쪽 가장자리, 아주 옅게)
            if big and (x + 1, y) not in c and (x, y - 1) in rs: b += 0.1
            # 윗가장자리 빛 (하늘을 향한 칸)
            if big and (x, y - 1) not in c: b += 0.14
            # 안쪽 경계선: 아래·오른쪽이 다른 재질이면 한 단 짙게 (부위가 또렷하게)
            if not small:
                for d in ((0, 1), (1, 0)):
                    nb = c.get((x + d[0], y + d[1]))
                    if nb is not None and nb != ch and nb in mats:
                        b -= 0.18; break
            tf = 4 + b * 5.2
            hi = 7 if 'shine' in flags else 6
            lo = 2 if 'light' in flags else 1 if 'soft' in flags else 0
            if 'face' in flags: lo, tf = 3, tf + 0.7
            tf = max(lo, min(hi, tf))
            fl = math.floor(tf); fr = tf - fl
            # 단계 경계는 바둑판 무늬로 섞음 (넓은 덩어리만)
            if big and 'face' not in flags and 0.36 < fr < 0.64:
                t = fl + ((x + y) & 1)
            else:
                t = int(round(tf))
            t = int(max(lo, min(hi, t)))
            v = ramps[ch][t]
            # 위는 살짝 따뜻하게, 아래는 살짝 차갑게 (비슷한 색조를 여럿)
            if y1 > y0:
                k = (y - y0) / (y1 - y0)
                if k < 0.35: v = _mix( v, (255, 236, 196), 0.06 * (0.35 - k) / 0.35 )
                elif k > 0.7: v = _mix( v, (52, 56, 112), 0.08 * (k - 0.7) / 0.3 )
            col[p] = v + (255,)
    for p, ch in c.items():
        if p in col: continue
        if ch == 'K': col[p] = INK + (255,)
        elif ch in fix:
            v = fix[ch]; col[p] = tuple(v[:3]) + ((v[3],) if len(v) > 3 else (255,))
    # 반짝임 점 (선택): 'spark' 재질의 가장 밝은 칸 중 왼쪽 위 하나를 반짝임 색으로
    return col, ramps

def render(c, spec, W, H, alpha=255):
    col, ramps = shade(c, spec)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = im.load()
    for (x, y), v in col.items():
        if 0 <= x < W and 0 <= y < H:
            p[x, y] = v[:3] + (min(alpha, v[3]),)
    glow = set(spec.get('glow', '')) | set('xX')
    nool = set(spec.get('nooutline', ''))
    out = im.copy(); q = out.load()
    for y in range(H):
        for x in range(W):
            if p[x, y][3]: continue
            best = None
            for ddx, ddy, w in ((0, -1, 0), (-1, 0, 1), (1, 0, 1), (0, 1, 2)):
                nx, ny = x + ddx, y + ddy
                if not (0 <= nx < W and 0 <= ny < H) or not p[nx, ny][3]: continue
                ch = c.get((nx, ny))
                if ch in glow or ch in nool: continue
                # 외곽선: 닿은 재질의 가장 짙은 빛을 먹색 쪽으로
                base = ramps[ch][0] if ch in ramps else INK
                # 아래쪽(빛 반대)은 더 짙게
                k = 0.62 if ddy == -1 else 0.70
                if ddy == -1:   # 이 칸이 물체 아래에 있음 → 가장 짙게
                    k = 0.78
                cand = _mix(base, INK, k)
                if best is None or sum(cand) < sum(best): best = cand
            if best is not None:
                q[x, y] = best + (alpha,)
    return out

def sheet(frames, W, H):
    s = Image.new('RGBA', (W * len(frames), H), (0, 0, 0, 0))
    for i, f in enumerate(frames): s.alpha_composite(f, (i * W, 0))
    return s

LIB = {
    'I': ((178, 186, 200), 'shine'), 'i': ((178, 186, 200), 'shine'),   # 쇠 (i: 따로 떨어진 쇠붙이)
    'Y': ((236, 190, 70), 'shine'), 'y': ((236, 190, 70), 'shine'),     # 금
    'W': ((156, 110, 66),), 'w': ((156, 110, 66),),                     # 나무
    'L': ((140, 92, 56),), 'l': ((140, 92, 56),),                       # 가죽
    'F': ((250, 208, 176), 'face'), 'f': ((250, 208, 176), 'face'),     # 흰 살 (얼굴은 밝게만)
    'N': ((206, 146, 104), 'face'), 'n': ((206, 146, 104), 'face'),     # 그을린 살
}
FIX = {'K': (28, 20, 30), 'm': (176, 96, 96), 'x': (255, 255, 255), 'X': (255, 250, 214)}

def build(spec):
    """spec: W,H,mat,fix,A,[B|legsB],[C],[C0 젖히기],eye,blink,top,waist,float,ranged,hand,glow"""
    W, H = spec['W'], spec['H']
    m = dict(LIB); m.update(spec['mat']); spec = dict(spec); spec['mat'] = m
    fx = dict(FIX); fx.update(spec.get('fix', {})); spec['fix'] = fx
    A = parse(spec['A'])
    if 'B' in spec: B = parse(spec['B'])
    elif 'legsB' in spec:
        y0, rows = spec['legsB']
        B = {p: ch for p, ch in A.items() if p[1] < y0}
        B.update(parse(rows, 0, y0))
    elif spec.get('float'):
        B = shift(A, 0, -1)
    else:
        B = squash(A, 0.88, 0)
    if 'B2' in spec: B2 = parse(spec['B2'])
    elif 'legsB2' in spec:
        y0, rows = spec['legsB2']
        B2 = {p: ch for p, ch in A.items() if p[1] < y0}
        B2.update(parse(rows, 0, y0))
    else: B2 = B
    eye = spec.get('eye', 'e')
    blink = replace(A, eye, spec.get('blink', 'K'))
    if 'blinkmap' in spec: blink = {p: spec['blinkmap'].get(ch, ch) for p, ch in A.items()}
    if 'blinkrows' in spec: blink = overlay(A, spec['blinkrows'])
    frames = [A, blink]
    if spec.get('float'):
        run = [shift(A, 0, -1), A, shift(A, 0, 1), A]
    else:
        run = [B, bob(A, spec.get('waist', 10)), B2, A]
    frames += run
    top, waist = spec.get('top', 3), spec.get('waist', 10)
    if callable(spec.get('C0')): C0 = spec['C0'](A)
    elif 'C0' in spec: C0 = parse(spec['C0'])
    else: C0 = lean(shift(A, -1, 0), top, waist, -1)
    if callable(spec.get('C')):
        C = spec['C'](A)
    elif 'C' in spec:
        C = parse(spec['C'])
    elif 'Cover' in spec:
        C = overlay(shift(lean(A, top, waist, 1), 1, 0), spec['Cover'])
    elif spec.get('ranged'):
        C = lean(A, top, waist, 1)
        hx, hy = spec.get('hand', (W - 3, waist - 2))
        for (gx, gy, ch) in ((hx, hy, 'G'), (hx + 1, hy, 'g'), (hx - 1, hy, 'g'), (hx, hy - 1, 'g'), (hx, hy + 1, 'g')):
            C[(gx, gy)] = ch
    else:
        C = shift(lean(A, top, waist, 2), 1, 0)
    frames += [C0, C, A]
    s2 = dict(spec)
    f = dict(spec.get('fix', {})); f.setdefault('G', (255, 252, 220)); f.setdefault('g', (255, 216, 130, 200)); s2['fix'] = f
    gl = spec.get('glow', '') + 'Gg'; s2['glow'] = gl
    die = [squash(A, 0.8), squash(A, 0.6), squash(A, 0.42), squash(A, 0.26)]
    # 모든 장을 한꺼번에 옮겨 외곽선이 칸 밖으로 잘리지 않게: 넘치면 칸을 넓힘(가로·세로), 발 밑 줄은 H-2에 맞춤
    xs = [p[0] for fr in frames for p in fr]; ys = [p[1] for fr in frames for p in fr]
    mnx, mxx, mny, mxy = min(xs), max(xs), min(ys), max(ys)
    W = max(W, mxx - mnx + 3); H = max(H, mxy - mny + 3)
    if mnx < 1 or mxx > W - 2:
        dx = (1 - mnx) if mnx < 1 else (W - 2 - mxx)
    else: dx = 0
    dy = (H - 2) - mxy if (mxy > H - 2 or mny < 1) else 0
    if dx or dy:
        frames = [shift(fr, dx, dy) for fr in frames]
        die = [shift(fr, dx, dy) for fr in die]
    if 'post' in spec:
        frames = [spec['post'](fr) for fr in frames]
        die = [spec['post'](fr) for fr in die]
    imgs = [render(fr, s2, W, H) for fr in frames]
    imgs += [render(d, s2, W, H, alpha=a) for d, a in zip(die, (255, 230, 190, 140))]
    for i, im in enumerate(imgs):
        bb = im.getbbox()
        if bb and (bb[0] == 0 and i < 9 or bb[2] >= W + 1):
            pass
    sh = sheet(imgs, W, H)
    sh.info['frame'] = (W, H)
    return sh

def stripes(mat, to, step=3, slope=1, phase=0):
    """mat 칸 중 (x - slope*y) % step == phase 인 칸을 to 로 (깃털·털 결)"""
    def f(c):
        return {(x, y): (to if ch == mat and (x - slope * y) % step == phase else ch) for (x, y), ch in c.items()}
    return f
