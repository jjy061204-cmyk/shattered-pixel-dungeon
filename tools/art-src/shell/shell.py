# 수호의 반지: 영웅을 한 겹 크게 감싸는 반투명 마법 갑옷 (16x19 칸, 영웅 12x15 프레임과 같은 순서)
from PIL import Image
S = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
FW, FH, M = 16, 19, 2

PAL = {
    # 어두운 선, 판 몸통, 밝은 면, 위·왼쪽 테두리, 아래·오른쪽 테두리, 투구 눈
    'none':   [(30, 80, 200), (70, 150, 245), (185, 230, 255), (150, 215, 255), (50, 110, 225), (235, 255, 255)],
    'fire':   [(170, 50, 20), (240, 120, 40), (255, 215, 140), (255, 190, 110), (200, 70, 30), (255, 250, 210)],
    'frost':  [(70, 140, 200), (150, 215, 245), (235, 250, 255), (215, 245, 255), (100, 170, 225), (255, 255, 255)],
    'charge': [(90, 50, 200), (160, 110, 255), (235, 210, 255), (205, 170, 255), (110, 70, 220), (255, 250, 180)],
    'mirror': [(110, 120, 150), (185, 195, 225), (245, 248, 255), (235, 240, 255), (130, 140, 175), (255, 255, 255)],
}
A_LINE, A_BODY, A_HI, A_RIM, A_RIMD, A_EYE = 105, 50, 125, 225, 185, 220

def lum(p): return 0.3*p[0] + 0.59*p[1] + 0.11*p[2]

def frame(src, pal):
    w, h = 12, 15
    m = {(x+M, y+M): src[x, y] for y in range(h) for x in range(w) if src[x, y][3] > 0}
    d = set(m)
    for (x, y) in list(m):
        for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            d.add(q)
    out = {}
    for (x, y) in d:
        nb = [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        edge = [q not in d for q in nb]
        if any(edge):
            # 빛은 왼쪽 위에서
            lit = edge[1] or edge[3]
            c, a = (pal[3], A_RIM) if lit and not (edge[0] or edge[2]) else (pal[4], A_RIMD)
            if lit and (edge[0] or edge[2]): c, a = pal[3], A_RIM
            out[(x, y)] = c + (a,)
            continue
        p = m.get((x, y))
        if p is None:
            out[(x, y)] = pal[1] + (A_BODY,); continue
        L = lum(p)
        if p[1] > p[0] + 40 and p[2] > 150:        # 원래 갑옷의 청록 눈·룬
            out[(x, y)] = pal[5] + (A_EYE,)
        elif L < 70:
            out[(x, y)] = pal[0] + (A_LINE,)
        elif L > 170:
            out[(x, y)] = pal[2] + (A_HI,)
        else:
            out[(x, y)] = pal[1] + (A_BODY,)
    return out

def build(key):
    suit = Image.open(S + 'rune_aegis_hero.png').convert('RGBA')
    n = suit.width // 12
    sheet = Image.new('RGBA', (FW*n, FH), (0, 0, 0, 0))
    for i in range(n):
        src = suit.crop((i*12, 0, i*12+12, 15)).load()
        for (x, y), c in frame(src, PAL[key]).items():
            if 0 <= x < FW and 0 <= y < FH:
                sheet.putpixel((i*FW + x, y), c)
    return sheet

if __name__ == '__main__':
    import sys
    sheets = {k: build(k) for k in PAL}
    for k, im in sheets.items():
        im.save('shell_%s.png' % k)
    # 미리보기: 여러 영웅 위에 겹침
    heroes = ['warrior', 'mage', 'huntress', 'collector']
    frames = [0, 1, 2, 4, 13, 14, 15, 19]
    sc = 8
    pv = Image.new('RGBA', ((FW+2)*len(frames)*len(heroes), (FH+2)*len(PAL)), (52, 46, 40, 255))
    for r, k in enumerate(PAL):
        for hi, hn in enumerate(heroes):
            hs = Image.open(S + hn + '.png').convert('RGBA')
            for fi, f in enumerate(frames):
                ox = (hi*len(frames) + fi)*(FW+2) + 1; oy = r*(FH+2) + 1
                fr = hs.crop((f*12, 0, f*12+12, 15))
                pv.alpha_composite(fr, (ox+M, oy+M))
                sh = sheets[k].crop((f*FW, 0, f*FW+FW, FH))
                pv.alpha_composite(sh, (ox, oy))
    pv.resize((pv.width*5, pv.height*5), Image.NEAREST).save('preview.png')
