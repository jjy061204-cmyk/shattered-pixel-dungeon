import sys
from PIL import Image
import numpy as np
PAL = {
'O':'#041030','H':'#0f3578','h':'#174ea0','j':'#2470c8','J':'#4c9ae6',
'S':'#6aa8e2','s':'#a2d4f8','w':'#d2eeff','W':'#f4fbff',
'l':'#061a48','e':'#1a4fb0','E':'#46a0f0','*':'#ffffff','m':'#4a74c4','p':'#bcd8f8',
}
def render(rows, scale=16):
    h=len(rows); w=max(len(r) for r in rows)
    im=np.zeros((h,w,4),np.uint8)
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c in PAL:
                v=PAL[c].lstrip('#'); im[y,x]=(int(v[0:2],16),int(v[2:4],16),int(v[4:6],16),255)
    return Image.fromarray(im).resize((w*scale,h*scale),Image.NEAREST)
HEAD = [
"....OOOOO.....",
"..OOhjjjhOO...",
".OhjJJjjjhhO..",
"OhjjjhhhhhhhO.",
"OhhjhhhhjhhhhO",
"OhhhhhhjsHwhhO",
"OhhhhHswwswwhO",
"OHhhHswlwllwsO",
"OHhhHswewe*sO.",
"OHHhHsswEwEsO.",
"OHHHhSsswsswO.",
".OHHhSssmssO..",
".OHHHOSsssO...",
"..OHHOOSSO....",
"...OO..OO.....",
]
render(HEAD).save('heads/h.png')
