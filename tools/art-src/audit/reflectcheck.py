# 저장 파일에서 다시 만들어지는 클래스(버프·아이템·몹 등)가 '정적 중첩 클래스 + 인자 없는 생성자'인지 검사
import re, glob
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
files=[f for f in glob.glob(ROOT+'**/*.java', recursive=True)]
mod=[f for f in files if re.search(r'[가-힣]', open(f,encoding='utf-8').read())]
BASES=r'(Buff|FlavourBuff|CounterBuff|ShieldBuff|AllyBuff|Item|Weapon|MeleeWeapon|MissileWeapon|Armor|Artifact|Ring|Wand|Potion|Scroll|Food|Mob|NPC|DirectableAlly|Blob|Actor|Plant|Trap|Spell|Bag|Bomb|Enchantment|Glyph|Gold|Seed|Stone|Runestone|Heap|Room|Level|\w*Buff|\w*Mob|\w*Spirit|\w*Prop)'
for f in mod:
    s=open(f,encoding='utf-8').read()
    depth=0
    for m in re.finditer(r'\{|\}|((?:public|private|protected|static|abstract|final|\s)*)\bclass\s+(\w+)(?:<[^>]*>)?\s+extends\s+([\w.]+)', s):
        t=m.group(0)
        if t=='{': depth+=1; continue
        if t=='}': depth-=1; continue
        mods=m.group(1) or ''
        name=m.group(2); base=m.group(3).split('.')[-1]
        if not re.fullmatch(BASES, base): continue
        nested = depth>=1
        line=s[:m.start()].count('\n')+1
        probs=[]
        if nested and 'static' not in mods: probs.append('중첩인데 static 아님')
        if 'private' in mods or 'protected' in mods: probs.append('public 아님')
        # 생성자 검사: 인자 있는 생성자만 있고 인자 없는 것이 없으면
        ctor_args=re.findall(r'\b'+name+r'\s*\(([^)]*)\)\s*\{', s)
        if ctor_args and all(a.strip() for a in ctor_args) and 'abstract' not in mods:
            probs.append('인자 없는 생성자 없음 '+str(ctor_args[:2]))
        if probs and 'abstract' not in mods:
            print('%s:%d class %s extends %s  -> %s' % (f.replace(ROOT,''), line, name, base, probs))
