# 5성 전설 소환수 8명 (12-21 밤 2판): 원작 녹픽던 영웅 도트(12x15, 갑옷 단계 줄)를 바탕으로 다시 칠하고 장비를 덧그림
#  - 바탕: sprites/<영웅>.png 의 한 줄(갑옷 단계)을 16장 그대로 (0-1 대기, 2-7 걷기, 8-12 쓰러짐, 13-15 공격 — 원작 HeroSprite와 같은 차례)
#  - 빛깔: 머리·옷·갑옷 묶음마다 밝기 차례를 지킨 채 새 빛깔 사다리로 옮김 (살·눈은 그대로, 듀얼리스트 바탕은 흰 살로)
#  - 장비: 손 위치(앞쪽 살빛 칸)·머리 위치(머리 빛깔 칸)를 장마다 찾아 검·대검·지팡이·활·방패·단검, 모자·후광·왕관·깃털·망토를 덧그림
#  - 칸 20x20 (영웅은 아래 가운데 4,4), 결과 sprites/summons/legend_<이름>.png = 16장. SummonSprite.Legend 와 차례를 맞출 것
import math, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import px3

SP = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
OUT = os.path.join(SP, 'summons')
W = H = 20
OX, OY = 4, 4
INK = (30, 22, 34)

SKIN = ['855938', 'be7f59', 'b89778', 'dcb497', 'ffba8f', 'ffdabf']
DUEL_SKIN = ['2c1b13', '351c15', '4e2e23', '5f3a34', '6c4540', '734e4d']

def hx(h): return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def group_map(srcs, base, shine=False, lo=0.0, hi=1.0):
    """srcs 빛깔들을 밝기 차례대로 base 빛깔 사다리(6단)의 lo~hi 구간에 옮김"""
    cols = sorted({hx(s) for s in srcs}, key=lum)
    rp = px3.ramp(base, shine)
    out = {}
    n = len(cols)
    for i, c in enumerate(cols):
        t = lo + (hi - lo) * (i / (n - 1) if n > 1 else 0.6)
        f = t * 5
        k = int(f); r = f - k
        a = rp[min(5, k)]; b = rp[min(5, k + 1)]
        out[c] = mix(a, b, r)
    return out

def direct_map(srcs, dsts):
    a = sorted({hx(s) for s in srcs}, key=lum)
    b = [hx(d) for d in dsts]
    return {c: b[min(len(b) - 1, round(i * (len(b) - 1) / max(1, len(a) - 1)))] for i, c in enumerate(a)}

