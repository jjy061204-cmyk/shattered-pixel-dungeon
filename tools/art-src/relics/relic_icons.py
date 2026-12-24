# 요그제바 전리품 셋·새 마법 막대 여섯·침식된 장비 아홉 그림 (12-25) — 원작 아이콘과 같은 짜임(1배, 반투명 검은 외곽선)
#  items.png 56줄 : 1 빛과 어둠의 파편 2 대지의 핵 3 깊은 암흑의 뿌리 4 프리즘 5 파괴 6 빛과 어둠(빛 차례) 7 빛과 어둠(어둠 차례) 8 지핵 9 세계수 10 나락의 마법 막대
#  items.png 57줄 : 1 침식된 장검 2 전투 도끼 3 철퇴 4 룬 검 5 암살자의 칼 6 쇠뇌 7 도 8 언월도 9 미늘 갑옷 (원작·모드 4티어 도트를 바탕으로 검게 물들이고 뿌리와 붉은 맥을 얹음)
#  sprites/core_guardian.png (원작 guardian.png에 달아오른 맥), sprites/world_sapling.png (원작 연꽃 자리 19x16)
#  python3 relic_icons.py [write] [확인그림.png]
import os, sys, colorsys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'eastern'))
from icons import Icon, hx, OUT, A
SHEET = Image.open(A + 'items.png').convert('RGBA')
cell = lambda c, r: SHEET.crop(((c - 1) * 16, (r - 1) * 16, c * 16, r * 16))

def shard():
    # 빛과 어둠의 파편: 한 덩어리가 비스듬히 갈려 왼쪽 위는 눈부신 금빛, 오른쪽 아래는 새까만 보랏빛
    p = dict(w='fffbe0', y='ffe27a', o='f0b038', n='b87820', a='1c1230', b='34205c', c='5c3a9c', d='9468e0', k='0e0818')
    return Icon().grid(2, 1, p, [
        '....w.......',
        '...wwy....c.',
        '...wyyo..cb.',
        '..wwyyo.dcb.',
        '..wyyyodcba.',
        '..wyyoodcba.',
        '.wwyyodcbba.',
        '.wyyyodcbak.',
        '.wyyodccbak.',
        'wwyoodcbbak.',
        'wyyondcbaak.',
        '.yonodcbak..',
        '..onddbak...',
        '...ndbak....'])

def core():
    # 대지의 핵: 쪼개진 바위 껍질 사이로 달아오른 속이 비치는 덩어리, 위에는 이끼
    p = dict(a='b08a54', b='8a6636', c='644620', d='40290f', w='fff4b0', y='ffcc48', o='ff8c24', r='d84c14', g='8cc040', h='56882a')
    return Icon().grid(1, 1, p, [
        '....ghgg......',
        '..hggabbbc....',
        '.hgaabrbbbc...',
        '.gaabroabbcc..',
        'haabroyrabbcd.',
        'abbroywyrbbcd.',
        'abroywwwyorcd.',
        'bbbroywwyyord.',
        'bcrbroyyyorcd.',
        'cbcrrooyorccd.',
        '.ccbcrorrccd..',
        '.dccbcrcccdd..',
        '..ddcccccdd...',
        '....ddddd.....'])

def root():
    # 깊은 암흑의 뿌리: 새까만 뿌리가 뒤엉켜 비틀리고, 마디마다 요그의 붉은 눈빛이 배어 있음
    p = dict(k='1a1220', a='2e2038', b='4a3458', c='70507c', r='f03c68', q='981c48', w='ffb0b8')
    return Icon().grid(1, 0, p, [
        '..........cb..',
        '...c.....cb...',
        '...bc...cba...',
        '....bc.cbak.c.',
        '....abcbak.cb.',
        '.c...bbrqkcba.',
        'cba..brwrqbk..',
        '.bak.barqak...',
        '..bakcbaak....',
        '...bbcbak.....',
        '..cbbaaakc....',
        '.cbak.kaabc...',
        'cbak...kabb...',
        'ba......qrbk..',
        '........kabk..',
        '.........kk...'])

