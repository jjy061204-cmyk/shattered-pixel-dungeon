#!/usr/bin/env python3
# fzsum.py 결과폴더 [--full] [정규식] : 기록들에서 BUG를 모아 종류별로 셈
import sys,os,re,glob,collections
D=sys.argv[1]; full='--full' in sys.argv; pat=[a for a in sys.argv[2:] if a!='--full']; pat=re.compile(pat[0]) if pat else None
cnt=collections.Counter(); jobs=collections.defaultdict(set); samp={}; acts=0; ends=collections.Counter(); did=collections.Counter()
for f in sorted(glob.glob(D+'/ap/r_*/log.txt')):
    j=f.split('/')[-2][2:]; L=open(f,encoding='utf8',errors='replace').read().split('\n'); i=0; ended=False
    while i<len(L):
        l=L[i]
        if l.startswith('AP BUG '):
            sig=l[7:]; b=[l]; i+=1
            while i<len(L) and not L[i].startswith('AP '): b.append(L[i]); i+=1
            jobs[sig].add(j); samp.setdefault(sig,[]).append((j,'\n'.join(b))); cnt[sig]+=0; continue
        if l.startswith('AP END '):
            m=re.match(r'AP END (\S+) 판 (\d+) 동작 (\d+)',l)
            if m: ends[m.group(1)]+=1; acts+=int(m.group(3))
            m=re.search(r'한 일 \{(.*)\}',l)
            if m:
                for q in m.group(1).split(', '):
                    if '=' in q: k,v=q.rsplit('=',1); did[k]+=int(v)
            i+=1
            while i<len(L) and L[i].startswith('   합 '):
                m=re.match(r'   합 (\d+) (.*)',L[i]); cnt[m.group(2)]+=int(m.group(1)); i+=1
            continue
        i+=1
print('끝',dict(ends),'동작',acts,'종류',len(cnt))
if '--did' in sys.argv: print(did.most_common(400))
for s,n in sorted(cnt.items(),key=lambda x:(x[0].split('|')[0],-x[1])):
    if pat and not pat.search(s): continue
    print('%5d %-3d %s'%(n,len(jobs[s]),s[:260]))
    if full and s in samp: print(samp[s][0][0]); print(samp[s][0][1][:5200])
