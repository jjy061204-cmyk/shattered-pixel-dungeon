# 5성 전설 소환수 8명 (12-22 3판): 원작 녹픽던 영웅 도트는 '틀'(자세·몸 윤곽·동작)로만 쓰고 모두 새로 칠함
#  - 영웅 한 장의 칸을 부위(머리카락·살·눈·윗옷·아랫옷·신발)로 나눈 뒤, 전설마다 새 재질로 px3 엔진이 칠함 (원작 빛깔은 남지 않음)
#  - 머리 모양·옷·장신구·무기를 장마다 머리·손 위치에 맞춰 새로 그려 넣어 원작 영웅과 겹쳐 보이는 데가 없게
#    (아스트레아 긴 금발 포니테일·은갑·푸른 망토 / 루나리스 허리까지 오는 라벤더 머리·큰 마녀 모자·별 로브 / 엘리시아 무릎까지 금발·후광·금테 흰 로브
#     가론 짧은 머리·붉은 머리띠·얼굴 흉터·어깨 갑옷·대검 / 실피나 높은 포니테일·깃털·초록 망토·화살통·활 / 바르칸 투구·면갑·붉은 깃털·탑 방패
#     카엘 두건·복면·빛나는 눈·나부끼는 목도리·쌍단검 / 프레야 땋은 흰 머리·얼음 왕관·바닥까지 오는 드레스·얼음 지팡이)
#  - 쓰러짐은 원작 해골 대신 몸이 흐려지며 가라앉음
#  - 칸 20x20, 16장 (0-1 대기, 2-7 걷기, 8-12 쓰러짐, 13-15 공격 — SummonSprite.Legend)
import math, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import px3

SP = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
OUT = os.path.join(SP, 'summons')
W = H = 20
OX, OY = 4, 3

SKIN = {'855938', 'be7f59', 'b89778', 'dcb497', 'ffba8f', 'ffdabf', '2c1b13', '351c15', '4e2e23', '5f3a34', '6c4540', '734e4d'}
HAIR = {
 'warrior': {'be390c', 'dc7937', '97310d', '752b0e', 'ad693c', 'c4703a'},
 'mage': {'f3f3f4', 'a6abad', 'ced1d2', 'e8e8e9', '6d7477', 'a7acae'},
 'rogue': {'ab5e10', '85490c', 'd19b3f', 'b88837', '623709'},
 'huntress': {'f4ff80', 'c8ba23', 'e2da5f', '1388a1', '014966', '1288a1', '106f93'},
 'duelist': {'271a23', '1f131a', '190e14', '0f070b'},
 'cleric': {'753b0f', '8a580f', '582a0f', '774b0f', '63400f', '411e0f'},
}

