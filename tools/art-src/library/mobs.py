# 거대한 도서관의 몬스터와 보스 '잠식된 도서관장'(12-29) — 원작 굵기(1배) 글자 격자 도트.
#  python3 mobs.py [write] [확인.png]
import os, sys
from PIL import Image
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/sprites/')
P = {# 사서 예복 (짙은 녹청)·황동
     'a': (14, 28, 32), 'g': (24, 50, 52), 'G': (38, 80, 78), 'l': (64, 122, 112), 'z': (112, 72, 28), 'y': (190, 134, 48), 'Y': (248, 208, 104),
     # 살·수염
     's': (150, 108, 88), 'S': (206, 162, 130), 'T': (234, 198, 166), 'w': (164, 160, 166), 'W': (222, 220, 220), 'X': (250, 248, 244), 'k': (16, 12, 20),
     # 잠식 (검보라)
     'v': (34, 16, 48), 'V': (74, 34, 104), 'u': (130, 66, 176), 'U': (196, 124, 236), 'R': (255, 64, 72), 'r': (150, 24, 48),
     # 종이·가죽·나무
     'p': (150, 124, 92), 'q': (204, 180, 140), 'Q': (238, 224, 190), 'c': (72, 32, 34), 'C': (122, 52, 48), 'D': (164, 78, 62), 'o': (92, 52, 38), 'O': (128, 78, 52), 'h': (170, 112, 74), 'n': (44, 26, 22),
     # 마력·잉크
     'm': (58, 120, 214), 'M': (130, 208, 255), 'N': (230, 250, 255), 'i': (16, 20, 44), 'I': (40, 54, 108), 'j': (84, 110, 184),
     'b': (190, 186, 176), 'B': (226, 224, 214), 'e': (118, 114, 110)}
class Cell:
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new('RGBA', (w, h)); s.p = s.im.load()
    def put(s, rows, x, y, flip=False):
        for j, r in enumerate(rows):
            if flip: r = r[::-1]
            for i, ch in enumerate(r):
                if ch == ' ' or ch == '.': continue
                X, Y = x + i, y + j
                if 0 <= X < s.w and 0 <= Y < s.h: s.p[X, Y] = P[ch] + (255,)
        return s
