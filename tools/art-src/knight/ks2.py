from PIL import Image
ref=Image.open('longsword_ref.png').convert('RGBA')
im=ref.copy()
M={(255,255,255):(255,255,255),(201,201,201):(200,214,236),(127,127,127):(120,134,170),
   (199,183,49):(252,222,110),(173,156,22):(214,170,44),(132,132,23):(150,104,24),
   (142,142,142):(90,110,190),(115,115,115):(56,70,140),(97,97,97):(36,44,96)}
for y in range(16):
    for x in range(16):
        p=im.getpixel((x,y))
        if p[3] and p[:3] in M: im.putpixel((x,y),M[p[:3]]+(255,))
for y in range(16):
    print(''.join({(0,0,0):'K'}.get(im.getpixel((x,y))[:3],'#') if im.getpixel((x,y))[3] else '.' for x in range(16)))
im.save('ks_base.png')
