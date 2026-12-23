# 소환수 이펙트 공용 색 보정 (12-24, 사용자 요청: '반투명하고 짙은 색을 써서 녹픽던에 어색하지 않게')
#  모든 이펙트 시트와 몸 도트에 박힌 휘두르기 잔상이 저장 직전에 여기를 거침
#  - 짙게: 밝기를 낮추고 채도를 올리고(너무 옅게 하면 회색으로 죽음), 흰빛은 그 이펙트의 바탕 빛깔로 물들임 (하얗게 튀지 않게)
#  - 반투명: 몸통은 바닥이 비치고, 가장 밝은 날만 조금 더 또렷하게, 짙은 외곽선은 그림자처럼 옅게
import numpy as np
DEEP, VIVID, BODY, EDGE, LINE = .84, 1.45, .74, .84, .50
def soft(a, ref=None, k=1.):
    """a: 칸 하나(H, W, 4 uint8). ref: 물들일 빛깔(없으면 칸 안에서 가장 진한 빛깔들의 평균). k: 불투명도 배율"""
    out = a.copy(); m = a[..., 3] > 0
    if not m.any(): return out
    c = a[..., :3][m].astype(float); al = a[..., 3][m]/255.; mx, mn = c.max(1), c.min(1); sat = (mx-mn)/np.maximum(mx, 1); lum = c@np.array([.3, .59, .11])
    if ref is None:
        w = sat*(mx > 90)*(sat > .3); ref = (c*w[:, None]).sum(0)/w.sum() if w.sum() > 2 else None
    if ref is not None:
        ref = np.asarray(ref, float); r = ref*(235/max(ref.max(), 1)); pale = np.clip((.55-sat)/.55, 0, 1)*np.clip((lum-120)/110, 0, 1); c = c*(1-pale[:, None]*.72)+r*pale[:, None]*.72
        g = c@np.array([.3, .59, .11]); c = np.clip(g[:, None]+(c-g[:, None])*VIVID, 0, 255)      # 비치면 바닥색과 섞여 흐려지는 만큼 채도를 미리 올림
    c = c*DEEP; t = np.clip((lum-40)/60, 0, 1); q = np.clip((lum-185)/50, 0, 1); A = LINE*(1-t)+(BODY*(1-q)+EDGE*q)*t
    A = np.where(al < .95, np.minimum(al, A), A)*k      # 이미 비치던 곳은 조금만
    out[..., :3][m] = np.clip(np.round(c), 0, 255); out[..., 3][m] = np.round(A*255); return out
def sheet(im, w, h, per=None, k=1.):
    """시트: 한 동작(가로 per장)이 같은 빛깔로 물들게 줄마다 기준 빛깔을 하나로"""
    from PIL import Image
    a = np.array(im.convert('RGBA')); H, W = a.shape[:2]; per = per or W//w; out = a.copy()
    for y in range(0, H-h+1, h):
        for x in range(0, W-w+1, w*per): out[y:y+h, x:x+w*per] = soft(a[y:y+h, x:x+w*per], None, k)
    return Image.fromarray(out)
def over(a, b):
    """비치는 겹을 제대로 섞음"""
    A = b[..., 3:4]/255.; B = a[..., 3:4]/255.; O = A+B*(1-A); c = (b[..., :3]*A+a[..., :3]*B*(1-A))/np.maximum(O, 1e-6); return np.concatenate([np.round(c), np.round(O*255)], 2).astype(np.uint8)
