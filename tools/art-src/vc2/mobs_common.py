# 몹 프레임을 부품으로 조립하는 도구
from px import *
from mob_pal import MOB as P

def layer(rows, w=16, h=16):
    im = blank(w, h)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ':
                continue
            c = P.get(ch)
            if c is None:
                raise KeyError('no %r in %s' % (ch, r))
            if 0 <= x < w and 0 <= y < h:
                im.putpixel((x, y), c)
    return im

def part(rows, top=0, w=16, h=16):
    """rows를 top줄부터 그린 w x h 조각"""
    return layer([''] * top + rows, w, h)

def compose(w, h, *items):
    """items: (조각, dx, dy) — 앞의 것이 뒤에 그려짐"""
    out = blank(w, h)
    for it in items:
        if it is None:
            continue
        im, dx, dy = it
        out.alpha_composite(im, (0, 0)) if (dx, dy) == (0, 0) else None
        if (dx, dy) != (0, 0):
            tmp = blank(w, h)
            tmp.paste(im, (dx, dy), im)
            out.alpha_composite(tmp)
    return out

def preview(frames_by_anim, path, w, h, scale=8, bg=(58, 54, 64, 255)):
    from PIL import ImageDraw
    rows = []
    maxn = max(len(f) for _, f in frames_by_anim)
    W = maxn * (w * scale + 4) + 4
    H = len(frames_by_anim) * (h * scale + 16) + 4
    out = Image.new('RGBA', (W, H), (24, 22, 28, 255))
    d = ImageDraw.Draw(out)
    for r, (name, frames) in enumerate(frames_by_anim):
        y = r * (h * scale + 16) + 14
        d.text((4, y - 12), name, fill=(220, 220, 220, 255))
        for i, f in enumerate(frames):
            b = Image.new('RGBA', (w, h), bg)
            b.alpha_composite(f)
            out.alpha_composite(zoom(b, scale), (4 + i * (w * scale + 4), y))
    out.save(path)

def check(rows, w):
    for r in rows:
        assert len(r) == w, (len(r), r)
