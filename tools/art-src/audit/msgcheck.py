# 모드 자바 코드의 Messages.get(...) 호출을 찾아, 한국어·영어 글귀 파일에 그 키가 있는지 검사
import re, os, sys, glob
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
MSG='/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
PKG='com.shatteredpixel.shatteredpixeldungeon.'

def load_props(lang_suffix):
    keys=set()
    for f in glob.glob(MSG+'*/*.properties'):
        base=os.path.basename(f)
        if lang_suffix=='' and re.search(r'_[a-z]{2}(_[A-Z]{2})?\.properties$', base): continue
        if lang_suffix and not base.endswith('_'+lang_suffix+'.properties'): continue
        for line in open(f, encoding='utf-8'):
            line=line.strip()
            if not line or line.startswith('#') or '=' not in line: continue
            k=line.split('=',1)[0].strip().lower()
            keys.add(k)
    return keys
KO=load_props('ko'); EN=load_props('')

# 클래스 색인: 단순 이름 -> [(전체 키 접두사, 부모 단순 이름)]
classes={}
files=glob.glob(ROOT+'**/*.java', recursive=True)
src_of={}
for f in files:
    s=open(f,encoding='utf-8').read()
    src_of[f]=s
    pkg=re.search(r'package\s+([\w.]+);',s).group(1)
    rel=pkg.replace(PKG.rstrip('.'),'').lstrip('.')
    # 중첩 클래스 추적 (중괄호 깊이)
    stack=[]
    depth=0
    i=0
    toks=re.finditer(r'(\{|\}|\b(?:class|interface|enum)\s+(\w+)(?:<[^{]*?>)?(?:\s+extends\s+([\w.<>]+))?)',s)
    pending=None
    for m in toks:
        t=m.group(0)
        if t=='{':
            depth+=1
            if pending:
                stack.append((pending[0],depth,pending[1]))
                full='$'.join(x[0] for x in stack)
                classes.setdefault(pending[0],[]).append(((rel+'.' if rel else '')+full, (pending[1] or '').split('.')[-1].split('<')[0], f))
                pending=None
        elif t=='}':
            if stack and stack[-1][1]==depth: stack.pop()
            depth-=1
        else:
            pending=(m.group(2), m.group(3))

def prefixes(simple, seen=None):
    """그 클래스와 부모들의 키 접두사"""
    seen=seen or set()
    out=[]
    for (full,parent,f) in classes.get(simple,[]):
        out.append(full.lower())
        if parent and parent not in seen:
            seen.add(parent)
            out+=prefixes(parent,seen)
    return out

_subcache={}
def subclasses(simple, seen=None):
    if seen is None:
        if simple in _subcache: return _subcache[simple]
        seen=set([simple])
    res=[]
    for name,lst in classes.items():
        for (full,parent,f) in lst:
            if parent==simple and name not in seen:
                seen.add(name)
                res.append(name); res+=subclasses(name, seen)
    _subcache[simple]=res
    return res

def enclosing(s, pos, fpath):
    # pos 위치를 감싸는 가장 안쪽 클래스 이름
    pkgless=None
    best=None
    depth=0; stack=[]; pending=None
    for m in re.finditer(r'(\{|\}|\b(?:class|interface|enum)\s+(\w+))',s):
        if m.start()>pos: break
        t=m.group(0)
        if t=='{':
            depth+=1
            if pending: stack.append((pending,depth)); pending=None
        elif t=='}':
            if stack and stack[-1][1]==depth: stack.pop()
            depth-=1
        else: pending=m.group(2)
    return stack[-1][0] if stack else None

call=re.compile(r'Messages\.get\(\s*([\w.]+?)(\.class|\.this)?\s*,\s*"([^"]+)"')
dyn=re.compile(r'Messages\.get\(\s*([\w.]+?)(\.class|\.this)?\s*,\s*([^",)][^,)]*)')
target = sys.argv[1:] or [f for f in files if re.search(r'[가-힣]', src_of[f])]
missing=[]
for f in target:
    s=src_of[f]
    for m in call.finditer(s):
        who, suf, key = m.group(1), m.group(2), m.group(3)
        if who=='this' or suf=='.this':
            cls = enclosing(s, m.start(), f) if who=='this' else who.split('.')[-1]
        else:
            cls = who.split('.')[-1]
        cands = prefixes(cls)
        subs = subclasses(cls)
        for sc in subs: cands += prefixes(sc)
        found_ko = any((p+'.'+key).lower() in KO for p in cands)
        found_en = any((p+'.'+key).lower() in EN for p in cands)
        if not (found_ko and found_en):
            line=s[:m.start()].count('\n')+1
            missing.append((f.replace(ROOT,''), line, cls, key, found_ko, found_en))
for x in missing:
    print('%s:%d  %s."%s"  ko=%s en=%s' % x)
print('total missing:', len(missing))
