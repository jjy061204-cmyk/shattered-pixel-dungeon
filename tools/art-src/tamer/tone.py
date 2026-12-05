import numpy as np, cv2
from PIL import Image
from post import ring, big
def scurve(img, k=6.0, mid=0.45, sat=1.25, lift=0.0):
    o = img.copy(); m = o[..., 3] > 0
    rgb = o[..., :3].astype(np.float32) / 255
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    v = hsv[..., 2]
    s0 = 1 / (1 + np.exp(-k * (0 - mid))); s1 = 1 / (1 + np.exp(-k * (1 - mid)))
    v2 = (1 / (1 + np.exp(-k * (v - mid))) - s0) / (s1 - s0)
    hsv[..., 2] = np.clip(v2 + lift, 0, 1)
    hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 1)
    rgb2 = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    o[m, :3] = (rgb2[m] * 255).clip(0, 255).astype(np.uint8)
    return o
if __name__ == '__main__':
    v = np.array(Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/vampire_hd.png').crop((0, 0, 64, 64)))
    outs = [v]
    for name in ('mean', 'medoid'):
        o = np.load(f'd_{name}.npy')
        for k in (5.0, 7.0):
            outs.append(ring(scurve(o, k, 0.5, 1.2)))
    W = Image.new('RGBA', (len(outs) * 404, 404), (226, 226, 232, 255))
    for i, f in enumerate(outs): W.alpha_composite(big(f), (i * 404, 0))
    W.save('cmp_tone.png')
