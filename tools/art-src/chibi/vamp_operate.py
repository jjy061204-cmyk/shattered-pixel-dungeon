# 뱀파이어 '조작'(상자·문 열기) 4장: 살짝 숙이고, 가운데로 모은 작은 두 손만 꼼지락거림 (원작 영웅들처럼)
import numpy as np
from PIL import Image
import vamp_anim2 as va
from vamp_anim2 import V, upper, render, sway, G0, simulate, REST

OUT = (16, 10, 18)
SKIN, SKIN_S = (246, 226, 222), (214, 182, 186)
SLV, SLV_H = (61, 41, 55), (95, 74, 92)
LACE = (221, 203, 217)

def put(fr, pts):
    """pts: {(x,y): rgb} 를 몸 위에 그리고, 바깥 한 칸을 어두운 선으로 두름 (몸 위에서도)"""
    S = {(int(round(x)), int(round(y))): c for (x, y), c in pts.items()}
    for (X, Y) in list(S):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (X + dx, Y + dy)
            if q not in S and 0 <= q[0] < 64 and 0 <= q[1] < 64: fr[q[1], q[0]] = OUT + (255,)
    for (X, Y), c in S.items():
        if 0 <= X < 64 and 0 <= Y < 64: fr[Y, X] = c + (255,)

def arm(pts, el, hand, side):
    # 소매: 팔꿈치에서 손목까지 두 칸 두께, 손목에 레이스 한 칸, 그 끝에 작은 손 (3x2)
    ex, ey = el; hx, hy = hand
    n = 8
    for i in range(n + 1):
        t = i / n; x = ex + (hx - ex) * t; y = ey + (hy - ey) * t
        if t > 0.8: continue
        pts[(x, y)] = SLV; pts[(x, y + 1)] = SLV_H if i % 3 == 0 else SLV
    cx = hx - side * 1.0
    pts[(cx, hy)] = LACE; pts[(cx, hy + 1)] = LACE
    for dx in (0, 1, 2):
        X = hx + side * (dx - 0)
        pts[(X, hy)] = SKIN
        pts[(X, hy + 1)] = SKIN_S if dx == 2 else SKIN

# 손 위치 (왼손, 오른손): 모으기 → 엇갈려 꼼지락 → 반대로 → 맞붙임
HANDS = [((26, 47), (36, 47)), ((28, 45), (34, 47)), ((28, 47), (34, 45)), ((29, 46), (33, 46))]

def operate():
    poses = []; hairs = []
    for i in range(4):
        o = upper(0, 2, head=V(0, 1.2 + (0.4 if i % 2 else 0)))
        o['hip'] = V(0, 1); o['kL'] = V(0, 1); o['kR'] = V(0, 1)
        poses.append((o, G0))
        hairs.append({'LR': sway(A=0.6, ph=i * 1.6, lift=0.3)})
    dress = simulate(poses, REST, wind=[V(0.4, 0.3)] * 4)
    out = []
    for i, ((p, g), h, d) in enumerate(zip(poses, hairs, dress)):
        fr = render(p, g, h, d)
        (lx, ly), (rx, ry) = HANDS[i]
        pts = {}
        arm(pts, (24, 41), (lx - 1, ly), -1)
        arm(pts, (38, 41), (rx + 1, ry), 1)
        put(fr, pts)
        out.append(fr)
    return out

if __name__ == '__main__':
    frames = operate()
    sheet = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').convert('RGBA')
    a = np.array(sheet)
    for k, f in enumerate(frames): a[:, (28 + k) * 64:(29 + k) * 64] = f
    Image.fromarray(a).save('vampire_hd_op.png')
    # 미리보기: 대기 0 + 조작 28~31 (5배), 게임 크기 GIF
    pv = Image.new('RGBA', (64 * 5, 64), (60, 56, 70, 255))
    for k, f in enumerate([a[:, 0:64]] + frames): pv.alpha_composite(Image.fromarray(f), (k * 64, 0))
    pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save('op_pv.png')
    seq = [0, 0, 0, 1, 2, 3, 4, 3, 2, 3, 4, 3, 2, 0, 0, 0]
    allf = [a[:, 0:64]] + frames
    ims = []
    for s in seq:
        im = Image.new('RGBA', (64, 64), (44, 40, 50, 255)); im.alpha_composite(Image.fromarray(allf[s]))
        big = im.resize((256, 256), Image.NEAREST)
        small = im.resize((20, 20), Image.LANCZOS).resize((120, 120), Image.NEAREST)
        c = Image.new('RGBA', (256 + 130, 256), (30, 28, 36, 255)); c.paste(big, (0, 0)); c.paste(small, (266, 68))
        ims.append(c.convert('P', palette=Image.ADAPTIVE))
    ims[0].save('op.gif', save_all=True, append_images=ims[1:], duration=95, loop=0)
