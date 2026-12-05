from PIL import Image
PV = {'0':'#000000','1':'#1a121e','2':'#2e2236','3':'#4c3a58','r':'#7a0e1e','R':'#c42638','g':'#e8b440','G':'#fff0a0','w':'#ece6e6','W':'#b8b0b8'}
PE = {'0':'#000000','1':'#163c22','2':'#2a6a36','3':'#48a050','4':'#9cdc70','y':'#c89a30','Y':'#ffe680',
      'b':'#4aa8ff','f':'#ff6a2a','n':'#e0a040','v':'#7cf0a8','c':'#e8ecd0','C':'#a8b090'}
def mirror(left): return [l + l[-2::-1] for l in left]
def img(rows, pal):
    h=len(rows); w=max(len(r) for r in rows)
    im=Image.new('RGBA',(16,16),(0,0,0,0))
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch in pal: 
                v=pal[ch].lstrip('#'); im.putpixel((x,y),(int(v[:2],16),int(v[2:4],16),int(v[4:],16),255))
    return im
vamp_l = [
"..00....",
".0RR0...",
"0rRR0000",
"0rR32210",
"0rR3221w",
"012223g0",
"0122220g",
"0112230R",
"00122r0R",
".0122rrR",
".0122rRR",
".0112rRR",
".0112rRR",
".01110rR",
".00000.0",
]
vamp = mirror(vamp_l)
# asymmetric touch: highlight on left side only
elem_l = [
"...00000",
".0444330",
"04443y30",
".0333yY0",
"0233322y",
"0232221c",
"0222221c",
"0122221c",
"00yybyfy",
".012221c",
".012221c",
"0122221c",
"0122221c",
"0yyyyyyy",
"00000000",
]
elem = mirror(elem_l)
# belt gems: b f v n across
row = list(elem[8]); 
# positions symmetric produce b f mirrored; set unique
for x,ch in zip(range(4,11), ['b','y','f','Y','v','y','n']): row[x]=ch
row[3]='y'; row[11]='y'
elem[8]=''.join(row)
r = list(elem[3]); 
for i,l in enumerate(vamp): assert len(l)==15,(i,l)
for i,l in enumerate(elem): assert len(l)==15,(i,l)
V=img(vamp,PV); E=img(elem,PE)
V.save('vamp.png'); E.save('elem.png')
bg=Image.new('RGBA',(40,20),(70,72,84,255)); bg.alpha_composite(V,(2,2)); bg.alpha_composite(E,(22,2))
bg.resize((400,200),Image.NEAREST).save('pv.png')
