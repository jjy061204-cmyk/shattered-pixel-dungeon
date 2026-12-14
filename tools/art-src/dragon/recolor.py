# 고룡의 둥지: 원작 악마의 전당 타일 시트를 흰 대리석·금으로 다시 칠하는 공용 함수
import colorsys
from PIL import Image

# 흰 대리석 단계 (어두운 → 밝은)
MARBLE = [(46, 40, 44), (92, 82, 80), (138, 126, 116), (178, 168, 154), (212, 204, 190), (234, 228, 216), (250, 247, 238)]
# 금 단계
GOLD = [(70, 44, 22), (120, 78, 28), (170, 118, 40), (214, 162, 58), (240, 200, 92), (255, 232, 150), (255, 248, 214)]

def lum(c):
    r, g, b = c[:3]
    return 0.299 * r + 0.587 * g + 0.114 * b

def ramp(pal, t):
    t = max(0.0, min(1.0, t))
    i = t * (len(pal) - 1)
    return pal[int(round(i))]

def recolor_px(c, bright=1.0, contrast=1.0):
    r, g, b, a = c
    if a == 0: return c
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    L = lum(c) / 255
    # 아주 어두운 칸(벽 안쪽 어둠)은 그대로 어둡게
    if L < 0.06: return (24, 20, 26, a)
    t = min(1, max(0, (L - 0.10) / 0.62 * contrast * bright + 0.12))
    warm = (h < 0.12 or h > 0.92)
    if s > 0.62 and warm and v > 0.35:          # 붉은·주황 (용암 금, 불꽃) → 금
        return ramp(GOLD, min(1, t * 0.9 + 0.08)) + (a,)
    if s > 0.35 and not warm:                    # 다른 색 (스테인드글라스·자물쇠·이끼) → 그대로 두되 조금 밝게
        return (min(255, int(r * 1.05)), min(255, int(g * 1.05)), min(255, int(b * 1.05)), a)
    return ramp(MARBLE, t) + (a,)

def recolor(im, **kw):
    im = im.convert('RGBA')
    out = im.copy(); p = out.load(); q = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p[x, y] = recolor_px(q[x, y], **kw)
    return out

# ───── 12-15 2판: 원작 명암 구조를 그대로 살리는 매끄러운 다시 칠하기 ─────
# 단계로 끊지 않고 밝기를 이어서 옮겨, 원작 픽셀 덩어리가 뭉개지지 않게 함.
# 바닥은 벽보다 어둡게(원작처럼), 벽은 밝은 대리석. 원작의 붉은 용암 균열은 금맥으로.
STONE = [(30, 25, 28), (74, 64, 60), (124, 110, 98), (164, 150, 132), (198, 187, 168), (228, 219, 202), (248, 244, 234)]

def grad(pal, t):
    t = max(0.0, min(1.0, t)) * (len(pal) - 1)
    i = min(len(pal) - 2, int(t)); f = t - i
    a, b = pal[i], pal[i + 1]
    return tuple(int(round(a[k] + (b[k] - a[k]) * f)) for k in range(3))

def smooth_px(c, lo, hi, gold_lo=0.25, Lmin=0.0, Lmax=0.82):
    """원작 밝기 L(0~1)을 [lo, hi] 구간으로 옮김. lo·hi는 STONE 기울기 위의 자리"""
    r, g, b, a = c
    if a == 0: return c
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    L = lum(c) / 255
    if L < 0.035: return (22, 18, 22, a)                       # 벽 위 어둠은 원작처럼 거의 검정
    warm = (h < 0.13 or h > 0.92)
    if s > 0.62 and warm and v > 0.3:                          # 붉은 균열·불꽃 → 금
        return grad(GOLD, gold_lo + v * 0.7) + (a,)
    if s > 0.3 and not warm:                                    # 스테인드글라스·자물쇠·이끼 색은 그대로
        return c
    t = lo + (hi - lo) * max(0.0, min(1.0, (L - Lmin) / (Lmax - Lmin)))
    return grad(STONE, t) + (a,)

def smooth(im, lo, hi, box=None, **kw):
    im = im.convert('RGBA'); p = im.load()
    x0, y0, x1, y1 = box or (0, 0, im.width, im.height)
    for y in range(y0, y1):
        for x in range(x0, x1):
            p[x, y] = smooth_px(p[x, y], lo, hi, **kw)
    return im