def rod(i, x, y, rows): return i.diag(x, y, rows)
def prism():
    # 프리즘: 은빛 막대 끝에 삼각 수정, 갈라진 무지갯빛
    i = Icon(); L, M, D = 'f4f8fc', 'b8c4d0', '78849a'
    i.diag(7, 7, [[L, M], [L, D], ['f0d060', 'b08828'], [L, M], [L, D], [L, M], [L, D], ['f0d060', 'b08828']])
    i.grid(4, 0, dict(w='ffffff', a='e4f8ff', b='a8dcfc', c='68a8e8', d='3c70c0', e='284c90'), [
        '.....w....', '....wab...', '....wab...', '...wa.bc..', '...wa.bc..', '..wa..bcd.', '..wa...bcd', '.wwaaabccd', '.dddddeee.'])
    for (x, y) in ((9, 3), (9, 4), (8, 5), (9, 5), (8, 6), (9, 6), (10, 6)): i.px(x, y, 'c8ecff', 255)
    for (x, y, c) in ((9, 4, 'ffffff'), (9, 5, 'ffffff'), (12, 2, 'ff6868'), (13, 1, 'ff6868'), (13, 3, 'ffd850'), (14, 3, 'ffd850'), (14, 5, '60e880'), (15, 5, '60e880'), (5, 3, 'ffffff'), (4, 2, 'ffffff')): i.px(x, y, c)
    return i

def destruction():
    # 파괴: 흑요석 막대 끝의 갈라진 집게가 문 검은 구슬, 붉은보라 금
    i = Icon(); a, b, c = '5c4884', '30234c', '1c1430'
    i.diag(7, 7, [[a, b], ['c050f0', '7828b0'], [a, b], [a, c], ['c050f0', '7828b0'], [a, b], [a, c], [a, b]])
    return i.grid(5, 0, dict(a='8c74bc', b='5c4884', c='30234c', k='0c0814', m='f068ff', n='a030e0', w='ffe0ff'), [
        '......ab..',
        '.a...bbc..',
        'ab..kkkbc.',
        'bc.kknkkbc',
        'b.kknmnkkc',
        'bckkmwmnk.',
        'bbcknmnkk.',
        '.bbckkkkb.',
        '..cbb..bbc'])

def lightdark(dark):
    # 빛과 어둠: 반은 상아, 반은 흑단인 막대. 머리의 해와 달이 번갈아 켜짐
    i = Icon(); w, v, k, g = 'f8ecc4', 'd0b478', '34264c', '1c1430'
    i.diag(7, 7, [['f0c848', '7850b8'], [w, k], [v, g], [w, k], [v, g], [w, k], [v, g], ['f0c848', '7850b8']])
    if dark: p = dict(a='b89c5c', b='8c7038', c='64501f', m='e8c8ff', n='b478f8', o='7038c8', p='3c1c78', q='ffffff', s='c890ff', y='00000000')
    else: p = dict(a='fff8c0', b='ffdc58', c='f0a428', m='705c98', n='4c3c70', o='34264c', p='1c1430', q='ffffff', s='ffe070')
    i.grid(5, 1, p, ['...abmn...', '..aabnoo..', '.aabbnoop.', '.abbqnoop.', '.abbcqoop.', '.bbccnopp.', '..bccopp..', '...ccpp...'])
    side = [(5, 4), (6, 1), (9, 0)] if not dark else [(15, 4), (14, 8), (11, 10)]
    for (x, y) in side: i.px(x, y, p['s'])
    return i

def earth():
    # 지핵: 바위를 엮은 막대, 끝에 돌 발톱이 감싼 녹은 핵
    i = Icon(); a, b, c = 'a07840', '6c4c22', '46300f'
    i.diag(7, 7, [[a, b], [b, c], ['ffb040', 'c85818'], [a, b], [b, c], [a, b], ['ffb040', 'c85818'], [b, c]])
    return i.grid(5, 0, dict(a='c09858', b='8a6636', c='5c4018', d='3c280c', w='fff8c0', y='ffd048', o='ff9028', r='d04c14'), [
        '...ab.b...',
        '..ab..bb..',
        '.ab.oo.bc.',
        '.a.oyyo.bc',
        'ab.ywwyr.c',
        'b.oywyor.c',
        'bcroyorr.c',
        '.bc.rrr.cd',
        '..bbc.ccd.'])

