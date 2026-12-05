import sys, json
def set_keys(path, kv, remove=()):
    lines=open(path,encoding='utf-8').read().split('\n')
    idx={}
    for i,l in enumerate(lines):
        if '=' in l and not l.startswith('#'):
            idx[l.split('=',1)[0]]=i
    last=None
    for k,v in kv.items():
        if k in idx:
            lines[idx[k]]=k+"="+v.replace("\n","\\n"); last=idx[k]
    # 새 키: 같은 접두어의 마지막 줄 뒤에
    for k,v in kv.items():
        if k in idx: continue
        pre=k.rsplit('.',1)[0]+'.'
        pos=None
        for i,l in enumerate(lines):
            if l.startswith(pre): pos=i
        if pos is None: pos=len(lines)-1
        lines.insert(pos+1,k+"="+v.replace("\n","\\n"))
    lines=[l for l in lines if not any(l.startswith(r+'=') for r in remove)]
    open(path,'w',encoding='utf-8').write('\n'.join(lines))