LEGENDS = {
 'astrea': dict(hero='duelist', tier=6, hair=['271a23', '1f131a', '190e14', '0f070b'], maps=[
    direct_map(DUEL_SKIN, SKIN),
    group_map(['271a23', '1f131a', '190e14', '0f070b'], (246, 206, 96), True, 0.25, 1.0),
    group_map(['8137a6', '753297', '6d2e8d', '632a80', '592574', '360a59', '3d0c66', '450d73'], (60, 98, 200), False, 0.1, 0.85),
    group_map(['424866', '89abb9', 'e8ffff', '2a2840', '546781', '1c2a41'], (196, 208, 232), True, 0.15, 1.0),
    group_map(['573015', '856442', '705437', '5c442d', '3e220f', '2a160a', '8c6845'], (236, 236, 246), False, 0.1, 0.9)],
    weapon='sword', head=None, cape=(52, 86, 186)),
 'lunaris': dict(hero='mage', tier=6, hair=['f3f3f4', 'a6abad', 'ced1d2', 'e8e8e9', '6d7477', 'a7acae'], maps=[
    group_map(['f3f3f4', 'a6abad', 'ced1d2', 'e8e8e9', '6d7477', 'a7acae'], (206, 190, 240), True, 0.2, 1.0),
    group_map(['6e2113', 'c32405', '2f0401', '8f230d', '500501', '950500', '772300', '170402'], (104, 70, 170), False, 0.0, 0.8),
    group_map(['ae5e06', 'a35c00', 'cc9900', 'a68011', '6c4001'], (246, 212, 110), True, 0.2, 1.0),
    {hx('3333ff'): (190, 120, 250)}],
    weapon='staff_star', head='witch_hat'),
 'elysia': dict(hero='cleric', tier=6, hair=['753b0f', '8a580f', '582a0f', '774b0f', '63400f', '411e0f'], maps=[
    group_map(['753b0f', '8a580f', '582a0f', '774b0f', '63400f', '411e0f'], (250, 224, 140), True, 0.2, 1.0),
    group_map(['d3ffff', '424866', 'e8ffff', '2a2840', 'adc2cd', '89abb9', 'cde3e8', '546781', '4a7386', '1c2a41', '8fa7b4'], (214, 218, 232), True, 0.15, 1.0),
    {hx('ff4100'): (240, 196, 80)},
    group_map(['070610', '111429'], (214, 200, 176), False, 0.15, 0.4)],
    weapon='staff_cross', head='halo'),
 'garon': dict(hero='warrior', tier=6, hair=['be390c', 'dc7937', '97310d', '752b0e', 'ad693c', 'c4703a'], maps=[
    group_map(['be390c', 'dc7937', '97310d', '752b0e', 'ad693c', 'c4703a'], (116, 72, 46), False, 0.1, 0.9),
    group_map(['89abb9', '2a2840', '424866', 'e8ffff', 'd3ffff', '4a7386', '546781', '1c2a41', '070610', '111429'], (140, 146, 166), True, 0.0, 1.0),
    group_map(['ffd161', 'ffe79d', 'ffa640', 'ffce80', 'ff9934', 'ff5c0b'], (192, 50, 44), False, 0.25, 0.95)],
    weapon='greatsword', head=None, cape=(176, 40, 38)),
 'silphina': dict(hero='huntress', tier=6, hair=['f4ff80', 'c8ba23', 'e2da5f', '1388a1', '014966', '1288a1', '106f93', '013055', '0e577d', '011e3d'], maps=[
    group_map(['f4ff80', 'c8ba23', 'e2da5f'], (70, 204, 190), True, 0.35, 1.0),
    group_map(['1388a1', '014966', '1288a1', '106f93', '013055', '0e577d', '011e3d'], (56, 128, 82), False, 0.0, 0.8),
    group_map(['2d7e50', '82ca9c', '6bb38f', '584478'], (232, 242, 232), False, 0.2, 0.9)],
    weapon='bow', head=None),
 'barkan': dict(hero='warrior', tier=5, hair=['be390c', 'dc7937', '97310d', '752b0e', 'ad693c', 'c4703a'], maps=[
    group_map(['be390c', 'dc7937', '97310d', '752b0e', 'ad693c', 'c4703a'], (164, 172, 192), True, 0.1, 1.0),
    group_map(['d2e0d6', '95a7a2', 'adc5b4', '778a88', '596d6d', '576d67', '1f2f2f', '384b49'], (84, 114, 186), True, 0.0, 1.0),
    group_map(['b483ce', 'd6b7e5', '9274af', 'c1acd3', '9684af', '584478'], (236, 194, 84), True, 0.2, 1.0)],
    weapon='shield', head='plume'),
 'kael': dict(hero='rogue', tier=6, hair=['ab5e10', '85490c', 'd19b3f', 'b88837', '623709'], maps=[
    group_map(['ab5e10', '85490c', 'd19b3f', 'b88837', '623709'], (56, 44, 78), False, 0.05, 0.75),
    group_map(['99085c', 'b30068', '340014', '730b48', '7e002a'], (122, 72, 190), False, 0.0, 0.9),
    group_map(['555555', '7c7c7c', '3c3c3c', '686868', 'd6d6d6', '2a2a2a', '1c1c1c'], (66, 58, 92), False, 0.0, 0.95)],
    weapon='daggers', head=None, eyes=(200, 90, 255)),
 'freya': dict(hero='cleric', tier=6, hair=['753b0f', '8a580f', '582a0f', '774b0f', '63400f', '411e0f'], maps=[
    group_map(['753b0f', '8a580f', '582a0f', '774b0f', '63400f', '411e0f'], (222, 238, 252), True, 0.2, 1.0),
    group_map(['d3ffff', '424866', 'e8ffff', '2a2840', 'adc2cd', '89abb9', 'cde3e8', '546781', '4a7386', '1c2a41', '8fa7b4'], (84, 140, 214), True, 0.05, 0.95),
    group_map(['fbf2e7', 'c9c1b9', 'a59f98', 'f7e6d1', '9e9286', '6b635b'], (200, 228, 248), False, 0.2, 1.0),
    {hx('ff4100'): (120, 226, 255), hx('ffc61c'): (232, 244, 255)},
    group_map(['4d2a13', '735538'], (96, 140, 196), False, 0.2, 0.6),
    group_map(['070610', '111429'], (70, 100, 160), False, 0.1, 0.4)],
    weapon='staff_ice', head='ice_crown'),
}

