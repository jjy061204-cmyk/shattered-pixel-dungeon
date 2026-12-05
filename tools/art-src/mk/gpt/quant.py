import numpy as np, pickle, sys
from PIL import Image
sys.path.insert(0,'/home/claude/work/mk')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import anim2 as A
BASE=np.array(Image.open('/home/claude/work/mk/base64.png').convert('RGBA'))
# 원본 색 + 원본 대기 동작 프레임(에테르 빛깔 포함)의 색
sheet=np.array(Image.open('/home/claude/work/mk/magic_knight_hd3.png').convert('RGBA'))
cols=sheet[:64,:64*12].reshape(-1,4); cols=cols[cols[:,3]==255][:,:3]
PAL=np.unique(np.concatenate([BASE[BASE[...,3]==255][:,:3],cols]),axis=0).astype(float)
W=np.array([0.35,0.45,0.2])
def quant(img):
    out=img.copy()
    m=img[...,3]>0
    px=img[m][:,:3].astype(float)
    d=(((px[:,None,:]-PAL[None,:,:])**2)*W).sum(-1)
    out[m,:3]=PAL[d.argmin(1)].astype(np.uint8)
    return out
