import re, json, os
ROOT='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
iss=open(ROOT+'sprites/ItemSpriteSheet.java').read()
gen=open(ROOT+'items/Generator.java').read()
consts={}
def xy(x,y): return (x-1)+16*(y-1)
for m in re.finditer(r'static final int (\w+)\s*=\s*([^;]+);',iss):
    consts[m.group(1)]=m.group(2).strip()
def val(n):
    e=consts[n]
    e=re.sub(r'xy\((\d+),\s*(\d+)\)',lambda m:str(xy(int(m.group(1)),int(m.group(2)))),e)
    e=re.sub(r'[A-Z_][A-Z0-9_]*',lambda m:str(val(m.group(0))),e)
    return eval(e)
rects={m.group(1):(int(m.group(2)),int(m.group(3))) for m in re.finditer(r'assignItemRect\((\w+),\s*(\d+),\s*(\d+)\)',iss)}
forms=[]
for t in range(1,6):
    blk=re.search(r'WEP_T%d\.classes = new Class<\?>\[\]\{(.*?)\};\s*WEP_T%d\.defaultProbs = new float\[\]\{(.*?)\}'%(t,t),gen,re.S)
    cls=[c.strip().split('.')[-2] if c.strip().endswith('.class') else None for c in re.sub(r'//.*','',blk.group(1)).split(',') if c.strip()]
    probs=[float(p) for p in blk.group(2).split(',')]
    for c,p in zip(cls,probs):
        if p<=0 or c=='MagesStaff': continue
        src=open(ROOT+'items/weapon/melee/%s.java'%c).read()
        im=re.search(r'image\s*=\s*ItemSpriteSheet\.(\w+)',src).group(1)
        forms.append(dict(tier=t,cls=c,img=im,idx=val(im),rect=rects.get(im,(16,16))))
json.dump(forms,open('/home/claude/work/mk/forms/forms.json','w'),indent=0)
for f in forms: print(f)
print(len(forms))
