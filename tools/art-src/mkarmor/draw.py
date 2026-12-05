from PIL import Image
P={'#':(0,0,0),'D':(0x24,0x1a,0x38),'d':(0x32,0x29,0x53),'m':(0x44,0x3b,0x71),'v':(0x58,0x46,0x8b),
   'l':(0x8a,0x88,0xca),'L':(0xa9,0xab,0xe4),'w':(0xdb,0xdb,0xf6),'W':(0xf5,0xf2,0xf9),
   'E':(0xc8,0xa0,0xff),'e':(0x9c,0xf4,0xff),'p':(0xff,0xa8,0xe8)}
G=[
"..##.......##..",
".#lL#.....#Ll#.",
"#lLL#######LLl#",
"#lLl#wWWWw#lLl#",
"#mll#DwewD#llm#",
"#mmm#dDEDd#mmm#",
".###dDDvDDd###.",
"..#dDDvEvDDd#..",
"..#LLlleLlll#..",
".#dDDvDEDvDDd#.",
".#dDDvDvDvDDd#.",
"#ddDDvDEDvDDDd#",
"#dDDvDDvDDvDDd#",
"#lLlLElLlElLll#",
"###############",
]
def img():
    im=Image.new('RGBA',(16,16),(0,0,0,0))
    for y,r in enumerate(G):
        assert len(r)==15,(y,len(r))
        for x,c in enumerate(r):
            if c!='.': im.putpixel((x,y),P[c]+(255,))
    return im
if __name__=='__main__':
    im=img(); im.save('/home/claude/work/mkarmor/mk_armor.png')
    sheet=Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png').convert('RGBA')
    row=sheet.crop((0,11*16,16*16,12*16)); row.alpha_composite(im,(13*16,0))
    row=row.resize((256*5,80),Image.NEAREST); bg=Image.new('RGBA',row.size,(60,60,70,255)); bg.alpha_composite(row); bg.save('/tmp/armor_row2.png')
