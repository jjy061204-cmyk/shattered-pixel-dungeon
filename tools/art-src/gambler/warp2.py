# 도박사 인게임 도트 2판: warp.py와 같은 방식(GPT 그림을 부위별로 휘어 옮김)이되
#  - 머리·모자를 줄여 몸과의 비율을 다른 영웅들과 맞춤
#  - 소개 그림처럼 카드를 얼굴 옆에 든 자세 대신, 다른 영웅처럼 팔을 내린 채 서 있게:
#    카드 쥔 손(장갑+카드)을 위아래로 뒤집어 종 모양 소매 끝에 매달아 허벅지 옆에서 카드를 쥐게 함
#  - 옆으로 넓게 퍼진 머리카락·코트 자락·내민 왼팔은 바깥쪽일수록 더 좁혀 몸에 붙임
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import warp as W0m
from warp import SRC, A, H0, W0, YY, XX, sat, box, lin, down, enhance, quant, ring, despeckle, clean_strips

S = 4
CHIN = 272
CXH, CXB = 510, 520
HANDBOX = (640, 140, 835, 352)                     # 카드 + 장갑 (소매 주름은 몸에 남김)
HAND = (XX >= HANDBOX[0]) & (XX <= HANDBOX[2]) & (YY >= HANDBOX[1]) & (YY <= HANDBOX[3])
HEAD = (YY < CHIN) & ~HAND & ~((XX < 385) & (YY > 165))
BODY = ~HEAD & ~HAND
# 머리: 모자 꼭대기 7, 챙 15, 눈 22.5, 턱 27.5
hy = lin([(-10, 5 - 17 / 0.06), (7, 5), (15, 150), (22.5, 225), (27.5, CHIN), (40, CHIN + 12.5 / 0.1)])
def hxs(oy): return float(np.interp(oy, [7, 14, 17, 30], [0.112, 0.112, 0.14, 0.14]))
by = lin([(27, CHIN - 8), (27.5, CHIN), (31, 335), (40, 560), (47, 710), (54, 905), (63.9, H0)])
def bsx(oy): return float(np.interp(oy, [27.5, 30, 35, 50, 64], [0.10, 0.08, 0.06, 0.054, 0.054]))
D0 = 150                                            # 몸 가운데에서 이만큼(원본 px)까지는 그대로, 그 바깥은 좁힘
K2 = 0.42
def inv_body(u, s):
    """출력 x 오프셋 u → 원본 x 오프셋"""
    lim = s * D0
    if abs(u) <= lim: return u / s
    return np.sign(u) * (D0 + (abs(u) - lim) / (s * K2))
SC = 0.056
HAX, HAY = 43.5, 40.0                               # 뒤집은 손 상자의 '손목'(원본 HANDBOX 아래 가운데)이 놓일 자리
HMID = (HANDBOX[0] + HANDBOX[2]) / 2 + 20

def build(S):
    N = 64 * S
    out = np.zeros((N, N, 4))
    rgb = SRC[..., :3]
    parts = np.full((N, N), '', object)
    def xm_body(ox, oy):
        s = bsx(oy)
        return (CXB + inv_body(ox - 32, s), CXB + inv_body(ox + 1 / S - 32, s))
    def ym_body(oy):
        return None if oy + 1 / S < 27.5 else (by(oy), by(oy + 1 / S))
    def xm_head(ox, oy):
        return (CXH + (ox - 32) / hxs(oy), CXH + (ox + 1 / S - 32) / hxs(oy))
    def ym_head(oy):
        return None if oy > 28.5 else (hy(oy), hy(oy + 1 / S))
    def xm_hand(ox, oy):
        return (HMID + (ox - HAX) / SC, HMID + (ox + 1 / S - HAX) / SC)
    def ym_hand(oy):  # 위아래 뒤집기: 출력 아래로 갈수록 원본 위쪽
        a = HANDBOX[3] - (oy - HAY) / SC; b = HANDBOX[3] - (oy + 1 / S - HAY) / SC
        return (b, a)
    for name, mask, xm, ym in (('body', BODY, xm_body, ym_body), ('head', HEAD, xm_head, ym_head), ('hand', HAND, xm_hand, ym_hand)):
        Mk = (mask * A)
        S_PM = sat(rgb * Mk[..., None]); S_M = sat(Mk)
        L = np.zeros((N, N, 4))
        for j in range(N):
            oy = j / S
            yr = ym(oy)
            if yr is None: continue
            for i in range(N):
                ox = i / S
                xr = xm(ox, oy)
                if xr[1] <= 0 or xr[0] >= W0 or yr[1] <= 0 or yr[0] >= H0: continue
                c, n = box(S_PM, xr[0], yr[0], xr[1], yr[1])
                if c is None: continue
                a, _ = box(S_M, xr[0], yr[0], xr[1], yr[1])
                if a <= 0: continue
                L[j, i, :3] = c / a; L[j, i, 3] = a / n
        m = L[..., 3] > 0.5
        out[m, :3] = L[m, :3]; out[m, 3] = 1; parts[m] = name
    return out, parts

