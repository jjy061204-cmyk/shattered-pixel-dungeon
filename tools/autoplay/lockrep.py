import glob,re,collections,sys
d=collections.defaultdict(lambda:[collections.Counter(),collections.Counter()])
for f in glob.glob('/tmp/fz/ap/r_*/log.txt'):
    L=open(f,encoding='utf8',errors='replace').read().split('\n'); i=0
    while i<len(L):
        if L[i].startswith('AP BUG 교착 위험 | '):
            k=L[i][len('AP BUG 교착 위험 | '):]; side=0; cur=[]; i+=1; a=[]; b=[]
            while i<len(L) and not L[i].startswith('AP ') :
                l=L[i]
                if '차례 스레드:' in l: tgt=a
                elif '그리는 스레드:' in l: tgt=b
                elif l.startswith('        '): tgt.append(l.strip())
                else: break
                i+=1
            d[k][0]['\n      '.join(a[:10])]+=1; d[k][1]['\n      '.join(b[:8])]+=1; continue
        i+=1
pat=sys.argv[1] if len(sys.argv)>1 else '.'
n=int(sys.argv[2]) if len(sys.argv)>2 else 4
for k,(a,b) in d.items():
    if not re.search(pat,k): continue
    print('=====',k)
    for t,c in a.most_common(n): print('  차례 x%d\n      %s'%(c,t))
    for t,c in b.most_common(n): print('  그리기 x%d\n      %s'%(c,t))
