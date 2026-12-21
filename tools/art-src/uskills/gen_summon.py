#!/usr/bin/env python3
# 소환수 기술 (summon_spec.py) → 전용 아이콘을 partner_skills(.png/_small.png) 120번 칸부터 이어 붙이고,
#  Java 표(TamerPartner.Skill·Species 사이에 넣을 줄)와 기술 이름 문구(ko/en)를 만든다.
#  사용: python3 gen_summon.py [write]   (write: 그림·문구·자바를 실제 파일에 씀)
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from spec import G
from summon_spec import SUMMONS, SHARED
from PIL import Image

ROOT = os.path.join(HERE, '..', '..', '..')
A = os.path.join(ROOT, 'core', 'src', 'main', 'assets') + '/'
JAVA = os.path.join(ROOT, 'core', 'src', 'main', 'java', 'com', 'shatteredpixel', 'shatteredpixeldungeon', 'actors', 'mobs', 'TamerPartner.java')
BASE = 120   # 테이머 동료 고유 기술 아이콘 0~119 다음부터

def rgb(c): return ((c >> 16) & 255, (c >> 8) & 255, c & 255)
def mix(c, t, k): return tuple(int(c[i] * (1 - k) + t[i] * k) for i in range(3))

def large(glyph, color, shared=False):
    col = rgb(color); light = mix(col, (255, 255, 255), 0.55); dark = mix(col, (0, 0, 0), 0.45)
    bg = mix(col, (0, 0, 0), 0.72 if not shared else 0.8); border = mix(col, (0, 0, 0), 0.35) if not shared else (150, 150, 160)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); p = im.load()
    for y in range(16):
        for x in range(16):
            if (x in (0, 15)) and (y in (0, 15)): continue
            p[x, y] = (border if (x in (0, 15) or y in (0, 15)) else bg) + (255,)
    for y in range(7):
        for x in range(7):
            ch = G[glyph][y][x]
            if ch == '.': continue
            c = col if ch == '#' else light if ch == '+' else dark
            for dy in (0, 1):
                for dx in (0, 1):
                    p[1 + 2 * x + dx, 1 + 2 * y + dy] = c + (255,)
    return im

def small(glyph, color):
    col = rgb(color); light = mix(col, (255, 255, 255), 0.55); dark = mix(col, (0, 0, 0), 0.45)
    im = Image.new('RGBA', (8, 8), (0, 0, 0, 0)); p = im.load()
    for y in range(7):
        for x in range(7):
            ch = G[glyph][y][x]
            if ch == '.': continue
            p[x, y] = (col if ch == '#' else light if ch == '+' else dark) + (255,)
    return im

BUF = {'Vulnerable', 'Poison', 'Cripple', 'Terror', 'Paralysis', 'Vertigo', 'Bleeding', 'Hex', 'Charm', 'Weakness', 'Chill',
       'Blindness', 'Burning', 'Roots', 'Ooze'}
def num(v):
    if isinstance(v, float) and not v.is_integer(): return '%gf' % v
    return str(int(v))

def build():
    icons, java, names_ko, names_en = [], [], {}, {}
    idx = BASE
    java.append("\t\t// ── 소환사의 소환수 고유 기술 (종마다 5개, 레벨 3·8·14·20·26). uskills/gen_summon.py 로 만든 표")
    for sp, kind, ss in SUMMONS:
        for (enum, tpl, a, b, cd, buff, glyph, color, ko, en) in ss:
            assert buff is None or buff in BUF, buff
            java.append("\t\t%s( Tpl.%s, %s, %s, %d, %s, %d, 0x%06X )," % (enum, tpl, num(a), num(b), cd,
                        (buff + '.class') if buff else 'null', idx, color))
            icons.append((glyph, color, False)); names_ko[enum] = ko; names_en[enum] = en; idx += 1
    java.append("\t\t// ── 소환수 계통 공용 기술 (수수한 능력 상승)")
    for kind, ss in SHARED.items():
        for (enum, lv, cost, tpl, a, b, ko, en, glyph, color) in ss:
            java.append("\t\t%s( Tpl.%s, %s, %s, %d, %d, %d, 0x%06X, true )," % (enum, tpl, num(a), num(b), lv, cost, idx, color))
            icons.append((glyph, color, True)); names_ko[enum] = ko; names_en[enum] = en; idx += 1
    species = ["\t\t// 소환사의 소환수 (종마다 고유 기술 5개)"]
    for sp, kind, ss in SUMMONS:
        species.append("\t\tSM_%s( Kind.%s, %s )," % (sp, kind, ', '.join('Skill.' + s[0] for s in ss)))
    pools = {}
    for kind, ss in SHARED.items():
        pools[kind] = ', '.join(s[0] for s in ss)
    return icons, java, species, pools, names_ko, names_en

