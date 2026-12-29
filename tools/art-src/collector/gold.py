# 유물수집가의 액체 황금과 갑옷 능력 둘 (12-30, 사용자 요청)
#  items.png 64줄 8칸 액체 황금 / 도금한 유물 그림 sprites/items_gilt.png(16x16 칸, 원작 유물 도트를 금빛 사다리로 옮김) → sprites/GiltSheet.java(자동으로 만드는 표, 직접 고치지 말 것)
#  hero_icons 191(유물 개방)·223(유물 폭주), talent_icons 512~517, 버프 130 액체 황금·131 유물 개방·132 유물 폭주(흰 그림을 유물 빛깔로 물들임)·133 식는 유물
#  새 유물을 만들면 GILT에 ItemSpriteSheet 이름을 더하고 다시 돌릴 것 (없는 유물은 원래 그림 그대로 보임)
#  python3 gold.py [write] [확인.png]
import os, re, sys, math
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..', '..', 'core', 'src', 'main'); A = os.path.join(R, 'assets')
sys.path.insert(0, os.path.join(H, '..', 'another'))
from icons8 import *
import icons8
J = os.path.join(R, 'java/com/shatteredpixel/shatteredpixeldungeon/sprites')
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def g(rows, pal):
    on = {(x, y): hx(pal[ch]) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.'}; o = Image.new('RGBA', (16, 16))
    for x, y in on:
        for q in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            if 0 <= q[0] < 16 and 0 <= q[1] < 16 and q not in on: o.putpixel(q, (0, 0, 0, 102))
    for q, c in on.items(): o.putpixel(q, c + (255,))
    return o
GOLD = dict(W='fffbe0', Y='ffe680', y='f8c838', g='dc9a1c', o='a8680c', d='6e4006')
def liquid():
    # 액체 황금: 허공에 떠서 휘감기는 금빛 물결. 끝이 말려 올라가고 방울 둘이 떨어져 나옴
    return g(['................',
              '.......YYy......',
              '.....YYWYyyg....',
              '....YWYyygggo...',
              '....YYygoooggo..',
              '...YYygo..oggo..',
              '...YYyo..Yy.go..',
              '...Yyyo..ygoo...',
              '...yyygo........',
              '...yyyygoo..Yy..',
              '....yyyyyggyyg..',
              '....gyyyyyyygo..',
              '.Yy..ggyyygoo...',
              '.go...oogoo.....',
              '................',
              '................'], GOLD)
LADDER = [hx(c) for c in ('4e2c06', '7c4a0a', 'b0740f', 'dc9c1e', 'f6c83c', 'ffe888', 'fffbe4')]
def gild(im):
    # 원작 도트의 밝기 차례대로 금빛 일곱 단으로. 외곽선(반투명 검정)은 그대로, 가장 어두운 데와 밝은 데는 사다리 끝까지 쓰게 폄
    px = im.load(); L = sorted({(p[0] * 30 + p[1] * 59 + p[2] * 11) / 100 for p in im.getdata() if p[3] == 255}); o = im.copy(); q = o.load()
    if not L: return o
    lo, hi = L[0], max(L[-1], L[0] + 60)
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] < 255: continue
            v = (p[0] * 30 + p[1] * 59 + p[2] * 11) / 100; t = (v - lo) / (hi - lo); t = t * .75 + v / 255 * .25
            k = 1 + t * 5.4; q[x, y] = LADDER[max(0, min(6, int(round(k))))] + (255,)
    return o
def chains(im):
    # 에테르 사슬: 몸이 거의 까만 초록이고 둘레에 청록빛 오라가 비쳐서, 밝기만 옮기면 칙칙한 갈색 사슬에 청록 오라가 남음
    #  → 사슬은 밝은 금, 오라는 같은 투명도의 호박빛 금으로 (12-30, 사용자 요청)
    o = im.copy(); M = {(0, 0x27, 0): hx('dc9c1e'), (0, 0x3e, 0): hx('f6c83c'), (0, 0x47, 0): hx('fff0b0')}
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] == 255: o.putpixel((x, y), M[p[:3]] + (255,))
            elif p[3]: o.putpixel((x, y), (232, 164, 36, p[3]))
    return o
