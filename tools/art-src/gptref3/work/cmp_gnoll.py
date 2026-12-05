import sys; sys.path.insert(0,'work')
from rs import *
from PIL import Image, ImageDraw
g=Image.open('gpt_in/gnoll_tiles.png')
A='/home/claude/shattered-pixel-dungeon/core/src/main/assets/environment/'
T=Image.open(A+'tiles_gnoll_empire.png').convert('RGBA')
def t(i): return T.crop((i%16*16,i//16*16,i%16*16+16,i//16*16+16))
def obj(lo,up):
    im=Image.new('RGBA',(16,32),(0,0,0,0)); im.paste(t(up),(0,0)); im.alpha_composite(t(lo),(0,16)); return im
Bbox=[(38,96,133,222),(157,96,254,222),(279,96,374,222),(399,96,481,223),(505,96,596,223),(620,96,713,222),(737,96,834,222),(857,96,953,222),(977,96,1070,222),(1094,95,1203,222),(1237,95,1339,223),(1385,95,1491,222)]
Bidx=[0,6,12,1,2,4,80,96,84,92,16,17]
Cbox=[(39,389,139,564),(192,389,289,564),(342,389,434,564),(486,390,555,572),(609,390,695,564),(729,390,846,574),(879,390,1012,574),(1056,394,1176,568),(1219,390,1336,569),(1380,389,1503,572)]
Cidx=[(132,244),(133,245),(134,246),(128,240),(129,241),(130,242),(131,243),(121,233),(122,234),(125,237)]
K=6
sheet=Image.new('RGBA',(12*20*K, 2*36*K+40*K),(30,30,36,255))
for n,(b,i) in enumerate(zip(Bbox,Bidx)):
    sheet.paste(big(t(i).convert('RGBA'),K),(n*20*K,0))
    sheet.paste(big(resample(g,b,16,16),K),(n*20*K,17*K))
for n,(b,(lo,up)) in enumerate(zip(Cbox,Cidx)):
    bg=Image.new('RGBA',(16,32),(30,30,36,255)); bg.alpha_composite(obj(lo,up))
    sheet.paste(big(bg,K),(n*20*K,36*K))
    sheet.paste(big(resample(g,b,16,32),K),(n*20*K,69*K))
sheet.save('work/cmp_gnoll.png')
