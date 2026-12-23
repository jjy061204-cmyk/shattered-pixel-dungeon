# 확인 그림: 하수도·도시 바닥 위에서 원작 영웅·슬픈 유령과 나란히 (게임의 빛 섞기 그대로).  python3 mock.py 출력.gif
import sys, os
import numpy as np
from PIL import Image
import spirit as sp
A = os.path.join(sp.SPR, '..'); L = lambda p: Image.open(os.path.join(A, p)).convert('RGBA')
FL = [L('environment/tiles_sewers.png').crop((0, 0, 16, 16)), L('environment/tiles_city.png').crop((0, 0, 16, 16)), L('environment/tiles_halls.png').crop((0, 0, 16, 16))]
warrior = L('sprites/warrior.png').crop((0, 15, 12, 30)); hunt = L('sprites/huntress.png').crop((0, 30, 12, 45)); gs = L('sprites/ghost.png')
F = [Image.fromarray(sp.ghost(o)) for o in sp.frames()]
def add(bg, im, x, y):
    b = np.asarray(bg).astype(float).copy(); s = np.asarray(im).astype(float); h, w = s.shape[:2]
    b[y:y + h, x:x + w, :3] = np.minimum(255, b[y:y + h, x:x + w, :3] + s[..., :3] * s[..., 3:] / 255); return Image.fromarray(b.astype(np.uint8))
def scene(t):
    C = Image.new('RGBA', (16 * 9, 16 * 6 + 4))
    for j in range(7):
        for i in range(9): C.paste(FL[i // 3], (i * 16, j * 16 - 10))
    for k in range(3):
        x = k * 48
        C.alpha_composite(warrior if k == 0 else hunt, (x + 3, 14)); g = gs.crop(((t // 1 % 2) * 14, 0, (t // 1 % 2) * 14 + 14, 15)); C = add(C, g, x + 27, 14)
        idle = [0, 1, 2, 3] * 3 + [4, 5, 4, 5]; run = [6, 7, 8, 9, 10, 11]; at = [0, 0, 12, 13, 14, 0]
        C = add(C, F[idle[t % 16]], x + 10, 44); C = add(C, F[run[t % 6] if k < 2 else at[t % 6]], x + 10, 76)
    return C.resize((C.width * 6, C.height * 6), 0).convert('RGB')
if __name__ == '__main__':
    fr = [scene(t) for t in range(48)]; fr[0].save(sys.argv[1], save_all=True, append_images=fr[1:], duration=200, loop=0); fr[0].save(sys.argv[1].replace('.gif', '.png'))
