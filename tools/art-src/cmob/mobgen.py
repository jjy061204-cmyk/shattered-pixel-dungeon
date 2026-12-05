# 수정 광맥 몹: 원작 동굴 몹 그림을 바탕으로 수정에 잠식된 모습
#  - 수정은 원작 수정 채굴 퀘스트 색(푸른·초록·붉은)과 결정 그림체(왼쪽 밝고 오른쪽 어둡게)
#  - 몸의 일부(투구·가면·날개·배·녹슨 장갑)가 수정으로 굳고, 머리·등에서 결정이 자라 나옴
#  - 결정은 프레임마다 몸의 같은 자리를 찾아 붙여서 움직여도 따라다니고, 프레임 밖으로 잘리지 않게 칸을 넓힘
import math
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
OUT = '/home/claude/work/cmob/out/'
import os; os.makedirs(OUT, exist_ok=True)

def hx(s): return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
B = [hx(c) for c in ('b2f2ff', '9becfc', '66b3ff', '586edb', '4f62c4')]
G = [hx(c) for c in ('99ff34', '7bf700', '2ee62e', '00b33b', '02a437')]
R = [hx(c) for c in ('ffc34d', 'febc39', 'ff7f00', 'b31e00', 'a01b00')]
V = [hx(c) for c in ('e6d2ff', 'c9a9ff', 'a07cf0', '7c58d4', '5f42b0')]     # 보라 주술사용 (원작 푸른 수정 결을 보랏빛으로)
def dk(c, k): return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)
BD0 = dk(B[4], .72)
CL = (0, 0, 0, 0)
def lum(p): return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]

def ramp(P, l, lo=40, hi=200, kmin=0, kmax=4):
    """밝기 → 수정 단계 (kmin~kmax)"""
    t = (l - lo) / (hi - lo)
    n = kmax - kmin + 1
    k = kmax - int(max(0, min(0.999, t)) * n)
    return P[k]

def frames(im, fw, fh):
    per = im.width // fw
    rows = im.height // fh
    return per, rows

def facet(img, region, P, kmin=0):
    """수정으로 굳은 부분에 결정 결을 냄: 위·왼쪽 가장자리는 한 단계 밝게, 아래·오른쪽은 한 단계 어둡게, 왼쪽 위 끝에 반짝임"""
    px = img.load()
    idx = {c: i for i, c in enumerate(P)}
    out = {}
    for (x, y) in region:
        c = px[x, y]
        k = idx.get(c, None)
        if k is None: continue
        if (x - 1, y) not in region or (x, y - 1) not in region: k = max(kmin, k - 1)
        elif (x + 1, y) not in region or (x, y + 1) not in region: k = min(4, k + 1)
        out[(x, y)] = P[k]
    for (x, y), c in out.items(): px[x, y] = c
    if region:
        tl = min(region, key=lambda p: (p[0] + p[1], p[1]))
        px[tl] = P[0]

def prism(px, x, base, h, w, P, W, H):
    """원작 결정 기둥 (끝 한 점 → 몸통). 몸통 한 줄: 0 2 3 / 0 1 2 3 / 0 0 2 2 3"""
    BODY = {2: ([0, 3], [1, 3]), 3: ([0, 2, 3], [1, 2, 3]), 4: ([0, 1, 2, 3], [0, 0, 2, 3]), 5: ([0, 0, 2, 2, 3], [0, 1, 2, 2, 3])}
    for k in range(h):
        y = base - k
        t = h - 1 - k
        if t == 0:
            cx = x + (w - 1) // 2
            if 0 <= cx < W and 0 <= y < H: px[cx, y] = P[0]
            continue
        if t == 1 and w >= 4:
            for c, tt in enumerate((0, 0, 3)):
                X = x + (w - 3) // 2 + c
                if 0 <= X < W and 0 <= y < H: px[X, y] = P[tt]
            continue
        for c, tt in enumerate(BODY[w][k % 2]):
            X = x + c
            if 0 <= X < W and 0 <= y < H: px[X, y] = P[tt]

def slant(px, x, y, d, n, P, W, H):
    """비스듬히 뻗은 곁가지 결정: (x,y) 밑동에서 d 쪽 위로 n칸"""
    for i in range(n):
        X = x + d * i; Y = y - i
        if 0 <= X < W and 0 <= Y < H: px[X, Y] = P[0] if i == n - 1 else (P[1] if d < 0 else P[2])
        X2 = X + d
        if i < n - 1 and 0 <= X2 < W and 0 <= Y < H: px[X2, Y] = P[3] if d > 0 else P[2]

