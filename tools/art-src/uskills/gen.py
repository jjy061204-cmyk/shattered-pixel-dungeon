#!/usr/bin/env python3
# spec.py 로부터 전용 아이콘(16x16, 7x7), Java 기술·종 표, 기술 이름 메시지를 만든다
import sys
sys.path.insert(0, '/home/claude/work/uskills')
sys.path.insert(0, '/home/claude/work/tools')
from spec import SPECIES, G
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
OUT = '/home/claude/work/uskills/'

skills = [s for _, _, ss in SPECIES for s in ss]
assert len({s[0] for s in skills}) == len(skills), 'duplicate enum'
for s in skills:
    g = G[s[6]]
    assert len(g) == 7 and all(len(r) == 7 for r in g), s[6]

def rgb(c): return ((c >> 16) & 255, (c >> 8) & 255, c & 255)
def mix(c, t, k): return tuple(int(c[i] * (1 - k) + t[i] * k) for i in range(3))

def large(s):
    col = rgb(s[7]); light = mix(col, (255, 255, 255), 0.55); dark = mix(col, (0, 0, 0), 0.45)
    bg = mix(col, (0, 0, 0), 0.72); border = mix(col, (0, 0, 0), 0.35)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); p = im.load()
    for y in range(16):
        for x in range(16):
            corner = (x in (0, 15)) and (y in (0, 15))
            if corner: continue
            edge = x in (0, 15) or y in (0, 15)
            p[x, y] = (border if edge else bg) + (255,)
    g = G[s[6]]
    for y in range(7):
        for x in range(7):
            ch = g[y][x]
            if ch == '.': continue
            c = col if ch == '#' else light if ch == '+' else dark
            for dy in (0, 1):
                for dx in (0, 1):
                    p[1 + 2 * x + dx, 1 + 2 * y + dy] = c + (255,)
    return im

def small(s):
    col = rgb(s[7]); light = mix(col, (255, 255, 255), 0.55); dark = mix(col, (0, 0, 0), 0.45)
    im = Image.new('RGBA', (8, 8), (0, 0, 0, 0)); p = im.load()
    g = G[s[6]]
    for y in range(7):
        for x in range(7):
            ch = g[y][x]
            if ch == '.': continue
            p[x, y] = (col if ch == '#' else light if ch == '+' else dark) + (255,)
    return im

COLS = 16
rows = (len(skills) + COLS - 1) // COLS
L = Image.new('RGBA', (COLS * 16, rows * 16), (0, 0, 0, 0))
S = Image.new('RGBA', (COLS * 8, rows * 8), (0, 0, 0, 0))
for i, s in enumerate(skills):
    L.paste(large(s), ((i % COLS) * 16, (i // COLS) * 16))
    S.paste(small(s), ((i % COLS) * 8, (i // COLS) * 8))

# 미리보기
pv = L.resize((L.size[0] * 3, L.size[1] * 3), Image.NEAREST)
bg = Image.new('RGBA', pv.size, (40, 40, 48, 255)); bg.paste(pv, (0, 0), pv); bg.save(OUT + 'pv_large.png')

# Java: 고유 기술 열거
BUF = {'Vulnerable': 'Vulnerable.class', 'Poison': 'Poison.class', 'Cripple': 'Cripple.class', 'Terror': 'Terror.class',
       'Paralysis': 'Paralysis.class', 'Vertigo': 'Vertigo.class', 'Bleeding': 'Bleeding.class', 'Hex': 'Hex.class',
       'Charm': 'Charm.class', 'Weakness': 'Weakness.class', 'Chill': 'Chill.class', 'Blindness': 'Blindness.class'}
def num(v):
    if isinstance(v, float) and not v.is_integer(): return '%gf' % v
    return str(int(v))
java = ["\t\t// ── 몬스터마다 고유한 기술 (종마다 3개, 레벨 5·12·20). gen.py 로 만든 표: 전용 아이콘 번호와 빛깔"]
for i, s in enumerate(skills):
    enum, tpl, a, b, cd, buff, glyph, color = s[:8]
    java.append("\t\t%s( Tpl.%s, %s, %s, %d, %s, %d, 0x%06X )," % (enum, tpl, num(a), num(b), cd, BUF[buff] if buff else 'null', i, color))
java.append("")
open(OUT + 'uniques.java', 'w').write('\n'.join(java) + '\n')

sp = []
for name, kind, ss in SPECIES:
    sp.append("\t\t%s( Kind.%s, %s )," % (name, kind, ', '.join('Skill.' + s[0] for s in ss)))
sp[-1] = sp[-1].rstrip(',') + ';'
open(OUT + 'species.java', 'w').write('\n'.join(sp) + '\n')

if len(sys.argv) > 1 and sys.argv[1] == 'write':
    L.save(A + 'interfaces/partner_skills.png')
    S.save(A + 'interfaces/partner_skills_small.png')
    from setprops import set_keys
    M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/actors/'
    P = 'actors.mobs.tamerpartner.skill_'
    set_keys(M + 'actors_ko.properties', {P + s[0].lower(): s[8] for s in skills})
    set_keys(M + 'actors.properties', {P + s[0].lower(): s[9] for s in skills})
    print('written', len(skills), 'skills', L.size)
else:
    print(len(skills), 'skills')