# ───── 장비 그리기 도우미
def put(c, x, y, col, prio=True):
    if 0 <= x < W and 0 <= y < H and (prio or (x, y) not in c):
        c[(x, y)] = col

def line(c, x0, y0, x1, y1, col, prio=True):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    pts = []
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
        put(c, x, y, col, prio); pts.append((x, y))
    return pts

def ray(c, x, y, ang, length, col, prio=True):
    a = math.radians(ang)
    return line(c, x, y, round(x + math.cos(a) * length), round(y + math.sin(a) * length), col, prio)

def frame_info(fr, hero_hair, skin):
    """한 장에서 손(앞쪽 살빛)과 머리(머리 빛깔) 위치"""
    px = fr.load()
    hand = None; head = []
    for y in range(15):
        for x in range(12):
            p = px[x, y]
            if not p[3]: continue
            h = '%02x%02x%02x' % p[:3]
            if h in hero_hair: head.append((x, y))
            if h in skin and 6 <= y <= 12:
                if hand is None or x > hand[0] or (x == hand[0] and y > hand[1]): hand = (x, y)
    if hand is None: hand = (9, 9)
    if head:
        xs = [p[0] for p in head]; ys = [p[1] for p in head]
        hb = (min(xs), min(ys), max(xs), max(ys))
    else:
        hb = (3, 0, 9, 4)
    return (hand[0] + OX, hand[1] + OY), (hb[0] + OX, hb[1] + OY, hb[2] + OX, hb[3] + OY)

POSE = {13: 'up', 14: 'strike', 15: 'follow'}

