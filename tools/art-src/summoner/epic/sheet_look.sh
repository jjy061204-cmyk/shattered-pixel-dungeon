for f in "$@"; do python3 $f.py || echo FAIL $f; done
python3 - "$@" <<'P'
import sys
from PIL import Image
n=sys.argv[1:]; ims=[Image.open('/home/claude/work/epic/%s.png'%k) for k in n]
o=Image.new('RGBA',(2520,1010*((len(n)+1)//2)))
for i,m in enumerate(ims): o.paste(m,((i%2)*1260,(i//2)*1010))
o.save('/home/claude/work/epic/a.png')
P
