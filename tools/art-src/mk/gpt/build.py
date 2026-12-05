# GPT 동작 그림 → 마법 기사 64x64 프레임 (원본 얼굴·몸을 최대한 지킴)
# 쓰러짐: 1~2장은 원본(눈 꼭 감고 뒤로 휘청 → 무릎이 꺾임), 3~8장은 GPT 그림(무릎 꿇기→눕기, 눈 감은 얼굴)을 원본 색으로 맞춤
# 주문서 읽기: 원본 몸 + GPT 그림의 두루마리와 손만 오려 붙임
# 줍기: 원본 몸을 숙이고 웅크림 + GPT 그림의 손만 오려 붙임 + 손끝 반짝임
import sys, pickle, io, contextlib
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '/home/claude/work/mk')
sys.path.insert(0, '/home/claude/work/mk/gpt')
with contextlib.redirect_stdout(io.StringIO()):
    import anim2 as A
    from anim3 import lean, orbs, present
    from walk3 import move, over, LEG
from anim2 import F, full, put, star, shift, sway_at, A0, ENERGY, XX, YY
from quant import quant

RAW = {k: pickle.load(open('/home/claude/work/mk/gpt/%s_raw.pkl' % k, 'rb')) for k in ('die', 'read', 'operate')}
BY0, BY1 = 14, 62     # 원본 몸 위·아래 줄


def despeckle(img):
    """홀로 튀는 한 칸 잡티를 주변 색으로 (테두리 모양은 유지)"""
    out = img.copy()
    rgb = img[..., :3].astype(int)
    m = img[..., 3] > 0
    H, W = m.shape
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if not m[y, x]:
                continue
            nb = [(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)]
            if not all(m[p] for p in nb):
                continue
            c = rgb[y, x]
            ns = np.array([rgb[p] for p in nb])
            dif = np.abs(ns - c).sum(1)
            if dif.min() > 120:
                out[y, x, :3] = np.median(ns, axis=0).astype(np.uint8)
    # 작은 외톨이 덩어리(1칸)는 빼되 반짝이(밝은 칸)는 둠
    lab, n = ndi.label(out[..., 3] > 0)
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(ys) <= 1 and out[ys[0], xs[0], :3].mean() < 150:
            out[ys, xs, 3] = 0
    return out


def place(img, cx=None, bottom=BY1):
    """그림을 64x64 칸에: 아래를 bottom 줄에, 가운데를 cx에"""
    ys, xs = np.where(img[..., 3] > 0)
    c = img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = c.shape[:2]
    out = np.zeros((F, F, 4), np.uint8)
    if cx is None:
        cx = 31.5
    x0 = int(round(cx - w / 2.0)); y0 = bottom - h + 1
    for j in range(h):
        for i in range(w):
            if c[j, i, 3] and 0 <= y0 + j < F and 0 <= x0 + i < F:
                out[y0 + j, x0 + i] = c[j, i]
    return out


BX = np.where(A0.any(0))[0]
BCX = (BX.min() + BX.max()) / 2.0


# ───────── 쓰러짐 ─────────
def die():
    fr = []
    # 1 맞고 움찔: 눈 꼭 감고 뒤로 젖혀지며 머리카락·자락이 앞으로 날림, 점토가 흔들림
    f = full(0, 8, (2, 2, 2, 1), 'closed', -0.3)
    f = lean(f, -3); f = shift(f, -1, 0)
    star(f, 46, 22, 1, (255, 255, 255))
    fr.append(f)
    # 2 휘청 → 무릎이 꺾이기 시작: 윗몸이 3칸 내려앉고 앞으로 고개를 떨굼, 점토가 흩어지기 시작
    f = full(1, 8, (0, 0, 1, 0), 'closed', -0.4, present(0.6))
    up = f.copy(); up[LEG] = 0
    legs = f.copy(); legs[~LEG] = 0
    g = np.zeros_like(f); over(g, legs); over(g, move(up, up[..., 3] > 0, 0, 3))
    g = lean(g, 1)
    fr.append(g)
    # 3~8 GPT: 무릎 꿇기 → 앞으로 기울어 손 짚기 → 옆으로 쓰러짐 → 누움 → 점토가 희미한 빛가루로
    for i in range(2, 8):
        q = despeckle(quant(RAW['die'][i]))
        fr.append(place(q, BCX))
    return fr


# ───────── 주문서 읽기 ─────────
def scroll_patch(i):
    """GPT 읽기 i장에서, 서 있는 5장과 달라진 가슴께 칸(두루마리·손·빛)만 오려 냄"""
    a = quant(RAW['read'][i]); b = quant(RAW['read'][4])
    ys, xs = np.where(a[..., 3] > 0)
    y0 = ys.min()
    H = min(a.shape[0], b.shape[0]); W = min(a.shape[1], b.shape[1])
    a = a[:H, :W]; b = b[:H, :W]
    d = np.abs(a[..., :3].astype(int) - b[..., :3].astype(int)).sum(-1)
    m = (a[..., 3] > 0) & ((d > 90) | (b[..., 3] == 0))
    yy = np.arange(H)[:, None]
    m &= (yy >= y0 + 20) & (yy <= y0 + 38)
    xx = np.arange(W)[None, :]
    m &= (xx >= 8) & (xx <= 38)
    # 가장 큰 덩어리 + 가까운 것
    m = ndi.binary_closing(m, np.ones((2, 2)))
    lab, n = ndi.label(m)
    if n == 0:
        return None
    sz = ndi.sum(m, lab, range(1, n + 1))
    keep = np.isin(lab, np.where(sz >= max(3, sz.max() * 0.15))[0] + 1)
    keep &= a[..., 3] > 0
    ys, xs = np.where(keep)
    patch = np.zeros((ys.max() - ys.min() + 1, xs.max() - xs.min() + 1, 4), np.uint8)
    patch[ys - ys.min(), xs - xs.min()] = a[ys, xs]
    return patch


