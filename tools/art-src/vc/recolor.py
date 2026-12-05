# 원작 몹 그림을 흡혈귀의 성 몹으로 다시 칠함 (모양은 그대로, 색만)
import colorsys
from PIL import Image
R='/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'

def hx(c): c=c.lstrip('#'); return (int(c[0:2],16),int(c[2:4],16),int(c[4:6],16))
def lum(c): return 0.299*c[0]+0.587*c[1]+0.114*c[2]

def cls(c):
    r,g,b=[v/255 for v in c]
    h,s,v=colorsys.rgb_to_hsv(r,g,b); h*=360
    if v<0.09: return 'black'
    if s<0.16: return 'neutral'
    if h>=345 or h<14: return 'red'
    if h<50: return 'brown'
    if h<72: return 'yellow'
    if h<170: return 'green'
    if h<262: return 'blue'
    return 'purple'

def recolor(src, dst, rules, rows=None, override=None):
    im=Image.open(R+src).convert('RGBA'); px=im.load()
    W,H=im.size
    # 분류별 색 모으기
    groups={}
    for y in range(H):
        for x in range(W):
            p=px[x,y]
            if p[3]==0: continue
            c=p[:3]
            if override and ('%02x%02x%02x'%c) in override: continue
            groups.setdefault(cls(c),set()).add(c)
    mapping={}
    for k,cols in groups.items():
        ramp=rules.get(k)
        if ramp is None: continue
        ramp=[hx(r) for r in ramp]
        ls=[lum(c) for c in cols]; lo,hi=min(ls),max(ls)
        for c in cols:
            t=0.5 if hi==lo else (lum(c)-lo)/(hi-lo)
            mapping[c]=ramp[min(len(ramp)-1,int(round(t*(len(ramp)-1))))]
    if override:
        for k,v in override.items(): mapping[hx(k)]=hx(v)
    for y in range(H):
        for x in range(W):
            p=px[x,y]
            if p[3]==0: continue
            m=mapping.get(p[:3])
            if m: px[x,y]=m+(p[3],)
    im.save(R+dst)
    return im

GHOUL_FUR=['#1e2420','#2c3830','#3f4f45','#566a5e','#788c7e','#a2b2a2']
CRIMSON=['#2a0408','#4a0710','#6a0e1a','#8c1a28','#b0303c','#d05860']
PALE=['#5a5058','#7a7078','#a29aa0','#c8c0c4','#e6e0e2']
STEEL=['#121016','#1e1c24','#2c2a34','#3e3c48','#56545e','#7a7882','#a09ea8']
VIOLET_BLACK=['#140c18','#22142a','#34203e','#4a2e56']

def make_all():
    # 구울 놀: 털을 잿빛 초록으로, 눈은 붉게
    recolor('gnoll.png','vc_ghoul_gnoll.png',{'brown':GHOUL_FUR,'yellow':GHOUL_FUR,'red':CRIMSON})
    # 피의 사제: 가면·옷의 붉은 기는 짙은 진홍, 털은 창백하게
    recolor('shaman.png','vc_blood_priest.png',{'red':CRIMSON,'brown':['#2e2628','#4a3e40','#685a5a','#867676','#a49292'],'yellow':['#4a3e40','#685a5a','#867676','#a49292'],'blue':CRIMSON,'purple':CRIMSON,'neutral':['#2e2628','#4a3e40','#685a5a','#867676','#b8a8a4']})
    # 혈사 거미: 초록을 검붉게
    recolor('spinner.png','vc_blood_spider.png',{'green':['#1a0408','#2e0810','#480e18','#6a1624','#8e2232','#b44050','#d07080'],'yellow':CRIMSON,'neutral':['#3a1418','#6a2a30','#a05058','#d09098']})
    # 성의 호위 기사: 검은 강철 갑옷, 노란 장식은 진홍
    recolor('guard.png','vc_castle_knight.png',{'neutral':STEEL,'yellow':CRIMSON,'brown':PALE})
    # 흡혈귀 신부: 푸른 머리는 검보라, 살결은 창백, 옷은 진홍
    recolor('succubus.png','vc_vampire_bride.png',{'blue':VIOLET_BLACK,'brown':PALE,'neutral':PALE,'red':CRIMSON},override={'5c5c5c':'#6a0e1a','212121':'#3a0610','1e1e1e':'#2a0408'})
    # 피의 하수인: 창백한 살에 붉은 기, 갈색 옷은 검붉게
    recolor('ghoul.png','vc_blood_thrall.png',{'neutral':['#3a2a2e','#5e4448','#86666a','#ac8e90','#d0b8b8'],'blue':['#3a2a2e','#5e4448','#86666a','#ac8e90','#d0b8b8'],'green':['#3a2a2e','#5e4448','#86666a','#ac8e90','#d0b8b8'],'brown':CRIMSON})
    # 흡혈 군주: 망토는 짙은 진홍, 금빛은 은빛, 살결은 창백, 흰 수염은 검게
    recolor('king.png','vc_vampire_lord.png',{'red':['#1a0206','#3a0610','#5e0c1a','#82162a','#a8283c'],'yellow':['#4a4850','#7a7882','#b0aeb8','#dcdae2'],'brown':PALE,'neutral':['#141018','#1e1824','#2c2434','#3e3448','#4e4458','#6a6074']})

if __name__=='__main__':
    make_all()
    names=['vc_ghoul_gnoll','vc_blood_priest','vc_blood_spider','vc_castle_knight','vc_vampire_bride','vc_blood_thrall','vc_vampire_lord']
    ims=[Image.open(R+n+'.png').convert('RGBA') for n in names]
    H=sum(im.height+4 for im in ims)
    out=Image.new('RGBA',(256,H),(40,40,48,255)); y=0
    for im in ims: out.alpha_composite(im.crop((0,0,256,im.height)),(0,y)); y+=im.height+4
    out.resize((768,H*3),Image.NEAREST).save('/home/claude/work/vc/recolor_prev.png')