def write_icons(icons, preview=None):
    L = Image.open(A + 'interfaces/partner_skills.png').convert('RGBA')
    S = Image.open(A + 'interfaces/partner_skills_small.png').convert('RGBA')
    total = BASE + len(icons)
    rows = (total + 15) // 16
    if L.height < rows * 16:
        nl = Image.new('RGBA', (256, rows * 16), (0, 0, 0, 0)); nl.paste(L, (0, 0)); L = nl
        ns = Image.new('RGBA', (128, rows * 8), (0, 0, 0, 0)); ns.paste(S, (0, 0)); S = ns
    for i, (g, c, sh) in enumerate(icons):
        k = BASE + i
        L.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), ((k % 16) * 16, (k // 16) * 16))
        L.paste(large(g, c, sh), ((k % 16) * 16, (k // 16) * 16))
        S.paste(Image.new('RGBA', (8, 8), (0, 0, 0, 0)), ((k % 16) * 8, (k // 16) * 8))
        S.paste(small(g, c), ((k % 16) * 8, (k // 16) * 8))
    L.save(A + 'interfaces/partner_skills.png'); S.save(A + 'interfaces/partner_skills_small.png')
    if preview:
        pv = L.resize((L.width * 3, L.height * 3), Image.NEAREST)
        bg = Image.new('RGBA', pv.size, (40, 40, 48, 255)); bg.alpha_composite(pv); bg.save(preview)

def write_java(java, species, pools):
    s = open(JAVA).read()
    begin, end = '\t\t// ── 소환사의 소환수 고유 기술', '\t\t//희귀 몬스터 전용 기술'
    if begin in s:
        s = s[:s.index(begin)] + s[s.index(end):]
    s = s.replace(end, '\n'.join(java) + '\n\n' + end, 1)
    b2, e2 = '\t\t// 소환사의 소환수 (종마다', '\t\tGENERIC_MELEE( Kind.MELEE, Skill.GEN_M_SMASH'
    if b2 in s:
        s = s[:s.index(b2)] + s[s.index(e2):]
    s = s.replace(e2, '\n'.join(species) + '\n' + e2, 1)
    # 계통 공용 기술 묶음
    pat = re.compile(r'(\t\t//소환수 계통 공용 기술 묶음 \(gen_summon\.py\)\n).*?(\t\t//묶음 끝\n)', re.S)
    body = ''.join('\t\tSUMMON_POOL.put( Kind.%s, new Skill[]{ %s } );\n' % (k, ', '.join('Skill.' + x for x in v.split(', '))) for k, v in pools.items())
    if pat.search(s):
        s = pat.sub(lambda m: m.group(1) + body + m.group(2), s)
    else:
        raise SystemExit('SUMMON_POOL 자리가 없음')
    open(JAVA, 'w').write(s)

if __name__ == '__main__':
    icons, java, species, pools, ko, en = build()
    print(len(icons), 'icons')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        write_icons(icons, sys.argv[2] if len(sys.argv) > 2 else None)
        write_java(java, species, pools)
        from setprops import set_keys
        M = os.path.join(A, 'messages', 'actors') + '/'
        P = 'actors.mobs.tamerpartner.skill_'
        set_keys(M + 'actors_ko.properties', {P + k.lower(): v for k, v in ko.items()})
        set_keys(M + 'actors.properties', {P + k.lower(): v for k, v in en.items()})
        print('written')