def tree():
    # 세계수: 살아 있는 가지가 말려 황금 씨앗을 품고, 잎이 돋음
    i = Icon(); a, b, c = 'c89858', '8c6030', '5c3c18'
    i.diag(7, 7, [[a, b], [a, c], [a, b], [b, c], [a, b], [a, c], [a, b], [b, c]])
    i.grid(4, 0, dict(a='c89858', b='8c6030', c='5c3c18', w='fffcd0', y='ffe868', o='e8b030', g='a8e058', h='60b038', j='347820'), [
        '...gh..gg..',
        '.gg.ghghh..',
        '.hhgaabhj..',
        '..jab..ab..',
        'gh.a.yy.bgg',
        '.hab.wyo.bh',
        '..ja.yo.cbj',
        '...ab..cb..',
        '...hbbcb...',
        '....j.b....'])
    for (x, y, q) in ((8, 10, 'a8e058'), (9, 10, '60b038'), (9, 11, '347820'), (3, 10, '60b038'), (2, 9, 'a8e058'), (3, 9, '60b038')): i.px(x, y, q)
    return i

def abyss():
    # 나락: 타락의 해골이 검은 뿌리에 삼켜져, 눈구멍에 붉은 빛이 맺힘
    i = Icon(); a, b, c = '4a3458', '2e2038', '1a1220'
    i.diag(7, 7, [[a, b], [b, c], [a, b], ['f03c68', '981c48'], [a, b], [b, c], [a, b], [b, c]])
    return i.grid(4, 0, dict(w='e8e0e4', l='b4a4b4', d='7c6c84', k='140c1a', a='5c4068', b='3c2848', c='221630', r='ff3c60', q='981c48'), [
        '...a...a...',
        'a..ab.ab.a.',
        '.a.wwwlb.b.',
        '.bwwwlllab.',
        '..wwwlllda.',
        '.awrklrkdb.',
        '.bwkqlkqdb.',
        '.abwlkldb..',
        '..bbwldlbca',
        '..cabldbc..',
        '...cbbc....'])

# ── 침식된 장비: 4티어 도트를 검게 물들이고 뿌리·맥을 얹음 ──
METAL = [hx(c) for c in ('120c1a', '241a30', '3c2e4e', '5c4a74', '887aa4', 'c4b8d8')]
GRIP = [hx(c) for c in ('1c1014', '38201e', '5a3630', '7e5044', 'a07060', 'c09888')]
def erode(im, grip_hue=(.06, .19), hot=()):
    c = np.array(im); o = np.zeros_like(c); a = c[..., 3]
    for y in range(16):
        for x in range(16):
            if a[y, x] == 0: continue
            if a[y, x] < 140: o[y, x] = OUT; continue
            r, g, b = (v / 255 for v in c[y, x, :3]); h, l, s = colorsys.rgb_to_hls(r, g, b); lum = .3 * r + .59 * g + .11 * b
            lad = GRIP if s > .35 and grip_hue[0] < h < grip_hue[1] else METAL
            o[y, x] = lad[int(min(5, max(0, lum ** 1.15 * 6)))] + (255,)
    return Image.fromarray(o)
V = dict(r='ff4070', q='b0204c', p='6c1434', k='1a1220', a='4a3454', b='6e5080', l='887aa4', m='5c4a74')
def overlay(im, pts):
    """pts: '글자': [(x, y)…] — r·q·p 붉은 맥, k·a·b 뿌리"""
    i = Icon(); base = im.load()
    for y in range(16):
        for x in range(16):
            if base[x, y][3] > 140: i.g[(x, y)] = base[x, y]
    for ch, ps in pts.items():
        for (x, y) in ps: i.px(x, y, V[ch])
    return i.image()
SRC = dict(LONGSWORD=(9, 8), BATTLE_AXE=(10, 8), FLAIL=(11, 8), RUNIC_BLADE=(12, 8), ASSASSINS_BLADE=(13, 8), CROSSBOW=(14, 8), KATANA=(15, 8), CRESCENT_BLADE=(6, 55), ARMOR_SCALE=(4, 12))
PTS = {k: {} for k in SRC}
exec(open(os.path.join(HERE, 'veins.py'), encoding='utf-8').read())
def eroded(name): return overlay(erode(cell(*SRC[name]), (2, 2) if name == 'ARMOR_SCALE' else (.06, .19)), PTS[name])

