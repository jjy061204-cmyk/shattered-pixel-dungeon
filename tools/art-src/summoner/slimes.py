# 1성 슬라임 넷 (12-23, 사용자 요청): 원작 슬라임 도트(sprites/slime.png 14x12 8장) 그대로, 세 빛깔(외곽선·몸·빛)만 바꿈
#  푸른·붉은·검은 슬라임은 원작 초록과 같은 밝기 짜임(몸은 반투명 153), 초록은 원작 그대로
import os
import numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites')
COL = {                #  외곽선          몸(반투명)        빛
    'slime':       ((0, 128, 0),    (0, 255, 0),     (128, 255, 128)),
    'slime_blue':  ((0, 64, 160),   (32, 150, 255),  (160, 220, 255)),
    'slime_red':   ((144, 16, 8),   (255, 48, 24),   (255, 168, 136)),
    'slime_black': ((14, 10, 24),   (58, 44, 88),    (150, 128, 200)),
}
def make():
    s = np.array(Image.open(os.path.join(A, 'slime.png')).convert('RGBA'))[:12, :14 * 8]; g = COL['slime']; out = {}
    assert {tuple(c[:3]) for c in s.reshape(-1, 4) if c[3]} <= set(g)
    for n, col in COL.items():
        o = s.copy()
        for a, b in zip(g, col): o[(s[..., :3] == a).all(2) & (s[..., 3] > 0), :3] = b
        if n == 'slime_black': o[(s[..., :3] == g[1]).all(2) & (s[..., 3] > 0), 3] = 205      # 검은 몸은 바닥이 비치면 흐려 보여 조금 진하게
        out[n] = Image.fromarray(o); out[n].save(os.path.join(A, 'summons', n + '.png'))
    return out
if __name__ == '__main__':
    make(); import idle; idle.main()      # 고유 대기 동작을 이어 붙임