GILT = ['ARTIFACT_CLOAK', 'ARTIFACT_ARMBAND', 'ARTIFACT_CAPE', 'ARTIFACT_TALISMAN', 'ARTIFACT_HOURGLASS', 'ARTIFACT_TOOLKIT', 'ARTIFACT_SPELLBOOK', 'ARTIFACT_BEACON', 'ARTIFACT_CHAINS',
        'ARTIFACT_HORN1', 'ARTIFACT_HORN2', 'ARTIFACT_HORN3', 'ARTIFACT_HORN4', 'ARTIFACT_CHALICE1', 'ARTIFACT_CHALICE2', 'ARTIFACT_CHALICE3', 'ARTIFACT_SANDALS', 'ARTIFACT_SHOES', 'ARTIFACT_BOOTS', 'ARTIFACT_GREAVES',
        'ARTIFACT_ROSE1', 'ARTIFACT_ROSE2', 'ARTIFACT_ROSE3', 'ARTIFACT_TOME', 'ARTIFACT_KEY', 'ARTIFACT_LANTERN', 'ARTIFACT_LANTERN_LIT', 'ARTIFACT_CONTRACT', 'ARTIFACT_CONTRACT_LIT', 'CLOCKWORK_EXOSKELETON', 'FORTUNA_COIN', 'CRIMSON_GRAIL', 'GAMBLER_DECK']
def table():
    # ItemSpriteSheet의 상수를 그림 번호로 (16칸 폭). xy(열, 줄)은 1부터
    s = open(os.path.join(J, 'ItemSpriteSheet.java'), encoding='utf-8').read(); v = {}
    for m in re.finditer(r'static final int\s+(\w+)\s*=\s*([^;]+);', s): v[m[1]] = m[2].strip()
    def ev(e):
        e = re.sub(r'xy\(\s*(\d+)\s*,\s*(\d+)\s*\)', lambda m: str(int(m[1]) - 1 + 16 * (int(m[2]) - 1)), e)
        e = re.sub(r'[A-Z_][A-Z_0-9]*', lambda m: '(' + str(ev(v[m[0]])) + ')', e); return eval(e)
    return {n: ev(v[n]) for n in GILT}
def P(m, pts): return (m, 'poly', pts)
def line(m, *p, w=1.0): return (m, 'line', list(p), w)
def ell(m, x, y, r): return (m, 'ell', [(x - r, y - r), (x + r, y + r)])
def at(r, d, cx=8, cy=8): a = math.radians(d); return (cx + r * math.cos(a), cy + r * math.sin(a))
icons8.PAL['relic'] = ((70, 38, 6), (196, 128, 28), (248, 200, 72), (255, 246, 200)); icons8.PAL['ember'] = ((84, 12, 8), (206, 52, 28), (255, 138, 52), (255, 236, 170)); icons8.PAL['cool'] = ((20, 44, 74), (78, 138, 186), (156, 212, 240), (240, 252, 255))
def cup(m, dy=0): return [P(m, [(3.6, 2.4 + dy), (12.4, 2.4 + dy), (11.6, 7.2 + dy), (9.2, 9.4 + dy), (6.8, 9.4 + dy), (4.4, 7.2 + dy)]), P(m, [(7, 9 + dy), (9, 9 + dy), (9, 11.6 + dy), (11.4, 13.4 + dy), (4.6, 13.4 + dy), (7, 11.6 + dy)])]
def flame(cx, by, z, m):
    F = [(0, -14.4), (3.4, -10), (2.8, -8.2), (5.2, -7.6), (5.6, -3.6), (2.6, 0), (-2.6, 0), (-5.6, -3.6), (-5, -7.8), (-3, -6.4), (-2.6, -10.4)]; return P(m, [(cx + x * z, by + y * z) for x, y in F])
