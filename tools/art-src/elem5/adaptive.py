# 원본 그림을 뱀파이어와 같은 방식(같은 크기·위치)으로 줄이되, 칸마다 '평균'이 아니라 그 칸에서 눈에 띄는 색 덩어리를 골라
# 눈·속눈썹·입·외곽선 같은 작은 생김새가 뭉개지지 않게 함 (손으로 찍는 칸 없음)
import numpy as np, cv2
from PIL import Image
F = 64; H = 60
o = np.array(Image.open('/home/claude/work/elem2/src.png')).astype(np.float32)
al = o[..., 3] / 255.0
ys, xs = np.where(al > 0.5); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
rgb = o[Y0:Y1, X0:X1, :3]; al = al[Y0:Y1, X0:X1]
k = rgb.shape[0] / H; W = int(round(rgb.shape[1] / k))
ox, oy = (F - W)//2, F - 1 - H
m_src = al > 0.5
# 원본 색을 48덩어리로
px = rgb[m_src][::3].astype(np.float32)
cv2.setRNGSeed(11)
_, _, cen = cv2.kmeans(px, 48, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.2), 4, cv2.KMEANS_PP_CENTERS)
flat = rgb.reshape(-1, 3)
lab = np.full(rgb.shape[:2], -1, np.int32)
d = ((flat[:, None, :] - cen[None]) ** 2).sum(-1); lab_all = d.argmin(1).reshape(rgb.shape[:2])
lab[m_src] = lab_all[m_src]
L = cen[:, 0]*0.3 + cen[:, 1]*0.59 + cen[:, 2]*0.11
hsv = cv2.cvtColor(np.clip(cen, 0, 255).astype(np.uint8)[None], cv2.COLOR_RGB2HSV)[0].astype(float)
def weights(face):
    w = np.ones(len(cen))
    w[L < 75] = 1.6                                         # 짙은 선
    green = (hsv[:, 0] >= 30) & (hsv[:, 0] <= 90) & (hsv[:, 1] > 60)
    red = ((hsv[:, 0] < 8) | (hsv[:, 0] > 170)) & (hsv[:, 1] > 110)
    if face:
        w[L < 75] = 2.2
        w[green] = 3.0                                      # 눈동자
        w[red] = 3.0                                        # 입
        w[(L > 235) & (hsv[:, 1] < 30)] = 1.3               # 반짝임
    return w
W_body, W_face = weights(False), weights(True)
def make(face_box=None, alpha_t=0.45):
    out = np.zeros((F, F, 4), np.uint8)
    for j in range(H):
        for i in range(W):
            y0, y1 = int(round(j*k)), int(round((j+1)*k)); x0, x1 = int(round(i*k)), int(round((i+1)*k))
            blk = lab[y0:y1, x0:x1].ravel(); a = al[y0:y1, x0:x1].mean()
            if a < alpha_t: continue
            v = blk[blk >= 0]
            if len(v) == 0: continue
            X, Y = i + ox, j + oy
            isface = face_box is not None and face_box[0] <= X <= face_box[2] and face_box[1] <= Y <= face_box[3]
            w = W_face if isface else W_body
            cnt = np.bincount(v, minlength=len(cen)) * w
            c = cnt.argmax()
            sel = (blk == c)
            col = rgb[y0:y1, x0:x1].reshape(-1, 3)[sel].mean(0)
            out[Y, X, :3] = np.clip(col, 0, 255); out[Y, X, 3] = 255
    return out
if __name__ == '__main__':
    a = make(face_box=(27, 15, 41, 23))
    Image.fromarray(a).save('adaptive.png')
    print('geom', ox, oy, k, W)
