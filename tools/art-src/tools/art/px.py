# 픽셀 그림 도구: 팔레트 문자로 그린 ASCII 그림을 이미지로
from PIL import Image

def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

class Pal(dict):
    def __init__(self, d):
        super().__init__()
        for k, v in d.items():
            self[k] = None if v is None else (hexc(v) if isinstance(v, str) else v)

def img(rows, pal, w=None, h=None):
    """ASCII 그림 -> RGBA 이미지. '.'과 ' '는 투명"""
    h = h or len(rows)
    w = w or max(len(r) for r in rows)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ':
                continue
            c = pal.get(ch)
            if c is None:
                raise KeyError('palette has no %r (row %d: %s)' % (ch, y, r))
            px[x, y] = c
    return im

def over(base, top, x=0, y=0):
    """top을 base 위에 덮어 그림 (불투명 픽셀만)"""
    out = base.copy()
    out.alpha_composite(top, (x, y))
    return out

def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)

def crop(im, x, y, w, h):
    return im.crop((x, y, x + w, y + h))

def blank(w=16, h=16):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))

def solid(c, w=16, h=16):
    return Image.new('RGBA', (w, h), c)

def flip(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)

def zoom(im, s):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)

def sheet(frames, cols=None, bg=None):
    cols = cols or len(frames)
    w = max(f.width for f in frames); h = max(f.height for f in frames)
    rows = (len(frames) + cols - 1) // cols
    out = Image.new('RGBA', (cols * w, rows * h), bg or (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.alpha_composite(f, ((i % cols) * w, (i // cols) * h))
    return out
