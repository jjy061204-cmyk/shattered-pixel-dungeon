# 5성 전용 창(WndLegend) 확인용 그림 — 게임 화면 3배 크기로 테두리·문장·그림·대사·배경 이야기·단추를 흉내
import os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import msgs_legends as ML
A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets')
UI = Image.open(os.path.join(A, 'interfaces', 'legend_ui.png')).convert('RGBA')
ORDER = ['astrea', 'lunaris', 'elysia', 'garon', 'silphina', 'barkan', 'kael', 'freya']
NAMES = {'astrea': '검성 아스트레아', 'lunaris': '별빛 마녀 루나리스', 'elysia': '성녀 엘리시아', 'garon': '용사냥꾼 가론',
         'silphina': '폭풍 궁수 실피나', 'barkan': '철벽 기사 바르칸', 'kael': '그림자 암살자 카엘', 'freya': '얼음 공주 프레야'}
NC = [0xF0D27A, 0xE6C8FF, 0xFFE9A0, 0xFF8A7A, 0xA8E68C, 0xBFD4FF, 0xD7A8FF, 0xC8F0FF]
BC = [0x161C30, 0x1A1030, 0x2A2214, 0x221616, 0x12221A, 0x101A32, 0x0E0A18, 0x0E1C34]
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'

def rgb(h): return ((h >> 16) & 255, (h >> 8) & 255, h & 255)

def nine(i, w, h, k):
    src = UI.crop((i * 32, 0, i * 32 + 32, 32)); m = 9
    out = Image.new('RGBA', (w, h))
    parts = [(0, 0, m, m), (m, 0, 32 - m, m), (32 - m, 0, 32, m), (0, m, m, 32 - m), (m, m, 32 - m, 32 - m), (32 - m, m, 32, 32 - m), (0, 32 - m, m, 32), (m, 32 - m, 32 - m, 32), (32 - m, 32 - m, 32, 32)]
    xs = [0, m, w - m, w]; ys = [0, m, h - m, h]
    for j, (a, b, c, d) in enumerate(parts):
        cx, cy = j % 3, j // 3
        piece = src.crop((a, b, c, d)).resize((xs[cx + 1] - xs[cx], ys[cy + 1] - ys[cy]), Image.NEAREST)
        out.alpha_composite(piece, (xs[cx], ys[cy]))
    return out.resize((w * k, h * k), Image.NEAREST)

def mock(name, out, k=3, W=130):
    i = ORDER.index(name)
    d = ML.KO[name]
    f9 = ImageFont.truetype(FONT, 9 * k); f6 = ImageFont.truetype(FONT, 6 * k); f7 = ImageFont.truetype(FONT, 7 * k)
    def wrap(t, f, w):
        lines = []
        for para in t.split('\n'):
            cur = ''
            for ch in para:
                if f.getlength(cur + ch) > w * k: lines.append(cur); cur = ch
                else: cur += ch
            lines.append(cur)
        return lines
    lore = wrap(d['lore'], f6, W); say = wrap('“' + d['interact'][0] + '”', f7, W)
    H = 19 + 4 + 66 + 4 + 30 + 6 + 10 + len(lore) * 8 + 6 + 18
    img = nine(i, W + 18, H + 18, k)
    dr = ImageDraw.Draw(img)
    ox, oy = 9 * k, 9 * k
    em = UI.crop((i * 32 + 8, 32, i * 32 + 24, 48)).resize((16 * k, 16 * k), Image.NEAREST)
    img.alpha_composite(em, (ox, oy))
    dr.text((ox + 19 * k, oy - 2 * k), NAMES[name], font=f9, fill=rgb(NC[i]))
    dr.text((ox + 19 * k, oy + 10 * k), d['title'], font=f6, fill=(176, 176, 176))
    y = 23
    dr.rectangle([ox, oy + y * k, ox + W * k - 1, oy + (y + 66) * k - 1], fill=rgb(BC[i]))
    dr.rectangle([ox, oy + (y + 65) * k, ox + W * k - 1, oy + (y + 66) * k - 1], fill=rgb(NC[i]))
    sp = Image.open(os.path.join(A, 'sprites', 'summons', 'legend_%s.png' % name)).convert('RGBA').crop((0, 0, 48, 48))
    s = 60 / 48
    sp = sp.resize((int(48 * s * k), int(48 * s * k)), Image.NEAREST)
    img.alpha_composite(sp, (ox + (W * k - sp.width) // 2, oy + (y + 63) * k - sp.height))
    y += 70
    for j, l in enumerate(say):
        w = f7.getlength(l)
        dr.text((ox + (W * k - w) / 2, oy + (y + j * 9) * k), l, font=f7, fill=rgb(NC[i]))
    y += 36
    dr.text((ox, oy + y * k), '배경', font=f7, fill=rgb(NC[i])); y += 10
    for j, l in enumerate(lore):
        dr.text((ox, oy + (y + j * 8) * k), l, font=f6, fill=(230, 230, 230))
    y += len(lore) * 8 + 6
    for bx, t in ((0, '말 걸기'), ((W + 2) // 2, '닫기')):
        bw = (W - 2) // 2
        dr.rectangle([ox + bx * k, oy + y * k, ox + (bx + bw) * k, oy + (y + 18) * k], fill=(92, 60, 52), outline=(40, 24, 20))
        tw = f7.getlength(t)
        dr.text((ox + bx * k + (bw * k - tw) / 2, oy + (y + 4) * k), t, font=f7, fill=rgb(NC[i]) if bx == 0 else (255, 255, 255))
    img.save(out)

if __name__ == '__main__':
    names = sys.argv[2:] or ORDER
    ims = []
    for n in names:
        p = '/tmp/mock_%s.png' % n; mock(n, p); ims.append(Image.open(p))
    W = sum(im.width for im in ims) + 10 * (len(ims) + 1); H = max(im.height for im in ims) + 20
    sheet = Image.new('RGBA', (W, H), (30, 28, 34, 255)); x = 10
    for im in ims: sheet.alpha_composite(im, (x, 10)); x += im.width + 10
    sheet.save(sys.argv[1])