def weapon(c, kind, hand, f):
    hxp, hyp = hand
    pose = POSE.get(f, 'rest')
    if kind == 'sword':
        ang = {'rest': -78, 'up': -120, 'strike': -8, 'follow': 28}[pose]
        BL, ED, GU, HI = (196, 214, 240), (250, 252, 255), (236, 194, 84), (110, 72, 44)
        ray(c, hxp, hyp, ang + 180, 1, HI)
        put(c, hxp, hyp, GU)
        a = math.radians(ang); px_, py_ = -math.sin(a), math.cos(a)
        put(c, round(hxp + px_), round(hyp + py_), GU); put(c, round(hxp - px_), round(hyp - py_), GU)
        pts = ray(c, round(hxp + math.cos(a)), round(hyp + math.sin(a)), ang, 7, BL)
        for p in pts[1::2]: put(c, p[0], p[1], ED)
    elif kind == 'greatsword':
        ang = {'rest': -122, 'up': -100, 'strike': -10, 'follow': 26}[pose]
        BL, ED, GU, HI = (176, 184, 204), (232, 238, 248), (150, 110, 60), (90, 58, 38)
        ray(c, hxp, hyp, ang + 180, 2, HI)
        a = math.radians(ang); px_, py_ = -math.sin(a), math.cos(a)
        for s in (-1, 0, 1): put(c, round(hxp + px_ * s), round(hyp + py_ * s), GU)
        sx, sy = hxp + math.cos(a), hyp + math.sin(a)
        ray(c, round(sx), round(sy), ang, 10, BL)
        ray(c, round(sx + px_), round(sy + py_), ang, 9, ED)
    elif kind.startswith('staff'):
        lean = {'rest': 0, 'up': -14, 'strike': 18, 'follow': 10}[pose]
        WD = {'staff_star': (120, 90, 60), 'staff_cross': (236, 196, 90), 'staff_ice': (190, 220, 246)}[kind]
        a = math.radians(-90 + lean)
        ray(c, hxp, hyp, 90 + lean, 3, WD)
        top = ray(c, hxp, hyp, -90 + lean, 7, WD)[-1]
        tx, ty = top
        if kind == 'staff_star':
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): put(c, tx + dx, ty - 1 + dy, (250, 214, 110))
            put(c, tx, ty - 1, (255, 252, 210))
        elif kind == 'staff_cross':
            for dx, dy in ((0, -1), (0, -2), (-1, -1), (1, -1)): put(c, tx + dx, ty + dy, (246, 210, 100))
            put(c, tx, ty - 1, (255, 246, 200))
        else:
            for dx, dy in ((0, -1), (-1, -2), (1, -2), (0, -3), (0, -2)): put(c, tx + dx, ty + dy, (150, 226, 255))
            put(c, tx, ty - 2, (240, 252, 255))
    elif kind == 'bow':
        WD, ST = (220, 228, 240), (200, 250, 240)
        bx = hxp + (2 if pose == 'strike' else 1)
        for dy in range(-4, 5):
            x = bx + (0 if abs(dy) <= 1 else -1 if abs(dy) <= 3 else -2)
            put(c, x, hyp + dy, WD)
        sx = bx - (3 if pose in ('up', 'strike') else 2)
        line(c, bx - 2, hyp - 4, sx, hyp, ST, False); line(c, sx, hyp, bx - 2, hyp + 4, ST, False)
        if pose in ('up', 'strike'):
            line(c, sx, hyp, bx + 3, hyp, (236, 222, 180))
            put(c, bx + 3, hyp, (200, 250, 240))
    elif kind == 'shield':
        BLU, GOLD, RIM = (72, 104, 182), (240, 200, 90), (170, 180, 200)
        sx = hxp - 1 + (1 if pose == 'strike' else 0)
        for y in range(hyp - 5, hyp + 4):
            for x in range(sx, sx + 4):
                edge = x in (sx, sx + 3) or y in (hyp - 5, hyp + 3)
                put(c, x, y, RIM if edge else BLU)
        for y in range(hyp - 4, hyp + 3): put(c, sx + 2, y, GOLD)
        for x in range(sx + 1, sx + 3): put(c, x, hyp - 2, GOLD)
    elif kind == 'daggers':
        BL, HI = (200, 196, 226), (240, 236, 255)
        ang = {'rest': 40, 'up': -40, 'strike': 0, 'follow': 30}[pose]
        pts = ray(c, hxp, hyp, ang, 3 if pose != 'strike' else 4, BL)
        put(c, pts[-1][0], pts[-1][1], HI)