def paste(dst, patch, cx, cy, guard=False):
    """guard: 얼굴(턱 아래 36줄까지)은 절대 덮지 않음"""
    h, w = patch.shape[:2]
    x0 = int(round(cx - w / 2.0)); y0 = int(round(cy - h / 2.0))
    for j in range(h):
        for i in range(w):
            if guard and y0 + j <= 36 and 25 <= x0 + i <= 40:
                continue
            if patch[j, i, 3] and 0 <= y0 + j < F and 0 <= x0 + i < F:
                dst[y0 + j, x0 + i] = patch[j, i]


SCX, SCY = 33, 41      # 원본에서 손이 모인 가슴 앞


def read():
    fr = []
    f = full(0, 8, sway_at(0, 8), None, 0.2)
    orbs(f, [(SCX + 1, SCY, 1.6)], 0); star(f, SCX + 5, SCY - 4, 1)
    fr.append(f)                                                      # 1 점토에서 작은 두루마리가 빚어짐
    for i, eye in ((1, None), (2, 'half'), (3, 'half')):
        f = full(i, 8, sway_at(i, 8), eye, 0.2 + 0.15 * (i == 3))
        p = scroll_patch(i)
        if p is not None:
            paste(f, p, SCX, SCY + (1 if i == 1 else 2), guard=True)
        if i == 3:
            for (x, y, r) in [(SCX + 10, SCY - 7, 1), (SCX + 13, SCY - 12, 2), (SCX - 13, SCY - 2, 1)]:
                star(f, x, y, r, (255, 210, 245))
        fr.append(f)                                                  # 2 펼침, 3 읽음(눈을 내리깜), 4 빛남
    f = full(4, 8, sway_at(4, 8), None, 0.3)
    for (x, y, r) in [(SCX + 1, SCY + 1, 1), (SCX + 8, SCY - 3, 1), (SCX + 11, SCY - 9, 2), (SCX + 14, SCY - 2, 1)]:
        star(f, x, y, r, (240, 200, 255))
    fr.append(f)                                                      # 5 빛가루가 점토로 스며듦
    return fr


# ───────── 줍기 ─────────
def hand_patch(i, box):
    a = quant(RAW['operate'][i])
    x0, y0, x1, y1 = box
    p = a[y0:y1 + 1, x0:x1 + 1].copy()
    return p


def crouch(t, sq, tilt, eye=None, boost=0.15):
    f = full(t, 8, sway_at(t, 8), eye, boost)
    up = f.copy(); up[LEG] = 0
    legs = f.copy(); legs[~LEG] = 0
    g = np.zeros_like(f); over(g, legs); over(g, move(up, up[..., 3] > 0, 0, sq))
    return lean(g, tilt)


def operate():
    fr = []
    fr.append(full(0, 8, sway_at(0, 8)))                                        # 1 앞쪽 바닥의 무언가를 봄
    fr.append(crouch(1, 1, 2))                                                  # 2 앞으로 숙이기 시작
    f = crouch(2, 3, 3)
    hp = hand_patch(2, (27, 76, 35, 83)); paste(f, hp, 41, 59)
    fr.append(f)                                                                # 3 웅크리며 손을 뻗음
    f = crouch(3, 4, 3, 'half')
    hp = hand_patch(3, (23, 78, 31, 86)); paste(f, hp, 41, 59)
    star(f, 44, 61, 2, (255, 250, 255))
    fr.append(f)                                                                # 4 손끝이 바닥에 닿으며 반짝
    f = crouch(4, 1, 1)
    star(f, 38, 41, 1, (255, 240, 250))
    fr.append(f)                                                                # 5 물건을 가슴께로 들고 일어남
    fr.append(full(5, 8, sway_at(5, 8)))                                        # 6 다시 선 자세
    return fr


if __name__ == '__main__':
    for name, fn in (('die', die), ('read', read), ('operate', operate)):
        fr = fn()
        pickle.dump(fr, open('/home/claude/work/mk/gpt/%s_final.pkl' % name, 'wb'))
        S = 5
        pv = Image.new('RGBA', (len(fr) * 64 * S, 64 * S), (70, 66, 64, 255))
        for i, f in enumerate(fr):
            pv.alpha_composite(Image.fromarray(f).resize((64 * S, 64 * S), Image.NEAREST), (i * 64 * S, 0))
        pv.save('/home/claude/work/mk/gpt/%s_final.png' % name)
        print(name, len(fr))
