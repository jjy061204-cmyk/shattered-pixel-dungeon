# 정령 관리 창 모형 (게임 코드와 같은 수치로 배치) — 실제 게임 화면이 아님
from PIL import Image, ImageDraw, ImageFont
import math
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
Z=4
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'
chrome=Image.open(A+'interfaces/chrome.png').convert('RGBA')
icons_png=Image.open(A+'interfaces/icons.png').convert('RGBA')
items=Image.open(A+'sprites/items.png').convert('RGBA')
item_icons=Image.open(A+'sprites/item_icons.png').convert('RGBA')

def nine(src_rect, m, w, h, tint=None, alpha=1.0):
    x0,y0,sw,sh=src_rect
    src=chrome.crop((x0,y0,x0+sw,y0+sh))
    if tint is not None:
        px=src.load()
        for yy in range(sh):
            for xx in range(sw):
                r,g,b,a=px[xx,yy]
                px[xx,yy]=(int(r*tint[0]),int(g*tint[1]),int(b*tint[2]),a)
    out=Image.new('RGBA',(w,h))
    def part(sx,sy,sw_,sh_,dx,dy,dw,dh):
        if dw<=0 or dh<=0 or sw_<=0 or sh_<=0: return
        out.alpha_composite(src.crop((sx,sy,sx+sw_,sy+sh_)).resize((dw,dh),Image.NEAREST),(dx,dy))
    ml=mt=mr=mb=m
    cw=sw-ml-mr; ch=sh-mt-mb
    part(0,0,ml,mt,0,0,ml,mt); part(ml,0,cw,mt,ml,0,w-ml-mr,mt); part(sw-mr,0,mr,mt,w-mr,0,mr,mt)
    part(0,mt,ml,ch,0,mt,ml,h-mt-mb); part(ml,mt,cw,ch,ml,mt,w-ml-mr,h-mt-mb); part(sw-mr,mt,mr,ch,w-mr,mt,mr,h-mt-mb)
    part(0,sh-mb,ml,mb,0,h-mb,ml,mb); part(ml,sh-mb,cw,mb,ml,h-mb,w-ml-mr,mb); part(sw-mr,sh-mb,mr,mb,w-mr,h-mb,mr,mb)
    if alpha<1:
        a=out.split()[3].point(lambda v:int(v*alpha)); out.putalpha(a)
    return out

def rgb(c): return ((c>>16)&255,(c>>8)&255,c&255)

class Canvas:
    def __init__(s,w,h):
        s.w=w; s.h=h
        s.img=Image.new('RGBA',(w*Z,h*Z),(0,0,0,0))
    def block(s,x,y,w,h,color,alpha=1.0):
        if alpha<=0: return
        lay=Image.new('RGBA',s.img.size,(0,0,0,0))
        ImageDraw.Draw(lay).rectangle((round(x*Z),round(y*Z),round((x+w)*Z)-1,round((y+h)*Z)-1),fill=rgb(color)+(int(255*alpha),))
        s.img.alpha_composite(lay)
    def paste(s,im,x,y,scale=1,alpha=1.0):
        im=im.resize((int(im.width*scale*Z),int(im.height*scale*Z)),Image.NEAREST)
        if alpha<1:
            a=im.split()[3].point(lambda v:int(v*alpha)); im.putalpha(a)
        s.img.alpha_composite(im,(round(x*Z),round(y*Z)))

def font(size): return ImageFont.truetype(FONT, size*Z, index=1)
def tw(text,size):
    return font(size).getlength(text.replace('_',''))/Z
def th(size): return 0.75*size

def wrap(text,size,maxw):
    if maxw is None: return [text]
    lines=[]; cur=''
    for word in text.split(' '):
        t=(cur+' '+word) if cur else word
        if tw(t,size)<=maxw: cur=t
        else:
            if cur: lines.append(cur)
            cur=word
    if cur: lines.append(cur)
    return lines

