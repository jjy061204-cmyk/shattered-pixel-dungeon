# Dungeon.level.mobs / heaps / blobs를 돌면서 그 안에서 몹을 죽이거나 더하는 곳 (동시 수정 예외 위험)
import re, glob
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
files=[f for f in glob.glob(ROOT+'**/*.java', recursive=True) if re.search(r'[가-힣]', open(f,encoding='utf-8').read())]
for f in files:
    s=open(f,encoding='utf-8').read()
    for m in re.finditer(r'for\s*\(\s*(?:final\s+)?\w+\s+\w+\s*:\s*(Dungeon\.level\.mobs|level\.mobs|mobs|Dungeon\.level\.heaps\.valueList\(\)|hero\.buffs\(\)|buffs\(\)|target\.buffs\(\))\s*\)\s*\{', s):
        i=m.end(); depth=1
        while depth and i<len(s):
            if s[i]=='{': depth+=1
            elif s[i]=='}': depth-=1
            i+=1
        body=s[m.end():i-1]
        risky=re.findall(r'\.(damage|die|destroy|detach|add|remove|GameScene\.add|affect|prolong|spawnMob|release|snuff|light|fall|summon)\s*\(|Buff\.(affect|prolong|append)|GameScene\.add', body)
        if risky:
            line=s[:m.start()].count('\n')+1
            print('%s:%d over %s: %s' % (f.replace(ROOT,''), line, m.group(1), sorted(set(str(r) for r in risky))[:5]))
