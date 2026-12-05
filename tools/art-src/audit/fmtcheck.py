# Messages.get(cls, "key", args...) 호출의 인자 수·형식과 글귀의 %d/%s 자리가 맞는지 검사 (ko·en 모두)
import re, glob, os
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
MSG='/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
def load(suffix):
    d={}
    for f in glob.glob(MSG+'*/*.properties'):
        b=os.path.basename(f)
        if suffix=='' and re.search(r'_[a-z]{2}(_[A-Z]{2})?\.properties$',b): continue
        if suffix and not b.endswith('_'+suffix+'.properties'): continue
        for l in open(f,encoding='utf-8'):
            if '=' in l and not l.lstrip().startswith('#'):
                k,v=l.split('=',1); d[k.strip().lower()]=v.rstrip('\n')
    return d
KO=load('ko'); EN=load('')
exec(open('/home/claude/work/audit/msgcheck.py').read().split("call=re.compile")[0].split("KO=load_props")[0].replace("def load_props","def _lp"))  # reuse class index helpers
# re-run the class indexer from msgcheck (prefixes/subclasses/enclosing)
src=open('/home/claude/work/audit/msgcheck.py').read()
idx_code=src[src.index('# 클래스 색인'):src.index("call=re.compile")]
exec(idx_code)
spec=re.compile(r'%(?:(\d+)\$)?[-#+ 0,(]*\d*(?:\.\d+)?([a-zA-Z%])')
def specs(v):
    out=[]; i=0
    for m in spec.finditer(v):
        if m.group(2)=='%': continue
        out.append((int(m.group(1)) if m.group(1) else None, m.group(2)))
    return out
def split_args(s, start):
    # start: index right after the key string's closing quote; returns list of arg strings until matching ')'
    depth=0; args=[]; cur=''; i=start; instr=False
    while i<len(s):
        c=s[i]
        if instr:
            cur+=c
            if c=='\\': cur+=s[i+1]; i+=2; continue
            if c=='"': instr=False
        elif c=='"': instr=True; cur+=c
        elif c in '([{': depth+=1; cur+=c
        elif c in ')]}':
            if depth==0:
                if cur.strip(): args.append(cur.strip())
                return args
            depth-=1; cur+=c
        elif c==',' and depth==0:
            if cur.strip(): args.append(cur.strip())
            cur=''
        else: cur+=c
        i+=1
    return args
call=re.compile(r'Messages\.get\(\s*([\w.]+?)(\.class|\.this)?\s*,\s*"([^"]+)"\s*')
files=[f for f in glob.glob(ROOT+'**/*.java', recursive=True) if re.search(r'[가-힣]', open(f,encoding='utf-8').read())]
def argkind(a):
    a=a.strip()
    if a.startswith('"') or re.search(r'\.(title|name|trueName|toString|dispTurns|desc|getName|getSimpleName)\(\)\s*\)*$', a) or 'titleCase' in a or 'decimalFormat' in a: return 's'
    if re.search(r'\d+(\.\d+)?f\b', a) and not re.search(r'Math\.(round|ceil|floor)|\(int\)', a): return 'f?'
    return '?'
probs=0
for f in files:
    s=open(f,encoding='utf-8').read()
    for m in call.finditer(s):
        who,suf,key=m.groups()
        rest=s[m.end():]
        if rest.startswith(','):
            args=split_args(s, m.end()+1)
        else:
            args=[]
        if who=='this' or suf=='.this': cls=enclosing(s,m.start(),f) if who=='this' else who.split('.')[-1]
        else: cls=who.split('.')[-1]
        cands=prefixes(cls)
        for sc in subclasses(cls): cands+=prefixes(sc)
        for lang,D in (('ko',KO),('en',EN)):
            v=None
            for p in cands:
                if (p+'.'+key).lower() in D: v=D[(p+'.'+key).lower()]; break
            if v is None: continue
            sp=specs(v)
            if not sp and not args: continue
            # 필요한 인자 수
            need=0; pos=0; kinds={}
            for (n,t) in sp:
                if n is None: pos+=1; n=pos
                need=max(need,n); kinds.setdefault(n,set()).add(t)
            line=s[:m.start()].count('\n')+1
            if need>len(args):
                print('[인자 부족] %s:%d %s.%s (%s) 필요 %d, 줌 %d :: %s' % (f.replace(ROOT,''),line,cls,key,lang,need,len(args),v[:70])); probs+=1
            for n,ts in kinds.items():
                if n-1 < len(args):
                    k=argkind(args[n-1])
                    if 'd' in ts and k=='s':
                        print('[형식] %s:%d %s.%s (%s) %%d 자리에 글자: %s' % (f.replace(ROOT,''),line,cls,key,lang,args[n-1][:50])); probs+=1
                    if 'd' in ts and k=='f?':
                        print('[형식?] %s:%d %s.%s (%s) %%d 자리에 실수일 수 있음: %s' % (f.replace(ROOT,''),line,cls,key,lang,args[n-1][:60])); probs+=1
print('problems:',probs)
