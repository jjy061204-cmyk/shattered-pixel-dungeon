# 정령사 64x64 기본 도트 (최종): 받은 이미지(이전 v3 대기 1번째 장)의 모양을 그대로 쓰고,
# 얼굴만 원본 그림에서 특징 색(속눈썹·눈동자·반짝임·입)을 골라 뽑는 방식으로 다시 줄임 (손으로 찍지 않음)
import numpy as np, cv2
from PIL import Image
import salient as S
base = np.array(Image.open('/home/claude/work/elem3/elem64_base.png')).copy()   # 받은 이미지와 같은 도트(외곽선 제외)
area = cv2.resize(S.rgb, (S.W, S.H), interpolation=cv2.INTER_AREA)
# 주변 도트와 같은 색 묶음으로 맞추기 위한 팔레트 (받은 이미지에 쓰인 색)
A = base[..., 3] > 0
pal = np.unique(base[A][:, :3], axis=0).astype(np.float32)
def snap(c):
    return pal[((pal - c) ** 2).sum(1).argmin()]
thr = {'mouth': 0.18, 'shine': 0.10, 'iris': 0.16, 'lash': 0.34}
feat = S.face(28, 41, 16, 24, thr)
for Y in range(16, 24):
    for X in range(28, 41):
        if not A[Y, X]: continue
        ch = feat[(X, Y)]
        base[Y, X, :3] = np.clip(ch[1], 0, 255) if ch else snap(area[Y - S.oy, X - S.ox])
Image.fromarray(base).save('elem64_base.png')
print('ok')
