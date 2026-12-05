import sys; sys.path.insert(0,'work')
from rs import *; from pal import *
g=Image.open('gpt_in/gnoll_tiles.png')
PAL=['#1b1a20','#3c3c44','#5e5e68','#8a8a94','#b8b8c0','#6a3a18','#a85a20','#e08a34','#f4c070']
res=[]
for box in [(735,395,840,570),(882,395,1008,570)]:
    r=resample(g,box,16,32,0.4)
    m=bg_from_border(r,55)
    p,_=palmap(r,PAL,m)
    res+= [r.convert('RGBA'),p,outline(p)]
s=Image.new('RGBA',(len(res)*170,330),(60,50,40,255));x=0
for i in res: s.alpha_composite(big(i,10),(x,0)); x+=170
s.save('work/scrap.png')
