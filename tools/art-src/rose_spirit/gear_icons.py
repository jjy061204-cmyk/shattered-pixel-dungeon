# 모험가의 영혼 전용 장비 그림 (12-24, items.png 53줄 12·13칸): 모험의 기록(원작 장검 도트) · 여정의 발걸음(원작 비늘 갑옷 도트)
#  원작 도트의 모양·명암을 한 칸도 바꾸지 않고 색만 빼서(무채색) 비치게 함. 외곽선은 짙은 회색으로 남겨 가방 칸에서 모양이 읽히게.
#  python3 gear_icons.py [write]   (write 없으면 /home/claude/work/rose/gear.png 확인 그림만)
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'sprites', 'items.png')
CELL = lambda x, y: ((x - 1) * 16, (y - 1) * 16)
SRC = [CELL(9, 8), CELL(4, 12)]; DST = [CELL(12, 53), CELL(13, 53)]          # LONGSWORD·ARMOR_SCALE → ADVENTURE_RECORD·JOURNEY_STEPS

def spectral(c):
    a = np.asarray(c).astype(float); on = a[..., 3] > 0; L = a[..., :3] @ (.3, .59, .11)
    lo, hi = np.percentile(L[on], 4), np.percentile(L[on], 97); t = np.clip((L - lo) / (hi - lo), 0, 1)
    g = 34 + 221 * t ** .72; al = 104 + 96 * t                              # 밝은 칸일수록 또렷, 그늘은 더 비침
    out = np.zeros_like(a); out[..., :3] = g[..., None]; out[..., 3] = al * on; return Image.fromarray(np.round(out).astype(np.uint8))

if __name__ == '__main__':
    s = Image.open(P).convert('RGBA'); new = []
    for (sx, sy), (dx, dy) in zip(SRC, DST):
        c = spectral(s.crop((sx, sy, sx + 16, sy + 16))); new.append(c)
        if 'write' in sys.argv: s.paste(c, (dx, dy))
    if 'write' in sys.argv: s.save(P)
    K = 14; C = Image.new('RGBA', (4 * 18 * K, 18 * K * 2), (62, 66, 58, 255)); C.paste((92, 98, 88, 255), (0, 18 * K, C.width, C.height))
    for r in range(2):
        for i in range(2):
            o = s.crop((*SRC[i], SRC[i][0] + 16, SRC[i][1] + 16)); C.alpha_composite(o.resize((16 * K,) * 2, 0), (i * 36 * K + K, r * 18 * K + K)); C.alpha_composite(new[i].resize((16 * K,) * 2, 0), (i * 36 * K + 19 * K, r * 18 * K + K))
    C.save('/home/claude/work/rose/gear.png')
