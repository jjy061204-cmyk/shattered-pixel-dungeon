# 저장(storeInBundle)과 불러오기(restoreFromBundle)의 키가 짝이 맞는지, 리플렉션으로 만들 수 없는 클래스가 있는지
import re, glob
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
files=[f for f in glob.glob(ROOT+'**/*.java', recursive=True) if re.search(r'[가-힣]', open(f,encoding='utf-8').read())]

def method_body(s, name):
    out=[]
    for m in re.finditer(r'void\s+'+name+r'\s*\(\s*Bundle\s+(\w+)\s*\)\s*\{', s):
        i=m.end(); depth=1
        while depth and i<len(s):
            if s[i]=='{': depth+=1
            elif s[i]=='}': depth-=1
            i+=1
        out.append((m.start(), s[m.end():i-1], m.group(1)))
    return out

for f in files:
    s=open(f,encoding='utf-8').read()
    stores=method_body(s,'storeInBundle'); restores=method_body(s,'restoreFromBundle')
    if not stores and not restores: continue
    # 메서드를 클래스 위치 순서대로 짝지음 (같은 파일 안 중첩 클래스 여러 개)
    pairs=[]
    for (pos,body,var) in stores:
        # 다음 restore 중 가장 가까운 것
        cand=[r for r in restores if r[0]>pos]
        if not cand: cand=restores
        r=min(cand,key=lambda r:abs(r[0]-pos)) if cand else None
        pairs.append(((pos,body,var),r))
    for (st, rs) in pairs:
        pos,body,var=st
        put=set(re.findall(var+r'\.put\(\s*([\w."]+)\s*,', body))
        got=set()
        if rs:
            rb,rv=rs[1],rs[2]
            got=set(re.findall(rv+r'\.(?:get\w*|contains)\(\s*([\w."]+)', rb))
        miss_r=[k for k in put if k not in got]
        miss_p=[k for k in got if k not in put]
        if miss_r or miss_p:
            line=s[:pos].count('\n')+1
            print('%s:%d  저장만:%s  불러오기만:%s' % (f.replace(ROOT,''), line, miss_r, miss_p))
