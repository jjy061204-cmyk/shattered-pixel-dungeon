# 형식 문자(%d, %s …)가 들어 있어 String.format을 거칠 글귀 안에, %%로 쓰지 않은 맨 % 기호가 있는지 (ko·en)
# 자바는 이런 글귀를 형식화하다 예외를 내고, 녹픽던은 그때 글귀를 형식화하지 않은 채로(%d 그대로) 보여 줌
import re, glob, os
MSG='/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
SPEC=re.compile(r'%(\d+\$)?([-#+ 0,(<]*)(\d+)?(\.\d+)?([tT])?([a-zA-Z%])')
VALID=set('bBhHsScCdoxXeEfgGaAtT%n')
def check(v):
    bad=[]; good=0; i=0
    while True:
        i=v.find('%',i)
        if i<0: break
        m=SPEC.match(v,i)
        if not m or m.group(6) not in VALID:
            bad.append(v[max(0,i-8):i+6]); i+=1; continue
        conv=m.group(6); flags=m.group(2) or ''
        if conv=='%': i=m.end(); continue
        if conv in 'sSbBhHcC' and any(f in flags for f in ' +0,('):
            bad.append(v[max(0,i-8):m.end()+3]); i=m.end(); continue
        good+=1; i=m.end()
    return good,bad
for f in sorted(glob.glob(MSG+'*/*.properties')):
    b=os.path.basename(f)
    if not (b.endswith('_ko.properties') or not re.search(r'_[a-z]{2}(_[A-Z]{2})?\.properties$',b)): continue
    for n,l in enumerate(open(f,encoding='utf-8'),1):
        if '=' not in l or l.lstrip().startswith('#'): continue
        k,v=l.split('=',1)
        good,bad=check(v)
        if good and bad:
            print('%s:%d %s  ->  %s' % (b,n,k.strip(),' | '.join(repr(x) for x in bad)))