LEGENDS = {
 'astrea': dict(hero='duelist', tier=6, eye=(70, 120, 220),
    mat={'H': ((250, 224, 136), 'shine light'), 'F': ((250, 214, 186), 'face'), 'T': ((200, 212, 234), 'shine metal'),
         'L': ((238, 238, 248), 'cloth'), 'B': ((120, 132, 170), 'metal'), 'C': ((56, 92, 196), 'cloth'), 'R': ((60, 110, 220),),
         'Y': ((236, 194, 84), 'shine')},
    hair='ponytail', cape='C', belt='R', weapon='sword'),
 'lunaris': dict(hero='mage', tier=6, eye=(186, 120, 250),
    mat={'H': ((210, 196, 244), 'shine light'), 'F': ((246, 222, 210), 'face'), 'T': ((96, 64, 160), 'cloth'), 'L': ((78, 50, 136), 'cloth'),
         'B': ((60, 44, 90),), 'M': ((70, 46, 128), 'cloth'), 'm': ((112, 80, 180),), 'Y': ((246, 212, 110), 'shine')},
    hair='long', hat='witch', robe=True, belt='Y', weapon='staff_star', sparkle=True),
 'elysia': dict(hero='cleric', tier=6, eye=(90, 160, 230),
    mat={'H': ((252, 236, 176), 'shine light'), 'F': ((252, 224, 206), 'face'), 'T': ((246, 244, 238), 'cloth'), 'L': ((236, 234, 226), 'cloth'),
         'B': ((222, 196, 120), 'shine'), 'Y': ((236, 194, 84), 'shine')},
    hair='very_long', halo=True, robe=True, belt='Y', hem='Y', weapon='staff_cross'),
 'garon': dict(hero='warrior', tier=6, eye=(220, 150, 60),
    mat={'H': ((104, 66, 44),), 'F': ((214, 162, 122), 'face'), 'T': ((140, 148, 168), 'shine metal'), 'L': ((96, 76, 66), 'cloth'),
         'B': ((78, 62, 52),), 'C': ((176, 40, 38), 'cloth'), 'R': ((196, 48, 44),), 'P': ((168, 176, 196), 'shine metal'),
         'Y': ((176, 130, 70),)},
    hair='short', band='R', scar=True, cape='C', pauldron='P', belt='Y', weapon='greatsword'),
 'silphina': dict(hero='huntress', tier=6, eye=(40, 170, 140),
    mat={'H': ((70, 204, 190), 'shine light'), 'F': ((250, 218, 192), 'face'), 'T': ((232, 242, 232), 'cloth'), 'L': ((90, 150, 96), 'cloth'),
         'B': ((110, 86, 60),), 'C': ((56, 120, 80), 'cloth'), 'Q': ((140, 98, 60),), 'Y': ((200, 220, 120),)},
    hair='high_tail', feather=True, cape='C', quiver=True, belt='Q', weapon='bow'),
 'barkan': dict(hero='warrior', tier=5, eye=(130, 210, 255),
    mat={'H': ((168, 176, 196), 'shine metal'), 'F': ((214, 168, 136), 'face'), 'T': ((84, 112, 182), 'shine metal'),
         'L': ((70, 92, 150), 'metal'), 'B': ((64, 70, 96), 'metal'), 'Y': ((236, 194, 84), 'shine'), 'R': ((210, 52, 52),),
         'U': ((70, 100, 176), 'shine'), 'u': ((176, 186, 206), 'shine')},
    hair='helm', plume='R', belt='Y', weapon='shield'),
 'kael': dict(hero='rogue', tier=6, eye=(210, 100, 255),
    mat={'H': ((58, 48, 84), 'cloth'), 'F': ((206, 172, 150), 'face'), 'T': ((70, 60, 98), 'cloth'), 'L': ((52, 46, 72), 'cloth'),
         'B': ((40, 34, 52),), 'M': ((44, 38, 64),), 'S': ((128, 76, 196), 'cloth'), 'Y': ((150, 140, 180),)},
    hair='hood', mask=True, scarf='S', belt='Y', weapon='daggers', glow_eyes=True),
 'freya': dict(hero='cleric', tier=6, eye=(70, 150, 240),
    mat={'H': ((228, 240, 252), 'shine light'), 'F': ((250, 234, 234), 'face'), 'T': ((150, 200, 244), 'cloth'), 'L': ((196, 226, 248), 'cloth'),
         'B': ((120, 170, 220),), 'Y': ((200, 240, 255), 'shine'), 'I': ((150, 226, 255), 'shine')},
    hair='braids', crown='I', robe=True, gown=True, belt='Y', hem='Y', weapon='staff_ice'),
}

FIX_GLOW = {'z': (255, 252, 210), 'Z': (255, 236, 150, 230), 'i': (236, 252, 255), 'j': (170, 236, 255, 230),
            'g': (255, 236, 150, 230), 'G': (255, 252, 230), 'k': (200, 70, 70)}

def hx(p): return '%02x%02x%02x' % p[:3]

CAPE_HEX = {'8137a6', '753297', '6d2e8d', '632a80', '592574', '360a59', '3d0c66', '450d73'}   # 듀얼리스트의 망토