def core_guardian():
    im = Image.open(A + 'guardian.png').convert('RGBA'); c = np.array(im).astype(int); o = c.copy(); inner = c[..., 3] > 200
    for y in range(16):
        for x in range(256):
            if not inner[y, x]: continue
            r, g, b = c[y, x, :3]
            if g > 130 and b < 120 or r > 220: o[y, x, :3] = hx('fff0a0'); continue      # 눈
            t = r / 153; lad = ['1c1210', '3a2a22', '5a463a', '7c6656', 'a08a76']; o[y, x, :3] = hx(lad[int(min(4, t * 5))])
    # 틈마다 달아오른 맥: 원래 그림에서 바로 위보다 어두워지는 자리(접힌 틈)를 따라 붉게
    for f in range(21):
        x0 = f * 12
        for y in range(3, 13):
            for x in range(x0 + 1, min(255, x0 + 11)):
                if not (inner[y, x] and inner[y - 1, x] and inner[y, x - 1] and inner[y, x + 1]): continue
                d = c[y - 1, x, 0] - c[y, x, 0]
                if d > 26 and (x - x0 + y) % 3: o[y, x, :3] = hx('ff9830' if (x - x0) % 2 else 'd8501c')
    return Image.fromarray(o.astype(np.uint8))

def sapling():
    # 세계수의 새싹: 금빛 씨앗에서 돋은 작은 나무, 연꽃과 같은 19x16 자리 (그림자는 원작처럼 반투명 바닥)
    p = dict(g='c0f068', h='7cc840', j='489428', k='285c18', y='fff080', o='e0a828', a='c08c50', b='885c2c', c='583814')
    rows = ['.......ggh.......', '....gghgghhgh....', '...gyghhghhhjh...', '..gghhhjhyghhjj..', '..ghhjhhghhjhjk..', '...hjkjhhjhjkj...', '..ghhjkjbjkjhhj..', '...jjk.bab.kjk...', '......kabck......', '.......abc.......', '....o..abc..o....', '..yo.ooabcoo.oy..', '...oobbabccboo...']
    i = Icon(19); i.grid(1, 0, p, rows); im = i.image()
    for y in range(13, 16):
        for x in range(2 + (y - 13), 17 - (y - 13)):
            if im.getpixel((x, y))[3] == 0: im.putpixel((x, y), OUT)
    return im

ROW56 = [shard, core, root, prism, destruction, lambda: lightdark(False), lambda: lightdark(True), earth, tree, abyss]
if __name__ == '__main__':
    args = sys.argv[1:]; r56 = [f().image() for f in ROW56]; r57 = [eroded(n) for n in SRC]; cg = core_guardian(); sp = sapling()
    if 'write' in args:
        it = Image.new('RGBA', (256, 912)); it.paste(SHEET.crop((0, 0, 256, 880)), (0, 0))
        for k, im in enumerate(r56): it.paste(im, (k * 16, 55 * 16)); print(56, k + 1, im.getbbox())
        for k, im in enumerate(r57): it.paste(im, (k * 16, 56 * 16)); print(57, k + 1, im.getbbox())
        it.save(A + 'items.png'); cg.save(A + 'core_guardian.png'); w = Image.new('RGBA', (32, 16)); w.paste(sp, (0, 0)); w.save(A + 'world_sapling.png')
    pv = [a for a in args if a.endswith('.png')]
    if pv:
        S = 8; W = Image.new('RGBA', (10 * 18 + 2, 6 * 18 + 2), (90, 86, 80, 255))
        for k, im in enumerate(r56): W.alpha_composite(im, (1 + k * 18, 1))
        for k, n in enumerate(SRC): W.alpha_composite(cell(*SRC[n]), (1 + k * 18, 19)); W.alpha_composite(r57[k], (1 + k * 18, 37))
        for k, (a, b) in enumerate(((5, 14), (6, 14), (8, 14), (12, 14), (10, 14), (12, 55), (10, 55), (13, 38))): W.alpha_composite(cell(a, b), (1 + k * 18, 55))
        W.alpha_composite(cg.crop((0, 0, 180, 16)), (1, 73)); W.alpha_composite(sp, (1, 91))
        W.resize((W.width * S, W.height * S), 0).save(pv[0])
