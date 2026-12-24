# 요정 여왕 프롬프트(요정여왕_나노바나나_프롬프트.md)에 붙이는 규격 그림 REF_fairy_spec.png (12-24)
#  사용자가 고른 5성 실피나 GPT 그림의 도트를 칸 그대로 읽어 64x64칸(한 칸 16px, 발바닥 60줄, 마젠타)에 놓음
#  — 여성 인물·얼굴 크기·2등신 비율까지 한 장으로 보여 주려고 미노타우로스(REF_dot_spec.png) 대신 씀. 왼쪽 위 빈 곳이 날개 자리
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(HERE, '..', 'gpt_legends'); sys.path.insert(0, L)
import grid
o, *_ = grid.native(os.path.join(L, 'silphina_src.png'))
c = o.astype(int); o[(c[..., 0] > 170) & (c[..., 1] < 90) & (c[..., 2] > 110), 3] = 0   # 배경이 비친 칸
ys, xs = np.where(o[..., 3] > 0); o = o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; H, W = o.shape[:2]
rgb = Image.fromarray(o[..., :3])
g = Image.new('RGB', (64, 64), (255, 0, 255)); g.paste(rgb, ((64 - W) // 2 + 4, 61 - H), Image.fromarray(o[..., 3]))
g.resize((1024, 1024), Image.NEAREST).save(os.path.join(HERE, 'REF_fairy_spec.png'))
print(W, H)
