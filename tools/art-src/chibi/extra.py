# 영웅별 고유 대기 동작·공격 동작(소품 포함)과 공격 이펙트 그림
import sys, math
sys.path.insert(0, '/home/claude/work/hd')
import numpy as np, cv2
from PIL import Image
import anim64, make64
from anim64 import warp, keypoints, V, UPPER, F, FEET

OUT = (22, 14, 26)

def fwd(p, rot=0.0, shift=(0, 0), sq=1.0):
    """변형 전 좌표 → 프레임 좌표 (warp의 몸 전체 변형과 같은 순서)"""
    x, y = p[0] - FEET[0], (p[1] - FEET[1]) * sq
    a = math.radians(rot)
    return (x*math.cos(a) - y*math.sin(a) + FEET[0] + shift[0], x*math.sin(a) + y*math.cos(a) + FEET[1] + shift[1])

def draw(fr, pts, outline=True):
    """pts: {(x,y): rgb}. 투명한 곳에만 외곽선을 둘러 몸 그림은 건드리지 않음"""
    S = {}
    for (x, y), c in pts.items():
        X, Y = int(round(x)), int(round(y))
        if 0 <= X < F and 0 <= Y < F: S[(X, Y)] = c
    if outline:
        for (X, Y) in S:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (X+dx, Y+dy)
                if q in S or not (0 <= q[0] < F and 0 <= q[1] < F): continue
                if fr[q[1], q[0], 3] == 0: fr[q[1], q[0]] = OUT + (255,)
    for (X, Y), c in S.items():
        fr[Y, X] = tuple(c) + (255,)