def classify(fr, hero, cape=None):
    """원작 영웅 한 장 → 부위 글자 칸 (캔버스 좌표)"""
    px = fr.load(); out = {}
    hair = HAIR[hero]
    for y in range(15):
        for x in range(12):
            p = px[x, y]
            if not p[3]: continue
            h = hx(p)
            if h == '000000': ch = 'e'
            elif h in hair: ch = 'H'
            elif h in SKIN: ch = 'F'
            elif cape and h in CAPE_HEX: ch = cape
            elif y >= 13: ch = 'B'
            elif y >= 10: ch = 'L'
            else: ch = 'T'
            out[(x + OX, y + OY)] = ch
    return out

def bbox(c, chs):
    pts = [p for p, ch in c.items() if ch in chs]
    if not pts: return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)

def hand_of(c):
    best = None
    for (x, y), ch in c.items():
        if ch == 'F' and OY + 6 <= y <= OY + 12:
            if best is None or x > best[0] or (x == best[0] and y > best[1]): best = (x, y)
    return best or (OX + 9, OY + 9)

def put(c, x, y, ch, over=True):
    if 0 <= x < W and 0 <= y < H and (over or (x, y) not in c): c[(x, y)] = ch

def line(c, x0, y0, x1, y1, ch, over=True):
    n = max(abs(x1 - x0), abs(y1 - y0), 1); pts = []
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
        put(c, x, y, ch, over); pts.append((x, y))
    return pts

def ray(c, x, y, ang, ln, ch, over=True):
    a = math.radians(ang)
    return line(c, x, y, round(x + math.cos(a) * ln), round(y + math.sin(a) * ln), ch, over)

POSE = {13: 'up', 14: 'strike', 15: 'follow'}
SWAY = [0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0]

