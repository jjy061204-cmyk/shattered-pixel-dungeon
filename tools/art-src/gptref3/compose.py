# 장면 조립 도우미: 타일 번호로 직접 쌓음 (게임과 같은 층 순서: 바닥 → 사물 아래칸 → 사물 윗칸/벽 위 층)
from PIL import Image
class Sheet:
    def __init__(s, path, ts):
        s.im = Image.open(path).convert('RGBA'); s.ts = ts; s.cols = s.im.width // ts
    def t(s, i):
        ts = s.ts; return s.im.crop(((i % s.cols) * ts, (i // s.cols) * ts, (i % s.cols) * ts + ts, (i // s.cols) * ts + ts))
def scene(sheet, w, h, base, top=None, objs=None):
    """base/top: dict (x,y)->index. objs: list of (x,y,low,up) — low at (x,y), up at (x,y-1) above everything"""
    ts = sheet.ts
    im = Image.new('RGBA', (w * ts, h * ts), (0, 0, 0, 255))
    for (x, y), i in base.items():
        im.alpha_composite(sheet.t(i), (x * ts, y * ts))
    for (x, y, lo, up) in (objs or []):
        im.alpha_composite(sheet.t(lo), (x * ts, y * ts))
    for (x, y), i in (top or {}).items():
        im.alpha_composite(sheet.t(i), (x * ts, y * ts))
    for (x, y, lo, up) in (objs or []):
        if up is not None and y > 0: im.alpha_composite(sheet.t(up), (x * ts, (y - 1) * ts))
    return im
