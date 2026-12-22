# 『이차원 소환서』 창(WndSummonBook) 확인 그림 — 배치 수치는 자바와 같게. python3 mock_book.py 출력.png
import os, sys, re
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets')
UI = Image.open(os.path.join(A, 'interfaces/summon_ui.png')).convert('RGBA'); IT = Image.open(os.path.join(A, 'sprites/items.png')).convert('RGBA')
J = open(os.path.join(A, '..', 'java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java')).read()
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; K = 7
F = lambda s: ImageFont.truetype(FONT, int(s*K*.92))
COL = ['#6A6A80', '#8C8CA0', '#54B070', '#4C90E0', '#A868E8', '#F0B840']
def nine(src, w, h, m):
    out = Image.new('RGBA', (w, h)); sw, sh = src.size
    for a, b, c, d in ((0, m, 0, m), (m, sw-m, m, w-m), (sw-m, sw, w-m, w)):
        for e, f, g, i in ((0, m, 0, m), (m, sh-m, m, h-m), (sh-m, sh, h-m, h)):
            out.paste(src.crop((a, e, b, f)).resize((d-c, i-g), 0), (c, g))
    return out
def main(path, land=False):
    cols, rows, C = (8, 2, 30) if land else (4, 5, 30); W = cols*C
    H = 19+14+rows*C+4+18 if land else 19+14+rows*C+4+20+16+15
    im = nine(UI.crop((16, 0, 48, 32)), W+18, H+18, 9).resize(((W+18)*K, (H+18)*K), 0); d = ImageDraw.Draw(im)
    X = lambda v: int((v+9)*K)
    def txt(x, y, s, sz, col='#fff', al='l'):
        f = F(sz); w = f.getlength(s)/K
        if al == 'r': x -= w
        if al == 'c': x -= w/2
        d.text((X(x), X(y)-sz*K*.28), s, font=f, fill=col, stroke_width=K//4, stroke_fill='#000')
    def rect(x, y, w, h, c): d.rectangle((X(x), X(y), X(x+w)-1, X(y+h)-1), fill=c)
    def img(i, x, y, w, h): im.alpha_composite(i.resize((max(1, int(w*K)), max(1, int(h*K))), Image.NEAREST), (X(x), X(y)))
    item = lambda c, r: IT.crop((c*16, r*16, c*16+16, r*16+16))
    img(item(5, 52), 0, 0, 16, 16); txt(18, 0, '이차원 소환서', 9, '#FFFF44'); txt(18, 10, '나와 있음 2/2 · 능력치 +0%', 6, '#B8C4F0'); txt(W, 10 if land else 1, '79마리', 7, '#fff', 'r')
    y = 19; cw = (W-5)/6
    for i, s in enumerate((0, 5, 4, 3, 2, 1)):
        x = i*(cw+1); rect(x, y, cw, 12, '#4A4698' if i == 0 else '#1C1A38'); rect(x, y+11, cw, 1, '#B0C4F6' if s == 0 else COL[s])
        if s: txt(x+cw/2-3, y+2.5, str(s), 6, '#fff', 'c'); img(UI.crop((48, 8, 53, 13)), x+cw/2+1, y+3, 5, 5)
        else: txt(x+cw/2, y+2.5, '전체', 6, '#fff', 'c')
    y += 14; rect(-1, y-1, W+2, rows*C+2, '#0A0818')
    L = [('legend_garon', 5, 3), ('legend_elysia', 5, 1), ('legend_kael', 5, 1), ('mermaid', 4, 2), ('siren', 4, 2), ('harpy', 4, 1), ('griffin', 4, 1), ('minotaur', 4, 12), ('unicorn', 4, 1), ('dullahan', 4, 1), ('monolith_golem', 4, 1), ('griffin', 4, 1), ('harpy', 4, 1), ('rock_golem', 3, 2), ('orc_warrior', 3, 2), ('elf_archer', 3, 2), ('centaur', 3, 1), ('salamander', 3, 1), ('dark_elf', 3, 1), ('gray_wolf', 2, 1)]
    for i, (n, st, lv) in enumerate(L[:cols*rows]):
        x, yy = (i % cols)*C, y+(i//cols)*C
        rect(x, yy, C, C, '#2C2A50' if (i % cols+i//cols) % 2 == 0 else '#232142'); rect(x+1, yy+C-2, C-2, 1, COL[st])
        s = Image.open(os.path.join(A, 'sprites/summons', n+'.png')).convert('RGBA'); m = re.search(r'"sprites/summons/%s\.png", ([\d, ]+)' % n, J); v = [int(q) for q in m.group(1).split(',')]
        w, h = (v[0], v[1]) if len(v) > 1 else (v[0], v[0]); k = 22/max(v[2], v[3]) if len(v) == 4 else 22/max(w, h)
        if k >= 1: k = int(k)
        img(s.crop((0, 0, w, h)), x+(C-w*k)/2, yy+C-4-h*k, w*k, h*k)
        if i < 2:
            for r in ((x, yy, C, 1), (x, yy+C-1, C, 1), (x, yy, 1, C), (x+C-1, yy, 1, C)): rect(*r, '#9CF0A0')
        for q in range(st): img(UI.crop((48, 8, 53, 13)), x+2+q*4, yy+1, 5, 5)
        txt(x+C-2, yy+C-11, str(lv), 7, '#E0E8FF', 'r')
    y += rows*C+4; cry = W/2-2 if land else W; sw = (cry-3)/4
    for st, n in ((1, 19), (2, 39), (3, 21), (4, 17)):
        x = (st-1)*(sw+1); rect(x, y, sw, 18, '#1C1A38'); rect(x, y+17, sw, 1, COL[st]); img(item(5+st, 52), x+1, y+1, 16, 16); txt(x+16+(sw-17)/2, y+5, str(n), 6, '#9CF0A0' if st < 4 else '#fff', 'c')
    bx, bw = (W/2+1, W/2-1) if land else (0, W)
    if not land: y += 20
    h = 18 if land else 16; a = int(bw*.58-1); b = nine(UI.crop((0, 16, 8, 24)), a, h, 3); img(b, bx, y, a, h); b = nine(UI.crop((0, 16, 8, 24)), int(bw-a-2), h, 3); img(b, bx+a+2, y, int(bw-a-2), h)
    txt(bx+a/2, y+4, '소환 (478장)', 7, '#FFFF44', 'c'); txt(bx+a+2+(bw-a-2)/2, y+4, '역소환', 7, '#A0C8FF', 'c')
    if not land: txt(W/2, y+19, '1 / 4', 7, '#fff', 'c'); txt(6, y+19, '<', 7); txt(W-10, y+19, '>', 7)
    im.save(path); print(im.size)
if __name__ == '__main__': main(sys.argv[1], 'land' in sys.argv)
