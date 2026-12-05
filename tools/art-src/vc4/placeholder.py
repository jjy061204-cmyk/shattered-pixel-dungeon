# 아직 안 그린 그림은 예전 16칸 시트를 2배로 키워 임시로 씀
from PIL import Image
from hd import zoom
from build4 import blank, crop
C3 = Image.open('/home/claude/work/vc3/c3_sheet.png').convert('RGBA')
def t16(i):
    return C3.crop(((i % 16) * 16, (i // 16) * 16, (i % 16) * 16 + 16, (i // 16) * 16 + 16))
def t(i):
    return zoom(t16(i), 2)
def obj(raised_i, over_i):
    out = blank(32, 64)
    out.alpha_composite(t(over_i), (0, 0)); out.alpha_composite(t(raised_i), (0, 32))
    return out
def door(raised_i, over_i):
    out = blank(32, 40)
    out.alpha_composite(crop(t(over_i), 0, 24, 32, 8), (0, 0)); out.alpha_composite(t(raised_i), (0, 8))
    return out
