# 선택 화면 인물을 기사단장과 같은 도트로 뽑을 때 GPT에 줄 참고 그림 (12-26)
#  1_규격_기사단장.png : 받았던 기사단장 그림(knight_src.png)의 칸을 읽어 64x64칸·한 칸 16픽셀에 딱 맞게 다시 놓은 것 = 칸 크기·키·비율·그림체 기준
#  2_디자인_셋.png     : 지금 선택 화면에 쓰는 인물 셋(왼쪽 마도사·가운데 소환사·오른쪽 마스터)을 한 장에 = 머리·옷·색 참고용
#  사용자의 GPT는 첨부가 '모두 합쳐 2장'까지라서 이 둘로 끝나게 함. 한 대화에서 셋을 차례로 뽑음
import os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '..', '..')
for p in ('summoner/gpt_legends', 'another/splash_paint', 'splash3'): sys.path.insert(0, os.path.join(A, p))
import grid
o, X, Y, c = grid.native(os.path.join(H, '..', 'knight_archmage_guide', 'knight_src.png')); h, w = o.shape[:2]; print('기사단장', w, 'x', h, '칸', [round(float(v), 2) for v in c])
s = np.zeros((64, 64, 3), np.uint8); s[:] = (255, 0, 255); y0, x0 = 61 - h, 32 - w // 2
for j in range(h):
    for i in range(w):
        if o[j, i, 3]:
            q = o[j, i, :3].astype(int); s[y0 + j, x0 + i] = (30, 18, 40) if q[0] > q[1] + 60 and q[2] > q[1] + 60 else q     # 가장자리에 묻은 마젠타는 외곽선 빛깔로
Image.fromarray(s).resize((1024, 1024), 0).save(os.path.join(H, '1_규격_기사단장.png'))

TALL, GAP, MAR = 900, 56, 44     # 사람 키·칸막이 양옆 여백·바깥 여백
def person(im):
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); return im.resize((round(im.width * TALL / im.height), TALL), Image.LANCZOS)
import paint
a, m = paint.load('magus_src.png', paint.MAGUS)
m8 = (np.clip(m, 0, 1) * 255).astype(np.uint8) if m.max() <= 1.01 else m.astype(np.uint8); a8 = np.clip(a * (255 if a.max() <= 1.01 else 1), 0, 255).astype(np.uint8)[..., ::-1]
P = [person(Image.fromarray(np.dstack([a8, m8.reshape(a8.shape[:2])]), 'RGBA'))]
import library
P.append(person(library.cut()))
P.append(person(Image.open(os.path.join(A, 'splash3', 'master_cut.png')).convert('RGBA')))
W = sum(q.width for q in P) + GAP * 4 + MAR * 2; b = Image.new('RGBA', (W, TALL + 100), (206, 206, 212, 255)); x = MAR
for k, q in enumerate(P):
    b.alpha_composite(q, (x, 50)); x += q.width + GAP * 2
    if k < 2: b.paste((255, 255, 255, 255), (x - GAP - 4, 0, x - GAP + 4, b.height))     # 흰 세로줄로 세 칸을 나눔(글자는 넣지 않음 — 그림에 따라 그려짐)
b.convert('RGB').save(os.path.join(H, '2_디자인_셋.png')); print('2_디자인_셋.png', b.size)