def sprite_at(grid, pal, cx, cy):
    h = len(grid); w = len(grid[0]); pts = {}
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal: pts[(cx - w//2 + x, cy - h//2 + y)] = pal[ch]
    return pts

# ── 소품 ──
def sword(hx, hy, ang, L=14):
    """은빛 장검: 손(hx,hy)에서 ang(도, 화면 기준 0=오른쪽, 90=아래) 방향으로"""
    a = math.radians(ang); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    pts = {}
    for t in np.arange(-3, L + 0.01, 0.35):
        x, y = hx + d[0]*t, hy + d[1]*t
        if t < -0.5:      # 손잡이와 붉은 보석 폼멜
            pts[(x, y)] = (88, 52, 40) if t > -2.6 else (210, 30, 50)
        elif t < 1.0:     # 금빛 가드
            for k in (-2.4, -1.2, 0, 1.2, 2.4): pts[(x + n[0]*k, y + n[1]*k)] = (214, 172, 74)
        else:             # 칼날: 밝은 가운데 + 어두운 날
            pts[(x, y)] = (238, 242, 252)
            pts[(x + n[0], y + n[1])] = (156, 168, 192)
            if t > L - 1.2: pts[(x, y)] = (255, 255, 255)
    return pts

GLASS = ([".W.W.", "WrRRW", ".WRW.", "..s..", "..s..", ".sss."],
         {'W': (226, 234, 244), 'R': (176, 16, 40), 'r': (226, 70, 90), 's': (196, 200, 214)})
GLASS_EMPTY = ([".W.W.", "W...W", ".WRW.", "..s..", "..s..", ".sss."], GLASS[1])
CLOTH = (["WWWw.", "WWWww", "Wwwww", ".www."], {'W': (244, 242, 236), 'w': (200, 196, 190)})
GLINT = (["..Y..", "..W..", "YWWWY", "..W..", "..Y.."], {'Y': (255, 236, 150), 'W': (255, 255, 255)})
ORB = {1: ([".p.", "pPp", ".p."], {}), 2: ([".ppp.", "pPPPp", "pPCPp", "pPPPp", ".ppp."], {}),
       3: ([".ppppp.", "pPPPPPp", "pPPCCPp", "pPCCCPp", "pPPCPPp", "pPPPPPp", ".ppppp."], {})}
OPAL = {'P': (196, 120, 255), 'p': (124, 64, 200), 'C': (200, 240, 255)}
ZZ = {'z': (["zzz", ".z.", "zzz"], {'z': (226, 226, 240)}), 'Z': (["ZZZZ", "..Z.", ".Z..", "ZZZZ"], {'Z': (240, 240, 252)})}

def eye_pixels(name, base):
    cols = {c for (_, _, c) in make64.EYES[name]}
    ys, xs = np.where(base[..., 3] > 0)
    pts = [(x, y) for x, y in zip(xs, ys) if tuple(base[y, x, :3]) in cols]
    return pts

def close_eyes(fr, eyes, d, skin, lash, half=False):
    """눈을 감거나(반쯤) 감은 모습: 눈 자리를 피부색으로 덮고 아래쪽에 속눈썹 선"""
    if not eyes: return
    rows = sorted({y for _, y in eyes})
    bottom = rows[-1]; top = rows[0]
    for (x, y) in eyes:
        X, Y = int(round(x + d[0])), int(round(y + d[1]))
        if not (0 <= X < F and 0 <= Y < F): continue
        if half and y == bottom: continue
        fr[Y, X] = skin + (255,)
    line_y = bottom if not half else bottom - 1
    for (x, y) in eyes:
        if y == (rows[len(rows)//2] if half else bottom):
            X, Y = int(round(x + d[0])), int(round(line_y + d[1]))
            if 0 <= X < F and 0 <= Y < F: fr[Y, X] = lash + (255,)

def skin_of(name):
    return (240, 218, 208) if name == 'col' else (246, 226, 222)

# ── 영웅별 추가 프레임 ──
def attack_frames(name, base, K):
    out = []
    hand = 'haR'
    specs = [  # (몸 오프셋, 손 오프셋, 회전, 이동)
        (V(-2, 0), V(-4, -10), -7, (-2, 0)),
        (V(2, 0), V(11, -2), 9, (2, 0)),
        (V(1, 0), V(8, 3), 5, (1, 0)),
    ] if name == 'vamp' else [
        (V(-2, 0), V(-2, -5), -8, (-2, 0)),
        (V(2, 0), V(6, -3), 11, (3, 0)),
        (V(1, 0), V(4, -1), 6, (1, 0)),
    ]
    for i, (body, hoff, rot, sh) in enumerate(specs):
        o = {n: body for n in UPPER}
        o[hand] = hoff + body; o['elR'] = (hoff + body)*0.5
        fr = warp(base, K, o, rot=rot, shift=sh)
        hx, hy = fwd(V(*K[hand]) + o[hand], rot, sh)
        if name == 'vamp':
            draw(fr, sword(hx, hy, (-125, 32, 75)[i], L=(12, 13, 12)[i]))
        else:
            # 유물수집가: 주먹에 보랏빛 연금 에너지를 모아 내지름
            g = [ORB[2], ORB[3], ORB[1]][i]
            draw(fr, sprite_at(g[0], OPAL, hx + (1 if i else 0), hy - (1 if i == 0 else 0)), outline=False)
            if i == 1:
                for k in range(6):
                    a = k / 6 * 2*math.pi
                    draw(fr, {(hx + 1 + 6*math.cos(a), hy + 6*math.sin(a)): (230, 200, 255)}, outline=False)
        out.append(fr)
    return out

def idle_frames(name, base, K):
    out = []
    eyes = eye_pixels(name, base)
    skin = skin_of(name); lash = (60, 30, 44)
    neck = V(*K['neck']); head = V(*K['head'])
    if name == 'col':
        # (1) 유물(플라스크) 닦기: 왼손의 플라스크를 가슴 앞으로, 오른손 천으로 문지름
        flaskT = neck + V(-3, 11); clothT = neck + V(4, 11)
        def polish(rub, glint=False, k=1.0):
            o = {}
            o['haL'] = (flaskT - V(*K['haL']))*k; o['elL'] = o['haL']*0.5
            o['haR'] = (clothT + V(rub, 0) - V(*K['haR']))*k; o['elR'] = o['haR']*0.5
            o['head'] = V(0, 1)*k; o['top'] = V(0, 1)*k
            fr = warp(base, K, o)
            hx, hy = V(*K['haR']) + o['haR']
            draw(fr, sprite_at(CLOTH[0], CLOTH[1], hx, hy - 1))
            if glint:
                fx, fy = V(*K['haL']) + o['haL']
                draw(fr, sprite_at(GLINT[0], GLINT[1], fx - 1, fy - 4), outline=False)
            return fr
        out += [polish(0, k=0.5), polish(0), polish(-2), polish(2), polish(-2), polish(1, glint=True)]
        # (2) 마력 확인: 오른손바닥 위에 마력 구슬을 띄워 들여다봄
        palmT = neck + V(9, 7)
        def magic(r, ring=0, k=1.0, fade=False):
            o = {'haR': (palmT - V(*K['haR']))*k}; o['elR'] = o['haR']*0.5
            o['head'] = V(1, 1)*k; o['top'] = V(1, 1)*k
            fr = warp(base, K, o)
            hx, hy = V(*K['haR']) + o['haR']
            if r: draw(fr, sprite_at(ORB[r][0], OPAL, hx, hy - 5), outline=False)
            for j in range(ring):
                a = j / max(1, ring) * 2*math.pi + r
                c = (200, 240, 255) if j % 2 else (196, 120, 255)
                draw(fr, {(hx + 7*math.cos(a), hy - 5 + 4*math.sin(a)): c}, outline=False)
            if fade:
                for (dx, dy) in ((-3, -8), (2, -9), (4, -6), (-4, -5)):
                    draw(fr, {(hx + dx, hy + dy): (230, 210, 255)}, outline=False)
            return fr
        out += [magic(0, k=0.5), magic(1), magic(2, 3), magic(3, 4), magic(3, 6), magic(0, fade=True)]
    else:
        # (1) 와인 음미: 잔을 가슴 앞 → 입가로 올려 마시고, 눈을 감고 음미한 뒤 잔을 돌림
        def wine(target, tilt=0, closed=False, empty=False, k=1.0, headoff=V(0, 0), swirl=0):
            o = {'haR': (target - V(*K['haR']))*k}; o['elR'] = o['haR']*0.5
            o['head'] = headoff; o['top'] = headoff
            fr = warp(base, K, o)
            hx, hy = V(*K['haR']) + o['haR']
            g = GLASS_EMPTY if empty else GLASS
            grid = g[0]
            if swirl: grid = [grid[0], ("WRRrW" if swirl > 0 else "WrRRW")] + grid[2:]
            draw(fr, sprite_at(grid, g[1], hx + tilt, hy - 4))
            if closed: close_eyes(fr, eyes, headoff, skin, lash)
            return fr
        chest = neck + V(6, 9); mouth = head + V(5, 6)
        out += [wine(V(*K['haR']), k=0.0), wine(chest), wine(mouth, tilt=-1, headoff=V(0, -1)),
                wine(mouth, tilt=-1, closed=True, empty=True, headoff=V(0, -1)),
                wine(chest, closed=True), wine(chest, swirl=1)]
        # (2) 꾸벅꾸벅 졸다가 깸
        def doze(dy, closed, half=False, z=None, jolt=False):
            off = V(1 if dy > 2 else 0, dy)
            o = {'head': off, 'top': off, 'neck': off*0.3}
            fr = warp(base, K, o, shift=(0, -1 if jolt else 0))
            if closed or half: close_eyes(fr, eyes, off + V(0, -1 if jolt else 0), skin, lash, half=half)
            if z:
                for (ch, zx, zy) in z:
                    draw(fr, sprite_at(ZZ[ch][0], ZZ[ch][1], head[0] + zx, head[1] + zy), outline=True)
            if jolt:
                draw(fr, sprite_at(["W", "W", "W", ".", "W"], {'W': (255, 255, 255)}, head[0] + 12, head[1] - 9))
            return fr
        out += [doze(0, False, half=True), doze(1, True), doze(3, True, z=[('z', 11, -8)]),
                doze(4, True, z=[('z', 12, -10), ('Z', 15, -15)]), doze(5, True, z=[('Z', 14, -13)]),
                doze(-1, False, jolt=True), doze(0, False)]
    return out

# Java에서 쓸 프레임 번호와 순서 (21번부터)
SEQ = {
    'col': {'special1': [21, 22, 23, 24, 25, 24, 23, 24, 25, 26, 26, 22],
            'special2': [27, 28, 29, 30, 31, 30, 31, 30, 31, 32, 32]},
    'vamp': {'special1': [21, 22, 23, 24, 24, 24, 25, 25, 26, 25, 26, 25, 22, 21],
             'special2': [27, 28, 29, 30, 31, 30, 31, 31, 32, 33, 33]},
}

# ── 공격 이펙트 (32x32, 4장씩): 0줄 은빛 참격, 1줄 보랏빛 연금 폭발 ──
def fx_sheet():
    W = 32; im = np.zeros((W*2, W*4, 4), np.uint8)
    yy, xx = np.mgrid[0:W, 0:W] + 0.5
    for f in range(4):
        # 참격: 왼쪽 위에서 오른쪽 아래로 휘는 초승달
        a0 = -2.3 + f*0.25; a1 = 0.6 + f*0.35
        ang = np.arctan2(yy - 16, xx - 12); r = np.hypot(xx - 12, yy - 16)
        inarc = (ang > a0) & (ang < a1)
        t = np.clip((ang - a0) / (a1 - a0), 0, 1)
        thick = 1 + 3.2*np.sin(t*math.pi)*(1 - f*0.18)
        band = inarc & (np.abs(r - 12) < thick)
        core = inarc & (np.abs(r - 12.5) < thick*0.45)
        alpha = 255 if f < 3 else 150
        im[:W, f*W:(f+1)*W][band] = (150, 170, 210, alpha)
        im[:W, f*W:(f+1)*W][core] = (255, 255, 255, alpha)
        # 연금 폭발: 퍼지는 고리 + 반짝이
        rr = np.hypot(xx - 16, yy - 16)
        R = 4 + f*3.2
        ring = np.abs(rr - R) < (1.6 - f*0.25)
        inner = rr < max(0, 5 - f*2)
        a = 255 if f < 3 else 140
        im[W:, f*W:(f+1)*W][ring] = (176, 96, 255, a)
        im[W:, f*W:(f+1)*W][inner] = (240, 220, 255, a)
        for k in range(8):
            ang2 = k/8*2*math.pi + f*0.3
            x = int(16 + (R + 2)*math.cos(ang2)); y = int(16 + (R + 2)*math.sin(ang2))
            if 0 <= x < W and 0 <= y < W:
                im[W + y, f*W + x] = (200, 240, 255, a) if k % 2 else (255, 230, 120, a)
    return im

if __name__ == '__main__':
    res = {}
    for name, asset in (('col', 'collector_hd.png'), ('vamp', 'vampire_hd_old.png')):
        base, K = keypoints(name)
        fr = anim64.frames(name)
        fr[13:16] = attack_frames(name, base, K)
        fr += idle_frames(name, base, K)
        s = np.zeros((F, F*len(fr), 4), np.uint8)
        for i, f in enumerate(fr): s[:, i*F:(i+1)*F] = f
        Image.fromarray(s).save(asset)
        res[name] = fr
        print(name, len(fr))
    Image.fromarray(fx_sheet()).save('hero_fx_old.png')
    # 미리보기 GIF: 고유 대기 동작 둘 + 공격
    for n in ('col', 'vamp'):
        seq = SEQ[n]['special1'] + [0, 0] + SEQ[n]['special2'] + [0, 0, 13, 14, 15, 0, 0]
        ims = []
        for i in seq:
            im = Image.new('RGBA', (F, F), (40, 38, 46, 255)); im.alpha_composite(Image.fromarray(res[n][i]))
            ims.append(im.resize((F*4, F*4), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        ims[0].save(n + '_idle.gif', save_all=True, append_images=ims[1:], duration=160, loop=0)
        strip = Image.new('RGBA', (F*(len(res[n]) - 13), F), (40, 38, 46, 255))
        for j, i in enumerate(range(13, len(res[n]))):
            strip.alpha_composite(Image.fromarray(res[n][i]), (j*F, 0))
        strip.resize((strip.width*3, F*3), Image.NEAREST).save(n + '_extra.png')
    fx = Image.fromarray(fx_sheet()); bg = Image.new('RGBA', fx.size, (40, 38, 46, 255)); bg.alpha_composite(fx)
    bg.resize((fx.width*4, fx.height*4), Image.NEAREST).save('fx_preview.png')
