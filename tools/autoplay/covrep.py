#!/usr/bin/env python3
# covrep.py cov.xml.gz [cov2.xml.gz …] [--files] [--show 정규식] : 모드가 더하거나 고친 줄 가운데 봇이 한 번도 밟지 않은 줄
import sys,gzip,re,os,subprocess,collections
import xml.etree.ElementTree as ET
S='/home/claude/shattered-pixel-dungeon'; O='/home/claude/orig'
a=[x for x in sys.argv[1:] if x.endswith('.gz')]; show=sys.argv[sys.argv.index('--show')+1] if '--show' in sys.argv else None
hit=collections.defaultdict(set); seen=collections.defaultdict(set)
for f in a:
    for ev,e in ET.iterparse(gzip.open(f)):
        if e.tag=='package':
            for s in e.findall('sourcefile'):
                k=e.get('name')+'/'+s.get('name')
                for l in s.findall('line'):
                    n=int(l.get('nr')); seen[k].add(n)
                    if int(l.get('ci'))>0: hit[k].add(n)
            e.clear()
tot=cov=0; rows=[]
for k in sorted(seen):
    p=None
    for r in ('core','SPD-classes'):
        q='%s/%s/src/main/java/%s'%(S,r,k)
        if os.path.exists(q): p=q; o='%s/%s/src/main/java/%s'%(O,r,k)
    if not p: continue
    if os.path.exists(o):
        ch=set()
        for m in re.finditer(r'^\d+(?:,\d+)?[ac](\d+)(?:,(\d+))?$',subprocess.run(['diff',o,p],capture_output=True,text=True,errors='replace').stdout,re.M):
            ch|=set(range(int(m.group(1)),int(m.group(2) or m.group(1))+1))
        mine=seen[k]&ch; tag='*'
    else: mine=seen[k]; tag=' '
    if not mine: continue
    miss=mine-hit[k]; tot+=len(mine); cov+=len(mine)-len(miss)
    if miss: rows.append((len(miss),len(mine),tag,k,p,miss))
print('모드 줄 %d 밟은 줄 %d (%.1f%%)'%(tot,cov,100*cov/max(1,tot)))
rows.sort(key=lambda r:-r[0])
for n,m,tag,k,p,miss in rows:
    short=k.replace('com/shatteredpixel/shatteredpixeldungeon/','')
    if show is None: print('%4d/%-4d %s %s'%(n,m,tag,short)); continue
    if not re.search(show,short): continue
    print('=====',short,'%d/%d'%(n,m)); L=open(p,encoding='utf8').read().split('\n'); last=0
    for i in sorted(miss):
        if last and i>last+1: print('   ⋯')
        print('%5d %s'%(i,L[i-1].strip()[:200])); last=i