class Text:
    def __init__(s,text,size,color=0xFFFFFF,maxw=None,center=False):
        s.text=text; s.size=size; s.color=color; s.center=center
        s.paras=[]
        for para in text.split('\n'):
            s.paras.append(wrap(para,size,maxw))
        s.lines=[l for p in s.paras for l in p]
        s.lh=th(size)+ (2 if size<=6 else 2)
        s.width=max(tw(l,size) for l in s.lines)
        s.height=len(s.lines)*s.lh-2
    def draw(s,cv,x,y,hl=0xFFFF44):
        f=font(s.size); d=ImageDraw.Draw(cv.img)
        for i,l in enumerate(s.lines):
            lx=x+(s.width-tw(l,s.size))/2 if s.center else x
            ly=y+i*s.lh
            # 밑줄(_) 강조 구간
            parts=l.split('_'); cx=lx
            for k,p in enumerate(parts):
                col=hl if k%2==1 else s.color
                # 한글 글자 상단 맞춤: noto 의 ascent 보정
                d.text((cx*Z, ly*Z - s.size*Z*0.28), p, font=f, fill=rgb(col)+(255,))
                cx+=tw(p,s.size)
        return s

def spirit_icon(o):
    sx,sy=((o*8,32) if o<16 else ((o-16)*8,56))
    return item_icons.crop((sx,sy,sx+8,sy+8))

SP={'WATER':(0,0x55B8FF,False),'WIND':(1,0xD8FFF0,False),'NATURE':(2,0x55DD33,False),'FIRE':(3,0xFF8833,False),
    'EARTH':(4,0xB08850,False),'ROCK':(5,0x9A9AA6,False),'GOLD':(6,0xFFD54A,False),'DARK':(7,0x8A66CC,False),
    'FLAME':(8,0xFF3311,True),'FROST':(9,0x99E6FF,True),'SHOCK':(10,0xFFF566,True),'CHAOS':(11,0xD077FF,True),
    'RUNE':(12,0x3FE0C8,True),'UNDINE':(13,0x3FA8FF,True),'SALAMANDER':(14,0xFF5A1E,True),'GNOME':(15,0xD9A55A,True),
    'SYLPH':(16,0x9CFFC8,True),'ICE':(17,0xBFEFFF,False)}
NAME={'WATER':'물의 정령','FIRE':'불의 정령','SHOCK':'전기 정령','SALAMANDER':'샐러맨더','FROST':'서리 정령','NATURE':'자연의 정령'}
BRIEF={'WATER':'물 피해 · 불 끄기 · 1칸 밀쳐 냄','FIRE':'불 피해 · 불붙임','SHOCK':'번개 피해 · 적 3명까지 옮겨 붙음',
       'SALAMANDER':'거센 화염 폭발 · 타는 적에게 추가 피해','FROST':'냉기 피해 · 얼리기 · 산산조각','NATURE':'자연 피해 · 생명력 흡수 · 뿌리로 묶음'}

WIDTH=120; GAP=2; BTN_H=18; CARD_C=38; CARD_S=28; CARD_GAP=7
IMBUE_TINT=0x8FE068; BESTOW_TINT=0xFFD060; ACTIVE_GOLD=0xFFE9A0; TEXT_DIM=0xB4B4B4