def sheet(cells, W, H, row=None):
    w, h = cells[0].w, cells[0].h; im = Image.new('RGBA', (W, H)); per = row or W // w
    for i, c in enumerate(cells): im.paste(c.im, (i % per * w, i // per * h))
    return im
def fade(im, k):
    out = im.copy(); p = out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]; p[x, y] = (r, g, b, int(a * k))
    return out

# ───────── 보스: 잠식된 도서관장 24x24 (발은 바닥에 닿지 않음) ─────────
HEAD = ['...ggGG...',
        '..ggGGlG..',
        '..gGGllG..',
        '.zyyYYyyz.',
        '.vuSTTTS..',
        '.vRuTYNY..',
        '.VvuSYMY..',
        '..VwWWXWw.',
        '..vwWXXWw.',
        '...wWXWw..',
        '....wWw...']
HEAD_SHUT = HEAD[:5] + ['.vruTYYY..', '.VvuSTTT..'] + HEAD[7:]
ROBE = ['...ggGGGGg....',
        '..vgGGyGGGg...',
        '.vVggGyGGlg...',
        '.vVvgGyGGlg...',
        '.VuvgGyGGGg...',
        '..VvzyyYYyz...',
        '..vVggGyGGg...',
        '.vVvggGyGGGg..',
        '.vuvagGyGGGg..']
HEM = [['.vVvagGyGGlg..', '..v.agGygGGg..', '.v..a.gg.gGg..', '......g...g...'],
       ['..vVagGyGGlg..', '.vv.agGygGGgg.', '....a.gg.gG.g.', '.....g...g....'],
       ['.vVvagGyGGlgg.', '.v..agGygGGg..', 'v...a.ggggG...', '.......g..g...'],
       ['..vvagGyGGGgg.', '.vV.agGyggGg..', '.v...aggg.gg..', '.....a..g.....']]
TENT = [['....uU', '...Vu.', '..vV..', '.vV...', '.vVv..', '..vV..'],
        ['.uU...', '.Vu...', '.vV...', '..vV..', '..vVv.', '...vV.'],
        ['..uU..', '..Vu..', '...V..', '..vV..', '.vVv..', '..vV..'],
        ['uU....', 'Vu....', '.vV...', '..vV..', '...vV.', '..vVv.']]
BOOK = [['cC....Cc', 'CQQqqQQC', 'CQqQQqQC', 'cCCCCCCc', '..cccc..'],
        ['cC.QQ.Cc', 'CQQQqqQC', 'CQqqQqQC', 'cCCCCCCc', '..cccc..']]
BOOK_LIT = ['cC.NN.Cc', 'CNNMMNNC', 'CMNNNNMC', 'cCCCCCCc', '..cccc..']
ARM_REST = ['gGl', 'gGG', '.zyT', '..SS']
ARM_CAST = ['....TT', '...yS.', '.gGz..', 'gGG...']
ARM_WIDE = ['.gGGzyTS', 'gGGg.sS.']
def keeper(bob=0, hem=0, tent=0, book=0, arm='rest', head='open', lean=0, lift=0, bookxy=(0, 0)):
    c = Cell(24, 24); y = 2 - bob - lift
    c.put(TENT[tent % 4], 1 + lean // 2, y + 6); c.put(TENT[(tent + 2) % 4], 3 + lean // 2, y + 10, False)
    c.put(ROBE, 4 + lean // 2, y + 8); c.put(HEM[hem % 4], 4, y + 17)
    c.put(HEAD if head == 'open' else HEAD_SHUT, 6 + lean, y)
    if arm == 'rest': c.put(ARM_REST, 13 + lean // 2, y + 11)
    elif arm == 'cast': c.put(ARM_CAST, 13 + lean, y + 6)
    elif arm == 'wide': c.put(ARM_WIDE, 13 + lean, y + 9)
    b = BOOK_LIT if book == 9 else BOOK[book % 2]
    if book != -1: c.put(b, 16 + bookxy[0], y + 13 + bookxy[1])
    return c
def boss():
    f = [keeper(0, 0, 0, 0), keeper(1, 1, 0, 0), keeper(1, 1, 1, 1, bookxy=(0, -1)), keeper(1, 2, 1, 0, bookxy=(0, -1)), keeper(0, 2, 2, 0), keeper(0, 3, 3, 0),           # 0-5 떠 있음
         keeper(0, 1, 1, 0, lean=1), keeper(1, 3, 2, 0, lean=1), keeper(1, 1, 3, 1, lean=1), keeper(0, 3, 0, 0, lean=1),                                                       # 6-9 미끄러짐
         keeper(1, 1, 1, 1, 'rest', 'shut', bookxy=(0, -2)), keeper(1, 2, 2, 9, 'cast', bookxy=(-1, -4), lift=1), keeper(1, 3, 3, 9, 'cast', bookxy=(0, -5), lift=1), keeper(1, 0, 0, 9, 'cast', bookxy=(0, -4), lift=1), keeper(0, 1, 1, 0),   # 10-14 마법
         keeper(0, 1, 2, 0, 'cast', lean=-1), keeper(0, 3, 3, 0, 'wide', lean=1), keeper(0, 2, 0, 0, 'wide', lean=1), keeper(0, 0, 1, 0)]                                       # 15-18 서가를 부림
    for k in range(6):                                                                                                                                                      # 19-24 쪽으로 흩어짐
        c = keeper(0, k, k, -1 if k > 1 else 0, 'rest', 'shut'); p = c.p
        import random; rnd = random.Random(7 + k)
        for y in range(24):
            for x in range(24):
                if p[x, y][3] and rnd.random() < (k + .3) / 6. * (1.25 - y / 40.): p[x, y] = (0, 0, 0, 0)
        for q in range(k * 3):
            x, y = rnd.randrange(3, 21), rnd.randrange(max(0, 16 - k * 3), 22)
            for dx, ch in ((0, 'Q'), (1, 'q')):
                if x + dx < 24: p[x + dx, y] = P[ch] + (255,)
        f.append(c)
    return sheet(f, 24 * 25, 24, 25)

# ───────── 잠식된 사서 14x16 (서큐버스 자리): 0-2 대기 3-8 걷기 9-11 공격 12-14 쓰러짐 ─────────
LH = ['..aggg...', '.agGGGg..', '.agGllGg.', '.agkkkkg.', '.agqQQqQ.', '.vgkjkkj.', '..vakkj..']
LB = ['.vgGGGg..', 'vVgGyGGg.', '.vgGyGGg.', 'vVzyyyYz.', '.vagGyGg.', '.vagGyGGg']
LF = [['.vagGyGGg', 'v.aa.agg.'], ['.vaggGGg.', '...aa.gg.'], ['.vagGGGgg', '.v.aagg..']]
LARM = ['CQc', 'CQc', 'ccc']
def lib(dy=0, foot=0, book=(9, 8), head=0, lean=0):
    c = Cell(14, 16); c.put(LB, 2, 7 + dy); c.put(LF[foot % 3], 2, 13); c.put(LH, 2 + lean + head, 1 + dy)
    if book: c.put(LARM, book[0], book[1] + dy); c.put(['S'], book[0] - 1, book[1] + 1 + dy)
    return c
def librarian():
    f = [lib(), lib(0, 0, (9, 7)), lib(1, 0, (9, 7)), lib(0, 1, lean=1), lib(-1, 2, lean=1), lib(0, 0, lean=1), lib(0, 1, lean=1), lib(-1, 2, lean=1), lib(0, 0, lean=1),
         lib(0, 0, (7, 2), 0, -1), lib(0, 0, (11, 5), 0, 1), lib(0, 0, (11, 8), 0, 1)]
    for k in range(3):
        c = Cell(14, 16); c.put(LB[:6 - k * 2], 2, 9 + k * 2); c.put(LH[k:], 2 + k, 4 + k * 3); c.put(['iiIIii', '.iiii.'][:1 + (k > 1)], 4, 15 - (k > 1)); f.append(c)
    return sheet(f, 256, 16, 15)

# ───────── 살아 있는 마도서 16x18 (악마의 눈 자리, EyeSprite 차례): 0-2 대기 3-4 모으기 5-6 날기 7-9 쓰러짐 ─────────
G_OPEN = ['C..............C', 'CC............CC', 'CQQq........qQQC', 'CQqQQq....qQQqQC', 'CQQQqQQcCQQqQQQC', 'CQqQQQQcCQQQQqQC', 'CQQQqQQcCQQqQQQC', 'CCqQQQQcCQQQQqCC', '.cCCqQQcCQQqCCc.', '...cCCCCCCCCc...', '.....cccccc.....']
G_MID = ['CC............CC', 'CQQC........CQQC', 'CQqQC......CQqQC', 'CQQQQC....CQQQQC', 'CQqQQQc..CQQQqQC', 'CQQqQQQccQQQqQQC', '.CQQQqQcCQqQQQC.', '.cCQqQQcCQQqQCc.', '..cCCQQcCQQCCc..', '....cCCCCCCc....', '......cccc......']
G_SHUT = ['....CC....CC....', '...CQQC..CQQC...', '...CQqC..CqQC...', '...CQQQC.CQQC...', '...CQqQC.QQqC...', '...CQQqCCqQQC...', '...CQqQcCQqQC...', '...cQQQcCQQQc...', '....CCQcCQCC....', '....cCCCCCCc....', '......cccc......']
EYE = ['.IjjI.', 'IMXXMI', 'IXmkXI', 'IMXXMI', '.IjjI.']                          # 설명대로 푸른 눈 (12-29)
EYE_LIT = ['.MNNM.', 'MNNNNM', 'MNmmNM', 'MNNNNM', '.MNNM.']
G_CLOSED = ['..cCCCCCCCCCc...', '..CyCCCCCCCyCQ..', '..CCCCjIICCCCQ..', '..CCCjIIIICCCq..', '..CCCIkkkkICCQ..', '..CCCjIIIICCCQ..', '..CCCCjIICCCCq..', '..CCCCCCCCCCCQ..', '..CyCCCCCCCyCQ..', '..cCCCCCCCCCcQ..', '...qQQqQQQqQQ...']   # 책을 덮음
RIB = ['y', 'Y', 'y', 'z']
def grim(g, y, eye=EYE, ex=0, rib=0):
    c = Cell(16, 18); c.put(RIB, 8 + rib, y + 11); c.put(g, 0, y)
    if eye: c.put(eye, 5 + ex, y + 3)
    return c
def grimoire():
    f = [grim(G_OPEN, 3), grim(G_MID, 2, ex=1), grim(G_OPEN, 2, ex=1, rib=-1), grim(G_OPEN, 2, EYE_LIT), grim(G_MID, 1, EYE_LIT, rib=-1), grim(G_MID, 2, ex=1), grim(G_SHUT, 1, None, rib=-1)]
    for k in range(3):
        c = Cell(16, 18); c.put([G_OPEN, G_MID, G_OPEN][k][k * 3:], 0, 6 + k * 3)
        if k == 0: c.put(['.IjjI.', 'IjmmjI', '.IjjI.'], 5, 10)
        f.append(c)
    f += [grim(G_CLOSED, 4, None), grim(G_CLOSED, 3, None, rib=-1)]                                                                                                            # 10-11 덮은 책
    return sheet(f, 256, 32, 16)

# ───────── 해골 필경사 (전갈 자리): 원작 해골 도트에 잉크가 밴 뼈와 깃펜 ─────────
QUILL = ['...X', '..XW', '.XW.', '.W..', 'i...']
def scribe():
    src = Image.open(S + 'skeleton.png').convert('RGBA'); f = []
    def fr(i, q=None, ink=True):
        c = Cell(16, 16); a = src.crop((i * 12, 0, i * 12 + 12, 15)); a.load()
        for y in range(15):
            for x in range(12):
                r, g, b, al = a.getpixel((x, y))
                if not al: continue
                L = (r + g + b) / 3; low = y >= 9 or (ink and x <= 2)
                k = (0.72 if low else 1.0); col = (int(r * k), int(g * k), int(b * (k * 1.02 if not low else .92)))
                if y >= 11 and L > 60: col = (int(L * .30), int(L * .34), int(L * .62))
                c.p[x, y + 1] = tuple(min(255, v) for v in col) + (255,)
        if q: c.put(QUILL, q[0], q[1])
        return c
    f = [fr(0, (9, 5)), fr(0, (9, 4)), fr(4, (9, 5)), fr(5, (9, 4)), fr(6, (9, 6)), fr(7, (9, 5)), fr(8, (6, 0)), fr(9, (12, 5)), fr(0), fr(10), fr(11)]
    return sheet(f, 256, 16, 16)

# ───────── 책벌레 15x14 (리퍼 자리, RipperSprite 차례) ─────────
def worm():
    seg = lambda c, x, y, big=1: c.put(['.pqp.', 'pqQQp', 'pqqQp', '.ppp.'] if big else ['.pp.', 'pqQp', 'pqqp', '.pp.'], x, y)
    head = lambda c, x, y, jaw=0: c.put([['.oOO.', 'oOhhO', 'oORhR', '.oOOn', '..nnn'], ['.oOO.', 'oOhhO', 'oORhR', 'nOOO.', 'n..nn']][jaw], x, y)
    def fr(pts, h, jaw=0):
        c = Cell(15, 14)
        for i, (x, y) in enumerate(pts): seg(c, x, y, i > 0)
        head(c, h[0], h[1], jaw); return c
    A, B, C, D = fr([(1, 10), (3, 8), (6, 8)], (9, 8)), fr([(2, 10), (4, 7), (7, 7)], (10, 8)), fr([(1, 10), (3, 9), (6, 9)], (10, 8)), fr([(0, 10), (2, 10), (6, 10)], (10, 9))
    f = [fr([(0, 10), (2, 9), (5, 9)], (9, 8)), fr([(0, 10), (2, 9), (5, 8)], (9, 7)), fr([(0, 10), (2, 9), (5, 9)], (9, 8), 1), A, B, C, D, C, A,
         fr([(2, 10), (3, 8), (4, 6)], (6, 3), 1), fr([(0, 10), (3, 9), (6, 8)], (10, 7), 1), fr([(1, 10), (3, 10), (6, 10)], (9, 9), 1), fr([(0, 5), (3, 4), (6, 4)], (10, 4), 1),
         fr([(0, 10), (3, 10), (6, 10)], (10, 9))]
    c = Cell(15, 14); seg(c, 1, 10, 0); seg(c, 4, 10); seg(c, 8, 10); f.append(c); c = Cell(15, 14); c.put(['..pqqp..qp', '.ppqqpppqp'], 2, 12); f += [c, c]
    return sheet(f, 256, 16, 17)
def shelfrows(holes, eyes, w=16, h=16):
    c = Cell(w, h); c.put(['hOOOOOOOOOOOOOOh', 'OooooooooooooooO', 'OnCnQDnGnnInVnnO', 'OnCDQDGGnCInVQnO', 'OnCDQDGGjCIQVQnO', 'OooooooooooooooO', 'OnnInQCnnGnDnnnO', 'OnjIQQCnVGnDQCnO', 'OnjIQQCGVGjDQCnO', 'OooooooooooooooO', 'OnQnnDnICnnQnGnO', 'OnQVnDjICnQQCGnO', 'OnQVGDjICnQQCGnO', 'OooooooooooooooO', 'oo............oo', 'n..............n'], 0, 0)
    for x, y in holes: c.put(['.nn.', 'nkkn', 'nkkn', '.nn.'], x, y)
    for x, y in eyes: c.put(['R'], x, y)
    return c
def nest():                                                                        # 좀먹은 서가 (소환진 자리)
    H = [(2, 2), (9, 5), (4, 10), (11, 11)]
    f = [shelfrows(H, []), shelfrows(H, [(3, 4), (11, 7)]), shelfrows(H, [(3, 4), (11, 7), (5, 12), (6, 12)]), shelfrows(H, [(10, 7), (12, 13)])]
    for k in range(4):
        c = shelfrows(H + [(6, 3), (1, 7)][:k], []); p = c.p
        for y in range(16):
            for x in range(16):
                if y < k * 4 or (y < k * 4 + 2 and (x * 5 + y) % 3): p[x, y] = (0, 0, 0, 0)
        f.append(c)
    return sheet(f, 128, 16, 8)
def walker():                                                                      # 거니는 서가 (희귀) 20x22
    def fr(dy=0, leg=0, arm=0, eye='R', lean=0):
        c = Cell(20, 22); s = shelfrows([(5, 5)], []); b = s.im.crop((0, 0, 16, 14)); 
        for x, l in ((4, leg), (12, -leg)): c.put(['OO', 'oO', 'oo', 'nnn'], x + lean, 18 - max(0, l)); 
        t = Image.new('RGBA', (20, 22)); t.paste(b, (2 + lean, 4 + dy)); c.im.alpha_composite(t); c.p = c.im.load()
        c.put(['kk..kk', 'k' + eye + 'kk' + eye + 'k', '.kkkk.'], 7 + lean, 8 + dy)
        if arm == 0: c.put(['O', 'O', 'o', 'h'], 1 + lean, 11 + dy); c.put(['O', 'O', 'o', 'h'], 18 + lean, 11 + dy)
        elif arm == 1: c.put(['hh', 'O.', 'O.'], 0 + lean, 3 + dy); c.put(['hh', '.O', '.O'], 18 + lean, 3 + dy)
        else: c.put(['.OOh', 'OOhh'], 16, 12 + dy); c.put(['OOh', '.Ohh'], 0, 14 + dy)
        return c
    f = [fr(), fr(1), fr(0, 0, 0, 'r'), fr(-1, 2), fr(0, 0), fr(-1, -2), fr(0, 0), fr(-1, 0, 1), fr(0, 1, 2), fr(1, 0, 2)]
    for k in range(4):
        c = fr(k * 2, 0, 0, 'k'); p = c.p
        for y in range(22):
            for x in range(20):
                if p[x, y][3] and (x * 7 + y * 3) % 9 < k * 2: p[x, y] = (0, 0, 0, 0)
        f.append(c)
    return sheet(f, 20 * 14, 22, 14)

# ───────── 원시 정령: 원작 정령 도트의 빛깔만 (바람·바위·번개) ─────────
RAMP = [[(18, 50, 44), (40, 112, 92), (98, 190, 150), (206, 250, 220)], [(40, 26, 20), (96, 68, 46), (158, 124, 86), (226, 204, 162)], [(28, 30, 76), (66, 84, 180), (132, 176, 250), (244, 250, 255)]]
def primal():
    src = Image.open(S + 'elemental.png').convert('RGBA').crop((0, 0, 12 * 21, 14)); out = Image.new('RGBA', (256, 64))
    for k, rp in enumerate(RAMP):
        t = src.copy(); p = t.load()
        for y in range(t.height):
            for x in range(t.width):
                r, g, b, a = p[x, y]
                if a:
                    L = (.35 * r + .5 * g + .15 * b) / 255. * 3; i = min(2, int(L)); q = L - i; p[x, y] = tuple(int(rp[i][j] + (rp[i + 1][j] - rp[i][j]) * q) for j in range(3)) + (a,)
        out.paste(t, (0, 14 * k))
    return out
ALL = {'lib_keeper': boss, 'lib_librarian': librarian, 'lib_grimoire': grimoire, 'lib_scribe': scribe, 'lib_worm': worm, 'lib_nest': nest, 'lib_walker': walker, 'lib_primal': primal}
if __name__ == '__main__':
    ims = {k: f() for k, f in ALL.items()}
    if 'write' in sys.argv:
        for k, im in ims.items(): im.save(S + k + '.png')
        print('write', {k: v.size for k, v in ims.items()})
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            o = Image.new('RGBA', (1500, 1330), (78, 62, 56, 255)); y = 0
            for k, im in ims.items():
                z = 5 if k in ('lib_keeper',) else 5; t = im.crop((0, 0, min(im.width, 300), im.height)).resize((min(im.width, 300) * z, im.height * z), 0); o.alpha_composite(t, (0, y)); y += im.height * z + 6
                if k == 'lib_keeper': t = im.crop((300, 0, 600, 24)).resize((1500, 120), 0); o.alpha_composite(t, (0, y)); y += 126
            o.save(a)