def headgear(c, kind, hb, f):
    x0, y0, x1, y1 = hb
    if kind == 'witch_hat':
        P, PL, G = (84, 56, 140), (120, 86, 180), (250, 214, 110)
        for x in range(x0 - 1, x1 + 2): put(c, x, y0, P)
        for i, (a, b) in enumerate(((x0, x1), (x0 + 1, x1 - 1), (x0 + 1, x1 - 2), (x0 + 1, x1 - 3), (x0, x0 + 1))):
            for x in range(a, b + 1): put(c, x - (i // 2), y0 - 1 - i, PL if x == a else P)
        put(c, x0 - 3, y0 - 5, P)
        put(c, (x0 + x1) // 2, y0 - 1, G)
    elif kind == 'halo':
        G, GL = (255, 230, 130, 230), (255, 246, 200, 200)
        cx = (x0 + x1) / 2
        for dx in range(-2, 3): put(c, round(cx + dx), y0 - 2, G)
        put(c, round(cx - 3), y0 - 1, G); put(c, round(cx + 3), y0 - 1, G)
        put(c, round(cx), y0 - 2, GL)
    elif kind == 'ice_crown':
        I, IL = (150, 220, 255), (236, 250, 255)
        for x in range(x0 + 1, x1): put(c, x, y0 - 1, I)
        for x in range(x0 + 1, x1, 2): put(c, x, y0 - 2, IL)
    elif kind == 'plume':
        R, RL = (210, 52, 52), (250, 110, 100)
        for i, (dx, dy) in enumerate(((1, -1), (0, -2), (-1, -2), (-2, -1), (-3, 0))):
            put(c, (x0 + x1) // 2 + dx, y0 + dy, RL if i == 1 else R)

def cape(c, col, hb, f, hero_px):
    """망토: 영웅 뒤(왼쪽)로 어깨에서 발 위까지, 걸을 때 펄럭"""
    x0, y0, x1, y1 = hb
    top = y1 + 1
    sway = [0, 0, 1, 2, 1, 0, 1, 2, 0, 0, 0, 0, 0, 1, 2, 1][f]
    dark = mix(col, (0, 0, 0), 0.35); light = mix(col, (255, 255, 255), 0.25)
    for y in range(top, top + 8):
        t = y - top
        w = 1 + t // 3
        xb = x0 + 1 - t // 3 - (sway if t > 3 else 0)
        for x in range(xb - w, xb + 1):
            if (x, y) in hero_px: continue
            put(c, x, y, dark if x == xb - w else light if x == xb and t < 2 else col, False)

def outline(c, keep):
    """장비 칸 둘레에 먹선 (투명한 곳만)"""
    out = {}
    for (x, y), col in c.items():
        if (x, y) in keep: continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n in c or n in keep or not (0 <= n[0] < W and 0 <= n[1] < H): continue
            if len(col) > 3 and col[3] < 255: continue
            out[n] = INK
    return out

def build(name, spec):
    sheet = Image.open(os.path.join(SP, spec['hero'] + '.png')).convert('RGBA')
    cmap = {}
    for m in spec['maps']: cmap.update(m)
    hair = set(spec['hair'])
    frames = []
    skin = set(SKIN) | set(DUEL_SKIN)
    for f in range(16):
        fr = sheet.crop((f * 12, spec['tier'] * 15, f * 12 + 12, spec['tier'] * 15 + 15))
        hand, hb = frame_info(fr, hair, skin)
        # 다시 칠하기
        px = fr.load()
        hero = {}
        for y in range(15):
            for x in range(12):
                p = px[x, y]
                if not p[3]: continue
                col = cmap.get(p[:3], p[:3])
                if spec.get('eyes') and p[:3] == (0, 0, 0) and 8 <= f <= 12: pass
                elif spec.get('eyes') and p[:3] == (0, 0, 0): col = spec['eyes']
                hero[(x + OX, y + OY)] = col + (p[3],)
        back, front = {}, {}
        dying = 8 <= f <= 12
        if not dying:
            if spec.get('cape'): cape(back, spec['cape'], hb, f, hero)
            if spec.get('weapon'): weapon(front, spec['weapon'], hand, f)
            if spec.get('head'): headgear(front, spec['head'], hb, f)
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = im.load()
        ob = outline(back, hero)
        for layer in (ob, back):
            for (x, y), col in layer.items():
                if (x, y) not in hero: p[x, y] = tuple(col[:3]) + ((col[3],) if len(col) > 3 else (255,))
        for (x, y), col in hero.items(): p[x, y] = col
        of = outline(front, set(hero) | set(back))
        for layer in (of, front):
            for (x, y), col in layer.items():
                if layer is of and (x, y) in hero: continue
                p[x, y] = tuple(col[:3]) + ((col[3],) if len(col) > 3 else (255,))
        frames.append(im)
    s = Image.new('RGBA', (W * 16, H), (0, 0, 0, 0))
    for i, im in enumerate(frames): s.alpha_composite(im, (i * W, 0))
    return s

def main(preview=None, write=True):
    sheets = []
    for name, spec in LEGENDS.items():
        sh = build(name, spec)
        if write: sh.save(os.path.join(OUT, 'legend_' + name + '.png'))
        sheets.append(sh)
    if preview:
        k = 5
        pv = Image.new('RGBA', (W * 16 * k + 10, len(sheets) * (H * k + 6) + 6), (70, 66, 80, 255))
        for i, sh in enumerate(sheets):
            pv.alpha_composite(sh.resize((sh.width * k, sh.height * k), Image.NEAREST), (5, 4 + i * (H * k + 6)))
        pv.save(preview)
    return sheets

if __name__ == '__main__':
    args = sys.argv[1:]
    main(next((a for a in args if a.endswith('.png')), None), write='--nowrite' not in args)
