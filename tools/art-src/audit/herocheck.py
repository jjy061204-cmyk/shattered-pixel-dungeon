# 설명·이름 함수에서 Dungeon.hero를 확인 없이 쓰는 곳 (제목 화면의 기록장·영웅 선택 화면에서는 영웅이 없음)
import re, glob
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
files=[f for f in glob.glob(ROOT+'**/*.java', recursive=True) if re.search(r'[가-힣]', open(f,encoding='utf-8').read())]
NAMES=r'(desc|info|name|title|description|statsInfo|shortDesc|status|toString|trueName|warningText|abilityInfo|upgradeAbilityStat|targetingPrompt|actionName)'
for f in files:
    s=open(f,encoding='utf-8').read()
    for m in re.finditer(r'public\s+(?:static\s+)?String\s+'+NAMES+r'\s*\(([^)]*)\)\s*\{', s):
        i=m.end(); depth=1
        while depth and i<len(s):
            if s[i]=='{': depth+=1
            elif s[i]=='}': depth-=1
            i+=1
        body=s[m.end():i-1]
        if 'Dungeon.hero' not in body: continue
        guarded = re.search(r'Dungeon\.hero\s*(!=|==)\s*null', body) is not None
        uses = re.findall(r'Dungeon\.hero\.\w+', body)
        if uses and not guarded:
            line=s[:m.start()].count('\n')+1
            print('%s:%d %s(): %s' % (f.replace(ROOT,''), line, m.group(1), sorted(set(uses))[:4]))
