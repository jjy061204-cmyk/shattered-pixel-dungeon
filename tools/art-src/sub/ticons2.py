from PIL import Image
G={
'wind':(["aaaa.","....a",".aaa.","a....",".aaab"],{'a':(200,255,232),'b':(120,220,190)}),
'nature':(["...aa","..aab",".aab.",".ab..","b...."],{'a':(110,230,90),'b':(40,150,50)}),
'earth':([".....","..a..",".abb.","abbbb","bbbbb"],{'a':(210,160,96),'b':(150,100,52)}),
'rock':([".aa..","abbb.","abbbc","bbbcc",".ccc."],{'a':(220,220,228),'b':(160,160,172),'c':(110,110,124)}),
'gold':(["..a..",".aab.","aabbc",".bbc.","..c.."],{'a':(255,246,170),'b':(255,210,60),'c':(200,140,20)}),
'dark':(["..aa.",".ab..","ab...",".ab..","..aa."],{'a':(160,120,230),'b':(70,40,120)}),
'chaos':(["..a..",".bac.","bdace",".dce.","..e.."],{'a':(255,90,90),'b':(255,210,60),'c':(80,220,120),'d':(90,160,255),'e':(200,110,255)}),
}
ORDER=['wind','nature','earth','rock','gold','dark','chaos']
def icon(rows,pal):
    im=Image.new('RGBA',(7,8),(0,0,0,0))
    px={}
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch!='.': px[(x+1,y+1)]=pal[ch]
    # 8방향 외곽선
    for (x,y) in list(px):
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                q=(x+dx,y+dy)
                if 0<=q[0]<7 and 0<=q[1]<8 and q not in px: im.putpixel(q,(0,0,0,255))
    for p,c in px.items():
        if 0<=p[0]<7 and 0<=p[1]<8: im.putpixel(p,c+(255,))
    return im
icons=[icon(*G[k]) for k in ORDER]
S=16
pv=Image.new('RGBA',(len(icons)*(7*S+8),8*S),(40,40,40,255))
for i,im in enumerate(icons):
    b=im.resize((7*S,8*S),Image.NEAREST); pv.paste(b,(i*(7*S+8),0),b)
pv.save('/home/claude/work/sub/ticons2_pv.png')
sheet=Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/effects/text_icons.png').convert('RGBA')
for i,im in enumerate(icons):
    idx=25+i; x=(idx%18)*7; y=(idx//18)*8
    sheet.paste(Image.new('RGBA',(7,8),(0,0,0,0)),(x,y)); sheet.paste(im,(x,y),im)
sheet.save('/home/claude/work/sub/text_icons_new.png')