def rays(m, r0, r1, n, off=0, w=1.1): return [line(m, at(r0, off + 360 * k / n), at(r1, off + 360 * k / n), w=w) for k in range(n)]
HERO = {191: rays('gold', 5.4, 7.9, 8, 22.5, 1.3) + cup('relic', .3) + [P('white', star(8, 5.2, 2.6, .9, 4))],
        223: [flame(8, 15.6, 1.04, 'ember'), flame(8, 15.2, .66, 'hot')] + [P('relic', [(8, 4.2), (11.4, 8.4), (8, 13.4), (4.6, 8.4)]), line('dark', (8.4, 4.8), (7.2, 7.6), (9, 9.4), (7.8, 12.6), w=.9)]}
TAL = {512: rays('gold', 5.8, 7.8, 8, 0, 1.1) + [ell('relic', 8, 8, 4.4), line('dark', (8, 5.4), (8, 8.2), (10, 9.4), w=1.0)],
       513: cup('relic', 1.4) + [P('arc', [(5, 4.2), (11, 4.2), (10.4, 6.8), (5.6, 6.8)]), ell('arc2', 5.4, 1.8, 1.2), ell('arc2', 9.8, 1.4, 1.5)],
       514: [P('arc2', shield(8, 8.2, 14.4, 15)), P('relic', [(8, 3.8), (11, 7.8), (8, 12), (5, 7.8)])],
       515: [P('cool', star(8, 8, 7.8, 2.0, 6)), P('relic', [(8, 4.6), (10.8, 8), (8, 11.4), (5.2, 8)])],
       516: [P('relic', [(2, 13.8), (5, 7.4), (7.6, 13.8)]), P('relic', [(8.4, 13.8), (11, 8.6), (14.2, 13.8)]), P('relic', [(6, 7), (8.6, 1.8), (10.6, 6.8)]), ell('arc2', 12.6, 4.2, 1.7), ell('arc2', 3.4, 4.4, 1.3)],
       517: rays('ember', 3.6, 7.9, 8, 0, 1.5) + [P('white', star(8, 8, 6.2, 2.4, 8, 22.5))]}
LARGE = {130: [P('relic', [(8, .8), (12.6, 8.2), (11.8, 12.6), (8, 14.8), (4.2, 12.6), (3.4, 8.2)]), P('white', [(6, 8), (7.4, 5.4), (7.2, 10.8), (5.8, 11)])],
         131: rays('gold', 5.6, 7.9, 8, 22.5, 1.3) + [P('relic', [(8, 3), (12, 8), (8, 13), (4, 8)]), P('white', star(8, 8, 2.6, .9, 4))],
         133: [P('cool', star(8, 8, 7.8, 2.2, 6)), P('relic', [(8, 4.8), (10.8, 8), (8, 11.2), (5.2, 8)])]}
C = {'W': (255, 255, 255), 'w': (190, 190, 190), 'k': (120, 120, 120), 'Y': (255, 230, 128), 'y': (248, 200, 56), 'g': (220, 154, 28), 'o': (168, 104, 12), 'c': (156, 212, 240), 'b': (78, 138, 186)}
SMALL = {130: ['...Y...', '..Yy...', '..Yyg..', '.Yyygg.', '.Yyyyo.', '.ygggo.', '..ooo..'], 131: ['y..y..y', '..YYy..', '.YWWyg.', 'yYWWygy', '.yyygo.', '..ggo..', 'y..y..y'],
         132: ['...W...', '.W.WW..', '.WWWW.W', 'WWwWWWW', 'WwkwWWw', 'wwkkwww', '.wwkww.'], 133: ['c..c..c', '.b.c.b.', '..yyg..', 'ccygocc', '..ggo..', '.b.c.b.', 'c..c..c']}
def grid(t):
    im = Image.new('RGBA', (7, 7), (0, 0, 0, 0)); [im.putpixel((x, y), C[ch] + (255,)) for y, r in enumerate(t) for x, ch in enumerate(r) if ch in C]; return im
