# 소환수 시트를 모두 만들어 sprites/summons/<이름>.png 로 씀 + 확인용 모음 (3판: px3)
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px3
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'summons')
TIERS = ('tier1', 'tier2', 'tier3', 'evo')   # 4성은 epic/build4.py (12-22 밤 정밀판, tier4.py는 예전 판), 5성 전설은 legends.py (원작 영웅 도트 바탕)
SIZES = {}
JAVA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'java', 'com', 'shatteredpixel',
                    'shatteredpixeldungeon', 'sprites', 'SummonSprite.java')

def write_java():
    """SummonSprite의 칸 크기를 그림에 맞춤 (넘치는 종은 칸이 넓어짐)"""
    import re
    s = open(JAVA).read()
    for name, (w, h) in SIZES.items():
        s, n = re.subn(r'("sprites/summons/%s\.png", )\d+, \d+' % re.escape(name), r'\g<1>%d, %d' % (w, h), s)
        if n != 1: print('WARN java size', name, n)
    open(JAVA, 'w').write(s)

# 12-22 2판: 재질 결 (px3 'fur'·'scale'·'stone'·'cloth'·'leaf'·'metal') — 종: {글자: 결}
TEXTURES = {
 'goblin': {'V': 'cloth'}, 'earth_wisp': {'R': 'stone', 'r': 'stone'}, 'mud_golem': {'M': 'stone'},
 'horn_rabbit': {'H': 'fur', 'B': 'fur'}, 'mushling': {'S': 'cloth'},
 'stone_golem': {'S': 'stone', 'H': 'stone', 'a': 'stone', 'b': 'stone'}, 'kobold': {'R': 'scale', 'V': 'cloth'},
 'goblin_shaman': {'R': 'cloth', 'T': 'cloth'}, 'gray_wolf': {'B': 'fur', 'F': 'fur'},
 'spike_turtle': {'S': 'scale', 'U': 'scale'}, 'sapling': {'L': 'leaf', 'l': 'leaf', 'T': 'stone'},
 'frog_knight': {'B': 'metal', 'G': 'scale'}, 'cockatrice': {'B': 'fur', 'H': 'fur'},
 'lizardman': {'H': 'scale', 'V': 'cloth'}, 'rock_golem': {'R': 'stone', 'H': 'stone', 'a': 'stone', 'b': 'stone'},
 'magitech': {'Y': 'metal'}, 'elf_archer': {'C': 'cloth'}, 'orc_warrior': {'A': 'cloth'},
 'centaur': {'D': 'fur', 'C': 'cloth'}, 'salamander': {'R': 'scale'}, 'dark_elf': {'Q': 'cloth', 'C': 'cloth'},
 'monolith_golem': {'S': 'stone', 'H': 'stone', 'a': 'stone', 'b': 'stone'}, 'minotaur': {'B': 'fur'},
 'harpy': {'T': 'fur'}, 'siren': {'D': 'cloth'}, 'mermaid': {'T': 'scale'},
 'griffin': {'B': 'fur'}, 'unicorn': {'B': 'fur', 'H': 'fur'}, 'dullahan': {'C': 'cloth'},
}

def textured(name, s):
    tx = TEXTURES.get(name)
    if not tx: return s
    s = dict(s); m = dict(s['mat'])
    for k, f in tx.items():
        if k in m:
            v = m[k]
            m[k] = (v[0], ((v[1] if len(v) > 1 else '') + ' ' + f).strip()) + tuple(v[2:])
    s['mat'] = m
    return s

def all_specs(only=None):
    specs = []
    for mod in TIERS:
        if only and mod not in only: continue
        try: m = __import__(mod)
        except ImportError as e:
            print('skip', mod, e); continue
        specs += [(mod, k, textured(k, v)) for k, v in m.SPECS.items()]
    return specs

def check(name, s):
    for k in ('A', 'B', 'C', 'C0'):
        if isinstance(s.get(k), list):
            if len(s[k]) != s['H']: print('WARN rows', name, k, len(s[k]))
            for i, r in enumerate(s[k]):
                if len(r) != s['W']: print('WARN', name, k, i, len(r))
    for k in ('legsB', 'legsB2'):
        if k in s:
            for i, r in enumerate(s[k][1]):
                if len(r) != s['W']: print('WARN', name, k, i, len(r))

def main(preview=None, only=None, write=True):
    sheets = []
    for mod, name, s in all_specs(only):
        check(name, s)
        sh = px3.build(s)
        if write:
            os.makedirs(OUT, exist_ok=True)
            sh.save(os.path.join(OUT, name + '.png'))
        sheets.append((name, sh))
        SIZES[name] = sh.info['frame']
    if write:
        write_java()
        import idle; idle.main()      # 고유 대기 동작을 이어 붙임
        import legends
        legends.main()
    if preview:
        k = 4
        W = max(sh.width for _, sh in sheets) * k + 10
        Hh = sum(sh.height * k + 6 for _, sh in sheets) + 6
        pv = Image.new('RGBA', (W, Hh), (70, 66, 80, 255)); y = 4
        for _, sh in sheets:
            pv.alpha_composite(sh.resize((sh.width * k, sh.height * k), Image.NEAREST), (5, y)); y += sh.height * k + 6
        pv.save(preview)
    print(len(sheets), 'sheets')
    return sheets

if __name__ == '__main__':
    args = sys.argv[1:]
    only = [a for a in args if a.startswith('tier')]
    pv = [a for a in args if a.endswith('.png')]
    main(pv[0] if pv else None, only or None, write='--nowrite' not in args)

def roster(path, k=5):
    """별마다 한 줄, 첫 장(서 있는 모습)만 모아 보기"""
    rows = []
    for mod in TIERS:
        m = __import__(mod)
        r = []
        for nm, v in m.SPECS.items():
            b = px3.build(textured(nm, v)); fw, fh = b.info['frame']; r.append(b.crop((0, 0, fw, fh)))
        rows.append(r)
    import legends, os as _os
    lr = []
    for n in legends.LEGENDS:      # 게임에 쓰는 파일 그대로 (48칸 정밀판은 0.5배로 줄여 게임 크기로)
        im = Image.open(_os.path.join(legends.OUT, 'legend_' + n + '.png')).convert('RGBA')
        f = im.height; fr = im.crop((0, 0, f, f))
        if f > 20: fr = fr.resize((f // 2, f // 2), Image.LANCZOS)
        lr.append(fr)
    rows.append(lr)
    cw = 22 * k + 8
    W = max(len(r) for r in rows) * cw + 40
    H = len(rows) * (22 * k + 14) + 10
    pv = Image.new('RGBA', (W, H), (62, 58, 72, 255))
    for j, r in enumerate(rows):
        for i, im in enumerate(r):
            x = 30 + i * cw + (22 - im.width) * k // 2
            y = 8 + j * (22 * k + 14) + (22 - im.height) * k
            pv.alpha_composite(im.resize((im.width * k, im.height * k), Image.NEAREST), (x, y))
    pv.save(path)
