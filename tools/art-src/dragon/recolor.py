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