def hair_style(c, sp, f):
    hb = bbox(c, 'H')
    if hb is None: return
    x0, y0, x1, y1 = hb
    st = sp['hair']; sway = SWAY[f]
    if st == 'ponytail':
        put(c, x0, y0 + 1, 'R')
        for i in range(6): put(c, x0 - 1 - (i // 3) - (sway if i > 2 else 0), y0 + 2 + i, 'H', False)
        put(c, x0 - 1, y0 + 2, 'H', False)
    elif st == 'long':
        for i in range(7):
            for dx in (0, 1): put(c, x0 - dx - (sway if i > 4 else 0), y0 + 2 + i, 'H', False)
    elif st == 'very_long':
        for i in range(9):
            for dx in (0, 1): put(c, x0 - dx - (sway if i > 5 else 0), y0 + 2 + i, 'H', False)
    elif st == 'short':
        for (x, y) in list(c):
            if c[(x, y)] == 'H' and y > y0 + 2 and x < x0 + 2: c[(x, y)] = 'F'
        for x in range(x0 + 1, x1, 2): put(c, x, y0 - 1, 'H', False)
    elif st == 'high_tail':
        put(c, x0 + 1, y0 - 1, 'H', False); put(c, x0, y0 - 1, 'H', False)
        for i in range(5): put(c, x0 - 1 - i // 2 - (sway if i > 2 else 0), y0 + i, 'H', False)
    elif st == 'helm':
        for (x, y) in list(c):
            if c[(x, y)] == 'F' and y <= y0 + 3 and x0 <= x <= x1: c[(x, y)] = 'H'
        for x in range(x0 + 1, x1 + 1):
            if c.get((x, y0 + 3)) in ('H', 'F', 'e'): c[(x, y0 + 3)] = 'K'
        for x in range(x0, x1 + 1): put(c, x, y0 - 1, 'H', False)
    elif st == 'hood':
        for x in range(x0 - 1, x1 + 1): put(c, x, y0 - 1, 'H', False)
        for i in range(4): put(c, x0 - 1, y0 + i, 'H', False)
        put(c, x0 - 2, y0 + 2, 'H', False); put(c, x0 - 2, y0 + 3, 'H', False)
    elif st == 'braids':
        for i in range(7):
            put(c, x0 - 1 - (sway if i > 4 else 0), y0 + 3 + i, 'H' if i % 2 == 0 else 'h', False)
        for i in range(4): put(c, x0 - 2, y0 + 4 + i, 'h' if i % 2 == 0 else 'H', False)

def headgear(c, sp, f):
    hb = bbox(c, 'H')
    if hb is None: return
    x0, y0, x1, y1 = hb
    if sp.get('hat') == 'witch':
        for x in range(x0 - 2, x1 + 2): put(c, x, y0, 'M')
        for x in range(x0 - 1, x1 + 1): put(c, x, y0 - 1, 'm' if x == x0 + 2 else 'M')
        rows = [(x0, x1 - 1), (x0 + 1, x1 - 2), (x0 + 1, x1 - 3), (x0, x0 + 1), (x0 - 1, x0)]
        for i, (a, b) in enumerate(rows):
            for x in range(a, b + 1): put(c, x - i // 2, y0 - 2 - i, 'M')
        put(c, (x0 + x1) // 2, y0 - 1, 'Y')
    if sp.get('halo'):
        cx = (x0 + x1) // 2
        for dx in range(-2, 3): put(c, cx + dx, y0 - 2, 'g')
        put(c, cx - 3, y0 - 1, 'g'); put(c, cx + 3, y0 - 1, 'g'); put(c, cx, y0 - 2, 'G')
    if sp.get('crown'):
        for x in range(x0 + 1, x1): put(c, x, y0 - 1, 'I')
        for x in range(x0 + 1, x1, 2): put(c, x, y0 - 2, 'i')
    if sp.get('plume'):
        cx = (x0 + x1) // 2
        for (dx, dy) in ((0, -2), (-1, -2), (-2, -2), (-3, -1), (-4, 0), (1, -2)): put(c, cx + dx, y0 + dy, 'R')
    if sp.get('band'):
        for x in range(x0, x1 + 1):
            if c.get((x, y0 + 1)) in ('H', 'F'): c[(x, y0 + 1)] = 'R'
        put(c, x0 - 1, y0 + 2, 'R'); put(c, x0 - 2, y0 + 3, 'R')
    if sp.get('feather'):
        put(c, x0 + 2, y0 - 2, 'Y'); put(c, x0 + 3, y0 - 3, 'Y')

def face_marks(c, sp, f):
    eyes = [p for p, ch in c.items() if ch == 'e']
    if sp.get('scar') and eyes:
        ex, ey = max(eyes)
        put(c, ex - 1, ey - 1, 'k'); put(c, ex, ey + 1, 'k')
    if sp.get('mask'):
        fb = bbox(c, 'F')
        if fb and eyes:
            ey = max(e[1] for e in eyes)
            for (x, y) in list(c):
                if c[(x, y)] == 'F' and ey < y <= ey + 2 and y <= fb[1] + 5: c[(x, y)] = 'M'

def outfit(c, sp, f):
    tb = bbox(c, 'T')
    if tb is None: return
    x0, y0, x1, y1 = tb
    if sp.get('belt'):
        for x in range(x0, x1 + 1):
            if c.get((x, y1)) == 'T': c[(x, y1)] = sp['belt']
    if sp.get('pauldron'):
        put(c, x0 - 1, y0, 'P'); put(c, x0, y0 - 1, 'P', False); put(c, x0, y0, 'P'); put(c, x0 + 1, y0, 'P')
    if sp.get('robe'):
        lb = bbox(c, 'LB')
        if lb:
            for y in range(lb[1], lb[3] + 1):
                xs = [x for (x, yy) in c if yy == y and c[(x, yy)] in 'LB']
                if not xs: continue
                for x in range(min(xs), max(xs) + 1): c[(x, y)] = 'L'
                if sp.get('gown') and y >= lb[1] + 2:
                    put(c, min(xs) - 1, y, 'L', False); put(c, max(xs) + 1, y, 'L', False)
            if sp.get('hem'):
                xs = [x for (x, yy) in c if yy == lb[3] and c[(x, yy)] == 'L']
                for x in xs: c[(x, lb[3])] = sp['hem']
    if sp.get('scarf'):
        sway = [0, 1, 1, 2, 1, 1, 2, 1, 0, 0, 0, 0, 0, 1, 2, 1][f]
        for x in range(x0, x1 + 1):
            if c.get((x, y0)) in ('T', 'F'): c[(x, y0)] = 'S'
        for i in range(3): put(c, x0 - 1 - i - sway // 2, y0 + i // 2 + (1 if sway > 1 else 0), 'S', False)
    if sp.get('quiver'):
        for i in range(4): put(c, x0 - 1, y0 - 1 + i, 'Q', False)
        put(c, x0 - 2, y0 - 2, 'Y', False); put(c, x0 - 1, y0 - 2, 'Y', False)

def cape(c, sp, f):
    ch = sp.get('cape')
    if not ch: return
    tb = bbox(c, 'T')
    if tb is None: return
    top = tb[1]
    sway = [0, 0, 1, 2, 1, 0, 1, 2, 0, 0, 0, 0, 0, 1, 2, 1][f]
    for i in range(8):
        w = 1 + (i + 1) // 3
        xb = tb[0] - 1 - (i // 3) - (sway if i > 3 else 0)
        for x in range(xb - w, xb + 2): put(c, x, top + i, ch, False)

def weapon(c, sp, f):
    k = sp.get('weapon'); hxp, hyp = hand_of(c); pose = POSE.get(f, 'rest')
    if k == 'sword':
        ang = {'rest': -78, 'up': -120, 'strike': -8, 'follow': 28}[pose]
        a = math.radians(ang); px_, py_ = -math.sin(a), math.cos(a)
        ray(c, hxp, hyp, ang + 180, 1, 'Q')
        for s_ in (-1, 0, 1): put(c, round(hxp + px_ * s_), round(hyp + py_ * s_), 'Y')
        pts = ray(c, round(hxp + math.cos(a)), round(hyp + math.sin(a)), ang, 7, 'w')
        for p in pts[::2]: put(c, p[0], p[1], 'W')
    elif k == 'greatsword':
        ang = {'rest': -122, 'up': -100, 'strike': -10, 'follow': 26}[pose]
        a = math.radians(ang); px_, py_ = -math.sin(a), math.cos(a)
        ray(c, hxp, hyp, ang + 180, 2, 'q')
        for s_ in (-1, 0, 1): put(c, round(hxp + px_ * s_), round(hyp + py_ * s_), 'Y')
        sx, sy = hxp + math.cos(a), hyp + math.sin(a)
        ray(c, round(sx), round(sy), ang, 10, 'w'); ray(c, round(sx + px_), round(sy + py_), ang, 9, 'W')
    elif k and k.startswith('staff'):
        lean = {'rest': 0, 'up': -14, 'strike': 18, 'follow': 10}[pose]
        wood = {'staff_star': 'q', 'staff_cross': 'Y', 'staff_ice': 'I'}[k]
        ray(c, hxp, hyp, 90 + lean, 3, wood)
        tx, ty = ray(c, hxp, hyp, -90 + lean, 7, wood)[-1]
        if k == 'staff_star':
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): put(c, tx + dx, ty - 1 + dy, 'Z')
            put(c, tx, ty - 1, 'z')
        elif k == 'staff_cross':
            for dx, dy in ((0, -1), (0, -2), (-1, -1), (1, -1)): put(c, tx + dx, ty + dy, 'Y')
            put(c, tx, ty - 1, 'G')
        else:
            for dx, dy in ((0, -1), (-1, -2), (1, -2), (0, -3), (0, -2)): put(c, tx + dx, ty + dy, 'j')
            put(c, tx, ty - 2, 'i')
    elif k == 'bow':
        bx = hxp + (2 if pose == 'strike' else 1)
        for dy in range(-4, 5): put(c, bx + (0 if abs(dy) <= 1 else -1 if abs(dy) <= 3 else -2), hyp + dy, 'q')
        sx = bx - (3 if pose in ('up', 'strike') else 2)
        line(c, bx - 2, hyp - 4, sx, hyp, 'i', False); line(c, sx, hyp, bx - 2, hyp + 4, 'i', False)
        if pose in ('up', 'strike'): line(c, sx, hyp, bx + 3, hyp, 'Y')
    elif k == 'shield':
        sx = hxp - 1 + (1 if pose == 'strike' else 0)
        for y in range(hyp - 5, hyp + 4):
            for x in range(sx, sx + 4):
                edge = x in (sx, sx + 3) or y in (hyp - 5, hyp + 3)
                put(c, x, y, 'u' if edge else 'U')
        for y in range(hyp - 4, hyp + 3): put(c, sx + 2, y, 'Y')
        for x in range(sx + 1, sx + 3): put(c, x, hyp - 2, 'Y')
    elif k == 'daggers':
        ang = {'rest': 40, 'up': -40, 'strike': 0, 'follow': 30}[pose]
        pts = ray(c, hxp, hyp, ang, 3 if pose != 'strike' else 4, 'w')
        put(c, pts[-1][0], pts[-1][1], 'W')
        tb = bbox(c, 'T')
        if tb: ray(c, tb[0], tb[1] + 3, {'rest': 150, 'up': 200, 'strike': 170, 'follow': 160}[pose], 3, 'w', False)

def sparkles(c, sp, f):
    if not sp.get('sparkle'): return
    lb = bbox(c, 'L')
    if lb:
        for (dx, dy) in ((1, 1), (3, 2), (2, 0)):
            x, y = lb[0] + dx + (f % 2), lb[1] + dy
            if c.get((x, y)) == 'L': c[(x, y)] = 'z'

def spec_for(sp):
    mat = dict(sp['mat'])
    mat.setdefault('q', ((110, 74, 46),)); mat.setdefault('Q', ((120, 84, 54),))
    mat.setdefault('w', ((200, 214, 238), 'shine metal')); mat.setdefault('W', ((236, 242, 252), 'shine'))
    mat.setdefault('h', (tuple(int(v * 0.86) for v in mat['H'][0]),) + tuple(mat['H'][1:]))
    fix = dict(FIX_GLOW); fix['e'] = sp['eye']
    m = dict(px3.LIB); m.update(mat)
    fx = dict(px3.FIX); fx.update(fix)
    return dict(mat=m, fix=fx, glow='zZgGijk' + ('e' if sp.get('glow_eyes') else ''), hq=True)

def build(name, sp):
    sheet = Image.open(os.path.join(SP, sp['hero'] + '.png')).convert('RGBA')
    spec = spec_for(sp)
    frames = []
    base0 = None
    for f in range(16):
        src = f if not (8 <= f <= 12) else 0
        fr = sheet.crop((src * 12, sp['tier'] * 15, src * 12 + 12, sp['tier'] * 15 + 15))
        c = classify(fr, sp['hero'], sp.get('cape'))
        face_marks(c, sp, f)
        hair_style(c, sp, f)
        outfit(c, sp, f)
        headgear(c, sp, f)
        sparkles(c, sp, f)
        back = {}
        cape(back, sp, f)
        for p, ch in back.items():
            if p not in c: c[p] = ch
        weapon(c, sp, f)
        if f == 0: base0 = dict(c)
        if 8 <= f <= 12:
            k = [0.85, 0.65, 0.45, 0.28, 0.12][f - 8]
            cc = px3.squash(base0, max(0.12, k), 0.2)
            im = px3.render(cc, spec, W, H, alpha=int(255 * (0.4 + 0.6 * k)))
        else:
            im = px3.render(c, spec, W, H)
        frames.append(im)
    s = Image.new('RGBA', (W * 16, H), (0, 0, 0, 0))
    for i, im in enumerate(frames): s.alpha_composite(im, (i * W, 0))
    return s

# GPT 그림을 다듬은 정밀판(48x48, gpt_legends/build.py)이 있는 전설은 여기서 덮어쓰지 않음
GPT_DONE = ('astrea', 'lunaris', 'elysia', 'garon', 'silphina', 'barkan', 'kael', 'freya')

def main(preview=None, write=True):
    sheets = []
    for name, sp in LEGENDS.items():
        sh = build(name, sp)
        if write and name not in GPT_DONE: sh.save(os.path.join(OUT, 'legend_' + name + '.png'))
        sheets.append(sh)
    if write:
        sys.path.insert(0, os.path.join(HERE, 'gpt_legends'))
        import build as gpt_build
        gpt_build.main()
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