if __name__ == '__main__':
    hr, parts = build(S)
    np.save('hr2.npy', hr); np.save('hr2_parts.npy', parts.astype(str))
    b, p2 = down(hr, parts, S)
    e = quant(enhance(b, 0.4, 1.08, 1.04), 48)
    np.save('raw2.npy', e); np.save('parts2.npy', p2.astype(str))
    bg = Image.new('RGBA', (64, 64), (190, 190, 200, 255)); bg.alpha_composite(Image.fromarray(ring(e)))
    bg.resize((512, 512), Image.NEAREST).save('/tmp/raw2_x8.png')
    print('ok', (e[..., 3] > 0).sum())

# ── 칸마다 '가장 많은 대표색'으로 줄이는 판 (중간색으로 뭉개지거나 점이 튀지 않게) ──
def build_mode(K=22, accent=0.3, N=64, mean=False):
    st = 64 / N   # 출력 한 칸의 크기(64칸 기준 좌표)
    rgbI = Image.new('RGB', (W0, H0), (0, 0, 0))
    rgbI.paste(Image.fromarray(SRC.astype(np.uint8)), mask=Image.fromarray((A * 255).astype(np.uint8)))
    q = rgbI.quantize(K, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    IDX = np.array(q).astype(int)
    PAL = np.array(q.getpalette()[:3 * K]).reshape(-1, 3)
    LUM = PAL @ np.array([0.3, 0.59, 0.11])
    SATR = PAL.max(1) - PAL.min(1)
    ACC = (LUM > 120) | (SATR > 70)                 # 금테·흰 주름·밝은 초록·피부 = 강조색
    out = np.zeros((N, N, 4), np.uint8); parts = np.full((N, N), '', object)
    S1 = 1
    def rng(lo, hi, n):
        a = int(np.clip(np.floor(min(lo, hi)), 0, n)); b = int(np.clip(np.ceil(max(lo, hi)), 0, n))
        return a, max(b, min(n, a + 1))
    spec = []
    # 위와 같은 좌표 함수를 S=1로
    def xm_body(ox, oy):
        s = bsx(oy + st / 2); return (CXB + inv_body(ox - 32, s), CXB + inv_body(ox + st - 32, s))
    def ym_body(oy): return None if oy + st < 27.5 else (by(oy), by(oy + st))
    def xm_head(ox, oy): s = hxs(oy + st / 2); return (CXH + (ox - 32) / s, CXH + (ox + st - 32) / s)
    def ym_head(oy): return None if oy > 28 else (hy(oy), hy(oy + st))
    def xm_hand(ox, oy): return (HMID + (ox - HAX) / SC, HMID + (ox + st - HAX) / SC)
    def ym_hand(oy): return (HANDBOX[3] - (oy + st - HAY) / SC, HANDBOX[3] - (oy - HAY) / SC)
    for name, mask, xm, ym in (('body', BODY, xm_body, ym_body), ('head', HEAD, xm_head, ym_head), ('hand', HAND, xm_hand, ym_hand)):
        M = mask & (A > 0.5)
        for jy in range(N):
            oy = jy * st
            yr = ym(oy)
            if yr is None: continue
            y0, y1 = rng(yr[0], yr[1], H0)
            for jx in range(N):
                ox = jx * st
                xr = xm(ox, oy)
                if max(xr) <= 0 or min(xr) >= W0 or max(yr) <= 0 or min(yr) >= H0: continue
                x0, x1 = rng(xr[0], xr[1], W0)
                m = M[y0:y1, x0:x1]
                if m.size == 0 or m.mean() < 0.5: continue
                ii = IDX[y0:y1, x0:x1][m]
                cnt = np.bincount(ii, minlength=K).astype(float)
                k = int(cnt.argmax())
                if not ACC[k]:
                    ca = np.where(ACC, cnt, 0)
                    if ca.max() >= accent * cnt.sum(): k = int(ca.argmax())
                if mean:   # 이긴 대표색에 속한 원본 점들의 평균색 (색이 탁해지지 않게)
                    sel = (IDX[y0:y1, x0:x1] == k) & m
                    out[jy, jx, :3] = SRC[y0:y1, x0:x1, :3][sel].mean(0)
                else:
                    out[jy, jx, :3] = PAL[k]
                out[jy, jx, 3] = 255; parts[jy, jx] = name
    return out, parts