def dim(c,lit):
    r,g,b=rgb(c); k=38 if lit else 26
    return ((r*k//100+10)<<16)|((g*k//100+10)<<8)|(b*k//100+14)
def brighten(c):
    r,g,b=rgb(c)
    f=lambda v:min(255,v+(255-v)//3+12)
    return (f(r)<<16)|(f(g)<<8)|f(b)

def button(cv,x,y,w,h,label,size,kind='grey',tint=None,textcolor=0xFFFFFF,enabled=True):
    if kind=='grey':
        im=nine((20,9,9,9),4,int(w*Z/Z),int(h)) # 원본 크기에서 9패치 후 확대
        cv.paste(im,x,y)
    else:
        t=tuple(v/255 for v in rgb(tint)) if enabled else (0.45,0.45,0.45)
        im=nine((38,6,6,6),2,int(w),int(h),tint=t)
        cv.paste(im,x,y)
    t=Text(label,size,textcolor)
    t.draw(cv,x+(w-t.width)/2,y+(h-t.height)/2, ) if enabled else None
    if not enabled:
        # 흐린 글씨
        lay=Canvas(cv.w,cv.h); t.draw(lay,x+(w-t.width)/2,y+(h-t.height)/2)
        a=lay.img.split()[3].point(lambda v:int(v*0.3)); lay.img.putalpha(a); cv.img.alpha_composite(lay.img)


BASE=0x1A1815
def mix(a,b,t):
    ra,ga,ba=rgb(a); rb,gb,bb=rgb(b)
    return (int(ra+(rb-ra)*t)<<16)|(int(ga+(gb-ga)*t)<<8)|int(ba+(bb-ba)*t)
def pal_from(accent, filled):
    return dict(border=mix(accent,0,0.12),
                fill=mix(accent,BASE,0.56 if filled else 0.86),
                hi=mix(accent,BASE,0.42 if filled else 0.74),
                lo=mix(accent,0,0.78 if filled else 0.86),
                text=mix(accent,0xFFFFFF,0.42 if filled else 0.62))
GOLD=pal_from(0xF4C850,True); GREEN=pal_from(0x98DC70,True)
NEUTRAL=pal_from(0x948E80,False); DANGER=pal_from(0xE08470,False)
OFF=dict(border=0x4C4942,fill=0x262420,hi=0x2E2C28,lo=0x1E1C19,text=0x7E7A72)
def ui_button(cv,x,y,w,h,label,size,pal,icon=None,enabled=True):
    p=pal if enabled else OFF
    cv.block(x+1,y,w-2,1,p['border']); cv.block(x+1,y+h-1,w-2,1,p['border'])
    cv.block(x,y+1,1,h-2,p['border']); cv.block(x+w-1,y+1,1,h-2,p['border'])
    cv.block(x+1,y+1,w-2,h-2,p['fill'])
    cv.block(x+1,y+1,w-2,1,p['hi'])
    cv.block(x+1,y+h-2,w-2,1,p['lo'])
    t=Text(label,size,p['text'])
    cw=t.width+((8+2) if icon is not None else 0)
    cx=x+(w-cw)/2
    if icon is not None:
        cv.paste(icon,round(cx),round(y+(h-8)/2),alpha=1.0 if enabled else 0.35); cx+=10
    t.draw(cv,cx,y+(h-t.height)/2)
def spirit_pal(c):
    return pal_from(c,True)

def window(slots, sel, contractor=False, materialized=False, bestowed=True, glow_phase=0.0):
    cv=Canvas(WIDTH,240)
    # 머리줄
    wand=items.crop((8*16,33*16,9*16,34*16))
    cv.paste(wand,0,0)
    t=Text('정령 관리',9,0xFFFF44); t.draw(cv,19,(16-t.height)/2)
    ui_button(cv,WIDTH-14,1,14,14,'?',8,NEUTRAL)
    y=16+7
    total=CARD_S*2+CARD_C+CARD_GAP*2; x0=(WIDTH-total)/2
    cardX=[x0,x0+CARD_S+CARD_GAP,x0+CARD_S+CARD_GAP*2+CARD_C]
    for i in range(3):
        center=i==1; size=CARD_C if center else CARD_S
        cx=cardX[i]; cy=y+(CARD_C-size)/2
        sp=slots[i]; selected=(i==sel and sp is not None)
        col=SP[sp][1] if sp else 0
        gcol=col if selected else (ACTIVE_GOLD if center and sp else 0)
        galpha=0.45 if selected else ((0.25+0.2*math.sin(glow_phase)) if center and sp else 0)
        cv.block(cx-1,cy-1,size+2,size+2,gcol,galpha)
        if sp is None: fc=0x3E5A30
        elif selected: fc=brighten(col)
        elif center: fc=0xB8A060
        else: fc=0x55524A
        cv.block(cx,cy,size,size,fc)
        inn=2 if selected else 1
        bgc=0x141A12 if sp is None else dim(col,selected)
        cv.block(cx+inn,cy+inn,size-inn*2,size-inn*2,bgc)
        if sp:
            sc=3 if center else 2
            cv.paste(spirit_icon(SP[sp][0]),cx+(size-8*sc)/2,cy+(size-8*sc)/2,scale=sc,alpha=1.0 if (selected or center) else 0.85)
        else:
            pt=Text('+',14 if center else 11,0x8FD86A); pt.draw(cv,cx+(size-pt.width)/2,cy+(size-pt.height)/2-1)
    y+=CARD_C+2
    tag=Text('발현',6,ACTIVE_GOLD if slots[1] else 0x777777); tag.draw(cv,cardX[1]+(CARD_C-tag.width)/2,y)
    y=y+tag.height+7
    s=slots[sel]
    if s is None:
        e=Text('완드가 비어 있어요',7,0xCCCCCC); e.draw(cv,(WIDTH-e.width)/2,y)
        h=Text('물·불·풀 같은 촉매 곁에서\n빈칸이나 깃들이기를 누르세요.',6,TEXT_DIM,maxw=WIDTH,center=True)
        h.draw(cv,(WIDTH-h.width)/2,y+e.height+3)
        y=y+e.height+3+h.height+8
    else:
        n=Text(NAME[s],8,SP[s][1]); n.draw(cv,(WIDTH-n.width)/2,y)
        b=Text(BRIEF[s],6,TEXT_DIM,maxw=WIDTH,center=True); b.draw(cv,(WIDTH-b.width)/2,y+n.height+3)
        y=y+n.height+3+b.height+7
        keys=['bestow','to_center']+(['materialize'] if contractor and s in ('UNDINE','SALAMANDER','GNOME','SYLPH') else [])+['release']
        lab={'bestow':'부여','to_center':'발현','materialize':'실체화','release':'풀어 주기'}
        per=2 if len(keys)==4 else 3; rows=(len(keys)+per-1)//per
        bw=(WIDTH-GAP*(per-1))/per
        for k,key in enumerate(keys):
            bx=(k%per)*(bw+GAP); by=y+(k//per)*(BTN_H+GAP)
            if key=='bestow': ui_button(cv,bx,by,bw,BTN_H,lab[key],8,GOLD,icon=spirit_icon(SP[s][0]))
            elif key=='release': ui_button(cv,bx,by,bw,BTN_H,lab[key],7,DANGER)
            elif key=='materialize': ui_button(cv,bx,by,bw,BTN_H,lab[key],7,spirit_pal(SP[s][1]))
            else: ui_button(cv,bx,by,bw,BTN_H,lab[key],7,NEUTRAL,enabled=not(key=='to_center' and sel==1))
        y+=rows*(BTN_H+GAP)-GAP+6
    cv.block(0,y,WIDTH,1,0x5A5444); y+=6
    full=all(slots); hw=(WIDTH-GAP)/2
    ui_button(cv,0,y,hw,BTN_H,'완드 가득' if full else '+ 깃들이기',8,GREEN,enabled=not full)
    ui_button(cv,hw+GAP,y,hw,BTN_H,'되돌리기',8,NEUTRAL,enabled=bestowed)
    y+=BTN_H
    if materialized:
        ui_button(cv,0,y+GAP,WIDTH,BTN_H-2,'실체화한 정령 거두기',7,NEUTRAL); y+=GAP+BTN_H-2
    H=math.ceil(y)
    content=cv.img.crop((0,0,WIDTH*Z,H*Z))
    # 창 테두리 (WINDOW 9패치, 여백 6)
    M=6
    frame=nine((0,0,20,20),6,WIDTH+2*M,H+2*M)
    out=Image.new('RGBA',((WIDTH+2*M)*Z,(H+2*M)*Z))
    out.alpha_composite(frame.resize(out.size,Image.NEAREST))
    out.alpha_composite(content,(M*Z,M*Z))
    return out

shots=[window(['WATER','FIRE','SHOCK'],1,bestowed=True,glow_phase=1.2),
       window(['WATER','FIRE',None],0,bestowed=False),
       window([None,None,None],1,bestowed=False),
       window(['FROST','SALAMANDER','NATURE'],1,contractor=True,materialized=True)]
pad=24
W=sum(s.width for s in shots)+pad*(len(shots)+1); H=max(s.height for s in shots)+pad*2
bg=Image.new('RGBA',(W,H),(24,22,20,255))
x=pad
for s in shots:
    bg.alpha_composite(s,(x,pad)); x+=s.width+pad
bg.convert('RGB').save('/home/claude/work/ui/wnd_mock2.png')
print(bg.size)
