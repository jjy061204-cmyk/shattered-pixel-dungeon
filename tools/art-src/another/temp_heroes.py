# 임시 그림 (12-25): 사용자가 갇힌 대마법사 그림을 정하기 전까지 씀 — 원작 마법사 도트의 빛깔만 바꾸고 작은 것만 덧그림
#  sprites/archmage.png (16x17 칸 20장 x 2줄: 갇힘 / 풀려남). 기사단장은 knight_px.py, 마도사는 magus_px.py
import os, sys, colorsys
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
op = lambda n: Image.open(os.path.join(D, n)).convert('RGBA')
def hsv(c): return colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
def rgb(h, s, v): return tuple(int(round(k * 255)) for k in colorsys.hsv_to_rgb(h % 1, min(1, max(0, s)), min(1, max(0, v)))) + (255,)
def lerp(ramp, t):
    t = max(0, min(.999, t)) * (len(ramp) - 1); i = int(t); f = t - i
    return tuple(int(a + (b - a) * f) for a, b in zip(ramp[i], ramp[i + 1])) + (255,)

TEAL = [(8, 40, 42), (20, 84, 80), (40, 134, 122), (110, 196, 178)]
IRON = [(24, 26, 36), (62, 68, 84), (104, 112, 132), (176, 186, 204)]
NAVY = [(10, 18, 52), (26, 46, 110), (52, 84, 172), (120, 158, 230)]
IVORY = [(84, 70, 60), (156, 140, 120), (214, 202, 176), (252, 246, 226)]
PURP = [(26, 12, 32), (62, 30, 66), (100, 54, 100), (154, 100, 146)]
RAG = [(40, 32, 36), (84, 70, 74), (128, 112, 110), (176, 160, 150)]

def head_bottom(im, fx, fy):
    """눈(짙은 두 점) 줄 — 못 찾으면 None"""
    for y in range(3, 10):
        xs = [x for x in range(12) if im.getpixel((fx + x, fy + y))[3] and max(im.getpixel((fx + x, fy + y))[:3]) < 24]
        if 1 <= len(xs) <= 3: return y, xs
    return None

def archmage():
    src = op('mage.png'); o = Image.new('RGBA', (320, 34))
    for row in range(2):
        for f in range(20):
            ox, oy = f * 16 + 2, row * 17 + 2
            fr = src.crop((f * 12, 15, f * 12 + 12, 30)); e = head_bottom(fr, 0, 0)
            for y in range(15):
                for x in range(12):
                    c = fr.getpixel((x, y))
                    if not c[3]: continue
                    h, s, v = hsv(c); body = e and y > e[0] + 3 or not e and y > 8
                    if 8 <= f <= 12: body = False
                    if body:
                        if s > .45 and (.5 < h < .72 or h > .93 or h < .02): c = lerp(PURP, v)
                        elif s < .25: c = lerp(RAG if (x * 7 + y * 3) % 5 == 0 else PURP, v * .8)
                    o.putpixel((ox + x, oy + y), c)
            if e:                                     # 가슴까지 내려오는 흰 수염
                ey, xs = e; cx = (min(xs) + max(xs)) // 2 + (1 if len(xs) > 1 else 0)
                for k, (w0, w1) in enumerate(((-2, 2), (-2, 2), (-1, 2), (-1, 1), (0, 1), (0, 0))):
                    for x in range(cx + w0, cx + w1 + 1):
                        y = ey + 2 + k
                        if 0 <= x < 12 and y < 14 and fr.getpixel((x, min(14, y)))[3]:
                            t = (236, 238, 244) if x < cx + w1 and k < 4 else (176, 182, 196)
                            if k == 0 and x == cx: t = (150, 92, 72)
                            o.putpixel((ox + x, oy + y), t + (255,))
            if 8 <= f <= 12: continue
            g1, g2 = (92, 96, 110, 255), (156, 162, 178, 255)
            if row == 0:                              # 쇠고랑과 늘어진 사슬
                for x in (0, 1, 2): o.putpixel((ox + x, oy + 10), g2 if x == 1 else g1)
                for k in range(4): o.putpixel((ox - 1 - (k % 2), oy + 11 + k), g1 if k % 2 else g2)
                for x in (9, 10): o.putpixel((ox + x, oy + 10), g2 if x == 9 else g1)
                for k in range(4): o.putpixel((ox + 11 + (k % 2), oy + 11 + k), g1 if k % 2 else g2)
            else:                                     # 풀려남: 끊어진 고랑, 등 뒤 부서진 서클의 빛 조각
                o.putpixel((ox + 1, oy + 10), g2); o.putpixel((ox + 10, oy + 10), g2)
                b1, b2 = (110, 196, 255, 255), (52, 120, 214, 255)
                sh = f % 2
                for i, (x, y) in enumerate(((-2, 5), (-2, 6), (-1, 3), (0, 1), (13, 4), (13, 5), (12, 2), (-1, 9), (13, 8))):
                    yy = oy + y - (sh if i % 3 == 0 else 0)
                    if 0 <= ox + x < 320 and not o.getpixel((ox + x, yy))[3]: o.putpixel((ox + x, yy), b1 if (i + sh) % 2 else b2)
    return o

def main():
    a = archmage(); a.save(os.path.join(D, 'archmage.png'))
    if len(sys.argv) > 1: a.resize((1600, 170), 0).save(sys.argv[1])
main()