def rage():
    # 폭주 버프의 큰 그림: 물들일 수 있게 흰 불길과 금 간 자리
    im = paint([flame(8, 15.8, 1.06, 'white')], False).copy(); q = im.load()
    for x, y in ((8, 5), (7, 6), (7, 7), (8, 8), (9, 9), (8, 10), (8, 11), (7, 12), (9, 13)): q[x, y] = (70, 70, 70, 255)
    return im
def main():
    S = Image.open(os.path.join(A, 'sprites/items.png')).convert('RGBA'); T = table(); ref = liquid()
    cells = [(n, i, (chains if n == 'ARTIFACT_CHAINS' else gild)(S.crop((i % 16 * 16, i // 16 * 16, i % 16 * 16 + 16, i // 16 * 16 + 16)))) for n, i in T.items()]
    hero = [(i, paint(s, True)) for i, s in HERO.items()]; tal = [(i, paint(s, True)) for i, s in TAL.items()]; lar = [(i, paint(s, False)) for i, s in LARGE.items()] + [(132, rage())]; sm = [(i, grid(s)) for i, s in SMALL.items()]
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            W = Image.new('RGBA', (12 * 18, 11 * 18), (62, 58, 66, 255)); n = 0
            for t in [ref] + [t for k, (_, i, im) in enumerate(cells) for t in (S.crop((i % 16 * 16, i // 16 * 16, i % 16 * 16 + 16, i // 16 * 16 + 16)), im)] + [t for _, t in hero + tal + lar + sm]:
                W.alpha_composite(t, (n % 12 * 18 + 1, n // 12 * 18 + 1)); n += 1
            W.resize((W.width * 5, W.height * 5), 0).save(a)
    if 'write' not in sys.argv: return
    S.paste(ref, (7 * 16, 63 * 16)); S.save(os.path.join(A, 'sprites/items.png'))
    G = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); [G.paste(im, (k % 8 * 16, k // 8 * 16)) for k, (_, _, im) in enumerate(cells)]; G.save(os.path.join(A, 'sprites/items_gilt.png'))
    open(os.path.join(J, 'GiltSheet.java'), 'w', encoding='utf-8').write('''/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 액체 황금으로 도금한 유물의 그림 (sprites/items_gilt.png). tools/art-src/collector/gold.py가 만드는 파일 — 직접 고치지 말 것
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

public class GiltSheet {

	//도금한 그림의 번호 = BASE + 원래 그림 번호
	public static final int BASE = 1 << 20;

	private static final int[] LOOK = {
''' + '\n'.join('\t\t\tItemSpriteSheet.%s,' % n for n, _, _ in cells) + '''
	};

	private static int slot( int look ){
		for (int i = 0; i < LOOK.length; i++) if (LOOK[i] == look) return i;
		return -1;
	}

	//그 그림을 도금한 것 (도금한 그림이 없으면 그대로)
	public static int of( int look ){ return slot( look ) >= 0 ? BASE + look : look; }

	public static boolean has( int image ){ return image >= BASE && slot( image - BASE ) >= 0; }

	public static int plain( int image ){ return image - BASE; }

	public static int x( int image ){ return slot( image - BASE ) % 8 * 16; }
	public static int y( int image ){ return slot( image - BASE ) / 8 * 16; }
}
''')
    for f, L, c, w, h in (('hero_icons', hero, 8, 16, 512), ('talent_icons', tal, 32, 16, 512), ('large_buffs', lar, 16, 16, 256), ('buffs', sm, 18, 7, 64)):
        p = os.path.join(A, 'interfaces', f + '.png'); im = Image.open(p).convert('RGBA')
        if im.height < h: q = Image.new('RGBA', (im.width, h), (0, 0, 0, 0)); q.paste(im, (0, 0)); im = q
        for i, t in L: x, y = i % c * w, i // c * w; im.paste((0, 0, 0, 0), (x, y, x + w, y + w)); im.alpha_composite(t, (x, y))
        im.save(p)
main()
