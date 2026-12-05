import sys; sys.path.insert(0,'.')
from trace import *
# 놀 재질: 0 배경(회색 돌), 1 나무, 2 붉은 천, 3 뼈, 4 어둠(구멍)
WOOD=['#2e1c10','#4e3220','#6e4a2c','#946a40','#b88c58']
RED=['#4a0a10','#6e1420','#902230','#b03a40']
BONE=['#7c6a5c','#a8958a','#cfbfae','#efe6d2']
DARK=['#140c0a','#241814']
def cls_gnoll(a):
    h,s,mx,l=hsvarr(a)
    lab=np.zeros(a.shape[:2],int)
    red=(s>40)&((h<15)|(h>330))&(a[...,0]>70)
    wood=(s>=24)&(h>=15)&(h<55)&~red
    bone=(mx>=150)&(s<70)&~red
    dark=(mx<62)
    lab[wood]=1; lab[red]=2; lab[bone]=3
    lab[wood&(mx<92)]=5
    objm=(lab>0).astype(float)
    frac=ndimage.gaussian_filter(objm,4)
    lab[(dark)&(lab==0)&(frac>0.42)]=4
    return lab
RAMPS={1:WOOD,2:RED,3:BONE,4:DARK,5:['#24160c','#3a2414']}
import trace as T
T.CSIG={4:0.55,5:0.6}
T.CW={4:1.25,5:1.1}
if __name__=='__main__':
    im,_=trace('arena',(124,65,368,305),81,80,cls_gnoll,RAMPS)
    old=Image.open('gnoll_arena_gpt.png').crop((0,64,112,80))
    s=Image.new('RGBA',(200,90),(64,44,30,255)); s.alpha_composite(im,(4,4))
    s.resize((s.width*5,s.height*5),Image.NEAREST).save('/tmp/te1.png')