def pad_sheet(src, fw, fh, nfw, nfh, ox, oy, idx_list=None):
    """프레임마다 칸을 넓혀 옮김 (아래·가운데 맞춤 유지: 좌우는 같게, 위만 늘림)"""
    per = src.width // fw; rows = src.height // fh
    out = Image.new('RGBA', (per * nfw, rows * nfh), CL)
    for i in range(per * rows):
        f = src.crop(((i % per) * fw, (i // per) * fh, (i % per) * fw + fw, (i // per) * fh + fh))
        out.paste(f, ((i % per) * nfw + ox, (i // per) * nfh + oy))
    return out, per

def frame_box(sheet, per, fw, fh, i):
    return ((i % per) * fw, (i // per) * fh)

# ═════════════ 박쥐: 날개막과 날개뼈가 수정으로 굳음, 눈은 수정빛 ═════════════
def bat():
    src = Image.open(A + 'bat.png').convert('RGBA')
    im = src.copy(); px = im.load()
    fw, fh = 15, 15; per = im.width // fw
    for i in range(per):
        ox = i * fw
        memb = set(); bone = set()
        for y in range(fh):
            for x in range(fw):
                p = px[ox + x, y]
                if p[:3] == (0x33, 0x00, 0x08): memb.add((x, y))
                elif p[:3] == (0x1a, 0x1a, 0x1a): bone.add((x, y))
        for (x, y) in memb:
            k = 4 if (x - y) % 4 else 3
            if (x, y - 1) not in memb and (x, y - 1) not in bone: k = 3
            px[ox + x, y] = B[k]
        for (x, y) in bone:
            out = (x <= 2 or x >= fw - 3)
            px[ox + x, y] = B[1] if out else B[2]
        for y in range(fh):
            for x in range(fw):
                p = px[ox + x, y]
                if p[:3] == (0xff, 0x33, 0x33): px[ox + x, y] = B[0]
                elif p[:3] == (0xff, 0x00, 0x00): px[ox + x, y] = B[1]
                elif p[:3] == (0x00, 0x00, 0x00) and p[3]: px[ox + x, y] = (14, 16, 28, 255)
    im.save(OUT + 'crystal_bat.png')
    return im

# ═════════════ 놀 브루트: 투구가 수정으로 굳고 정수리에서 결정이 자람 / 갑주 브루트는 붉은 갑주가 붉은 수정으로 ═════════════
HELM = {(0x91, 0x91, 0x91): 1, (0x6f, 0x6f, 0x6f): 2, (0x52, 0x52, 0x52): 3, (0x4a, 0x4a, 0x4a): 4, (0x30, 0x30, 0x30): 4}
REDA = {(0xff, 0x19, 0x19): 1, (0xff, 0x02, 0x02): 2, (0xcc, 0x14, 0x14): 3, (0xa3, 0x02, 0x02): 3, (0x6c, 0x01, 0x01): 4}
METAL = {(0x91, 0x91, 0x91): (150, 154, 168, 255), (0x6f, 0x6f, 0x6f): (110, 114, 130, 255), (0x52, 0x52, 0x52): (82, 86, 102, 255),
         (0x4a, 0x4a, 0x4a): (74, 77, 92, 255), (0x30, 0x30, 0x30): (48, 50, 62, 255)}
def brute():
    src = Image.open(A + 'brute.png').convert('RGBA')
    fw, fh, nfw, nfh, OX, OY = 12, 16, 14, 19, 1, 3
    im, per = pad_sheet(src, fw, fh, nfw, nfh, OX, OY)
    px = im.load()
    rows = im.height // nfh
    for i in range(per * rows):
        fx, fy = (i % per) * nfw, (i // per) * nfh
        sub = im.crop((fx, fy, fx + nfw, fy + nfh)); spx = sub.load()
        helm_all = {(x, y) for y in range(nfh) for x in range(nfw) if spx[x, y][3] and spx[x, y][:3] in HELM}
        if not helm_all: continue
        hx0 = min(x for x, y in helm_all); hx1 = max(x for x, y in helm_all)
        top = min(y for x, y in helm_all)
        # 투구 뒤쪽(왼쪽) 절반 남짓이 수정으로 굳음: 경계는 위에서 아래로 비스듬히
        cut = lambda x, y: x - hx0 <= (hx1 - hx0) * 0.55 + (y - top) * 0.35
        helm = {(x, y) for (x, y) in helm_all if cut(x, y)}
        red = set()
        for y in range(nfh):
            for x in range(nfw):
                p = spx[x, y]
                if not p[3]: continue
                if (x, y) in helm: spx[x, y] = B[HELM[p[:3]]]
                elif p[:3] in METAL: spx[x, y] = METAL[p[:3]]
                elif p[:3] in REDA: red.add((x, y)); spx[x, y] = R[REDA[p[:3]]]
        facet(sub, helm, B)
        if red: facet(sub, red, R, kmin=1)
        xs = sorted(x for (x, y) in helm_all if y == top)
        die = (i % 21) >= 8
        if not die and len(xs) >= 3:
            # 뒤통수에서 자란 결정: 큰 기둥 하나, 뒤로 기운 곁가지, 앞쪽에 작은 싹
            prism(spx, xs[0], top, 4, 3, B, nfw, nfh)
            slant(spx, xs[0] - 1, top + 2, -1, 2, B, nfw, nfh)
            prism(spx, xs[0] + 3, top, 2, 2, B, nfw, nfh)
        elif xs:
            for x in xs[:2]: spx[x, top] = B[1]
        im.paste(sub, (fx, fy))
    im.save(OUT + 'crystal_brute.png')
    return im, per

# ═════════════ 놀 주술사: 가면이 수정 가면으로 (붉은·푸른·보라), 정수리에 같은 색 결정 ═════════════
def shaman():
    src = Image.open(A + 'shaman.png').convert('RGBA')
    fw, fh, nfw, nfh, OX, OY = 12, 15, 14, 18, 1, 3
    s = src.load(); per = src.width // fw
    # 세 줄 그림이 같은데 가면 색만 다름 → 줄끼리 다른 칸이 가면
    im, per = pad_sheet(src.crop((0, 0, src.width, fh * 3)), fw, fh, nfw, nfh, OX, OY)
    px = im.load()
    for k in range(11):
        mask = set()
        for y in range(fh):
            for x in range(fw):
                a = s[k * fw + x, y]; b = s[k * fw + x, fh + y]
                if a != b: mask.add((x + OX, y + OY))
        for row, P in ((0, R), (1, B), (2, V)):
            i = row * per + k
            fx, fy = (i % per) * nfw, (i // per) * nfh
            sub = im.crop((fx, fy, fx + nfw, fy + nfh)); spx = sub.load()
            for (x, y) in mask:
                p = spx[x, y]
                if p[3] and p[:3] != (0, 0, 0): spx[x, y] = ramp(P, lum(p), 30, 215, 2 if P is R else 1, 4)
            facet(sub, {m for m in mask if spx[m][:3] != (0, 0, 0)}, P, kmin=1)
            if mask and k < 8:
                top = min(y for (x, y) in mask)
                xs = sorted(x for (x, y) in mask if y == top)
                # 가면 윗단에서 결정 하나가 솟고, 뒤로 작은 곁가지
                prism(spx, xs[0] + 1, top - 1, 3, 3, P, nfw, nfh)
                slant(spx, xs[0], top - 1, -1, 2, P, nfw, nfh)
            im.paste(sub, (fx, fy))
    im.save(OUT + 'crystal_shaman.png')
    return im, per

# ═════════════ 거미: 배가 수정 덩어리로 굳고 등에 결정이 돋음, 다리는 돌빛 껍질, 죽으면 수정 조각으로 흩어짐 ═════════════
ABD = {(0x6a, 0xa6, 0x6b): 2, (0x59, 0x8b, 0x61): 3, (0x51, 0x8f, 0x52): 3, (0x47, 0x6f, 0x54): 4, (0x42, 0x72, 0x49): 4, (0x33, 0x56, 0x3e): 4}
LEG = {(0x8d, 0xdb, 0x9c): (138, 150, 172, 255), (0x7e, 0xb4, 0x8d): (104, 114, 140, 255), (0x90, 0xae, 0x8b): (120, 128, 148, 255)}
GUTS = {(0xd9, 0xd1, 0xae): 1, (0xb6, 0xc3, 0x9d): 2, (0xcf, 0xe5, 0xd7): 0, (0xe1, 0xf8, 0xd7): 0}
def spinner():
    src = Image.open(A + 'spinner.png').convert('RGBA')
    im = src.copy(); px = im.load()
    fw = fh = 16; per = im.width // fw
    for i in range(10):
        fx = i * fw
        sub = im.crop((fx, 0, fx + fw, fh)); spx = sub.load()
        abd = set()
        for y in range(fh):
            for x in range(fw):
                p = spx[x, y]
                if not p[3]: continue
                if p[:3] in ABD: abd.add((x, y)); spx[x, y] = B[ABD[p[:3]]]
                elif p[:3] in LEG: spx[x, y] = LEG[p[:3]]
                elif p[:3] in GUTS: spx[x, y] = B[GUTS[p[:3]]]
        if abd:
            # 배: 원작 명암을 살려 수정 명암으로, 그 위로 결정 세 개가 돋음 (가운데 큰 것, 양옆 작은 것)
            ls = sorted(lum(src.getpixel((fx + x, y))) for (x, y) in abd)
            q1 = ls[len(ls) // 3]; q2 = ls[2 * len(ls) // 3]
            for (x, y) in abd:
                l = lum(src.getpixel((fx + x, y)))
                spx[x, y] = B[2] if l >= q2 else B[3] if l >= q1 else B[4]
            facet(sub, abd, B, kmin=1)
            if i < 6:
                cx = round(sum(x for x, y in abd) / len(abd)); cy = round(sum(y for x, y in abd) / len(abd))
                for (dx, dy, h) in ((-3, 1, 2), (2, 1, 2), (-1, 0, 4)):
                    prism(spx, cx + dx, cy + dy, h, 2 if h < 3 else 3, B, fw, fh)
        im.paste(sub, (fx, 0))
    im.save(OUT + 'crystal_spinner.png')
    return im

# ═════════════ DM-200: 녹슨 자리마다 수정이 번지고 덮개를 뚫고 결정 무리가 솟음 / DM-201은 붉은 수정 ═════════════
def dm200():
    src = Image.open(A + 'dm200.png').convert('RGBA')
    fw, fh, nfw, nfh, OX, OY = 21, 18, 21, 21, 0, 3
    im, per = pad_sheet(src.crop((0, 0, src.width, fh * 2)), fw, fh, nfw, nfh, OX, OY)
    for i in range(per * 2):
        fx, fy = (i % per) * nfw, (i // per) * nfh
        P = B if i < per else G      # DM-201(부식 가스)은 초록 수정
        sub = im.crop((fx, fy, fx + nfw, fy + nfh)); spx = sub.load()
        rust = set(); body = set()
        for y in range(nfh):
            for x in range(nfw):
                p = spx[x, y]
                if not p[3]: continue
                body.add((x, y))
                if p[:3] == (0xff, 0xff, 0x66): spx[x, y] = P[0]; continue
                if p[:3] == (0x00, 0xff, 0xc9): spx[x, y] = P[1]; continue
                if p[0] - p[2] > 14 and p[0] > 60:
                    rust.add((x, y)); spx[x, y] = ramp(P, lum(p), 50, 215, 1, 4)
        facet(sub, rust, P, kmin=1)
        if body and (i % per) < 9 and not (i >= per and (i % per) in (2, 3)):
            # 덮개 맨 윗줄에서 솟은 결정 무리 (왼쪽 큰 것, 가운데 작은 것, 오른쪽으로 기운 곁가지)
            top = min(y for (x, y) in body)
            xs = sorted(x for (x, y) in body if y == top)
            x0 = xs[0]
            slant(spx, x0 + 1, top + 1, -1, 3, P, nfw, nfh)
            prism(spx, x0 + 2, top, 4, 3, P, nfw, nfh)
            prism(spx, x0 + 4, top, 6, 4, P, nfw, nfh)
            prism(spx, x0 + 8, top, 3, 3, P, nfw, nfh)
            slant(spx, x0 + 11, top, 1, 2, P, nfw, nfh)
        im.paste(sub, (fx, fy))
    im.save(OUT + 'crystal_dm200.png')
    return im, per

bat(); brute(); shaman(); spinner(); dm200()

# 미리보기
from PIL import ImageDraw
def preview(name, fw, fh, idx, S=6, bg=(44, 41, 39, 255)):
    im = Image.open(OUT + name).convert('RGBA'); per = im.width // fw
    out = Image.new('RGBA', (len(idx) * (fw * S + 4), fh * S), bg)
    for k, i in enumerate(idx):
        f = im.crop(((i % per) * fw, (i // per) * fh, (i % per) * fw + fw, (i // per) * fh + fh)).resize((fw * S, fh * S), Image.NEAREST)
        out.alpha_composite(f, (k * (fw * S + 4), 0))
    return out
rows = [preview('crystal_bat.png', 15, 15, range(7)), preview('crystal_brute.png', 14, 19, list(range(11)) + list(range(21, 32)), S=5),
        preview('crystal_shaman.png', 14, 18, list(range(11)) + [21, 22, 42, 43], S=5), preview('crystal_spinner.png', 16, 16, range(10)),
        preview('crystal_dm200.png', 21, 21, list(range(12)) + [12, 13, 16, 19, 21], S=4)]
Wd = max(r.width for r in rows); Hd = sum(r.height + 6 for r in rows)
sheet = Image.new('RGBA', (Wd, Hd), (20, 20, 24, 255)); y = 0
for r in rows: sheet.alpha_composite(r, (0, y)); y += r.height + 6
sheet.save('/home/claude/work/cmob/mobs_preview.png')
print('ok')
