# 정령사 인게임 도트 v9 0단계: 캐릭터 선택 그림(../splash3/elem_cut.png — 사용자가 준 GPT 전신 그림을 오려 낸 것)에서
# 손에 든 긴 지팡이와 둘레의 정령 빛방울·잎을 지워 몸만 남김 (지팡이는 64칸에서 소품으로 따로 찍음)
#  - 지팡이 윗부분(꽃·잎·초록 구슬)과 왼쪽 위 빛방울: 머리카락보다 왼쪽·어깨보다 위는 모두 지움
#  - 손 아래 지팡이 자루: 중심선 둘레 띠를 지우고 가장 가까운 다른 칸 색으로 메움 (몸 밖이면 배경)
#  - 몸에서 떨어진 조각(빛방울·잎)은 지움
import os
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
CUT = os.path.join(HERE, '..', 'splash3', 'elem_cut.png')
STAFF = [(320, 300), (356, 330), (384, 370), (411, 430), (422, 460), (452, 540), (477, 620), (500, 680), (515, 720), (540, 800), (565, 880),
         (592, 940), (607, 980), (622, 1020), (647, 1100), (662, 1150)]   # 손 아래 지팡이 자루 중심선 (원본 좌표)

def staff_center(im):
    """줄마다 자루 가운데 x: 대략 중심선 둘레의 나무 갈색 칸 가운데값(튀면 대략선), 위아래로 고르게"""
    r, g, b = [im[..., i].astype(int) for i in range(3)]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    wood = (r > g + 10) & (r - b > 25) & (lum > 35) & (lum < 140) & (im[..., 3] > 128)
    ys = np.array([p[1] for p in STAFF]); xs = np.array([p[0] for p in STAFF])
    Y = np.arange(ys[0], ys[-1] + 1)
    rough = np.interp(Y, ys, xs); est = rough.copy()
    for i, y in enumerate(Y):
        lo, hi = int(rough[i] - 30), int(rough[i] + 30)
        row = np.where(wood[y, lo:hi])[0] + lo
        if len(row) >= 4 and abs(np.median(row) - rough[i]) < 14: est[i] = np.median(row)
    est = ndi.median_filter(est, 41, mode='nearest')
    return Y, ndi.uniform_filter1d(est, 21, mode='nearest')

def load():
    im = np.array(Image.open(CUT).convert('RGBA'))
    H, W = im.shape[:2]
    YY, XX = np.mgrid[0:H, 0:W]
    a = im[..., 3] > 128
    # 지팡이 윗부분(꽃·잎·구슬)과 왼쪽 위 빛방울, 오른쪽 위 불꽃 빛방울
    a &= ~((XX < 428) & (YY < 300)) & ~((XX < 392) & (YY < 372))
    a &= ~((XX > 805) & (YY < 320))
    # 손 아래 자루: 줄마다 가운데 x 둘레 띠 (자루에 박힌 보석 장식 부분은 더 넓게)
    Y, C = staff_center(im)
    staff = np.zeros((H, W), bool)
    for y, c in zip(Y, C):
        w = 17 if 612 < y < 712 else 13
        staff[y, max(0, int(c - w)):int(c + w) + 1] = True
    # 지운 띠는 둘레에서 번져 들어오게 메움 (몸 밖이면 배경)
    rgb = np.ascontiguousarray(im[..., :3])
    m8 = staff.astype(np.uint8) * 255
    rgb = cv2.inpaint(rgb, m8, 6, cv2.INPAINT_TELEA)
    al = cv2.inpaint((a * 255).astype(np.uint8), m8, 6, cv2.INPAINT_TELEA) > 128
    al = np.where(staff, al, a)
    rgba = np.dstack([rgb, al.astype(np.uint8) * 255])
    # 떨어진 조각(빛방울·잎) 지움: 가장 큰 덩어리만
    lab, n = ndi.label(al, np.ones((3, 3)))
    sz = ndi.sum(al, lab, range(1, n + 1))
    rgba[lab != 1 + int(np.argmax(sz))] = 0
    return rgba

if __name__ == '__main__':
    o = load()
    bg = Image.new('RGBA', (o.shape[1], o.shape[0]), (110, 106, 118, 255)); bg.alpha_composite(Image.fromarray(o))
    bg.resize((o.shape[1] // 2, o.shape[0] // 2)).save('/tmp/elem9_src.png')
