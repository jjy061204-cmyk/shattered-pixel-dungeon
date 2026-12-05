# 정령사 64x64 도트 v5: 원본을 줄인 도트를 바탕으로, 뭉개진 얼굴·목깃·가슴께만 원본 생김새대로 한 칸씩 다시 찍고
# 치마의 외톨이 점만 살짝 정리 (드릴 머리·전체 색감은 원본 그대로)
import numpy as np, cv2
from PIL import Image
F = 64
fr = np.array(Image.open('/home/claude/work/elem3/f60.png')).astype(np.int32)
A = fr[..., 3] > 0

def despeckle(fr, region, thr=100, need=7):
    out = fr.copy()
    for y in range(1, F-1):
        for x in range(1, F-1):
            if not A[y, x] or not region[y, x]: continue
            nb = [fr[y+dy, x+dx, :3] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy) and A[y+dy, x+dx]]
            if len(nb) < 8: continue
            nb = np.array(nb); d = np.abs(nb - fr[y, x, :3]).sum(1)
            if (d > thr).sum() >= need:
                med = np.median(nb, 0)
                if np.abs(nb - med).sum(1).mean() < thr*0.85: out[y, x, :3] = med
    return out
skirt = np.zeros((F, F), bool); skirt[33:63, 14:52] = True
yy, xx = np.mgrid[0:F, 0:F]
drill = ((xx < 23) & (yy < 46)) | ((xx > 44) & (yy < 44))
fr = despeckle(fr, skirt & ~drill)
fr = despeckle(fr, skirt & ~drill, thr=80, need=6)

C = {
    'o': (46, 24, 30), 'D': (92, 84, 58), 'd': (124, 116, 82), 'g': (158, 150, 106), 'G': (196, 188, 142),
    'W': (252, 246, 242), 'w': (236, 220, 218), 'P': (206, 174, 178), 'p': (246, 208, 200),
    'E': (40, 160, 96), 'e': (150, 236, 170),
    # 얼굴
    's': (251, 232, 224), 's2': None, 'l': (255, 244, 238), 'f': (238, 204, 196), 'F': (220, 172, 168), 'b': (242, 178, 180),
    'L': (52, 22, 32), 'k': (34, 84, 58), 'i': (70, 140, 90), 'q': (126, 190, 122), 'v': (196, 234, 196),
    'm': (160, 52, 70), 'n': (228, 120, 134),
}
# x 24..45 (22칸), '.' = 원래대로
MAP = {
    24: "...wWwoDDooooDDoWw....",
    25: "..wWwPdDdgGeGgdWwP....",
    26: ".DgGGgDdgdgEgdWWwP....",
    27: "odGGgdddgdWWwPwWWP....",
    28: "odGggdddgdwWWwPWwP....",
    29: "odggdDDggdPwWWwppP....",
    30: ".PwWwPddgdWPwWwpP.....",
    31: ".wPwPoddgdgGeGgWw.....",
    32: ".dggdDdgdgGgEgGwW.....",
}
FACE = {}
def put(x, y, ch): FACE[(x, y)] = ch
for x in (30, 31, 32, 33, 34, 35): put(x, 17, 'f')
for x in (36, 37, 38): put(x, 17, 'L')
for x in (30, 31, 32): put(x, 18, 'L')
for x in (33, 34, 35): put(x, 18, 's')
put(36, 18, 'v'); put(37, 18, 'k'); put(38, 18, 'k'); put(39, 18, 'L')
put(29, 19, 'L'); put(30, 19, 'v'); put(31, 19, 'k'); put(32, 19, 'k')
put(33, 19, 's'); put(34, 19, 'l'); put(35, 19, 's'); put(36, 19, 'i'); put(37, 19, 'q'); put(38, 19, 's'); put(39, 19, 'f')
put(30, 20, 'i'); put(31, 20, 'q')
for x, ch in zip(range(32, 40), 'sllssbbf'): put(x, 20, ch)
for x, ch in zip(range(30, 39), 'fbbsmnssf'): put(x, 21, ch)
for x, ch in zip(range(31, 39), 'fssssssf'): put(x, 22, ch)
for x, ch in zip(range(32, 38), 'Ffff fF'.replace(' ', '')): put(x, 23, ch)
for (x, y), ch in FACE.items():
    fr[y, x, :3] = C[ch]; fr[y, x, 3] = 255
for y, row in MAP.items():
    assert len(row) == 22, (y, len(row))
    for i, ch in enumerate(row):
        if ch in C:
            fr[y, 24 + i, :3] = C[ch]; fr[y, 24 + i, 3] = 255
fr = fr.astype(np.uint8)
lum = fr[..., 0]*0.3 + fr[..., 1]*0.59 + fr[..., 2]*0.11
A2 = fr[..., 3] > 0
edge = A2 & (cv2.erode(A2.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) == 0)
fr[edge & (lum < 62)] = 0
Image.fromarray(fr).save('elem64_base.png')

def view(f, fn):
    a = f[..., 3] > 0
    ring = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
    v = f.copy(); v[ring] = (16, 10, 18, 255)
    bg = Image.new('RGBA', (F, F), (61, 59, 72, 255)); bg.alpha_composite(Image.fromarray(v))
    s = Image.new('RGBA', (640 + 138, 640), (61, 59, 72, 255)); s.paste(bg.resize((640, 640), Image.NEAREST), (0, 0))
    s.paste(bg.resize((128, 128), Image.NEAREST), (650, 0)); s.paste(bg, (650, 140)); s.save(fn)
view(fr, 'base_view.png')
from PIL import ImageDraw
c = Image.fromarray(fr).crop((20, 12, 48, 36)); bg = Image.new('RGBA', c.size, (61, 59, 72, 255)); bg.alpha_composite(c)
Z = 22; b = bg.resize((c.width*Z, c.height*Z), Image.NEAREST); d = ImageDraw.Draw(b)
for i in range(c.width): d.text((i*Z + 2, 1), str(20 + i), fill=(255, 255, 0))
for j in range(c.height): d.text((1, j*Z + 2), str(12 + j), fill=(0, 255, 255))
b.save('upper_zoom.png')
